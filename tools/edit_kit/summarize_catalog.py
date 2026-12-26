import json

with open("videos/philmont/footage_catalog.json", "r") as f:
    catalog = json.load(f)

total_dur = sum(c["duration"] for c in catalog)
print(f"Total cataloged clips: {len(catalog)}")
print(f"Total combined duration: {total_dur:.2f} seconds ({total_dur/3600:.2f} hours)")

print("\nFirst 10 clips:")
for c in catalog[:10]:
    print(f" - {c['filename']}: {c['duration']:.2f}s ({c['width']}x{c['height']})")

print("\nLast 10 clips:")
for c in catalog[-10:]:
    print(f" - {c['filename']}: {c['duration']:.2f}s ({c['width']}x{c['height']})")
