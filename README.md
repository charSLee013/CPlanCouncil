# codex-plan-council

`codex-plan-council` is a protocol skill for using Codex as a gate during both planning and execution.

The product is not a helper wrapper. The product is a repeatable protocol with exact commands, explicit review scope, and clear gate outcomes.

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
- `scripts/install-skill.sh`: idempotent installer for Claude Code and OpenCode.
- `scripts/test-install-shape.sh`: installer shape and protocol-doc checks.

## Gate Model

There are two gates:

- `Planning Council`: Codex participates while the plan is being formed.
- `Phase Gate`: every execution phase must be reviewed by Codex before release unless Codex fails for infrastructure reasons and the agent explicitly records `SKIPPED`.

Successful Codex calls must end in exactly one of these labels:

- `CONSENSUS`
- `NEEDS_REVISION`
- `BLOCKED`

`SKIPPED` is not a Codex reply label. It is recorded by the calling agent only when Codex could not complete because of timeout, auth, service, network, or command failure.

If Codex successfully returns `NEEDS_REVISION` or `BLOCKED`, the phase is not skippable.

## Timeout Expectations

Codex can be slow. Treat 10 minutes as the minimum expected waiting time before you suspect a stall.

Timeout is caller-chosen, not protocol-owned. This repo does not prescribe one fixed timeout. If a caller wraps Codex with a timeout and it fires, that enters the `SKIPPED` path rather than counting as a passed gate.

## Planning Council

Create a plan file or equivalent plan artifact, then call Codex with an explicit brief.

First round:

```bash
cat <<'EOF' >/tmp/codex-plan-council-plan.md
You are Codex in a planning council with a primary agent.

Plan file: /absolute/path/to/plan.md

Council Brief:
- Task Type: implementation
- Objective: Ship the agreed work safely.
- Context Recap: Short context Codex needs so it does not start cold.
- Active Rules / Skills: karpathy-guidelines; project AGENTS.md; any relevant skills.
- Plan File Contract: Codex may write review notes into the plan file or return review notes in chat.
- Open Questions / Risks: Known blockers or uncertainties.

Read the plan file and inspect the relevant repository context before judging it.
Reply with exactly one status label: CONSENSUS, NEEDS_REVISION, or BLOCKED.
EOF

codex exec --json --dangerously-bypass-approvals-and-sandbox - < /tmp/codex-plan-council-plan.md
```

Resume a same-theme session when that context is still valuable:

```bash
codex exec resume --json --dangerously-bypass-approvals-and-sandbox <session-id> - < /tmp/codex-plan-council-plan.md
```

## Phase Gate

For every execution phase, the hard boundary is an explicit review payload. A plan file, phase doc, or any other Markdown artifact is useful but optional.

Every phase review must explicitly include:

- `Phase Goal`
- `File Boundary`
- `Review Focus`
- `Verification`

Recommended prompt artifact:

```bash
cat <<'EOF' >/tmp/codex-plan-council-phase.md
Phase Goal:
- Finish the current phase safely.

File Boundary:
- path/to/file_a
- path/to/file_b

Review Focus:
- Behavior regressions in this phase
- Interface or migration impact from this phase
- Only review the listed files and directly necessary context
- Do not expand into unrelated dirty changes outside this phase

Verification:
- <command or evidence>
- <command or evidence>

Optional Context:
- Plan file: /absolute/path/to/plan.md or none
- Phase notes: /absolute/path/to/phase.md or none
- Prior session: <session-id> or none

Reply with exactly one status label: CONSENSUS, NEEDS_REVISION, or BLOCKED.
EOF

codex exec --json --dangerously-bypass-approvals-and-sandbox - < /tmp/codex-plan-council-phase.md
```

Resume the same project/theme session when that context is still helpful:

```bash
codex exec resume --json --dangerously-bypass-approvals-and-sandbox <session-id> - < /tmp/codex-plan-council-phase.md
```

## Optional Commit-Scoped Review

If a phase has already been isolated into a single commit, a commit-scoped review is acceptable:

```bash
codex review --commit <sha> "Review only the changes in this commit for the current phase."
```

`codex review --uncommitted` is not the recommended main path because it can pull unrelated dirty worktree changes into the review. Use it only if that wider scope is actually intended.

## Weak Guidance Artifacts

These artifacts are useful but optional:

- the original plan file
- a phase document
- any Markdown notes that summarize the current phase

If they exist, use them to compress context. If they do not exist, the agent must still provide explicit scope directly in the prompt.

## License

PolyForm Noncommercial License 1.0.0. This project is source-available for non-commercial use only; commercial use requires separate permission.

## Validation

```bash
bash scripts/test-install-shape.sh
bash -n scripts/install-skill.sh scripts/test-install-shape.sh
/usr/bin/python3 /Users/charslee/.codex/skills/.system/skill-creator/scripts/quick_validate.py skills/codex-plan-council
```
