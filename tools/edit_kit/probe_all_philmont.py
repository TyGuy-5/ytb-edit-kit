#!/usr/bin/env python3
"""Inspect all MP4/MOV clips in Philmont directory with ffprobe (non-destructive).
Saves enriched metadata (duration, resolution, fps, codec, audio, creation_time, day)
to videos/philmont/full_metadata.json so we can curate a true full-trek timeline."""
import json
import os
import subprocess
import sys
import time

SRC = "/Volumes/LaCie/HIGHSCHOOL/Media/Videos/Go Pro/MP.4/Philmont"
OUT = "/Users/tylercelotta/Desktop/AI_Project_Directory/ytb-edit-kit/videos/philmont/full_metadata.json"

def main():
    files = sorted([
        f for f in os.listdir(SRC)
        if not f.startswith("._") and f.upper().endswith((".MP4", ".MOV"))
    ])
    print(f"Found {len(files)} video files in {SRC}", flush=True)

    existing = {}
    if os.path.exists(OUT):
        for item in json.load(open(OUT)):
            existing[item["filename"]] = item

    records = []
    t0 = time.time()
    for i, fn in enumerate(files):
        if fn in existing and existing[fn].get("creation_time"):
            records.append(existing[fn])
            continue
        path = os.path.join(SRC, fn)
        r = subprocess.run(
            ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", "-show_streams", path],
            capture_output=True, text=True
        )
        if r.returncode != 0:
            print(f"  WARN: ffprobe failed for {fn}", flush=True)
            continue
        d = json.loads(r.stdout)
        fmt = d.get("format", {})
        vs = next((s for s in d.get("streams", []) if s.get("codec_type") == "video"), {})
        aus = next((s for s in d.get("streams", []) if s.get("codec_type") == "audio"), None)
        ct = fmt.get("tags", {}).get("creation_time", "")
        day = ct[:10] if ct else "unknown"
        fps_s = vs.get("r_frame_rate", "30/1")
        num, den = fps_s.split("/")
        fps = round(float(num) / float(den), 3) if float(den) else 30.0
        records.append({
            "filename": fn,
            "path": path,
            "duration": float(fmt.get("duration", 0)),
            "width": int(vs.get("width", 0)),
            "height": int(vs.get("height", 0)),
            "fps": fps,
            "codec": vs.get("codec_name", ""),
            "pix_fmt": vs.get("pix_fmt", ""),
            "has_audio": aus is not None,
            "audio_sr": int(aus.get("sample_rate", 0)) if aus else 0,
            "audio_ch": int(aus.get("channels", 0)) if aus else 0,
            "creation_time": ct,
            "day": day,
            "size_bytes": int(fmt.get("size", 0)),
        })
        if (i + 1) % 25 == 0 or (i + 1) == len(files):
            os.makedirs(os.path.dirname(OUT), exist_ok=True)
            with open(OUT, "w") as out:
                json.dump(records, out, indent=2)
            elapsed = time.time() - t0
            print(f"  Probed {i+1}/{len(files)} ({elapsed:.1f}s elapsed)", flush=True)

    # Sort chronologically by creation_time, then filename
    records.sort(key=lambda x: (x.get("creation_time") or "9999", x["filename"]))
    with open(OUT, "w") as out:
        json.dump(records, out, indent=2)

    total_dur = sum(x["duration"] for x in records)
    days = {}
    for x in records:
        days.setdefault(x["day"], [0, 0.0])
        days[x["day"]][0] += 1
        days[x["day"]][1] += x["duration"]
    print(f"\nSaved {len(records)} records to {OUT}")
    print(f"Total footage: {total_dur:.1f}s ({total_dur/60:.2f} min / {total_dur/3600:.2f} hr)")
    for d in sorted(days):
        print(f"  {d}: {days[d][0]:3d} clips | {days[d][1]/60:6.2f} min")

if __name__ == "__main__":
    main()
