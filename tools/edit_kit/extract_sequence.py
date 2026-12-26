import os
import subprocess

src_dir = "/Volumes/LaCie/HIGHSCHOOL/Media/Videos/Go Pro/MP.4/Philmont"
output_dir = "videos/philmont/assets/chopped"
os.makedirs(output_dir, exist_ok=True)

# Helper function to extract a clean subclip using ffmpeg (fast stream copy or re-encode)
def extract_clip(filename, start_time, duration, output_name):
    src_path = os.path.join(src_dir, filename)
    out_path = os.path.join(output_dir, output_name)
    
    cmd = [
        "ffmpeg", "-y",
        "-ss", str(start_time),
        "-i", src_path,
        "-t", str(duration),
        "-c:v", "libx264", "-crf", "18", "-preset", "fast",
        "-c:a", "aac", "-b:a", "192k",
        out_path
    ]
    print(f"Extracting {output_name} from {filename} ({start_time}s for {duration}s)...")
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

if __name__ == "__main__":
    # Example extraction for our Cold Open and Day 1 sequence based on our shot plan:
    # 1. Cold open scenic sweep from GH010203.MP4 (first 5 seconds)
    extract_clip("GH010203.MP4", 0, 5.0, "cold_open_scenic.mp4")
    
    # 2. Base camp arrival from GH010207.MP4 (first 4 seconds)
    extract_clip("GH010207.MP4", 2.0, 4.0, "day1_basecamp.mp4")
    
    # 3. Hitting the trail from GH010213.MP4 (first 4 seconds)
    extract_clip("GH010213.MP4", 0, 4.0, "day1_trail.mp4")
    
    print("Done extracting initial sequence clips to", output_dir)
