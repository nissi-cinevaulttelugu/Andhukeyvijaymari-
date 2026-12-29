# Highway Reference — Pin-to-Pin Breakdown

Drive file `1nAF87SXINoXM3IFzvjGgztxmd-eSHAGP` (confirmed via Drive API:
25,322,460 bytes, videoMediaMetadata 113,299 ms, 720×1280) — same file as
`reference-videos/రోజూ వేల లారీలు…హైవే…mp4`. 113.3 s, 720×1280, 30 fps.

## Shot-by-shot (from dense frames every 5 s + scene-cut scan)

| Time | Shot / motion | On-screen text & animation |
|---|---|---|
| 0–5 s | Aerial **dolly-forward** over highway in patchwork fields; lorries moving | Caption `Thousands of lorries a day` — keyword `lorries` blue |
| 5–11 s | Low ground shot in **rain** (animated rain streaks), lorry approaches camera | `One rain. One lorry.` |
| 11–16 s | Ground **splits open** → underground strata cutaway reveal | `have layers` caption; layer colours stack |
| 16–25 s | **Lateral tracking** beside yellow bulldozer scraping topsoil; red/yellow survey flags | `scrape the topsoil`; **magnifier circle inset** `Roots rot` with leader lines → `hollow below, pothole above` |
| 25–35 s | Tracking along flat embankment, lorries + water tanker; roller compacts | `Road at ground level?`, `Thin layer, water,`; magnifier inset `Damp grains pack` → `Damp soil` |
| 35–45 s | Cutaway **layer stack builds bottom-up**: Subgrade → GSB | Labels pop in sequence (`Subgrade`, `GSB`, then `WMM`); magnifiers `No GSB = mud`, `Sharp stones lock`; mini inset `Railway track real`; captions `Sand + gravel:`, `Crushed stone + water:` |
| ~60 s | **Band-wipe transition** (blue horizontal strips) to asphalt plant | — |
| 60–72 s | Asphalt plant, **animated smoke** from chimney, orange `150 °C` label pops; roller on fresh layer | `over 150°C`, `Too late?` |
| 72–85 s | Dark layered cutaway side view | `Thick DBM below,` |
| 85–95 s | Three trucks front-on; **orange arrows drop + translucent load arcs spread wider** under wheels | Stack labels `DBM / WMM / GSB / Subgrade`; caption `spreads it wider`, `That's the…` |
| 95–105 s | Rain again; dashed yellow `-2% slope` line label; pothole magnifier inset | `sloping to the sides`, `The real enemy of roads?` |
| 105–113 s | Aerial highway **end card** | Blue box `PART 2`, `Flyovers · Curves · Lights`, outlined pill `Follow so you don't miss it`, caption `Part 2! Follow` |

Scene-cut scan (threshold 0.30): cuts at ≈ 4.0, 9.0, 11.3, 35–39 (rapid layer
build), 66 s — most “cuts” are continuous camera moves, not edits.

## Motion grammar (what repeats everywhere)

1. **Slow push-in / dolly-forward** aerial or ground — the default move.
2. **Lateral tracking** alongside machines/vehicles.
3. **Tilt-down into cutaway** when the ground opens to show layers.
4. **Magnifier insets**: white-ring circle pops in, thin leader line points to
   the detail (roots, grains, stones, pothole).
5. **Labels pop one-by-one** (always bottom layer first), small white text.
6. **Diagrams animate**: orange arrows drop, load arcs spread, dashed slope line.
7. **Ambient motion**: rain streaks, chimney smoke, moving vehicles/machines.
8. **Captions**: English, bottom-left-ish, one keyword in blue per caption.
9. Occasional **band-wipe** transition; otherwise hard cuts.
10. **End card**: aerial + `PART 2` box + follow pill.

## How v20 replicates it (renderer `motion`/`labels`/`highlight`)

| Reference device | Our equivalent |
|---|---|
| Dolly-forward | `motion: dolly` (zoom 1→1.16, slight rise) |
| Tracking shot | `motion: pan_right / pan_left` |
| Tilt into cutaway | `motion: tilt_down`; pillars reveal `tilt_up` |
| Magnifier inset | Built into the generated 3D scene image (circle inset + leader line) |
| Layer labels pop | `labels: [{text,x,y,delay}]` — pop in sequence |
| Load arrows / slope line | Label pills + headline numbers (device-level, not drawn arrows) |
| Blue keyword caption | `highlight: "word"` → that word rendered cyan in caption |
| Headline/caption entrances | Slide-up 36px/18px over 0.6 s/0.5 s (reference text swaps instantly; ours slides to feel animated) |
| PART 2 end card | `endcard: true` big `@andhukeyvijaymari` + follow pill line |

Language note: reference captions are English; ours stay **Telugu** (channel
standard, narration must match captions) — everything else (3D look, camera
moves, labels, keyword highlight, end card) follows the reference pin-to-pin.
Technical labels stay English (`GSB`, `Pile 40 m`) exactly like the reference.
