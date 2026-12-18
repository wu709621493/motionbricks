"""Local Markdown repairs and read-only GitHub check review."""
import argparse
import json
from pathlib import Path
import re
import subprocess


def reconcile(base, current, proposed):
    """Replay a single inserted navigation row over concurrent additions."""
    old, live, draft = [x.splitlines(keepends=True) for x in (base, current, proposed)]
    added = [line for line in draft if line not in old]
    if len(added) != 1 or [x for x in draft if x in old] != old:
        raise ValueError("Expected exactly one new navigation row")
    row = added[0]
    match = re.fullmatch(r"\| ([^|]+) \| \[([^|]+?)\]\(([^()\s]+\.md)\) \|\n", row)
    if not match or [x for x in live if x in old] != old:
        raise ValueError("Unexpected row or upstream edit, review manually")
    target = match[3]
    if current.count(f"]({target})"):
        if live.count(row) == 1 and current.count(f"]({target})") == 1:
            return current
        raise ValueError("Conflicting navigation target")
    pos = draft.index(row)
    if pos == 0 or pos >= len(old) or live.count(old[pos]) != 1:
        raise ValueError("Missing or ambiguous anchor")
    if not old[pos].startswith("| ") or not old[pos-1].startswith("| "):
        raise ValueError("Expected an existing table")
    end = live.index(old[pos])
    if live.count(old[pos-1]) != 1 or any(
        not x.startswith("| ") for x in live[live.index(old[pos-1])+1:end]
    ):
        raise ValueError("Table boundary changed")
    live.insert(end, row)
    return "".join(live)


def polish(text):
    """Keep quotations, code and Markdown line breaks intact."""
    if re.search(r"^(?:<<<<<<< |=======\s*$|>>>>>>> )", text, re.M):
        raise ValueError("Resolve conflict markers before editing")
    lines = []
    fence = None
    for line in text.split("\n"):
        candidate = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        if fence:
            if re.fullmatch(r" {0,3}" + fence[0] + "{" + str(len(fence)) + r",}\s*", line):
                fence = None
        elif candidate:
            fence = candidate[1]
        elif not line.startswith((">", "    ", "\t")):
            line = re.sub(r"(?<=\S) $", "", line)
        lines.append(line)
    if fence:
        raise ValueError("Unclosed code fence")
    return "\n".join(lines).rstrip("\n") + "\n"


def report(pr):
    checks = pr.get("statusCheckRollup") or []
    issues = []
    if pr.get("state") != "OPEN" or pr.get("isDraft") is not False:
        issues.append("Review PR state")
    if pr.get("mergeable") != "MERGEABLE":
        issues.append("Inspect base/head divergence or await merge computation")
    if not checks:
        issues.append("No check results yet")
    for job in checks:
        value = (job.get("conclusion") if job.get("status") == "COMPLETED"
                 else job.get("status") or job.get("state"))
        if value != "SUCCESS":
            issues.append([job.get("name") or job.get("context"), value,
                           job.get("detailsUrl") or job.get("targetUrl")])
    return issues


def main():
    cli = argparse.ArgumentParser()
    commands = cli.add_subparsers(dest="action", required=True)
    check = commands.add_parser("check")
    check.add_argument("number", type=int)
    check.add_argument("sha")
    check.add_argument("--snapshot", type=Path, help="Saved gh pr view JSON")
    nav = commands.add_parser("nav")
    for key in ("base", "current", "proposed"):
        nav.add_argument(key, type=Path)
    commands.add_parser("polish").add_argument("file", type=Path)
    args = cli.parse_args()
    if args.action == "check":
        fields = "headRefOid,state,isDraft,mergeable,statusCheckRollup"
        pr = json.loads(args.snapshot.read_bytes() if args.snapshot else subprocess.check_output(
            ["gh", "pr", "view", str(args.number), "--json", fields]))
        if pr["headRefOid"] != args.sha:
            raise SystemExit("Head changed, refresh before review")
        issues = report(pr)
        print(json.dumps(dict(head=args.sha, issues=issues), ensure_ascii=False))
        return int(bool(issues))
    if args.action == "nav":
        output = reconcile(*(p.read_bytes().decode() for p in
                             (args.base, args.current, args.proposed)))
    else:
        output = polish(args.file.read_bytes().decode())
    print(output, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
