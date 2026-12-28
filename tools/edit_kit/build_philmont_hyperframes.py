#!/usr/bin/env python3
"""Update the editable HyperFrames HTML project (both in ytb-edit-kit and philmont render/)
to mirror the Style B (L&L) full-trek documentary timeline."""
import json
import os

KIT_ROOT = "/Users/tylercelotta/Desktop/AI_Project_Directory/ytb-edit-kit"
TIMELINE_JSON = os.path.join(KIT_ROOT, "videos/philmont/style_b_timeline.json")
LOCAL_HTML = os.path.join(KIT_ROOT, "videos/philmont/project/feature_style_b.html")
LACIE_HTML = "/Volumes/LaCie/HIGHSCHOOL/Media/Videos/Go Pro/MP.4/philmont render/feature_index.html"


def build_html():
    tl = json.load(open(TIMELINE_JSON))
    dur = tl["total_duration"]
    parts = [f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Philmont Scout Ranch (2023) — Style B Feature</title>
  <style>
    body {{ margin: 0; background: #000000; overflow: hidden; font-family: Georgia, serif; }}
    .clip {{ width: 1920px; height: 1080px; position: absolute; top: 0; left: 0; }}
    video {{
      width: 1920px; height: 1080px; object-fit: cover;
      filter: contrast(1.06) saturate(0.92) sepia(0.06);
    }}
    .letterbox-top, .letterbox-bot {{
      position: absolute; left: 0; width: 1920px; height: 132px;
      background: #000; z-index: 5; pointer-events: none;
    }}
    .letterbox-top {{ top: 0; }}
    .letterbox-bot {{ bottom: 0; }}
    .title-wrap {{
      position: absolute; inset: 0; display: flex; flex-direction: column;
      align-items: center; justify-content: center; z-index: 10; pointer-events: none;
    }}
    .title-bar {{
      background: #F2D04E; color: #121212; font-family: Georgia, serif; font-weight: 700;
      font-size: 62px; padding: 16px 34px; box-shadow: 4px 5px 0 rgba(0,0,0,0.35);
    }}
    .title-sub {{
      margin-top: 18px; color: #FCFAF5; font-family: Georgia, serif; font-size: 28px;
      text-shadow: 2px 2px 6px rgba(0,0,0,0.7);
    }}
  </style>
</head>
<body>
  <div id="root" data-composition-id="philmont-style-b" data-width="1920" data-height="1080" data-duration="{dur:.2f}" data-no-timeline style="width:1920px;height:1080px;position:relative;background:#000;">
''']

    for c in tl["clips"]:
        st = c["timeline_start"]
        d = c["duration"]
        ts = c["trim_start"]
        cid = f"clip-{c['order']}"
        parts.append(
            f'    <!-- {c["order"]}. Ch{c["chapter_index"]} {c["filename"]} [{c["mode"]}] -->\n'
            f'    <video id="{cid}" class="clip" src="{c["path"]}" data-start="{st:.2f}" data-duration="{d:.2f}" data-media-start="{ts:.2f}" muted></video>\n'
        )
        if c["letterbox"]:
            parts.append(
                f'    <div class="letterbox-top" data-start="{st:.2f}" data-duration="{d:.2f}"></div>\n'
                f'    <div class="letterbox-bot" data-start="{st:.2f}" data-duration="{d:.2f}"></div>\n'
            )
        if c["show_title"]:
            td = min(4.2, max(2.0, d - 0.8))
            parts.append(
                f'    <div class="title-wrap" data-start="{st + 0.4:.2f}" data-duration="{td:.2f}">\n'
                f'      <div class="title-bar">{c["title_text"]}</div>\n'
                f'      <div class="title-sub">{c["subtitle_text"]}</div>\n'
                f'    </div>\n'
            )

    parts.append(f'''    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["philmont-style-b"] = {{ duration: {dur:.2f}, fps: 30, tracks: [] }};
    </script>
  </div>
</body>
</html>
''')
    html = "".join(parts)
    os.makedirs(os.path.dirname(LOCAL_HTML), exist_ok=True)
    open(LOCAL_HTML, "w").write(html)
    print("Wrote local HyperFrames composition:", LOCAL_HTML)

    if os.path.isdir(os.path.dirname(LACIE_HTML)):
        open(LACIE_HTML, "w").write(html)
        print("Wrote LaCie HyperFrames composition:", LACIE_HTML)


if __name__ == "__main__":
    build_html()
