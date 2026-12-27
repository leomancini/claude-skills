---
name: file-to-drive
description: File Leo's documents and scans into Google Drive the way Leo usually organizes them. Use when asked to file, name, sort, upload or put away scans, JPEGs or PDFs in Drive, combine scanned pages into PDFs, or decide where something belongs - insurance paperwork, medical and vaccine records, cards, letters and notes from friends or family, memorabilia, IDs, housing, vehicle, pet, work and tax documents.
---

# File to Drive

Turn loose scans and documents into well-named files in the right Drive folder.

Everything below describes habits observed in December 2026. These are **suggestions, not rules**.
The live Drive wins: folders get renamed and conventions drift, so look at the destination
before naming or filing anything. If `local/drive-map.md` exists next to this file, read it for
personal specifics (people, folders, quirks). `local` is a gitignored link to
`Documents/Skills/file-to-drive` in Drive, so it syncs between computers. This repo is public:
never put names, addresses, providers or document contents in this file.

If `local` is missing (a new computer), link it once Drive for desktop is set up:
`ln -s ~/Library/CloudStorage/GoogleDrive-*/"My Drive"/*Documents/Skills/file-to-drive ~/.claude/skills/file-to-drive/local`

## Workflow

1. **Confirm the batch.** Use only the files or folder Leo names, and only once Leo says
   scanning is finished. Never pull files from the Trash; they were probably discarded on purpose.
2. **Read every page.** Look at each image. Note what it is, who it is from and to, any date,
   page numbers, orientation, and blank backs. Filename order is only a hint. Watch for one scan
   holding several items, and for a full scan alongside crops made from it.
3. **Group pages into documents.** Cards: front, inside, back, then envelope if kept.
   Paperwork: printed page order. Do not merge separate items just because they were scanned together.
4. **Look at the live destination.** List the likely folder and its siblings, copy the naming
   pattern of the newest comparable files, and check whether the item is already there.
5. **Propose a plan and wait for approval.** One table: source scans in page order, new filename,
   destination folder, and anything uncertain. Call out new folders, possible duplicates,
   skipped pages and anything being moved to an archive.
6. **Straighten and crop** where it helps (see Straightening and cropping), then **build PDFs in a staging folder** with the script below, then look at the rendered pages.
7. **Copy into Drive, then verify** (see Filing).
8. **Report** what went where and what was left out. Keep the source scans unless Leo asks
   for them to be removed.

## Filenames

Usual shape: `Description – Date.pdf`, in Title Case, with a spaced **en dash** (`–`, not `-`).

| Kind | Pattern |
|---|---|
| Dated document | `Blood Test – 01-15-2020.pdf` |
| Provider paperwork | `Provider Document Type – MM-DD-YYYY.pdf` |
| Coverage period | `ID Card – 01-01-2020 to 01-01-2021.pdf` |
| Insurance card | `Carrier Card – Employer.pdf` |
| Card received | `Birthday Card from Name – 2020.pdf` |
| Card to someone else | `Birthday Card from Name to Name – 2020.pdf` |
| Letters, notes, postcards | `Letter from Name – 01-15-2020.pdf`, `Postcard from Name – 01-2020.pdf` |
| Card with a reason | `Card from Name – Get Well.pdf` |
| Several people, same record | `Name – Provider Record.pdf` inside an event folder |

- **Dates:** `MM-DD-YYYY` when the day is known. Month only appears as `MM-YYYY` or, more often
  lately, `January 2020`. Birthday and holiday cards usually need just the year.
- Use the date on the document (service, letter or notice date), not the scan date.
- **Unknown date:** leave it out, or ask. Never invent one. `(???)` marks a doubtful detail.
- Do not repeat what the folder already says: inside a policy folder, `ID Card – ...` is enough.
- Qualifiers go at the end in parentheses: `(Blank)`, `(Updated)`, `(Scanned)`.
- Avoid `/` and `:`. Some old names contain colons or ISO dates; do not copy those unless the
  specific folder uses them consistently (dated visit folders do: `YYYY-MM-DD – Place`).

## Where things go

Top-level folders start with an emoji (`🍎 Health`, `📄 Documents`), and subfolders are plain.
Match by the words, since the emoji may change.

| Item | Usual home |
|---|---|
| Health insurance | `Health/Insurance/<employer that provided it>`; for the current job, check the local map, since it may live with that job's benefits |
| Dental records and cards | `Health/Dental`, cards in its `Insurance Cards` |
| Vaccines | `Health/Vaccines/<type>`, then by year or dose; one-offs in `Other`, early records in `Childhood` |
| Lab results, imaging | `Health/Tests/<kind>` |
| Appointments, visit summaries | `Health/Visits`; a folder per illness when there are several documents |
| Medical bills, EOBs, receipts | `Health/Receipts` |
| Partner's own paperwork and health records | Partner's folder in `Documents`; shared vaccine visits stay together in `Health/Vaccines` |
| Cards from or to partner | Partner's folder: `Cards from ...` / `Cards to ...` (including cards others sent them) |
| Cards and letters from family | `Family/<person>`, often in `Cards from <person>`; joint cards from parents in their joint folder |
| Cards and notes from friends | `Friends/<person>` if a folder exists, otherwise `Friends/Other` |
| Wedding notes | `Documents/Marriage`, notes subfolder |
| IDs, passport, birth records | `Documents/Identity/<document type>` |
| Renters insurance, lease, utilities | `Housing/<city>/<address>/<topic>` |
| Vehicle insurance, registration, tickets | `Vehicles/<vehicle>/<topic>` |
| Transit tickets | `Documents/Tickets/<agency – Month YYYY>` |
| Pet records | `Cat/<topic>` |
| Job paperwork | `Work/Jobs/<employer>/<topic>` |
| Tax documents | `Taxes/<tax year>` |
| Childhood art, old photos | `Media`, in the matching collection |

Habits worth keeping:

- **Current vs. old:** some insurance and registration folders use `Latest` and `Archive`. Only the
  newest set stays in `Latest`; move older ones to `Archive`, even if they have not expired yet.
  Always list these moves in the plan.
- **Event folders:** group related documents under `Event – Date`, with short names inside.
- **Application packets stay whole:** a folder of everything submitted for one application keeps its
  own copies of IDs and statements, even when identical files exist elsewhere. Do not de-dupe it.
- **New folders:** a single item rarely gets one. Use `Other` or the parent until there are several.
- **Insurance is filed by what it covers**, not in one insurance folder. Check the policy type first.
- An item addressed to two people is filed once, not copied into both places. Separate cards
  to each person are still separate files.

## Straightening and cropping

Scans can be rotated so the item sits square, then cropped to remove extra white space around it.

- **Straighten first, then crop.** Turn the image so the item's edges and lines of text run parallel
  to the sides of the frame and its corners sit square. Judge by the paper's edges or printed lines;
  handwriting often slopes naturally, so do not level the page to it.
- Turns of 90, 180 or 270 degrees are lossless with `--rotate` in the PDF script. For a small tilt:
  `magick scan.jpeg -background white -rotate DEGREES +repage -quality 95 <staging>/straight.jpeg`
  (positive is clockwise). The canvas grows, so no corners are lost.
- Straighten each item separately when several on one scan sit at different angles: crop loosely,
  rotate, then crop to fit. Skip it when the tilt is not noticeable. Do not stretch or warp.

- **Always a plain rectangle or square**, with straight edges. Never cut around the outline of an
  odd-shaped or rounded item, mask the corners, or make the background transparent.
- **Never cut off any information.** A crop only fits the frame to the page or content: include every
  edge of the item plus a small margin, with all writing, stamps, page numbers and faint marks.
  If the edge is unclear, or it is a close call, crop less or not at all.
- Leave normal full-page documents alone; their margins are part of the page.
- Compare each crop with the original scan to confirm nothing is missing.
- Several items on one scan can become one rectangular crop each.
- Crop a copy in staging, never the original scan, and look at the result before using it:
  `magick <staging>/straight.jpeg -crop WxH+X+Y +repage -quality 95 <staging>/crop.jpeg`
- Mention rotations and crops in the plan table.

## Building PDFs

```bash
python3 ~/.claude/skills/file-to-drive/scripts/scans_to_pdf.py \
  --out "<staging>/Birthday Card from Name – 2020.pdf" front.jpeg inside.jpeg back.jpeg
```

Pages follow argument order. JPEG data is embedded unchanged, so there is no quality loss.
`--rotate 2:90` turns page 2 clockwise. Pages are sized from the scan's DPI; crops that lost it
(they report 72) are assumed to be 300 (`--dpi` changes that). It refuses to overwrite.
Check the result visually: `pdftoppm -r 50 -png file.pdf <staging>/check`.

Default to one PDF per document, even for a single page. Existing exceptions kept as images:
ID card fronts and backs, photos, and passports (a PDF plus a same-named folder of numbered pages).

## Filing

Drive for desktop is the simplest route: find the mount with
`ls -d ~/Library/CloudStorage/GoogleDrive-*/"My Drive"`.

- The `trash` command can fail on the mount while still exiting successfully. Trash files and make
  shortcuts in Drive on the web, and check the result.
- Copy with `cp -n`, first checking that the target name is free, then `cmp` source and copy.
- Listing large folders through the mount is slow. Search specific subfolders, not the whole Drive.
- A local copy is not proof of upload. Confirm with the Drive connector's `search_files`
  (by title) before saying it is in Drive; allow a little time for syncing.
- If the mount is missing, use the connector's `create_file` with the folder's `parentId` and
  `disableConversionToGoogleType: true`. The connector usually cannot move or rename files it did
  not create.
- Never overwrite, rename, move or delete existing Drive files without approval, and never change sharing.
- Before filing IDs, medical or financial documents, check that the destination is not shared more
  widely than expected.
