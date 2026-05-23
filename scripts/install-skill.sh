#!/usr/bin/env bash
set -euo pipefail

skill_name="codex-plan-council"

usage() {
  cat <<'EOF'
Install codex-plan-council into a local agent skills directory.

Usage:
  ./scripts/install-skill.sh claude
  ./scripts/install-skill.sh opencode
  ./scripts/install-skill.sh auto

Remote usage:
  curl -fsSL https://raw.githubusercontent.com/charSLee013/CPlanCouncil/master/scripts/install-skill.sh | bash -s -- claude
  curl -fsSL https://raw.githubusercontent.com/charSLee013/CPlanCouncil/master/scripts/install-skill.sh | bash -s -- opencode

Targets:
  claude    -> ~/.claude/skills/codex-plan-council
  opencode  -> ~/.config/opencode/skills/codex-plan-council
  auto      -> installs to detected Claude Code and OpenCode roots; if none exist, installs Claude Code
EOF
}

target="${1:-}"
if [[ -z "$target" ]] || [[ "$target" == "-h" ]] || [[ "$target" == "--help" ]]; then
  usage
  exit 0
fi

script_source="${BASH_SOURCE[0]-}"
if [[ -n "$script_source" ]]; then
  repo_root="$(cd "$(dirname "$script_source")/.." 2>/dev/null && pwd || pwd)"
else
  repo_root="$(pwd)"
fi
src_dir="${repo_root}/skills/${skill_name}"
source_mode="local"

github_owner="${CODEX_PLAN_COUNCIL_OWNER:-charSLee013}"
github_repo="${CODEX_PLAN_COUNCIL_REPO:-CPlanCouncil}"
github_ref="${CODEX_PLAN_COUNCIL_REF:-master}"
tmp_dir=""

cleanup() {
  if [[ -n "$tmp_dir" ]] && [[ -d "$tmp_dir" ]]; then
    rm -rf "$tmp_dir"
  fi
}
trap cleanup EXIT

if [[ ! -f "${src_dir}/SKILL.md" ]]; then
  source_mode="github"
  tmp_dir="$(mktemp -d)"
  archive_path="${tmp_dir}/repo.tar.gz"
  tarball_url="https://codeload.github.com/${github_owner}/${github_repo}/tar.gz/refs/heads/${github_ref}"

  echo "Local skill source not found. Downloading from GitHub..." >&2
  curl -fsSL "$tarball_url" -o "$archive_path"
  tar -xzf "$archive_path" -C "$tmp_dir"
  extracted_root="$(find "$tmp_dir" -mindepth 1 -maxdepth 1 -type d | head -n1)"
  if [[ -z "$extracted_root" ]]; then
    echo "error: failed to extract repository tarball from ${tarball_url}" >&2
    exit 1
  fi

  src_dir="${extracted_root}/skills/${skill_name}"
  if [[ ! -f "${src_dir}/SKILL.md" ]]; then
    echo "error: downloaded repository does not contain ${src_dir}/SKILL.md" >&2
    exit 1
  fi
fi

install_one() {
  local label="$1"
  local dest="$2"
  local parent_dir
  parent_dir="$(dirname "$dest")"

  mkdir -p "$parent_dir"
  rm -rf "$dest"
  cp -R "$src_dir" "$dest"

  if [[ ! -f "${dest}/SKILL.md" ]] || [[ ! -f "${dest}/agents/openai.yaml" ]] || [[ ! -f "${dest}/scripts/plan_council.py" ]]; then
    echo "error: install verification failed for ${label} at ${dest}" >&2
    exit 1
  fi

  echo "Installed ${skill_name} for ${label} at:"
  echo "  ${dest}"
}

installed_any=0
case "$target" in
  claude)
    install_one "claude" "$HOME/.claude/skills/${skill_name}"
    installed_any=1
    ;;
  opencode)
    install_one "opencode" "$HOME/.config/opencode/skills/${skill_name}"
    installed_any=1
    ;;
  auto)
    if [[ -d "$HOME/.claude" ]]; then
      install_one "claude" "$HOME/.claude/skills/${skill_name}"
      installed_any=1
    fi
    if [[ -d "$HOME/.config/opencode" ]]; then
      install_one "opencode" "$HOME/.config/opencode/skills/${skill_name}"
      installed_any=1
    fi
    if [[ "$installed_any" -eq 0 ]]; then
      install_one "claude" "$HOME/.claude/skills/${skill_name}"
      echo "OpenCode not detected. To install it later, run:"
      echo "  bash scripts/install-skill.sh opencode"
    fi
    ;;
  *)
    echo "error: unknown target '$target'" >&2
    usage >&2
    exit 1
    ;;
esac

echo "Source mode:"
echo "  ${source_mode}"
