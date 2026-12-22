# My tier list

[English](README.md) · **한국어**

[![License: MIT](https://img.shields.io/badge/license-MIT-0a0a09)](LICENSE) [![Live demo](https://img.shields.io/badge/demo-open-ff7f78)](https://unclejobs-ai.github.io/my-tier-list/)

![앱 아이콘 하나를 S 줄로 끌어 올리는 티어 리스트 보드](docs/assets/hero.png)

무엇이든 티어 리스트로 만들고 이미지로 저장하세요. 앱 전체가 HTML 파일 하나예요. 가입도, 서버도, 설치도 필요 없어요.

**[데모 열기](https://unclejobs-ai.github.io/my-tier-list/)**, 또는 [`index.html`](index.html)을 내려받아 브라우저로 여세요. 앱 화면은 영어예요.

## 할 수 있는 일

- **순위 매기기:** 항목을 다른 등급으로, 또는 같은 등급 안의 원하는 자리로 끌어다 놓아요. 휴대폰이나 키보드에서는 항목을 고른 뒤 등급을 선택해요.
- **항목 추가:** 이름을 여러 개 한 번에 입력하거나, 이미지를 끌어다 놓거나 붙여넣거나, 내장 아이콘 100여 개에서 골라요.
- **등급 바꾸기:** 이름, 설명, 색을 고치고 추가, 삭제, 순서 변경도 할 수 있어요.
- **여러 리스트:** 빈 리스트나 AI models, Coding agents, Programming languages에서 시작해요.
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

Python 3만 있으면 되고 패키지는 필요 없어요. 아이콘을 추가하려면 정사각형 WebP 이미지를 `icons/`에 넣고, 파일 이름과 표시할 이름을 `lists.json`의 `icons`에 적으세요.

| 파일 | 내용 |
|---|---|
| `template.html` | 앱의 구조, 스타일, 스크립트 |
| `lists.json` | 시작 리스트와 아이콘 이름 |
| `icons/` | 내장 아이콘 |
| `build.py` | 위 파일을 합쳐 `index.html`을 만들어요 |

`index.html`은 빌드할 때마다 덮어쓰니 `template.html`을 고치세요.

## Pi Roam에서 쓰기

같은 파일을 [Pi Roam](https://pi.dev/roam)의 HTML 위젯으로도 쓸 수 있어요. 이때 리스트는 위젯에 저장되고, 위젯을 연 사람들과 실시간으로 공유돼요. 위젯 안에서는 다운로드가 막혀 있어서 완성된 이미지를 화면에 띄워요.

## 기여하기

버그 제보와 풀 리퀘스트를 환영해요. 커밋하기 전에 `python3 build.py`를 실행하세요. `index.html`이 최신이 아니면 GitHub 검사가 실패해요.

## 라이선스

코드는 [MIT](LICENSE)예요. 제품 이름과 아이콘은 각 소유자의 것이며 이 라이선스에 포함되지 않아요. 자세한 내용은 [NOTICE.md](NOTICE.md)를 보세요.
