---
name: tier-list
description: Make a tier list (S, A, B, C, D rows) on any topic and hand over a ready-to-share PNG plus an editable HTML page. Use when someone asks for a tier list, a tier ranking image, "rank these from S to F", or to update a tier list made earlier. Finds icons for common developer tools, AI models, programming languages and installed Mac apps, and takes image files or web addresses for anything else. 티어 리스트, 티어표, 등급표 이미지를 만들거나 고칠 때 사용한다.
license: MIT
---

# Tier list

You write a small JSON file. The script turns it into one page and one image. Each run makes one list.

Paths below are relative to this folder. Call it `SKILL_ROOT` and use its real path. You need Python 3. The image also needs any Chromium browser on the machine; it runs hidden in a temporary profile and never touches the person's own tabs.

## 1. Decide whose ranking it is

Settle this before you place anything:

- **The person gave placements.** Use them exactly. Don't move an item because you disagree.
- **They want a ranking from facts** (usage, price, benchmarks). Get the facts first, choose cutoffs, apply them the same way to every item, and state the cutoffs in the list's `note`.
- **They want your opinion.** Rank it, and call it yours when you hand it over.
- **You have items but no basis for some of them.** Leave out `tier`. They go to the Unranked tray, where the person can drag them. Never invent the person's taste.

Ask one question only if the topic itself is unclear. Otherwise make a first version and say what you assumed.

## 2. Write the spec

```json
{
  "name": "Terminal tools",
  "handle": "@yourname",
  "note": "Ranked by how often I use them.",
  "items": [
    {"name": "lazygit", "tier": "S", "note": "Stage single lines without leaving the terminal"},
    {"name": "Ghostty", "tier": "A", "icon": "/Applications/Ghostty.app"},
    {"name": "Our CLI", "tier": "B", "icon": "logo.png"},
    {"name": "fzf"}
  ]
}
```

| Field | Meaning |
|---|---|
| `name` | Topic. The heading reads "My tier list: Terminal tools". A Korean topic reads "터미널 도구 티어 리스트" |
| `title` | Optional. Replaces the whole heading, for example "Best ramen in Seoul" |
| `handle` | Optional. Shown at the top right |
| `note` | Optional. Shown under the list on the page, not in the image |
| `tiers` | Optional. Leave it out for S, A, B, C, D and F |
| `items` | Order inside a tier is the order in the file, best first |

An item needs only `name`. Its `note` is the reason for the placement. It shows when someone selects the item, and in the image if the top tier holds one or two items. Keep it to one short sentence.

For your own tiers, write names from best to worst: `"tiers": ["Buy", "Wait", "Skip"]`. Use objects to set more: `{"label": "Buy", "caption": "Worth it today", "color": "#9be5b0"}`. Tiers with no items are left out of the image.

Make the image in English unless the person asks for another language or gives the title, topic or tiers in it. Then use that language for everything in it. Korean topics get Korean captions by default. For other languages, set `title` and `tiers` yourself so the image isn't half English. The buttons on the page are always in English.

## 3. Find icons

Leave `icon` out first. A name that matches a built-in icon gets it automatically. `python3 "$SKILL_ROOT/scripts/tier_list.py" --icons git` searches them.

For the rest, set `icon` to one of these:

- a Mac app: `/Applications/Name.app`
- an image file, relative to the spec
- an `https` address of an official logo. A project's site icon or its GitHub organization picture (`https://github.com/ORG.png?size=200`) usually works. Check that the picture is a logo; personal accounts show a face
- another built-in icon's name
- `"none"` for a plain letter tile

A letter tile is better than a wrong logo.

## 4. Build

```bash
python3 "$SKILL_ROOT/scripts/tier_list.py" terminal-tools.json
```

This writes `terminal-tools.html` and `terminal-tools.png` next to the spec. Use `-o path/name.html` to put them elsewhere.

| Exit code | Meaning |
|---|---|
| 0 | Both files are ready |
| 1 or 2 | Fix the problems it lists and run it again |
| 3 | The page is ready, but no browser could draw the image. Say so. The person can open the page and choose Export, then Download PNG |

Some agents run commands in a sandbox that stops browsers from starting. If you get code 3 while a browser is installed, run the same command outside the sandbox, with the person's approval if your tool asks for it.

Lines that start with `note:` are icons that fell back to a letter. Fix those that matter.

## 5. Look, then hand over

Open the PNG and look at it. Check that every logo is the right one, no name is cut off, and the placements match the spec. If you can't view images, say that you didn't check it by eye.

Give the person both paths, say whose ranking it is, and name anything left in Unranked.

## Change a list later

Edit the spec and run the script again. Keep the spec next to the output for this.

Changes the person makes on the page stay in their browser and are not in your spec. If they edited it, ask them for the file from Export, then List as JSON. The script accepts that file as a spec.
