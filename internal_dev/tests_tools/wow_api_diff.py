# Compare two committed Blizzard UI snapshots and flag potential addon consumers.
import argparse
import json
import re
import subprocess
from collections import defaultdict
from pathlib import Path

# region SOURCE
DOCS = "Interface/AddOns/Blizzard_APIDocumentationGenerated/"
ENTRY = re.compile(r'^\t\t\{\n(?P<body>.*?)^\t\t\},?\s*$', re.M | re.S)


def git(repo, *args, data=None):
    return subprocess.run(["git", "-C", str(repo), *args], input=data,
                          stdout=subprocess.PIPE, check=True).stdout


def snapshot(repo, revision):
    if not re.fullmatch(r"[0-9a-fA-F]{7,40}", revision):
        raise ValueError("Expected a Git commit hash")
    commit = git(repo, "rev-parse", "--verify", revision + "^{commit}").decode().strip()
    version = git(repo, "show", commit + ":version.txt").decode().strip()
    tree = git(repo, "ls-tree", "-r", commit, "--", DOCS).decode().splitlines()
    blobs = {}
    for line in tree:
        meta, path = line.split("\t", 1)
        if path.endswith(".lua"):
            blobs[path] = meta.split()[2]
    if not blobs:
        raise ValueError(f"Missing Blizzard API documentation at {commit}")
    return {"commit": commit, "version": version}, blobs


def declarations(path, source):
    namespace = re.search(r'^\s*Namespace = "([^"]+)"', source, re.M)
    for entry in ENTRY.finditer(source):
        body = entry["body"]
        props = dict(re.findall(r'^\t{3}(\w+) = "([^"]+)"', body, re.M))
        if "Name" not in props:
            continue
        name = props["Name"]
        kind = props.get("Type", "Unknown")
        if kind == "Function" and namespace:
            name = namespace[1] + "." + name
        yield (path, kind, name), (body, props.get("LiteralName"))


def read_docs(repo, blobs, changed):
    paths = sorted(changed & blobs.keys())
    if not paths:
        return {}
    request = "".join(blobs[p] + "\n" for p in paths).encode()
    raw = git(repo, "cat-file", "--batch", data=request)
    offset, result = 0, {}
    for path in paths:
        end = raw.index(b"\n", offset)
        length = int(raw[offset:end].split()[-1])
        body = raw[end + 1:end + 1 + length].decode().replace("\r\n", "\n")
        offset = end + length + 2
        result.update(declarations(path, body))
    return result
# endregion SOURCE

# region EXPOSURE
def consumers(addon):
    hits = defaultdict(set)
    for file in sorted(addon.rglob("*.lua")):
        rel = file.relative_to(addon).as_posix()
        source = file.read_text(encoding="utf-8-sig")
        aliases = dict(re.findall(r'\blocal\s+(\w+)\s*=\s*(C_\w+)\b(?!\.)', source))
        for n, line in enumerate(source.splitlines(), 1):
            if line.lstrip().startswith("--"):
                continue
            for owner, member in re.findall(r'\b(\w+)\s*\.\s*(\w+)', line):
                hits[aliases.get(owner, owner) + "." + member].add(f"{rel}:{n}")
            # Keep standalone event/hook literals but ignore multi-word UI labels.
            line = re.sub(r"""(["'])(.*?)\1""", lambda m: m[0] if m[2].isidentifier() else " ", line)
            for token in re.findall(r"\b[A-Za-z_]\w*\b", line):
                hits[token].add(f"{rel}:{n}")
    return hits


def compare(repo, addon, base, target):
    before, old = snapshot(repo, base)
    after, new = snapshot(repo, target)
    changed = {p for p in old.keys() | new.keys() if old.get(p) != new.get(p)}
    left, right = (read_docs(repo, tree, changed) for tree in (old, new))
    usage = consumers(addon)
    if not usage:
        raise ValueError("No addon Lua tokens found")
    api = []
    for key in sorted(left.keys() | right.keys()):
        if left.get(key) == right.get(key):
            continue
        path, kind, name = key
        status = "added" if key not in left else "removed" if key not in right else "modified"
        tokens = {name.split(".")[-1]}
        for side in (left, right):
            if key in side and side[key][1]:
                tokens.add(side[key][1])
        locations = sorted(set().union(*(usage[t] for t in tokens)))
        indirect = []
        if "." in name:
            indirect = locations if name.split(".")[0] in usage and not usage[name] else []
            locations = sorted(usage[name])
        fields = []
        if status == "modified":
            def members(body):
                return set(re.findall(r'\{\s*Name = "(\w+)"', body))
            a, b = members(left[key][0]), members(right[key][0])
            fields = sorted(["+" + x for x in b-a] + ["-" + x for x in a-b])
        api.append(dict(status=status, kind=kind, name=name, file=path, members=fields,
                        candidates=locations, indirect=indirect))
    diff = git(repo, "diff", "--no-renames", "-U0", before["commit"], after["commit"],
               "--", "Interface").decode(errors="replace")
    ui = []
    current = None
    for line in diff.splitlines():
        if line.startswith("diff --git "):
            path = line.split(" b/")[-1]
            current = None
            if not path.startswith(DOCS) and path.endswith((".lua", ".xml", ".toc")):
                scope = "Forever" if "/Camelot/" in path else "Mainline" if "/Mainline/" in path else "unclassified"
                current = dict(file=path, scope=scope, symbols={})
                ui.append(current)
        elif current and line.startswith(("+", "-")) and not line.startswith(("---", "+++")):
            for token in re.findall(r'\b[A-Za-z_]\w{5,}\b', line):
                if token in usage and (token[0].isupper() or "_" in token):
                    current["symbols"][token] = sorted(usage[token])[:3]
    return dict(before=before, after=after, documents=sorted(changed), api=api, ui=ui)
# endregion EXPOSURE

# region CLI
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--addon", type=Path, required=True)
    parser.add_argument("--base", required=True)
    parser.add_argument("--target", required=True)
    args = parser.parse_args()
    print(json.dumps(compare(**vars(args)), indent=2))
# endregion CLI
