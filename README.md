# My tier list

**English** · [한국어](README.ko.md)

[![License: MIT](https://img.shields.io/badge/license-MIT-0a0a09)](LICENSE) [![Live demo](https://img.shields.io/badge/demo-open-ff7f78)](https://unclejobs-ai.github.io/my-tier-list/)

![A tier list board with one app icon being dragged up to the S row](docs/assets/hero.png)

Make a tier list of anything, then export it as an image. The whole app is one HTML file. There is no account, no server and nothing to install.

**[Open the live demo](https://unclejobs-ai.github.io/my-tier-list/)**, or download [`index.html`](index.html) and open it in your browser.

## What you can do

- **Rank:** drag items between tiers, or to an exact spot inside one. On a phone or with a keyboard, select an item and then choose a tier.
- **Add items:** type several names at once, drop or paste images, or pick from more than 100 built-in icons.
- **Change the tiers:** edit the labels, captions and colors. Add, remove or reorder them.
- **Keep several lists:** start blank or from AI models, Coding agents or Programming languages.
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

You need Python 3 and no packages. To add an icon, put a square WebP image in `icons/` and add its file name and label to `icons` in `lists.json`.

| File | What it is |
|---|---|
| `template.html` | The app: markup, styles and script |
| `lists.json` | Starting lists and icon names |
| `icons/` | Built-in icons |
| `build.py` | Puts them together into `index.html` |

Edit `template.html`, not `index.html`. The build overwrites `index.html`.

## Use it in Pi Roam

The same file also works as an HTML widget in [Pi Roam](https://pi.dev/roam). There, lists are saved in the widget and shared live with everyone who has it open. The widget frame blocks downloads, so the app shows the finished image instead.

## Contributing

Bug reports and pull requests are welcome. Run `python3 build.py` before you commit. The check on GitHub fails if `index.html` is out of date.

## License

The code is [MIT](LICENSE). Product names and icons belong to their owners and are not covered by that license. See [NOTICE.md](NOTICE.md).
