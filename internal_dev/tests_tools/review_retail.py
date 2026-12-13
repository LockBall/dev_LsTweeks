# Coordinate live Retail evidence without approving or changing addon support.
import argparse
import hashlib
import json
import re
import subprocess
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from wow_api_diff import compare, git

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parents[1]
ADDON = ROOT / "LsTweeks"
CACHE = TOOLS / ".wow-api-source"
DOCS = ROOT / "internal_dev/working_docs"
TRACKER = DOCS / "retail_compatibility.md"
PACK = TOOLS / "packaging"
CHANGES = ROOT / "internal_dev/scratch/retail_changes.json"
PS = ["pwsh.exe", "-NoProfile", "-File"]

# region INPUTS
def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def run(*args):
    proc = subprocess.run(args, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          encoding="utf-8", errors="replace")
    if proc.returncode:
        raise RuntimeError(proc.stdout[-1400:] or f"Exit {proc.returncode}")
    return proc.stdout.strip()


def reference():
    result = json.loads(run(*PS, TOOLS / "sync_wow_api_reference.ps1", "-Channel", "live", "-ValidateOnly"))
    return result["source"], result["annotations"], result["declared"]


def versions(addon, interface, declared):
    toc = (addon / "LsTweeks.toc").read_text()
    def field(text, pattern):
        match = re.search(pattern, text, re.M)
        if not match:
            raise ValueError("Missing metadata " + pattern)
        return match[1].strip()
    version = field(toc, r"^## Version: (.+)$")
    log = field((addon / "CHANGELOG.md").read_text(encoding="utf-8"), r"^## (\d+\.\d+\.\d+) - ")
    record = field((addon / "release_tests_asrun.md").read_text(encoding="utf-8"), r"^Release version: (.+)$")
    if not version == log == record:
        raise ValueError(f"TOC {version}, changelog {log}, as-run {record}")
    if not declared:
        raise ValueError(f"Interface {interface} undeclared in {version}")
    return f"{version}, interface {interface} declared"


def stable(html):
    for row in re.findall(r"<tr\b.*?</tr>", html, re.S | re.I):
        if 'title="Release"' in row:
            match = re.search(r'data-name="([^"]+)"', row)
            if match:
                return match[1]
    raise ValueError("No stable release identified on first page")


def library(item, offline):
    path = ADDON / item["file"]
    identical = hashlib.sha256(path.read_bytes()).hexdigest() == item["sha256"]
    detail = f"baseline {item['latestStable']} ({item['latestStableCheckDate']})"
    if not identical:
        detail += ", local bytes changed"
    if offline:
        detail += ", upstream unchecked"
    else:
        url = item["releaseIndex"]
        if not re.fullmatch(r"https://www\.wowace\.com/projects/[\w-]+/files", url):
            raise ValueError("Unexpected release index")
        latest = stable(run("curl.exe", "-fsSL", "--max-time", "25", url))
        detail += ", upstream " + latest
        if latest != item["latestStable"].split()[0]:
            raise ValueError(detail + " — review candidate")
    if not identical:
        raise ValueError(detail)
    return detail + ", local hash matches"
# endregion INPUTS

# region REVIEW
def describe(result):
    counts = Counter(x["status"] for x in result["api"])
    matches = [x for x in result["api"] if x["candidates"]]
    indirect = sum(bool(x["indirect"]) for x in result["api"])
    focused = Counter()
    for item in result["ui"]:
        if item["symbols"] and item["file"].startswith("Interface/AddOns/"):
            module = item["file"].split("/")[2]
            if re.search("Aura|Cooldown|Tracker|ChatFrame|PlayerFrame|Tooltip|Vigor|Sound", module):
                focused[module] += 1
    lines = [f"{result['before']['version']} to {result['after']['version']}",
             f"API declarations: {counts['added']} added, {counts['removed']} removed, {counts['modified']} modified.",
             f"Possible API matches: {len(matches)}, indirect name matches: {indirect}. Changed UI files: {len(result['ui'])}.",
             "UI files with shared symbols in watched modules: " +
             ", ".join(f"{k} ({v})" for k, v in sorted(focused.items()))]
    for item in matches:
        lines.append(f"- {item['status']} {item['name']} at {item['candidates'][0]}")
    return "\n".join(lines)


def replace_file(path, content):
    # Stage beside the destination so normal workspace permissions apply on Windows.
    temp = path.with_name(f".{path.name}.{uuid4().hex}.tmp")
    stream = temp.open("xb")
    try:
        with stream:
            stream.write(content)
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def update_status(path, lines):
    start = b"<!-- retail-status:start -->"
    end = b"<!-- retail-status:end -->"
    original = path.read_bytes()
    if original.count(start) != 1 or original.count(end) != 1 or original.index(start) >= original.index(end):
        raise ValueError("Expected one ordered pair of retail status markers")
    prefix, _, rest = original.partition(start)
    _, _, suffix = rest.partition(end)
    block = "".join(f"- {line}\n" for line in lines).encode("utf-8")
    updated = prefix + start + b"\n" + block + end + suffix
    if updated != original:
        replace_file(path, updated)


def main(args):
    errors = []
    evidence = {}
    status = []

    def check(label, action, success=None):
        print("Checking " + label, flush=True)
        try:
            value = action()
            if success:
                value = success
            line = f"{label}: {value}"
        except (OSError, IndexError, TypeError, RuntimeError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
            errors.append(label)
            line = f"{label} needs attention: {exc}"
            value = None
        print(line, flush=True)
        return value

    offline = args.offline
    stamp = datetime.now(timezone.utc).isoformat()
    mode = "offline replay" if offline else "live refresh"
    refreshed = offline or check("Live refresh", lambda: run(*PS, TOOLS / "sync_wow_api_reference.ps1",
        "-Channel", "live", "-AllowInterfaceMismatch"), "completed")
    candidate = CACHE / "candidate-live"
    cache = candidate if (candidate / "live").is_dir() else CACHE

    def assess():
        state, ann, declared = reference()
        target = state["sourceCommit"]
        pins = read(DOCS / "update_reviews" / "reviewed_sources.json")
        active = git(CACHE / "live", "rev-parse", "HEAD").decode().strip()
        if active != pins["reviewed"]:
            raise ValueError("Active source differs from the project checkpoint")
        if cache == candidate and target != git(CACHE / "live", "rev-parse", "origin/live").decode().strip():
            raise ValueError("Candidate is stale. Re-run the live assessment.")
        base = args.base or (pins["previous"] if target == pins["reviewed"] else pins["reviewed"])
        result = compare(CACHE / "live", ADDON, base, target)
        result["activeCommit"] = active
        result["candidate"] = cache == candidate
        summary = describe(result)
        result["annotations"] = {k: v for k, v in ann.items() if k.endswith("Commit") or k == "wrapperHash"}
        result["assessment"] = stamp
        result["refreshed"] = state["refreshedAtUtc"]
        result["mode"] = mode
        evidence.update(result)
        role = "candidate" if cache == candidate else "active"
        metadata = check("Metadata", lambda: versions(ADDON, state["sourceInterface"], declared))
        status.extend([
            (f"Active reference `{active[:8]}`. " if cache == candidate else "") +
            f"Assessed {role} build {state['sourceVersion']} "
            f"(`{target[:8]}`) against {result['before']['version']} (`{result['before']['commit'][:8]}`).",
            f"Addon {metadata}." if metadata else f"Review addon metadata for interface {state['sourceInterface']}.",
        ])
        return f"{role} {target}\n{summary}"

    compared = refreshed and check("Comparison", assess)

    def foundation():
        info = json.loads(run(*PS, TOOLS / "foundation_update_status.ps1", "-Root", ".",
                              "-ManifestFile", "internal_dev/working_docs/proj_mem/foundation_review.json", "-AsJson"))
        message = f"{info['status']}. {info['message']}"
        if info["status"] not in ("current", "no-applicable-changes"):
            raise ValueError(message)
        return message

    check("Foundation", foundation)

    def libraries():
        for item in read(PACK / "library_review_baseline.json")["libraries"]:
            check(item["name"], lambda: library(item, offline))
        return "inventory checked"

    check("Library inventory", libraries)
    check("Policies", lambda: run(sys.executable, PACK / "check_release_policies.py", "--root", ".",
                                  *([] if offline else ["--refresh"])))
    check("Project tests", lambda: run(*PS, TOOLS / "check_fast.ps1", "-AllTests"), "passed")
    if compared:
        options = ["-Candidate"] if cache == candidate else []
        check("LuaLS", lambda: run(*PS, TOOLS / "lua_checks/kethos/run_luals_ketho.ps1", *options), "passed")
    else:
        print("Comparison or refresh incomplete. LuaLS skipped.")
        evidence = {"error": "No validated comparison", "assessment": stamp, "mode": mode}
        print("Last valid assessment in the compatibility document remains unchanged.")
    CHANGES.parent.mkdir(parents=True, exist_ok=True)
    if compared:
        checks = [f"{name} {'failed' if name in errors else 'passed'}" for name in ("Project tests", "LuaLS")]
        status.append(". ".join(checks) + ".")
        check("Compatibility document", lambda: update_status(TRACKER, status), TRACKER.name)
    if errors:
        print("Needs attention: " + ", ".join(errors))
    blocking = [e for e in errors if e != "Foundation"]
    evidence["passed"] = bool(compared) and not blocking
    replace_file(CHANGES, json.dumps(evidence, indent=2).encode("utf-8"))
    if compared:
        print(f"Latest comparison: {CHANGES}")
    return int(bool(blocking))
# endregion REVIEW

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--base")
    sys.exit(main(parser.parse_args()))
