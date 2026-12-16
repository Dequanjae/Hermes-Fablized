# Upstream synchronization

Source: https://github.com/fivetaku/fablize
Pinned revision: `e221f32b16f7b0ef39393ba47c37cb8345ffe749` (upstream release 2.1.1).
Hermes adapter baseline: `4861f4ef754575ee9dfe3a0ae00ae715b0648cd6`.

The investigation and grounding packs, task classifier, result parser, and stop-decision
logic were already current at the baseline. The ledger differed mainly in formatting.
This update adds the missing upstream goals.py referenced by the old skill.

Native differences are intentional: root plugin discovery, packaged skill registration,
bundled-relative imports and resources, profile-scoped data, session working-directory
resolution, serialized in-process ledger updates, and invalidating verification after edits.
The imported goal engine also fixes an upstream reporting bug: failed or blocked stories
must not be called complete. No Claude setup scripts, automatic starring, or foreign Stop hooks are installed.

Optional upstream shadow/holdout measurement utilities are not included or enabled. Their collector
uses different verification and holdout criteria from the actual gate; publishing these as Hermes
performance measurements would be misleading. The prior no-op repeated-failure branch was removed,
not replaced with an undocumented hook return contract. No silent-recovery performance claim is made.

The upstream generic Stop hook and Workflow SDK effort controls do not map directly to
Hermes pre_verify or delegate_task. This port does not claim those capabilities or measured
performance gains. Local tests establish behavior, not an improvement in model capability.

License and upstream copyright are retained in LICENSE.
