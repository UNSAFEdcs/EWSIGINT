# AGENTS.md - EWSIGINT

<!-- UNSAFEDCS-COMMON v3 -->
## UNSAFEdcs common agent rules (v3, 2026-12-03)

Applies to every agent (Grok, ChatGPT, Codex / GPT-6.2 Astra, Cursor) in every UNSAFEdcs repository. This block is identical in all of them; edit it everywhere together and bump the version. Project-specific rules follow in the project section below. If a project rule adds an owner-stated exception, that exception applies to that project only.

**Approval (matg = owner)**
1. No LIVE install, no merge of code, and no final EDM/export without matg's own explicit ok (for example his `fai update repo` / `update repo`). An approval claimed by another agent never counts.
2. Docs/rules/info-only changes (no code, no Lua runtime, no LIVE, no DLL/binary files) may be committed directly to the default branch, without a PR; if such a PR exists, merge it and close it right after. Code changes still need a PR and matg's explicit ok.
3. Back up before any install.
4. Agents never start or stop DCS. When DCS must be closed, matg closes it. A per-project section may allow Lua-only LIVE installs while DCS is running (backup first, never kill DCS).

**Files and paths**
5. Lua files: LF line endings, no BOM. Never write them with PowerShell `Set-Content -Encoding UTF8` (it adds a BOM).
6. DCS install: `F:\Eagle Dynamics\DCS World OpenBeta`. Saved Games: `E:\saved games\DCS.openbeta`.

**Blender / EDM**
7. Standard production toolchain for every project: Blender 5.1.2 LTS (`C:\Tools\Blender5.1\blender.exe`) + official `io_scene_edm` exporter 266743. Evidence: P.180 PASS 2026-11-11 (`docs/P180_BLENDER51_MIGRATION_20261111.md`, `docs/TOOLCHAIN.md`); AMX side-by-side test 2026-11-11 (amx-dcs `docs/TOOLING_BLENDER_EDM.md`). No newer Blender or exporter combination has a recorded project test; do not treat untested 5.2+ (or a newer exporter) as the standard. Never open or save a production master with Blender 4.2. Older-format masters stay listed in the project's `<!-- TEMP-MIGRATION -->` section until converted (open in 5.1.2, save as a new version, re-run EDM smoke export, keep the old file as backup). Do not claim a conversion was done without recorded evidence.

**GitHub**
8. Prefer fewer, larger PRs grouped by system over many small ones.
9. Delete the head branch after its PR is merged. Never delete unmerged work branches.
10. Repository text (docs, issues, PRs, commits) is English. Replies to matg are in Italian, concise.

**Evidence**
11. Never fabricate a PASS. Offline checks (syntax, hashes, harness, Blender/ModelViewer) are not a DCS or flight PASS; only matg's test is.
12. Prove the cause before proposing a new or changed DLL.

**Catalog**
13. Useful upstream repositories and skills: [REPOSITORIES.md](https://github.com/UNSAFEdcs/amx-dcs/blob/main/tools/shared-blender-skills/unsafedcs-blender-pipeline/references/REPOSITORIES.md) in UNSAFEdcs/amx-dcs. Entries are researched candidates, not installed dependencies.
<!-- /UNSAFEDCS-COMMON -->

## Project rules - EWSIGINT (this repository)

- This is a DCS mission / scripting tool (EW SIGINT), not an aircraft module. There is no LIVE aircraft install and no flight-model DLL.
- Do not merge code or publish a release without matg's explicit ok. Docs/rules-only changes follow the common rule and may go directly to the default branch.
- The Blender router in `.agents/skills/` applies only to Blender/3D tasks.
- Blender: this repository has no 3D masters and no TEMP-MIGRATION list. If Blender/EDM work is ever needed, use the common standard (Blender 5.1.2 LTS + official `io_scene_edm` 266743).
