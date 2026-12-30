
# AGENTS.md - EWSIGINT

<!-- UNSAFEDCS-COMMON v10 -->
## UNSAFEdcs common agent rules (v10, 2026-12-30)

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
7. Standard production toolchain for every project: Blender 5.0.1 (`C:\Program Files\Blender Foundation\Blender 5.0\blender.exe`) + official `io_scene_edm` `(1, 0, "258963")`. Evidence: amx-dcs `docs/TOOLCHAIN.md` (PASS 2026-09-23) — official exporter loads and a 303-byte smoke `.edm` exported on 5.0.1; official exporter does not load on 4.2.1. Never open or save a production master with Blender 4.2.

   A newer Blender or exporter becomes the common standard only after all of: (a) official exporter load + export PASS on Windows, (b) a DCS PASS, and (c) matg's explicit ok. An offline export alone is not a DCS PASS. Blender 5.1.2 LTS + `io_scene_edm` 266743 was side-by-side tested on 2026-11-11 (amx-dcs `docs/TOOLING_BLENDER_EDM.md`): copy export PASS, native SPOT light export FAIL, DCS runtime PENDING HUMAN — it is a candidate, not the common standard. No recorded project test exists for 5.2 or 5.3, or for later exporter builds (270115 / 270497).

   Blender cannot save a `.blend` to an older format. Never save a production master with a newer Blender than this standard (a newer file may open in 5.0.1 only with a "expect loss of data" warning). Exception: P.180 stays on Blender 5.1.2 LTS (`C:\Tools\Blender5.1\blender.exe`) + official `io_scene_edm` 266743, because matg approved that migration on 2026-11-11 (`P180_AMI_RIG_REVIEW_R20_B512.blend` is the authority). Do not open those v0501 P.180 masters in 5.0.1.

**Shared 3D suite**
7a. Automatically use the `unsafedcs-3d` skill for relevant 3D work in every current and future UNSAFEdcs project. Skip unrelated tasks such as Lua logic, flight dynamics and release administration. On Windows read `$HOME\.agents\skills\unsafedcs-3d\SKILL.md` and use `$u = "$HOME\AppData\Local\UNSAFEdcs\Suite3D\u3d.cmd"` in PowerShell. See `Guida.txt` beside the launcher. Run `& $u doctor` if availability is uncertain. If unavailable, report the limitation and continue with available checks.

- Run `& $u qa` on supported mesh inputs and changed derivatives. Use `compare` for corresponding revisions or LODs in matching units and coordinates, and `view` for offline geometry or cockpit control previews. Use CadQuery for dimensioned parts, Manifold for solid booleans and MeshLab for requested cleanup on copies.
- Use project-local inputs and fresh outputs. Keep embedded geometry in HTML private unless sharing is authorized. Inspect findings before repairs and preserve UVs, pivots, animation and clickable boundaries. For Blender and EDM follow `unsafedcs-blender-pipeline` and the approved project toolchain. Use supported intermediates for suite checks. Record input hashes, results and limits separately from DCS acceptance.
- When initializing a new UNSAFEdcs repository, include the current shared block in its root `AGENTS.md` and keep its project rules separate.

**GitHub**
8. Prefer fewer, larger PRs grouped by system over many small ones.
9. Delete the head branch after its PR is merged. Never delete unmerged work branches.
10. Repository text (docs, issues, PRs, commits) is English. Replies to matg are in Italian, concise.

**Evidence**
11. Never fabricate a PASS. Offline checks (syntax, hashes, harness, Blender/ModelViewer) are not a DCS or flight PASS; only matg's test is.
12. Prove the cause before proposing a new or changed DLL.
13. Record every test result and every relevant finding in the repository immediately: comment on the related issue or PR, or open a new issue if none exists. Include date and time (Asia/Dubai), the build or commit and any DLL hash, short exact evidence (log lines, file names), and the verdict (PASS / FAIL / INCONCLUSIVE, or the measurement). Chat messages and assistant memory are never the record. If a later document or commit contradicts a recorded result, correct it and cite the earlier record.

**Catalog**
14. Useful upstream repositories and skills: [REPOSITORIES.md](https://github.com/UNSAFEdcs/amx-dcs/blob/main/tools/shared-blender-skills/unsafedcs-blender-pipeline/references/REPOSITORIES.md) in UNSAFEdcs/amx-dcs. Entries are researched candidates, not installed dependencies.

**Backups and naming (owner 2026-12-09)**
15. Backups never go in LIVE. Backup files and folders (`*.pre_*`, `*.bak*`, `*.orig`, `*.old`, old copies, `backups/` folders) are never created in, and never left in, a LIVE mod folder (`Saved Games\DCS.openbeta\Mods\...`) or a core DCS folder. Before any LIVE install the backup is written to the repository / work area, outside the mod tree (Su-35: inside `E:\su35 standalone`, for example `E:\su35 standalone\backups\` or `E:\su35 standalone\live_backups\`), and verified with SHA256. After the install, the install procedure verifies that no backup file or backup folder is left in LIVE, and records the result.
16. No work codes in names. Names of files, folders, systems, devices, indicators, functions, variables and globals never contain work codes: issue or PR numbers, task tags (for example `MAWS244`, `t####u`), `DM-xx`, stage or phase numbers, or the date of a job. A system called MAWS is named MAWS. Work references belong only in issues, PRs and commit messages, never in code names or code comments.

**Owner rules from the Su-35 repository, now common (propagated in v7)**
17. Standing rules that the owner states in chat are written into the repository rules, not kept only in an agent's private memory.
18. Every close of a PR or issue, and every merge, carries a comment in English that states why and cites the evidence: the owner PASS (date and message), the merge commit SHA, or "superseded by #N". Merge or close only when the evidence exists; when it is uncertain (partial PASS, no PASS, code not on the default branch, a protected item), ask the owner item by item instead of closing. Remove the `active` label from whatever is closed or merged.
19. GitHub label `active`: every open pull request or issue that is in progress, or whose fix is installed in LIVE and still awaiting owner PASS, carries the repository label `active` (green) where that label exists. Apply it when work starts or when a fix is installed in LIVE. Remove it when the item is closed, or merged and owner-PASS, or paused (work stopped and not in LIVE). Do not remove other labels. Do not use `active` on paused items unless work has resumed.
20. End-of-job cleanup: at the completion of every job, automatically clean up: turn off all diagnostic logs, remove temporary or work comments and any unneeded files from the repository and the owner PC. At every DLL recompile, disable all unneeded DLL logs.
21. No game hooks: never add, install or ship GameGUI/Export hooks or scripts in Saved Games `Scripts\Hooks` or `Scripts\Export.lua` (or anything `dofile`d from them) for a mod. Runtime data comes from the mod itself (cockpit Lua and its native DLL), runtime-validated, fail closed with a log.
22. Clean Lua structure: when modifying or adding components or code, use the current clean Lua structure of the project. Put code into the existing files and modules. Never create extra Lua files, never use work-code or task names (issue numbers or fix tags) in file, function or variable names, and never leave work or task comments in files.

**Architecture (owner 2026-12-19)**
23. New systems must be implemented in native DLL (C++). Lua is kept strictly to the bare minimum required, for example DCS registration, `device_init` / entry wiring, and cockpit clickable or indicator glue where DCS requires Lua. This applies to every DCS mod repository. In tool repositories that are not aircraft modules, it applies only if DCS mod systems are added there.
24. Use one project root on E: per project. Reuse its established folder and organize everything beneath it by purpose, including the repository, linked worktrees, source assets, 3D work, builds, tests, exports, reports, logs and verified rollback files. Use the same root for variants and companion release repositories. Do not create a second project tree in a chat workspace, a user profile, Desktop, Downloads, a system temp folder or another drive. Configure project-specific temporary output inside the project. Leave application-managed data alone.
25. Keep only live content in LIVE and Saved Games. Never stage builds, sources, backups, previous versions, offline tests, exports, reports or development tools there. Preserve required runtime scripts, user saves, settings, missions and DCS-managed data. Route project diagnostics and recordings into the project folder. Move completed work out of LIVE after verifying the destination and all dependencies. Do not scatter backups or extra copies elsewhere on the PC.
26. All project code belongs in the project's source repository. This includes build, installation, export, migration, test and automation scripts. Work on a branch in that repository, track the code in Git and follow the existing review and publication rules. Keep credentials, personal data, third-party proprietary files, machine caches and generated output out of commits. Respect repository visibility, release-only repositories and asset policies.
27. Keep only the three latest working versions of each 3D asset or distinct variant, including the current one. Count autosaves and duplicate checkpoints toward that limit. Keep separate assets, required dependencies and unique unmerged work distinct. Before pruning, verify the version sequence, retained files and references. Resolve ambiguous versions or unique changes before removal. Do not recreate superseded copies in another archive.
28. At the start and end of each task, verify the project root, Git status and worktrees, output paths, LIVE and Saved Games. Clean up task leftovers, verify moved files by SHA-256, test the paths that use them and report any exceptions. Apply these rules to existing and future projects.
29. Do not create local Git commits for code, even as an intermediate step before a push. Create code commits directly on the authorized remote working branch using the repository host. Keep the remote repository and the related pull request current as work progresses. Verify that the intended files and commit are on the remote branch before reporting completion. Local editing and testing remain allowed. If remote publication is blocked, preserve the work and report what remains unpublished. Respect existing approval, review, privacy and release rules.
<!-- /UNSAFEDCS-COMMON -->

## Project rules - EWSIGINT (this repository)

- This is a DCS mission / scripting tool (EW SIGINT), not an aircraft module. There is no LIVE aircraft install and no flight-model DLL.
- Do not merge code or publish a release without matg's explicit ok. Docs/rules-only changes follow the common rule and may go directly to the default branch.
- The Blender router in `.agents/skills/` applies only to Blender/3D tasks.
- Blender: this repository has no 3D masters and no TEMP-MIGRATION list. If Blender/EDM work is ever needed, use the common standard (Blender 5.0.1 + official `io_scene_edm` 258963).

## Release branches

Follow [the release channel procedure](docs/RELEASE_CHANNELS.md). Keep `main`, `live` and `RC` permanently, outside PR branch cleanup. Use separate PR branches. Rebuild `live` from selected revisions, explicitly pin tested candidates on `RC` and reserve `main` for approved stable packs. Keep owner approval gates for merges, installs and publication.
