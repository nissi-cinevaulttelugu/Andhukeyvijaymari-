# Combined Style Analysis — All 8 Reference Videos

Analyzed 2026-12-29 from `reference-videos/` (frames at 1/5/12/25/40/55/70s per
video, ffmpeg scene-cut detection, loudness measure). Techniques are borrowed;
other channels' watermarks/branding/footage are **not** copied.

## Per-video breakdown

| # | Video | Format | Pacing | On-screen text | Hook device | Ending |
|---|---|---|---|---|---|---|
| 1 | 4,000 mandhilo… 20 mandhe brathikaaru (Coringa cyclone, 1787) | 720×1280 3D animation + maps | Hard cuts, ~20 cuts, avg shot 4.9s | Tanglish bottom captions; orange top labels (`MAY 1787 · KORANGI`, `15 KM FROM KAKINADA`); orange map pills (`Coringa`) | Shocking number contrast 4,000 → 20 | Story close (watermark `kathavullu`) |
| 2 | Pulichintala neella kinda 100+ gullu, 13 oollu | 720×1280 low-poly 3D | Hard cuts, ~16 cuts, avg 4.2s | **Telugu script yellow headlines** top-left with number (`100+ గుళ్లు, 13 ఊళ్లు`); per-scene mini-headlines | Buried-under-water reveal + numbers | Channel end card `FACTS DECODED @factsdecoded.in` |
| 3 | Meere oka borewell motor system build cheyandi | 720×1280 3D animation | Fast hard cuts, ~16, avg 3.3s | Small Tanglish bottom captions only | DIY challenge ("మీరే build చేయండి!") | Process payoff shot |
| 4 | Manushulaki pillalu elaa pudathaaro… | 720×1280 3D animation | **Continuous camera** (no hard cuts) | Tanglish captions; **wooden in-scene signboards** with Telugu headlines (`పిల్లలు ఎలా పుడతారు?`, `క్లూ!`) | Unanswerable curiosity question | Phone mockup follow card `@KathaChepthanu` |
| 5 | Bangaram kante viluvaina okka binde neellu (Puttaparthi) | 720×1280 3D animation | **Continuous camera** | Tanglish captions (cyan key words); headline `Bangaaram kante viluvainadhi?`; giant number card `2,000 km` | Value contrast (water > gold) + human story first, science second | Pipeline reveal / scale payoff |
| 6 | Highway enduku… subgrade, GSB, WMM | 720×1280 3D animation + aerial | Hard cuts, ~12, avg 8.7s | **English** bottom captions; layer labels (`GSB`, `Subgrade`) | Everyday thing + "why doesn't it sink?" | Layer-stack recap |
| 7 | Idi mamulu gutta kadu, oke okka raayi (Bhongir) | 720×1280 photoreal/AI | **Continuous camera** (day→night morph) | **Telugu script white headlines** top-left + yellow sub-lines; sparkle effects | Myth-size claim ("మామూలు గుట్ట కాదు!") | **Share prompt**: `భువనగిరి దోస్తులకు ఈ వీడియో పంపు` |
| 8 | v16 coconut why break (**own channel template**) | 1080×1920 photoreal AI | Hard cuts, ~9, avg 8.9s | **Telugu script**: watermark top-left, orange series tag top-right, white+cyan headlines (yellow numbers), white bottom captions | Ritual question `గుడి మెట్ట మీద ఎందుకు కొడతాం?` | Symbolic meaning + follow line |

Audio: single narration voice in all 8; loudness normalised to ≈ **−16.6 dB mean**
(−15.1 dB on the coconut video) — our renders target the same.

## Common DNA (present in essentially every reference)

1. **First 3 seconds decide everything** — a question, a shocking number, or a
   value contrast is on screen immediately. No intro/logo hold.
2. **One visual idea per scene**, 3–9 s each. Two families: hard-cut montage
   (1,2,3,6,8) and continuous-camera fly-through (4,5,7). For a photoreal
   stills pipeline we use hard cuts + slow zoom (family of #8).
3. **Numbers are the story anchors** — `4,000→20`, `100+ temples / 13 villages`,
   `2,000 km`, `4 layers`, `3 minerals`. Every video has at least one big number.
4. **Bold headline text with heavy black outline** on most scenes (top area),
   word-for-word **bottom captions** matching the narration.
5. **Data labels** — place/date/scale pills and map callouts (`MAY 1787`,
   `15 KM FROM KAKINADA`, `2,000 km`, `GSB/Subgrade`).
6. **Invisible made visible** — cutaways, layers, maps, cross-sections for
   things the camera can't show (highway layers, borewell underground,
   coconut layers, pipeline route).
7. **Structure:** Hook question → inside look → 3-point explanation →
   scale/payoff (map, aerial, number reveal) → symbolic/emotional close.
8. **End card always asks for follow/share** — channel name big on screen
   (`FACTS DECODED`, phone mockup, షేర్ ప్రాంప్ట్ on Bhongir).

## Combined template for @andhukeyvijaymari (v2)

Branding layer comes from #8 (the channel's own template — Telugu script,
watermark, orange series tag, cyan/white headlines, 1080×1920). Storytelling
layer borrows from all references:

- **Hook (scene 1):** question headline + orange **data pill** (`FREEZER TEST`,
  `మీ వంటగదిలోనే!`, `1963 · TANZANIA`) borrowed from #1/#5 labels.
- **Big number headline** with yellow number (from #2/#5/#8) in at least one scene.
- **One cutaway/map-style visual** per video (from #1/#6) — a science
  cross-section or scale visual.
- **Captions:** Telugu script, bottom-centre, narration word-for-word (channel
  standard from #8; Tanglish of #1/#3/#4/#5 is *not* adopted because #8 is the
  channel's own proven template and performs the same role).
- **End card (last scene):** big `@andhukeyvijaymari` + follow/share line
  (from #2/#4/#7), still inside the #8 template colours.
- Runtime 55–95 s, scenes 5–9 s, narration ≈ −16 dB mean.

Rendered with `pipeline/render_video.py` (supports `data_pill`, yellow-number
headlines, `endcard`).
