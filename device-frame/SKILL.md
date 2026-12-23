---
name: device-frame
description: Put phone screenshots into a device frame (iPhone bezel mockup) as transparent PNGs, using the bundled frame or any frame PNG with a transparent screen cutout. Use this whenever the user wants screenshots "in a device frame", "in a phone frame", "in an iPhone mockup", "framed", "wrapped in a bezel", or asks to make app screenshots look like they're on a device, including batch requests over a folder of screenshots. Also use it to lay framed phones out side by side on one canvas: a "3-up", "2-up" (two large staggered phones), a row or strip of phones.
---

# Device Frame

Composite screenshots into a device-frame PNG so they look like they're on a real phone. The
heavy lifting lives in `scripts/frame.sh` (zsh + ImageMagick 7). Run it rather than
re-deriving the compositing by hand: the edge handling is subtle and the script already
gets it right.

## Quick start

```bash
# Frame every screenshot in a folder; outputs land next to the inputs as NAME-framed.png
~/.claude/skills/device-frame/scripts/frame.sh ~/Downloads/AP/*.PNG

# Use a frame the user supplied instead of the bundled iPhone
~/.claude/skills/device-frame/scripts/frame.sh --frame ~/Downloads/AP/device-frame.png ~/Downloads/AP/IMG_*.PNG

# Write to a separate folder, overwrite earlier outputs
~/.claude/skills/device-frame/scripts/frame.sh --out ~/Downloads/AP/framed --force ~/Downloads/AP/*.PNG
```

The script skips the frame file itself and anything already ending in the output suffix, so
globbing a whole folder is safe. Run `frame.sh --help` for all options.

## Workflow

1. **Look in the folder first.** If it contains a PNG with a transparent screen area (often
   named something like `device-frame.png` or `mockup.png`), the user wants that frame: pass
   it with `--frame`. Otherwise use the bundled `assets/iphone-black.png` (iPhone with Dynamic
   Island, 946x1864, screen cutout 784x1702).
2. **Run the script** over the screenshots. Check the printed `leak=` value is 0 for each; a
   non-zero leak means screenshot pixels escaped the phone body, usually because the frame's
   outer edge has gaps.
3. **Inspect one result at full resolution**, not just a thumbnail. Crop a screen corner and
   an outer bezel corner with `magick OUT.png -crop 160x160+60+60 +repage -background magenta
   -flatten -scale 300% /tmp/corner.png` and view it. The user judges these by their edges.
4. Report the output paths and sizes. Mention that the background is transparent.

## 3-ups and strips

`scripts/lineup.sh` puts framed phones side by side on one canvas. Frame the screenshots
first, then pass the framed PNGs in left-to-right order:

```bash
~/.claude/skills/device-frame/scripts/lineup.sh --out ~/Desktop/3up.png \
  framed/IMG_1-framed.png framed/IMG_2-framed.png framed/IMG_3-framed.png
```

The defaults are the standard 3-up used on the projects site: a 2300x1293 black canvas,
each framed phone resized to 1160px high, phone centres 680px apart. With the bundled frame
the row of three then measures about 1899x1104, with 200px margins left and right and 94px
top and bottom. Use these sizes unless the user asks for something else, so every 3-up
matches. (The older, smaller layout is retired; rebuild an old 3-up from the original
screenshots rather than upscaling it.)

Any count works. The row is centred, and phones that fall outside the canvas are cropped,
which is how a wider strip is made: five phones with `--spacing 627 --dim-edges 55` gives
three full phones and a darkened, cropped one at each end. Other options: `--canvas`,
`--height`, `--bg` (`none` for transparent). Run `lineup.sh --help` for the list.

For a close-up of two phones, pass `--two-up` and two framed PNGs. It is the same canvas
with the phones much larger (2080px high, centres 1060px apart) and staggered by 437px: the
left phone starts 95px from the top and runs off the bottom of the canvas, and the right one
runs off the top and ends 95px from the bottom. So put the screenshot whose top matters on
the left and the one whose bottom matters on the right. `--stagger PX` does the same shift
for any other layout. Use the 3-up by default and the two-up only when the user asks for
two phones or a close-up.

Look at the result before reporting it, and name projects-site files in the existing
pattern (`000-1-3up@2x.png`).

## Why the script does what it does

Knowing these lets you adapt when a frame misbehaves.

- **Cutout detection.** The screen is found by flood-filling the frame's alpha from the
  top-left corner: whatever stays transparent after the fill is the screen. Tiny leftover
  islands (a lone transparent pixel in the bezel's anti-aliasing) are dropped with a
  connected-components area threshold. Without that step a stray pixel gets dilated into a
  visible blob at the frame's corner.
- **Soft edges come from the frame, not the mask.** A hard-thresholded mask makes the
  rounded screen corners jagged. Instead the screenshot extends a few pixels (`--pad`, default
  5) under the bezel and the frame is composited over it, so the frame's own anti-aliased
  inner edge defines the boundary.
- **Resolution.** By default the frame is upscaled so its screen cutout matches the
  screenshot's native width. Upscaling a smooth bezel 1.5x is barely visible; downscaling UI
  text is. Use `--native` when the user wants the frame's exact pixel size.
- **Aspect mismatch.** Screenshots are cover-fitted to the cutout and center-cropped. iPhone
  screenshots and iPhone frames differ by well under 1%, so this is invisible. If a
  screenshot's aspect is far off (a tablet shot into a phone frame), tell the user it was
  cropped rather than silently shipping it.
- **The Dynamic Island / notch** is part of the opaque frame and sits over the screenshot's
  status bar, as on the real device. That is expected, not a bug.

## Frames

`assets/iphone-black.png` is the bundled default. Any frame works if it is a PNG whose screen
area is fully transparent and whose outer background is transparent and connected to the
image corners. If a user supplies a frame on an opaque background, the flood fill will fail
("could not find a transparent screen cutout"); remove the background first.

## Troubleshooting

- `leak > 0`: open the output over magenta and find the stray pixels. Usually the frame has a
  gap in its outer edge; close it with `-morphology Close Disk:2` on the frame's alpha, or
  lower `--pad`.
- Blob or speck at a frame corner: the stray-pixel filter missed it. Raise the
  `area-threshold` in the script or clean the frame's alpha.
- Visible seam just inside the bezel: `--pad` is too small for an upscaled frame; try 8.
