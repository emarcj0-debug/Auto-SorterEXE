"""Generate tutorial images for the Auto Sort app."""
from PIL import Image, ImageDraw, ImageFont

def create_start_watching_image():
    """Create a simple tutorial image showing the Start Watching button."""
    w, h = 500, 120
    img = Image.new("RGB", (w, h), "#1e1e2e")
    draw = ImageDraw.Draw(img)

    # Draw a rounded-rect button shape
    btn_x, btn_y = 120, 30
    btn_w, btn_h = 260, 55
    draw.rounded_rectangle(
        [btn_x, btn_y, btn_x + btn_w, btn_y + btn_h],
        radius=8,
        fill="#22c55e"
    )

    # Button text
    try:
        font = ImageFont.truetype("segoeui.ttf", 18)
    except:
        font = ImageFont.load_default()

    text = "Start Watching"
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx = btn_x + (btn_w - tw) // 2
    ty = btn_y + (btn_h - th) // 2
    draw.text((tx, ty), text, fill="white", font=font)

    # Arrow pointing to button
    draw.line([(btn_x - 40, btn_y + btn_h // 2), (btn_x - 5, btn_y + btn_h // 2)], fill="#f59e0b", width=3)
    draw.polygon([(btn_x - 5, btn_y + btn_h // 2 - 8), (btn_x - 5, btn_y + btn_h // 2 + 8), (btn_x + 5, btn_y + btn_h // 2)], fill="#f59e0b")

    # Label
    try:
        label_font = ImageFont.truetype("segoeui.ttf", 13)
    except:
        label_font = ImageFont.load_default()
    draw.text((10, btn_y + btn_h // 2 - 8), "Click here", fill="#f59e0b", font=label_font)

    img.save("Images/start-watching.PNG")
    print("Created Images/start-watching.PNG")


def create_sort_now_image():
    """Create a simple tutorial image showing the Sort Now button."""
    w, h = 500, 120
    img = Image.new("RGB", (w, h), "#1e1e2e")
    draw = ImageDraw.Draw(img)

    btn_x, btn_y = 120, 30
    btn_w, btn_h = 260, 55
    draw.rounded_rectangle(
        [btn_x, btn_y, btn_x + btn_w, btn_y + btn_h],
        radius=8,
        fill="#7c3aed"
    )

    try:
        font = ImageFont.truetype("segoeui.ttf", 18)
    except:
        font = ImageFont.load_default()

    text = "Sort Now"
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx = btn_x + (btn_w - tw) // 2
    ty = btn_y + (btn_h - th) // 2
    draw.text((tx, ty), text, fill="white", font=font)

    draw.line([(btn_x - 40, btn_y + btn_h // 2), (btn_x - 5, btn_y + btn_h // 2)], fill="#f59e0b", width=3)
    draw.polygon([(btn_x - 5, btn_y + btn_h // 2 - 8), (btn_x - 5, btn_y + btn_h // 2 + 8), (btn_x + 5, btn_y + btn_h // 2)], fill="#f59e0b")

    try:
        label_font = ImageFont.truetype("segoeui.ttf", 13)
    except:
        label_font = ImageFont.load_default()
    draw.text((10, btn_y + btn_h // 2 - 8), "Click here", fill="#f59e0b", font=label_font)

    img.save("Images/sort-now.PNG")
    print("Created Images/sort-now.PNG")


if __name__ == "__main__":
    create_start_watching_image()
    create_sort_now_image()
