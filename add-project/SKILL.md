---
name: add-project
description: This skill should be used when the user asks to "add a project", "create a project", "add a new project to the site", "add a project to the projects site", or wants to add a project entry to the projects site generator.
---

# Add Project

This skill adds a new project to the projects site generator at `~/Developer/Local Server Root/projects-site-generator`.

## Project Data Model

Each project is a folder inside `projects/` containing:

- `manifest.json` (required) — project metadata
- `longDescription.txt` (optional) — extended description with markdown-style links
- `screenshots/` (optional) — project images
- `downloads/` (optional) — downloadable files

### manifest.json Schema

```json
{
    "name": "Project Name",
    "shortDescription": "One-line description",
    "startDate": {
        "string": "Month Year or Full Date (e.g., 'August 2025' or 'August 17, 2025')"
    },
    "links": [
        {
            "type": "github|portfolio|mobile|mobile_ios|mobile_android|desktop|live_site|link|video|article|patent|twitter|twitter_archive|download|slides|3d_model|storage|document|gallery-sign|artifact",
            "label": "Display Text or DEFAULT_FOR_TYPE",
            "icon": "DEFAULT_FOR_TYPE",
            "url": "https://..."
        }
    ],
    "tags": ["tag1", "tag2"],
    "credits": [
        {
            "name": "Person Name",
            "type": "artist|developer|etc",
            "link": "https://..."
        }
    ]
}
```

Notes:
- `links`, `tags`, and `credits` are all optional. Omit any that don't apply (don't include empty arrays).
- For `label` and `icon`, use `"DEFAULT_FOR_TYPE"` unless the user specifies custom text.
- Tags like `github`, `live-site`, `3d`, `audio`, `video` are auto-generated — do not add them manually.
- The folder name should be a kebab-case version of the project name.

### longDescription.txt Format

Plain text. Links use the format: `[link="url" Link Text]`

### House style

Descriptions follow the house style: every short description should sound like the existing short descriptions, and every long description should sound like the existing long descriptions. Before writing either, read a good sample of recent ones:

- Short: `shortDescription` in `projects/*/manifest.json`
- Long: `projects/*/longDescription.txt`

Match their voice, length, sentence structure, punctuation and capitalization, and how they open. Don't make one sound like the other: short descriptions follow the short-description pattern, and long descriptions follow the long-description pattern. Apply this whether you write the text yourself or tidy up what the user gave you, but keep the user's facts and don't invent details.

For long descriptions, also read `docs/long-description-style.md` in the projects-site-generator repo and follow it, so every project's description sounds the same. Where it and the existing descriptions differ, the style guide wins. It covers length, voice, how to avoid sounding like AI, punctuation, and the other markup tags (`[code=]`, `[bold=]`, `[smallcaps=]`, `[emoji=]`).

### screenshots/ Media Conventions

The `screenshots/` folder renders its files in alphabetical order. Besides images (`.png`, `.jpg`, `.gif`) and videos (`.mp4`, `.mov`), it supports:

- **YouTube video** — a `.txt` file whose name contains `youtube` (e.g. `youtube-1.txt`) containing a single YouTube URL. Renders as an embedded player. Modifiers in the filename: `--autoplay` (muted/looped/no controls), `--aspect=9x16` (custom aspect ratio).
- **YouTube playlist** — a `.txt` file whose name contains `youtube-playlist` (e.g. `youtube-playlist-1.txt`) containing a playlist URL (`https://www.youtube.com/playlist?list=...` or any watch URL with a `&list=...` param). Every video in the playlist is fetched and rendered as its own individual embedded player, in playlist (oldest-first) order. Supports the same `--autoplay` and `--aspect=` modifiers, which apply to all videos, plus `--newest-first` to reverse the order so the latest video shows first. Playlist contents are cached for 6 hours.

Both auto-generate `video` and `youtube` tags — do not add those manually.

### Thumbnails

Each project has one `thumbnail.jpg` (1200x800), made by `tools/generate-thumbnails`. When making or fixing one by hand, read `docs/thumbnail-style.md` in the projects-site-generator repo and follow it: it sets the standard framing for a 1-up phone, 3-up phones, a browser window, a grid of items and a screen, and says how to mark a thumbnail as hand-made (`"thumbnailManual": true`) so it is not remade.

### App icon picture

For an iPhone app, the project page can show the app's icon with its name under it, as on the home screen. Build it with `tools/tiles/app-icon-picture.sh` in the projects-site-generator repo, never by hand, so every one is the same:

```bash
tools/tiles/app-icon-picture.sh --name Share \
  --out projects/my-project/screenshots/001-icon@2x.png AppIcon.png
```

- The icon is the 1024x1024 file in the app's `Assets.xcassets/AppIcon.appiconset`.
- The name is what iOS shows under the icon: `INFOPLIST_KEY_CFBundleDisplayName` in `project.pbxproj` (or `CFBundleDisplayName` in `Info.plist`), and the target's name when neither is set. Do not use the project's name on the site.
- Number the file so it comes after the project's screenshots (`001-icon@2x.png` after `000-3up@2x.png`).
- The picture is 2300x1293 on black, the size of a standard 3-up, with a 300px icon. The script saves it without a transparency channel: the page leaves the faint edge off any PNG that has one.

References: `multi-platform-broadcast`, `soft-electronics-controller-app`.

## No sensitive personal information

The site is public, so nothing that goes into a project may give away sensitive personal information. A name is fine (Leo's, a collaborator's in `credits`). These are not:

- **Where something is.** No latitude and longitude, of any place: not in text, not in a link (`?location=40.7,-73.9`, a Google Maps address with coordinates in it), not in a code sample, and not in a photo's EXIF data. No home or studio address either. A neighborhood or city in words is fine. When a link or an example cannot work without coordinates (an API endpoint that takes `?location=`), use the generic New York City point, `40.7128,-74.0060` (City Hall), and no other. A point the user has chosen for one project, rounded to three decimals, is also fine for that project (the map link in `historical-aerial-photo-viewer`).
- **Contact details and identifiers.** No personal email address, phone number, or account or device identifier (a serial number, a Tailscale name, a private IP address).
- **Secrets.** No API keys, tokens or passwords, including in code samples and in files under `downloads/`.
- **Other people.** Nothing personal about anyone else beyond their name, unless the user says it is meant to be public.

How to apply it:

- Read every piece of text before it goes in (`manifest.json`, `longDescription.txt`, `.txt` files in `screenshots/`, anything in `downloads/`) and look at every screenshot and photo for the same things showing in the picture (a chat with a phone number, a map centered on home, a shipping label).
- Photos: `./push` runs `tools/strip-location`, which removes the GPS block and the camera and lens serial numbers from every JPG, PNG and WEBP before upload and keeps everything else, including an HDR gain map. Do not rely on it for anything it does not cover: video files, and whatever is visible in the picture itself.
- If something sensitive is needed to tell the project's story, stop and ask the user before adding it. If you find something sensitive that is already on the site, tell the user; do not quietly leave it.

## Workflow

1. Run `./pull` from the projects-site-generator directory to sync the latest changes before doing anything else. It pulls the site code with git and the `projects/` content with rsync.
2. Ask the user for the project details. At minimum, gather:
   - Project name
   - Short description
   - Start date (month and year, or full date)
3. Optionally gather: links, tags, credits, and a long description. Only include fields the user provides — do not prompt for every optional field unless the user seems to want a thorough entry.
   - Before you write the short or long description, read existing ones and follow the house style (see "House style" above).
4. Create the project folder at `~/Developer/Local Server Root/projects-site-generator/projects/{folder-name}/`.
5. Write `manifest.json` with the gathered data.
6. If the user provided a long description or asked for one, write `longDescription.txt` following `docs/long-description-style.md`.
7. If the user wants to add screenshots, create the `screenshots/` folder and let them know to place files there. Images (PNG/JPG/GIF) and videos (MP4/MOV) don't need compressing by hand: `./push` compresses new media automatically (lossless for images, visually lossless H.264 for videos).
   - Screenshots render in filename order and flow side by side, wrapping when the row is full. To force the next item onto a new row on wide screens, add `--break` to a file's name (e.g. `000-3-3up--break@2x.png`). It works on images, videos, audio and YouTube files, but not plain `.txt` text files (their `--suffix` is a style class).
8. Ask the user if they want to push the changes now. If yes, run `./push "Add {project name}" {folder-name}` from the projects-site-generator directory (the folder name makes it sync only that project, which is much faster). The script:
   - pulls first, and stops if this copy is behind the server,
   - compresses new media (`tools/compress-media`),
   - uploads new and changed files in `projects/` to leomancini.net with rsync (`tools/sync-projects push`). `projects/` is not a git repo. Preview with `./tools/sync-projects push --dry-run {folder-name}`. A push never deletes files on the server; see "Removing or renaming a screenshot" below,
   - commits and pushes the site code with git (GitHub and leomancini.net),
   - has the server make the list of projects and the finished pages from its own files (`tools/build-site`). Nothing is built on this computer and the list is not in git.
   If the projects sync fails, don't retry it right away: the server's disk stalls under load, so tell the user and let them decide when to run `./tools/sync-projects push` again.

## Things that go wrong

The repo's `CLAUDE.md` has the full rules; read it before any push. Three things to know up front:

- **Removing or renaming a screenshot.** `./push` only adds and updates; it cannot delete anything on the server, and a file deleted locally with `rm` comes back with the next pull. To delete: `./pull {folder-name}`, then `./tools/sync-projects remove {folder-name}/screenshots/<file>` (several paths are fine); it lists the files and stops. Show the user that list, get a yes, and run it again with `CONFIRM_DELETES=<count>`. To rename: `./tools/sync-projects rename <old> <new>` (paths under `projects/`; works for a whole project too). Both make the site again by themselves. To replace a screenshot under the same name, overwrite it and push. Details are under "Deleting and renaming on the server" in `CLAUDE.md`.
- **The page did not change after a push.** The last step of `./push` makes the pages on the server. If it failed (the push says so), everything is uploaded but the old page is still served: run `./push` again.
- **Compressors.** `./push` stops before uploading if a compressor for the waiting files is missing, and prints the command (`brew install oxipng jpeg-turbo gifsicle ffmpeg` covers all of them). Install it and push again, so nothing goes up uncompressed. Don't set `ALLOW_UNCOMPRESSED=1` unless the user asks for that. Keep full-quality originals (lossless PNGs, video masters) outside `projects/`, for example on the user's Google Drive; the site copy is the compressed one.
