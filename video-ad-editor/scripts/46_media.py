#!/usr/bin/env python3
"""فيديوهات المعاينة (preview) بتاعة الستايلات والحركات — بتتنزّل لما المستخدم يطلبها بس.

الريبو نفسه خفيف (من غير فيديوهات) عشان التسطيب والـupdate يبقوا سريعين.
المعاينات كلها في ملف zip واحد على GitHub Release، والملف بيتحفظ مرة واحدة في
~/.video-ad-editor/media/ فمش بيتنزّل تاني مع كل update — بيتفك بس.

  python3 scripts/46_media.py status   ← كام معاينة موجودة وكام ناقصة
  python3 scripts/46_media.py get      ← «حمّل الـpreview»: ينزّل (لو مش متنزّل) ويفك الناقص
"""
import os, sys, zipfile, urllib.request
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
HOME = Path(os.environ.get("VAE_HOME") or (Path.home() / ".video-ad-editor"))
CACHE = HOME / "media" / f"{MEDIA_TAG}-{ZIP_NAME}"


def log(*a):
    print(*a, file=sys.stderr, flush=True)


def missing(z):
    out = []
    for n in z.namelist():
        if n.endswith("/") or ".." in Path(n).parts or Path(n).is_absolute():
            continue
        if not (ROOT / n).exists():
            out.append(n)
    return out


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


def cmd_status():
    if not CACHE.exists():
        print("المعاينات لسه متنزّلتش على الجهاز ده. قول «حمّل الـpreview».")
        return
    with zipfile.ZipFile(CACHE) as z:
        m = missing(z)
        print(f"المعاينات متنزّلة. ناقص {len(m)} من {len(z.namelist())} ملف في البلجن"
              + (" — شغّل get يفكهم." if m else "."))


def cmd_get():
    if not CACHE.exists():
        download()
    with zipfile.ZipFile(CACHE) as z:
        m = missing(z)
        for n in m:
            dst = ROOT / n
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(z.read(n))
    print(f"تمام: اتحط {len(m)} ملف معاينة في البلجن." if m else "كل المعاينات موجودة بالفعل.")


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "get"
    {"status": cmd_status, "get": cmd_get}.get(cmd, lambda: sys.exit(__doc__))()


if __name__ == "__main__":
    main()
