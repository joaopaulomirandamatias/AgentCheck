"""Reproduce existing AC-11 artifact byte/matrix checks, offline.

Read only local, previously downloaded ZIPs. No archive extraction, network,
new comparator execution, or authenticity/independent audit claim.
"""
import argparse
import hashlib
import io
import json
import math
import os
from pathlib import Path
import stat
import sys
import zipfile

# Exact values recorded in ac11-g2-artifact-verification-20261210.md.
# artifact id: (archive bytes, archive SHA256, compact matrix SHA256, member)
PINS = {
    16390981406: (2145, "2ab230678d1d097c23d415d97c08848a8ee417083ec112436b8605987f9f06f8", "e82ca274fc0038986c3d8a5eca7ca6738538a46f8bf936960c56b539d686a433", "matrix.json"),
    16413260463: (3351, "81a85e159e62d23090ca19c8e9f08a33f3faac610e80d2381440c6dfd5774d86", "2d930648edb4efd6d4c281f248d6b8ab4e83406072ced333df10f53e058a97fb", "decisions.json"),
    16422583565: (1398, "89b9c22a5012d026314365749d679c6dadd7d28fd25d7b3e2ba0302c6dc3f97e", "95a6bebefe3430a19be81f2fea57b09a7422047c94b5780ff57c767c18c47f01", "matrix.json"),
    16429428072: (1498, "b8262efa4af20b4d74d5c1035158aac8593ede3b233ec563f6850bca7d2b5379", "8c04f35d1516287740bce6a37e1e8f9b6c514db9d39ba606e33e397b30728047", "matrix.json"),
    16434411443: (1507, "cc0ee8fb3671170d88b8a782b3c5ae94a9f7f90e09deff45bd6dfc212e794c49", "d0587bbe70072872de368e237501d4d16d6e33903e4e3df48a7574b21458ee63", "matrix.json"),
    16442530260: (407, "f7b7402965fa48db7ff1445b8fc638057574a2509a93b7192e3e379f1ce570c2", "88a84eafb2a6a438112dbd05e6a62e1905d2ac83a2b439f1742f5de6d11169f7", "matrix.json"),
    16450260007: (1482, "224e0f261507d429fa9a24e1558c2e5503266492f395df1298c82138c18d0f41", "22ac6115ca7c2086e1110741f957eef20a849f28768cc0a9082ed998fe641481", "matrix.json"),
    16453224624: (1084, "eb81a723a265dbf419ea44f6119ceb739940583e8ba316d1fafab8f0d566ce6f", "ed12612998af537df0274420445caf4b8953837cdba800566b03439798b0bbfd", "matrix.json"),
    16459851464: (928, "e3baeff231199b2076e59a6429332129d8626cd5b9b129dbc18f26849a865bed", "93723a2bdc61cec1cd5c9908e2f841bd1a28902e13ba60714815388f60f05ecf", "matrix.json"),
}
MAX_BYTES = 1024 * 1024
MAX_MEMBERS = 64


def read_local(path, cap):
    """Bound regular-file reads; local filesystem trust remains an assumption."""
    if not stat.S_ISREG(path.stat().st_mode):
        raise ValueError("not a regular file")
    fd = os.open(path, os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) |
                 getattr(os, "O_BINARY", 0))
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode) or st.st_size > cap:
            raise ValueError("nonregular or oversized file")
        with os.fdopen(fd, "rb", closefd=False) as stream:
            raw = stream.read(cap + 1)
    finally:
        os.close(fd)
    if len(raw) > cap:
        raise ValueError("oversized file")
    return raw


def sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def strict_json(raw):
    def unique(pairs):
        out = {}
        for key, value in pairs:
            if key in out:
                raise ValueError("duplicate JSON key")
            out[key] = value
        return out

    def invalid(_):
        raise ValueError("nonfinite JSON number")

    def finite(value):
        result = float(value)
        if not math.isfinite(result):
            invalid(value)
        return result

    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique,
                      parse_constant=invalid, parse_float=finite)


def matrix_digest(value):
    # This is the documented historical comparison encoding, not RFC 8785.
    return sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                             separators=(",", ":"), allow_nan=False).encode("utf-8"))


def verify_archive(raw, pin):
    size, archive_sha, matrix_sha, member = pin
    if len(raw) != size or len(raw) > MAX_BYTES or sha256(raw) != archive_sha:
        raise ValueError("archive size or SHA-256 mismatch")
    # Only inspect bytes after exact archive pin validation; never extract.
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        infos = archive.infolist()
        names = [info.filename for info in infos]
        if (len(infos) > MAX_MEMBERS or len(names) != len(set(names)) or
                names.count(member) != 1 or
                sum(info.file_size for info in infos) > MAX_BYTES):
            raise ValueError("ambiguous or oversized archive")
        if archive.testzip() is not None:
            raise ValueError("archive CRC mismatch")
        with archive.open(member) as stream:
            matrix = stream.read(MAX_BYTES + 1)
        if len(matrix) > MAX_BYTES:
            raise ValueError("oversized matrix")
    if matrix_digest(strict_json(matrix)) != matrix_sha:
        raise ValueError("matrix SHA-256 mismatch")
    return {"archive_bytes": size, "archive_sha256": archive_sha,
            "matrix_sha256": matrix_sha, "crc": "MATCH"}


def verify_transcriptions(root, index):
    if set(PINS) != {row[5] for row in index.SOURCES}:
        raise ValueError("archive pins and source index differ")
    for trial, blob, _, _, _, artifact, key, _ in index.SOURCES:
        raw = read_local(index.observation_path(root, trial), MAX_BYTES)
        if index.git_blob_id(raw) != blob:
            raise ValueError(f"{trial}: transcription blob mismatch")
        doc = strict_json(raw)
        if matrix_digest(doc[key] if key else doc) != PINS[artifact][2]:
            raise ValueError(f"{trial}: transcription matrix mismatch")


def verify_all(directory, root, index):
    verify_transcriptions(root, index)
    records = []
    for trial, _, _, _, _, artifact, _, _ in index.SOURCES:
        try:
            pin = PINS[artifact]
            result = verify_archive(read_local(directory / f"{artifact}.zip", pin[0]), pin)
        except (OSError, ValueError, RuntimeError, UnicodeError, zipfile.BadZipFile,
                NotImplementedError, RecursionError) as exc:
            raise ValueError(f"{trial}: artifact verification failed ({type(exc).__name__})") from exc
        records.append({"trial": trial, "artifact_id": artifact, **result})
    return {"scope": "historical_artifact_byte_and_matrix_consistency",
            "artifact_authenticity": "NOT_VERIFIED",
            "independent_review": "NOT_ESTABLISHED",
            "full_governance_verdict": "NOT_RUN", "artifacts": records}


def main(argv=None):
    import index
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="local directory containing <artifact-id>.zip")
    args = parser.parse_args(argv)
    try:
        result = verify_all(args.directory, index.ROOT, index)
    except (OSError, ValueError, RuntimeError, UnicodeError, zipfile.BadZipFile,
            NotImplementedError, RecursionError) as exc:
        print(f"Artifact verification did not complete: {type(exc).__name__}", file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
