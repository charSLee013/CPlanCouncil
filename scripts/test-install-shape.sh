#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$repo_root"

fail() {
  echo "FAIL: $*" >&2
  exit 1
}

assert_file() {
  [[ -f "$1" ]] || fail "expected file: $1"
}

assert_contains() {
  local pattern="$1"
  local file="$2"
  rg -q "$pattern" "$file" || fail "expected '$pattern' in $file"
}

assert_not_contains() {
  local pattern="$1"
  shift
  if rg -q "$pattern" "$@"; then
    fail "unexpected '$pattern' in $*"
  fi
}

assert_file skills/codex-plan-council/SKILL.md
assert_file skills/codex-plan-council/agents/openai.yaml
assert_file skills/codex-plan-council/scripts/plan_council.py

assert_contains 'npx skills add charSLee013/CPlanCouncil' README.md
assert_contains 'raw.githubusercontent.com/charSLee013/CPlanCouncil/master/scripts/install-skill.sh' README.md
assert_contains 'claude' README.md
assert_contains 'opencode' README.md
assert_contains 'CODEX_PLAN_COUNCIL_OWNER' scripts/install-skill.sh
assert_contains 'CODEX_PLAN_COUNCIL_REPO' scripts/install-skill.sh
assert_contains 'CODEX_PLAN_COUNCIL_REF:-master' scripts/install-skill.sh
assert_contains 'charSLee013' scripts/install-skill.sh
assert_contains 'CPlanCouncil' scripts/install-skill.sh
assert_not_contains 'codex-bin' scripts/install-skill.sh
assert_not_contains 'GITHUB_REPO_TODO|RAW_INSTALLER_TODO|TODO_OWNER|TODO_REPO' README.md scripts/install-skill.sh

tmp_dir="$(mktemp -d)"
trap 'rm -rf "$tmp_dir"' EXIT

HOME="$tmp_dir/home" bash scripts/install-skill.sh claude >"$tmp_dir/install-claude.out"
claude_dest="$tmp_dir/home/.claude/skills/codex-plan-council"
assert_file "$claude_dest/SKILL.md"
assert_file "$claude_dest/agents/openai.yaml"
assert_file "$claude_dest/scripts/plan_council.py"

find "$claude_dest" -type f -print | sed "s#^$claude_dest/##" | sort >"$tmp_dir/claude-files-1"
HOME="$tmp_dir/home" bash scripts/install-skill.sh claude >"$tmp_dir/install-claude-2.out"
find "$claude_dest" -type f -print | sed "s#^$claude_dest/##" | sort >"$tmp_dir/claude-files-2"
cmp "$tmp_dir/claude-files-1" "$tmp_dir/claude-files-2" >/dev/null || fail "claude install is not idempotent"

HOME="$tmp_dir/home" bash scripts/install-skill.sh opencode >"$tmp_dir/install-opencode.out"
opencode_dest="$tmp_dir/home/.config/opencode/skills/codex-plan-council"
assert_file "$opencode_dest/SKILL.md"
assert_file "$opencode_dest/agents/openai.yaml"
assert_file "$opencode_dest/scripts/plan_council.py"

mkdir -p "$tmp_dir/auto-home/.claude" "$tmp_dir/auto-home/.config/opencode"
HOME="$tmp_dir/auto-home" bash scripts/install-skill.sh auto >"$tmp_dir/install-auto.out"
assert_file "$tmp_dir/auto-home/.claude/skills/codex-plan-council/SKILL.md"
assert_file "$tmp_dir/auto-home/.config/opencode/skills/codex-plan-council/SKILL.md"

if bash scripts/install-skill.sh unknown >"$tmp_dir/install-unknown.out" 2>"$tmp_dir/install-unknown.err"; then
  fail "unknown target unexpectedly succeeded"
fi
assert_contains 'unknown target' "$tmp_dir/install-unknown.err"

echo "install shape tests passed"
