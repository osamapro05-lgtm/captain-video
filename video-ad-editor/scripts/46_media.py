#!/usr/bin/env python3
"""فيديوهات المعاينة (preview) بتاعة الستايلات والحركات — مش جوه الريبو عشان التسطيب والـupdate يبقوا سريعين.

ليها مكان دايم واحد على كل جهاز، والسكريبت بينسخ منه للبلجن:
  1. Google Drive — فولدر Captain Video (`captain_video` في ~/.captain-suite/config.json).
  2. جهاز مفيهوش Drive — فولدر يختاره المستخدم مرة واحدة (`captain_video_previews` في نفس الملف).
     أول مرة بس بيتنزّل فيه كل حاجة من GitHub Release «media-v1»، وبعد كده نسخ محلي من غير إنترنت.

  python3 scripts/46_media.py auto              ← بيتنده لوحده لما صفحة الستايلات أو بنك الحركات تفتح: يكمّل الناقص من المكان الدايم
  python3 scripts/46_media.py get               ← «حمّل الـpreview»
  python3 scripts/46_media.py status            ← كام ناقص، ومنين
  python3 scripts/46_media.py set-folder <path> ← جهاز من غير Drive: الفولدر الدايم (بينزّل فيه أول مرة)

لو مفيش Drive ولا فولدر متحدد، بيطبع سطر يبدأ بـ NEED_FOLDER: ساعتها Claude يسأل المستخدم عن فولدر دايم
(مش Temp ولا Downloads — حاجة مش هتتمسح، زي D:\\Captain Video Previews) ويشغّل set-folder.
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
SUITE = Path.home() / ".captain-suite" / "config.json"
NEED = ("NEED_FOLDER: الجهاز ده مفيهوش Drive ولا فولدر دايم للمعاينات. اسأل المستخدم عن فولدر دايم "
        "(مش Temp ولا Downloads)، وبعدين: python3 scripts/46_media.py set-folder \"<الفولدر>\"")


def log(*a):
    print(*a, file=sys.stderr, flush=True)


def manifest():
    return [l.strip() for l in MANIFEST.read_text(encoding="utf-8").splitlines()
            if l.strip() and ".." not in Path(l.strip()).parts]


def read_cfg():
    try:
        return json.loads(SUITE.read_text(encoding="utf-8-sig"))
    except Exception:
        return {}


def _is_other(p):
    try:
        return p.is_dir() and p.resolve() != ROOT.resolve()
    except Exception:
        return False


def drive_root(cfg):
    cands = []
    if cfg.get("captain_video"):
        cands.append(Path(cfg["captain_video"]))
    if cfg.get("ai_systems"):
        cands.append(Path(cfg["ai_systems"]) / "Captain Video")
    if cfg.get("drive"):
        cands.append(Path(cfg["drive"]) / "_AI Systems" / "Captain Video")
    for c in cands:
        if _is_other(c) and (c / "video-ad-editor").is_dir():
            return c
    return None


def source():
    """(المكان الدايم للمعاينات, نوعه) أو (None, None)."""
    cfg = read_cfg()
    d = drive_root(cfg)
    if d:
        return d, "Drive"
    f = cfg.get("captain_video_previews")
    if f and _is_other(Path(f)):
        return Path(f), "الفولدر الدايم"
    return None, None


def missing():
    return [n for n in manifest() if not (ROOT / n).exists()]


def copy_from(src, names):
    left = []
    for n in names:
        s = src / n
        if s.exists():
            dst = ROOT / n
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(s, dst)
        else:
            left.append(n)
    return left


def download_into(folder):
    """ينزّل الـRelease (20 جزء) ويفكه جوه الفولدر الدايم بنفس مسارات البلجن."""
    folder.mkdir(parents=True, exist_ok=True)
    tmp = folder / f".{ZIP_NAME}.part"
    log(f"بينزّل المعاينات من GitHub Release «{MEDIA_TAG}» ({PARTS} جزء، حوالي 170 MB) في {folder} — مرة واحدة بس …")
    with open(tmp, "wb") as f:
        for i in range(1, PARTS + 1):
            with urllib.request.urlopen(f"{BASE}{ZIP_NAME}.{i:03d}") as r:
                shutil.copyfileobj(r, f, 1 << 20)
            log(f"  {i * 100 // PARTS}% (جزء {i} من {PARTS})")
    with zipfile.ZipFile(tmp) as z:
        for n in z.namelist():
            if n.endswith("/") or ".." in Path(n).parts:
                continue
            dst = folder / n
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(z.read(n))
    tmp.unlink()


def fill(quiet=False):
    m = missing()
    if not m:
        if not quiet:
            print("كل المعاينات موجودة بالفعل.")
        return 0
    src, kind = source()
    if not src:
        print(NEED)
        return 3
    total = len(m)
    m = copy_from(src, m)
    if m and kind != "Drive":                                 # الفولدر الدايم ناقص حاجة (معاينة جديدة) ← كمّله من GitHub
        download_into(src)
        m = copy_from(src, m)
    got = total - len(m)
    print(f"المعاينات: اتحط {got} ملف من {kind} ({src})." + (f" لسه ناقص {len(m)} — مش موجودين في {kind}." if m else ""))
    return 0


def cmd_auto(_):
    return fill(quiet=True) if missing() else 0


def cmd_get(_):
    return fill()


def cmd_status(_):
    m, total = missing(), len(manifest())
    src, kind = source()
    if not m:
        print(f"كل المعاينات موجودة ({total} ملف)." + (f" المكان الدايم: {kind} ({src})." if src else ""))
    elif src:
        print(f"ناقص {len(m)} من {total} ملف معاينة. هتتكمّل من {kind} ({src}) أول ما الصفحة تفتح أو تقول «حمّل الـpreview».")
    else:
        print(NEED)
    return 0


def cmd_set_folder(a):
    if not a:
        sys.exit("محتاج مسار الفولدر: set-folder \"D:\\Captain Video Previews\"")
    folder = Path(os.path.expandvars(os.path.expanduser(a[0]))).resolve()
    folder.mkdir(parents=True, exist_ok=True)
    cfg = read_cfg()
    cfg["captain_video_previews"] = str(folder).replace("\\", "/")
    SUITE.parent.mkdir(parents=True, exist_ok=True)
    SUITE.write_text(json.dumps(cfg, ensure_ascii=False, indent=4), encoding="utf-8")
    print(f"الفولدر الدايم للمعاينات: {folder} (اتحفظ في {SUITE}).")
    if [n for n in manifest() if not (folder / n).exists()]:
        download_into(folder)
    return fill()


def main():
    cmd, rest = (sys.argv[1], sys.argv[2:]) if len(sys.argv) > 1 else ("get", [])
    fn = {"auto": cmd_auto, "get": cmd_get, "status": cmd_status, "set-folder": cmd_set_folder}.get(cmd)
    if not fn:
        sys.exit(__doc__)
    sys.exit(fn(rest) or 0)


if __name__ == "__main__":
    main()
