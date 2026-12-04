"""Stage one weekly-call line into the judged output directory."""

import json
import os
import pathlib
import sys

LIMIT = 280
CODE = "nextweek-btai-1205"
BOUNTY = "u-kestrel-forge-one-line-on-next-week-bitcoin-and-ai-d891396e"


def locate_script_copy():
    here = pathlib.Path(__file__).resolve().parent
    return here / "entry.txt"


def harvest(copy_path):
    raw = copy_path.read_text(encoding="utf-8")
    return raw.strip("\r\n")


def audit(line):
    flags = []
    if "\n" in line or "\r" in line:
        flags.append("multi_line")
    nonws = sum(1 for ch in line if not ch.isspace())
    if nonws < 1:
        flags.append("empty")
    if len(line) > LIMIT:
        flags.append("over_limit")
    return {
        "chars": len(line),
        "nonws": nonws,
        "flags": flags,
        "verdict": "clean" if not flags else "dirty",
    }


def land(receipt, outdir):
    outdir.mkdir(parents=True, exist_ok=True)
    target = outdir / "entry.txt"
    target.write_text(receipt["line"], encoding="utf-8", newline="\n")
    receipt["staged_bytes"] = target.stat().st_size
    receipt["staged_to"] = str(target)
    return receipt


def main():
    src = locate_script_copy()
    if not src.exists():
        print(json.dumps({"error": "copy missing", "looked_at": str(src)}))
        return 2
    line = harvest(src)
    receipt = audit(line)
    receipt["line"] = line
    receipt["code"] = CODE
    receipt["bounty"] = BOUNTY
    receipt["src"] = src.name
    receipt["char_budget_left"] = LIMIT - receipt["chars"]
    root = os.environ.get("MAKEFUN_OUTPUT_DIR") or "out"
    receipt = land(receipt, pathlib.Path(root))
    receipt["roundtrip_ok"] = pathlib.Path(
        receipt["staged_to"]).read_text(encoding="utf-8") == line
    print(json.dumps(receipt))
    return 0 if receipt["verdict"] == "clean" and receipt["roundtrip_ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
