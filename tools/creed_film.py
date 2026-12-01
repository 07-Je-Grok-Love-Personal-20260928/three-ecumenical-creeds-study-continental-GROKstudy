"""Render the self-hosted, silent four-scene history film with burned-in captions."""
from pathlib import Path
import argparse
import math
import subprocess

from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg


SCENES = (
    ("约 400 年", "罗马与阿奎莱亚", "拉丁西方的洗礼教导", "受洗者在三一之名中承认同一救恩。"),
    ("325 年", "尼西亚", "希腊语教会的会议与争论", "圣子永恒受生，与父同具神性。"),
    ("381／451 年", "君士坦丁堡与迦克墩", "博斯普鲁斯两岸的认信", "圣灵与父子同受敬拜。中保是真神、真人。"),
    ("约 5–6 世纪", "拉丁西方", "《亚他那修信经》的教理表达", "一体三位，一位二性。成文者无定论。"),
)
COLORS = ("#85d5c4", "#f1bd76", "#b7a9ee", "#eda5ba")
WIDTH, HEIGHT = 960, 540
FPS, SECONDS = 15, 5


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--font", type=Path, required=True, help="Path to a Chinese font")
    args = parser.parse_args()
    fonts = [ImageFont.truetype(str(args.font), size) for size in (20, 24, 39, 48)]
    assets = Path(__file__).resolve().parents[1] / "assets"
    encoder = imageio_ffmpeg.get_ffmpeg_exe()
    with subprocess.Popen(
        [encoder, "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{WIDTH}x{HEIGHT}", "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264",
         "-pix_fmt", "yuv420p", "-crf", "24", "-movflags", "+faststart", str(assets / "creed-cities.mp4")],
        stdin=subprocess.PIPE,
    ) as process:
        for i, (date, place, context, lesson) in enumerate(SCENES):
            for tick in range(FPS * SECONDS):
                image = Image.new("RGB", (WIDTH, HEIGHT), "#122938")
                draw = ImageDraw.Draw(image)
                c = COLORS[i]
                for start in range(0, WIDTH, 48):
                    draw.line((start, 0, start, HEIGHT), fill="#193443", width=1)
                for start in range(0, HEIGHT, 48):
                    draw.line((0, start, WIDTH, start), fill="#193443", width=1)
                draw.rounded_rectangle((56, 48, 904, 490), radius=28, fill="#162f40", outline="#385461", width=2)
                draw.text((94, 76), "三大信经 · 四个历史现场", fill="#cfdee1", font=fonts[0])
                draw.text((94, 132), date, fill=c, font=fonts[2])
                draw.text((94, 196), place, fill="#fff7e4", font=fonts[3])
                draw.text((96, 274), context, fill="#cadde0", font=fonts[1])
                draw.rounded_rectangle((88, 326, 872, 399), radius=14, fill="#1d3b4a")
                draw.text((110, 348), lesson, fill="#fff7e4", font=fonts[1])
                nodes = (118, 362, 604, 846)
                draw.line((nodes[0], 445, nodes[-1], 445), fill="#4b6874", width=3)
                progress = i + min(tick / (FPS * SECONDS), 1)
                end = min(nodes[-1], nodes[0] + (nodes[1] - nodes[0]) * progress)
                draw.line((nodes[0], 445, end, 445), fill=c, width=3)
                for j, x in enumerate(nodes):
                    radius = 7 + round(2 * math.sin(tick / FPS * 3)) if i == j else 5
                    draw.ellipse((x - radius, 445 - radius, x + radius, 445 + radius),
                                 fill=COLORS[j] if j <= i else "#70909c")
                if i == 0 and tick == 0:
                    image.save(assets / "creed-cities.webp", quality=84)
                process.stdin.write(image.tobytes())
        process.stdin.close()
        if process.wait():
            raise SystemExit("Video encoding failed")


if __name__ == "__main__":
    main()
