#!/usr/bin/env bash
# Proves that each of the six validators catches the defect it exists for.
#
# For each planted fault: a fresh copy of the working tree in a temporary
# folder under $TMPDIR, one defect written into it, and the validator that
# owns that defect run on the copy. The fault is caught when the validator
# exits non-zero and prints the expected message; a validator that stays
# green has stopped checking what it claims. A first pass runs all six on an
# untouched copy, which must pass, so no fault is caught by accident.
# Nothing in the repository itself is changed, and nothing is deleted.
#
#   bash tests/test-validators.sh
#   ONLY='rules|counts' bash tests/test-validators.sh   some validators only

set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
WORK="$(mktemp -d)"
PASS=0 FAIL=0

# A copy of the working tree, tracked and untracked files alike, without
# what .gitignore excludes.
copy_tree() {
  local dest
  dest="$(mktemp -d "$WORK/copy.XXXX")"
  ( cd "$ROOT" && git ls-files -z -co --exclude-standard \
      | tar --null --ignore-failed-read -T - -cf - 2>/dev/null ) \
    | tar -xf - -C "$dest"
  printf '%s\n' "$dest"
}

# Replaces exactly one occurrence of a text in a file of the copy, or fails
# the run: a mutation that no longer applies must not pass silently.
replace_once() {  # file old new
  python3 - "$1" "$2" "$3" <<'PY' || { printf 'MUTATION FAILED  %s\n' "$1"; exit 2; }
import sys
path, old, new = sys.argv[1:4]
text = open(path, encoding="utf-8").read()
if text.count(old) != 1:
    sys.exit(1)
open(path, "w", encoding="utf-8").write(text.replace(old, new))
PY
}

append() {  # file text
  printf '%s\n' "$2" >> "$1"
}

# Characters the rules forbid, built at run time so this file never holds them.
EMDASH="$(printf '\342\200\224')"
EMOJI="$(printf '\360\237\232\200')"
TOKEN="gh""p_$(printf 'A%.0s' $(seq 1 36))"

selected() { printf '%s\n' "$1" | grep -qE "^(${ONLY:-.*})$"; }

fault() {  # validator, label, expected message (extended regex), then the mutation as a function name
  local validator="$1" label="$2" expected="$3" mutate="$4" dir out code
  selected "$validator" || return 0
  dir="$(copy_tree)"
  ( cd "$dir" && "$mutate" )
  out="$(cd "$dir" && bash "tests/validate-$validator.sh" 2>&1)"; code=$?
  if [ "$code" -ne 0 ] && printf '%s' "$out" | grep -qE "$expected"; then
    PASS=$((PASS + 1))
  else
    FAIL=$((FAIL + 1))
    printf 'MISSED  %s: %s (exit %s)\n' "$validator" "$label" "$code"
    printf '%s\n' "$out" | tail -3 | sed 's/^/        /'
  fi
}

# Baseline: an untouched copy passes all six.
BASE="$(copy_tree)"
for v in structure rules orchestration plugins model-routing counts; do
  selected "$v" || continue
  if ( cd "$BASE" && bash "tests/validate-$v.sh" >/dev/null 2>&1 ); then
    PASS=$((PASS + 1))
  else
    FAIL=$((FAIL + 1)); printf 'BASELINE FAILED  %s: fix it before planting faults\n' "$v"
  fi
done
[ "$FAIL" -eq 0 ] || { printf '%s passed, %s failed\n' "$PASS" "$FAIL"; exit 1; }

SK=research/research-core

# structure
m_no_critique() { replace_once "$SK/SKILL.md" "Auto-critique" "Self-review"; }
m_wrong_name()  { replace_once "$SK/SKILL.md" "name: research-core" "name: research-kernel"; }
m_no_examples() { mv "$SK/examples" "$SK/examples.off"; }
m_duplicate()   { cp -R "$SK" career/research-core; }
m_no_meta_key() { replace_once "$SK/SKILL.md" "license: MIT" "licence: MIT"; }
fault structure "Auto-critique section removed" "Auto-critique section missing" m_no_critique
fault structure "name differs from the folder" "name field does not match" m_wrong_name
fault structure "examples folder missing" "examples directory missing" m_no_examples
fault structure "two skills share a name" "duplicate skill name" m_duplicate
fault structure "metadata key misspelled" "missing metadata key" m_no_meta_key

# rules
m_emdash() { append README.md "A sentence ${EMDASH} with a forbidden dash."; }
m_emoji()  { append documentation/usage.md "Done ${EMOJI}"; }
m_token()  { append "$SK/resources/notes-planted.md" "token: ${TOKEN}"; }
m_tracked_local() {
  git init -q . && git add -A >/dev/null 2>&1
  printf 'local\n' > CLAUDE.md && git add -f CLAUDE.md
}
fault rules "em dash in prose" "em dash in" m_emdash
fault rules "emoji in a document" "emoji or pictogram" m_emoji
fault rules "credential-shaped string" "credential shaped" m_token
fault rules "local agent file tracked" "must never be versioned" m_tracked_local

# orchestration
PLANS=engineering/dev-skills/engineering-orchestrator/resources/execution-plans.md
m_unknown_step() {
  replace_once "$PLANS" "plan: incident-response -> observability ->" \
    "plan: incident-response -> observatory ->"
}
m_orphan() {
  python3 - "$PLANS" engineering/delivery-skills/delivery-orchestrator/resources/delivery-phases.md <<'PY'
import sys
for p in sys.argv[1:]:
    t = open(p, encoding="utf-8").read()
    open(p, "w", encoding="utf-8").write(t.replace("session-learning", "session-notes"))
PY
}
fault orchestration "a plan names a skill that does not exist" "unknown skill, observatory" m_unknown_step
fault orchestration "a skill in no plan and no phase" "absent from every plan and phase.*session-learning" m_orphan

# plugins
m_bad_json()   { append .claude-plugin/marketplace.json ","; }
m_stale_bundle() { mv plugins/research/skills/research-core plugins/research/skills/research-old; }
fault plugins "marketplace.json is not JSON" "not valid JSON" m_bad_json
fault plugins "a bundle out of sync with its tree" "out of sync" m_stale_bundle

# model-routing
FX=engineering/dev-skills/model-routing/resources/fixtures.json
m_fixture_tier() {
  python3 - "$FX" <<'PY'
import json, sys
p = sys.argv[1]
d = json.load(open(p))
fx = d["base_tier_fixtures"][0]
fx["expected_model_tier"] = "balanced" if fx["expected_model_tier"] != "balanced" else "fast"
json.dump(d, open(p, "w"), indent=2)
PY
}
fault model-routing "a fixture disagrees with the tier table" "expected model tier" m_fixture_tier

# counts
# The real total, read from the trees, so this fault survives a new skill.
TOTAL_NOW=$(find "$ROOT" -path "$ROOT/plugins" -prune -o -name SKILL.md -print | wc -l | tr -d ' ')
m_count() { replace_once README.md "$TOTAL_NOW skills and" "$((TOTAL_NOW + 1)) skills and"; }
fault counts "a documented count drifts" "expected $TOTAL_NOW" m_count

printf '%s passed, %s failed\n' "$PASS" "$FAIL"
[ "$FAIL" -eq 0 ]
