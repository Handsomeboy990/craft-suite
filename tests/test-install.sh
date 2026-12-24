#!/usr/bin/env bash
# Installer ownership tests, in fresh temporary folders, one per scenario,
# under $TMPDIR: nothing under the real home is read or written, and nothing
# is deleted. Covers the manifest, a foreign skill or agent of the same name,
# a link that must never be written through, the adoption of an install made
# before the manifest, --force, --remove and --antigravity.
#
#   bash tests/test-install.sh

set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
bash "$ROOT/tests/validate-structure.sh" >/dev/null 2>&1 \
  || { printf 'structure invalid, run tests/validate-structure.sh\n'; exit 1; }
export CRAFT_SKIP_STRUCTURE_CHECK=1
WORK="$(mktemp -d)"
MANI=".craft-suite-installed"
PASS=0 FAIL=0

check() {
  if eval "$2"; then PASS=$((PASS + 1)); else FAIL=$((FAIL + 1)); printf 'FAIL  %s\n' "$1"; fi
}

fresh() {
  H="$(mktemp -d "$WORK/scenario.XXXX")"
  SK="$H/skills"; AG="$H/agents"; OTHER="$H/other"
  mkdir -p "$SK" "$AG" "$OTHER/pricing" "$OTHER/agents"
  printf -- '---\nname: project-pricing\ndescription: someone else\n---\n' > "$OTHER/pricing/SKILL.md"
  printf -- '---\nname: qa-engineer\ndescription: someone else\n---\n' > "$OTHER/agents/qa-engineer.md"
}

run() {
  CLAUDE_SKILLS_DIR="$SK" CLAUDE_AGENTS_DIR="$AG" \
  CLAUDE_CONFIG_FILE="$H/c.yaml" CRAFT_ANTIGRAVITY_SKILLS_DIR="$H/ag" \
    bash "$ROOT/install.sh" "$@" >> "$H/out" 2>&1
}

# A fresh install records what it put there.
fresh
run --skill project-pricing --no-agents
check "fresh install copies the skill" '[ -f "$SK/project-pricing/SKILL.md" ] && [ ! -L "$SK/project-pricing" ]'
check "fresh install records it" 'grep -qx project-pricing "$SK/$MANI"'
run --skill project-pricing --no-agents
check "a second install keeps one line per entry" '[ "$(grep -cx project-pricing "$SK/$MANI")" = 1 ]'

# A link of the same name belongs to someone else: left alone, never written through.
fresh
ln -s "$OTHER/pricing" "$SK/project-pricing"
ln -s "$OTHER/agents/qa-engineer.md" "$AG/qa-engineer.md"
run --skill project-pricing --no-agents
run --agents
check "a foreign skill link is kept" '[ -L "$SK/project-pricing" ]'
check "the foreign skill is untouched" 'grep -q "someone else" "$OTHER/pricing/SKILL.md"'
check "a foreign agent link is kept" '[ -L "$AG/qa-engineer.md" ]'
check "the foreign agent is not written through" 'grep -q "someone else" "$OTHER/agents/qa-engineer.md"'
check "the skipped entries are reported" 'grep -q "left alone.*project-pricing" "$H/out" && grep -q "left alone.*qa-engineer.md" "$H/out"'
check "a skipped entry is not recorded" '! grep -qx project-pricing "$SK/$MANI" 2>/dev/null'
check "other agents still install" '[ -f "$AG/final-verifier.md" ] && grep -qx final-verifier.md "$AG/$MANI"'

# A link to an identical copy of one of ours, as another suite vendors it,
# is still that suite's file: kept, and not written through.
fresh
cp "$ROOT/agents/core/checkup.md" "$OTHER/agents/checkup.md"
printf 'vendored\n' >> "$OTHER/agents/checkup.md"
cp "$ROOT/agents/core/checkup.md" "$OTHER/agents/checkup-same.md"
ln -s "$OTHER/agents/checkup-same.md" "$AG/checkup.md"
run --agents
check "a link to an identical copy is kept" '[ -L "$AG/checkup.md" ]'
check "a link to an identical copy is not recorded" '! grep -qx checkup.md "$AG/$MANI"'

# A real folder of the same name with other content is someone else's too.
fresh
cp -R "$OTHER/pricing" "$SK/project-pricing"
run --skill project-pricing --no-agents
check "a foreign real folder is kept" 'grep -q "someone else" "$SK/project-pricing/SKILL.md"'

# A copy made by an earlier installer, before the manifest, is adopted.
fresh
cp -R "$ROOT/engineering/delivery-skills/project-pricing" "$SK/project-pricing"
printf 'stale\n' > "$SK/project-pricing/stale.txt"
run --skill project-pricing --no-agents
check "an earlier copy is replaced" '[ ! -e "$SK/project-pricing/stale.txt" ] && [ -f "$SK/project-pricing/SKILL.md" ]'
check "an earlier copy is recorded" 'grep -qx project-pricing "$SK/$MANI"'

# --force replaces the link itself, still without writing through it.
fresh
ln -s "$OTHER/pricing" "$SK/project-pricing"
ln -s "$OTHER/agents/qa-engineer.md" "$AG/qa-engineer.md"
run --skill project-pricing --no-agents --force
run --agents --force
check "--force replaces a foreign skill link with a copy" '[ ! -L "$SK/project-pricing" ] && grep -q "^name: project-pricing" "$SK/project-pricing/SKILL.md"'
check "--force leaves the link target untouched" 'grep -q "someone else" "$OTHER/pricing/SKILL.md"'
check "--force replaces a foreign agent link" '[ ! -L "$AG/qa-engineer.md" ] && grep -qx qa-engineer.md "$AG/$MANI"'
check "--force never writes through an agent link" 'grep -q "someone else" "$OTHER/agents/qa-engineer.md"'

# --remove removes only what it owns.
fresh
run --skill project-pricing --no-agents
ln -s "$OTHER/pricing" "$SK/session-learning"
run --skill project-pricing session-learning --no-agents --remove
check "--remove removes an owned skill" '[ ! -e "$SK/project-pricing" ]'
check "--remove forgets it" '! grep -qx project-pricing "$SK/$MANI"'
check "--remove keeps a foreign one" '[ -L "$SK/session-learning" ]'
check "--remove reports it" 'grep -q "left alone.*session-learning" "$H/out"'

# --antigravity installs skills in its own folder, and no agent.
fresh
run --skill project-pricing --antigravity
check "--antigravity installs in its folder" '[ -f "$H/ag/project-pricing/SKILL.md" ] && grep -qx project-pricing "$H/ag/$MANI"'
check "--antigravity leaves the default folder alone" '[ ! -e "$SK/project-pricing" ]'
check "--antigravity installs no agent" '[ -z "$(ls -A "$AG")" ]'
run --agents --antigravity
check "--antigravity --agents still installs no agent" '[ -z "$(ls -A "$AG")" ]'

printf '%s passed, %s failed\n' "$PASS" "$FAIL"
[ "$FAIL" -eq 0 ]
