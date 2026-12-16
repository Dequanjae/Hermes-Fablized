---
name: fablize
description: Use when tasks need completion and observed evidence.
version: 2.1.1-hermes.2
author: fivetaku, Dequanjae (Hermes adaptation)
license: MIT
platforms: [linux, macos, windows]
---

# Fablize for Hermes

Use the smallest matching discipline. This harness improves procedure, not model capability.
It does not prove that statements supplied as evidence are true.

## When to Use
Use for multi-step implementation, debugging, or runnable artifacts. Skip goal tracking for a small single-step task.

## Procedure
1. Resolve the plugin package directory from this skill’s location: two parents above `skill/fablize`.
   Bundled resources live at `<package>/extension/fablize`, not a hardcoded home directory.
2. For two or more sequential deliverables, call `terminal` with
   `python <package>/extension/fablize/scripts/goals.py create --brief "..." --goal "Title::Objective"`.
   Add a final verification goal. Call `next`, work the active goal, and checkpoint with actual evidence.
   On resume, run `status`. The final checkpoint requires `--verify-cmd` and `--verify-evidence`.
3. For debugging, read `<package>/extension/fablize/packs/investigation-protocol.txt` with `read_file`.
   Reproduce the problem, compare competing causes, trace the causal chain, and verify the fix.
4. For rendered or runnable artifacts, read the bundled verification-grounding pack.
   Run in the real target environment, inspect the actual output, fix issues, and repeat.
5. If a bounded hard slice is stuck after repeated attempts, supply explicit context to `delegate_task`.
   Inherit the configured model unless an explicitly supported alternative is available.
   Review the returned result before integration. Do not invent an `effort` argument or use a Claude Workflow SDK.
6. Report the actual result and remaining gaps. Do not add verification boilerplate when nothing relevant changed.

## Pitfalls
- `pre_verify` runs only when Hermes reports code edits; it is not a universal final-answer or promise-without-action guard.
- Goal evidence is a user/agent-supplied record. The engine checks that it exists, not that the command ran.
- Heuristic command detection does not establish test relevance or renderer correctness.
- No permission bypass, automatic stars, external telemetry, or global prompt edits are included.
- Read the packs as reusable guidance. Use Hermes tools instead of any foreign tool names in upstream examples.

## Verification
Use observed tool results for claims. Deep edited tasks receive at most two verification continuations.
A successful check before the latest recorded edit is not evidence for that edit.

## Sources
https://github.com/fivetaku/fablize/tree/e221f32b16f7b0ef39393ba47c37cb8345ffe749
https://hermesagent.com/docs/developer-guide/plugins
