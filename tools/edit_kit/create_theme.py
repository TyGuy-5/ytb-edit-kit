import os

theme_code = '''# Design system tokens for Philmont video
theme = {
    "background": "#111111",
    "text": "#FFFFFF",
    "accent": "#E5A93B",
    "font_title": "Montserrat Black",
    "font_body": "Inter",
}
'''

with open("videos/philmont/project/theme.py", "w") as f:
    f.write(theme_code)

print("Created videos/philmont/project/theme.py successfully!")
