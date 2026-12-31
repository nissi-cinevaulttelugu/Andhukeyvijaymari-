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


def drawtext(textfile, font, size, color, x, y, borderw=0, bordercolor="black", alpha=None, shadow=False, box=False, enable=None):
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
    if enable is not None:
        parts.append(f"enable='{enable}'")
    return ":".join(parts)


def write_text(workdir, name, text):
    p = os.path.join(workdir, name)
    with open(p, "w", encoding="utf-8") as f:
        f.write(text)
    return p


def build_scene_filter(scene, meta, workdir, frames, idx, zoom_in=True):
    """Ken-Burns zoompan + template overlays for one scene."""
    # Camera motion presets (highway-reference pin style): zoom/pan/tilt/dolly
    motion = scene.get("motion") or ("zoom_in" if zoom_in else "zoom_out")
    F = float(frames)
    cx, cy = "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    motions = {
        "zoom_in": (f"1+0.09*on/{F}", cx, cy),
        "zoom_out": (f"1.09-0.09*on/{F}", cx, cy),
        "dolly": (f"1+0.16*on/{F}", cx, "(ih-ih/zoom)*0.42"),
        "pan_right": ("1.12", f"(iw-iw/zoom)*on/{F}", cy),
        "pan_left": ("1.12", f"(iw-iw/zoom)*(1-on/{F})", cy),
        "tilt_up": ("1.12", cx, f"(ih-ih/zoom)*(1-on/{F})"),
        "tilt_down": ("1.12", cx, f"(ih-ih/zoom)*on/{F}"),
    }
    z_expr, x_expr, y_expr = motions.get(motion, motions["zoom_in"])
    filters = [
        f"scale={SCALE_W}:{SCALE_H}:flags=lanczos",
        f"zoompan=z='{z_expr}':x='{x_expr}':y='{y_expr}':d={frames}:s={W}x{H}:fps={FPS}",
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
        filters.append(drawtext(tp, FONT_800, pill_px, ORANGE, f"({W}-text_w)/2", "'128-24*(1-min(t/0.5,1))'", box=True))
        y_shift = 92

    # headline line 1 (white) and line 2 (cyan, leading number yellow)
    hs_text = scene.get("headline_small", "")
    hb_text = scene.get("headline_big", "")
    hs_px, _ = fit_fontsize(hs_text, FONT_900, 86, W - 120) if hs_text else (86, 0)
    hb_px, _ = fit_fontsize(hb_text, FONT_900, 108, W - 100) if hb_text else (108, 0)
    y1 = 182 + y_shift
    if hs_text:
        t = write_text(workdir, f"s{idx}_hs.txt", hs_text)
        filters.append(drawtext(t, FONT_900, hs_px, "white", f"({W}-text_w)/2", f"'{y1}+36*(1-min(t/0.6,1))'", borderw=7))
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
            y2a = f"'{y2}+36*(1-min(t/0.6,1))'"
            filters.append(drawtext(tn, FONT_900, hb_px, YELLOW, x0, y2a, borderw=7))
            filters.append(drawtext(tr, FONT_900, hb_px, CYAN, x0 + int(w_num), y2a, borderw=7))
        else:
            t = write_text(workdir, f"s{idx}_hb.txt", hb_text)
            filters.append(drawtext(t, FONT_900, hb_px, CYAN, f"({W}-text_w)/2", f"'{y2}+36*(1-min(t/0.6,1))'", borderw=7))

    # end card (combined-style layer: big handle + follow/share, refs #2/#4/#7)
    if scene.get("endcard"):
        th = write_text(workdir, f"s{idx}_handle.txt", "@andhukeyvijaymari")
        filters.append(drawtext(th, FONT_900, 68, YELLOW, f"({W}-text_w)/2", 880, borderw=6))
        tf = write_text(workdir, f"s{idx}_follow.txt", "ఫాలో చేయండి · షేర్ చేయండి")
        filters.append(drawtext(tf, FONT_800, 46, "white", f"({W}-text_w)/2", 985, borderw=4))

    # layer labels (highway-ref style: technical labels pop in with delay)
    for li2, lab in enumerate(scene.get("labels", [])):
        lt = write_text(workdir, f"s{idx}_lab{li2}.txt", lab.get("text", ""))
        lx = lab.get("x", 80)
        ly = lab.get("y", 900)
        delay = lab.get("delay", 0)
        filters.append(
            drawtext(lt, FONT_800, lab.get("size", 34), lab.get("color", "white"),
                     lx, ly, box=True, enable=f"gte(t,{delay})")
        )

    # caption (bottom, wrapped white Telugu; optional cyan keyword highlight)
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
        hl = scene.get("highlight") or ""
        for li, line in enumerate(lines):
            y_base = y0 + li * line_h
            y_expr = f"'{y_base}+18*(1-min(t/0.5,1))'"
            if hl and hl in line:
                before, after = line.split(hl, 1)
                runs = [(txt, col) for txt, col in
                        [(before, "white"), (hl, CYAN), (after, "white")] if txt]
                widths = [text_width(txt, FONT_700, cap_px) for txt, _ in runs]
                cx = int((W - sum(widths)) / 2)
                for ri, ((rtxt, rcol), rw) in enumerate(zip(runs, widths)):
                    t = write_text(workdir, f"s{idx}_cap{li}_{ri}.txt", rtxt)
                    filters.append(drawtext(t, FONT_700, cap_px, rcol, cx, y_expr, borderw=3))
                    cx += int(rw)
            else:
                t = write_text(workdir, f"s{idx}_cap{li}.txt", line)
                filters.append(
                    drawtext(t, FONT_700, cap_px, "white", f"({W}-text_w)/2", y_expr, borderw=3)
                )
    if meta.get("grade"):
        filters.append("eq=saturation=1.07:contrast=1.04")
    if meta.get("vignette"):
        filters.append("vignette=PI/4.2")
    if meta.get("grain"):
        filters.append("noise=alls=5:allf=t")
    if meta.get("transitions"):
        dur_s = frames / FPS
        filters.append(f"fade=t=in:st=0:d=0.3,fade=t=out:st={max(dur_s - 0.3, 0):.2f}:d=0.3")
    # split: base (scale+zoompan) applied before sprites, text/fade after sprites
    return ",".join(filters[:2]), ",".join(filters[2:])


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
        vf_base, vf_text = build_scene_filter(scene, meta, workdir, frames, i, zoom_in=(i % 2 == 1))
        # Animated sprites (vehicles/boats/loads moving inside the scene)
        sprites = scene.get("sprites", [])
        inputs = [
            ffmpeg, "-y",
            "-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.2f}", "-i", img,
            "-i", aud,
        ]
        fc_parts = [f"[0:v]{vf_base}[v0]"]
        prev = "v0"
        for si, sp in enumerate(sprites):
            sp_path = sp["file"]
            if not os.path.isabs(sp_path):
                sp_path = os.path.join(video_dir, sp_path)
            inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.2f}", "-i", sp_path]
            pre = f"[{2+si}:v]scale={sp.get('w', 160)}:-1"
            if sp.get("rot_expr"):
                pre += f",rotate='{sp['rot_expr']}':fillcolor='black@0.0'"
            elif sp.get("rot"):
                pre += f",rotate='{sp['rot'] * 0.0174533}':fillcolor='black@0.0'"
            if sp.get("hue"):
                pre += f",hue=h={sp['hue']}"
            pre += ",format=rgba"
            fc_parts.append(f"{pre}[s{si}]")
            delay = float(sp.get("delay", 0))
            mdur = float(sp.get("dur", max(dur - delay, 0.1)))
            if "x_expr" in sp:
                xe = sp["x_expr"]
            else:
                xe = f"{sp.get('x0', 0)}+({sp.get('x1', 0) - sp.get('x0', 0)})*min(max((t-{delay})/{mdur},0),1)"
            if "y_expr" in sp:
                ye = sp["y_expr"]
            else:
                ye = f"{sp.get('y0', 0)}+({sp.get('y1', 0) - sp.get('y0', 0)})*min(max((t-{delay})/{mdur},0),1)"
            enable = f":enable='gte(t,{delay})'" if delay else ""
            out_label = f"v{si + 1}"
            fc_parts.append(f"[{prev}][s{si}]overlay=x='{xe}':y='{ye}'{enable}:eof_action=pass[{out_label}]")
            prev = out_label
        fc_parts.append(f"[{prev}]{vf_text}[vout]")
        prev = "vout"
        fc_parts.append("[1:a]apad[a]")
        cmd = inputs + [
            "-filter_complex", ";".join(fc_parts),
            "-map", f"[{prev}]", "-map", "[a]",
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
    bgm_rel = meta.get("bgm")
    bgm_path = None
    concat_out = out
    if bgm_rel:
        p = bgm_rel if os.path.isabs(bgm_rel) else os.path.join(video_dir, bgm_rel)
        if os.path.exists(p):
            bgm_path = p
            concat_out = os.path.join(workdir, "final_nomix.mp4")
    r = subprocess.run(
        [ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", list_path, "-c", "copy", concat_out],
        capture_output=True, text=True,
    )
    if r.returncode != 0:
        # fallback re-encode concat
        r = subprocess.run(
            [ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", list_path,
             "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
             "-c:a", "aac", "-b:a", "160k", concat_out],
            capture_output=True, text=True,
        )
        if r.returncode != 0:
            print(r.stderr[-4000:])
            sys.exit("concat failed")

    if bgm_path:
        vol = meta.get("bgm_volume", 0.16)
        r = subprocess.run(
            [ffmpeg, "-y", "-i", concat_out, "-stream_loop", "-1", "-i", bgm_path,
             "-filter_complex",
             f"[1:a]atrim=0:{total:.2f},asetpts=PTS-STARTPTS,volume={vol},afade=t=in:st=0:d=1,afade=t=out:st={max(total - 1.5, 0):.2f}:d=1.5[bg];"
             "[0:a]volume=1.0[vo];[vo][bg]amix=inputs=2:duration=first:normalize=0[aout]",
             "-map", "0:v", "-map", "[aout]", "-c:v", "copy",
             "-c:a", "aac", "-b:a", "160k", "-ar", "44100", out],
            capture_output=True, text=True,
        )
        if r.returncode != 0:
            print(r.stderr[-3000:])
            sys.exit("bgm mix failed")
        print(f"background music mixed: {bgm_path} @ volume {vol}")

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
