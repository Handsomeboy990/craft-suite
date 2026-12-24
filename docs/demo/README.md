# Craft Suite demo video

A demo of the agents checking each other, recorded on 2026-12-12 from real
Claude Code runs on a fictional booking service. Nothing on screen is staged:
every line comes from a run's trace or a command's real output, and the two
deliberate demonstrations, the guard asked to read code and the weakened
tests, say so on screen. The video itself is not in the repository; it is
rebuilt from these sources and the recorded traces.

- Format: demo, 16:9, 1920x1080, 30 fps, about 165 s, no voice; two
  versions from the same sources, English and French, each with its captions
  burned in and as a timed `.srt`. The traces themselves are in English, as
  the agents wrote them.
- Scenes: test-author writes 18 tests blind and shows them red; asked to read
  the implementation, it refuses, and the guard, called as Claude Code calls
  it, refuses the read, the `cat` and the chain; the code goes green; a
  deliberate shortcut turns the suite green again and `tamper_check` catches
  it; devils-advocate challenges the result for 5 minutes and reports what
  holds and what does not; the Control Center shows the agents and their tiers.

## Brief

- Project: Craft Suite, owner Lauret Chacha (Handsomeboy990).
- Destination: the repository and the owner's channels, published by the
  owner, never by an agent.
- Audience: developers who use coding agents and want them held to a
  professional standard.
- Take away: the agents check each other mechanically, and every claim on
  screen comes from a real run.

## Rights record

| Item | Status | Source |
|---|---|---|
| Permission to film the project | granted in writing by the owner on 2026-12-12, scene, voice and destination chosen by the owner | the commissioning session |
| Demo project | fictional booking service written for this video, no real data | the demo kit |
| Font | Noto Sans, SIL Open Font License 1.1 | system font |
| Logo | the owner's own, `docs/assets/logo` | this repository |
| Control Center panels | the owner's local usage, cropped to agent and model names only; no project name, path or person | reviewed by eye |
| Music | to be supplied by the owner; its licence is recorded here before it is mixed | pending |

## How the traces were recorded

In the demo project, with the inline agents and the guard settings of the kit:

```
claude -p "<scene prompt>" --agents agents.json --settings settings.json \
  --plugin-dir <repository>/plugins/engineering --permission-mode acceptEdits \
  --allowedTools Agent Read Glob Grep Write Edit "Bash(npx vitest run:*)" \
  --output-format stream-json --verbose > traces/sceneN.jsonl
```

`agents.json` holds `test-author` and `devils-advocate` exactly as written in
`agents/`; `settings.json` wires `test-integrity`'s `blind_guard.py` as a
PreToolUse hook. Scene 3, the shortcut, and the direct guard calls are
recorded by `src/scene3.py` and `src/guard_scene.py`, which run each command
and keep its real output. The Control Center panels are captured in each
language by `src/capture_control_center.js` into `<kit>/cc/<lang>/`.

## Render

```
bash docs/demo/render.sh <demo kit> --lang en [music file]
bash docs/demo/render.sh <demo kit> --lang fr [music file]
```

Each writes `<kit>/render/<lang>/craft-suite-demo.<lang>.mp4` and
`craft-suite-demo.<lang>.srt`. Titles, captions, cards and the fixed labels
of the replay are kept in both languages in `src/segments.py`,
`src/cards.py` and `src/assemble.py`; the caption anchors are shared, so
both versions put each caption on the same real event.

It writes the scene metadata, turns each trace into a replay page that
shortens every path of the recording machine and replaces the user name,
films each page in Chromium, assembles the cut with ffmpeg and writes the
`.srt` from the same anchors as the burned-in captions. With a music file the
mix is normalised to -14 LUFS integrated and -1 dBTP.

## The video gate of `video-core`

| # | Check | Evidence | State |
|---|---|---|---|
| 1 | permission on record | the rights record above | done |
| 2 | every asset licensed | the rights record; music pending | music pending |
| 3 | what is shown ran, or is labelled | traces; "Démonstration volontaire" on the two staged requests | done |
| 4 | every figure confirmed by the owner | 18 tests, 17 green after the shortcut, 2 findings, 227 checkable dispatches, 0 below the floor, all read from the runs | owner review |
| 5 | no secret or personal data in any frame | contact sheets every 5 s and targeted frames read; a user name and an escaped machine path found and removed | done |
| 6 | length and frame | 164.8 s, 1920x1080, measured with ffprobe | done |
| 7 | captions exist and are timed | `.en.srt` and `.fr.srt`, 26 cues each, from the same anchors as the picture | done; owner check |
| 8 | no flashing above three per second | hard cuts between scenes, lines appended at most about three a second, no luminance flicker | done |
| 9 | loudness measured | no audio yet | after the music |
| 10 | text legible on the smallest target | 22 px terminal text and 38 px captions at 1080p; the Control Center card is small on a phone | desktop target |
| 11 | re-renders with one command | `render.sh`, run from the kit | done |
| 12 | watched end to end by someone else | the owner | pending |

Delivered as files, never published by an agent.
