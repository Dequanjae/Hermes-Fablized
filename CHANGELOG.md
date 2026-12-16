# Changelog

## 2.1.1-hermes.2

- Make the repository root directly installable as a native Hermes plugin.
- Register the bundled `fablize:fablize` skill; remove the external extension-directory dependency.
- Add upstream goals.py and correct false completion messages for failed or blocked stories.
- Scope ledger data to the active Hermes profile, resolve the session working directory, and serialize in-process updates.
- Invalidate earlier verification after later edits and require a completed terminal exit status for a successful check.
- Add regression coverage for packaging, concurrency, goal completion, exemptions, stale checks, and pending/failed commands.
- Preserve the existing deep-only gate and two-continuation cap.

Upstream release: 2.1.1, pinned at `e221f32b16f7b0ef39393ba47c37cb8345ffe749`.
The shared gate and packs were already current; see [UPSTREAM.md](UPSTREAM.md).
The upstream 2.1.1 consent and transcript-path fixes concern excluded Claude setup/Stop hooks.
No automatic stars, transcript reader, measurement collection, or Claude SDK integration is added.
