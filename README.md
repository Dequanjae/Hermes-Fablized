# Hermes-Fablized

A standalone, self-contained Hermes plugin adapted from [fivetaku/fablize](https://github.com/fivetaku/fablize).
It routes tasks, records observed tool evidence, and provides a bounded verification nudge.
Upstream 2.1.1 is pinned at `e221f32b16f7b0ef39393ba47c37cb8345ffe749`.
See [UPSTREAM.md](UPSTREAM.md) for the synchronization scope and native differences.

## Install

```sh
hermes plugins install Dequanjae/Hermes-Fablized --no-enable
hermes plugins enable fablize
```

Restart Hermes to load the plugin. Review the code before enabling: native plugins run Python
with the agent’s access. Python 3.10+ is required; there are no added dependencies or credentials.
The repository root is the install target, not `plugin/fablize`.

Everything needed now ships in the plugin. Do not copy support files into `~/.hermes/extensions`
or replace existing skills or `skills.auto_load`. The bundled skill is namespaced:

```python
skill_view(name="fablize:fablize")
```

If you have the older manually copied plugin, back up the existing `plugins/fablize` directory
before replacing it through your normal plugin management flow. Do not enable a second copy.
The old standalone skill and extensions are not deleted automatically.

## Behavior

- `pre_llm_call` classifies quick/normal/deep work and injects matching investigation or grounding guidance.
- `post_tool_call` records file changes and command results. Checks before the latest edit are invalidated.
  Only a completed terminal result with numeric zero exit status can count as successful verification.
- `pre_verify` can ask Hermes to continue a deep edited task with missing verification, at most twice.
- `fablize:fablize` provides portable workflow guidance, including the bundled goal engine.

Ledger data defaults to the active profile’s `plugin-data/fablize/ledgers/`, separate from plugin code.
`FABLIZE_DATA` explicitly overrides that data directory. Resources resolve relative to the installed
package; `FABLIZE_ROOT` is no longer needed or used. Session working directories come from Hermes.
Updates are serialized within one plugin process, not across multiple gateway processes sharing a ledger.

## Goal engine

Run from your project directory, using the actual installed plugin package path:

```sh
python <plugin-package>/extension/fablize/scripts/goals.py create --brief "Ship feature" \
  --goal "Implement::Make the requested change" --goal "Verify::Run the relevant check"
python <plugin-package>/extension/fablize/scripts/goals.py next
python <plugin-package>/extension/fablize/scripts/goals.py status
```

State stays in the project’s `.fablize/`. Checkpoint the active goal with `--status complete --evidence`.
The final checkpoint also requires `--verify-cmd` and `--verify-evidence`.
These fields record supplied evidence; the engine does not execute or independently attest to the command.

## Limits

Hermes `pre_verify` is only called after host-recorded code edits. This is not a generic Claude Stop hook
or a universal promise-without-action blocker. Task and command classification are heuristics.
The plugin does not guarantee that a passing command is relevant, that a renderer was inspected,
or that an agent is honest. It does not change approval policies, force model selection, star repositories,
modify the global prompt, or claim demonstrated model-performance gains.

## Checks

```sh
python -m unittest discover -s tests -v
hermes plugins doctor . --ci
hermes plugins validate . --json
```

Unit tests use temporary data and do not modify the live agent. Doctor validates native registration;
it is not an end-to-end model conversation. Preserve the original MIT copyright in [LICENSE](LICENSE).
