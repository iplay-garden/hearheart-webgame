# ComfyUI 팩 일괄 생성 워크플로우 가이드

Dec 20, 2026 · @정원

## 한눈에 보기

앵커 이미지 3장과 클립 목록 파일(clips.csv) 하나를 팩 폴더에 넣고 명령 한 줄을 실행하면, ComfyUI가 기본 팩의 영상 12개를 720p와 1080p 두 벌, 모두 24개 파일로 만들어 팩 폴더에 바로 저장합니다. 클립 이름과 파일 이름은 [스피드 가위바위보 게임 기획서](https://claude.ai/artifact/MrPAn13rUjfmDeXg6XYCt7)의 그래픽팀 팩 사양을 그대로 따릅니다.

1. **앵커 이미지 준비 (NovelAI)**: anchor\_s1\~s3.webp, 1080×1920. 같은 구도에서 의상만 바꾼 3장
2. **clips.csv 작성**: 클립마다 시작·끝 앵커, 프레임 수, 루프 여부, 모드, 동작 프롬프트 한 줄
3. **queue\_pack.py 실행**: 클립을 하나씩 ComfyUI에 보내고 끝나면 파일을 받아 이름을 붙임
4. **검수**: 불량 클립만 `--only 클립명 --reseed`로 다시 생성
5. **납품**: 팩 폴더째 전달 (생성 기록 `_gen` 폴더는 빼고)

**전달 파일 (hh\_comfy\_pack\_kit.zip)**

| 파일 | 용도 |
| --- | --- |
| hh\_flf.json | 시작·끝 고정 클립용 워크플로우. ComfyUI 화면에 끌어다 놓아 한 개씩 수동 생성할 때 |
| hh\_i2v.json | final.mp4 전용 워크플로우 (시작만 고정) |
| hh\_flf\_api.json, hh\_i2v\_api.json | 위 두 워크플로우의 API 형식. queue\_pack.py가 읽음 |
| queue\_pack.py | 일괄 생성 스크립트. 파이썬 표준 라이브러리만 사용 |
| sample/char001-office-01/clips.csv | 기획서 예시 팩의 12클립 목록 샘플 |

## 준비물

모델은 ComfyUI 공식 Wan 2.2 14B 템플릿과 같은 파일 6개에 업스케일 모델 1개를 더한 것입니다. 파일 이름이 다르면 워크플로우가 그 노드에서 멈추니 이름을 바꾸지 말고 그대로 받습니다.

| 파일 | 넣을 폴더 (models 아래) | 받는 곳 |
| --- | --- | --- |
| wan2.2\_i2v\_high\_noise\_14B\_fp8\_scaled.safetensors | diffusion\_models | [Comfy-Org/Wan\_2.2\_ComfyUI\_Repackaged](https://huggingface.co/Comfy-Org/Wan_2.2_ComfyUI_Repackaged) |
| wan2.2\_i2v\_low\_noise\_14B\_fp8\_scaled.safetensors | diffusion\_models | 위와 같음 |
| wan2.2\_i2v\_lightx2v\_4steps\_lora\_v1\_high\_noise.safetensors | loras | 위와 같음 |
| wan2.2\_i2v\_lightx2v\_4steps\_lora\_v1\_low\_noise.safetensors | loras | 위와 같음 |
| wan\_2.1\_vae.safetensors | vae | 위와 같음 |
| umt5\_xxl\_fp8\_e4m3fn\_scaled.safetensors | text\_encoders | [Comfy-Org/Wan\_2.1\_ComfyUI\_repackaged](https://huggingface.co/Comfy-Org/Wan_2.1_ComfyUI_repackaged) |
| 4x-AnimeSharp.pth | upscale\_models | 이미 쓰는 파일 그대로 |

- **VAE 주의**: 14B 모델은 Wan 2.1 VAE를 씁니다. 같은 저장소의 wan2.2\_vae는 5B 모델용이라 넣으면 깨집니다.
- **ComfyUI 버전**: WanFirstLastFrameToVideo, CreateVideo, SaveVideo 노드가 기본으로 있어야 합니다. 이 키트는 ComfyUI 0.49.0(프런트엔드 1.62.3)에서 검증했습니다. 이보다 오래된 버전에서 API 파일이 오류를 내면 hh\_flf.json을 화면에 불러와 “API 형식으로 내보내기”로 hh\_flf\_api.json을 새로 만들면 됩니다. 스크립트는 노드 번호가 아니라 노드 제목으로 찾기 때문에 그대로 동작합니다.
- **작업 PC**: VRAM이 큰 A컴퓨터(RTX 5060 Ti 16GB)에서 돌립니다. 14B fp8 모델은 16GB에 다 올라가지 않아 일부를 시스템 메모리로 넘기며 돌고, 64GB RAM이면 버틸 수 있습니다. 클립당 생성 시간은 테스트 팩에서 실측합니다.
- **메모리가 모자라 멈출 때**: ComfyUI-GGUF의 Unet Loader (GGUF)로 MODEL\_HIGH·MODEL\_LOW 두 노드만 바꾸고 Q5\_K\_M 이하 GGUF 파일을 씁니다. 노드 제목(MODEL\_HIGH 등)만 그대로 두면 스크립트는 그대로 동작합니다.

## 팩 폴더와 clips.csv

팩 폴더 이름이 곧 팩 ID이고, 그 안에 앵커 이미지와 clips.csv만 두면 됩니다. 영상은 같은 폴더에 쌓이고, 생성 기록은 `_gen` 폴더에 남습니다.

```
char001-office-01/
  anchor_s1.webp  anchor_s2.webp  anchor_s3.webp   ← 직접 넣음
  clips.csv                                         ← 직접 작성
  s1_idle_720.mp4  s1_idle_1080.mp4  …              ← 스크립트가 만듦
  _gen/report.csv                                   ← 클립별 결과·seed 기록 (납품 제외)
```

**clips.csv 열** (엑셀에서 작성하고 ‘CSV UTF-8’로 저장)

| 열 | 적는 것 | 예 |
| --- | --- | --- |
| clip | 클립 이름. 파일 이름이 됨 | s1\_idle |
| start | 시작 앵커 파일명 | anchor\_s1.webp |
| end | 끝 앵커 파일명. 비우면 끝을 고정하지 않는 I2V(final 전용) | anchor\_s1.webp |
| length | 프레임 수. 4의 배수+1만 가능 | 81 |
| loop | 대기 루프면 Y. 시작과 끝이 같은 앵커여야 함 | Y |
| mode | fast 또는 quality (아래 모드 표 참고) | fast |
| seed | 비우면 자동. 결과가 마음에 들면 report.csv의 seed를 옮겨 적어 고정 |  |
| prompt | 영어 동작 프롬프트. 앞에 static camera가 없으면 스크립트가 붙임 | The woman smirks … |
| neg\_add | 이 클립에만 더할 네거티브 (선택) | hands on face |
| note | 메모. 스크립트는 읽지 않음 |  |

**기본 팩 12클립 설정** (16fps 기준, 가안)

| clip | 시작 → 끝 | length | 길이 | loop | mode |
| --- | --- | --- | --- | --- | --- |
| s{n}\_idle | 앵커 n → 앵커 n | 81 | 5.0초 | Y | fast |
| s{n}\_char\_win | 앵커 n → 앵커 n | 41 | 2.6초 | N | fast |
| s{n}\_char\_lose | 앵커 n → 앵커 n | 41 | 2.6초 | N | fast |
| s1\_to\_s2, s2\_to\_s3 | 앵커 n → 앵커 n+1 | 65 | 4.1초 | N | quality |
| final | 앵커 3 → (자유) | 81 | 5.1초 | N | quality |

- 리액션은 처음부터 41프레임으로 만듭니다. 81프레임을 만들어 자르면 끝 프레임이 앵커에서 벗어나기 때문입니다.
- idle은 끝 프레임이 첫 프레임과 같아서 반복 재생 때 한 프레임이 겹칩니다. loop=Y면 마지막 1프레임을 떼어 80프레임으로 저장합니다.
- final은 Wan 기본 81프레임(약 5초)입니다. 기획서의 5\~10초 중 5초를 넘기려면 이어 붙이는 공정이 따로 필요하며, 수위와 함께 G0 뒤에 정합니다.

## 실행 방법

ComfyUI를 켜 둔 상태에서, 키트 폴더에서 명령 프롬프트를 열고 실행합니다. 스크립트는 ComfyUI 데스크톱(127.0.0.1:8000)과 일반 설치판(127.0.0.1:8188)을 차례로 찾아 연결합니다.

```
:: 1) 먼저 검사만 (생성 안 함)
python queue_pack.py D:\packs\char001-office-01 --dry-run

:: 2) 팩 전체 생성
python queue_pack.py D:\packs\char001-office-01

:: 3) 검수에서 떨어진 클립만 새 seed로 다시
python queue_pack.py D:\packs\char001-office-01 --only s1_char_lose,s2_to_s3 --reseed --force
```

| 옵션 | 하는 일 |
| --- | --- |
| --dry-run | clips.csv 검사와 작업 JSON 저장만. 파일명 오타, 프레임 수, 루프 조건을 미리 잡음 |
| --only | 적은 클립만 생성 (쉼표로 구분) |
| --reseed | clips.csv의 seed를 무시하고 새 seed로 생성 |
| --force | 이미 영상이 있어도 덮어씁니다. 없으면 있는 클립은 건너뛰므로, 중간에 멈췄다가 다시 실행하면 남은 것부터 이어서 됩니다 |
| --upscale lanczos | 1080을 업스케일 모델 없이 단순 확대로 만듬 (빠름, 덜 선명) |
| --server | ComfyUI 주소가 다를 때. 예: --server 192.168.0.12:8188 |
| --timeout | 클립 하나를 기다리는 최대 시간(분). 기본 180 |

- 같은 모드끼리 묶어 실행합니다(fast 먼저). 모드가 바뀔 때마다 모델을 다시 준비하기 때문입니다.
- 한 클립이 실패해도 다음 클립은 계속 만듭니다. 실패 이유는 콘솔과 \_gen/report.csv에 남습니다.
- ffmpeg가 설치돼 있으면 웹에서 바로 재생되도록 영상 정보를 파일 앞쪽으로 옮깁니다(faststart). 없으면 건너뛰고 알려 줍니다.
- Ctrl+C로 멈추면 스크립트는 서지만, 이미 ComfyUI에 들어간 작업은 ComfyUI 화면에서 취소합니다.

## 워크플로우 구성

워크플로우는 ① 모델 → ② 클립 입력 → ③ 생성 → ④ 출력의 네 묶음이며, 클립마다 바뀌는 것은 ② 묶음뿐입니다. 1차 샘플러가 고노이즈 모델로 앞 절반을, 2차 샘플러가 저노이즈 모델로 나머지를 만든 뒤, 한 번 디코딩한 화면을 720과 1080 두 갈래로 저장합니다.

&#91;image: hh\_flf.json을 ComfyUI에서 연 화면: 왼쪽부터 ① 모델, ② 클립 입력, ③ 생성, ④ 출력, 오른쪽 사용법 메모\]

| 노드 제목 | 노드 | 스크립트가 바꾸는 값 |
| --- | --- | --- |
| IN\_START, IN\_END | Load Image | 시작·끝 앵커 |
| IN\_POS / IN\_NEG | CLIP Text Encode | 동작 프롬프트 / 네거티브에 neg\_add 덧붙임 |
| IN\_VIDEO | WanFirstLastFrameToVideo (final은 WanImageToVideo) | length. 해상도는 720×1280 고정 |
| KS\_HIGH, KS\_LOW | KSampler (Advanced) | seed, steps, cfg, 두 샘플러의 경계 스텝 |
| SHIFT\_HIGH, SHIFT\_LOW | ModelSamplingSD3 | shift |
| LORA\_HIGH, LORA\_LOW | LoraLoaderModelOnly | quality 모드면 빼고 모델을 바로 연결 |
| LOOP\_TRIM | Image From Batch | loop=Y면 length−1프레임만 남김 |
| UPSCALE\_MODEL, UPSCALE\_APPLY, SCALE\_1080 | 업스케일 모델 → 4배 확대 → 1080×1920 lanczos 축소 | --upscale lanczos면 앞의 두 노드를 빼고 단순 확대 |
| OUT\_720, OUT\_1080 | Create Video(16fps) → Save Video(MP4, H.264, 무음) | 저장 이름 `팩ID/클립_720` |

**모드** (ComfyUI 공식 Wan 2.2 14B 템플릿 값)

| 항목 | fast | quality |
| --- | --- | --- |
| 4스텝 LoRA | 켬 | 끔 |
| shift | 5 | 8 |
| steps / cfg | 4 / 1 | 20 / 3.5 |
| 1차 → 2차 경계 스텝 | 2 | 10 |
| 성격 | 빠르지만 움직임이 작아짐 | 느리지만 동작 폭이 큼 |

움직임이 작아도 되는 대기·리액션은 fast, 보상이 되는 탈의 전환과 final은 quality로 나눠 두었습니다. 이 배정은 테스트 팩에서 양쪽을 비교해 확정합니다.

## 프롬프트 규칙과 검수

프롬프트는 영어 한두 문장으로, 카메라 고정과 '앵커로 돌아온다'는 끝맺음을 꼭 넣습니다. 시작과 끝이 고정돼 있어서, 동작 설명이 끝 앵커와 어긋나면 중간에 자세가 뒤틀립니다.

| 클립 | 쓰는 법 | 예 |
| --- | --- | --- |
| idle | 작은 움직임만. 끝에 원래 자세로 돌아온다고 명시 | breathing softly, hair swaying slightly, blinking … she ends in exactly the starting pose |
| char\_win / char\_lose | 감정 동작 하나 + 원래 자세로 복귀 | smirks and giggles teasingly, then returns to the starting pose |
| s{n}\_to\_s{n+1} | 벗는 순서와 옷이 화면 밖으로 나가는 방향 | slowly takes off her suit jacket and lets it fall out of frame, ending in the new pose |
| final | 끝 고정이 없으므로 카메라 쪽 동작 위주 | steps closer to the camera, smiles shyly |

- 문장 첫머리 `static camera, fixed shot.`은 빠지면 스크립트가 붙입니다. 기획서 구도 규칙(카메라 고정)을 지키기 위한 것입니다.
- 네거티브 기본값은 공식 템플릿의 중국어 네거티브에 camera movement, zoom, pan, text, watermark, extra people, child, school uniform을 더한 것입니다. 금지 태그 목록이 확정되면 IN\_NEG 노드에 반영하고 API 파일을 다시 내보냅니다.

**검수 순서**

1. 720 파일로 12클립을 한 번에 돌려 봅니다. 첫·끝 프레임이 앵커와 맞는지, 얼굴이 무너지지 않는지 확인합니다.
2. idle은 반복 재생해서 이음매가 튀지 않는지 봅니다.
3. 불량은 `--only 클립명 --reseed --force`로 다시 만들고, 좋은 결과의 seed는 report.csv에서 clips.csv로 옮겨 적습니다.
4. 프롬프트를 고쳐도 같은 불량이 반복되면 앵커 이미지를 의심합니다. 앵커끼리 구도가 다르면 전환 클립이 튑니다.
5. 1080은 확대본이므로 720이 통과하면 질감만 훑어봅니다.

## 테스트 팩에서 확정할 것

아래 다섯 가지는 가안이며, 테스트 팩 한 개를 실제로 돌려 본 뒤 이 문서와 기획서에 확정값을 적습니다.

| 항목 | 가안 | 확인 방법 |
| --- | --- | --- |
| 프레임 수와 fps | 16fps, 81 / 41 / 65 | 리액션 41프레임이 게임 템포에 맞는지 프로토타입에 넣어 확인 |
| 모드 배정 | 대기·리액션 fast, 전환·final quality | 같은 seed로 두 모드를 만들어 나란히 비교 |
| 1080 만드는 방식 | 4x-AnimeSharp 후 축소 | `--upscale lanczos` 결과와 PC 화면에서 비교. 프레임마다 선명화가 달라 깜빡임이 보이면 lanczos로 |
| 클립당 시간과 팩당 시간 | 미측정 | report.csv의 minutes 합계. 주 1팩 일정에 들어가는지 판단 |
| 영상 용량 | H.264 CRF 18 (ComfyUI 기본값) | 12클립 720 합계가 모바일 로딩에 부담이면 개발팀과 압축 기준을 정함 |

**검증 범위**

- 확인한 것: 워크플로우 두 개를 ComfyUI 0.49.0 화면에서 직접 만들고 다시 불러와 동일한지, ComfyUI가 네 가지 조합(fast·quality, FLF·I2V, 업스케일 두 방식)의 작업을 오류 없이 받는지, 앵커 업로드와 결과 파일 내려받기·이름 붙이기가 되는지.
- 확인 못 한 것: 실제 모델로 영상을 만드는 단계. GPU가 없는 환경에서 모델 대신 빈 파일로 검사했으므로, 화질·속도·메모리는 테스트 팩에서 처음 확인합니다.
