# My tier list

**English** · [한국어](README.ko.md)

[![License: MIT](https://img.shields.io/badge/license-MIT-0a0a09)](LICENSE) [![Live demo](https://img.shields.io/badge/demo-open-ff7f78)](https://unclejobs-ai.github.io/my-tier-list/)

![A tier list board with one app icon being dragged up to the S row](docs/assets/hero.png)

Make a tier list of anything, then export it as an image. The whole app is one HTML file. There is no account, no server and nothing to install.

Two ways to use it: rank by hand on the page, or ask your coding agent for a list and get the image back.

**[Open the live demo](https://unclejobs-ai.github.io/my-tier-list/)**, or download [`index.html`](index.html) and open it in your browser.

## Ask your agent

Install the skill:

```bash
npx skills add unclejobs-ai/my-tier-list --skill tier-list
```

Add `--global` to use it in every project. Then ask:

> Make a tier list of the terminal tools I use. lazygit and zoxide are S, yazi is A.

You get a PNG to share and an HTML page you can keep editing. The agent finds icons for common tools, Mac apps and logos on the web. Items you gave no rank stay in an Unranked tray instead of being guessed.

![A tier list with its own tiers, made by the skill](docs/assets/skill.png)

It works in Claude Code, Codex, Pi and other agents that read Agent Skills. It needs Python 3, and a Chromium browser such as Chrome or Edge to draw the PNG.

## What you can do on the page

- **Rank:** drag items between tiers, or to an exact spot inside one. On a phone or with a keyboard, select an item and then choose a tier.
- **Add items:** type several names at once, drop or paste images, or pick from more than 100 built-in icons.
- **Change the tiers:** edit the labels, captions and colors. Add, remove or reorder them.
- **Keep several lists:** open the **Lists** menu to switch, or to start blank or from AI models, Coding agents or Programming languages.
- **Export:** download or copy a 2x PNG with your title and handle, or save a list as JSON and import it later.
- **Undo:** every edit can be undone and redone until you reload the page.

![The editor with the example list of open source tools](docs/assets/editor.png)

## Where your lists are saved

Lists stay in your browser's local storage. Nothing is uploaded. Clearing site data deletes them, so export a list as JSON if you want to keep it.

Uploaded images are shrunk to 128 px before they are saved. All lists together can take about 1 MB, and the app tells you before it runs out of room.

## Make it your own

Edit the starting lists in [`lists.json`](lists.json), then build:

```bash
python3 build.py
```

You need Python 3 and no packages. To add an icon, put a square WebP image in `skills/tier-list/assets/icons/` and add its file name and label to `icons.json` next to it.

| File | What it is |
|---|---|
| `lists.json` | Starting lists |
| `build.py` | Puts everything together into `index.html` |
| `skills/tier-list/SKILL.md` | Instructions for the agent |
| `skills/tier-list/scripts/tier_list.py` | Makes a page and an image from a JSON file |
| `skills/tier-list/assets/template.html` | The app: markup, styles and script |
| `skills/tier-list/assets/icons/` | Built-in icons |

Edit `template.html`, not `index.html`. The build overwrites `index.html`.

## Use it in Pi Roam

The same file also works as an HTML widget in [Pi Roam](https://pi.dev/roam). There, lists are saved in the widget and shared live with everyone who has it open. The widget frame blocks downloads, so the app shows the finished image instead.

## Contributing

Bug reports and pull requests are welcome. Before you commit, run `python3 build.py` and `python3 -m unittest discover tests`. The check on GitHub fails if `index.html` is out of date.

## License

The code is [MIT](LICENSE). Product names and icons belong to their owners and are not covered by that license. See [NOTICE.md](NOTICE.md).
