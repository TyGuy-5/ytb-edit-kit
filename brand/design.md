# Design System (Philmont & Channel Style)
*Locked on: December 26, 2026*

## Personality
Cinematic, nostalgic, immersive outdoor documentary (Blending Stuff Made Here tight pacing & labels with L&L scenic outdoor vlog aesthetics).

## Colors & Background
- **Background:** `#111111` (Rich dark charcoal)
- **Primary Text:** `#FFFFFF` (Clean white)
- **Accent:** `#E5A93B` (Warm golden outdoor highlight)
- **Secondary Accent:** `#3B82F6` (Cool sky blue for map/elevation touches)

## Typography
- **Title Font:** Montserrat Black (Bold all-caps sans-serif for dates, locations, and major chapter cards inside solid black boxes).
- **Body Font:** Inter (Clean readable captions & clean UI text).
- **Mono Font:** JetBrains Mono (For timestamps, elevation numbers, and coordinates).

## Captions & Text Style
- **Position:** Bottom (kept above the lower 30% of frame so YouTube UI never covers it).
- **Style:** Two-line dynamic word highlighting or clean static text.
- **Labels:** Solid black boxes with white text or warm golden accent highlight bars (L&L style).

## Audio & SFX
- **Music Bed:** Acoustic guitar / folk indie textures mixed with continuous on-trail ambient sound.
- **SFX:** Whooshes, pops, and subtle clicks from `sfx/` attached to text overlays and scene transitions. Voice is always primary (-18 dB ducking on background bed).

## Pacing & Limits
- **Max Hold:** 4.5 seconds on B-roll without motion or cut; talking head silences > 0.35s removed.
- **Zooms:** Subtle 15% digital punch-ins on punchlines or key moments. Letterbox 2.35:1 bars for scenic B-roll.

## Never List
- Flashy preset glitch/spin transitions.
- More than one animated element entering simultaneously.
- Paraphrased captions (always use exact script words).
- Taskbars, browser chrome, or tool pop-ups in screen recordings.

## Dated Edit Notes
- **2026-12-27 (Philmont Feature):** Use **mostly Style B (L&L)**: natural handheld takes (15–45s), B-roll montages framed with **2.35:1 black letterbox bars** (full 16:9 for talking/dialogue segments), slightly desaturated greens + warm golden highlights, **0.5s fade-to-black** between chapters, minimalist serif titles (**Georgia**) in black text on a yellow highlight bar (titles only), continuous on-trail ambient audio ready for a music bed drop-in later, and **no cartoon SFX**. Deliver ~30–45 min full feature across all trek days (June 20 – July 3, 2023), rendered at **1080p MP4** into `/Volumes/LaCie/HIGHSCHOOL/Media/Videos/Go Pro/MP.4/philmont render/` alongside non-destructive Python/FFmpeg scripts and HyperFrames project files.
