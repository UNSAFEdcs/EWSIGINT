"""Prepare integration snapshots, pin candidates and verify local ZIPs. Python 3.10+."""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

PROJECT = "EWSIGINT"
BASE = "main"
PROFILE = "lua"
HEADS = "refs/heads/"
TAGS = "refs/tags/candidate/"
VERSION = r"v[0-9]+\.[0-9]+\.[0-9]+"
MARK = "Integration inputs "


def require(condition, message):
    if not condition:
        raise ValueError(message)


def git(*args):
    return subprocess.run(["git", *args], check=True, stdout=subprocess.PIPE,
                          encoding="utf-8").stdout.strip()


def remote(*names):
    data = git("ls-remote", "--refs", "origin", *names)
    return {ref: sha for sha, ref in (line.split() for line in data.splitlines())}


def read_refs(*names):
    names = list(dict.fromkeys(names))
    refs = remote(*names)
    require(set(names) == set(refs), f"Missing refs: {set(names) - refs.keys()}")
    git("fetch", "--quiet", "--no-tags", "origin", *names)
    require(remote(*names) == refs, "Remote changed during fetch. Retry.")
    return refs


def send(refs, *updates):
    require(remote(*refs) == refs, "Inputs changed. Review again.")
    git("push", "--atomic", "origin", *updates)


def integrate(args):
    require(bool(args.pr) != args.empty, "Select PRs or explicitly use --empty")
    selected = {}
    for item in args.pr:
        match = re.fullmatch(r"([1-9][0-9]*)@([0-9a-f]{40})", item)
        require(match, "Use PR_NUMBER@FULL_SHA for each selected PR.")
        number, sha = match.groups()
        ref = f"refs/pull/{number}/head"
        require(ref not in selected, "Duplicate PR")
        selected[ref] = sha
    refs = read_refs(HEADS + "main", HEADS + BASE, HEADS + "live", *selected)
    base = refs[HEADS + "main"]
    require(base == refs[HEADS + BASE], "Synchronize the stable branches first.")
    current = base
    for ref, sha in selected.items():
        require(sha == refs[ref], f"Changed PR head: {ref}")
        tree = git("merge-tree", "--write-tree", current, sha)
        current = git("commit-tree", tree, "-p", current, "-p", sha, "-m", "Preview")
    # Recompute the complete tree from stable. Preserve live history without
    # making PR heads ancestors of stable or retaining an excluded PR's files.
    old = refs[HEADS + "live"]
    if not git("show", "-s", "--format=%s", old).startswith(MARK):
        git("merge-base", "--is-ancestor", old, base)
    parents = ["-p", old]
    if old != base:
        parents += ["-p", base]
    inputs = {HEADS + "main": base, **selected}
    sha = git("commit-tree", git("rev-parse", current + "^{tree}"), *parents,
              "-m", MARK + json.dumps(inputs))
    print(sha, json.dumps(inputs), "tree", git("rev-parse", sha + "^{tree}"))
    if args.push:
        send(refs, sha + ":" + HEADS + "live")


def inputs_for(sha):
    message = git("show", "-s", "--format=%s", sha)
    if not message.startswith(MARK):
        return {HEADS + "main": sha}
    data = json.loads(message[len(MARK):])
    require(HEADS + "main" in data and all(
        re.fullmatch(r"refs/(heads/main|pull/[1-9][0-9]*/head)", key)
        and re.fullmatch("[a-f0-9]{40}", value) for key, value in data.items()),
        "Invalid integration record")
    return data


def promote(args):
    require(re.fullmatch(VERSION + r"-rc[1-9][0-9]*", args.version), "Expected vX.Y.Z-rcN")
    tag = TAGS + args.version
    require(not remote(tag), "Candidate already exists")
    refs = read_refs(HEADS + "live", HEADS + "RC", HEADS + BASE, HEADS + "main")
    require(args.sha == refs[HEADS + "live"], "Reviewed SHA differs from live")
    inputs = inputs_for(args.sha)
    require(remote(*inputs) == inputs and refs[HEADS + BASE] == inputs[HEADS + "main"],
            "Stable or PR heads changed. Reintegrate and retest.")
    git("merge-base", "--is-ancestor", refs[HEADS + "RC"], args.sha)
    print(tag, args.sha)
    if args.push:
        send({**refs, **inputs}, args.sha + ":" + HEADS + "RC", args.sha + ":" + tag)


def digest(stream):
    value = hashlib.sha256()
    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
        value.update(chunk)
    return value.hexdigest()


def safe(path):
    parts = path.split("/")
    require(all(p and p not in (".", "..") and not p.startswith(".")
                and not p.endswith((" ", ".")) and not re.search(r'[\\:*?"<>|\x00-\x1f]', p)
                for p in parts), f"Unsafe path: {path}")
    name = parts[-1].lower()
    require(not name.endswith((".log", ".bak", ".orig", ".tmp", ".pdb", ".blend", ".pyc"))
            and name != "export.lua" and "hooks" not in path.lower().split("/"),
            f"Excluded file: {path}")


def payload(receipt, sha):
    data = json.loads(receipt.read_text(encoding="utf-8-sig"))
    require(data["source"] == sha and data["project"] == PROJECT, "Wrong project or source")
    hashes = data["files"]
    require(isinstance(hashes, dict) and hashes, "Empty stage")
    require(len({p.casefold() for p in hashes}) == len(hashes), "Case collision")
    for name, value in hashes.items():
        safe(name)
        require(re.fullmatch("[0-9a-f]{64}", value), "Invalid file hash")
    return hashes


def scan(stage):
    require(stage.is_dir() and not stage.is_symlink(), "Invalid stage")
    found = {}
    for path in stage.rglob("*"):
        require(not path.is_symlink() and path.resolve().is_relative_to(stage.resolve())
                and not getattr(path, "is_junction", lambda: False)(), "Linked stage path")
        if path.is_file():
            found[path.relative_to(stage).as_posix()] = path
    return found


def inventory(args):
    require(PROFILE not in ("html", "lua", "metadata"), "Tracked profile")
    require(not args.receipt.resolve().is_relative_to(args.stage.resolve()), "External receipt required")
    require(git("rev-parse", "HEAD") == args.sha and not git("status", "--porcelain"),
            "Use the clean build checkout at the exact source SHA")
    hashes = {}
    for name, path in sorted(scan(args.stage).items()):
        safe(name)
        with path.open("rb") as stream:
            hashes[name] = digest(stream)
    require(hashes, "Empty stage")
    with args.receipt.open("x", encoding="utf-8") as output:
        json.dump(dict(project=PROJECT, source=args.sha, files=hashes), output, indent=2)
    print(len(hashes), "files. Review build provenance and each path before packaging.")


def stage_files(stage, hashes):
    found = scan(stage)
    require(found.keys() == hashes.keys(), "Stage differs from the reviewed file list")
    for name, path in found.items():
        with path.open("rb") as stream:
            require(digest(stream) == hashes[name], "File differs: " + name)
    return found


def validate_layout(files, version):
    if PROFILE == "dual":
        require(all(p.startswith(("P180/", "P1HH/")) and
                    not re.fullmatch("c130_.*[.]dds", PurePosixPath(p).name, re.I) for p in files),
                "Only approved P180 and P1HH runtime files allowed")
        for root in ("P180", "P1HH"):
            entry = files[root + "/entry.lua"].read_text(encoding="utf-8-sig")
            versions = re.findall(r"""^\s*version\s*=\s*['"]([^'"]+)['"]""", entry, re.M | re.I)
            require(versions and all(v.removeprefix("v") == version.removeprefix("v")
                                     for v in versions), "Check both plugin versions")
    if PROFILE == "standalone":
        require(all(p.startswith("Su-30SA/") for p in files)
                and any(p.lower() == "su-30sa/entry.lua" for p in files), "Check Su-30SA stage")


def pack(args):
    channel, version = args.channel, args.version
    suffix = {"main": "", "live": "-live[1-9][0-9]*", "RC": "-rc[1-9][0-9]*"}[channel]
    require(re.fullmatch(VERSION + suffix, version), "Incorrect version for channel")
    ref = HEADS + channel
    refs = read_refs(ref, *([TAGS + version] if channel == "RC" else []),
                     *([HEADS + BASE] if channel == "main" else []))
    sha = refs[ref]
    require(set(refs.values()) == {sha} and git("rev-parse", "HEAD") == sha,
            "Check out the exact remote SHA and confirm the candidate tag or stable mirror")
    require(not git("status", "--porcelain", "--untracked-files=all"), "Dirty checkout")
    notes = args.notes.read_text(encoding="utf-8-sig").strip()
    require(notes, "Supply reviewed change notes and limitations")
    tracked = {}
    if PROFILE in ("html", "lua", "metadata"):
        require(not args.stage and not args.receipt, "This profile only accepts tracked files")
        name = {"html": "index.html", "metadata": "README.md"}.get(PROFILE, args.script)
        if PROFILE == "lua":
            require(name and re.fullmatch(r"EWsigint script [0-9.]+\.lua", name),
                    "Select the exact reviewed script with --script")
        require(git("ls-tree", sha, "--", name).startswith("100644 blob "), "Expected a regular file")
        tracked[name] = subprocess.check_output(["git", "cat-file", "blob", sha + ":" + name])
        files = {name: Path(name)}
        hashes = {name: hashlib.sha256(tracked[name]).hexdigest()}
    else:
        require(args.stage and args.receipt, "Supply a reviewed external stage and receipt")
        hashes = payload(args.receipt, sha)
        files = stage_files(args.stage, hashes)
        validate_layout(files, version)
    if args.installed:
        stage_files(args.installed, hashes)
    stem = PROJECT + "-" + version
    out = args.output.resolve() / stem
    for root in [Path.cwd(), args.stage, args.installed]:
        require(not root or not out.is_relative_to(root.resolve()), "Use an external output")
    out.mkdir(parents=True, exist_ok=False)
    archive = out / (stem + ".partial")
    with ZipFile(archive, "x") as z:
        for name, path in sorted(files.items()):
            with (io.BytesIO(tracked[name]) if name in tracked else path.open("rb")) as src:
                require(not src.read(120).startswith(b"version https://git-lfs.github.com/spec/"),
                        "Unresolved LFS pointer")
                src.seek(0)
                item = ZipInfo(name)
                item.compress_type = ZIP_DEFLATED
                with z.open(item, "w", force_zip64=True) as dst:
                    shutil.copyfileobj(src, dst)
    with ZipFile(archive) as z:
        require(z.namelist() == sorted(hashes), "Archive inventory changed")
        for name, expected in hashes.items():
            with z.open(name) as stream:
                require(digest(stream) == expected, "Hash mismatch: " + name)
    with archive.open("rb") as stream:
        checksum = digest(stream)
    require(remote(*refs) == refs, "Channel changed during packaging")
    (out / "CHANGELOG.txt").write_text(f"{version} ({channel}) {sha}\n{notes}\n", encoding="utf-8")
    (out / "SHA256SUMS.txt").write_text(f"{checksum}  {stem}.zip\n", encoding="ascii")
    report = dict(project=PROJECT, source=sha, version=version, channel=channel,
                  inputs=inputs_for(sha), files=hashes, archive_sha256=checksum)
    (out / "manifest.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    archive.rename(out / (stem + ".zip"))
    print(out, checksum)


def compare(args):
    rc, stable = [json.loads(p.read_text(encoding="utf-8")) for p in (args.candidate, args.stable)]
    require(rc["project"] == stable["project"] == PROJECT and rc["channel"] == "RC"
            and stable["channel"] == "main", "Expected this project's RC and main manifests")
    require(rc["version"].split("-")[0] == stable["version"], "Different release versions")
    for report, ref in [(rc, TAGS + rc["version"]), (stable, HEADS + "main")]:
        require(remote(ref).get(ref) == report["source"], "Source revision mismatch")
    before, after = rc["files"], stable["files"]
    changed = sorted(k for k in before.keys() | after.keys() if before.get(k) != after.get(k))
    for path in changed:
        print(path)
    require(not changed, "Review changed files and retest before publishing")
    print("Identical payload hashes")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    live = commands.add_parser("integrate")
    live.add_argument("pr", nargs="*")
    live.add_argument("--empty", action="store_true")
    live.add_argument("--push", action="store_true")
    rc = commands.add_parser("promote")
    rc.add_argument("sha")
    rc.add_argument("version")
    rc.add_argument("--push", action="store_true")
    record = commands.add_parser("inventory")
    record.add_argument("sha")
    record.add_argument("--stage", type=Path, required=True)
    record.add_argument("--receipt", type=Path, required=True)
    check = commands.add_parser("compare")
    check.add_argument("candidate", type=Path)
    check.add_argument("stable", type=Path)
    build = commands.add_parser("pack")
    build.add_argument("channel", choices=["main", "live", "RC"])
    build.add_argument("version")
    build.add_argument("--output", type=Path, required=True)
    build.add_argument("--notes", type=Path, required=True)
    build.add_argument("--script")
    for opt in ("stage", "receipt", "installed"):
        build.add_argument("--" + opt, type=Path)
    args = parser.parse_args()
    require(Path(git("rev-parse", "--show-toplevel")).resolve() == Path.cwd().resolve(),
            "Run from repository root")
    origin = git("remote", "get-url", "origin")
    require(re.fullmatch(r"(https://github\.com/|git@github\.com:|ssh://git@github\.com/)"
                         + "UNSAFEdcs/" + re.escape(PROJECT) + r"(\.git)?/?", origin, re.I),
            "Check the origin repository")
    {"integrate": integrate, "promote": promote, "pack": pack,
     "inventory": inventory, "compare": compare}[args.action](args)


if __name__ == "__main__":
    try:
        main()
    except (OSError, KeyError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
