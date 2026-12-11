"""Rebuild the local 30 fps test stimulus from the three clips in CapCut project 1211."""
import json
import math
import subprocess
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np

OUT = Path(__file__).resolve().parent
PROJECT = OUT.parent
PATHS = json.loads((PROJECT / "data_paths.json").read_text(encoding="utf-8"))
DATA_ROOT = (PROJECT / PATHS["data_root"]).resolve()
VIDEO = DATA_ROOT / PATHS["experiment_videos"] / "GI illumination and motion trials.mp4"
SOURCE_VIDEOS = DATA_ROOT / PATHS["source_videos"]
FFMPEG = Path.home() / "AppData/Local/CapCut/Apps/9.9.0.4252/ffmpeg.exe"
NAMES = ["344e28c1-90cc-4f7f-afa9-165e1688840f.mp4",
         "42158aee-22ca-4e44-84df-4592f58fd43b.mp4", "endoscopy for GI track.mp4"]
W, H, FPS, LENGTH = 720, 576, 30, 12
Y, X = np.ogrid[:H, :W]
START = [2, 12, 8]

def clock(seconds):
    return f"{seconds // 60:02d}:{seconds % 60:02d}"

@lru_cache(maxsize=1)
def excerpt(scene):
    cap = cv2.VideoCapture(str(SOURCE_VIDEOS / NAMES[scene]))
    assert cap.isOpened() and abs(cap.get(cv2.CAP_PROP_FPS) - 25) < 0.001
    cap.set(cv2.CAP_PROP_POS_FRAMES, START[scene] * 25)
    frames = []
    for _ in range(25 * LENGTH):
        ok, frame = cap.read()
        if not ok or frame.shape != (H, W, 3):
            raise ValueError(f"Failed to read excerpt {scene + 1}")
        frames.append(frame)
    cap.release()
    # Keep the fixed endoscope border dark, including during positive exposure changes.
    visible = np.max([cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in frames[::25]], axis=0)
    aperture = cv2.morphologyEx(np.uint8(visible > 22), cv2.MORPH_CLOSE, np.ones((11, 11), np.uint8))
    return frames, cv2.GaussianBlur(aperture.astype(np.float32), (9, 9), 2)

def patch(cx, cy, rx, ry):
    radius = np.sqrt(((X / W - cx) / rx)**2 + ((Y / H - cy) / ry)**2)
    a = np.clip((1 - radius) / .47, 0, 1).astype(np.float32)
    return a * a * (3 - 2 * a)

def to_level(frame, amount, level):
    alpha = amount[:, :, None]
    return np.clip(frame * (1 - alpha) + level * alpha, 0, 255).astype(np.uint8)

cases = [(i, "reference", None, f"Clean reference {chr(65+i)} (1x)") for i in range(3)]
for kind in ("shadow", "white"):
    for cell in range(8):
        where = f"{'top' if cell < 4 else 'bottom'} row, column {1 + cell % 4}"
        cases.append((0, kind, cell, f"{kind.capitalize()} patch, {where} (LED {cell+1})"))
cases += [
    (1, "sweep", None, "Moving white glare, sweeps across upper and lower regions"),
    (1, "mixed", None, "Simultaneous left shadow and right glare"),
    (1, "ramp", None, "Gradual field dimming, then return to baseline"),
    (1, "bright", None, "Abrupt field overexposure and recovery"),
    (2, "dim", None, "Abrupt field underexposure and recovery"),
    (2, "speed", None, "Speed changes on clean footage"),
    (2, "blur", None, "Directional motion blur"),
    (2, "freeze", None, "Frozen frame followed by catch-up to current source time"),
    (2, "combined", None, "Speed changes plus moving shadow and bright glare"),
]

def render():
    if VIDEO.exists():
        raise FileExistsError(VIDEO)
    proc = subprocess.Popen([str(FFMPEG), "-hide_banner", "-loglevel", "error", "-n",
        "-f", "rawvideo", "-pixel_format", "bgr24", "-video_size", f"{W}x{H}",
        "-framerate", str(FPS), "-i", "pipe:0", "-an", "-c:v", "h264_nvenc",
        "-b:v", "9M", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(VIDEO)], stdin=subprocess.PIPE)
    lines = ["GI ILLUMINATION AND MOTION TRIALS", "",
        "Times below are relative to the start of the trials MP4. Original CapCut timeline length before append: 06:13.",
        "Each trial is 12 seconds. Reference trials are clean throughout. Other trials start with 2 s clean,",
        "use the next 8 s for the challenge and end with 2 s clean recovery. Compare with the matching A/B/C reference.",
        "A, B, C use 12-second excerpts from the three source videos, starting at source times 00:02, 00:12 and 00:08.",
        "Grid positions follow the default 2 x 4 camera grid in image coordinates, read left to right.",
        "Speed trials: 0-2 s normal; 2-6 s at 0.5x; 6-8 s at 2x; 8-12 s normal (clean speed trial has 4 s recovery).",
        "Freeze trial: hold the frame at 2 s until 10 s, then resume at 10 s. The display still sends valid frames.",
        "The rendered trials contain no sound or added on-screen labels. Pixel values describe display stimuli, not calibrated tissue reflectance.",
        "", "MP4 start-end   Project start   Source   Trial"]
    try:
        for i, (scene, kind, cell, label) in enumerate(cases):
            frames, field = excerpt(scene)
            fixed = None
            if cell is not None:
                cx = (.17, .375, .625, .83)[cell % 4]
                fixed = patch(cx, .34 if cell < 4 else .66, .114, .20) * field
            left = patch(.32, .48, .29, .43) * field
            right = patch(.71, .49, .15, .23) * field
            lines.append(f"{clock(i*LENGTH)}-{clock((i+1)*LENGTH)}       {clock(373+i*LENGTH)}           {chr(65+scene)}       {label}")
            for n in range(FPS * LENGTH):
                t = n / FPS
                st = t
                if kind in ("speed", "combined"):
                    if 2 <= t < 6:
                        st = 2 + (t-2)*.5
                    elif 6 <= t < 8:
                        st = 4 + (t-6)*2
                if kind == "freeze" and 2 <= t < 10:
                    st = 2
                frame = frames[min(len(frames)-1, int(st * 25 + 1e-7))]
                if 2 <= t < 10:
                    phase = (t-2)/8
                    if kind == "shadow":
                        frame = to_level(frame, .92*fixed, 0)
                    elif kind == "white":
                        frame = to_level(frame, fixed, 255)
                    elif kind in ("dim", "bright", "ramp"):
                        strength = {"dim":.88, "bright":.85, "ramp":.92*math.sin(math.pi*phase)**2}[kind]
                        frame = to_level(frame, strength*field, 255 if kind=="bright" else 0)
                    elif kind == "mixed":
                        frame = to_level(to_level(frame, left*.90, 0), right, 255)
                    elif kind in ("sweep", "combined"):
                        cx = .5-.32*math.cos(2*math.pi*phase)
                        cy = .5-.19*math.sin(2*math.pi*phase)
                        if kind == "combined":
                            frame = to_level(frame, .92*patch(1-cx, 1-cy, .19, .3)*field, 0)
                        frame = to_level(frame, patch(cx, cy, .085, .115)*field, 255)
                    elif kind == "blur":
                        frame = cv2.blur(frame, (23, 1))
                proc.stdin.write(frame.tobytes())
            print(f"{i+1}/{len(cases)} {label}", flush=True)
    finally:
        proc.stdin.close()
        rc = proc.wait()
    if rc:
        raise RuntimeError(f"Video encoder exited with status {rc}")
    (OUT / "Trial timestamps.txt").write_text("\n".join(lines)+"\n", encoding="utf-8")

if __name__ == "__main__":
    render()
