#!/usr/bin/env python3
"""Remove dust, hairs and scratches from a photo with Nano Banana 3, then colour correct it.

The model's full 4K render is the result. Once it comes back it is scaled to the
original's size and colour corrected: white balance against the whites in the
photo, black and white points set, and a vibrance lift. The output is a plain
sRGB JPEG with no HDR gain map.

  ai_photo_retouch.py PHOTO [--where "the screen glass"] [options]
"""
import argparse
import base64
import io
import json
import os
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request

import numpy as np
from PIL import Image, ImageCms, ImageOps

MODEL = "gemini-nano-banana-3"
API = "https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent"
KEY_FILE = os.path.expanduser("~/.config/ai-photo-retouch/gemini_api_key")
RATIOS = {"1:1": 1, "4:3": 4 / 3, "3:4": 3 / 4, "3:2": 3 / 2, "2:3": 2 / 3,
          "16:9": 16 / 9, "9:16": 9 / 16, "5:4": 5 / 4, "4:5": 4 / 5, "21:9": 21 / 9}
PROMPT = (
    "Remove every hair, fibre and strand of lint, every scratch and scuff (long or short, "
    "fine or deep), and all dust specks and fingerprints from {where}. Clean every surface "
    "of it, front, top and sides, not only the most obvious one. Dark and shadowed faces "
    "matter most: every tiny pale speck on them is dust and must go, leaving them evenly clean. Also remove any stray hair, "
    "fibre, lint or crumb lying on the background and on the surface it sits on. Keep the material's own "
    "surface texture, grain, pattern and finish: those are not defects. "
    "Change nothing else: keep every other detail, all text and graphics, textures, "
    "lighting, colors, framing and composition exactly as they are. Do not brighten, dim, "
    "recolor or redraw anything: dim lines stay dim, and every element keeps its brightness."
)
SRGB = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB"))
LUMA = np.array([0.2126, 0.7152, 0.0722], np.float32)


def api_key():
    key = os.environ.get("GEMINI_API_KEY")
    if not key and os.path.exists(KEY_FILE):
        key = open(KEY_FILE).read().strip()
    if not key:
        sys.exit("No API key: set GEMINI_API_KEY or put the key in " + KEY_FILE)
    return key


def load(path):
    """Open a photo upright, as sRGB, along with its EXIF."""
    if path.lower().endswith((".heic", ".heif")):
        tmp = os.path.join(tempfile.mkdtemp(prefix="ai-photo-retouch-"), "in.jpg")
        subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "100",
                        path, "--out", tmp], check=True, capture_output=True)
        path = tmp
    im = Image.open(path)
    icc = im.info.get("icc_profile")
    im = ImageOps.exif_transpose(im)
    exif = im.getexif()
    im = im.convert("RGB")
    if icc:
        # The model ignores colour profiles. Sent as-is, a Display P3 photo comes back dull.
        im = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(icc)), SRGB,
                                       outputMode="RGB")
    return im, exif


def generate(img, prompt, workdir):
    """Send the photo to the model and return the path of the image it sends back."""
    send = img.copy()
    send.thumbnail((4096, 4096), Image.LANCZOS)
    buf = os.path.join(workdir, "sent.jpg")
    send.save(buf, quality=93)
    ar = img.size[0] / img.size[1]
    ratio = min(RATIOS, key=lambda k: abs(RATIOS[k] - ar))
    body = {
        "contents": [{"parts": [
            {"text": prompt},
            {"inline_data": {"mime_type": "image/jpeg",
                             "data": base64.b64encode(open(buf, "rb").read()).decode()}},
        ]}],
        "generationConfig": {"responseModalities": ["IMAGE"],
                             "imageConfig": {"imageSize": "4K", "aspectRatio": ratio}},
    }
    req = urllib.request.Request(API % MODEL, data=json.dumps(body).encode(), headers={
        "Content-Type": "application/json", "x-goog-api-key": api_key()})
    try:
        resp = json.load(urllib.request.urlopen(req, timeout=600))
    except urllib.error.HTTPError as e:
        sys.exit("Model call failed: HTTP %s %s" % (e.code, e.read().decode()[:1500]))
    for cand in resp.get("candidates", []):
        for part in cand.get("content", {}).get("parts", []):
            data = part.get("inlineData") or part.get("inline_data")
            if data:
                out = os.path.join(workdir, "generated.png")
                with open(out, "wb") as f:
                    f.write(base64.b64decode(data["data"]))
                Image.open(out).convert("RGB").save(out)
                return out
    sys.exit("Model returned no image: " + json.dumps(resp)[:1500])


def white_balance(f, strength):
    """Neutralise the cast measured on the brightest near-neutral pixels."""
    mx, mn = f.max(axis=2), f.min(axis=2)
    lum = f @ LUMA
    cand = ((mx - mn) / np.maximum(mx, 1e-3) < 0.12) & (mx < 0.985) & (lum > 0.45)
    if not strength or cand.mean() < 0.0005:
        return f, None
    white = cand & (lum >= np.percentile(lum[cand], 70))
    lin = f ** 2.2
    mean = lin[white].mean(axis=0)
    gains = 1 + (mean.mean() / mean - 1) * strength
    gains /= gains @ LUMA  # keep brightness where it was
    return np.clip(lin * gains, 0, 1) ** (1 / 2.2), (mean ** (1 / 2.2) * 255, gains)


def levels(f, strength):
    """Set the black and white points from the photo's own darkest and brightest tones."""
    if not strength:
        return f, None
    lum = (f @ LUMA)[::4, ::4]
    lo, hi = np.percentile(lum, 0.3), np.percentile(lum, 99.7)
    lo = min(lo, 0.08) * strength              # never lift more than a little shadow
    hi = 1 - (1 - max(hi, 0.88)) * strength    # never stretch highlights far
    return np.clip((f - lo) / max(hi - lo, 1e-3), 0, 1), (lo * 255, hi * 255)


def vibrance(f, amount):
    """Saturate muted colours more than ones that are already strong."""
    if not amount:
        return f
    lum = (f @ LUMA)[..., None]
    sat = (f.max(axis=2) - f.min(axis=2))[..., None]
    return np.clip(lum + (f - lum) * (1 + amount * (1 - sat) ** 1.5), 0, 1)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("photo")
    p.add_argument("--where", default="the object in this photo, including any screen or glass on it",
                   help="what to clean, in words, for the model prompt")
    p.add_argument("--out", help="default: retouched/<photo>-retouched.jpg in the original's folder")
    p.add_argument("--overwrite", action="store_true")
    p.add_argument("--reuse", help="a generated image from an earlier run, instead of calling the model")
    p.add_argument("--refine", help="a generated image from an earlier run that still has defects: "
                                    "send it to the model again for a second cleaning pass")
    p.add_argument("--workdir", help="where to keep the generated image and previews")
    p.add_argument("--wb", type=float, default=1.0, help="white balance strength, 0 turns it off")
    p.add_argument("--levels", type=float, default=1.0, help="black/white point strength, 0 turns it off")
    p.add_argument("--vibrance", type=float, default=0.25, help="vibrance lift, 0 turns it off")
    args = p.parse_args()

    src = os.path.abspath(args.photo)
    name = os.path.splitext(os.path.basename(src))[0] + "-retouched.jpg"
    out = args.out or os.path.join(os.path.dirname(src), "retouched", name)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    if os.path.exists(out) and not args.overwrite:
        sys.exit("Output exists (pass --overwrite to replace it): " + out)
    workdir = args.workdir or tempfile.mkdtemp(prefix="ai-photo-retouch-")
    os.makedirs(workdir, exist_ok=True)
    orig, exif = load(src)

    if args.refine:
        again = Image.open(args.refine).convert("RGB")
        gen_path = generate(again, PROMPT.format(where=args.where), workdir)
    else:
        gen_path = args.reuse or generate(orig, PROMPT.format(where=args.where), workdir)
    gen = Image.open(gen_path).convert("RGB")
    gen_size = gen.size
    gen = gen.resize(orig.size, Image.LANCZOS)
    drift = float(np.abs(np.asarray(orig.convert("L")).astype(np.int16)
                         - np.asarray(gen.convert("L")).astype(np.int16)).mean())

    # Colour correction, applied to what the model sent back.
    f = np.asarray(gen).astype(np.float32) / 255
    f, wb_info = white_balance(f, args.wb)
    f, lv_info = levels(f, args.levels)
    f = vibrance(f, args.vibrance)
    res = Image.fromarray((f * 255 + 0.5).astype(np.uint8))

    kw = {"quality": 95, "subsampling": 0, "icc_profile": SRGB.tobytes()}
    if exif:
        kw["exif"] = exif.tobytes()
    res.save(out, **kw)  # a plain sRGB JPEG: no gain map, so SDR

    # Previews: whole frame, and the middle of it at full size.
    w, h = orig.size
    box = (w // 2 - 800, h // 2 - 600, w // 2 + 800, h // 2 + 600)
    previews = []
    for name, im in (("before", orig), ("after", res)):
        small = im.copy()
        small.thumbnail((1500, 1500))
        small.save(os.path.join(workdir, name + ".jpg"), quality=90)
        im.crop(box).save(os.path.join(workdir, name + "-detail.jpg"), quality=92)
        previews += [os.path.join(workdir, name + ".jpg"), os.path.join(workdir, name + "-detail.jpg")]
    # Dust hides in dark areas: a large copy with the shadows lifted makes what is left easy to see.
    lifted = res.copy()
    lifted.thumbnail((2400, 2400), Image.LANCZOS)
    lifted = Image.fromarray((np.clip((np.asarray(lifted) / 255.0) ** 0.45 * 1.15, 0, 1) * 255).astype(np.uint8))
    lifted.save(os.path.join(workdir, "after-shadows.jpg"), quality=90)
    previews.append(os.path.join(workdir, "after-shadows.jpg"))

    print("saved:", out, "%dx%d" % orig.size, "sRGB, SDR")
    print("model output %dx%d, mean difference from original %.1f%s" % (
        gen_size + (drift, " (HIGH: check the framing still matches)" if drift > 18 else "")))
    if wb_info:
        print("white balance: white was RGB %s, gains %s" % (
            np.round(wb_info[0]).astype(int).tolist(), [round(float(g), 3) for g in wb_info[1]]))
    elif args.wb:
        print("white balance: skipped, no white found in the photo")
    if lv_info:
        print("levels: black point %d, white point %d" % (round(lv_info[0]), round(lv_info[1])))
    print("vibrance: +%.2f" % args.vibrance)
    print("generated image (pass to --reuse to retune without paying again):", gen_path)
    print("previews:", " ".join(previews))


if __name__ == "__main__":
    main()
