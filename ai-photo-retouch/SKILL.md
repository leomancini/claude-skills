---
name: ai-photo-retouch
description: Clean up a product or device photo with Nano Banana 3 - remove dust, hairs, lint, fingerprints and scratches, drop the HDR look, then colour correct the result (white balance against the whites in the photo, black and white points, vibrance). Use when Leo asks to "remove dust", "remove hair", "remove scratches", "clean up this photo", "clean the screen", "de-dust", "fix the white balance and dust", or to run a photo or folder of photos through Nano Banana for cleanup.
---

# AI photo retouch

Sends a photo to Nano Banana 3 (`gemini-nano-banana-3`) to remove dust, hairs, lint,
fingerprints and scratches, and uses the model's full 4K render as the result. Leo prefers
this render to patching defects onto the original pixels: do not patch.

Then, once the image comes back, the script colour corrects it:

- **White balance**: measured on the brightest near-neutral pixels in the photo (a wall, paper, a white object) and corrected so they are neutral. Skipped, with a note, if the photo has no white.
- **Levels**: black and white points set from the photo's own darkest and brightest tones, within small limits.
- **Vibrance**: a lift that saturates muted colours more than strong ones.

The output is a plain sRGB JPEG at the original's pixel size, with no HDR gain map, so it
looks the same on every screen. The photo is converted to sRGB before it is sent: the model
ignores colour profiles, and a Display P3 iPhone photo sent as-is comes back dull.

## Run it

```bash
S=~/.claude/skills/ai-photo-retouch
$S/.venv/bin/python $S/scripts/ai_photo_retouch.py "/path/to/photo.jpeg" \
  --where "the glass of the dark display screen"
```

Output goes into a `retouched` folder next to the original, as `retouched/<name>-retouched.jpg`. The folder is created if needed. The original is never touched and an
existing output is not replaced without `--overwrite`. HEIC input works.

Each run without `--reuse` is one paid 4K generation on Leo's Gemini key.

## Steps

1. **Look at the photo** with Read and decide which surface has the defects (a screen, a lens, a glossy panel). Name it in plain words for `--where`.
2. **Run the script.**
3. **Check the result.** It prints four preview paths: `before.jpg` and `after.jpg` (whole frame), and `before-detail.jpg` and `after-detail.jpg` (the middle at full size). Read the after images and compare with before. Look for: defects left behind, lettering or graphics that changed, and colour that went too far.
4. **Retune colour without paying again** by passing the printed generated-image path to `--reuse` with `--overwrite`:
   - `--vibrance 0.25` (0 is off)
   - `--wb 1.0` (0 is off, 0.5 is half strength)
   - `--levels 1.0` (0 is off)
5. **If defects remain or something else changed**, run again without `--reuse` for a fresh generation, with a more specific `--where`.
6. Tell Leo where the file is and what colour correction was applied.

For a folder, run the steps per photo.

## Notes

- The key is read from `GEMINI_API_KEY`, else from `~/.config/ai-photo-retouch/gemini_api_key`.
- The model redraws the whole frame, so fine texture and small text are its rendering, not the camera's. Check small text in the detail preview.
- White balance trusts the brightest near-neutral pixels. With no real white in frame (a wood table, fabric, a coloured backdrop) it locks onto pale highlights and shifts the photo the wrong way: rerun with `--reuse` and `--wb 0`.
- Correcting a warm wall to neutral also cools the screen's own colours, since a screen emits light and is not lit by the room. If the screen content turns blue, use `--wb 0.5`.
- A "HIGH" mean difference in the output means the model may have reframed the photo: look before accepting.
- Dependencies live in `~/.claude/skills/ai-photo-retouch/.venv` (pillow, numpy, scipy). Rebuild with `python3 -m venv .venv && .venv/bin/pip install pillow numpy scipy`.
