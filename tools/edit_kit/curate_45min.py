import json

with open("videos/philmont/footage_catalog.json", "r") as f:
    catalog = json.load(f)

# Let's curate a feature runtime of ~45 minutes (2,700 seconds) to 60 minutes (3,600 seconds)
# We select every Nth clip or curate clips to reach a target duration.
target_duration_sec = 45 * 60 # 45 minutes = 2700 seconds

selected_clips = []
current_dur = 0

for clip in catalog:
    if current_dur < target_duration_sec:
        selected_clips.append(clip)
        current_dur += clip["duration"]
    else:
        break

print(f"Curated {len(selected_clips)} clips out of {len(catalog)} total clips.")
print(f"Total curated runtime: {current_dur:.2f} seconds ({current_dur/60:.2f} minutes)")

with open("videos/philmont/curated_45min_plan.json", "w") as out:
    json.dump(selected_clips, out, indent=2)

print("Curated 45-minute plan saved to videos/philmont/curated_45min_plan.json")
