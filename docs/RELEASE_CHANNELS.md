# Release channels for EWSIGINT

Keep `main`, `live` and `RC` permanently. Protect them from deletion and force pushes. Keep one working branch per PR. Only use PR branches for fixes. The stable merge and deployment rules in AGENTS.md still apply.

Select one tracked Lua version explicitly, for example `--script "EWsigint script 2.35.08.lua"`. Confirm the selected version against the test plan and run the mission checks before approval.

## Select and test changes

Use Python 3.10+, Git 2.38+ with full history and a standard GitHub HTTPS or SSH origin. Run from the repository root. Replace all placeholders with reviewed values. Keep a trusted copy of the tool outside the checkout if testing a revision that predates it.

1. Review the open PR list, dependencies, current base and full PR head SHAs. Run the integration command in dependency order. Inspect the printed commit with `git diff origin/main <sha>`. Repeat with `--push` only after approval. Check the resulting tree ID against the preview and use the actual pushed SHA for tests.
2. The tool rebuilds the entire selection from stable using Git merge trees. It preserves prior live history and records the input revisions. Conflicts stop integration. Fix the source PR and rerun with its updated SHA. Omit a failed PR and its dependents to exclude them. Use `integrate --empty` for a deliberate return to stable content. No PR is closed by this operation.
3. Test the exact live revision. Promote its full SHA explicitly. The push updates RC and creates a new candidate tag together. Both branches can point at the same SHA. Further live builds leave RC and previous tags unchanged.

```text
python tools/release/channels.py integrate <pr>@<sha> <pr>@<sha>
python tools/release/channels.py integrate <pr>@<sha> <pr>@<sha> --push
python tools/release/channels.py promote <tested-live-sha> v1.0.0-rc1
python tools/release/channels.py promote <tested-live-sha> v1.0.0-rc1 --push
```

## Build one channel at a time

Fetch origin, then use a clean detached checkout of the selected remote head. Confirm the SHA against the reviewed build. Write external English notes covering changes since the previous pack, test instructions and known limitations. Use a new version and output directory for every distributed build.

```text
python tools/release/channels.py pack live v1.0.0-live1 --output ../packs --notes ../notes.txt --script "EWsigint script 2.35.08.lua"
python tools/release/channels.py pack RC v1.0.0-rc1 --output ../packs --notes ../notes.txt --script "EWsigint script 2.35.08.lua"
python tools/release/channels.py pack main v1.0.0 --output ../packs --notes ../notes.txt --script "EWsigint script 2.35.08.lua"
python tools/release/channels.py compare ../packs/EWSIGINT-v1.0.0-rc1/manifest.json ../packs/EWSIGINT-v1.0.0/manifest.json
```

Each local output includes a verified ZIP, per-file hashes and source inputs in manifest.json, SHA256SUMS.txt and CHANGELOG.txt. Preserve the candidate output, tag and test results together. Restore a previous approved archive by verified checksum under the normal rollback procedure. Never move a candidate tag.

## Approve a release

Record the owner's result against the version and SHA. On failure fix the source PR, rebuild live and select a fresh RC version. After explicit approval merge only the reviewed PR revisions into the stable source branch. Recheck any changed base or PR head. Compare manifests and review every difference, including version changes. Retest changed behavior. Publication, installation and merges are separate manual decisions. The CLI performs none of them.

Run the offline tests with `python -B tools/release/test_channels.py`. They use a disposable local bare origin and synthetic payloads.
