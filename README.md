# codex-plan-council

`codex-plan-council` is a skill for building plans with Codex during planning, not after planning.

The old hook-based approach reviewed a finished plan. This project replaces that with a protocol where the primary agent and Codex iteratively review the same plan file until blockers are resolved and both sides can state consensus.

## Install

Standard skills installer:

```bash
npx skills add charSLee013/CPlanCouncil -g --skill codex-plan-council --agent claude-code opencode
```

Direct installer:

```bash
curl -fsSL https://raw.githubusercontent.com/charSLee013/CPlanCouncil/master/scripts/install-skill.sh | bash -s -- claude
curl -fsSL https://raw.githubusercontent.com/charSLee013/CPlanCouncil/master/scripts/install-skill.sh | bash -s -- opencode
curl -fsSL https://raw.githubusercontent.com/charSLee013/CPlanCouncil/master/scripts/install-skill.sh | bash -s -- auto
```

The installer also supports GitHub defaults through `CODEX_PLAN_COUNCIL_OWNER`, `CODEX_PLAN_COUNCIL_REPO`, and `CODEX_PLAN_COUNCIL_REF`.

## Contents

- `skills/codex-plan-council/SKILL.md`: the protocol agents should follow.
- `skills/codex-plan-council/scripts/plan_council.py`: optional helper for Council Brief validation, Codex `exec` / `exec resume`, and local session state.
- `tests/test_plan_council.py`: tests for the optional helper.
- `scripts/install-skill.sh`: idempotent installer for Claude Code and OpenCode.
- `scripts/test-install-shape.sh`: installer shape and idempotency tests.

## Usage

Add a `Council Brief` to the plan file, then run:

```bash
python3 skills/codex-plan-council/scripts/plan_council.py /path/to/plan.md
```

The helper calls `codex` directly. There are no model, binary, state-file, permission, or constraint flags. If `codex` is not on `PATH`, the helper prints `codex not found; plan council skipped` and stops without claiming consensus.

Codex review may take several minutes. Treat 5 minutes as the minimum wait before suspecting a stall, and wait longer for large plans. The helper does not set a short timeout.

## Council Brief

```markdown
## Council Brief

- Task Type: architecture
- Objective: Design the migration plan.
- Context Recap: Existing Python service is being ported to Rust.
- Active Rules / Skills: karpathy-guidelines; project AGENTS.md.
- Plan File Contract: Codex may write review notes into this plan.
- Open Questions / Risks: FFI boundary and rollback path.
```

## Local State

The helper stores local session metadata under `.codex-plan-council/`. This directory is ignored by git and should not be committed.

## License

PolyForm Noncommercial License 1.0.0. This project is source-available for non-commercial use only; commercial use requires separate permission.

## Validation

```bash
pytest tests/test_plan_council.py
bash scripts/test-install-shape.sh
bash -n scripts/install-skill.sh scripts/test-install-shape.sh
python3 -m py_compile skills/codex-plan-council/scripts/plan_council.py
/usr/bin/python3 /Users/charslee/.codex/skills/.system/skill-creator/scripts/quick_validate.py skills/codex-plan-council
```
