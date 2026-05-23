import importlib.util
import json
from pathlib import Path


SCRIPT_PATH = (
    Path(__file__).resolve().parents[1]
    / "skills"
    / "codex-plan-council"
    / "scripts"
    / "plan_council.py"
)
SPEC = importlib.util.spec_from_file_location("plan_council", SCRIPT_PATH)
plan_council = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(plan_council)


VALID_PLAN = """# Plan

## Council Brief

- Task Type: architecture
- Objective: Design the migration plan.
- Context Recap: Existing Python service is being ported to Rust.
- Active Rules / Skills: karpathy-guidelines; project AGENTS.md.
- Plan File Contract: Codex may write review notes into this plan.
- Open Questions / Risks: FFI boundary and rollback path.

## Draft Plan

1. Inspect current entrypoints.
"""


def test_missing_codex_skips_before_plan_or_state_work(monkeypatch, tmp_path, capsys):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(plan_council.shutil, "which", lambda name: None)

    exit_code = plan_council.main(["missing-plan.md"])

    assert exit_code == 0
    assert "codex not found; plan council skipped" in capsys.readouterr().out
    assert not (tmp_path / ".codex-plan-council").exists()


def test_missing_council_brief_rejects_before_codex_call(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(plan_council.shutil, "which", lambda name: "/usr/bin/codex")
    plan_file = tmp_path / "plan.md"
    plan_file.write_text("# Plan\n\nNo brief yet.\n", encoding="utf-8")

    exit_code = plan_council.main([str(plan_file)])

    assert exit_code == 2
    assert not (tmp_path / ".codex-plan-council").exists()


def test_build_prompt_uses_council_brief_and_task_type(tmp_path):
    plan_file = tmp_path / "plan.md"
    plan_file.write_text(VALID_PLAN, encoding="utf-8")

    brief = plan_council.parse_council_brief(plan_file)
    prompt = plan_council.build_prompt(plan_file, brief, round_number=2)

    assert str(plan_file.resolve()) in prompt
    assert "Task Type: architecture" in prompt
    assert "Existing Python service is being ported to Rust" in prompt
    assert "karpathy-guidelines" in prompt
    assert "review architecture boundaries" in prompt
    assert "Do not treat this as a one-shot review" in prompt


def test_command_is_fixed_and_resumes_known_session(tmp_path):
    plan_file = tmp_path / "plan.md"
    state = plan_council.CouncilState(
        plan_path=plan_file,
        session_id="019e0000-1111-7222-8333-abcdefabcdef",
    )

    command = plan_council.build_codex_command(state)

    assert command == [
        "codex",
        "exec",
        "resume",
        "--json",
        "--dangerously-bypass-approvals-and-sandbox",
        "019e0000-1111-7222-8333-abcdefabcdef",
        "-",
    ]


def test_run_waits_without_timeout_and_saves_session(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(plan_council.shutil, "which", lambda name: "/usr/bin/codex")
    plan_file = tmp_path / "plan.md"
    plan_file.write_text(VALID_PLAN, encoding="utf-8")
    calls = []

    def fake_run(command, **kwargs):
        calls.append((command, kwargs))

        class Result:
            returncode = 0
            stdout = json.dumps({"type": "thread.started", "thread_id": "019e-session"}) + "\n"
            stderr = ""

        return Result()

    monkeypatch.setattr(plan_council.subprocess, "run", fake_run)

    exit_code = plan_council.main([str(plan_file)])

    assert exit_code == 0
    assert calls[0][0] == [
        "codex",
        "exec",
        "--json",
        "--dangerously-bypass-approvals-and-sandbox",
        "-",
    ]
    assert "timeout" not in calls[0][1]
    state = json.loads((tmp_path / ".codex-plan-council" / "state.json").read_text())
    entry = state["sessions"][str(plan_file.resolve())]
    assert entry["session_id"] == "019e-session"
    assert entry["round_number"] == 1


def test_skill_documents_minimum_five_minute_wait():
    skill_text = (SCRIPT_PATH.parents[1] / "SKILL.md").read_text(encoding="utf-8")

    assert "at least 5 minutes" in skill_text
