import os
import subprocess
import json

src = "/Volumes/LaCie/HIGHSCHOOL/Media/Videos/Go Pro/MP.4/Philmont"
files = sorted([f for f in os.listdir(src) if f.endswith('.MP4')])

catalog = []
print(f"Cataloging {len(files)} clips...")

for i, f in enumerate(files):
    path = os.path.join(src, f)
    cmd = ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", "-show_streams", path]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode == 0:
        data = json.loads(res.stdout)
        duration = float(data.get("format", {}).get("duration", 0))
        width = 0
        height = 0
        for s in data.get("streams", []):
            if s.get("codec_type") == "video":
                width = int(s.get("width", 0))
                height = int(s.get("height", 0))
                break
        catalog.append({
            "index": i,
            "filename": f,
            "duration": duration,
            "width": width,
            "height": height
        })

output_path = "videos/philmont/footage_catalog.json"
os.makedirs("videos/philmont", exist_ok=True)
with open(output_path, "w") as out:
    json.dump(catalog, out, indent=2)

print(f"Catalog saved to {output_path}. Successfully cataloged {len(catalog)} clips.")
