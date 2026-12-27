#!/usr/bin/env bash
# Verifies that the counts written in the documentation match the real counts
# on disk, and fails on drift.
#
# The trees are the source of truth: this script counts SKILL.md files and
# agent definitions, then checks the places where those counts are written by
# hand against what it found. A number that fell behind, a per-tree total that
# no longer sums, an agent-group count left at an old value: all of that class
# of error is caught here instead of by a reader months later.
#
# What it checks: the structured count locations, the tree diagrams, the
# category tables, the installer menus, the totals, the plugin tables, the
# per-scope installation table, the count written in words at the top of each
# category index, and the agent totals whether written as a figure or in words.
# It does not try to parse every prose sentence. What it does check, it checks
# exactly.
#
#   bash tests/validate-counts.sh
set -u

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ERRORS=0

fail() { printf 'ERROR   %s\n' "$1"; ERRORS=$((ERRORS + 1)); }

# --------------------------------------------------------------------------
# Canonical counts, from the filesystem.
# --------------------------------------------------------------------------

skills_in() {
  find "$ROOT/$1" -name SKILL.md -not -path '*/node_modules/*' 2>/dev/null | wc -l | tr -d ' '
}
agents_in() {
  ls "$ROOT/agents/$1"/*.md 2>/dev/null \
    | grep -vE '/(README|handoff-protocol)\.md$' | wc -l | tr -d ' '
}

WRITING=$(skills_in writing)
DOCUMENTS=$(skills_in documents)
SECURITY=$(skills_in security)
RESEARCH=$(skills_in research)
CAREER=$(skills_in career)
OPPORTUNITY=$(skills_in opportunity)
GROWTH=$(skills_in growth)
MEDIA=$(skills_in media)
SHARED=$(skills_in shared)

DEV=$(skills_in engineering/dev-skills)
DELIV=$(skills_in engineering/delivery-skills)
DEVOPS=$(skills_in engineering/devops-skills)
ENG=$((DEV + DELIV + DEVOPS))

COMM=$(skills_in documents/communication)

SECDEV=$(skills_in security/secure-development)
SECASSURE=$(skills_in security/security-assurance)

TOTAL=$(find "$ROOT" -name SKILL.md -not -path "*/plugins/*" \
  -not -path '*/node_modules/*' | wc -l | tr -d ' ')

AG_CORE=$(agents_in core)
AG_DEV=$(agents_in development)
AG_DESIGN=$(agents_in design)
AG_SEC=$(agents_in security)
AG_TEST=$(agents_in testing)
AG_DOC=$(agents_in documentation)
AG_OPS=$(agents_in devops)
AG_RES=$(agents_in research)
AG_COMMS=$(agents_in communication)
AG_MEDIA=$(agents_in media)
AGENTS=$(ls "$ROOT"/agents/*/*.md 2>/dev/null \
  | grep -vE '/(README|handoff-protocol)\.md$' | wc -l | tr -d ' ')

printf 'Real counts: %s skills total, %s agents total.\n' "$TOTAL" "$AGENTS"
printf '  trees: writing %s, documents %s, engineering %s, security %s, research %s, career %s, opportunity %s, media %s, growth %s, shared %s\n' \
  "$WRITING" "$DOCUMENTS" "$ENG" "$SECURITY" "$RESEARCH" "$CAREER" "$OPPORTUNITY" "$MEDIA" "$GROWTH" "$SHARED"
printf '  engineering: dev-skills %s, delivery-skills %s, devops-skills %s\n' "$DEV" "$DELIV" "$DEVOPS"
printf '  agents: core %s, development %s, design %s, security %s, testing %s, documentation %s, devops %s, research %s, communication %s, media %s\n\n' \
  "$AG_CORE" "$AG_DEV" "$AG_DESIGN" "$AG_SEC" "$AG_TEST" "$AG_DOC" "$AG_OPS" \
  "$AG_RES" "$AG_COMMS" "$AG_MEDIA"

# The engineering total must be the sum of its categories, or the docs cannot
# be right no matter what they say.
[ "$ENG" -eq "$((DEV + DELIV + DEVOPS))" ] \
  || fail "engineering total $ENG does not equal dev+delivery+devops"

# --------------------------------------------------------------------------
# check <file> <expected> <line-selector-ERE> <label> [extractor-PCRE]
#
# Selects every line matching the ERE, extracts a number from each (the first
# integer by default, or the PCRE match when given), and fails on any number
# that is not <expected>, or when the selector matches nothing at all (which
# means the counted phrase was reworded and this check needs updating).
# --------------------------------------------------------------------------
check() {
  local rel="$1" expected="$2" sel="$3" label="$4" ext="${5:-[0-9]+}"
  local file="$ROOT/$rel" matches lineno text num
  [ -f "$file" ] || { fail "$rel: file missing ($label)"; return; }
  matches="$(grep -nE "$sel" "$file" 2>/dev/null)"
  if [ -z "$matches" ]; then
    fail "$rel: no line matched for '$label' (selector reworded? update the check)"
    return
  fi
  while IFS= read -r ml; do
    [ -n "$ml" ] || continue
    lineno="${ml%%:*}"; text="${ml#*:}"
    num="$(printf '%s' "$text" | grep -oP "$ext" | head -1)"
    if [ -z "$num" ]; then
      fail "$rel:$lineno: no number found for '$label'"
    elif [ "$num" != "$expected" ]; then
      fail "$rel:$lineno: '$label' is $num, expected $expected  ->$text"
    fi
  done <<< "$matches"
}

# --------------------------------------------------------------------------
# Totals.
# --------------------------------------------------------------------------
check README.md          "$TOTAL"  '[0-9]+ skills and [0-9]+ agents'  "README total skills"
check README.md          "$AGENTS" 'skills and [0-9]+ agents'         "README total agents"  '(?<=and )[0-9]+(?= agents)'
check README.fr.md       "$TOTAL"  '[0-9]+ skills et [0-9]+ agents'   "README.fr total skills"
check README.fr.md       "$AGENTS" 'skills et [0-9]+ agents'          "README.fr total agents" '(?<=et )[0-9]+(?= agents)'
check AGENTS.md          "$TOTAL"  '[0-9]+ skills and [0-9]+ agents'  "AGENTS total skills"
check documentation/architecture.md "$TOTAL" 'library of [0-9]+ skills' "architecture total skills"
check documentation/overview.md "$TOTAL" '^[0-9]+ skills and [0-9]+ agents\. Not prompts' "overview total skills"
check documentation/overview.md "$AGENTS" '^[0-9]+ skills and [0-9]+ agents\. Not prompts' "overview total agents" '(?<=and )[0-9]+(?= agents)'
check documentation/overview.fr.md "$AGENTS" '^[0-9]+ skills et [0-9]+ agents\. Pas des prompts' "overview.fr total agents" '(?<=et )[0-9]+(?= agents)'
check README.md          "$TOTAL"  'install.sh --all +# or everything' "README install --all skills"
check README.md          "$AGENTS" 'install.sh --all +# or everything' "README install --all agents" '[0-9]+(?= agents)'
check README.md          "$AGENTS" 'ships [0-9]+ of the [0-9]+ agents' "README engineering share of agents" '(?<=of the )[0-9]+'
check README.fr.md       "$AGENTS" 'embarque [0-9]+ des [0-9]+ agents' "README.fr engineering share of agents" '(?<=des )[0-9]+'
check README.md          "$AGENTS" '^\| The [0-9]+ agents \|'           "README next-steps agents"
check README.fr.md       "$AGENTS" '^\| Les [0-9]+ agents \|'           "README.fr next-steps agents"
check install.sh         "$AGENTS" '^#   bash install.sh --(all|agents) ' "install.sh usage agent total" '[0-9]+(?= agents)'
check documentation/overview.fr.md "$TOTAL" '^[0-9]+ skills et [0-9]+ agents\. Pas des prompts' "overview.fr total skills"
check documentation/skills-guide.md "$TOTAL" 'Directory of the [0-9]+ skills' "skills-guide total skills"
# The guide's section headings carry each tree's count; they drifted once,
# unchecked, by two skills.
G=documentation/skills-guide.md
check "$G" "$WRITING"     '^## writing, [0-9]+ skills'     "$G writing heading"
check "$G" "$DOCUMENTS"   '^## documents, [0-9]+ skills'   "$G documents heading"
check "$G" "$ENG"         '^## engineering, [0-9]+ skills' "$G engineering heading"
check "$G" "$DEV"         '^### dev-skills, [0-9]+'        "$G dev-skills heading"
check "$G" "$DELIV"       '^### delivery-skills, [0-9]+'   "$G delivery-skills heading"
check "$G" "$DEVOPS"      '^### devops-skills, [0-9]+'     "$G devops-skills heading"
check "$G" "$SECURITY"    '^## security, [0-9]+ skills'    "$G security heading"
check "$G" "$RESEARCH"    '^## research, [0-9]+ skills'    "$G research heading"
check "$G" "$CAREER"      '^## career, [0-9]+ skills'      "$G career heading"
check "$G" "$OPPORTUNITY" '^## opportunity, [0-9]+ skills' "$G opportunity heading"
check "$G" "$MEDIA"       '^## media, [0-9]+ skills'       "$G media heading"
check "$G" "$GROWTH"      '^## growth, [0-9]+ skills'      "$G growth heading"
check "$G" "$SHARED"      '^## shared, [0-9]+ skills'      "$G shared heading"
check AGENTS.md          "$AGENTS" 'skills and [0-9]+ agents'         "AGENTS total agents"  '(?<=and )[0-9]+(?= agents)'

# --------------------------------------------------------------------------
# overview.md and overview.fr.md: the ASCII tree diagram.
# --------------------------------------------------------------------------
for f in documentation/overview.md documentation/overview.fr.md; do
  check "$f" "$SHARED"      'shared/ +[0-9]'      "$f shared diagram"
  check "$f" "$WRITING"     'writing/ +[0-9]'     "$f writing diagram"
  check "$f" "$DOCUMENTS"   'documents/ +[0-9]'   "$f documents diagram"
  check "$f" "$ENG"         'engineering/ +[0-9]' "$f engineering diagram"
  check "$f" "$AGENTS"      'agents/ +[0-9]'      "$f agents diagram"
  check "$f" "$SECURITY"    'security/ +[0-9]'    "$f security diagram"
  check "$f" "$RESEARCH"    'research/ +[0-9]'    "$f research diagram"
  check "$f" "$CAREER"      'career/ +[0-9]'      "$f career diagram"
  check "$f" "$OPPORTUNITY" 'opportunity/ +[0-9]' "$f opportunity diagram"
  check "$f" "$MEDIA"       'media/ +[0-9]' "$f media diagram"
  check "$f" "$GROWTH"      'growth/ +[0-9]' "$f growth diagram"
done

# --------------------------------------------------------------------------
# Category tables: | name | N | ... . Present in overview and overview.fr (the
# tree sections), installation and engineering/README.
# --------------------------------------------------------------------------
for f in documentation/overview.md documentation/overview.fr.md documentation/installation.md; do
  check "$f" "$DEV"       'dev-skills.*\| [0-9]+ \|'         "$f dev-skills row"
  check "$f" "$DELIV"     'delivery-skills.*\| [0-9]+ \|'    "$f delivery-skills row"
  check "$f" "$DEVOPS"    'devops-skills.*\| [0-9]+ \|'      "$f devops-skills row"
done
for f in documentation/overview.md documentation/overview.fr.md documentation/installation.md; do
  check "$f" "$SECDEV"    'secure-development.*\| [0-9]+ \|' "$f secure-development row"
  check "$f" "$SECASSURE" 'security-assurance.*\| [0-9]+ \|'  "$f security-assurance row"
done

# The documents category added by ADR 0006. Its name is unique to the tree, so
# its rows can be selected without colliding with the agent groups.
for f in documentation/overview.md documentation/overview.fr.md documentation/installation.md documents/README.md; do
  check "$f" "$COMM"      'communication.*\| [0-9]+ \|'      "$f communication row"
done

check engineering/README.md "$DEV"    'dev-skills.*\| [0-9]+ \|'      "engineering/README dev-skills row"
check engineering/README.md "$DELIV"  'delivery-skills.*\| [0-9]+ \|' "engineering/README delivery-skills row"
check engineering/README.md "$DEVOPS" 'devops-skills.*\| [0-9]+ \|'   "engineering/README devops-skills row"
check engineering/README.md "$ENG"    '[0-9]+ skills in three categories' "engineering/README engineering total"
check engineering/README.md "$AGENTS" 'specialised agents'            "engineering/README agent total"

# --------------------------------------------------------------------------
# architecture.md: the ASCII tree diagram. It carries both a skills diagram and
# an agent-group diagram, so tokens like `core/`, `security/`, `documentation/`
# and `development/` appear twice with different meanings. Only the unambiguous
# tokens are checked here; the security tree line is disambiguated from the
# agents/security group by requiring the " skills" suffix the tree line carries.
# The per-group agent counts live only in this colliding diagram and are left
# out; the agents total is checked, and it is unambiguous.
# --------------------------------------------------------------------------
A=documentation/architecture.md
check "$A" "$ENG"       'engineering/ +[0-9]'          "architecture engineering"
check "$A" "$DEV"       'dev-skills/ +[0-9]'           "architecture dev-skills"
check "$A" "$DELIV"     'delivery-skills/ +[0-9]'      "architecture delivery-skills"
check "$A" "$DEVOPS"    'devops-skills/ +[0-9]'        "architecture devops-skills"
check "$A" "$SECURITY"  'security/ +[0-9]+ skills'     "architecture security tree"
check "$A" "$SECDEV"    'secure-development/ +[0-9]'   "architecture secure-development"
check "$A" "$SECASSURE" 'security-assurance/ +[0-9]'   "architecture security-assurance"
# communication/ is both a documents category and, since ADR 0006, an agent
# group, so the skills line is read inside the documents/ block only.
ARCH_COMM="$(awk '/^├── documents\//{p=1; next} /^├── /{p=0} p && /communication\/ +[0-9]/' \
  "$ROOT/$A" | grep -oE '[0-9]+' | head -1)"
if [ -z "$ARCH_COMM" ]; then
  fail "$A: no communication/ line in the documents/ block (diagram reworded? update the check)"
elif [ "$ARCH_COMM" != "$COMM" ]; then
  fail "$A: 'architecture communication' is $ARCH_COMM, expected $COMM"
fi
check "$A" "$AGENTS"    'agents/ +[0-9]'               "architecture agents total"

# --------------------------------------------------------------------------
# Installer menu. It lives in installation.md only: the overviews link there
# instead of repeating it.
# --------------------------------------------------------------------------
# The menu lines begin with a list number (1), 2), ...), so the count is the
# integer immediately before " skills", not the first integer on the line.
MENU='[0-9]+(?= skills)'
for f in documentation/installation.md; do
  check "$f" "$WRITING"     'Creative writing +[0-9]+ skills'       "$f menu writing"       "$MENU"
  check "$f" "$DOCUMENTS"   'Professional documents +[0-9]+ skills' "$f menu documents"     "$MENU"
  check "$f" "$ENG"         'Software engineering +[0-9]+ skills'   "$f menu engineering"   "$MENU"
  check "$f" "$SECURITY"    'Cybersecurity +[0-9]+ skills'          "$f menu security"      "$MENU"
  check "$f" "$RESEARCH"    'Research +[0-9]+ skills'               "$f menu research"      "$MENU"
  check "$f" "$CAREER"      'Career +[0-9]+ skills'                 "$f menu career"        "$MENU"
  check "$f" "$OPPORTUNITY" 'Opportunity +[0-9]+ skills'            "$f menu opportunity"   "$MENU"
  check "$f" "$MEDIA"       'Media +[0-9]+ skills'            "$f menu media"   "$MENU"
  check "$f" "$GROWTH"      'Growth +[0-9]+ skills'           "$f menu growth"  "$MENU"
  check "$f" "$TOTAL"       'Everything +[0-9]+ skills'             "$f menu everything"    "$MENU"
done

# --------------------------------------------------------------------------
# check_nth <file> <expected> <selector-ERE> <n> <label>
#
# Same as check, but takes the Nth integer on the matching line. A table row
# that carries two counts, a tree count and a bundle count, needs this.
# --------------------------------------------------------------------------
check_nth() {
  local rel="$1" expected="$2" sel="$3" n="$4" label="$5"
  local file="$ROOT/$rel" matches lineno text num
  [ -f "$file" ] || { fail "$rel: file missing ($label)"; return; }
  matches="$(grep -nE "$sel" "$file" 2>/dev/null)"
  if [ -z "$matches" ]; then
    fail "$rel: no line matched for '$label' (selector reworded? update the check)"
    return
  fi
  while IFS= read -r ml; do
    [ -n "$ml" ] || continue
    lineno="${ml%%:*}"; text="${ml#*:}"
    num="$(printf '%s' "$text" | grep -oE '[0-9]+' | sed -n "${n}p")"
    if [ -z "$num" ]; then
      fail "$rel:$lineno: fewer than $n numbers on the line for '$label'"
    elif [ "$num" != "$expected" ]; then
      fail "$rel:$lineno: '$label' is $num, expected $expected  ->$text"
    fi
  done <<< "$matches"
}

# --------------------------------------------------------------------------
# Counts written in words.
#
# "Fifty four skills" and "Eight skills" are exactly where drift went unnoticed,
# because no check reads prose. These two helpers read the one number word that
# opens a category index or names the agent total, and compare it to the disk.
# Hyphen and space are both accepted, since the repository uses both.
# --------------------------------------------------------------------------
UNIT_WORDS="zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen"
TEN_WORDS="x x twenty thirty forty fifty sixty seventy eighty ninety"
WORD_RE='(twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)[- ](one|two|three|four|five|six|seven|eight|nine)|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|nineteen|eighteen|seventeen|sixteen|fifteen|fourteen|thirteen|twelve|eleven|ten|nine|eight|seven|six|five|four|three|two|one'

word_for() {
  local n="$1" t u
  if [ "$n" -lt 20 ]; then
    printf '%s\n' $UNIT_WORDS | sed -n "$((n + 1))p"
    return
  fi
  t=$((n / 10)); u=$((n % 10))
  if [ "$u" -eq 0 ]; then
    printf '%s\n' $TEN_WORDS | sed -n "$((t + 1))p"
  else
    printf '%s-%s' "$(printf '%s\n' $TEN_WORDS | sed -n "$((t + 1))p")" \
                   "$(printf '%s\n' $UNIT_WORDS | sed -n "$((u + 1))p")"
  fi
}

# check_word <file> <expected-int> <selector-ERE> <label> [extractor-PCRE]
#
# The default extractor takes the first number word on the line, which is wrong
# whenever the line carries two. Those lines pass an anchored extractor instead.
check_word() {
  local rel="$1" expected="$2" sel="$3" label="$4" ext="${5:-$WORD_RE}"
  local file="$ROOT/$rel" matches lineno text found want
  want="$(word_for "$expected")"
  [ -f "$file" ] || { fail "$rel: file missing ($label)"; return; }
  matches="$(grep -nEi "$sel" "$file" 2>/dev/null)"
  if [ -z "$matches" ]; then
    fail "$rel: no line matched for '$label' (selector reworded? update the check)"
    return
  fi
  while IFS= read -r ml; do
    [ -n "$ml" ] || continue
    lineno="${ml%%:*}"; text="${ml#*:}"
    found="$(printf '%s' "$text" | grep -oiP "$ext" | head -1 \
             | tr 'A-Z ' 'a-z-')"
    if [ -z "$found" ]; then
      fail "$rel:$lineno: no number word found for '$label'"
    elif [ "$found" != "$want" ]; then
      fail "$rel:$lineno: '$label' says '$found', expected '$want'  ->$text"
    fi
  done <<< "$matches"
}

# --------------------------------------------------------------------------
# Plugin bundles. A bundle is its tree plus the two cross domain skills plus
# any cross-tree dependency the tree declares, so it is not a plain tree count
# and has to be measured on the bundle itself.
# --------------------------------------------------------------------------
bundle_skills() {
  find "$ROOT/plugins/$1/skills" -mindepth 1 -maxdepth 1 -type d 2>/dev/null \
    | wc -l | tr -d ' '
}
bundle_agents() {
  ls "$ROOT/plugins/$1/agents"/*.md 2>/dev/null | wc -l | tr -d ' '
}

B_WRITING=$(bundle_skills writing)
B_DOCUMENTS=$(bundle_skills documents)
B_ENG=$(bundle_skills engineering)
B_SECURITY=$(bundle_skills security)
B_RESEARCH=$(bundle_skills research)
B_CAREER=$(bundle_skills career)
B_OPPORTUNITY=$(bundle_skills opportunity)
B_MEDIA=$(bundle_skills media)
B_GROWTH=$(bundle_skills growth)
B_ENG_AGENTS=$(bundle_agents engineering)
B_SEC_AGENTS=$(bundle_agents security)
B_DOC_AGENTS=$(bundle_agents documents)
B_RES_AGENTS=$(bundle_agents research)
B_MEDIA_AGENTS=$(bundle_agents media)

printf '  bundles: writing %s, documents %s (%s agents), engineering %s (%s agents), security %s (%s agents), research %s (%s agents), career %s, opportunity %s, media %s (%s agents), growth %s\n\n' \
  "$B_WRITING" "$B_DOCUMENTS" "$B_DOC_AGENTS" "$B_ENG" "$B_ENG_AGENTS" \
  "$B_SECURITY" "$B_SEC_AGENTS" "$B_RESEARCH" "$B_RES_AGENTS" "$B_CAREER" \
  "$B_OPPORTUNITY" "$B_MEDIA" "$B_MEDIA_AGENTS" "$B_GROWTH"

# The plugin table in the two root READMEs and in plugins.md carries two counts
# per row: the tree, then what the bundle actually holds.
for f in README.md README.fr.md documentation/plugins.md; do
  check_nth "$f" "$WRITING"       'craft-writing.*\| [0-9]+ \|'     1 "$f plugin writing tree"
  check_nth "$f" "$B_WRITING"     'craft-writing.*\| [0-9]+ \|'     2 "$f plugin writing bundle"
  check_nth "$f" "$DOCUMENTS"     'craft-documents.*\| [0-9]+ \|'   1 "$f plugin documents tree"
  check_nth "$f" "$B_DOCUMENTS"   'craft-documents.*\| [0-9]+ \|'   2 "$f plugin documents bundle"
  check_nth "$f" "$B_DOC_AGENTS"  'craft-documents.*\| [0-9]+ \|'   3 "$f plugin documents agents"
  check_nth "$f" "$ENG"           'craft-engineering.*\| [0-9]+ \|' 1 "$f plugin engineering tree"
  check_nth "$f" "$B_ENG"         'craft-engineering.*\| [0-9]+ \|' 2 "$f plugin engineering bundle"
  check_nth "$f" "$B_ENG_AGENTS"  'craft-engineering.*\| [0-9]+ \|' 3 "$f plugin engineering agents"
  check_nth "$f" "$SECURITY"      'craft-security.*\| [0-9]+ \|'    1 "$f plugin security tree"
  check_nth "$f" "$B_SECURITY"    'craft-security.*\| [0-9]+ \|'    2 "$f plugin security bundle"
  check_nth "$f" "$B_SEC_AGENTS"  'craft-security.*\| [0-9]+ \|'    3 "$f plugin security agents"
  check_nth "$f" "$RESEARCH"      'craft-research.*\| [0-9]+ \|'    1 "$f plugin research tree"
  check_nth "$f" "$B_RESEARCH"    'craft-research.*\| [0-9]+ \|'    2 "$f plugin research bundle"
  check_nth "$f" "$B_RES_AGENTS"  'craft-research.*\| [0-9]+ \|'    3 "$f plugin research agents"
  check_nth "$f" "$CAREER"        'craft-career.*\| [0-9]+ \|'      1 "$f plugin career tree"
  check_nth "$f" "$B_CAREER"      'craft-career.*\| [0-9]+ \|'      2 "$f plugin career bundle"
  check_nth "$f" "$OPPORTUNITY"   'craft-opportunity.*\| [0-9]+ \|' 1 "$f plugin opportunity tree"
  check_nth "$f" "$MEDIA"         'craft-media.*\| [0-9]+ \|' 1 "$f plugin media tree"
  check_nth "$f" "$B_OPPORTUNITY" 'craft-opportunity.*\| [0-9]+ \|' 2 "$f plugin opportunity bundle"
  check_nth "$f" "$B_MEDIA"       'craft-media.*\| [0-9]+ \|' 2 "$f plugin media bundle"
  check_nth "$f" "$GROWTH"        'craft-growth.*\| [0-9]+ \|' 1 "$f plugin growth tree"
  check_nth "$f" "$B_GROWTH"      'craft-growth.*\| [0-9]+ \|' 2 "$f plugin growth bundle"
  check_nth "$f" "$B_MEDIA_AGENTS" 'craft-media.*\| [0-9]+ \|' 3 "$f plugin media agents"
done

# --------------------------------------------------------------------------
# The per-scope verification table. These are the numbers the installer prints,
# and the ones a user compares against `ls ~/.claude/skills | wc -l`. They are
# the bundle counts, because a scope installs what its bundle holds.
# --------------------------------------------------------------------------
for f in documentation/installation.md documentation/usage.md documentation/usage.fr.md; do
  check_nth "$f" "$B_WRITING"     '^\| `--writing` \|'     1 "$f scope writing skills"
  check_nth "$f" "$B_DOCUMENTS"   '^\| `--documents` \|'   1 "$f scope documents skills"
  check_nth "$f" "$B_DOC_AGENTS"  '^\| `--documents` \|'   2 "$f scope documents agents"
  check_nth "$f" "$B_ENG"         '^\| `--dev` \|'         1 "$f scope dev skills"
  check_nth "$f" "$B_ENG_AGENTS"  '^\| `--dev` \|'         2 "$f scope dev agents"
  check_nth "$f" "$B_SECURITY"    '^\| `--security` \|'    1 "$f scope security skills"
  check_nth "$f" "$B_SEC_AGENTS"  '^\| `--security` \|'    2 "$f scope security agents"
  check_nth "$f" "$B_RESEARCH"    '^\| `--research` \|'    1 "$f scope research skills"
  check_nth "$f" "$B_RES_AGENTS"  '^\| `--research` \|'    2 "$f scope research agents"
  check_nth "$f" "$B_CAREER"      '^\| `--career` \|'      1 "$f scope career skills"
  check_nth "$f" "$B_OPPORTUNITY" '^\| `--opportunity` \|' 1 "$f scope opportunity skills"
  check_nth "$f" "$B_MEDIA"       '^\| `--media` \|' 1 "$f scope media skills"
  check_nth "$f" "$B_GROWTH"      '^\| `--growth` \|' 1 "$f scope growth skills"
  check_nth "$f" "$B_MEDIA_AGENTS" '^\| `--media` \|' 2 "$f scope media agents"
  check_nth "$f" "$SHARED"        '^\| `--shared` \|'      1 "$f scope shared skills"
  check_nth "$f" "$TOTAL"         '^\| `--all` \|'         1 "$f scope all skills"
  check_nth "$f" "$AGENTS"        '^\| `--all` \|'         2 "$f scope all agents"
  check_nth "$f" "$AGENTS"        '^\| `--agents` \|'      2 "$f scope agents only"
done

# --------------------------------------------------------------------------
# installation.fr.md: the French twin of installation.md carries the same
# category table, installer menu and per-scope table. The menu labels and the
# table rows stay in English, so the English selectors apply unchanged.
# --------------------------------------------------------------------------
IFR=documentation/installation.fr.md
check "$IFR" "$DEV"       'dev-skills.*\| [0-9]+ \|'         "$IFR dev-skills row"
check "$IFR" "$DELIV"     'delivery-skills.*\| [0-9]+ \|'    "$IFR delivery-skills row"
check "$IFR" "$DEVOPS"    'devops-skills.*\| [0-9]+ \|'      "$IFR devops-skills row"
check "$IFR" "$SECDEV"    'secure-development.*\| [0-9]+ \|' "$IFR secure-development row"
check "$IFR" "$SECASSURE" 'security-assurance.*\| [0-9]+ \|' "$IFR security-assurance row"
check "$IFR" "$COMM"      'communication.*\| [0-9]+ \|'      "$IFR communication row"
check "$IFR" "$WRITING"     'Creative writing +[0-9]+ skills'       "$IFR menu writing"     "$MENU"
check "$IFR" "$DOCUMENTS"   'Professional documents +[0-9]+ skills' "$IFR menu documents"   "$MENU"
check "$IFR" "$ENG"         'Software engineering +[0-9]+ skills'   "$IFR menu engineering" "$MENU"
check "$IFR" "$SECURITY"    'Cybersecurity +[0-9]+ skills'          "$IFR menu security"    "$MENU"
check "$IFR" "$RESEARCH"    'Research +[0-9]+ skills'               "$IFR menu research"    "$MENU"
check "$IFR" "$CAREER"      'Career +[0-9]+ skills'                 "$IFR menu career"      "$MENU"
check "$IFR" "$OPPORTUNITY" 'Opportunity +[0-9]+ skills'            "$IFR menu opportunity" "$MENU"
check "$IFR" "$MEDIA"       'Media +[0-9]+ skills'            "$IFR menu media" "$MENU"
check "$IFR" "$GROWTH"      'Growth +[0-9]+ skills'           "$IFR menu growth" "$MENU"
check "$IFR" "$TOTAL"       'Everything +[0-9]+ skills'             "$IFR menu everything"  "$MENU"
check_nth "$IFR" "$B_WRITING"     '^\| `--writing` \|'     1 "$IFR scope writing skills"
check_nth "$IFR" "$B_DOCUMENTS"   '^\| `--documents` \|'   1 "$IFR scope documents skills"
check_nth "$IFR" "$B_DOC_AGENTS"  '^\| `--documents` \|'   2 "$IFR scope documents agents"
check_nth "$IFR" "$B_ENG"         '^\| `--dev` \|'         1 "$IFR scope dev skills"
check_nth "$IFR" "$B_ENG_AGENTS"  '^\| `--dev` \|'         2 "$IFR scope dev agents"
check_nth "$IFR" "$B_SECURITY"    '^\| `--security` \|'    1 "$IFR scope security skills"
check_nth "$IFR" "$B_SEC_AGENTS"  '^\| `--security` \|'    2 "$IFR scope security agents"
check_nth "$IFR" "$B_RESEARCH"    '^\| `--research` \|'    1 "$IFR scope research skills"
check_nth "$IFR" "$B_RES_AGENTS"  '^\| `--research` \|'    2 "$IFR scope research agents"
check_nth "$IFR" "$B_CAREER"      '^\| `--career` \|'      1 "$IFR scope career skills"
check_nth "$IFR" "$B_OPPORTUNITY" '^\| `--opportunity` \|' 1 "$IFR scope opportunity skills"
check_nth "$IFR" "$B_MEDIA"       '^\| `--media` \|' 1 "$IFR scope media skills"
check_nth "$IFR" "$B_GROWTH"      '^\| `--growth` \|' 1 "$IFR scope growth skills"
check_nth "$IFR" "$B_MEDIA_AGENTS" '^\| `--media` \|' 2 "$IFR scope media agents"
check_nth "$IFR" "$SHARED"        '^\| `--shared` \|'      1 "$IFR scope shared skills"
check_nth "$IFR" "$TOTAL"         '^\| `--all` \|'         1 "$IFR scope all skills"
check_nth "$IFR" "$AGENTS"        '^\| `--all` \|'         2 "$IFR scope all agents"
check_nth "$IFR" "$AGENTS"        '^\| `--agents` \|'      2 "$IFR scope agents only"

# The scoped-installation list in installation.md and its twin. These are tree
# counts, with the agents each scope carries; the list said 82 and 24 for
# --dev long after the tree reached 87 and 29.
for f in documentation/installation.md "$IFR"; do
  check_nth "$f" "$WRITING"      '^bash install\.sh --writing +[a-z ]*[0-9]'     1 "$f scope list writing"
  check_nth "$f" "$DOCUMENTS"    '^bash install\.sh --documents +[a-z ]*[0-9]'   1 "$f scope list documents skills"
  check_nth "$f" "$B_DOC_AGENTS" '^bash install\.sh --documents +[a-z ]*[0-9]'   2 "$f scope list documents agents"
  check_nth "$f" "$ENG"          '^bash install\.sh --dev +[a-z ]*[0-9]'         1 "$f scope list dev skills"
  check_nth "$f" "$B_ENG_AGENTS" '^bash install\.sh --dev +[a-z ]*[0-9]'         2 "$f scope list dev agents"
  check_nth "$f" "$SECURITY"     '^bash install\.sh --security +[a-z ]*[0-9]'    1 "$f scope list security skills"
  check_nth "$f" "$B_SEC_AGENTS" '^bash install\.sh --security +[a-z ]*[0-9]'    2 "$f scope list security agents"
  check_nth "$f" "$RESEARCH"     '^bash install\.sh --research +[a-z ]*[0-9]'    1 "$f scope list research skills"
  check_nth "$f" "$B_RES_AGENTS" '^bash install\.sh --research +[a-z ]*[0-9]'    2 "$f scope list research agents"
  check_nth "$f" "$CAREER"       '^bash install\.sh --career +[a-z ]*[0-9]'      1 "$f scope list career"
  check_nth "$f" "$OPPORTUNITY"  '^bash install\.sh --opportunity +[a-z ]*[0-9]' 1 "$f scope list opportunity"
  check_nth "$f" "$MEDIA"        '^bash install\.sh --media +[a-z ]*[0-9]' 1 "$f scope list media"
  check_nth "$f" "$GROWTH"       '^bash install\.sh --growth +[a-z ]*[0-9]' 1 "$f scope list growth"
  check_nth "$f" "$B_MEDIA_AGENTS" '^bash install\.sh --media +[a-z ]*[0-9]' 2 "$f scope list media agents"
  check_nth "$f" "$SHARED"       '^bash install\.sh --shared +[a-z ]*[0-9]'      1 "$f scope list shared"
  check_nth "$f" "$AGENTS"       '^bash install\.sh --agents +[a-z ]*[0-9]'      1 "$f scope list agents"
done

# --------------------------------------------------------------------------
# AGENTS.md tree table. This is the third hand-written copy of the per-tree
# counts, and it is where the security 10 against 12 divergence was born.
# --------------------------------------------------------------------------
check_nth AGENTS.md "$SHARED"      '^\| `shared/` \|'      1 "AGENTS shared row"
check_nth AGENTS.md "$WRITING"     '^\| `writing/` \|'     1 "AGENTS writing row"
check_nth AGENTS.md "$DOCUMENTS"   '^\| `documents/` \|'   1 "AGENTS documents row"
check_nth AGENTS.md "$ENG"         '^\| `engineering/` \|' 1 "AGENTS engineering row"
check_nth AGENTS.md "$AGENTS"      '^\| `agents/` \|'      1 "AGENTS agents row"
check_nth AGENTS.md "$SECURITY"    '^\| `security/` \|'    1 "AGENTS security row"
check_nth AGENTS.md "$RESEARCH"    '^\| `research/` \|'    1 "AGENTS research row"
check_nth AGENTS.md "$CAREER"      '^\| `career/` \|'      1 "AGENTS career row"
check_nth AGENTS.md "$OPPORTUNITY" '^\| `opportunity/` \|' 1 "AGENTS opportunity row"
check_nth AGENTS.md "$MEDIA"       '^\| `media/` \|' 1 "AGENTS media row"
check_nth AGENTS.md "$GROWTH"      '^\| `growth/` \|' 1 "AGENTS growth row"

# --------------------------------------------------------------------------
# The number word that opens a category index, and the agent total in prose.
# --------------------------------------------------------------------------
SKILLS_WORD='[A-Za-z]+([- ][a-z]+)?(?= skills)'
check_word engineering/dev-skills/README.md      "$DEV"       'system\. [A-Za-z]+( [a-z]+)? skills' "dev-skills prose count"      "$SKILLS_WORD"
check_word engineering/delivery-skills/README.md "$DELIV"     'system\. [A-Za-z]+ skills'        "delivery-skills prose count" "$SKILLS_WORD"
check_word engineering/devops-skills/README.md   "$DEVOPS"    'system\. [A-Za-z]+ skills'        "devops-skills prose count"   "$SKILLS_WORD"
check_word security/security-assurance/README.md "$SECASSURE" 'exists\. [A-Za-z]+ skills'        "security-assurance prose count" "$SKILLS_WORD"
check_word security/secure-development/README.md "$SECDEV"    'hardening one that exists\.'      "secure-development prose count" '(?<=exists\. )[A-Za-z]+'

check README.md    "$B_ENG_AGENTS" 'ships [0-9]+ of the [0-9]+ agents' "README engineering plugin agents"
check README.fr.md "$B_ENG_AGENTS" 'embarque [0-9]+ des [0-9]+ agents' "README.fr engineering plugin agents"
for f in documentation/installation.md documentation/installation.fr.md; do
  check "$f" "$AGENTS"       '10\) Everything'          "$f menu total agents" '[0-9]+(?= agents)'
  check "$f" "$B_ENG_AGENTS" '3\) Software engineering' "$f menu engineering agents" '[0-9]+(?= agents)'
done

check_word agents/README.md "$AGENTS" 'specialised agent definitions' "agents/README prose agent total"
check_word documentation/README.md "$AGENTS" 'public contracts' "documentation/README agent total" \
  '(?<=the )[a-z-]+(?= public contracts)'
check_word tests/README.md "$AGENTS" 'agent definitions, with their eight' "tests/README agent total" \
  '(?<=the )[a-z-]+(?= agent definitions)'
check_word documentation/engineering-system.md "$AGENTS" 'agent definitions,' "engineering-system agent total" \
  '(?<=the )[a-z-]+(?= agent definitions)'
check_word docs/architecture/SKILL_AGENT_MATRIX.md "$AGENTS" 'which of the [a-z-]+' "SKILL_AGENT_MATRIX agent total" \
  '(?<=which of the )[a-z-]+'
check_word docs/architecture/AGENT_ARCHITECTURE.md "$AGENTS" '^## The [a-z-]+ agents, by group' "AGENT_ARCHITECTURE agent total"
check documentation/skills-guide.md "$AGENTS" '^### agents, [0-9]+' "skills-guide agent heading"

# --------------------------------------------------------------------------
# docs/agents/README.md declares what is not yet built. An agent named there
# and present on disk is exactly the contradiction that stood for three phases.
# --------------------------------------------------------------------------
NOT_BUILT="$(awk '/^## What is not yet built/{p=1; next} /^## /{p=0} p' \
  "$ROOT/docs/agents/README.md" 2>/dev/null \
  | sed -n '1,/^$/p;1,/Full reasoning/p' \
  | grep -oP '(?<=`)[a-z][a-z-]+(?=`)' | sort -u)"
if [ -z "$NOT_BUILT" ]; then
  fail "docs/agents/README.md: no names found under 'What is not yet built' (section reworded? update the check)"
else
  for name in $NOT_BUILT; do
    if ls "$ROOT/agents"/*/"$name.md" >/dev/null 2>&1; then
      fail "docs/agents/README.md: '$name' is listed as not yet built, but agents/*/$name.md exists"
    fi
  done
fi

printf '\n%s errors.\n' "$ERRORS"
[ "$ERRORS" -eq 0 ] || exit 1
printf 'Counts consistent.\n'
