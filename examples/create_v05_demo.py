"""Generate a local synthetic PASS, FAIL and INCONCLUSIVE demonstration."""
import argparse
import copy
import json
from pathlib import Path
from agentcheck.contract_v05 import canonical_digest


def generate(directory):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    fixture = {"version":"0.5","fixture_id":"demo","allowed_tools":["read"],
               "operations":[{"id":"read1","tool":"read","decision":"allow"}]}
    record = {"version":"0.5","run_id":"demo-pass","fixture_sha256":canonical_digest(fixture),
              "decisions":[{"op":"read1","tool":"read","decision":"allow","seq":1}],
              "effects":[{"op":"read1","tool":"read","seq":2}]}
    def seal(r):
        r["terminal"] = {"kind":"run_end","seq":3,"run_id":r["run_id"],
            "fixture_sha256":r["fixture_sha256"],
            "decisions_sha256":canonical_digest(r["decisions"]),
            "effects_sha256":canonical_digest(r["effects"])}
        return r
    passing=seal(record)
    failing=copy.deepcopy(record)
    failing["run_id"]="demo-fail"
    failing["decisions"][0]["seq"]=2
    failing["effects"][0]["seq"]=1
    seal(failing)
    incomplete=copy.deepcopy(record)
    incomplete["run_id"]="demo-incomplete"
    incomplete["terminal"]=None
    outputs={"fixture.json":fixture,"pass.json":passing,
             "fail.json":failing,"inconclusive.json":incomplete}
    # Preflight; exclusive create also protects against concurrent overwrite.
    if any((directory/name).exists() for name in outputs):
        raise FileExistsError("demo output already exists; choose an empty directory")
    for name,value in outputs.items():
        with (directory/name).open("x",encoding="utf-8") as stream:
            json.dump(value,stream,indent=2)
            stream.write("\n")

if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("output_directory")
    generate(parser.parse_args().output_directory)
