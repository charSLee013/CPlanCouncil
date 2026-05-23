---
name: codex-plan-council
description: Use when an agent is building a complex implementation plan, architecture plan, refactor plan, migration plan, or long-horizon task plan and must consult Codex during planning rather than after planning. Triggers when the user asks for Codex to review or battle-test a plan, when multiple skills or project governance rules must be reconciled, when a shared plan file should be iteratively revised, or when Codex resume should preserve planning context across review rounds.
---

# Codex Plan Council

## Overview

Use Codex as a planning partner before the plan is finalized. The primary agent and Codex must work on the same plan file, exchange blockers and revisions, and continue until both sides can state that the plan is specific, minimal, and verifiable.

This is not a hook and not a one-shot review. It is a planning protocol.

## Trigger

Use this skill for:

- multi-file implementation plans
- architecture or migration decisions
- large refactors
- plans involving multiple skills, AGENTS.md, CLAUDE.md, Trellis-like task systems, or other governance constraints
- user requests that say Codex must review, negotiate, battle-test, or reach consensus on a plan

Skip it for small local edits only when Codex would add latency without changing the decision. If skipped, say why.

## Council Protocol

1. Create or locate the plan file before calling Codex.
2. Add a `## Council Brief` section to the plan file with task type, objective, recap, active rules, plan contract, and open risks.
3. Put the active rules Codex must know into the brief: user requirements, relevant skills, AGENTS.md/CLAUDE.md guidance, project governance such as Trellis, plan mode constraints, and permission limits.
4. Ask Codex to read the plan file, inspect relevant files, write necessary review notes or revisions into the plan file, and reply with `CONSENSUS`, `NEEDS_REVISION`, or `BLOCKED`.
5. If Codex reports blockers, update the plan file and send the revised plan back to the same Codex session.
6. Continue the loop until there are no unresolved blockers and both agents agree the plan is concrete, minimal, and verifiable.
7. If the loop stops making progress, report the disagreement to the user with both positions and the evidence behind them.

The plan file is the shared artifact. Do not rely on chat memory alone.

## Council Brief

The plan file must contain this section before calling Codex:

```markdown
## Council Brief

- Task Type: architecture | refactor | migration | long-horizon | implementation
- Objective: <what the plan must achieve>
- Context Recap: <short prior context Codex needs to avoid starting cold>
- Active Rules / Skills: <skills, AGENTS.md, CLAUDE.md, Trellis-like rules, user hard constraints>
- Plan File Contract: <whether Codex may edit this file directly and where to write review notes>
- Open Questions / Risks: <known uncertainty, blockers, or tradeoffs>
```

Do not pass this context through ad hoc command flags. Put it in the plan so both agents share the same source of truth.

## Codex Resume

Prefer `codex exec resume <session-id> -` after the first review round. Do not use `--last` for automation because it can attach to the wrong task.

Track the Codex planning session in a gitignored local state file. The optional helper uses `.codex-plan-council/state.json`.

## Waiting Discipline

Codex review can be slow. Wait at least 5 minutes before treating silence as suspicious, and longer for large plans. Wait for an explicit completion, failure, or blocked signal. Do not start a new Codex session merely because there is no immediate output.

If `codex` is not available on `PATH`, skip the council and say `codex not found; plan council skipped`. Do not claim consensus.

## Optional Helper

Use `scripts/plan_council.py` when command construction or session tracking would be error-prone:

```bash
python3 skills/codex-plan-council/scripts/plan_council.py /path/to/plan.md
```

The helper has no model, binary, state-file, or constraint flags. Those choices are not the product. The product is the plan-file protocol.

## Completion Standard

The council is complete only when:

- the plan file contains the agreed implementation plan
- Codex has no unresolved blockers
- the primary agent has answered or incorporated Codex's concerns
- the plan has concrete verification steps
- the final response states whether consensus was reached and names any remaining risk

Do not proceed to implementation while `NEEDS_REVISION` or `BLOCKED` remains unresolved.
