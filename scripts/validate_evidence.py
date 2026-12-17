"""Validate archived evidence or launch a fresh, independent inspector."""
import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

from jsonschema import Draft202012Validator, ValidationError

ROOT = Path(__file__).resolve().parents[1]
INSPECTOR = Path.home() / ".cursor/agents/quality-inspector.md"
SCHEMA = ROOT / "artifacts/_schema/evidence.schema.json"


def unique_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate JSON key")
    return result


def parse(raw):
    return json.loads(raw, object_pairs_hook=unique_object, parse_constant=invalid)


def invalid(value):
    raise ValueError(f"invalid JSON number: {value}")


def read(path):
    return parse(path.read_text(encoding="utf-8"))


validator = Draft202012Validator(read(SCHEMA))


def check(record):
    validator.validate(record)
    if record["verdict"] == "PASS":
        names = [row["criterion"].strip() for row in record["rows"]]
        if len(set(names)) != len(names) or len(names) != record["brief_criteria"]:
            raise ValueError("duplicate or missing BRIEF criteria")


def archive(path):
    record = read(path)
    check(record)
    if record["verdict"] == "PASS":
        raise ValueError("an archived claim cannot establish an independent PASS")
    if not path.with_suffix(".md").read_text(encoding="utf-8").strip():
        raise ValueError("empty evidence companion")
    print(f"{path}: valid record ({record['verdict']})")


def inspect(task, model):
    if not task or task in (".", "..") or Path(task).name != task:
        raise ValueError("expected a task directory name")
    if (ROOT / ".cursor/agents/quality-inspector.md").exists():
        raise ValueError("project inspector shadows independent user profile")
    parts = INSPECTOR.read_text(encoding="utf-8").split("---", 2)
    profile = yaml.safe_load(parts[1]) if len(parts) == 3 and not parts[0].strip() else None
    if not (isinstance(profile, dict) and profile.get("readonly") is True
            and profile.get("name") == "quality-inspector" and parts[2].strip()):
        raise ValueError("independent read-only inspector profile required")
    folder = ROOT / "artifacts" / task
    brief = folder / "BRIEF.md"
    criteria = folder / "BRIEF.criteria.json"
    expected = read(criteria)
    if not isinstance(expected, list) or not expected or not all(
        isinstance(name, str) and name.strip() for name in expected
    ):
        raise ValueError("supply the approved BRIEF criteria as a list of strings")
    if not brief.read_text(encoding="utf-8").strip():
        raise ValueError("empty BRIEF")
    logs = folder / "logs"
    logs.mkdir(exist_ok=True)
    run = Path(tempfile.mkdtemp(prefix="qi-", dir=logs))
    print(f"Inspection directory: {run}")
    prompt = (
        f"Follow {INSPECTOR} exactly. "
        f"Read {brief}, {criteria}, HANDOFF-*.json and BUILD-LOG.md under {folder}, "
        "and the named artifacts. No PLAN, chat, history or memory. Read-only "
        f"except for writing evidence logs in {run}. Run one deterministic command per criterion in "
        "order. Save raw output in 1.log, 2.log, etc. Use its lowercase SHA-256 "
        "as output_hash. Copy criterion strings exactly. Include brief_criteria "
        f"count, residual_risk, task_id {task}, seat quality-inspector and engine "
        f"cursor. Return only JSON matching {SCHEMA}. No tools means UNVERIFIED."
    )
    result = subprocess.run(
        ["agent", "-p", "--trust", "--sandbox", "enabled", "--model", model,
         "--output-format", "json", prompt],
        cwd=ROOT, capture_output=True, check=True, text=True,
    )
    (run / "qi-run.json").write_text(result.stdout, encoding="utf-8")
    envelope = parse(result.stdout)
    if not isinstance(envelope, dict) or envelope.get("is_error") is not False:
        raise ValueError("inspector process reported an error")
    record = parse(envelope.get("result"))
    check(record)
    if (record["task_id"], record["seat"], record["engine"]) != (
        task, "quality-inspector", "cursor"
    ):
        raise ValueError("unexpected inspection identity")
    verdict = record["verdict"]
    if verdict == "PASS":
        if [row["criterion"] for row in record["rows"]] != expected:
            raise ValueError("rows do not match the approved criteria")
        for index, row in enumerate(record["rows"], 1):
            log = run / f"{index}.log"
            if log.is_symlink() or not log.is_file():
                raise ValueError(f"missing independent log {index}")
            raw = log.read_bytes()
            if not raw.strip() or hashlib.sha256(raw).hexdigest() != row["output_hash"]:
                raise ValueError(f"empty or mismatched log {index}")
    # Keep routing records and the showrunner's sign-off untouched.
    summary = [f"# {task} inspection", "", f"Inspector verdict: {verdict}", ""]
    summary.extend(f"- {r['verdict']} — {r['criterion']}" for r in record["rows"])
    (run / "EVIDENCE.md").write_text("\n".join(summary) + "\n", encoding="utf-8")
    (run / "EVIDENCE.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(f"Inspector verdict: {verdict}. No G12 publication approval granted.")
    return 0 if verdict == "PASS" else 1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--inspect", metavar="TASK")
    parser.add_argument("--model", default="gpt-5.6-sol-xhigh")
    parser.add_argument("paths", nargs="*", type=Path)
    args = parser.parse_args()
    if bool(args.paths) == bool(args.inspect):
        parser.error("choose archive paths or --inspect TASK")
    try:
        if args.inspect:
            return inspect(args.inspect, args.model)
        for path in args.paths:
            archive(path)
        return 0
    except (yaml.YAMLError, OSError, ValueError, TypeError, ValidationError, subprocess.SubprocessError) as exc:
        print(f"UNVERIFIED: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
