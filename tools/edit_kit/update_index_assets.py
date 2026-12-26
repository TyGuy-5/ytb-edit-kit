import json
import os

with open("videos/philmont/curated_45min_plan.json", "r") as f:
    clips = json.load(f)

# Copy or symlink source clips into assets folder so relative paths work cleanly
assets_dir = "/Volumes/LaCie/HIGHSCHOOL/Media/Videos/Go Pro/MP.4/philmont render/assets"
os.makedirs(assets_dir, exist_ok=True)

print("Copying / linking files to assets directory...")
for c in clips:
    filename = c["filename"]
    src_path = f"/Volumes/LaCie/HIGHSCHOOL/Media/Videos/Go Pro/MP.4/Philmont/{filename}"
    dst_path = os.path.join(assets_dir, filename)
    if os.path.exists(src_path) and not os.path.exists(dst_path):
        os.symlink(src_path, dst_path)

html_content = """<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <title>Philmont Scout Ranch - Full Feature Documentary (45 Min)</title>
  <style>
    body { margin: 0; background: #111111; overflow: hidden; font-family: 'Inter', sans-serif; }
    .clip { width: 1920px; height: 1080px; position: absolute; top: 0; left: 0; }
    video { width: 1920px; height: 1080px; object-fit: cover; }
    
    /* Outdoorsy Pastel Typography Styles (Non-intrusive bottom corner) */
    .label {
      position: absolute;
      bottom: 90px;
      left: 90px;
      background: rgba(244, 238, 224, 0.94);
      color: #2F3E46;
      font-family: 'Montserrat', sans-serif;
      font-weight: 800;
      font-size: 38px;
      letter-spacing: 2px;
      padding: 18px 32px;
      border-radius: 4px;
      box-shadow: 0 10px 30px rgba(0,0,0,0.3);
      border-left: 10px solid #84A98C;
    }
  </style>
</head>
<body>
  <div id="root" data-composition-id="philmont-feature" data-width="1920" data-height="1080" data-duration="2721.64" data-no-timeline style="width: 1920px; height: 1080px; position: relative;">
"""

current_time = 0.0
for i, c in enumerate(clips):
    filename = c["filename"]
    dur = c["duration"]
    html_content += f'    <!-- Clip {i+1}: {filename} ({dur:.2f}s) -->\n'
    html_content += f'    <video id="clip-{i+1}" class="clip" src="assets/{filename}" data-start="{current_time:.2f}" data-duration="{dur:.2f}" autoplay></video>\n'
    
    if i == 0:
        html_content += f'    <div id="title-start" class="clip label" data-start="2.0" data-duration="6.0">PHILMONT SCOUT RANCH &bull; THE START</div>\n'
    elif i == 40:
        html_content += f'    <div id="title-mid1" class="clip label" data-start="{current_time:.2f}" data-duration="6.0">DAY 4 &bull; DEEP IN THE BACKCOUNTRY</div>\n'
    elif i == 85:
        html_content += f'    <div id="title-mid2" class="clip label" data-start="{current_time:.2f}" data-duration="6.0">THE TOOTH OF TIME &bull; THE SUMMIT</div>\n'
        
    current_time += dur

html_content += """
    <script>
      window.__timelines = window.__timelines || {};
      window.__timelines["philmont-feature"] = { duration: 2721.64, fps: 30, tracks: [] };
    </script>
  </div>
</body>
</html>
"""

output_html_path = "/Volumes/LaCie/HIGHSCHOOL/Media/Videos/Go Pro/MP.4/philmont render/index.html"
with open(output_html_path, "w") as out:
    out.write(html_content)

print(f"Updated index.html to use local assets/ relative paths successfully.")
