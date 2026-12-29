# Andhukeyvijaymari — Reference Style Guide (decoded from reference videos)

> **🔒 LOCKED PROMPT (2026-12-29, permanent):** All future videos follow
> `PROMPT_LOCKED.md` (Topic → Fully Animated 3D Video): auto script/title/
> scenes from topic only, **never a static slideshow** — every scene must
> have moving objects/vehicles/machines, background animation, cinematic
> camera movement, motion graphics and transitions, synced to narration.
> Reference video determines the permanent style; only topic, duration and
> aspect ratio change. Finished MP4s go to Drive folder **"3d animations"**
> (`1cZC_uj_0ArRsCZuaOEiXQrDMDznca2jC`). Defaults: 60 s, 9:16 if unspecified.

> **v2 update:** The template below is now the **combined style** distilled
> from all 8 reference videos — see `STYLE_ANALYSIS_ALL_REFERENCES.md` for the
> per-video breakdown. New elements since v1: orange **data pill** per scene
> (`data_pill` in video.json), yellow-number headlines, and a big-handle
> **end card** (`endcard: true`) on the last scene. v17 used v1; v18+ use v2.

Source of truth: `reference-videos/output-videos/v16_coconut_why_break.mp4` +
`v16_thumb.jpg` (the channel's own produced template). The other 7 reference
videos are 3D-animation explainers from other channels and were used only for
topic/script structure reference (hook question → inside story → 3-point
science → symbolic ending).

## Template spec (1080×1920, 9:16 vertical, 30 fps)

| Element | Spec |
|---|---|
| Canvas | 1080×1920, H.264 + AAC, 30 fps |
| Top-left | `Andhukeyvijaymari` watermark, white ~80% opacity, bold, ~38px, at (36, 36) |
| Top-right | Series tag in orange (#F5821F-ish), e.g. `కొబ్బరికాయ · కథ`, bold ~40px, right-aligned at (1044, 48) |
| Headline line 1 | White, Noto Sans Telugu 900, ~92px, black border 7px, centred, y≈205 |
| Headline line 2 | Cyan `#00D5E8`, Noto Sans Telugu 900, ~104px, black border 7px, centred, y≈330 (numbers in yellow `#FFD400` when present) |
| Bottom caption | White, Noto Sans Telugu 700, ~46px, black border 3px, centred, 2–3 lines, block bottom ≈ y 1680–1820; caption = the spoken Telugu sentence |
| Imagery | Full-bleed photoreal / cinematic AI visuals per scene, slow Ken-Burns zoom-in (≈1.00→1.08) or gentle pan, hard cut between scenes |
| Audio | Single Telugu narration voice, continuous, no on-screen presenter |
| Runtime | 60–95 s, 7–10 scenes, each scene 6–10 s (scene length follows voice length) |
| Thumbnail | First hook frame (scene 1 at t≈1s) exported as JPG |

## Script structure (every video)

1. **Hook question** — everyday object/scene + a "ఎందుకు?" question headline.
2. **Inside look** — "లోపల ఏముంది?" — zoom into the subject's hidden structure.
3. **3 science points** — each with its own headline (`4 లేయర్లు`, `3 మినరల్స్` style: number + noun).
4. **Symbolic meaning** — why humans/tradition/nature do it this way (`కాయ = తల, పీచు = జుట్టు` style).
5. **Closing** — one-line takeaway + follow prompt.

## Channel fit

Channel `<https://youtube.com/@andhukeyvijaymari>` = Telugu "did-you-know"
Shorts (e.g. "బావిలో తాబేలు ఎందుకు వదులుతారు? నిజం ఇదే!"). New videos keep the
same everyday-curiosity Telugu voice, rural-India visual settings, and Telugu
script captions (unlike the Roman-Telugu captions in some source references).

## Production pipeline

`pipeline/render_video.py` — takes a `video.json` (scenes + Telugu headlines +
captions + narration), scene images, and per-scene Telugu voice MP3s; renders
the Ken-Burns slideshow with ffmpeg drawtext overlays (HarfBuzz-shaped Telugu
via bundled `assets/fonts/NotoSansTelugu-*.ttf`), muxes voice, exports
thumbnail + metadata (title/description/hashtags).

Usage:

```
python pipeline/render_video.py videos/v17_banana_why_curve/video.json
```
