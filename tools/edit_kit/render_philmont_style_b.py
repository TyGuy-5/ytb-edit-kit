#!/usr/bin/env python3
"""Non-destructive Python/FFmpeg renderer for Philmont Scout Ranch (Style B — L&L).

Features:
- Never modifies or overwrites files in raw Philmont/.
- Renders 1080p 30fps segments onto /Volumes/LaCie/.../philmont render/_tmp_segs/
  (keeps internal Mac SSD untouched!).
- Hardware-accelerated h264_videotoolbox (fallback: libx264 veryfast).
- Style B color grade: slightly desaturated greens + warm golden highlights.
- Dynamic framing: 2.35:1 black letterbox bars on B-roll; full 16:9 on natural vlog takes.
- 0.5s fade-to-black at chapter boundaries (+ 1.2s final outro fade).
- Minimalist Georgia serif title cards (black text on yellow highlight bar) overlaid cleanly
  on chapter openers.
- Clean 48kHz stereo on-trail audio (highpass 80Hz wind cut, gentle fades on every edge so
  zero pops/clicks occur, ambient trail bed fills silent clips like iPhone MOVs).
- Optional super-subtle (-24 dB) low-end boom on chapter openers from ytb-edit-kit/sfx/boom.wav.
- Concatenates losslessly, injects MP4 chapter metadata, auto-bumps version (v01, v02...),
  and supports --remix-music <file> later without re-encoding video.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generate_style_b_titles import render_title_card

KIT_ROOT = "/Users/tylercelotta/Desktop/AI_Project_Directory/ytb-edit-kit"
TIMELINE_JSON = os.path.join(KIT_ROOT, "videos/philmont/style_b_timeline.json")
CHAPTERS_META = os.path.join(KIT_ROOT, "videos/philmont/philmont_chapters.ffmetadata")
TITLES_DIR = os.path.join(KIT_ROOT, "videos/philmont/assets/titles")
AMBIENT_BED = os.path.join(KIT_ROOT, "videos/philmont/audio/ambient_trail_bed.wav")
BOOM_SFX = os.path.join(KIT_ROOT, "sfx/boom.wav")
RENDER_DIR = "/Volumes/LaCie/HIGHSCHOOL/Media/Videos/Go Pro/MP.4/philmont render"
SEG_DIR = os.path.join(RENDER_DIR, "_tmp_segs")

# 2.35:1 letterbox inside 1920x1080 -> active height 817, bars = 132px top & bottom
BAR_H = 132

# Style B warm film grade (slightly desaturated greens, warm golden highlights)
STYLE_B_GRADE = (
    "eq=contrast=1.06:saturation=0.92:brightness=0.01:gamma=1.02,"
    "colorbalance=rs=0.02:rm=0.03:rh=0.05:gs=-0.04:gm=-0.05:gh=-0.02:bs=-0.01:bm=-0.01:bh=-0.03"
)


def next_output_path(base_name="philmont_style_b"):
    v = 1
    while True:
        candidate = os.path.join(RENDER_DIR, f"{base_name}_v{v:02d}.mp4")
        if not os.path.exists(candidate):
            return candidate
        v += 1


def has_videotoolbox():
    r = subprocess.run(["ffmpeg", "-hide_banner", "-encoders"], capture_output=True, text=True)
    return "h264_videotoolbox" in r.stdout


def render_segment(clip, out_path, title_png, use_vt, use_boom):
    dur = float(clip["duration"])
    trim_start = float(clip.get("trim_start", 0.0))
    fade_in = float(clip.get("fade_in", 0.0))
    fade_out = float(clip.get("fade_out", 0.0))
    has_audio = bool(clip.get("has_audio", False))
    letterbox = bool(clip.get("letterbox", False))
    show_title = bool(clip.get("show_title", False)) and title_png and os.path.exists(title_png)

    # Video filter chain: drop to 30fps FIRST (4x faster on 120fps GoPro clips),
    # then scale+crop cleanly to 1920x1080 and apply Style B warm film grade.
    vf = [
        "fps=30",
        "scale=1920:1080:force_original_aspect_ratio=increase",
        "crop=1920:1080",
        "format=yuv420p",
        STYLE_B_GRADE,
    ]
    if letterbox:
        vf.append(f"drawbox=x=0:y=0:w=1920:h={BAR_H}:color=black:t=fill")
        vf.append(f"drawbox=x=0:y={1080 - BAR_H}:w=1920:h={BAR_H}:color=black:t=fill")

    if fade_in > 0:
        vf.append(f"fade=t=in:st=0:d={fade_in:.3f}")
    if fade_out > 0 and dur > fade_out:
        vf.append(f"fade=t=out:st={max(0.0, dur - fade_out):.3f}:d={fade_out:.3f}")

    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]
    # Input 0: source video clip (try hardware decode when VideoToolbox is available)
    if use_vt:
        cmd += ["-hwaccel", "videotoolbox"]
    if trim_start > 0:
        cmd += ["-ss", f"{trim_start:.3f}"]
    cmd += ["-t", f"{dur:.3f}", "-i", clip["path"]]

    fc_parts = []
    # Optional Input for title overlay PNG
    next_idx = 1
    if show_title:
        t_dur = min(4.2, max(2.0, dur - 0.8))
        cmd += ["-loop", "1", "-t", f"{dur:.3f}", "-i", title_png]
        title_idx = next_idx
        next_idx += 1
        fc_parts.append(f"[0:v]{','.join(vf)}[vbase]")
        fc_parts.append(
            f"[{title_idx}:v]format=rgba,fade=t=in:st=0.4:d=0.45:alpha=1,"
            f"fade=t=out:st={max(0.9, t_dur - 0.5):.3f}:d=0.5:alpha=1[tcard]"
        )
        fc_parts.append("[vbase][tcard]overlay=0:0:format=auto:shortest=1[vout]")
    else:
        fc_parts.append(f"[0:v]{','.join(vf)}[vout]")

    # Audio chain
    a_fade_in = max(0.08, fade_in)
    a_fade_out = max(0.08, fade_out)
    a_out_st = max(0.0, dur - a_fade_out)

    if has_audio:
        a_base = (
            f"[0:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,"
            f"highpass=f=80,alimiter=limit=0.92,"
            f"afade=t=in:st=0:d={a_fade_in:.3f},afade=t=out:st={a_out_st:.3f}:d={a_fade_out:.3f}"
        )
    else:
        # Use authentic ambient trail bed for silent clips (e.g. iPhone MOVs)
        cmd += ["-stream_loop", "-1", "-t", f"{dur:.3f}", "-i", AMBIENT_BED]
        amb_idx = next_idx
        next_idx += 1
        a_base = (
            f"[{amb_idx}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,"
            f"volume=0.35,"
            f"afade=t=in:st=0:d={a_fade_in:.3f},afade=t=out:st={a_out_st:.3f}:d={a_fade_out:.3f}"
        )

    if use_boom and clip.get("show_title") and os.path.exists(BOOM_SFX):
        cmd += ["-i", BOOM_SFX]
        boom_idx = next_idx
        next_idx += 1
        fc_parts.append(f"{a_base}[amain]")
        fc_parts.append(f"[{boom_idx}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,volume=0.10,apad=whole_dur={dur:.3f}[aboom]")
        fc_parts.append("[amain][aboom]amix=inputs=2:duration=first:normalize=0[aout]")
    else:
        fc_parts.append(f"{a_base}[aout]")

    cmd += [
        "-filter_complex", ";".join(fc_parts),
        "-map", "[vout]", "-map", "[aout]",
        "-t", f"{dur:.3f}",
    ]
    if use_vt:
        cmd += ["-c:v", "h264_videotoolbox", "-b:v", "8500k", "-maxrate", "11000k", "-bufsize", "16000k", "-allow_sw", "1"]
    else:
        cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "21"]

    cmd += [
        "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart",
        out_path,
    ]
    # Write atomically so a mid-render USB disconnect can never poison the segment cache
    tmp_path = out_path + ".part.mp4"
    cmd_out = cmd[:-1] + [tmp_path]
    r = subprocess.run(cmd_out, capture_output=True, text=True)
    if r.returncode != 0 and use_vt and "-hwaccel" in cmd_out:
        # Clean retry without hardware decode if a specific clip codec/format declines VideoToolbox decode
        cmd_sw = [x for i, x in enumerate(cmd_out) if not (x == "-hwaccel" or (i > 0 and cmd_out[i - 1] == "-hwaccel"))]
        r = subprocess.run(cmd_sw, capture_output=True, text=True)
    if r.returncode != 0:
        if os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass
        raise RuntimeError(f"FFmpeg failed on {clip['filename']}:\n{r.stderr[-800:]}")
    os.replace(tmp_path, out_path)


def remix_music(video_in, music_path, out_path, duck_db=-16.0):
    """Fast stream-copy video remix: duck music bed gently under on-trail audio."""
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", video_in,
        "-stream_loop", "-1", "-i", music_path,
        "-filter_complex",
        f"[1:a]aresample=48000,aformat=channel_layouts=stereo,volume={duck_db}dB[mus];"
        f"[0:a][mus]amix=inputs=2:duration=first:dropout_transition=3:normalize=0,alimiter=limit=0.95[aout]",
        "-map", "0:v", "-map", "[aout]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart",
        out_path,
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"Music remix failed:\n{r.stderr[-800:]}")
    print(f"Remixed with music -> {out_path}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-clips", type=int, default=0, help="Optional cap for smoke test")
    parser.add_argument("--keep-tmp", action="store_true", help="Keep rendered segment cache")
    parser.add_argument("--no-boom", action="store_true", help="Disable subtle chapter-open boom")
    parser.add_argument("--remix-music", type=str, default="", help="Drop-in music track to remix onto latest render")
    parser.add_argument("--video-in", type=str, default="", help="Input MP4 for --remix-music")
    args = parser.parse_args()

    os.makedirs(RENDER_DIR, exist_ok=True)

    if args.remix_music:
        if not args.video_in or not os.path.exists(args.video_in):
            raise SystemExit("Pass --video-in <existing_render.mp4> with --remix-music")
        out_path = next_output_path("philmont_style_b_music")
        remix_music(args.video_in, args.remix_music, out_path)
        return

    tl = json.load(open(TIMELINE_JSON))
    clips = tl["clips"]
    if args.max_clips > 0:
        clips = clips[:args.max_clips]

    os.makedirs(SEG_DIR, exist_ok=True)
    os.makedirs(TITLES_DIR, exist_ok=True)

    # Pre-generate minimalist serif title cards for all chapters
    title_map = {}
    for ch in tl["chapters"]:
        png = os.path.join(TITLES_DIR, f"chapter_{ch['chapter_index']:02d}.png")
        render_title_card(png, ch["title"], ch["subtitle"], centered=True)
        title_map[ch["chapter_index"]] = png
    print(f"Prepared {len(title_map)} minimalist serif title cards in {TITLES_DIR}", flush=True)

    use_vt = has_videotoolbox()
    print(f"Encoder: {'h264_videotoolbox (hardware)' if use_vt else 'libx264 (software)'}", flush=True)
    print(f"Rendering {len(clips)} clips -> temp cache {SEG_DIR}", flush=True)

    def wait_for_drive(clip_path, max_wait=360):
        waited = 0
        while not os.path.exists(clip_path):
            if waited == 0:
                print(f"  ! Drive disconnected waiting for {clip_path} (will retry up to {max_wait}s)...", flush=True)
            if waited >= max_wait:
                raise RuntimeError(f"LaCie drive did not reconnect within {max_wait}s for {clip_path}")
            time.sleep(5)
            waited += 5
        if waited > 0:
            print(f"  ! Drive reconnected after {waited}s — resuming!", flush=True)
            os.makedirs(SEG_DIR, exist_ok=True)

    t0 = time.time()
    seg_paths = []
    for i, clip in enumerate(clips):
        seg_name = f"seg_{clip['order']:04d}_{os.path.splitext(clip['filename'])[0]}.mp4"
        seg_path = os.path.join(SEG_DIR, seg_name)
        seg_paths.append(seg_path)
        wait_for_drive(clip["path"])
        if os.path.exists(seg_path) and os.path.getsize(seg_path) > 10000:
            print(f"  [{i+1:3d}/{len(clips)}] CACHED {seg_name}", flush=True)
            continue
        ct0 = time.time()
        last_err = None
        for attempt in range(3):
            try:
                wait_for_drive(clip["path"])
                render_segment(
                    clip, seg_path,
                    title_map.get(clip["chapter_index"]),
                    use_vt=use_vt,
                    use_boom=(not args.no_boom),
                )
                last_err = None
                break
            except RuntimeError as e:
                last_err = e
                print(f"  ! Attempt {attempt+1}/3 failed for {clip['filename']}: {str(e)[:200]}", flush=True)
                time.sleep(10)
        if last_err is not None:
            raise last_err
        elapsed = time.time() - ct0
        total_el = time.time() - t0
        remaining = len(clips) - (i + 1)
        print(f"  [{i+1:3d}/{len(clips)}] {clip['filename']} ({clip['duration']:.1f}s, {clip['mode']}) done in {elapsed:.1f}s | {remaining} left", flush=True)

    # Write concat list
    concat_txt = os.path.join(SEG_DIR, "concat.txt")
    with open(concat_txt, "w") as f:
        for p in seg_paths:
            esc = p.replace("'", "'\\''")
            f.write(f"file '{esc}'\n")

    # Concatenate losslessly + inject chapter metadata
    base = "philmont_style_b_test" if args.max_clips > 0 else "philmont_style_b"
    out_mp4 = next_output_path(base)
    print(f"\nConcatenating {len(seg_paths)} segments -> {out_mp4}", flush=True)
    concat_cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "concat", "-safe", "0", "-i", concat_txt,
    ]
    if args.max_clips == 0 and os.path.exists(CHAPTERS_META):
        concat_cmd += ["-i", CHAPTERS_META, "-map_metadata", "1", "-map_chapters", "1"]
    concat_cmd += ["-c", "copy", "-movflags", "+faststart", out_mp4]

    r = subprocess.run(concat_cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"Concat failed:\n{r.stderr[-1000:]}")

    sz_mb = os.path.getsize(out_mp4) / (1024 * 1024)
    print(f"\nSUCCESS: Rendered {out_mp4} ({sz_mb:.1f} MB) in {(time.time() - t0)/60:.2f} min", flush=True)

    if not args.keep_tmp and args.max_clips == 0:
        shutil.rmtree(SEG_DIR, ignore_errors=True)
        print(f"Cleaned up temporary segment cache: {SEG_DIR}", flush=True)


if __name__ == "__main__":
    main()
