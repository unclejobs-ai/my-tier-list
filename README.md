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

![1. Drag it yourself on the web page. 2. Tell your agent the ranks. Both give you a tier list. 3. Use your records, and you get a tool market map.](docs/assets/ways.png)

## 1. Drag it yourself

**[Open the page](https://unclejobs-ai.github.io/my-tier-list/)** and start dragging. No account, nothing to install.

![The editor, with tools ranked S, A and B and a tray of unranked ones](docs/assets/editor.png)

- **Add** names, your own images, or any of 100+ built-in icons.
- **Edit** the tier names, colors and order.
- **Export** a PNG to share.

> [!IMPORTANT]
> Lists are saved only in your browser. Clearing site data deletes them, so export a JSON copy of any list you want to keep.

## 2. Tell your agent

Install the skills once:

```bash
npx skills add unclejobs-ai/my-tier-list
```

Then ask Claude Code, Codex, Pi or another agent that reads Agent Skills:

```text
Make a tier list of my terminal tools.
S: lazygit, zoxide
A: yazi, fzf, bat
B: tmux, starship
```

You get this image, and a page where you can keep editing it.

![Terminal tools ranked as asked: lazygit and zoxide in S, yazi, fzf and bat in A, tmux and starship in B](docs/assets/skill.png)

The agent finds the icons. It leaves anything you didn't rank in an Unranked tray and doesn't guess.

<details>
<summary>What the skills need</summary>

- Python 3
- Chrome, Edge or another Chromium browser, to draw the image
- `--global` at the end of the install command, if you want them in every project

</details>

## 3. Use your records

With the same skills installed, ask:

```text
Rank the tools I actually use.
```

The agent counts how often you open each app and run each command, then draws a map.

![A treemap of tools grouped by category, colored from hot red to cold blue](docs/assets/usage.png)

*Example with invented data.*

### How to read the map

![A bigger tile means more use. Red, hot: used most right now. Orange, warm: still in use. Teal, cool: used less lately. Blue, cold: not used anymore.](docs/assets/read-map.png)

You also get two ranked lists: overall from S to C, and hot to cold.

### Your records stay with you

![App records and shell history are read on your computer. Program names, counts and dates are kept. The commands you typed are not. Three images are drawn. You check them, then you share.](docs/assets/usage-flow.png)

- **Your records aren't uploaded.** The scripts go online only to download missing logos.
- **Finance and health apps are left out** of the images.
- **Check before you post.** The images show which apps you use. Ask the agent to hide any you want to keep private.

App records need a Mac. On Linux, you get command line tools only.

## Make it your own

```mermaid
flowchart LR
  A["lists.json<br>template.html<br>icons/"] --> B["build.py"] --> C["index.html"]
```

1. Change the starting lists in [`lists.json`](lists.json), or the app in [`template.html`](skills/tier-list/assets/template.html).
2. Run `python3 build.py`. It needs no packages.

Don't edit `index.html`. The build overwrites it.

**To add an icon,** put a square WebP image in [`icons/`](skills/tier-list/assets/icons/) and add its name to [`icons.json`](skills/tier-list/assets/icons.json).

The page also works as an HTML widget in [Pi Roam](https://pi.dev/roam), where everyone who has it open edits the same lists live.

## Contributing

Bug reports and pull requests are welcome. Before you commit, run:

```bash
python3 build.py
python3 -m unittest discover tests
```

## License

The code is [MIT](LICENSE). Product names and icons belong to their owners. See [NOTICE.md](NOTICE.md).
