#!/usr/bin/env python3
"""
Andhukeyvijaymari reference-style renderer (v16 template).

Renders a 1080x1920 / 30fps vertical video from:
  <video_dir>/video.json   (scenes: image, headline_small, headline_big, caption)
  <video_dir>/scenes/*.jpg (full-bleed photoreal visuals, Ken-Burns zoom)
  <video_dir>/audio/sceneNN.mp3 (Telugu narration per scene)

Overlays (ffmpeg drawtext + HarfBuzz shaping via bundled Noto Sans Telugu):
  - top-left  : channel watermark (white, semi-transparent)
  - top-right : series tag (orange)
  - headline  : line1 white + line2 cyan (leading number in yellow), black border
  - caption   : white Telugu, black border, wrapped, bottom-centre

Usage:
  python render_video.py <video_dir> [--audio-dir audio] [--out final.mp4]
"""
import argparse
import json
import os
import re
import subprocess
import sys

W, H, FPS = 1080, 1920, 30
SCALE_W, SCALE_H = 1296, 2304  # 1.2x overscan for zoompan smoothness

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, "..", "assets", "fonts")
FONT_900 = os.path.join(FONT_DIR, "NotoSansTelugu-900.ttf")
FONT_800 = os.path.join(FONT_DIR, "NotoSansTelugu-800.ttf")
FONT_700 = os.path.join(FONT_DIR, "NotoSansTelugu-700.ttf")

CYAN = "0x00D5E8"
YELLOW = "0xFFD400"
ORANGE = "0xF5821F"


def get_ffmpeg():
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        import shutil

        exe = shutil.which("ffmpeg")
        if not exe:
            sys.exit("ffmpeg not found (install imageio[ffmpeg] or ffmpeg)")
        return exe


def probe_duration(ffmpeg, path):
    out = subprocess.run(
        [ffmpeg, "-i", path], capture_output=True, text=True
    ).stderr
    m = re.search(r"Duration:\s*(\d+):(\d+):([\d.]+)", out)
    if not m:
        raise RuntimeError(f"could not probe duration of {path}")
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))


# ---- HarfBuzz-accurate text width (handles Telugu conjunct shaping) ----
_hb_cache = {}


def text_width(text, font_path, px):
    import uharfbuzz as hb

    if font_path not in _hb_cache:
        face = hb.Face(hb.Blob.from_file_path(font_path))
        font = hb.Font(face)
        _hb_cache[font_path] = font
    font = _hb_cache[font_path]
    font.scale = (px * 64, px * 64)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf)
    return sum(pos.x_advance for pos in buf.glyph_positions) / 64.0


def fit_fontsize(text, font_path, base_px, max_w):
    w = text_width(text, font_path, base_px)
    if w <= max_w:
        return base_px, w
    px = max(24, int(base_px * max_w / w))
    return px, text_width(text, font_path, px)


def wrap_caption(text, font_path, px, max_w):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if text_width(trial, font_path, px) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def esc(path):
    return path.replace("\\", "/").replace(":", "\\:").replace("'", "\\'")


def drawtext(textfile, font, size, color, x, y, borderw=0, bordercolor="black", alpha=None, shadow=False, box=False):
    fc = color if alpha is None else f"{color}@%s" % alpha
    parts = [
        f"drawtext=fontfile={esc(font)}",
        f"textfile={esc(textfile)}",
        f"fontsize={size}",
        f"fontcolor={fc}",
        f"x={x}",
        f"y={y}",
    ]
    if borderw:
        parts.append(f"borderw={borderw}")
        parts.append(f"bordercolor={bordercolor}")
    if shadow:
        parts += ["shadowcolor=black@0.55", "shadowx=2", "shadowy=2"]
    if box:
        parts += ["box=1", "boxcolor=black@0.42", "boxborderw=14"]
    return ":".join(parts)


def write_text(workdir, name, text):
    p = os.path.join(workdir, name)
    with open(p, "w", encoding="utf-8") as f:
        f.write(text)
    return p


def build_scene_filter(scene, meta, workdir, frames, idx, zoom_in=True):
    """Ken-Burns zoompan + template overlays for one scene."""
    zoom_expr = "1+0.09*on/%.1f" % frames if zoom_in else "1.09-0.09*on/%.1f" % frames
    filters = [
        f"scale={SCALE_W}:{SCALE_H}:flags=lanczos",
        f"zoompan=z='{zoom_expr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={W}x{H}:fps={FPS}",
    ]

    # watermark (top-left)
    wm = write_text(workdir, f"s{idx}_wm.txt", meta.get("watermark", "Andhukeyvijaymari"))
    filters.append(drawtext(wm, FONT_800, 38, "white", 36, 38, alpha=0.88, shadow=True))
    # series tag (top-right, orange)
    tag = write_text(workdir, f"s{idx}_tag.txt", meta.get("series_tag", ""))
    filters.append(
        drawtext(tag, FONT_800, 40, ORANGE, f"{W}-text_w-36", 44, borderw=2, bordercolor="black@0.45")
    )

    # data pill (combined-style layer: place/date/number label, refs #1/#5)
    pill_text = scene.get("data_pill", "")
    y_shift = 0
    if pill_text:
        pill_px, _ = fit_fontsize(pill_text, FONT_800, 42, W - 300)
        tp = write_text(workdir, f"s{idx}_pill.txt", pill_text)
        filters.append(drawtext(tp, FONT_800, pill_px, ORANGE, f"({W}-text_w)/2", 128, box=True))
        y_shift = 92

    # headline line 1 (white) and line 2 (cyan, leading number yellow)
    hs_text = scene.get("headline_small", "")
    hb_text = scene.get("headline_big", "")
    hs_px, _ = fit_fontsize(hs_text, FONT_900, 86, W - 120) if hs_text else (86, 0)
    hb_px, _ = fit_fontsize(hb_text, FONT_900, 108, W - 100) if hb_text else (108, 0)
    y1 = 182 + y_shift
    if hs_text:
        t = write_text(workdir, f"s{idx}_hs.txt", hs_text)
        filters.append(drawtext(t, FONT_900, hs_px, "white", f"({W}-text_w)/2", y1, borderw=7))
    y2 = y1 + hs_px + 46
    if hb_text:
        m = re.match(r"^([\d][\d.,%]*)\s+(.+)$", hb_text)
        if m:
            num, rest = m.group(1), " " + m.group(2)
            w_num = text_width(num, FONT_900, hb_px)
            w_rest = text_width(rest, FONT_900, hb_px)
            x0 = int((W - (w_num + w_rest)) / 2)
            tn = write_text(workdir, f"s{idx}_hbn.txt", num)
            tr = write_text(workdir, f"s{idx}_hbr.txt", rest)
            filters.append(drawtext(tn, FONT_900, hb_px, YELLOW, x0, y2, borderw=7))
            filters.append(drawtext(tr, FONT_900, hb_px, CYAN, x0 + int(w_num), y2, borderw=7))
        else:
            t = write_text(workdir, f"s{idx}_hb.txt", hb_text)
            filters.append(drawtext(t, FONT_900, hb_px, CYAN, f"({W}-text_w)/2", y2, borderw=7))

    # end card (combined-style layer: big handle + follow/share, refs #2/#4/#7)
    if scene.get("endcard"):
        th = write_text(workdir, f"s{idx}_handle.txt", "@andhukeyvijaymari")
        filters.append(drawtext(th, FONT_900, 68, YELLOW, f"({W}-text_w)/2", 880, borderw=6))
        tf = write_text(workdir, f"s{idx}_follow.txt", "ఫాలో చేయండి · షేర్ చేయండి")
        filters.append(drawtext(tf, FONT_800, 46, "white", f"({W}-text_w)/2", 985, borderw=4))

    # caption (bottom, wrapped white Telugu)
    cap = scene.get("caption", "")
    if cap:
        cap_px = 47
        lines = wrap_caption(cap, FONT_700, cap_px, W - 130)
        while len(lines) > 3 and cap_px > 36:
            cap_px -= 3
            lines = wrap_caption(cap, FONT_700, cap_px, W - 130)
        line_h = int(cap_px * 1.38)
        total_h = line_h * len(lines)
        y0 = H - 118 - total_h
        for li, line in enumerate(lines):
            t = write_text(workdir, f"s{idx}_cap{li}.txt", line)
            filters.append(
                drawtext(t, FONT_700, cap_px, "white", f"({W}-text_w)/2", y0 + li * line_h, borderw=3)
            )
    return ",".join(filters)


def render(video_dir, audio_dir="audio", out_name=None):
    video_dir = os.path.abspath(video_dir)
    with open(os.path.join(video_dir, "video.json"), encoding="utf-8") as f:
        meta = json.load(f)
    ffmpeg = get_ffmpeg()
    audio_dir = os.path.join(video_dir, audio_dir)
    workdir = os.path.join(video_dir, "_work")
    os.makedirs(workdir, exist_ok=True)
    vid_id = meta.get("id", os.path.basename(video_dir))
    out = os.path.join(video_dir, out_name or f"{vid_id}.mp4")

    segments = []
    total = 0.0
    for i, scene in enumerate(meta["scenes"], start=1):
        img = os.path.join(video_dir, scene["image"])
        aud = os.path.join(audio_dir, f"scene{i:02d}.mp3")
        if not os.path.exists(img):
            sys.exit(f"missing image {img}")
        if not os.path.exists(aud):
            sys.exit(f"missing audio {aud} (generate Telugu TTS per scene first)")
        dur = probe_duration(ffmpeg, aud) + 0.45
        frames = int(dur * FPS)
        total += dur
        seg = os.path.join(workdir, f"seg{i:02d}.mp4")
        vf = build_scene_filter(scene, meta, workdir, frames, i, zoom_in=(i % 2 == 1))
        cmd = [
            ffmpeg, "-y",
            "-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.2f}", "-i", img,
            "-i", aud,
            "-filter_complex", f"[0:v]{vf}[v];[1:a]apad[a]",
            "-map", "[v]", "-map", "[a]",
            "-c:v", "libx264", "-preset", "medium", "-crf", "20",
            "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-c:a", "aac", "-b:a", "160k", "-ar", "44100",
            "-frames:v", str(frames), "-t", f"{dur:.2f}",
            seg,
        ]
        print(f"[{i}/{len(meta['scenes'])}] {scene['image']}  {dur:.1f}s")
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0:
            print(r.stderr[-4000:])
            sys.exit(f"scene {i} render failed")
        segments.append(seg)

    list_path = os.path.join(workdir, "concat.txt")
    with open(list_path, "w", encoding="utf-8") as f:
        for s in segments:
            f.write(f"file '{s}'\n")
    r = subprocess.run(
        [ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", list_path, "-c", "copy", out],
        capture_output=True, text=True,
    )
    if r.returncode != 0:
        # fallback re-encode concat
        r = subprocess.run(
            [ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", list_path,
             "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
             "-c:a", "aac", "-b:a", "160k", out],
            capture_output=True, text=True,
        )
        if r.returncode != 0:
            print(r.stderr[-4000:])
            sys.exit("concat failed")

    thumb = os.path.join(video_dir, "thumbnail.jpg")
    subprocess.run([ffmpeg, "-y", "-ss", "1", "-i", out, "-frames:v", "1", "-q:v", "3", thumb],
                   capture_output=True)
    with open(os.path.join(video_dir, "metadata.txt"), "w", encoding="utf-8") as f:
        f.write(f"TITLE:\n{meta.get('youtube_title', '')}\n\nDESCRIPTION:\n{meta.get('description', '')}\n")
    print(f"\nDONE  {out}  ({total:.0f}s)  thumbnail: {thumb}")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("video_dir")
    ap.add_argument("--audio-dir", default="audio")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    render(a.video_dir, a.audio_dir, a.out)
