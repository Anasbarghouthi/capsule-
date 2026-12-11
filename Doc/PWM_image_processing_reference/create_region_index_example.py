"""Create a visual example of the row-major LED region indexing."""

from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont


PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))
from project_data_paths import image_path
INPUT_IMAGE = image_path("PWM without AI/Image_Processing/result/5.png")
OUTPUT_IMAGE = image_path("PWM without AI/Image_Processing/region_indexing_example.png")
ROWS = 4
COLUMNS = 4


def load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """Load a clear Windows font and fall back to Pillow's default font."""
    font_path = Path("C:/Windows/Fonts/arialbd.ttf")
    if font_path.exists():
        return ImageFont.truetype(str(font_path), size=size)
    return ImageFont.load_default()


def main() -> None:
    """Draw a 4x4 grid with LED1 through LED16 in row-major order."""
    if not INPUT_IMAGE.exists():
        raise FileNotFoundError(f"Example input image was not found: {INPUT_IMAGE}")

    with Image.open(INPUT_IMAGE) as source:
        image = source.convert("RGB")

    width, height = image.size
    banner_height = max(70, height // 8)
    canvas = Image.new("RGB", (width, height + banner_height), "#101820")
    canvas.paste(image, (0, banner_height))

    draw = ImageDraw.Draw(canvas, "RGBA")
    title_font = load_font(max(22, width // 32))
    label_font = load_font(max(20, min(width, height) // 22))

    title = "4 x 4 region indexing: top-left to bottom-right"
    draw.text(
        (width // 2, banner_height // 2),
        title,
        font=title_font,
        anchor="mm",
        fill="white",
    )

    x_edges = [round(column * width / COLUMNS) for column in range(COLUMNS + 1)]
    y_edges = [
        banner_height + round(row * height / ROWS) for row in range(ROWS + 1)
    ]

    grid_color = (0, 240, 255, 255)
    line_width = max(3, width // 200)

    for x_position in x_edges:
        draw.line(
            [(x_position, banner_height), (x_position, banner_height + height)],
            fill=grid_color,
            width=line_width,
        )
    for y_position in y_edges:
        draw.line(
            [(0, y_position), (width, y_position)],
            fill=grid_color,
            width=line_width,
        )

    for row in range(ROWS):
        for column in range(COLUMNS):
            led_number = row * COLUMNS + column + 1
            center_x = (x_edges[column] + x_edges[column + 1]) // 2
            center_y = (y_edges[row] + y_edges[row + 1]) // 2
            label = f"LED{led_number}"

            text_box = draw.textbbox(
                (center_x, center_y),
                label,
                font=label_font,
                anchor="mm",
                stroke_width=2,
            )
            padding = 8
            draw.rounded_rectangle(
                (
                    text_box[0] - padding,
                    text_box[1] - padding,
                    text_box[2] + padding,
                    text_box[3] + padding,
                ),
                radius=8,
                fill=(0, 0, 0, 155),
                outline=(255, 255, 255, 210),
                width=2,
            )
            draw.text(
                (center_x, center_y),
                label,
                font=label_font,
                anchor="mm",
                fill="white",
                stroke_width=2,
                stroke_fill="black",
            )

    canvas.save(OUTPUT_IMAGE, format="PNG")
    print(f"Saved indexing example to: {OUTPUT_IMAGE}")


if __name__ == "__main__":
    main()
