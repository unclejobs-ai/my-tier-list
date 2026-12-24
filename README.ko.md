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

![1. 웹 페이지에서 직접 끌어다 놓기. 2. 에이전트에게 순위 말하기. 둘 다 티어 리스트가 나와요. 3. 사용 기록에 맡기기. 도구 시장 지도가 나와요.](docs/assets/ways.ko.png)

## 1. 직접 끌어다 놓기

**[페이지를 열고](https://unclejobs-ai.github.io/my-tier-list/)** 바로 끌어다 놓으세요. 가입도 설치도 필요 없어요. 화면은 영어예요.

![도구를 S, A, B에 놓고 나머지는 Unranked 칸에 둔 편집 화면](docs/assets/editor.png)

- **추가:** 이름이나 내 이미지를 넣고, 내장 아이콘 100여 개에서도 골라요.
- **편집:** 등급의 이름, 색, 순서를 바꿔요.
- **공유:** PNG로 저장해요.

**리스트는 브라우저에만 저장돼요.** 사이트 데이터를 지우면 사라지니, 남길 리스트는 JSON으로도 저장하세요.

## 2. 에이전트에게 말하기

스킬을 한 번 설치하세요.

```bash
npx skills add unclejobs-ai/my-tier-list
```

그다음 Claude Code, Codex, Pi처럼 Agent Skills를 읽는 에이전트에게 부탁하세요.

```text
내 터미널 도구로 티어 리스트 만들어줘.
이미지는 영어로.
S: lazygit, zoxide
A: yazi, fzf, bat
B: tmux, starship
```

이런 이미지와, 계속 고칠 수 있는 페이지를 받아요.

![부탁한 대로 lazygit과 zoxide는 S, yazi와 fzf와 bat은 A, tmux와 starship은 B에 놓인 티어 리스트](docs/assets/skill.png)

아이콘은 에이전트가 찾아요. 순위를 말하지 않은 항목은 추측하지 않고 Unranked 칸에 남겨요.

<details>
<summary>스킬에 필요한 것</summary>

- Python 3
- 이미지를 그릴 Chrome, Edge 같은 Chromium 브라우저
- 모든 프로젝트에서 쓰려면 설치 명령 끝에 `--global`

</details>

## 3. 사용 기록에 맡기기

같은 스킬을 설치한 상태에서 부탁하세요.

```text
내가 실제로 쓰는 걸로 티어 리스트 만들어줘.
```

에이전트가 앱을 연 횟수와 명령을 실행한 횟수를 세어 지도를 그려요. 한국어 이미지도 부탁할 수 있어요.

![분야별로 묶고 Hot 빨강부터 Cold 파랑까지 칠한 도구 지도](docs/assets/usage.png)

*지어낸 데이터로 만든 예시예요.*

### 지도 읽는 법

![칸이 클수록 많이 쓴 도구예요. 빨강 Hot은 지금 제일 많이 쓰는 것, 주황 Warm은 계속 쓰는 것, 청록 Cool은 요즘 덜 쓰는 것, 파랑 Cold는 이제 안 쓰는 것이에요.](docs/assets/read-map.ko.png)

순위 이미지도 두 장 받아요. 하나는 S부터 C까지의 전체 순위, 하나는 Hot부터 Cold까지의 애정도 순위예요.

### 기록은 내 컴퓨터에 남아요

![앱 기록과 터미널 기록을 내 컴퓨터 안에서 읽어요. 프로그램 이름, 횟수, 날짜만 남기고 입력한 명령 내용은 남기지 않아요. 이미지 세 장을 그리면 직접 확인한 뒤 공유해요.](docs/assets/usage-flow.ko.png)

- **기록을 어디에도 올리지 않아요.** 스크립트는 없는 로고를 내려받을 때만 인터넷에 연결해요.
- **금융과 건강 앱은 빼고 그려요.**
- **올리기 전에 확인하세요.** 이미지에는 어떤 앱을 쓰는지 드러나요. 숨기고 싶은 앱은 에이전트에게 빼달라고 하세요.

앱 기록은 맥에서만 읽을 수 있어요. 리눅스에서는 터미널 도구만 나와요.

## 내 것으로 바꾸기

```mermaid
flowchart LR
  A["lists.json<br>template.html<br>icons/"] --> B["build.py"] --> C["index.html"]
```

1. 시작 리스트는 [`lists.json`](lists.json)에서, 앱은 [`template.html`](skills/tier-list/assets/template.html)에서 고치세요.
2. `python3 build.py`를 실행하세요. 패키지는 필요 없어요.

`index.html`은 직접 고치지 마세요. 빌드할 때마다 덮어써요.

**아이콘을 추가하려면** 정사각형 WebP 이미지를 [`icons/`](skills/tier-list/assets/icons/)에 넣고 [`icons.json`](skills/tier-list/assets/icons.json)에 이름을 적으세요.

이 페이지는 [Pi Roam](https://pi.dev/roam)의 HTML 위젯으로도 쓸 수 있어요. 위젯을 연 사람들이 같은 리스트를 실시간으로 함께 고쳐요.

## 기여하기

버그 제보와 풀 리퀘스트를 환영해요. 커밋하기 전에 실행하세요.

```bash
python3 build.py
python3 -m unittest discover tests
```

## 라이선스

코드는 [MIT](LICENSE)예요. 제품 이름과 아이콘은 각 소유자의 것이에요. 자세한 내용은 [NOTICE.md](NOTICE.md)를 보세요.
