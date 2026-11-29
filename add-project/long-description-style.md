# Long Description Style

How to write `longDescription.txt` for a project so it sounds like the rest of the site. Read this before drafting or rewriting one.

## What it is for

The long description sits under the project name and short description. It says how the thing works or what it is made of. It does not repeat the short description and it does not sell the project.

Many projects have no long description at all. Leave the file out when there is nothing to add beyond the short description.

## Length

- Most are one or two sentences. The median across the site is about 13 words.
- Go to two or three short paragraphs only when there are distinct things to explain, like what you do, what happens next, and what it is built with.
- One idea per paragraph. Separate paragraphs with a blank line.

## Voice

- Plain and concrete. Describe what happens, in the order it happens.
- Present tense.
- Start with the action or the object, not with "This project is" or the project's name. Common openings:
  - An instruction to the reader: "Scan the QR code on the booth and upload a few photos from your phone."
  - A fragment with no subject: "Built in a Toyo Steel T-150 enclosure with a 3D-printed inner plate mounted with magnets."
  - The thing doing the work: "A camera and screen on the back of the backpack reflect the world behind you."
- Short sentences are fine. "Pick the one you like and it prints."
- No adjectives that praise the project (seamless, powerful, beautiful, smart, simple).
- No first person, unless the project is about Leo's own work history.
- Name real things: the model, the service, the hardware, the part number. Say "a Raspberry Pi inside the booth", not "a small computer".
- Give real numbers when they exist: "Every 15 seconds", "six options for each switch for a total of 216 unique images".
- Do not explain why the project exists or what was learned. Say what it does.

## Punctuation

- No em dashes or en dashes. Split into two sentences or reword.
- The one exception is text quoted verbatim inside `[codeblock="..."]`, such as a prompt. Leave its punctuation as written.
- No comma before "and" when it joins two clauses: "Everyone joins from their own phone and Claude is in the room alongside them."
- Do use a comma before "and" in a list of three or more: "parsed, geocoded, and shown on a map".
- End full sentences with a period, including one-line descriptions.

## Links and markup

- Link the specific thing named, with the name as the link text: `[link="https://ollama.com" Ollama]`. Never "click here" or a bare URL.
- Link models, services, APIs, and hardware products the first time they appear. Link each one once.
- Link related projects on the site by their page: `[link="https://leomancini.net/tai-ping" Tai Ping 太平]`. Mention the relationship in plain words: "An extension of the", "Update to the", "Fits into a".
- Link a specific line of source on GitHub when pointing at a prompt or schema.
- Other markup, used sparingly:
  - `[code="lucy-restyle-2"]` for model IDs, handles, URLs, and labels.
  - `[bold="Heading"]` or `[smallcaps="Examples"]` to title a list of links or endpoints.
  - `[emoji="✈️"]` at the start of a list row.
  - `·` between links on the same row.

## Examples to match

One paragraph:

> Camera feed is restyled in real time with the `lucy-restyle-2` model from Decart on a Lenovo Tab M9 inside a custom case with handles.

> Use the mobile web app to ask Open AI's GPT a question and the numerical answer will show up in the frame on the wall.

Two paragraphs:

> Scan the QR code on the booth and upload a few photos from your phone. The device uses Nano Banana 2 to combine them into three different styles. Pick the one you like and it prints.
>
> The print goes to a Polaroid Hi-Print 3x3 dye-sublimation printer, connected over Bluetooth to a Raspberry Pi inside the booth.

Good files to reread for tone: `ai-photo-booth`, `ibackpack`, `infinite-pixel-machine`, `birthday-chat-room`, `world-view`, `handheld-computer-vision-rig`.

## Before saving

- Does it repeat the short description? Cut the overlap.
- Could a sentence go without losing a fact? Cut it.
- Any dash, any praise word, any "This project"? Reword.
- Is every named model, service, and product linked once?
