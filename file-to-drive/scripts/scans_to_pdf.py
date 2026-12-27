#!/usr/bin/env python3
"""Combine JPEG scans into one PDF, embedding the JPEG data unchanged. Needs Pillow."""
import argparse
import sys
import zlib
from pathlib import Path

from PIL import Image

EXIF_ROTATION = {1: 0, 3: 180, 6: 90, 8: 270}
COLORS = {"L": ("/DeviceGray", 1), "RGB": ("/DeviceRGB", 3)}


def load(path, fallback_dpi):
    with Image.open(path) as im:
        if im.format != "JPEG":
            raise ValueError(f"{path}: {im.format}, not JPEG")
        if im.mode not in COLORS:
            raise ValueError(f"{path}: unsupported colour mode {im.mode}")
        orientation = im.getexif().get(274, 1)
        if orientation not in EXIF_ROTATION:
            raise ValueError(f"{path}: mirrored EXIF orientation {orientation}")
        im.load()  # raises if the scan is truncated
        dpi = float(im.info.get("dpi", (0, 0))[0])
        if dpi <= 96:  # 72/96 are placeholders written by editors, not scan resolution
            dpi = fallback_dpi
        return dict(data=Path(path).read_bytes(), size=im.size, mode=im.mode, dpi=dpi,
                    icc=im.info.get("icc_profile"), rotation=EXIF_ROTATION[orientation])


def build(pages):
    objects = [b"<< /Type /Catalog /Pages 2 0 R >>", b""]

    def add(body):
        objects.append(body)
        return len(objects)

    def stream(entries, data):
        return add(f"<< {entries} /Length {len(data)} >>\nstream\n".encode() + data + b"\nendstream")

    kids = []
    for p in pages:
        space, channels = COLORS[p["mode"]]
        if p["icc"]:
            icc = stream(f"/N {channels} /Alternate {space} /Filter /FlateDecode", zlib.compress(p["icc"]))
            space = f"[/ICCBased {icc} 0 R]"
        w, h = p["size"]
        pw, ph = (round(v * 72 / p["dpi"], 2) for v in (w, h))
        image = stream(f"/Type /XObject /Subtype /Image /Width {w} /Height {h} /ColorSpace {space} "
                       "/BitsPerComponent 8 /Filter /DCTDecode", p["data"])
        content = stream("", f"q {pw} 0 0 {ph} 0 0 cm /Im0 Do Q".encode())
        kids.append(add(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {pw} {ph}] /Rotate {p['rotation']} "
                        f"/Resources << /XObject << /Im0 {image} 0 R >> >> /Contents {content} 0 R >>".encode()))
    refs = " ".join(f"{k} 0 R" for k in kids)
    objects[1] = f"<< /Type /Pages /Kids [{refs}] /Count {len(kids)} >>".encode()

    out, offsets = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n"), []
    for number, body in enumerate(objects, 1):
        offsets.append(len(out))
        out += f"{number} 0 obj\n".encode() + body + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode()
    out += b"".join(f"{o:010d} 00000 n \n".encode() for o in offsets)
    out += f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    return bytes(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("images", nargs="+", help="JPEGs in page order")
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--dpi", type=float, default=300, help="used when a scan has no real DPI (default 300)")
    ap.add_argument("--rotate", action="append", default=[], metavar="PAGE:DEGREES",
                    help="turn a page clockwise by 90, 180 or 270; repeatable")
    args = ap.parse_args()
    try:
        if args.dpi <= 0:
            raise ValueError("--dpi must be positive")
        pages = [load(p, args.dpi) for p in args.images]
        for item in args.rotate:
            page, degrees = (int(v) for v in item.split(":"))
            if not 1 <= page <= len(pages) or degrees not in (90, 180, 270):
                raise ValueError(f"bad --rotate {item}")
            pages[page - 1]["rotation"] = (pages[page - 1]["rotation"] + degrees) % 360
        pdf = build(pages)
        with open(args.out, "xb") as f:  # x: never overwrite
            f.write(pdf)
    except (OSError, ValueError) as e:
        sys.exit(f"error: {e}")
    print(f"{args.out}: {len(pages)} page(s), {len(pdf):,} bytes")


if __name__ == "__main__":
    main()
