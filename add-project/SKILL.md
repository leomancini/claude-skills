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
            "type": "github|portfolio|mobile|mobile_ios|mobile_android|desktop|live_site|link|video|article|patent|twitter|twitter_archive|download|slides|3d_model|storage|document|gallery-sign",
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
6. If the user provided a long description, write `longDescription.txt`.
7. If the user wants to add screenshots, create the `screenshots/` folder and let them know to place files there. Images (PNG/JPG/GIF) and videos (MP4/MOV) don't need compressing by hand: `./push` compresses new media automatically (lossless for images, visually lossless H.264 for videos).
   - Screenshots render in filename order and flow side by side, wrapping when the row is full. To force the next item onto a new row on wide screens, add `--break` to a file's name (e.g. `000-3-3up--break@2x.png`). It works on images, videos, audio and YouTube files, but not plain `.txt` text files (their `--suffix` is a style class).
8. Ask the user if they want to push the changes now. If yes, run `./push "Add {project name}"` from the projects-site-generator directory. The script:
   - compresses new media (`tools/compress-media`),
   - commits and pushes the site code with git (GitHub and leomancini.net),
   - mirrors `projects/` to leomancini.net with rsync (`tools/sync-projects push`). `projects/` is not a git repo. The sync also deletes files on the server that were removed locally; preview with `./tools/sync-projects push --dry-run`.
   If the projects sync fails, don't retry it right away: the server's disk stalls under load, so tell the user and let them decide when to run `./tools/sync-projects push` again.
