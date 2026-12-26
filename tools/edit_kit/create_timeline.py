import os

# Create a sample HyperFrames storyboard/shots.py for Philmont Act I
shots_code = '''from hyperframes import *
from theme import theme

def shots():
    return [
        # Shot 1: Cold Open Scenic B-Roll (Letterbox 2.35:1, ambient nature audio)
        Shot(
            duration=5.0,
            video="videos/philmont/assets/chopped/cold_open_scenic.mp4",
            letterbox=2.35,
            filters="eq=contrast=1.1:saturation=0.95", # Filmic L&L look
        ),
        
        # Shot 2: Base Camp Arrival & Date/Location Label (Stuff Made Here style)
        Shot(
            duration=4.0,
            video="videos/philmont/assets/chopped/day1_basecamp.mp4",
            overlay=BoxLabel(
                text="PHILMONT SCOUT RANCH — DAY 1",
                font="Montserrat Black",
                size=48,
                bg="#111111",
                color="#FFFFFF",
                accent="#E5A93B",
            ),
            sfx="whoosh",
        ),
        
        # Shot 3: Hitting the Trail with a 15% punch-in
        Shot(
            duration=4.0,
            video="videos/philmont/assets/chopped/day1_trail.mp4",
            zoom=1.15,
            sfx="pop",
        ),
    ]
'''

os.makedirs("videos/philmont/project", exist_ok=True)
with open("videos/philmont/project/shots.py", "w") as f:
    f.write(shots_code)

print("Created videos/philmont/project/shots.py successfully!")
