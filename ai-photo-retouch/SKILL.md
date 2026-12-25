---
name: ai-photo-retouch
description: Retouch a photo of an object or product with Nano Banana 3 - remove dust, hairs, lint, fingerprints and scratches, then colour correct the result (white balance against the whites in the photo, black and white points, vibrance) and save it as a plain SDR JPEG. Use when asked to "retouch this photo", "remove dust", "remove hair", "remove scratches", "clean up this photo", "de-dust", "fix the white balance and dust", or to run a photo or folder of photos through Nano Banana for cleanup.
---

# AI photo retouch

Sends a photo to Nano Banana 3 (`gemini-nano-banana-3`) to remove dust, hairs, lint,
fingerprints and scratches, and uses the model's full 4K render as the result. The render is
used whole: compositing only its fixes onto the original pixels leaves defects behind
wherever they touch text or edges.

Then, once the image comes back, the script colour corrects it:

- **White balance**: measured on the brightest near-neutral pixels in the photo (a wall, paper, a white object) and corrected so they are neutral. Skipped, with a note, if it finds none.
- **Levels**: black and white points set from the photo's own darkest and brightest tones, within small limits.
- **Vibrance**: a lift that saturates muted colours more than strong ones.

The output is a plain sRGB JPEG at the original's pixel size, with no HDR gain map, so it
looks the same on every screen. The photo is converted to sRGB before it is sent: the model
ignores colour profiles, and a wide-gamut photo (most phone photos) sent as-is comes back dull.

## Run it

```bash
S=~/.claude/skills/ai-photo-retouch
$S/.venv/bin/python $S/scripts/ai_photo_retouch.py "/path/to/photo.jpeg" \
  --where "<the object and each of its surfaces, in plain words>"
```

Output goes into a `retouched` folder next to the original, as
`retouched/<name>-retouched.jpg`. The folder is created if needed. The original is never
touched and an existing output is not replaced without `--overwrite`. HEIC input works.

Each run without `--reuse` is one paid 4K generation (`--refine` is one too) on the user's Gemini key. Before a
batch, say how many generations it will be.

## Steps

1. **Look at the photo** with Read. Write `--where` for this photo: name the whole object and every surface of it that can hold dust, by material and position ("the watch: its crystal, steel case and leather strap", "the speaker: its fabric grille and its glossy black top and sides"). Do not name only the most obvious surface. Stray hairs and lint on the background are removed as well: if the background has its own fibres that must stay (fur, a fluffy blanket, long-pile fabric), say so in `--where`. The model cleans only what it is told to, and dust shows most on dark, matte or glossy areas away from the centre of attention.
2. **Decide on white balance.** Leave it on if something in the frame is really white or neutral grey. Pass `--wb 0` if nothing is (wood, fabric, a coloured backdrop): otherwise it locks onto pale highlights and shifts the photo the wrong way.
3. **Run the script.**
4. **Check the result.** It prints five preview paths: `before.jpg` and `after.jpg` (whole frame), `before-detail.jpg` and `after-detail.jpg` (the middle at full size), and `after-shadows.jpg`, a large copy with the shadows lifted. Always Read `after-shadows.jpg`: dust left on dark surfaces is invisible at normal brightness in a small preview and obvious there. Read the other after images and compare with before. Look for: defects left behind (check the sides and edges of the object and the background around it, not just its centre), text or graphics that changed, texture that was smoothed away, and colour that went too far. Crop other areas from the saved file when the middle is not where the risk is.
5. **Retune colour without paying again** by passing the printed generated-image path to `--reuse` with `--overwrite`:
   - `--vibrance 0.25` (0 is off)
   - `--wb 1.0` (0 is off, 0.5 is half strength)
   - `--levels 1.0` (0 is off)
6. **If dust remains on one surface**, do a second pass instead of starting over: pass the printed generated-image path to `--refine` with `--overwrite`, and make `--where` name only that surface and what is on it ("the smooth dark side faces of the case, which are covered in small pale dust specks and short pale fibres"). The model cleans the first render again, and colour correction is applied once, to the final image. One pass often leaves dark side faces dusty however the prompt is worded; a second, narrow pass clears them. Check `after-shadows.jpg` again afterwards.
7. **If something else changed** (text, a graphic, the framing), run again without `--reuse` or `--refine` for a fresh generation.
8. Report where the files are, what colour correction was applied, and anything that still looks off.

For a folder, run the steps per photo: each needs its own look, `--where` and white balance decision. Runs can go in parallel, a few at a time.

## Notes

- The key is read from `GEMINI_API_KEY`, else from `~/.config/ai-photo-retouch/gemini_api_key`.
- The model redraws the whole frame, so fine texture and small text are its rendering, not the camera's. Check small text in the detail preview.
- Do not put tone or colour instructions in the prompt ("make it vibrant", "SDR look"). The model answers by redrawing elements brighter. Colour belongs to the script's correction step.
- Small real things can look like dust: a bird in a sky, a star, a pinhole, a status light. If the photo has one, say so in `--where` ("keep the small bird on the screen").
- Correcting a warm room to neutral also cools anything that emits its own light, such as a screen or a lamp. If that turns blue, use `--wb 0.5`.
- Results differ from one generation to the next: a re-run can leave dust that the run before removed. Check every result, including re-runs.
- A "HIGH" mean difference in the output means the model may have reframed the photo: look before accepting.
- Dependencies live in `~/.claude/skills/ai-photo-retouch/.venv` (pillow, numpy, scipy). Rebuild with `python3 -m venv .venv && .venv/bin/pip install pillow numpy scipy`.
