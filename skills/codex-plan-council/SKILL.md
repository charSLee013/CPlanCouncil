---
name: codex-plan-council
description: Use when an agent needs Codex to gate planning or execution phases with explicit scope, exact review focus, and repeatable command patterns rather than ad hoc review prompts.
---

# Codex Plan Council

## Overview

Use Codex as a gate, not just as a one-shot reviewer.

This protocol covers:

- `Planning Council`: Codex participates while the plan is being formed.
- `Phase Gate`: Codex reviews each execution phase before release.

The product is a protocol plus exact command patterns. Do not turn this back into a helper-wrapper workflow.

## Trigger

Use this skill when:

- a complex plan must be battle-tested before implementation
- an execution phase must be reviewed before release
- multiple rules, skills, or repo constraints must be reconciled
- an agent needs a narrow scoped review instead of a broad worktree review
- the user explicitly wants Codex to gate, review, or approve a phase

Skip only when Codex would clearly add no value and the user accepts skipping. If skipped, say why.

## Gate Outcomes

Successful Codex calls must end in exactly one of these labels:

- `CONSENSUS`
- `NEEDS_REVISION`
- `BLOCKED`

`SKIPPED` is not a Codex reply label. It is recorded by the calling agent only when Codex cannot complete because of timeout, auth, service, network, or command failure.

If Codex successfully returns `NEEDS_REVISION` or `BLOCKED`, do not skip that result.

## Waiting Discipline

Codex can be slow. Treat 10 minutes as the minimum expected waiting time before you suspect a stall.

Timeout is caller-chosen, not protocol-owned. If a caller wraps Codex with a timeout and it fires, record `SKIPPED`; do not pretend the gate passed.

## Planning Council

1. Create or locate a plan artifact.
2. Add or prepare a planning brief with task type, objective, context recap, active rules, plan file contract, and open risks.
3. Ask Codex to read the plan and relevant repo context before judging it.
4. Require exactly one reply label: `CONSENSUS`, `NEEDS_REVISION`, or `BLOCKED`.
5. If context continuity matters and the project/theme is still the same, prefer `codex exec resume <session-id> -`.
6. If old context is likely to pollute review, start a new session instead.

Recommended first-round command pattern:

```bash
codex exec --json --dangerously-bypass-approvals-and-sandbox -
```

Recommended resume command pattern:

```bash
codex exec resume --json --dangerously-bypass-approvals-and-sandbox <session-id> -
```

## Phase Gate

Every execution phase must give Codex an explicit hard boundary. A phase doc is weak guidance only. A plan file is useful but optional. The hard boundary is the review payload itself.

Every phase review must explicitly include:

- `Phase Goal`
- `File Boundary`
- `Review Focus`
- `Verification`

Optional context:

- plan file
- phase notes
- prior session id

The review payload must explicitly tell Codex to stay within the listed scope and not expand into unrelated dirty changes.

Prefer `codex exec` with a scoped prompt artifact for the main path. Use session resume only when the same project/theme context is still helpful.

## Review Scope Rule

`codex review --uncommitted` is not the recommended main path because it can pull unrelated dirty worktree changes into the review.

Use `codex review --commit <sha>` only when a phase has already been isolated into a single commit and commit scope is the intended boundary.

Do not rely on natural-language vagueness alone when the phase boundary matters. The file list and review focus must be explicit.

## Completion Standard

The gate is complete only when one of these is true:

- Codex returned `CONSENSUS`
- Codex returned `NEEDS_REVISION` or `BLOCKED` and the agent is still working the issue
- the agent explicitly recorded `SKIPPED` because Codex could not complete for infrastructure reasons

Do not describe a phase as approved if the actual outcome was `SKIPPED`.
