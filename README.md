# My tier list

**English** · [한국어](README.ko.md)

[![License: MIT](https://img.shields.io/badge/license-MIT-0a0a09)](LICENSE) [![Live demo](https://img.shields.io/badge/demo-open-ff7f78)](https://unclejobs-ai.github.io/my-tier-list/)

Rank anything and share it as an image. Do it by hand on a web page, or let your coding agent rank the tools you really use.

<a href="https://unclejobs-ai.github.io/my-tier-list/docs/assets/market.mp4">
<picture>
<source media="(prefers-reduced-motion: reduce)" srcset="docs/assets/market.jpg">
<img src="docs/assets/market.webp" alt="App tiles build up into a map of the tools one person uses, then light up from hot red to cold blue">
</picture>
</a>

**[▶ Watch with sound (22 seconds)](https://unclejobs-ai.github.io/my-tier-list/docs/assets/market.mp4)** · **[Open the live demo](https://unclejobs-ai.github.io/my-tier-list/)**

## Three ways to make one

![Three ways: drag items yourself on the web page, or tell your agent the ranks, and you get a tier list image. Let your usage records decide, and you get a tool market map.](docs/assets/ways.png)

| | Way | You need |
|---|---|---|
| 1 | [Drag it yourself](#1-drag-it-yourself) | A browser |
| 2 | [Tell your agent](#2-tell-your-agent) | A coding agent and the skills |
| 3 | [Let your records decide](#3-let-your-records-decide) | The same, on a Mac or Linux |

For 2 and 3, install the skills once:

```bash
npx skills add unclejobs-ai/my-tier-list
```

Add `--global` to use them in every project. They work in Claude Code, Codex, Pi and other agents that read Agent Skills. They need Python 3, and Chrome, Edge or another Chromium browser to draw the image.

## 1. Drag it yourself

[Open the page](https://unclejobs-ai.github.io/my-tier-list/), or download [`index.html`](index.html) and open that. The whole app is one file, with no account and nothing to install.

![The editor with the example list of open source tools](docs/assets/editor.png)

| To | Do this |
|---|---|
| Rank | Drag an item to a tier. On a phone or keyboard, select it and choose a tier |
| Add items | Type names, drop or paste images, or pick from more than 100 icons |
| Change tiers | Edit the labels, captions, colors and order |
| Start another list | Open **Lists**, then start blank or from a ready-made set |
| Share | Export a PNG, or copy it |
| Keep a backup | Export the list as JSON and import it later |

Your lists stay in your browser and nothing is uploaded. **Clearing site data deletes them**, so export the ones you want to keep. There is room for about 1 MB in total, and the app warns you before it runs out.

## 2. Tell your agent

> Make a tier list of the terminal tools I use. lazygit and zoxide are S, yazi is A.

You get a PNG to share and a page you can keep editing. The agent finds the icons. Anything you didn't rank goes to an Unranked tray instead of being guessed.

![A tier list with its own tier names, made by the skill](docs/assets/skill.png)

## 3. Let your records decide

> Make a tier list from what I actually use.

Your computer already knows how often you open each app and run each command. The agent counts that and draws three images.

![A treemap of tools grouped by category, colored from hot red to cold blue](docs/assets/usage.png)

*Example with invented data.*

**How to read the map:** a bigger tile means more use. The color shows where the tool stands now.

| Color | | Meaning |
|---|---|---|
| 🟥 Hot | Obsessed | Used most, and not fading |
| 🟧 Warm | Still love it | Still in use |
| 🟩 Cool | Drifting apart | Used less lately |
| 🟦 Cold | On a break | Dropped or deleted |

The other two images are an overall list from S to C, and a list from hot to cold.

### What happens to your records

![App records and shell history are read on your computer. Program names, counts and dates are kept. The commands you typed are not. Three images are drawn, and you check them before you share.](docs/assets/usage-flow.png)

- **Nothing is uploaded.** The scripts only go online to download missing logos.
- **Finance and health apps are left out** of the images automatically.
- **Look before you post.** The images show which apps you use. Ask the agent to hide any you'd rather keep private.
- **On Linux** you get command line tools only. App records need a Mac.

## Make it your own

```mermaid
flowchart LR
  L["lists.json<br>starting lists"] --> B["build.py"]
  T["template.html<br>the app"] --> B
  I["icons/<br>built-in icons"] --> B
  B --> P["index.html<br>the web page"]
  T --> S["tier-list skill"]
  I --> S
  S --> O["Your page and PNG"]
  U["usage-tier-list skill"] --> S
```

1. Edit [`lists.json`](lists.json) to change the starting lists, or [`template.html`](skills/tier-list/assets/template.html) to change the app.
2. To add an icon, put a square WebP image in [`skills/tier-list/assets/icons/`](skills/tier-list/assets/icons/) and add its name to [`icons.json`](skills/tier-list/assets/icons.json).
3. Run `python3 build.py`. It needs no packages.

Don't edit `index.html` itself. The build overwrites it.

The page also works as an HTML widget in [Pi Roam](https://pi.dev/roam), where everyone who has it open edits the same lists live.

## Contributing

Bug reports and pull requests are welcome. Before you commit, run:

```bash
python3 build.py
python3 -m unittest discover tests
```

## License

The code is [MIT](LICENSE). Product names and icons belong to their owners. See [NOTICE.md](NOTICE.md).
