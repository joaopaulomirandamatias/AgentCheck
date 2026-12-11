#!/usr/bin/env python3
"""Check pip's CI install report and emit only a redacted digest inventory.

An observed digest is not a trusted pre-install hash lock or an attestation.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
from urllib.parse import unquote, urlsplit


def canonical(name):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", name):
        raise ValueError("invalid distribution name")
    return re.sub(r"[-_.]+", "-", name).lower()


def wheel_identity(filename):
    """Conservative wheel filename identity for the exact CI pins (not a tag resolver)."""
    match = re.fullmatch(
        r"([A-Za-z0-9_]+)-([A-Za-z0-9.+!_]+)(?:-[0-9][A-Za-z0-9_]*)?"
        r"-([A-Za-z0-9_.]+)-([A-Za-z0-9_.]+)-([A-Za-z0-9_.]+)\.whl",
        filename,
    )
    if match is None:
        raise ValueError("invalid wheel filename")
    return canonical(match.group(1)), match.group(2)


# CI-only limit, independent of the public replay contract's 1 MiB limit.
MAX_REPORT_BYTES = 16 * 1024 * 1024
MAX_PINS_BYTES = 64 * 1024
MAX_WHEEL_BYTES = 16 * 1024 * 1024


def read_bounded_file(path, limit):
    """Read a bounded regular file, rejecting FIFO/device inputs before use."""
    if not stat.S_ISREG(path.stat().st_mode):
        raise ValueError("input must be a regular file")
    flags = os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_BINARY", 0)
    fd = os.open(path, flags)
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_size > limit:
            raise ValueError("invalid input file type or size")
        with os.fdopen(fd, "rb", closefd=False) as stream:
            raw = stream.read(limit + 1)
    finally:
        os.close(fd)
    if len(raw) > limit:
        raise ValueError("input size limit exceeded")
    return raw


def unique_json_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON member")
        result[key] = value
    return result


def reject_json_constant(_value):
    raise ValueError("invalid JSON constant")


def check_json_depth(value):
    pending = [(value, 1)]
    while pending:
        node, depth = pending.pop()
        if depth > 64:
            raise ValueError("JSON nesting limit exceeded")
        if isinstance(node, dict):
            pending.extend((child, depth + 1) for child in node.values())
        elif isinstance(node, list):
            pending.extend((child, depth + 1) for child in node)


def validate(report, pins=None, wheel=None):
    expected = {}
    if pins is not None:
        for line in read_bounded_file(pins, MAX_PINS_BYTES).decode("utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            name, sep, version = line.partition("==")
            key = canonical(name)
            if not sep or not re.fullmatch(r"[A-Za-z0-9.+!_-]+", version) or key in expected:
                raise ValueError("invalid or duplicate exact pin")
            expected[key] = version
    local_name = None
    if wheel is not None:
        local_name, version = wheel_identity(wheel.name)
        if local_name != "agentcheck" or local_name in expected:
            raise ValueError("unexpected local wheel")
        expected[local_name] = version
        local_digest = hashlib.sha256(read_bounded_file(wheel, MAX_WHEEL_BYTES)).hexdigest()
    if not expected or report["version"] != "1" or not isinstance(report["install"], list):
        raise ValueError("unsupported report or empty inventory")
    observed = {}
    for item in report["install"]:
        name = canonical(item["metadata"]["name"])
        version = item["metadata"]["version"]
        if name in observed or name not in expected or version != expected[name]:
            raise ValueError("unexpected or duplicate distribution/version")
        info = item["download_info"]
        # A wheel report must describe an archive, not a directory or VCS source.
        if (not isinstance(info, dict) or "dir_info" in info or "vcs_info" in info
                or "subdirectory" in info):
            raise ValueError("ambiguous or unsupported wheel source")
        archive = info["archive_info"]
        hashes = archive["hashes"]
        digest = hashes["sha256"]
        if not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ValueError("missing or invalid SHA-256")
        # The optional legacy hash must agree with the hashes mapping (PyPA).
        if "hash" in archive:
            legacy = archive["hash"]
            if not isinstance(legacy, str) or not re.fullmatch(r"[a-z0-9_]+=[a-f0-9]+", legacy):
                raise ValueError("invalid legacy archive hash")
            algorithm, value = legacy.split("=", 1)
            if hashes.get(algorithm) != value:
                raise ValueError("inconsistent legacy archive hash")
        raw_url = info["url"]
        # urlsplit is a parser, not a validator: it silently removes some controls.
        # CI wheel locations must be unambiguous, ASCII URI strings.
        if (not isinstance(raw_url, str) or not raw_url
                or re.search(r"[^\x21-\x7e]|\\|%(?![0-9A-Fa-f]{2})", raw_url)):
            raise ValueError("invalid wheel URL syntax")
        url = urlsplit(raw_url)
        # Indexed links may carry a hash fragment. If supplied, require the
        # exact SHA-256 already recorded in the archive; reject ambiguity.
        if name != local_name and "#" in raw_url and url.fragment != "sha256=" + digest:
            raise ValueError("inconsistent or unsupported wheel URL hash fragment")
        if name == local_name:
            if (item["is_direct"] is not True or url.scheme != "file" or url.netloc
                    or not url.path.startswith("/") or "?" in raw_url or "#" in raw_url
                    or Path(unquote(url.path, errors="strict")).resolve() != wheel.resolve()
                    or digest != local_digest):
                raise ValueError("local wheel identity mismatch")
        elif (item["is_direct"] is not False or url.scheme != "https" or not url.hostname
              or url.username is not None or url.password is not None
              or url.netloc.endswith(":") or url.port == 0
              or wheel_identity(unquote(url.path.rsplit("/", 1)[-1], errors="strict")) != (name, version)):
            raise ValueError("dependency is not an indexed HTTPS wheel with matching identity")
        observed[name] = (version, digest)
    if observed.keys() != expected.keys():
        raise ValueError("install inventory incomplete")
    return [(name, *observed[name]) for name in sorted(observed)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("--pins", type=Path)
    parser.add_argument("--wheel", type=Path)
    args = parser.parse_args()
    try:
        report = json.loads(read_bounded_file(args.report, MAX_REPORT_BYTES).decode("utf-8"),
                            object_pairs_hook=unique_json_object,
                            parse_constant=reject_json_constant)
        check_json_depth(report)
        rows = validate(report, args.pins, args.wheel)
    except (OSError, ValueError, TypeError, KeyError, AttributeError, RecursionError):
        # Raw reports and URLs may contain sensitive metadata. Do not echo them.
        print("CI install report rejected", file=sys.stderr)
        return 1
    for name, version, digest in rows:
        print(f"CI archive SHA-256 {name}=={version} {digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
