#!/usr/bin/env python3
"""Render minimalist Style B (L&L) serif title cards as 1920x1080 RGBA PNGs.
Uses classic Georgia serif: black text on a warm golden-yellow highlight bar,
with clean white serif subtitle text below (matching Style B rules)."""
import os
from PIL import Image, ImageDraw, ImageFont

FONT_BOLD = "/System/Library/Fonts/Supplemental/Georgia Bold.ttf"
FONT_REG = "/System/Library/Fonts/Supplemental/Georgia.ttf"
FONT_ITALIC = "/System/Library/Fonts/Supplemental/Georgia Italic.ttf"

YELLOW = (242, 208, 78, 255)   # Warm L&L-style golden yellow highlight bar
BLACK = (18, 18, 18, 255)
WHITE = (252, 250, 245, 255)
SHADOW = (0, 0, 0, 200)

W, H = 1920, 1080


def render_title_card(out_path, title, subtitle="", centered=True):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    title_font = ImageFont.truetype(FONT_BOLD, 66 if centered else 50)
    sub_font = ImageFont.truetype(FONT_REG, 30 if centered else 24)

    tb = draw.textbbox((0, 0), title, font=title_font)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]

    pad_x = 34 if centered else 24
    pad_y = 18 if centered else 14

    if centered:
        bx = (W - tw) // 2 - pad_x
        by = int(H * 0.44) - th // 2 - pad_y
    else:
        # Subtle lower-left placement well above YouTube player bar (y <= 760)
        bx = 110
        by = 640

    box = (bx, by, bx + tw + pad_x * 2, by + th + pad_y * 2)

    # Subtle soft drop shadow behind highlight bar for legibility over bright sky
    shadow_box = (box[0] + 4, box[1] + 5, box[2] + 4, box[3] + 5)
    draw.rectangle(shadow_box, fill=(0, 0, 0, 90))
    # Solid yellow highlight bar
    draw.rectangle(box, fill=YELLOW)

    # Draw black serif title centered inside bar
    tx = box[0] + pad_x - tb[0]
    ty = box[1] + pad_y - tb[1]
    draw.text((tx, ty), title, font=title_font, fill=BLACK)

    if subtitle:
        sb = draw.textbbox((0, 0), subtitle, font=sub_font)
        sw = sb[2] - sb[0]
        if centered:
            sx = (W - sw) // 2 - sb[0]
        else:
            sx = bx - sb[0]
        sy = box[3] + 18 - sb[1]
        # Crisp dark halo shadow for clean legibility over sunlit skies
        for dx, dy in [(-1, 1), (1, 1), (2, 2), (0, 2), (2, 3)]:
            draw.text((sx + dx, sy + dy), subtitle, font=sub_font, fill=(0, 0, 0, 110))
        draw.text((sx, sy), subtitle, font=sub_font, fill=WHITE)

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    img.save(out_path, "PNG")
    return out_path


if __name__ == "__main__":
    test_out = "/Users/tylercelotta/Desktop/AI_Project_Directory/ytb-edit-kit/videos/philmont/assets/titles/_test.png"
    render_title_card(test_out, "PHILMONT SCOUT RANCH", "June 20 – July 3, 2023  ·  New Mexico Backcountry", centered=True)
    print("Generated test title card:", test_out)
