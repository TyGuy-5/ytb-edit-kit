import os
import subprocess
import json

src = "/Volumes/LaCie/HIGHSCHOOL/Media/Videos/Go Pro/MP.4/Philmont"
files = sorted([f for f in os.listdir(src) if f.endswith('.MP4')])

print(f"Total available Philmont clips: {len(files)}")

# Let's inspect a sample of durations to estimate total movie length
sample_size = 50
sampled_duration = 0
valid_count = 0

for f in files[:sample_size]:
    path = os.path.join(src, f)
    cmd = ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", path]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode == 0:
        data = json.loads(res.stdout)
        if "format" in data and "duration" in data["format"]:
            sampled_duration += float(data["format"]["duration"])
            valid_count += 1

avg_duration = sampled_duration / valid_count if valid_count > 0 else 100
estimated_total_seconds = avg_duration * len(files)
print(f"Estimated total raw footage duration: {estimated_total_seconds:.2f} seconds ({estimated_total_seconds/3600:.2f} hours)")
