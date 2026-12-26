import os
import subprocess
import json

src_dir = "/Volumes/LaCie/HIGHSCHOOL/Media/Videos/Go Pro/MP.4/Philmont"
output_dir = "videos/philmont/assets/clips"
os.makedirs(output_dir, exist_ok=True)

# Let's inspect a few key clips across the sequence to check their duration and content
# We have 436 MP4s ranging from GH010203.MP4 to GH010639.MP4
# Let's write a helper script to probe duration of clips and find candidate scenic / dialogue clips.

print("Asset directory ready:", output_dir)
