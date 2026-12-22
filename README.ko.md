# My tier list

[English](README.md) · **한국어**

[![License: MIT](https://img.shields.io/badge/license-MIT-0a0a09)](LICENSE) [![Live demo](https://img.shields.io/badge/demo-open-ff7f78)](https://unclejobs-ai.github.io/my-tier-list/)

![앱 아이콘 하나를 S 줄로 끌어 올리는 티어 리스트 보드](docs/assets/hero.png)

무엇이든 티어 리스트로 만들고 이미지로 저장하세요. 앱 전체가 HTML 파일 하나예요. 가입도, 서버도, 설치도 필요 없어요.

쓰는 방법은 두 가지예요. 페이지에서 직접 순위를 매기거나, 코딩 에이전트에게 부탁해서 이미지를 받으세요.

**[데모 열기](https://unclejobs-ai.github.io/my-tier-list/)**, 또는 [`index.html`](index.html)을 내려받아 브라우저로 여세요. 앱 화면은 영어예요.

## 에이전트에게 부탁하기

스킬을 설치하세요.

```bash
npx skills add unclejobs-ai/my-tier-list
```

모든 프로젝트에서 쓰려면 `--global`을 붙이세요. 스킬 두 개가 깔려요. 하나는 직접 정한 순위용, 하나는 내 사용 기록으로 매기는 순위용이에요.

### 내가 정한 순위

> 내가 쓰는 터미널 도구로 티어 리스트 만들어줘. lazygit이랑 zoxide는 S, yazi는 A.

공유할 PNG와 계속 고칠 수 있는 HTML 페이지를 받아요. 자주 쓰는 도구, 맥 앱, 웹에 있는 로고의 아이콘은 에이전트가 찾아요. 순위를 말하지 않은 항목은 추측하지 않고 Unranked 칸에 남겨요.

![스킬로 만든, 등급 이름을 직접 정한 티어 리스트](docs/assets/skill.png)

### 진짜 많이 쓴 순위

> 내가 실제로 쓰는 걸로 티어 리스트 만들어줘.

에이전트가 컴퓨터에 이미 남아 있는 기록을 읽어요. 맥 앱을 몇 번 열었는지, 터미널에서 어떤 프로그램을 실행했는지를 보고 이미지 세 장을 그려요. 이미지는 영어가 기본이고, 한국어로 해달라고 하면 바꿔줘요.

| 이미지 | 보여주는 것 |
|---|---|
| 전체 | 제일 많이 쓰는 도구, S부터 C까지 |
| 시장 지도 | 주식 시장 지도처럼 그려요. 분야가 섹터, 칸 크기가 사용 점유율, 색이 애정도예요 |
| 애정도 | 푹 빠진 것(Hot), 여전히 좋은 것(Warm), 멀어지는 것(Cool), 쉬는 중인 것(Cold) |

![분야별로 묶고 Hot 빨강부터 Cold 파랑까지 칠한 도구 트리맵](docs/assets/usage.png)

*지어낸 데이터로 만든 예시예요.*

기록은 내 컴퓨터에서만 읽고, 스크립트가 어디에도 올리지 않아요. 맥에 없는 로고는 GitHub나 제작사 사이트에서 내려받아요. 프로그램 이름, 횟수, 날짜만 남기고 입력한 명령은 저장하지 않아요. 금융과 건강 앱은 자동으로 빠져요. 이미지에는 어떤 앱을 쓰는지가 드러나니 올리기 전에 꼭 확인하세요. 앱 기록은 맥에서만 읽을 수 있고, 리눅스에서는 터미널 도구만 나와요.

### 필요한 것

Claude Code, Codex, Pi처럼 Agent Skills를 읽는 에이전트에서 쓸 수 있어요. Python 3이 필요하고, PNG를 그리려면 Chrome이나 Edge 같은 Chromium 브라우저가 있어야 해요.

## 페이지에서 할 수 있는 일

- **순위 매기기:** 항목을 다른 등급으로, 또는 같은 등급 안의 원하는 자리로 끌어다 놓아요. 휴대폰이나 키보드에서는 항목을 고른 뒤 등급을 선택해요.
- **항목 추가:** 이름을 여러 개 한 번에 입력하거나, 이미지를 끌어다 놓거나 붙여넣거나, 내장 아이콘 100여 개에서 골라요.
- **등급 바꾸기:** 이름, 설명, 색을 고치고 추가, 삭제, 순서 변경도 할 수 있어요.
- **여러 리스트:** **Lists** 메뉴에서 리스트를 바꾸거나, 빈 리스트 또는 AI models, Coding agents, Programming languages에서 새로 시작해요.
- **내보내기:** 제목과 핸들이 들어간 2배 해상도 PNG를 저장하거나 복사해요. JSON으로 저장했다가 다시 가져올 수도 있어요.
- **실행 취소:** 페이지를 새로 고치기 전까지 모든 편집을 되돌리고 다시 실행할 수 있어요.

![오픈소스 도구 예시 리스트가 열린 편집 화면](docs/assets/editor.png)

## 리스트가 저장되는 곳

리스트는 브라우저의 로컬 저장소에만 남고 어디에도 업로드되지 않아요. 사이트 데이터를 지우면 함께 사라지니, 남기고 싶은 리스트는 JSON으로 내보내세요.

올린 이미지는 128px로 줄여서 저장해요. 모든 리스트를 합쳐 약 1MB까지 저장할 수 있고, 공간이 부족해지기 전에 앱이 알려줘요.

## 내 것으로 바꾸기

[`lists.json`](lists.json)에서 시작 리스트를 고친 뒤 빌드하세요.

```bash
python3 build.py
```

Python 3만 있으면 되고 패키지는 필요 없어요. 아이콘을 추가하려면 정사각형 WebP 이미지를 `skills/tier-list/assets/icons/`에 넣고, 파일 이름과 표시할 이름을 바로 옆 `icons.json`에 적으세요.

| 파일 | 내용 |
|---|---|
| `lists.json` | 시작 리스트 |
| `build.py` | 모두 합쳐 `index.html`을 만들어요 |
| `skills/tier-list/SKILL.md` | 에이전트용 안내 |
| `skills/tier-list/scripts/tier_list.py` | JSON 파일로 페이지와 이미지를 만들어요 |
| `skills/usage-tier-list/` | 내 사용 기록으로 순위를 매기는 스킬 |
| `skills/tier-list/assets/template.html` | 앱의 구조, 스타일, 스크립트 |
| `skills/tier-list/assets/icons/` | 내장 아이콘 |

`index.html`은 빌드할 때마다 덮어써요. 앱을 고치려면 `template.html`을 수정하세요.

## Pi Roam에서 쓰기

같은 파일을 [Pi Roam](https://pi.dev/roam)의 HTML 위젯으로도 쓸 수 있어요. 이때 리스트는 위젯에 저장되고, 위젯을 연 사람들과 실시간으로 공유돼요. 위젯 안에서는 다운로드가 막혀 있어서 완성된 이미지를 화면에 띄워요.

## 기여하기

버그 제보와 풀 리퀘스트를 환영해요. 커밋하기 전에 `python3 build.py`와 `python3 -m unittest discover tests`를 실행하세요. `index.html`이 최신이 아니면 GitHub 검사가 실패해요.

## 라이선스

코드는 [MIT](LICENSE)예요. 제품 이름과 아이콘은 각 소유자의 것이며 이 라이선스에 포함되지 않아요. 자세한 내용은 [NOTICE.md](NOTICE.md)를 보세요.
