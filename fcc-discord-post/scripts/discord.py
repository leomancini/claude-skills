#!/usr/bin/env python3
"""Post to the FCC Studio Discord as the bot. The token never leaves the server."""
import argparse, base64, json, os, pathlib, re, subprocess, sys

HOST_FILE = pathlib.Path("~/.config/fcc-discord/host").expanduser()
GUILD = "1200677675119947796"
LIMIT = 2000
MAX_IMAGES_BYTES = 9 * 1024 * 1024

# Runs on the server, in the bot's folder. JOB is put in front of it.
REMOTE = r"""
require('dotenv').config({ quiet: true });
const API = 'https://discord.com/api/v10';
const auth = { Authorization: 'Bot ' + process.env.DISCORD_BOT_TOKEN };
async function call(path, options = {}) {
  const res = await fetch(API + path, { ...options, headers: { ...auth, ...options.headers } });
  const body = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(`discord said ${res.status}: ${body.message || 'unknown error'}${body.errors ? ' ' + JSON.stringify(body.errors) : ''}`);
  return body;
}
const json = (method, body) => ({ method, headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
const link = m => `https://discord.com/channels/${JOB.guild}/${m.channel_id}/${m.id}`;
const mentions = JOB.ping ? { parse: ['users', 'roles', 'everyone'] } : { parse: [] };

async function textChannels() {
  const all = await call(`/guilds/${JOB.guild}/channels`);
  const groups = new Map(all.filter(c => c.type === 4).map(c => [c.id, c.name]));
  return all.filter(c => c.type === 0 || c.type === 5).sort((a, b) => a.position - b.position)
    .map(c => ({ id: c.id, name: c.name, group: groups.get(c.parent_id) || '' }));
}
async function ownMessage() {
  const [me, message] = await Promise.all([call('/users/@me'), call(`/channels/${JOB.channel}/messages/${JOB.message}`)]);
  if (message.author.id !== me.id) throw new Error('that message was not posted by the bot, so it cannot be edited.');
  return message;
}
const actions = {
  async channels() {
    const want = JOB.filter.toLowerCase();
    const found = (await textChannels()).filter(c => c.name.toLowerCase().includes(want));
    console.log(found.map(c => `#${c.name}  ${c.id}  ${c.group}`).join('\n') || 'no matching channel');
  },
  async post() {
    const channels = await textChannels();
    const hits = channels.filter(c => c.id === JOB.channel || c.name === JOB.channel);
    if (hits.length !== 1) throw new Error(`${hits.length || 'no'} channels are called "${JOB.channel}". nothing was posted.`);
    if (JOB.dryRun) return console.log(`dry run, nothing posted. to #${hits[0].name}, ${JOB.content.length} characters, ${JOB.images.length} image(s):\n\n${JOB.content}`);
    const body = { content: JOB.content, allowed_mentions: mentions };
    let options = json('POST', body);
    if (JOB.images.length) {
      const form = new FormData();
      form.append('payload_json', JSON.stringify(body));
      JOB.images.forEach((image, i) => form.append(`files[${i}]`, new Blob([Buffer.from(image.data, 'base64')]), image.name));
      options = { method: 'POST', body: form };
    }
    const message = await call(`/channels/${hits[0].id}/messages`, options);
    console.log(`posted to #${hits[0].name}: ${link(message)}`);
  },
  async show() {
    const m = await call(`/channels/${JOB.channel}/messages/${JOB.message}`);
    console.log(`${m.author.username}, ${m.timestamp}${m.edited_timestamp ? ' (edited)' : ''}, ${m.attachments.length} attachment(s)\n\n${m.content}`);
  },
  async edit() {
    const before = await ownMessage();
    if (JOB.dryRun) return console.log(`dry run, nothing changed.\n\n--- now\n${before.content}\n\n--- would become\n${JOB.content}`);
    const m = await call(`/channels/${JOB.channel}/messages/${JOB.message}`, json('PATCH', { content: JOB.content, allowed_mentions: mentions }));
    console.log(`edited: ${link(m)}`);
  },
};
actions[JOB.action]().catch(err => { console.error('error: ' + err.message); process.exitCode = 1; });
"""


def server():
    host = os.environ.get("FCC_DISCORD_HOST") or (HOST_FILE.read_text().strip() if HOST_FILE.exists() else "")
    if not host or host.startswith("-"):
        sys.exit(f"error: put the server's SSH address (user@host) in {HOST_FILE}.")
    return host


def read_message(source):
    text = sys.stdin.read() if source == "-" else pathlib.Path(source).expanduser().read_text()
    text = text.strip()
    length = len(text.encode("utf-16-le")) // 2
    if length > LIMIT:
        sys.exit(f"error: the message is {length} characters; Discord allows {LIMIT}. Nothing was sent.")
    return text


def parse_link(link):
    found = re.fullmatch(r"https://(?:\w+\.)?discord\.com/channels/(\d+)/(\d+)/(\d+)/?", link.strip())
    if not found:
        sys.exit("error: that is not a Discord message link.")
    if found[1] != GUILD:
        sys.exit("error: that message is not in the FCC Studio server.")
    return {"channel": found[2], "message": found[3]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    p = commands.add_parser("channels")
    p.add_argument("filter", nargs="?", default="")
    p = commands.add_parser("post")
    p.add_argument("channel")
    p.add_argument("file")
    p.add_argument("--image", action="append", default=[])
    p.add_argument("--ping", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    p = commands.add_parser("show")
    p.add_argument("link")
    p = commands.add_parser("edit")
    p.add_argument("link")
    p.add_argument("file")
    p.add_argument("--ping", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    job = {"action": args.action, "guild": GUILD}
    if args.action == "channels":
        job["filter"] = args.filter.lstrip("#")
    elif args.action == "post":
        images = [pathlib.Path(i).expanduser() for i in args.image]
        if sum(i.stat().st_size for i in images) > MAX_IMAGES_BYTES:
            sys.exit("error: the images are over 9 MB together. Nothing was sent.")
        job.update(channel=args.channel.lstrip("#"), content=read_message(args.file), ping=args.ping, dryRun=args.dry_run,
                   images=[{"name": i.name, "data": base64.b64encode(i.read_bytes()).decode()} for i in images])
        if not job["content"] and not images:
            sys.exit("error: there is nothing to post.")
    else:
        job.update(parse_link(args.link))
        if args.action == "edit":
            job.update(content=read_message(args.file), ping=args.ping, dryRun=args.dry_run)

    program = f"const JOB = {json.dumps(job)};\n{REMOTE}"
    remote = "source ~/.nvm/nvm.sh >/dev/null; cd ~/services/discord-bot && node --input-type=commonjs -"
    try:
        done = subprocess.run(["ssh", "-o", "ConnectTimeout=15", server(), remote], input=program, text=True, timeout=90)
    except subprocess.TimeoutExpired:
        sys.exit("error: timed out. It may still have gone through: check the channel before trying again.")
    sys.exit(done.returncode)


if __name__ == "__main__":
    main()
