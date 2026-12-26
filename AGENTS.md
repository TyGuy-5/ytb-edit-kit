# YouTube edit partner

The coding agent edits the creator's videos in code, in their own style. This file loads automatically for Codex.

## Brand Rule
- **Read `brand/design.md` and `brand/design.json` before any visual, thumbnail, or edit.**

## First run
If `brand/design.md` doesn't exist, look for a brand the creator already made elsewhere in the project and import it (see `design-system`). Found nothing? Suggest `design-system` before the first edit (and `about-me` first if `brand/about_me/` is empty). If the creator says no, the edit uses the kit's neutral default look.

## Always
- Read `brand/design.md` before any visual or edit.
- On-screen text uses the creator's exact script words, never a paraphrase.
- Never guess. If anything is unclear, ask with option questions (best guess first).
- New rules the creator locks go into `brand/design.md` with the date.

## Which skill
| Task | Skill |
|---|---|
| Who I am, my goals, my voice | `about-me` |
| My colours, fonts, captions, style | `design-system` |
| Write/structure script & cut audio | `script-and-audio` |
| Edit a video | `edit` (engine: HyperFrames, kit in `tools/edit_kit/`) |

## Folders
```
brand/        about_me/, design.md, design.json (filled by the skills)
tools/        transcribe.py, tighten.py, captions.py, gif2mp4.py, edit_kit/
videos/       one folder per video you edit (stays on your computer)
sfx/          your own sound effects: click, whoosh, pop, ding, typing
```

## Tools
- Run scripts with `python` (on Windows not `python3`). FFmpeg and Node.js must be installed.
# Video Editing Style Guide

## Style A: Stuff Made Here (Explainer / Maker)
- **Pacing:** Remove all silences > 0.35s from A-roll. Cut talking heads every 3–6s; build montages every 1–2s.
- **Zooms:** Apply a 15% digital punch-in (scale=1.15) on punchlines and key emphasis phrases.
- **Text:** Bold all-caps sans-serif (Impact/Montserrat Black), white text inside solid black boxes.
- **Audio:** Duck background music to -18 dB under speech; drop music to silence for 1–2s on dry jokes. Attach a whoosh/pop SFX from `sfx/` to every text overlay.

## Style B: L&L (Cinematic Outdoor Vlog)
- **Pacing:** Keep vlog takes natural (15–45s); cut B-roll montages to music beats (1–3s). Use 0.5s fade-to-black between chapters.
- **Framing & Color:** Apply 2.35:1 black letterbox bars during B-roll montages; keep 16:9 for talking segments. Desaturate greens slightly and warm highlights.
- **Text:** Minimalist serif font, black text on yellow highlight bar for titles only.
- **Audio:** Continuous music bed with natural ambient audio blended underneath; no cartoon SFX.

## Execution Rules
- Always inspect footage metadata with `ffprobe` before generating scripts.
- Output non-destructive edits (Python/FFmpeg scripts or OTIO/XML timelines) and never overwrite files in `raw/`.
