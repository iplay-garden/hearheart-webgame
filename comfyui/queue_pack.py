#!/usr/bin/env python3
"""히어하트 캐릭터 팩 클립 일괄 생성기 (ComfyUI API)

팩 폴더의 clips.csv를 읽어 클립마다 ComfyUI에 작업을 보내고, 끝난 영상을
`클립명_720.mp4` / `클립명_1080.mp4` 이름으로 팩 폴더에 저장합니다.

사용 예
  python queue_pack.py D:/packs/char001-office-01
  python queue_pack.py D:/packs/char001-office-01 --only s1_char_lose --reseed
  python queue_pack.py D:/packs/char001-office-01 --dry-run

필요한 것: 파이썬 3.9 이상(표준 라이브러리만 사용), 실행 중인 ComfyUI,
이 파일과 같은 폴더의 hh_flf_api.json / hh_i2v_api.json.
"""
import argparse
import copy
import csv
import json
import mimetypes
import os
import random
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
COLUMNS = ["clip", "start", "end", "length", "loop", "mode", "seed", "prompt", "neg_add", "note"]

# 모드별 샘플러 설정 (ComfyUI 공식 Wan 2.2 14B 템플릿 기준값)
MODES = {
    "fast":    {"lora": True,  "shift": 5.0, "steps": 4,  "cfg": 1.0, "split": 2},
    "quality": {"lora": False, "shift": 8.0, "steps": 20, "cfg": 3.5, "split": 10},
}


# ---------------------------------------------------------------- HTTP
class Comfy:
    def __init__(self, server):
        self.base = "http://" + server
        self.client_id = str(uuid.uuid4())

    def _req(self, path, data=None, headers=None, timeout=60):
        req = urllib.request.Request(self.base + path, data=data, headers=headers or {})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read()

    def get_json(self, path):
        return json.loads(self._req(path))

    def alive(self):
        try:
            self.get_json("/system_stats")
            return True
        except Exception:
            return False

    def upload(self, path, subfolder):
        boundary = uuid.uuid4().hex
        name = os.path.basename(path)
        ctype = mimetypes.guess_type(name)[0] or "application/octet-stream"
        with open(path, "rb") as f:
            payload = f.read()
        parts = []
        for k, v in (("subfolder", subfolder), ("type", "input"), ("overwrite", "true")):
            parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
        parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="image"; filename="{name}"\r\n'
                     f'Content-Type: {ctype}\r\n\r\n'.encode() + payload + b"\r\n")
        parts.append(f"--{boundary}--\r\n".encode())
        res = json.loads(self._req("/upload/image", b"".join(parts),
                                   {"Content-Type": f"multipart/form-data; boundary={boundary}"}))
        return (res.get("subfolder") + "/" if res.get("subfolder") else "") + res["name"]

    def queue(self, prompt):
        body = json.dumps({"prompt": prompt, "client_id": self.client_id}).encode()
        try:
            return json.loads(self._req("/prompt", body, {"Content-Type": "application/json"}))["prompt_id"]
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "replace")
            raise RuntimeError("ComfyUI가 작업을 거부했습니다:\n" + summarize_error(detail)) from None

    def wait(self, prompt_id, timeout_s, poll=5):
        t0 = time.time()
        while time.time() - t0 < timeout_s:
            h = self.get_json("/history/" + prompt_id)
            if prompt_id in h:
                return h[prompt_id]
            time.sleep(poll)
        raise TimeoutError(f"{timeout_s // 60}분 안에 끝나지 않았습니다")

    def download(self, item, dest):
        q = urllib.parse.urlencode({"filename": item["filename"], "subfolder": item.get("subfolder", ""),
                                    "type": item.get("type", "output")})
        data = self._req("/view?" + q, timeout=600)
        with open(dest, "wb") as f:
            f.write(data)


def summarize_error(text):
    try:
        d = json.loads(text)
    except ValueError:
        return text[:800]
    lines = []
    if isinstance(d.get("error"), dict):
        lines.append(f"- {d['error'].get('message')} {d['error'].get('details', '')}")
    for nid, ne in (d.get("node_errors") or {}).items():
        for e in ne.get("errors", []):
            lines.append(f"- 노드 {nid} ({ne.get('class_type')}): {e.get('message')} {e.get('details', '')}")
    return "\n".join(lines) or text[:800]


# ---------------------------------------------------------------- workflow patch
def by_title(wf, key):
    for nid, n in wf.items():
        title = n.get("_meta", {}).get("title", "")
        if title.split(" ")[0] == key:
            return nid
    return None


def need(wf, key):
    nid = by_title(wf, key)
    if nid is None:
        raise KeyError(f"워크플로우에서 '{key}' 제목의 노드를 찾지 못했습니다. 노드 제목 앞의 영문 이름을 지우지 않았는지 확인하세요.")
    return nid


def remove_node(wf, nid, replace_with):
    """nid를 지우고, nid의 출력을 쓰던 입력을 replace_with([노드, 슬롯])로 연결."""
    del wf[nid]
    for n in wf.values():
        for k, v in n["inputs"].items():
            if isinstance(v, list) and len(v) == 2 and str(v[0]) == str(nid):
                n["inputs"][k] = list(replace_with)


def build_prompt(base, clip, pack_id, images, upscale):
    wf = copy.deepcopy(base)
    m = MODES[clip["mode"]]
    length = int(clip["length"])

    wf[need(wf, "IN_START")]["inputs"]["image"] = images["start"]
    if clip["end"]:
        wf[need(wf, "IN_END")]["inputs"]["image"] = images["end"]
    wf[need(wf, "IN_POS")]["inputs"]["text"] = clip["prompt"]
    if clip["neg_add"]:
        neg = wf[need(wf, "IN_NEG")]["inputs"]
        neg["text"] = neg["text"] + ", " + clip["neg_add"]
    wf[need(wf, "IN_VIDEO")]["inputs"]["length"] = length
    wf[need(wf, "LOOP_TRIM")]["inputs"]["length"] = length - 1 if clip["loop"] == "Y" else 4096

    hi, lo = need(wf, "KS_HIGH"), need(wf, "KS_LOW")
    wf[hi]["inputs"].update(noise_seed=int(clip["seed"]), steps=m["steps"], cfg=m["cfg"],
                            start_at_step=0, end_at_step=m["split"])
    wf[lo]["inputs"].update(steps=m["steps"], cfg=m["cfg"], start_at_step=m["split"], end_at_step=10000)
    wf[need(wf, "SHIFT_HIGH")]["inputs"]["shift"] = m["shift"]
    wf[need(wf, "SHIFT_LOW")]["inputs"]["shift"] = m["shift"]
    if not m["lora"]:
        for lora, unet in (("LORA_HIGH", "MODEL_HIGH"), ("LORA_LOW", "MODEL_LOW")):
            nid = by_title(wf, lora)
            if nid is not None:
                remove_node(wf, nid, [need(wf, unet), 0])

    if upscale == "lanczos":
        apply_id = need(wf, "UPSCALE_APPLY")
        src = wf[apply_id]["inputs"]["image"]
        remove_node(wf, apply_id, src)
        del wf[need(wf, "UPSCALE_MODEL")]

    wf[need(wf, "OUT_720")]["inputs"]["filename_prefix"] = f"{pack_id}/{clip['clip']}_720"
    wf[need(wf, "OUT_1080")]["inputs"]["filename_prefix"] = f"{pack_id}/{clip['clip']}_1080"
    return wf


# ---------------------------------------------------------------- clips.csv
def read_clips(pack_dir):
    path = os.path.join(pack_dir, "clips.csv")
    try:
        with open(path, encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
    except UnicodeDecodeError:  # 엑셀 기본 'CSV' 저장(cp949)도 읽음
        with open(path, encoding="cp949", newline="") as f:
            rows = list(csv.DictReader(f))
    clips, errors = [], []
    for i, r in enumerate(rows, start=2):
        r = {k: (r.get(k) or "").strip() for k in COLUMNS}
        if not r["clip"] or r["clip"].startswith("#"):
            continue
        r["loop"] = "Y" if r["loop"].upper() in ("Y", "YES", "1", "TRUE") else "N"
        r["mode"] = (r["mode"] or "fast").lower()
        where = f"clips.csv {i}행 ({r['clip']})"
        if r["mode"] not in MODES:
            errors.append(f"{where}: mode는 fast 또는 quality")
        try:
            n = int(r["length"])
            if n < 5 or (n - 1) % 4:
                errors.append(f"{where}: length는 4의 배수+1 (예: 41, 65, 81) — 지금 {n}")
        except ValueError:
            errors.append(f"{where}: length가 숫자가 아님")
        for k in ("start", "end"):
            if r[k] and not os.path.isfile(os.path.join(pack_dir, r[k])):
                errors.append(f"{where}: {k} 이미지 '{r[k]}'가 팩 폴더에 없음")
        if not r["start"]:
            errors.append(f"{where}: start 이미지가 비어 있음")
        if r["loop"] == "Y" and r["start"] != r["end"]:
            errors.append(f"{where}: loop=Y는 start와 end가 같은 앵커여야 함")
        if not r["prompt"]:
            errors.append(f"{where}: prompt가 비어 있음")
        elif not r["prompt"].lower().startswith("static camera"):
            r["prompt"] = "static camera, fixed shot. " + r["prompt"]
        if r["seed"] and not r["seed"].isdigit():
            errors.append(f"{where}: seed는 숫자 또는 빈칸")
        clips.append(r)
    names = [c["clip"] for c in clips]
    for n in set(names):
        if names.count(n) > 1:
            errors.append(f"clips.csv: 클립 이름 '{n}'이 두 번 이상 있음")
    return clips, errors


def write_report(pack_dir, report):
    os.makedirs(os.path.join(pack_dir, "_gen"), exist_ok=True)
    path = os.path.join(pack_dir, "_gen", "report.csv")
    old = {}
    if os.path.isfile(path):
        with open(path, encoding="utf-8-sig", newline="") as f:
            old = {r["clip"]: r for r in csv.DictReader(f)}
    old.update({r["clip"]: r for r in report})
    cols = ["clip", "status", "mode", "seed", "length", "minutes", "files", "message", "finished_at"]
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in old.values():
            w.writerow({k: r.get(k, "") for k in cols})
    return path


def faststart(path):
    tmp = path + ".tmp.mp4"
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", path, "-c", "copy", "-an",
                        "-movflags", "+faststart", tmp], capture_output=True)
    if r.returncode == 0:
        os.replace(tmp, path)
    elif os.path.exists(tmp):
        os.remove(tmp)


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description="히어하트 팩 클립 일괄 생성 (ComfyUI)")
    ap.add_argument("pack_dir", help="팩 폴더 (폴더 이름 = 팩 ID). clips.csv와 앵커 이미지가 있어야 함")
    ap.add_argument("--server", help="ComfyUI 주소. 생략하면 127.0.0.1:8000(데스크톱) → 8188 순서로 찾음")
    ap.add_argument("--only", help="이 클립만 생성 (쉼표로 구분). 예: s1_idle,s2_char_win")
    ap.add_argument("--force", action="store_true", help="이미 영상이 있는 클립도 다시 생성")
    ap.add_argument("--reseed", action="store_true", help="clips.csv의 seed를 무시하고 새 seed로 생성 (불량 재생성용)")
    ap.add_argument("--upscale", choices=["model", "lanczos"], default="model",
                    help="1080 만드는 방식: model(업스케일 모델, 기본) / lanczos(단순 확대, 빠름)")
    ap.add_argument("--timeout", type=int, default=180, help="클립 하나 최대 대기 시간(분), 기본 180")
    ap.add_argument("--dry-run", action="store_true", help="생성하지 않고 검사와 작업 JSON 저장만")
    ap.add_argument("--wf-dir", default=HERE, help="hh_flf_api.json / hh_i2v_api.json이 있는 폴더")
    a = ap.parse_args()

    pack_dir = os.path.abspath(a.pack_dir)
    pack_id = os.path.basename(pack_dir.rstrip("/\\"))
    clips, errors = read_clips(pack_dir)
    if a.only:
        want = {s.strip() for s in a.only.split(",") if s.strip()}
        missing = want - {c["clip"] for c in clips}
        if missing:
            errors.append("clips.csv에 없는 클립: " + ", ".join(sorted(missing)))
        clips = [c for c in clips if c["clip"] in want]
    if errors:
        print("clips.csv에 고칠 곳이 있습니다:\n  " + "\n  ".join(errors))
        sys.exit(2)

    base = {}
    for kind in ("flf", "i2v"):
        p = os.path.join(a.wf_dir, f"hh_{kind}_api.json")
        with open(p, encoding="utf-8") as f:
            base[kind] = json.load(f)

    todo = []
    for c in clips:
        outs = [os.path.join(pack_dir, f"{c['clip']}_{r}.mp4") for r in (720, 1080)]
        if not a.force and all(os.path.isfile(o) for o in outs):
            print(f"[건너뜀] {c['clip']} — 영상이 이미 있음 (--force로 다시 생성)")
            continue
        if a.reseed or not c["seed"]:
            c["seed"] = str(random.randint(1, 2**48))
        todo.append(c)
    # 모드가 바뀔 때마다 모델을 다시 준비하므로 같은 모드끼리 묶어서 실행
    todo.sort(key=lambda c: list(MODES).index(c["mode"]))
    if not todo:
        print("생성할 클립이 없습니다.")
        return

    gen_dir = os.path.join(pack_dir, "_gen")
    os.makedirs(gen_dir, exist_ok=True)
    placeholder = {"start": "IN_START_IMAGE", "end": "IN_END_IMAGE"}
    if a.dry_run:
        for c in todo:
            imgs = {k: f"{pack_id}/{c[k]}" if c[k] else "" for k in placeholder}
            wf = build_prompt(base["flf" if c["end"] else "i2v"], c, pack_id, imgs, a.upscale)
            with open(os.path.join(gen_dir, f"{c['clip']}_prompt.json"), "w", encoding="utf-8") as f:
                json.dump(wf, f, ensure_ascii=False, indent=1)
            print(f"[검사 통과] {c['clip']}: {c['mode']}, {c['length']}프레임, seed {c['seed']}, "
                  f"{'FLF' if c['end'] else 'I2V'}{', 루프' if c['loop'] == 'Y' else ''}")
        print(f"작업 JSON을 {gen_dir}에 저장했습니다. (--dry-run)")
        return

    servers = [a.server] if a.server else ["127.0.0.1:8000", "127.0.0.1:8188"]
    comfy = next((Comfy(s) for s in servers if Comfy(s).alive()), None)
    if comfy is None:
        print("ComfyUI에 연결하지 못했습니다. ComfyUI를 켜고, 주소가 다르면 --server로 알려 주세요.")
        sys.exit(3)
    print(f"ComfyUI 연결: {comfy.base} · 팩 {pack_id} · {len(todo)}개 클립")

    uploaded, report = {}, []
    has_ffmpeg = shutil.which("ffmpeg") is not None
    try:
        for i, c in enumerate(todo, 1):
            t0 = time.time()
            row = {"clip": c["clip"], "mode": c["mode"], "seed": c["seed"], "length": c["length"]}
            print(f"\n[{i}/{len(todo)}] {c['clip']} — {c['mode']}, {c['length']}프레임, seed {c['seed']}")
            try:
                imgs = {}
                for k in ("start", "end"):
                    if c[k]:
                        if c[k] not in uploaded:
                            uploaded[c[k]] = comfy.upload(os.path.join(pack_dir, c[k]), pack_id)
                        imgs[k] = uploaded[c[k]]
                wf = build_prompt(base["flf" if c["end"] else "i2v"], c, pack_id, imgs, a.upscale)
                pid = comfy.queue(wf)
                h = comfy.wait(pid, a.timeout * 60)
                st = h.get("status", {})
                if st.get("status_str") == "error":
                    msgs = [m[1].get("exception_message", "") for m in st.get("messages", []) if m[0] == "execution_error"]
                    raise RuntimeError("생성 중 오류: " + ("; ".join(msgs) or "ComfyUI 콘솔을 확인하세요"))
                saved = []
                for res in (720, 1080):
                    nid = need(wf, f"OUT_{res}")
                    items = [it for v in h.get("outputs", {}).get(nid, {}).values() if isinstance(v, list)
                             for it in v if isinstance(it, dict) and "filename" in it]
                    if not items:
                        raise RuntimeError(f"OUT_{res} 결과 파일을 찾지 못했습니다")
                    dest = os.path.join(pack_dir, f"{c['clip']}_{res}.mp4")
                    comfy.download(items[-1], dest)
                    if has_ffmpeg:
                        faststart(dest)
                    saved.append(os.path.basename(dest))
                row.update(status="완료", files=" ".join(saved), message="")
                print(f"  완료: {', '.join(saved)} ({(time.time() - t0) / 60:.1f}분)")
            except Exception as e:  # 한 클립이 실패해도 다음 클립은 계속
                row.update(status="실패", files="", message=str(e).replace("\n", " / "))
                print(f"  실패: {e}")
            row.update(minutes=f"{(time.time() - t0) / 60:.1f}", finished_at=time.strftime("%Y-%m-%d %H:%M"))
            report.append(row)
            write_report(pack_dir, report)
    except KeyboardInterrupt:
        print("\n중단했습니다. ComfyUI에 이미 들어간 작업은 ComfyUI 화면에서 취소하세요.")
    path = write_report(pack_dir, report)
    ok = sum(r["status"] == "완료" for r in report)
    print(f"\n끝: {ok}/{len(report)}개 완료. 기록: {path}")
    if not has_ffmpeg:
        print("참고: ffmpeg가 없어 웹 빠른 재생(faststart) 처리를 건너뛰었습니다.")


if __name__ == "__main__":
    main()
