#!/usr/bin/env python3
"""Curate a balanced ~38-42 minute Style B (L&L) full-trek documentary timeline
from videos/philmont/full_metadata.json (real ffprobe creation_time across all days).

Rules applied:
- Never modifies raw footage.
- Drops accidental ultra-short clips (< 2.5s).
- Spreads selection evenly across EVERY trek day so Act I through Act IV are all represented.
- Tags clips >= 14s as "vlog" (full 16:9 framing, natural 15-45s takes) and shorter clips
  as "broll" (2.35:1 black letterbox bars).
- Trims any single take longer than 45s to a clean centered 42s window (no dead drag).
- Adds 0.5s fade-to-black chapter transitions and minimalist serif title card metadata.
- Emits:
    videos/philmont/style_b_timeline.json
    videos/philmont/philmont_chapters.ffmetadata
    videos/philmont/philmont_edl.md
"""
import datetime
import json
import os
import sys

ROOT = "/Users/tylercelotta/Desktop/AI_Project_Directory/ytb-edit-kit"
META = os.path.join(ROOT, "videos/philmont/full_metadata.json")
OUT_JSON = os.path.join(ROOT, "videos/philmont/style_b_timeline.json")
OUT_META = os.path.join(ROOT, "videos/philmont/philmont_chapters.ffmetadata")
OUT_EDL = os.path.join(ROOT, "videos/philmont/philmont_edl.md")

TARGET_SEC = 40 * 60  # ~40 minutes (right in the 30-45 min sweet spot)
MIN_CLIP_SEC = 2.5
MAX_TAKE_SEC = 42.0   # Keep vlog takes natural (15-45s) without 5-minute unedited drags
VLOG_THRESHOLD_SEC = 14.0


def pretty_date(day_str):
    if day_str == "unknown" or len(day_str) != 10:
        return "Bonus Footage"
    dt = datetime.date.fromisoformat(day_str)
    return dt.strftime("%B %-d, %Y")


def pick_even(clips, budget_sec):
    """Select clips evenly across chronological order of a day up to budget_sec."""
    if not clips:
        return []
    total_avail = sum(min(c["duration"], MAX_TAKE_SEC) for c in clips)
    if total_avail <= budget_sec:
        return list(clips)

    # Greedy proportional spacing: always keep first & last good clip of the day
    picked = []
    used_idx = set()
    est_avg = total_avail / len(clips)
    k = max(2, int(round(budget_sec / max(est_avg, 1.0))))
    k = min(k, len(clips))
    for j in range(k):
        idx = int(round(j * (len(clips) - 1) / max(1, k - 1)))
        if idx not in used_idx:
            used_idx.add(idx)
            picked.append(clips[idx])

    cur = sum(min(c["duration"], MAX_TAKE_SEC) for c in picked)
    # Top up or trim gently
    if cur < budget_sec * 0.88:
        for i, c in enumerate(clips):
            if i not in used_idx:
                used_idx.add(i)
                picked.append(c)
                cur += min(c["duration"], MAX_TAKE_SEC)
                if cur >= budget_sec:
                    break
        picked.sort(key=lambda x: (x.get("creation_time") or "", x["filename"]))
    elif cur > budget_sec * 1.15 and len(picked) > 3:
        # Drop shortest filler middle clips if noticeably over budget
        while cur > budget_sec * 1.12 and len(picked) > 3:
            candidates = sorted(range(1, len(picked) - 1), key=lambda i: picked[i]["duration"])
            drop_i = candidates[0]
            cur -= min(picked[drop_i]["duration"], MAX_TAKE_SEC)
            picked.pop(drop_i)
    return picked


def main():
    raw = json.load(open(META))
    usable = [c for c in raw if c.get("duration", 0) >= MIN_CLIP_SEC and c.get("width", 0) > 0]
    usable.sort(key=lambda x: (x.get("creation_time") or "9999", x["filename"]))

    by_day = {}
    for c in usable:
        by_day.setdefault(c["day"], []).append(c)

    days = sorted(d for d in by_day if d != "unknown")
    if "unknown" in by_day:
        days.append("unknown")

    # Allocate runtime budget proportional to sqrt(day footage) so light & heavy days
    # both shine without letting one 30-min dump dominate the movie.
    weights = {}
    for d in days:
        avail = sum(min(c["duration"], MAX_TAKE_SEC) for c in by_day[d])
        weights[d] = (avail ** 0.55)
    w_sum = sum(weights.values())

    chapters = []
    timeline_clips = []
    t_cursor = 0.0

    for ch_idx, d in enumerate(days):
        day_clips = by_day[d]
        budget = TARGET_SEC * (weights[d] / w_sum)
        selected = pick_even(day_clips, budget)
        if not selected:
            continue

        day_label = f"CHAPTER {ch_idx + 1}" if d != "unknown" else "BONUS"
        date_str = pretty_date(d)
        if ch_idx == 0:
            title_text = "PHILMONT SCOUT RANCH"
            subtitle_text = f"{date_str}  ·  The Journey Begins"
        elif ch_idx == len(days) - 1:
            title_text = f"{date_str.upper()}"
            subtitle_text = f"{day_label}  ·  Final Miles & Homeward Trail"
        else:
            title_text = f"{date_str.upper()}"
            subtitle_text = f"{day_label}  ·  {len(selected)} moments from the trail"

        ch_start = t_cursor
        ch_clips = []
        for pos, c in enumerate(selected):
            raw_dur = c["duration"]
            if raw_dur > MAX_TAKE_SEC:
                # Take centered natural window
                trim_start = round((raw_dur - MAX_TAKE_SEC) / 2.0, 2)
                use_dur = MAX_TAKE_SEC
            else:
                trim_start = 0.0
                use_dur = round(raw_dur, 3)

            # Frame mode: opening clip of each chapter gets 2.35:1 cinematic B-roll letterbox
            # unless it's a long take; otherwise >= 14s = natural vlog (16:9), < 14s = B-roll (2.35:1)
            is_vlog = (use_dur >= VLOG_THRESHOLD_SEC) and (pos != 0 or len(selected) == 1)
            mode = "vlog" if is_vlog else "broll"

            # Chapter boundary fade-to-black (0.5s per Style B rule)
            fade_in = 0.5 if pos == 0 else 0.0
            fade_out = 0.5 if pos == len(selected) - 1 else 0.0

            entry = {
                "order": len(timeline_clips) + 1,
                "chapter_index": ch_idx + 1,
                "chapter_day": d,
                "filename": c["filename"],
                "path": c["path"],
                "creation_time": c.get("creation_time", ""),
                "source_duration": round(raw_dur, 3),
                "trim_start": trim_start,
                "duration": use_dur,
                "timeline_start": round(t_cursor, 3),
                "timeline_end": round(t_cursor + use_dur, 3),
                "width": c["width"],
                "height": c["height"],
                "fps": c["fps"],
                "has_audio": c["has_audio"],
                "mode": mode,
                "letterbox": (mode == "broll"),
                "fade_in": fade_in,
                "fade_out": fade_out,
                "show_title": (pos == 0),
                "title_text": title_text if pos == 0 else "",
                "subtitle_text": subtitle_text if pos == 0 else "",
            }
            timeline_clips.append(entry)
            ch_clips.append(entry)
            t_cursor += use_dur

        chapters.append({
            "chapter_index": ch_idx + 1,
            "day": d,
            "label": day_label,
            "title": title_text,
            "subtitle": subtitle_text,
            "clip_count": len(ch_clips),
            "start": round(ch_start, 3),
            "end": round(t_cursor, 3),
            "duration": round(t_cursor - ch_start, 3),
        })

    # Make sure very final clip holds a generous 1.2s fade out
    if timeline_clips:
        timeline_clips[-1]["fade_out"] = 1.2

    payload = {
        "project": "Philmont Scout Ranch — Style B Feature",
        "style": "Style B (L&L Cinematic Outdoor Vlog)",
        "total_duration": round(t_cursor, 3),
        "total_minutes": round(t_cursor / 60.0, 2),
        "total_clips": len(timeline_clips),
        "source_total_clips": len(raw),
        "chapter_count": len(chapters),
        "chapters": chapters,
        "clips": timeline_clips,
    }
    with open(OUT_JSON, "w") as f:
        json.dump(payload, f, indent=2)

    # Write FFmpeg chapter metadata file
    with open(OUT_META, "w") as f:
        f.write(";FFMETADATA1\n")
        f.write("title=Philmont Scout Ranch (2023)\n")
        f.write("artist=Tyler Celotta\n")
        f.write("comment=Edited in Style B (L&L) using ytb-edit-kit & FFmpeg\n\n")
        for ch in chapters:
            s_ms = int(round(ch["start"] * 1000))
            e_ms = int(round(ch["end"] * 1000))
            f.write("[CHAPTER]\nTIMEBASE=1/1000\n")
            f.write(f"START={s_ms}\nEND={e_ms}\n")
            f.write(f"title={ch['title']}\n\n")

    # Write human-readable EDL
    with open(OUT_EDL, "w") as f:
        f.write("# Philmont Scout Ranch — Style B Edit Decision List\n\n")
        f.write(f"- **Style:** L&L (Cinematic Outdoor Vlog)\n")
        f.write(f"- **Total Runtime:** {t_cursor/60:.2f} min ({len(timeline_clips)} clips from {len(raw)} source files)\n")
        f.write(f"- **Chapters:** {len(chapters)} (chronological by camera date)\n")
        vlog_n = sum(1 for c in timeline_clips if c["mode"] == "vlog")
        broll_n = len(timeline_clips) - vlog_n
        f.write(f"- **Framing Mix:** {vlog_n} full 16:9 vlog takes · {broll_n} 2.35:1 letterbox B-roll shots\n\n")
        f.write("## Chapters\n\n| # | Timestamp | Title | Clips | Duration |\n|---|-----------|-------|-------|----------|\n")
        for ch in chapters:
            mm, ss = divmod(int(ch["start"]), 60)
            f.write(f"| {ch['chapter_index']} | {mm:02d}:{ss:02d} | {ch['title']} | {ch['clip_count']} | {ch['duration']/60:.1f} min |\n")
        f.write("\n## Notes\n- Every clip is non-destructively referenced from `/Volumes/LaCie/HIGHSCHOOL/Media/Videos/Go Pro/MP.4/Philmont/`.\n")
        f.write("- To add background music later, drop an audio file at `videos/philmont/audio/music.mp3` (or `.wav`/`.m4a`) and run `render_philmont_style_b.py --remix-music <file>`.\n")

    print(f"Saved Style B timeline: {len(timeline_clips)} clips, {len(chapters)} chapters, {t_cursor/60:.2f} min")
    for ch in chapters:
        mm, ss = divmod(int(ch["start"]), 60)
        print(f"  Ch {ch['chapter_index']:2d} [{mm:02d}:{ss:02d}] {ch['title']} ({ch['clip_count']} clips, {ch['duration']/60:.2f} min)")


if __name__ == "__main__":
    main()
