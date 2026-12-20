# 히어하트 웹게임

히어하트 사이트에서 운영할 성인 웹게임 프로젝트입니다. 첫 게임은 **스피드 가위바위보**이고, 2027년 3월 출시를 목표로 합니다.
PD, 그래픽팀, 개발팀이 공유하는 저장소이며, 각 파일은 최신 버전만 올립니다(2026-12-20 기준).

> 성인 콘텐츠 기획 자료입니다. 저장소는 **비공개**로 유지하고, 외부 공유 전에는 PD 확인을 받아 주세요.

## 폴더 구성

| 폴더 | 내용 | 주로 보는 팀 |
| --- | --- | --- |
| `docs/` | 게임 기획서 v1.0, 2027 출시·제작 캘린더 v1.0, ComfyUI 팩 일괄 생성 가이드 (각각 PDF와 Markdown) | 전원 |
| `prototype/` | 스피드 가위바위보 HTML 프로토타입. `index.html` 더블클릭으로 실행 | 전원 · 개발팀 |
| `dialogue-db/` | 대사 DB. 시트별 CSV와 엑셀 파일 | PD · 개발팀 |
| `comfyui/` | 캐릭터 팩 영상 일괄 생성용 ComfyUI 워크플로우와 스크립트 | 그래픽팀 |

## 빠르게 시작하기

- **게임 이해하기:** `docs/01_스피드가위바위보_게임기획서_v1.0.pdf`의 '한눈에 보는 게임' 3쪽만 먼저 읽으세요.
- **직접 해 보기:** `prototype/index.html`을 브라우저로 엽니다. 캐릭터는 임시 실루엣이고, '테스트 도구'로 승패를 강제할 수 있습니다. 실제 팩 영상은 PC 크롬·엣지에서 '팩 폴더 불러오기'로 확인합니다.
- **팩 영상 만들기:** `docs/03_ComfyUI_팩일괄생성_가이드.pdf`를 따라 `comfyui/queue_pack.py`를 실행합니다.

```
python comfyui/queue_pack.py D:\packs\char001-office-01 --dry-run
```

## 원본 위치

PDF·CSV는 공유용 사본입니다. 수정은 아래 원본에서 하고, 확정되면 이 저장소의 사본을 갱신합니다.

| 자료 | 원본 (Claude) |
| --- | --- |
| 게임 기획서 | https://claude.ai/artifact/MrPAn13rUjfmDeXg6XYCt7 |
| 출시·제작 캘린더 | https://claude.ai/artifact/CrbdnwCku79epddWJXLBEy |
| 대사 DB | https://claude.ai/artifact/Q6MnPDSmwgkA6FRYYuuAJL |
| 프로토타입 | https://claude.ai/artifact/UC1qHYJEoeJSmoLK3e3ECd |
| ComfyUI 가이드 | https://claude.ai/artifact/Lv2BuT5KVfuMYpazfxYhRL |

원본 링크는 소유자가 공유해야 열립니다. 열리지 않으면 PD에게 요청하세요.

## 커밋 규칙

- 팩 영상(`*.mp4`), 앵커 이미지, 생성 기록(`_gen/`)은 올리지 않습니다. `.gitignore`에 등록돼 있습니다.
- 문서를 갱신할 때는 같은 파일명으로 덮어쓰고, 버전이 바뀌면 파일명의 버전(v1.0 → v1.1)을 올립니다.
