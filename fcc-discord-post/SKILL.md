---
name: fcc-discord-post
description: This skill should be used when the user asks to "post to the FCC discord", "send this to the discord", "tell the discord bot to post", "post this in #channel", "send this update to the lists app channel", or otherwise wants to post a message or image in the FCC Studio Discord through the FCClaude bot, or to edit something the bot already posted.
---

# FCC Discord Post

Posts to the FCC Studio Discord as the bot (FCClaude), with the exact wording given. The bot's own
AI is not involved.

## Which channel

- If the user did not say which channel, **ask before posting**. Run `channels` first so the
  question can offer the likely ones. Never pick one silently.
- If they named one loosely ("the lists app channel"), run `channels <word>`. One clear match: use
  it. Several, or none: ask.

## Helper script

`~/.claude/skills/fcc-discord-post/scripts/discord.py`:

```bash
discord.py channels [filter]                                    # list text channels
discord.py post <channel> <message-file> [--image PATH]... [--dry-run]
discord.py show <message-link>                                  # read a message
discord.py edit <message-link> <message-file> [--dry-run]       # the bot's own messages only
```

`<channel>` is the exact name (with or without `#`) or its id. Write the message to a file in the
scratchpad first; `-` reads it from stdin. For an image alone, pass an empty file.

The bot's token stays on the FCC server: the script runs its Discord calls there over SSH. Never
print the token or copy it to this computer. The server's SSH address is read from
`$FCC_DISCORD_HOST` or `~/.config/fcc-discord/host` (one line, `user@host`). This repo is public, so
do not write the address into it. That file is a link to `Documents/Skills/fcc-discord-post/host` in
Google Drive. If it is missing (a new computer), link it once Drive for desktop is set up:
`mkdir -p ~/.config/fcc-discord && ln -s ~/Library/CloudStorage/GoogleDrive-*/"My Drive"/*Documents/Skills/fcc-discord-post/host ~/.config/fcc-discord/host`

## Writing the message

- Keep the user's points and facts. Do not add claims, and do not drop any without saying so.
- Match the bot's style: all lowercase, no emoji, Discord markdown (`**bold**`, `-` lists). Skip this
  if the user wants their own wording kept exactly.
- For an update, start with a bold title line. Add a credit such as "by leo and claude code" only if
  the user gives one.
- Reword anything that only makes sense to the user: "your Mac" becomes "leo's mac". Leave out notes
  meant for them, private details and secrets.
- The limit is 2000 characters. If it is longer, shorten it or ask about splitting it.
- Nobody gets pinged: mentions show as text but do not notify. Only add `--ping` if the user asks to
  notify people.

## Posting

A request to post, with the text and channel known, is the go-ahead: post it without asking again. If
the user wants to see it first, use `--dry-run` and show them the text.

If a post fails or times out, check the channel before trying again, so it is not posted twice.

Afterwards, give the message link and mention anything reworded or left out.
