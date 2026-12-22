---
name: usage-tier-list
description: Make tier lists of the apps and command line tools someone really uses, ranked from records already on their computer (macOS launch counts, screen time, shell history). Draws a stock-market style map (tile size is share of use, color is hot to cold), an overall S to C list, and a hot to cold list. Use when someone asks what they actually use most, for a tier list from their usage, logs or history, which tools they moved to or stopped using, or to group their tools by category. If they dictate the placements themselves, use tier-list instead. 내 사용 기록·로그로 티어 리스트 만들기, 진짜 많이 쓰는 앱, 분야별 점유율 지도(주식 히트맵, 트리맵), 도구 애정도(핫, 웜, 쿨, 콜드), 갈아탄 도구를 보여줄 때 사용한다.
license: MIT
---

# Usage tier list

The records decide the ranking, not you and not what the person remembers. Your job is to collect, fill the gaps in names and categories, keep private things out, and explain what the numbers can't show.

Paths are relative to this folder. Call it `SKILL_ROOT` and use its real path. It needs Python 3 and the `tier-list` skill from the same repository, which draws the images.

## 1. Collect

```bash
python3 "$SKILL_ROOT/scripts/usage.py" collect -o usage.json
```

| Source | Gives |
|---|---|
| macOS app records | Launch count, last use, install date |
| Screen time database | Hours in front, only if the terminal already has Full Disk Access |
| zsh, bash, fish and Atuin history | How often each program was run, by day |

On Linux it reads shell history only. Windows is not supported.

**Privacy.** Shell history can hold passwords. The script counts program names and drops everything else, so use the script and don't open history files yourself. `usage.json` holds names, counts and dates. It stays on the computer. Drawing downloads missing logos, which tells those sites nothing more than a logo request. Don't upload the file, commit it or paste it elsewhere. Don't ask the person to grant Full Disk Access just for this.

**Keep the file.** macOS can clear an app's count when the app updates. Collect again into the same file and the old counts are kept, and deleted apps show up under Cold.

**Another computer.** Copy the skill folder there, run `collect -o -`, and save the output here as a second file. Give both files to the next commands. This matters: a tool can look abandoned when the person only moved it to their other machine.

## 2. Check and clean

```bash
python3 "$SKILL_ROOT/scripts/usage.py" show usage.json
```

Edit `usage.json` where needed. These fields survive the next collect:

- `"category"`: `collect` lists tools without one. Use `terminal`, `agent`, `code`, `browser`, `notes`, `planning`, `chat`, `design`, `media` or `utility`. Look the tool up if you don't know it. Leave it empty if you can't tell.
- `"hidden": true`: helpers, updaters, internal scripts and anything that isn't a tool someone would recognize.
- `"icon"`: an image file or an official `https` logo, when the automatic one is missing or wrong. A person's photo is not a logo.

Finance and health apps are left out automatically. Hide other sensitive ones too: dating, job hunting, VPNs, an employer's internal tools.

## 3. Draw

```bash
python3 "$SKILL_ROOT/scripts/usage.py" make usage.json -o out
```

| View | Rows | Good for |
|---|---|---|
| `map` | Like a stock market map: categories as sectors, tile size is share of use, color is hot to cold | The one to post. Shows winners per field and what was dropped |
| `overall` | S, A, B, C by use | "What do I really use?" |
| `heat` | Hot, Warm, Cool, Cold | "What am I obsessed with, and what is on a break?" |

All three are drawn unless you pass `--views map`. A fourth, `category`, puts each category in a row. Other options: `--exclude "Name,Name"`, `--handle @name`, `--lang ko`. Images are in English unless the person asks for Korean, even when you talk in Korean. Each view gets a PNG, an editable page and a JSON spec. In a sandbox that blocks browsers, the PNG step ends with code 3; run the same command outside it, with approval if your tool asks.

How it ranks, in case they ask: launches are counted per day since the app arrived, commands lose half their weight every 30 days, and tools unused lately drop. Apps and commands are ranked separately, then each tool keeps its better place. Rows are sized by rank, so S means "most used by this person", not "best". Hot is the most used tools that aren't fading, Warm the rest still in use, Cool the ones used less lately, Cold the ones dropped or deleted. On the map, size is use per day while the tool was in use, so a dropped favorite keeps its size. Launches, screen hours and command runs are different units, so each is scaled to its own top tool: compare tiles roughly, not to the decimal.

## 4. Look, then hand over

Open every PNG. Check the logos, and read the names once more for anything private.

Then tell the person, briefly:

- the most interesting thing the records show, with its numbers, such as a tool replaced by another
- which computers and dates are covered
- what the records can't see. Always-on menu bar apps are undercounted, a reinstall or update can reset an app, and programs started by agents or scripts may be missing or, for apps, counted as their own
- that the images show which apps they use, so they should look before posting. Never post for them

If a placement surprises them, trust them over the records: fix `usage.json` or the spec, or drag it on the page. Say so if they then share it as based on usage.
