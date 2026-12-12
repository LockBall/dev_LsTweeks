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
from tempfile import TemporaryDirectory

from wow_api_diff import compare, git

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parents[1]
ADDON = ROOT / "LsTweeks"
CACHE = TOOLS / ".wow-api-source"
REVIEWS = ROOT / "internal_dev/working_docs/update_reviews"
PACK = TOOLS / "packaging"
OUTPUT = ROOT / "internal_dev/scratch/retail"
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


def reference(cache):
    state = read(cache / "sync-state-live.json")
    ann = read(cache / "annotation-state-live.json")
    repo = cache / "live"
    if state["channel"] != "live" or ann["channel"] != "live" or ann["sourceCommit"] != state["sourceCommit"]:
        raise ValueError("Live source and annotation receipts differ")
    for name, commit in (("live", "sourceCommit"), ("ketho-live", "generatorCommit"),
                         ("framexml-annotations-live", "frameXmlCommit")):
        if git(cache / name, "rev-parse", "HEAD").decode().strip() != ann[commit]:
            raise ValueError(name + " differs from receipt")
    if git(repo, "status", "--porcelain"):
        raise ValueError("UI source contains local changes")
    if not Path(ann["corePath"], "Blizzard_APIDocumentationGenerated/CooldownViewerDocumentation.lua").is_file():
        raise ValueError("Generated annotations unavailable")
    build = state["sourceVersion"]
    if not re.fullmatch(r"\d+\.\d+\.\d+\.\d+", build) or build != (repo / "version.txt").read_text().strip():
        raise ValueError("Invalid or stale source version")
    major, minor, patch, _ = build.split(".")
    if str(state["sourceInterface"]) != f"{major}{int(minor):02}{int(patch):02}":
        raise ValueError("Source interface differs from build")
    return state, ann


def versions(addon, interface):
    toc = (addon / "LsTweeks.toc").read_text()
    def field(text, pattern):
        match = re.search(pattern, text, re.M)
        if not match:
            raise ValueError("Missing metadata " + pattern)
        return match[1].strip()
    version = field(toc, r"^## Version: (.+)$")
    log = field((addon / "CHANGELOG.md").read_text(encoding="utf-8"), r"^## (\d+\.\d+\.\d+) - ")
    record = field((addon / "release_tests_asrun.md").read_text(encoding="utf-8"), r"^Release version: (.+)$")
    interfaces = field(toc, r"^## Interface: (.+)$")
    if not version == log == record:
        raise ValueError(f"TOC {version}, changelog {log}, as-run {record}")
    if str(interface) not in re.split(r",\s*", interfaces):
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
def create_review(directory, build, base, target, summary):
    patch = build.rsplit(".", 1)[0]
    path = directory / ("wow_" + patch.replace(".", "_") + ".md")
    if not path.exists():
        template = (directory / "review_template.md").read_text(encoding="utf-8")
        with path.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(template.format(patch=patch, build=build, target=target, base=base,
                                         summary=summary))
    return path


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


def publish(folder, run_dir):
    # Python temp directories have private Windows ACLs. Write new files in
    # a normal directory so the workspace's existing permissions apply.
    staging = run_dir.with_name(run_dir.name + ".partial")
    staging.mkdir()
    for name in ("changes.json", "summary.txt"):
        with (staging / name).open("xb") as output:
            output.write((folder / name).read_bytes())
    staging.rename(run_dir)


def main(args):
    results, errors = [], []
    def check(label, action):
        print("Checking " + label, flush=True)
        try:
            value = action()
            line = f"{label}: {value}"
            ok = True
        except (OSError, IndexError, TypeError, RuntimeError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
            errors.append(label)
            line = f"{label} needs attention: {exc}"
            ok = False
        print(line, flush=True)
        results.append(line)
        return ok

    offline = args.offline
    stamp = datetime.now(timezone.utc).isoformat()
    results.append(stamp + (" offline, cached references" if offline else " live refresh"))
    OUTPUT.mkdir(parents=True, exist_ok=True)
    refreshed = offline or check("Live refresh", lambda: run(*PS, TOOLS / "sync_wow_api_reference.ps1",
        "-Channel", "live", "-AllowInterfaceMismatch") and "completed")
    candidate = CACHE / "candidate-live"
    cache = candidate if (candidate / "live").is_dir() else CACHE

    def assess():
        state, ann = reference(cache)
        target = state["sourceCommit"]
        pins = read(REVIEWS / "reviewed_sources.json")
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
        result["annotations"] = {k: v for k, v in ann.items() if k.endswith("Commit")}
        result["assessment"] = stamp
        result["refreshed"] = state["refreshedAtUtc"]
        (folder / "changes.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
        review = create_review(REVIEWS, state["sourceVersion"], result["before"]["commit"], target, summary)
        check("Metadata", lambda: versions(ADDON, state["sourceInterface"]))
        role = "candidate" if cache == candidate else "active"
        return f"{review.name}, {role} {target} refreshed {state['refreshedAtUtc']}\n{summary}"

    # Publish both files together without replacing reports owned by another Windows account.
    run_dir = OUTPUT / (stamp.replace(":", "-").split("+")[0] + "Z")
    with TemporaryDirectory(dir=OUTPUT) as tmp:
        folder = Path(tmp)
        compared = refreshed and check("Comparison", assess)
        def foundation():
            status = run(*PS, TOOLS / "foundation_update_status.ps1", "-Root", ".",
                         "-ManifestFile", "internal_dev/working_docs/proj_mem/foundation_review.json", "-MaxPaths", "50")
            if not status.startswith(("Foundation update check: current.", "Foundation update check: no-applicable-changes.")):
                raise ValueError(status)
            return status
        check("Foundation", foundation)
        def libraries():
            for item in read(PACK / "library_review_baseline.json")["libraries"]:
                check(item["name"], lambda: library(item, offline))
            return "inventory checked"
        check("Library inventory", libraries)
        check("Policies", lambda: run(sys.executable, PACK / "check_release_policies.py", "--root", ".",
                                      *([] if offline else ["--refresh"])).splitlines()[-3])
        check("Project tests", lambda: " ".join(run(*PS, TOOLS / "check_fast.ps1", "-AllTests").splitlines()[-2:]))
        if compared:
            options = ["-Candidate"] if cache == candidate else []
            check("LuaLS", lambda: run(*PS, TOOLS / "lua_checks/kethos/run_luals_ketho.ps1", *options).splitlines()[-1])
        else:
            results.append("Comparison or refresh incomplete. LuaLS skipped.")
        results.append("Needs attention: " + ", ".join(errors) if errors else "Automated checks finished. Review findings manually.")
        (folder / "summary.txt").write_text("\n\n".join(results) + "\n", encoding="utf-8")
        if not compared:
            (folder / "changes.json").write_text(json.dumps({"error": "No validated comparison", "assessment": stamp}), encoding="utf-8")
        publish(folder, run_dir)
    print(f"Evidence: {run_dir}. Use changes.json only after a successful comparison.")
    blocking = [e for e in errors if e != "Foundation"]
    return int(bool(blocking))
# endregion REVIEW

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--base")
    sys.exit(main(parser.parse_args()))
