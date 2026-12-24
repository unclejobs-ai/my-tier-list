# My tier list

[English](README.md) · **한국어**

[![License: MIT](https://img.shields.io/badge/license-MIT-0a0a09)](LICENSE) [![Live demo](https://img.shields.io/badge/demo-open-ff7f78)](https://unclejobs-ai.github.io/my-tier-list/)

무엇이든 순위를 매기고 이미지로 공유하세요. 웹 페이지에서 직접 만들어도 되고, 내가 진짜 쓰는 도구의 순위를 코딩 에이전트에게 맡겨도 돼요.

<a href="https://unclejobs-ai.github.io/my-tier-list/docs/assets/market.mp4">
<picture>
<source media="(prefers-reduced-motion: reduce)" srcset="docs/assets/market.jpg">
<img src="docs/assets/market.webp" alt="앱 타일이 쌓여 한 사람이 쓰는 도구의 지도가 되고, 빨강부터 파랑까지 색이 켜지는 영상">
</picture>
</a>

**[▶ 소리와 함께 보기 (22초)](https://unclejobs-ai.github.io/my-tier-list/docs/assets/market.mp4)** · **[데모 열기](https://unclejobs-ai.github.io/my-tier-list/)**

## 만드는 방법 세 가지

![웹 페이지에서 직접 끌어다 놓거나 에이전트에게 순위를 말하면 티어 리스트 이미지가 나와요. 사용 기록에 맡기면 도구 시장 지도가 나와요.](docs/assets/ways.ko.png)

| | 방법 | 필요한 것 |
|---|---|---|
| 1 | [직접 끌어다 놓기](#1-직접-끌어다-놓기) | 브라우저 |
| 2 | [에이전트에게 말하기](#2-에이전트에게-말하기) | 코딩 에이전트와 스킬 |
| 3 | [사용 기록에 맡기기](#3-사용-기록에-맡기기) | 2번과 같고, 맥이나 리눅스 |

2번과 3번은 스킬을 한 번 설치해야 해요.

```bash
npx skills add unclejobs-ai/my-tier-list
```

모든 프로젝트에서 쓰려면 `--global`을 붙이세요. Claude Code, Codex, Pi처럼 Agent Skills를 읽는 에이전트에서 쓸 수 있어요. Python 3이 필요하고, 이미지를 그리려면 Chrome이나 Edge 같은 Chromium 브라우저도 있어야 해요.

## 1. 직접 끌어다 놓기

[페이지를 열거나](https://unclejobs-ai.github.io/my-tier-list/), [`index.html`](index.html)을 내려받아 여세요. 앱 전체가 파일 하나라서 가입도 설치도 필요 없어요. 화면은 영어예요.

![오픈소스 도구 예시 리스트가 열린 편집 화면](docs/assets/editor.png)

| 하고 싶은 일 | 방법 |
|---|---|
| 순위 매기기 | 항목을 등급으로 끌어다 놓아요. 휴대폰이나 키보드에서는 항목을 고른 뒤 등급을 선택해요 |
| 항목 추가 | 이름을 입력하거나, 이미지를 끌어다 놓거나 붙여넣거나, 아이콘 100여 개에서 골라요 |
| 등급 바꾸기 | 이름, 설명, 색, 순서를 고쳐요 |
| 다른 리스트 만들기 | **Lists**에서 빈 리스트나 준비된 묶음으로 시작해요 |
| 공유하기 | PNG로 저장하거나 복사해요 |
| 백업하기 | JSON으로 저장했다가 다시 가져와요 |

리스트는 브라우저에만 저장되고 어디에도 올라가지 않아요. **사이트 데이터를 지우면 함께 사라지니** 남길 리스트는 JSON으로 저장하세요. 모두 합쳐 약 1MB까지 들어가고, 공간이 부족해지기 전에 앱이 알려줘요.

## 2. 에이전트에게 말하기

> 내가 쓰는 터미널 도구로 티어 리스트 만들어줘. lazygit이랑 zoxide는 S, yazi는 A.

공유할 PNG와 계속 고칠 수 있는 페이지를 받아요. 아이콘은 에이전트가 찾아요. 순위를 말하지 않은 항목은 추측하지 않고 Unranked 칸에 남겨요.

![스킬로 만든, 등급 이름을 직접 정한 티어 리스트](docs/assets/skill.png)

## 3. 사용 기록에 맡기기

> 내가 실제로 쓰는 걸로 티어 리스트 만들어줘.

앱을 몇 번 열었고 어떤 명령을 실행했는지는 이미 컴퓨터에 남아 있어요. 에이전트가 그 횟수를 세어 이미지 세 장을 그려요. 이미지는 영어가 기본이고, 한국어로 해달라고 하면 바꿔줘요.

![분야별로 묶고 Hot 빨강부터 Cold 파랑까지 칠한 도구 지도](docs/assets/usage.png)

*지어낸 데이터로 만든 예시예요.*

**지도 읽는 법:** 칸이 클수록 많이 쓴 도구예요. 색은 지금 그 도구를 얼마나 쓰는지 보여줘요.

| 색 | | 뜻 |
|---|---|---|
| 🟥 Hot | 푹 빠짐 | 제일 많이 쓰고, 줄지 않았어요 |
| 🟧 Warm | 여전히 좋음 | 계속 쓰고 있어요 |
| 🟩 Cool | 멀어지는 중 | 요즘 덜 써요 |
| 🟦 Cold | 잠시 쉬는 중 | 안 쓰거나 지웠어요 |

나머지 두 장은 S부터 C까지의 전체 순위와, Hot부터 Cold까지의 애정도 순위예요.

### 내 기록은 이렇게 다뤄요

![앱 기록과 터미널 기록을 내 컴퓨터 안에서 읽어요. 프로그램 이름, 횟수, 날짜만 남기고 입력한 명령 내용은 남기지 않아요. 이미지 세 장을 그리면 직접 확인한 뒤 공유해요.](docs/assets/usage-flow.ko.png)

- **기록을 어디에도 올리지 않아요.** 스크립트는 없는 로고를 내려받을 때만 인터넷에 연결해요.
- **금융과 건강 앱은 이미지에서 자동으로 빠져요.**
- **올리기 전에 꼭 확인하세요.** 이미지에는 어떤 앱을 쓰는지가 드러나요. 숨기고 싶은 앱은 에이전트에게 빼달라고 하세요.
- **리눅스에서는 터미널 도구만 나와요.** 앱 기록은 맥에서만 읽을 수 있어요.

## 내 것으로 바꾸기

```mermaid
flowchart LR
  L["lists.json<br>시작 리스트"] --> B["build.py"]
  T["template.html<br>앱"] --> B
  I["icons/<br>내장 아이콘"] --> B
  B --> P["index.html<br>웹 페이지"]
  T --> S["tier-list 스킬"]
  I --> S
  S --> O["내 페이지와 PNG"]
  U["usage-tier-list 스킬"] --> S
```

1. 시작 리스트는 [`lists.json`](lists.json)에서, 앱은 [`template.html`](skills/tier-list/assets/template.html)에서 고치세요.
2. 아이콘을 추가하려면 정사각형 WebP 이미지를 [`skills/tier-list/assets/icons/`](skills/tier-list/assets/icons/)에 넣고 [`icons.json`](skills/tier-list/assets/icons.json)에 이름을 적으세요.
3. `python3 build.py`를 실행하세요. 패키지는 필요 없어요.

`index.html`은 직접 고치지 마세요. 빌드할 때마다 덮어써요.

이 페이지는 [Pi Roam](https://pi.dev/roam)의 HTML 위젯으로도 쓸 수 있어요. 위젯을 연 사람들이 같은 리스트를 실시간으로 함께 고쳐요.

## 기여하기

버그 제보와 풀 리퀘스트를 환영해요. 커밋하기 전에 실행하세요.

```bash
python3 build.py
python3 -m unittest discover tests
```

## 라이선스

코드는 [MIT](LICENSE)예요. 제품 이름과 아이콘은 각 소유자의 것이에요. 자세한 내용은 [NOTICE.md](NOTICE.md)를 보세요.
