# v21 — నది మీద బ్రిడ్జి ఎలా కడతారు? (ANIMATED FIX) 🌉

Same script/story as v20, but objects **move inside scenes** (not just camera zoom):
renderer supports per-scene `sprites` (overlay PNGs with linear/looping motion, rotation, hue shift).

| Scene | Animation inside scene |
|---|---|
| 1 | 2 cars drive across the diagonal bridge in opposite lanes (red up-right, blue down-left) |
| 2 | Boat sails along the winding river |
| 3 | Smoke puffs rise from drilling machinery (looping) |
| 4 | Bubbles rise underwater (looping, 3 columns) |
| 5 | Smoke rises at crane base (looping) |
| 6 | Crane lowers the deck segment on cables (descends 140px across the scene) |
| 7 | 2 cars drive on the vertical bridge in opposite lanes |
| 8 | Boat sails on the river + tiny car crosses the bridge |

Sprites: keyed PNGs in `../videos/v21_bridge_animated/sprites/` (`car_top`, `boat_top`, `segment_cables`, `smoke`, `bubbles`); white-background keying via PIL threshold.

**Rendered:** `../videos/v21_bridge_animated/v21_bridge_animated.mp4` (1080×1920, 30fps, 42s) + `thumbnail.jpg`.
