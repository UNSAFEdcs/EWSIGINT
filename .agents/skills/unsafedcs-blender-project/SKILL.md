---
name: unsafedcs-blender-project
description: Route Blender and DCS 3D asset tasks to the shared user-wide Blender suite while preserving this project's authority. Do not use for unrelated code or EFM physics alone.
---

# Shared Blender skills - project entry point

1. Read this repository's AGENTS.md and authoritative master/status/inventory before
   any asset work. Preserve Human PASS geometry/UV locks, aircraft variant, current
   accepted toolchain and LIVE runtime. This router does not modify any of them.
2. Use the user-wide `unsafedcs-blender-pipeline` skill, then `blender-core` and only
   the task-specific `blender-*` skills. For Codex these are under `~/.agents/skills`.
   The shared suite pins EL4CTEO/blender-skills at
   `fb92cfb4cc5a238c22113a6a230b09f535bd0656` (28 upstream skills).
3. This checked-in router is NOT proof that those 28 skills are installed. When
   absent, use the authorized Shared Blender Skills setup package once on the
   workstation. In a repository containing the toolkit, run:
   `python tools/shared-blender-skills/unsafedcs-blender-pipeline/scripts/install.py`.
   On Windows `py -3` may replace `python`. Do not install into a temporary cloud
   home and claim that the Windows workstation or all ChatGPT chats were configured.
4. Production standard is Blender 5.0.1 (`C:\Program Files\Blender Foundation\Blender 5.0\blender.exe`) +
   official `io_scene_edm` 258963 (see the UNSAFEDCS-COMMON block in AGENTS.md).
   P.180 is the documented exception (Blender 5.1.2 LTS + exporter 266743).
   Upstream scripts may target Blender 5.2+; that is not the project standard.
   Review/adapt upstream scripts for 5.0.1 and run a disposable
   DCS_PIPELINE_TEST.blend smoke test. Do not assume backward compatibility,
   and do not treat untested 5.2+ (or a newer exporter) as an upgrade of the
   accepted standard. Never save a production master with a newer Blender than
   the standard. A newer Blender or exporter becomes standard only after an
   exporter load + export PASS on Windows, a DCS PASS, and matg's ok.
5. Generic ORM/export/rig presets are not DCS contracts. Preserve mechanical pivots,
   clickable boundaries and DCS arguments. The official EDM exporter remains a
   separate dependency. No automatic decimation or overwriting accepted masters.
6. Installation, Blender tests, EDM export and DCS/Human PASS are separate gates.
   Keep OML, UV, BAKE, PBR, livery, rig, LOD and DCS status separately recorded.
7. No MCP server, external upload or permission change is authorized by discovery
   of this router. Do not replace existing EFM code with generic flight libraries.
8. GitHub text is English. Reuse local caches, batch related writes and avoid
   polling. Update the owning project's index with actual tests and hashes.

Integration date: 2026-11-07. Scope: shared tooling only, no production asset edits.
Workstation installation and end-to-end Blender/EDM/DCS tests remain unverified
until an actual local receipt and test evidence are recorded.

