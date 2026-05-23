#!/usr/bin/env python3
import argparse
import json
import shutil
import subprocess
from pathlib import Path


STATE_FILE = Path(".codex-plan-council/state.json")
REQUIRED_BRIEF_FIELDS = (
    "Task Type",
    "Objective",
    "Context Recap",
    "Active Rules / Skills",
    "Plan File Contract",
    "Open Questions / Risks",
)


class CouncilState:
    def __init__(self, plan_path, session_id=None, round_number=0):
        self.plan_path = Path(plan_path)
        self.session_id = session_id
        self.round_number = int(round_number)


def _plan_key(plan_path):
    return str(Path(plan_path).resolve())


def load_state(state_file, plan_path):
    state_path = Path(state_file)
    if not state_path.exists():
        return CouncilState(plan_path=plan_path)

    payload = json.loads(state_path.read_text(encoding="utf-8"))
    entry = payload.get("sessions", {}).get(_plan_key(plan_path), {})
    return CouncilState(
        plan_path=plan_path,
        session_id=entry.get("session_id"),
        round_number=entry.get("round_number", 0),
    )


def save_state(state_file, state):
    state_path = Path(state_file)
    payload = {"sessions": {}}
    if state_path.exists():
        payload = json.loads(state_path.read_text(encoding="utf-8"))
        payload.setdefault("sessions", {})

    payload["sessions"][_plan_key(state.plan_path)] = {
        "session_id": state.session_id,
        "round_number": state.round_number,
    }
    state_path.parent.mkdir(parents=True, exist_ok=True)
    state_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


class BriefError(ValueError):
    pass


def parse_council_brief(plan_path):
    text = Path(plan_path).read_text(encoding="utf-8")
    marker = "## Council Brief"
    if marker not in text:
        raise BriefError("Missing required section: ## Council Brief")

    brief_text = text.split(marker, 1)[1]
    if "\n## " in brief_text:
        brief_text = brief_text.split("\n## ", 1)[0]

    fields = {}
    for line in brief_text.splitlines():
        stripped = line.strip()
        if not stripped.startswith("- ") or ":" not in stripped:
            continue
        key, value = stripped[2:].split(":", 1)
        fields[key.strip()] = value.strip()

    missing = [field for field in REQUIRED_BRIEF_FIELDS if not fields.get(field)]
    if missing:
        raise BriefError("Council Brief missing field(s): " + ", ".join(missing))
    return fields


def task_guidance(task_type):
    normalized = task_type.lower()
    if "architecture" in normalized:
        return "review architecture boundaries, ownership, data flow, reversibility, and whether the plan is simpler than the alternatives."
    if "refactor" in normalized:
        return "review behavior preservation, blast radius, migration steps, and whether each changed line traces to the goal."
    if "migration" in normalized:
        return "review compatibility, rollout order, fallback path, state changes, and verification gates."
    if "long" in normalized or "horizon" in normalized:
        return "review milestones, durable state, resume points, evidence capture, and stop conditions."
    return "review task-specific risks, missing context, simplicity, and verification gates."


def build_prompt(plan_path, brief, round_number):
    return f"""You are Codex in a planning council with a primary agent.

Plan file: {Path(plan_path).resolve()}
Council round {round_number}

Council Brief:
- Task Type: {brief["Task Type"]}
- Objective: {brief["Objective"]}
- Context Recap: {brief["Context Recap"]}
- Active Rules / Skills: {brief["Active Rules / Skills"]}
- Plan File Contract: {brief["Plan File Contract"]}
- Open Questions / Risks: {brief["Open Questions / Risks"]}

For this task type, {task_guidance(brief["Task Type"])}

Read the plan file and inspect the relevant repository context before judging it.
If the plan has blockers, missing steps, weak assumptions, or violates the known constraints, update the plan file with concrete review notes or revised plan text.
Reply with exactly one status label: CONSENSUS, NEEDS_REVISION, or BLOCKED.

Do not treat this as a one-shot review. If the plan needs work, continue the council loop by naming the blockers that must be resolved before implementation.
Evaluate the plan against simplicity, specificity, project rules, active skills, and verifiable tests.
"""


def build_codex_command(state):
    command = ["codex", "exec"]
    if state.session_id:
        command.append("resume")
    command.append("--json")
    command.append("--dangerously-bypass-approvals-and-sandbox")
    if state.session_id:
        command.append(state.session_id)
    command.append("-")
    return command


def extract_session_id(jsonl_output):
    for line in jsonl_output.splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") == "thread.started":
            return event.get("thread_id") or event.get("session_id") or event.get("id")
        if event.get("thread_id"):
            return event["thread_id"]
    return None


def run_codex(command, prompt):
    return subprocess.run(command, input=prompt, text=True, capture_output=True, check=False)


def command_run(args):
    if shutil.which("codex") is None:
        print("codex not found; plan council skipped")
        return 0

    plan_path = Path(args.plan).resolve()
    if not plan_path.exists():
        raise SystemExit(f"Plan file does not exist: {plan_path}")

    try:
        brief = parse_council_brief(plan_path)
    except BriefError as error:
        print(str(error))
        return 2

    state = load_state(STATE_FILE, plan_path)
    next_round = state.round_number + 1
    prompt = build_prompt(plan_path, brief, next_round)
    command = build_codex_command(state)

    result = run_codex(command, prompt)
    if result.stdout:
        print(result.stdout, end="")
    if result.stderr:
        print(result.stderr, end="")
    if result.returncode != 0:
        return result.returncode

    session_id = extract_session_id(result.stdout) or state.session_id
    save_state(
        STATE_FILE,
        CouncilState(plan_path=plan_path, session_id=session_id, round_number=next_round),
    )
    return 0


def build_parser():
    parser = argparse.ArgumentParser(description="Run a Codex plan council review loop.")
    parser.add_argument("plan", help="Plan file shared by the council.")
    parser.set_defaults(func=command_run)
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
