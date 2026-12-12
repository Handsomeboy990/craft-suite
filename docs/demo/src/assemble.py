#!/usr/bin/env python3
"""Assemble the filmed segments into the demo and write its caption file.

    python3 assemble.py <segments dir> <render dir> <out.mp4> <fr|en> [music]

Each segment is trimmed of its measured load time, encoded H.264 1920x1080 at
30 fps, and concatenated. Captions come from the same anchors the page used,
so the .srt and the burned-in text say the same thing at the same time. With a
music file, it is mixed under the picture and the mix is normalised to -14
LUFS integrated, -1 dBTP; without one, the video is silent."""
import json, re, subprocess, sys
seg_dir, render, out, lang = sys.argv[1:5]
music = sys.argv[5] if len(sys.argv) > 5 else None
ORDER = ["c0", "s1", "s2", "s3", "s4", "s5", "c5", "c6", "c7"]
CARD_TEXT = {
    "fr": {"c0": "Craft Suite. Des agents qui se vérifient entre eux. Démo réelle, rien n'est mis en scène.",
           "c5": "Le verdict de devils-advocate : les 4 critères tiennent ; deux risques majeurs que la spec ne tranche pas ; un test de changement d'heure manque.",
           "c6": "Le Control Center : chaque agent, son vrai modèle, ses règles de tier. 0 dispatch sous le plancher.",
           "c7": "Craft Suite, 191 skills, 45 agents. github.com/Handsomeboy990/craft-suite"},
    "en": {"c0": "Craft Suite. Agents that check each other. A real demo, nothing is staged.",
           "c5": "devils-advocate's verdict: all 4 criteria hold; two major risks the spec does not decide; a daylight saving test is missing.",
           "c6": "The Control Center: every agent, its real model, its tier rules. 0 dispatches below the floor.",
           "c7": "Craft Suite, 191 skills, 45 agents. github.com/Handsomeboy990/craft-suite"},
}[lang]
timing = json.load(open(f"{render}/timing.json"))
def duration(path):
    err = subprocess.run(["ffmpeg", "-i", path], capture_output=True, text=True).stderr
    h, m, s = re.search(r"Duration: (\d+):(\d+):([\d.]+)", err).groups()
    return int(h) * 3600 + int(m) * 60 + float(s)
parts, cues, t = [], [], 0.0
for n in ORDER:
    start = timing[n]["start"]
    clip = f"{render}/{n}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{start:.3f}", "-i", f"{render}/{n}.webm",
                    "-vf", "fps=30,scale=1920:1080,format=yuv420p", "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-an", clip], check=True)
    d = duration(clip)
    if n in CARD_TEXT:
        cues.append((t, t + d, CARD_TEXT[n]))
    else:
        page = open(f"{seg_dir}/{n}.html").read()
        D = json.loads(re.search(r"const D = (.*);\n", page).group(1))
        times = [0.6 + c["at"] * D["pace"] / 1000 for c in D["captions"]]
        for i, c in enumerate(D["captions"]):
            end = times[i + 1] if i + 1 < len(times) else d
            cues.append((t + times[i], t + min(end, d), c["text"]))
    parts.append(clip); t += d
with open(f"{render}/list.txt", "w") as fh:
    fh.writelines(f"file '{p}'\n" for p in parts)
silent = f"{render}/silent.mp4"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{render}/list.txt", "-c", "copy", silent], check=True)
if music:
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", music, "-filter_complex",
                    f"[1:a]atrim=0:{t:.2f},afade=t=out:st={max(0, t - 3):.2f}:d=3,loudnorm=I=-14:TP=-1:LRA=11[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
else:
    subprocess.run(["cp", silent, out], check=True)
def ts(x):
    ms = int(round(x * 1000)); return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}"
with open(re.sub(r"\.mp4$", ".srt", out), "w") as fh:
    for i, (a, b, text) in enumerate(cues, 1):
        fh.write(f"{i}\n{ts(a)} --> {ts(b)}\n{text}\n\n")
print(f"{out}: {t:.1f} s, {len(cues)} captions")
