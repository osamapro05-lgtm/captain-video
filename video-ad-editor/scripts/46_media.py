#!/usr/bin/env python3
"""فيديوهات المعاينة (preview) بتاعة الستايلات والحركات — مش جوه الريبو عشان التسطيب والـupdate يبقوا سريعين.

مكانها الأساسي: Google Drive — فولدر Captain Video
  (`captain_video` في ~/.captain-suite/config.json، الافتراضي «<drive>/_AI Systems/Captain Video»).
الملفات هناك بنفس مساراتها جوه البلجن (video-ad-editor/styles/<id>/preview-1.mp4 …)، وDrive بيزامنها
على كل الأجهزة، فالسكريبت بينسخ منها من غير أي تنزيل.
لو جهاز مفيهوش Drive: بينزّل من GitHub Release «media-v1» (20 جزء) ويحفظ نسخة في ~/.video-ad-editor/media/.

  python3 scripts/46_media.py status   ← كام معاينة موجودة وكام ناقصة، ومنين هتيجي
  python3 scripts/46_media.py get      ← «حمّل الـpreview»: من Drive الأول، وGitHub لو Drive مش موجود
"""
import json, os, shutil, sys, zipfile, urllib.request
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

MEDIA_TAG = "media-v1"
ZIP_NAME = "captain-video-media.zip"
PARTS = 20                                                    # الـzip متقسّم captain-video-media.zip.001 … .020 (كل جزء ≤ 9 MB)
BASE = f"https://github.com/osamapro05-lgtm/captain-video/releases/download/{MEDIA_TAG}/"

ROOT = Path(__file__).resolve().parent.parent.parent          # جذر البلجن (فيه video-ad-editor/ و _pkg/)
MANIFEST = ROOT / "video-ad-editor" / "media-manifest.txt"   # كل ملفات المعاينة بمساراتها
HOME = Path(os.environ.get("VAE_HOME") or (Path.home() / ".video-ad-editor"))
CACHE = HOME / "media" / f"{MEDIA_TAG}-{ZIP_NAME}"
SUITE = Path.home() / ".captain-suite" / "config.json"


def log(*a):
    print(*a, file=sys.stderr, flush=True)


def manifest():
    return [l.strip() for l in MANIFEST.read_text(encoding="utf-8").splitlines()
            if l.strip() and ".." not in Path(l.strip()).parts]


def drive_root():
    """فولدر Captain Video على Drive (فيه المعاينات كلها)، أو None لو مش موجود على الجهاز ده."""
    cands = []
    try:
        cfg = json.loads(SUITE.read_text(encoding="utf-8-sig"))
        if cfg.get("captain_video"):
            cands.append(Path(cfg["captain_video"]))
        for k in ("ai_systems",):
            if cfg.get(k):
                cands.append(Path(cfg[k]) / "Captain Video")
        if cfg.get("drive"):
            cands.append(Path(cfg["drive"]) / "_AI Systems" / "Captain Video")
    except Exception:
        pass
    for c in cands:
        try:
            if c.is_dir() and c.resolve() != ROOT.resolve() and (c / "video-ad-editor").is_dir():
                return c
        except Exception:
            continue
    return None


def missing():
    return [n for n in manifest() if not (ROOT / n).exists()]


def from_drive(names):
    d = drive_root()
    if not d:
        return names
    log(f"بينسخ المعاينات من Drive: {d}")
    left = []
    for n in names:
        src = d / n
        if src.exists():
            dst = ROOT / n
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
        else:
            left.append(n)
    return left


def download():
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    tmp = CACHE.with_suffix(".part")
    log(f"بينزّل المعاينات من GitHub Release «{MEDIA_TAG}» ({PARTS} جزء، حوالي 180 MB) …")
    with open(tmp, "wb") as f:
        for i in range(1, PARTS + 1):
            with urllib.request.urlopen(f"{BASE}{ZIP_NAME}.{i:03d}") as r:
                while True:
                    b = r.read(1 << 20)
                    if not b:
                        break
                    f.write(b)
            log(f"  {i * 100 // PARTS}% (جزء {i} من {PARTS})")
    os.replace(tmp, CACHE)


def from_github(names):
    if not CACHE.exists():
        download()
    want = set(names)
    with zipfile.ZipFile(CACHE) as z:
        for n in z.namelist():
            if n in want:
                dst = ROOT / n
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes(z.read(n))
                want.discard(n)
    return sorted(want)


def cmd_status():
    m, total, d = missing(), len(manifest()), drive_root()
    src = f"Drive ({d})" if d else ("نسخة GitHub المحفوظة" if CACHE.exists() else "GitHub Release (تنزيل ~180 MB)")
    if not m:
        print(f"كل المعاينات موجودة ({total} ملف).")
    else:
        print(f"ناقص {len(m)} من {total} ملف معاينة. «حمّل الـpreview» هيجيبهم من: {src}.")


def cmd_get():
    m = missing()
    if not m:
        print("كل المعاينات موجودة بالفعل.")
        return
    total = len(m)
    m = from_drive(m)
    if m:
        m = from_github(m)
    got = total - len(m)
    print(f"تمام: اتحط {got} ملف معاينة في البلجن." + (f" لسه ناقص {len(m)}." if m else ""))


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "get"
    {"status": cmd_status, "get": cmd_get}.get(cmd, lambda: sys.exit(__doc__))()


if __name__ == "__main__":
    main()
