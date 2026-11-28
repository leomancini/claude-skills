---
name: add-kiosk-url
description: This skill should be used when the user asks to "add a URL to the kiosk", "add a page to the kiosk", "add this to the FCC kiosk", "put this site on the kiosk rotation", or otherwise wants to add (or list/remove) URLs in the FCC kiosk config at kiosk.fcc.lol/config.
---

# Add Kiosk URL

Adds URLs to the FCC kiosk rotation — the same list edited by hand at
`https://kiosk.fcc.lol/config?fccApiKey=<key>`. The config page is a front end for the API at
`https://kiosk-server.fcc.lol`, and this skill calls that API directly.

## API key (local only)

The key is **never** stored in this repo. The helper script reads it from:

- `$FCC_KIOSK_API_KEY` if set, otherwise
- `~/.config/fcc-kiosk/api-key` (one line, `chmod 600`)

If neither exists, ask the user for the key and save it to that file. Do not write it into the skill,
a commit, or any other file in a repo. Do not echo it back to the user.

## Helper script

`~/.claude/skills/add-kiosk-url/scripts/kiosk.sh`:

```bash
kiosk.sh list [screen]                      # show existing entries (x = disabled)
kiosk.sh add <id> <title> <url> [screen]    # add an entry
kiosk.sh remove <id> [screen]               # remove an entry
kiosk.sh show <id> [screen]                 # switch the kiosk to that entry right now
```

`screen` defaults to `A`, which is what the config page uses when no `screen` param is given.

## Entry format

Each entry has these fields:

- `id`: unique kebab-case slug, e.g. `nyc-sky-colors-history`
- `title`: display name, starting with an emoji to match the existing ones, e.g. `🌇 NYC Sky Colors History`
- `url`: the page to show. It can contain server-side template placeholders such as
  `{CARTRIDGE_MACHINE_API_KEY}`, which the kiosk server fills in. Use a placeholder rather than
  pasting a literal secret into the URL when one already exists for that service (run `list` to see them).

New entries are enabled, and the server adds them to the end of the rotation.

## Workflow

0. Check that the key exists locally (`test -s ~/.config/fcc-kiosk/api-key || test -n "$FCC_KIOSK_API_KEY"`).
   If it doesn't, **stop and ask the user for the kiosk API key** (it's the `fccApiKey` value in their
   `kiosk.fcc.lol/config?fccApiKey=...` link). Save it with
   `mkdir -p ~/.config/fcc-kiosk && chmod 700 ~/.config/fcc-kiosk && printf '%s\n' "<key>" > ~/.config/fcc-kiosk/api-key && chmod 600 ~/.config/fcc-kiosk/api-key`,
   then continue.
1. Run `kiosk.sh list` to see the current entries and their conventions, and to avoid a duplicate id or URL.
2. Get the URL from the user. If they didn't give a title or id, pick them: fetch the page title if
   needed, add a fitting emoji, and slugify the title for the id. Ask only if the purpose of the page is unclear.
3. Run `kiosk.sh add "<id>" "<title>" "<url>"` (once per URL when adding several).
4. Run `kiosk.sh list` again to check the new entry, then tell the user what was added.
5. Run `kiosk.sh show <id>` only if the user asks to display it now.

Reordering, editing, and enabling/disabling are easiest on the config page itself, but the API also supports
them (JSON body always includes `fccApiKey` and `screen`):
`PUT /edit-url {id, newId, title, url}`, `PUT /toggle-url-enabled {id, enabled}`, `PUT /update-order {orderedIds}`.
