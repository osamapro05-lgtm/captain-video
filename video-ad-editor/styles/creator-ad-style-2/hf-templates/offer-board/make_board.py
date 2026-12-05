# -*- coding: utf-8 -*-
"""CREATOR AD STYLE 2 «Offer Board» — المولّد اللي اتعمل بيه أول مرة (CREATOR/_style2.py، 2026-12-05). لإعلان جديد: عدّل YEAR/FIRST/AD تحت، وحطه جنب فولدرات الإعلانات.
   شريط عرض اليوم الوطني فوق طول الفيديو، وكارت باقة كبير (سعر ضخم + كل البنود باينة وبتنور وهي بتتقال) فوق طبقة سودا على الفريم كله.
   الاستخدام: py -3 _style2.py VGirl [VMan]  → <ad>/style2/ (مشروع HF) + 08_Exports/STYLE2 - <ad>.mp4
   لازم make.py + sfx_all.sh يكونوا اتعملوا للإعلان قبله (بياخد cutz.mp4 والصوت من ad-sfx.mp4)."""
import html, json, os, shutil, subprocess, sys
R = os.path.dirname(os.path.abspath(__file__))
X = os.path.join(R, "..", "..", "08_Exports")
YEAR = dict(title="الباقة السنوية", who="للقطط والكلاب", price="145",
            items=["تطعيم سنوي PCH للقطط", "تطعيم سنوي DHPPiL للكلاب", "تطعيم السعار", "طارد الديدان"])
FIRST = dict(title="باقة التطعيمات الأولى", who="للقطط والجراء", price="375",
             items=["جرعتين PCH للقطط", "ثلاث جرعات DHPPiL للكلاب", "ثلاث جرعات طارد ديدان", "تطعيم السعار", "شريحة إلكترونية", "جواز سفر", "شاور هدية"])
AD = {
 "VGirl": dict(hook=(0, 1.75, [("عروض اليوم الوطني", 0, "big"), ("للتطعيمات", 1.25, "pill")]),
               views=(5.97, 11.41, 8.13, 9.85, 10.92),
               boards=[(11.41, 19.03, YEAR, 13.54, [16.08, 16.59, 17.09, 18.19]),
                       (20.32, 30.41, FIRST, 22.02, [24.04, 24.47, 25.04, 26.12, 27.24, 28.56, 29.53])],
               end=(30.41, 31.66, 33.29)),
 "VMan": dict(hook=(0, 5.05, [("بمناسبة اليوم الوطني", 0, "big"), ("باقتين تطعيم لحيوانك", 1.33, "line"), ("من 145 درهم بس", 3.19, "pill")]),
              views=(27.1, 29.79, 27.48, 28.39, 29.47),
              boards=[(9.58, 19.43, FIRST, 11.17, [12.99, 13.46, 14.05, 15.2, 16.31, 17.59, 18.62]),
                      (19.43, 25.76, YEAR, 21.15, [22.63, 23.17, 23.77, 24.87])],
              end=(29.79, 31.07, 32.63)),
}
E = html.escape
CSS = """
@font-face { font-family: "Cairo"; src: url("assets/fonts/Cairo-VF.ttf"); font-weight: 200 1000; }
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: 1080px; height: 1920px; overflow: hidden; background: #000; }
#root { position: relative; width: 1080px; height: 1920px; overflow: hidden; font-family: "Cairo"; direction: rtl; color: #fff; }
#bg { position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; }
.sec { position: absolute; inset: 0; }
.scrim { position: absolute; inset: 0; background: rgba(0,0,0,.68); }
.flag { display: inline-block; position: relative; width: 66px; height: 40px; border-radius: 4px; overflow: hidden; vertical-align: middle;
        background: linear-gradient(#00732F 0 33.3%, #fff 33.3% 66.6%, #000 66.6%); box-shadow: 0 0 0 2px rgba(255,255,255,.35); }
.flag::after { content: ""; position: absolute; top: 0; bottom: 0; left: 0; width: 26%; background: #EF3340; }
.stripe { height: 10px; background: linear-gradient(90deg, #EF3340 0 25%, #00732F 25% 50%, #fff 50% 75%, #000 75%); }
#ribbon { position: absolute; top: 178px; left: 0; right: 0; text-align: center; z-index: 30; }
#ribbon .in { display: inline-flex; align-items: center; gap: 18px; padding: 10px 30px 12px; border-radius: 18px; background: rgba(10,12,16,.82);
              box-shadow: 0 10px 30px rgba(0,0,0,.55); font: 800 40px/1.1 "Cairo"; }
#ribbon b { color: #F5C842; font-weight: 900; }
.fit { white-space: nowrap; }
.hook { position: absolute; top: 560px; left: 0; right: 0; text-align: center; }
.hook .big { font: 900 122px/1.15 "Cairo"; text-shadow: 0 8px 24px rgba(0,0,0,.7); }
.hook .line { font: 900 92px/1.2 "Cairo"; margin-top: 14px; }
.hook .pill { display: inline-block; margin-top: 26px; padding: 6px 40px 14px; border-radius: 26px; background: #00843D; font: 900 84px/1.2 "Cairo";
              box-shadow: 0 0 0 5px #fff, 0 14px 40px rgba(0,0,0,.5); }
.hook .bigflag { width: 150px; height: 90px; border-radius: 8px; margin-bottom: 30px; }
.card { position: absolute; left: 54px; right: 54px; top: 420px; border-radius: 34px; background: rgba(14,16,22,.92); overflow: hidden;
        box-shadow: 0 30px 80px rgba(0,0,0,.6), 0 0 0 3px rgba(245,200,66,.55); text-align: center; padding-bottom: 34px; }
.card .tag { display: inline-block; margin-top: 30px; padding: 4px 26px 8px; border-radius: 14px; background: #EF3340; font: 900 36px/1.2 "Cairo"; }
.card .ttl { font: 900 84px/1.15 "Cairo"; margin-top: 14px; }
.card .who { font: 800 46px/1.2 "Cairo"; color: #7CF0A0; margin-top: 4px; }
.price { margin: 16px auto 8px; display: flex; justify-content: center; align-items: baseline; gap: 18px; direction: rtl; height: 200px; }
.price .num { font: 1000 200px/1 "Cairo"; color: #F5C842; text-shadow: 0 0 40px rgba(245,200,66,.45); direction: ltr; }
.price .cur { font: 900 76px/1 "Cairo"; color: #F5C842; }
.items { display: grid; grid-template-columns: 1fr 1fr; gap: 14px 16px; padding: 18px 34px 0; }
.items.one { grid-template-columns: 1fr; padding: 18px 120px 0; }
.it { display: flex; align-items: center; gap: 14px; padding: 12px 18px; border-radius: 16px; background: rgba(255,255,255,.08); font: 800 38px/1.25 "Cairo"; text-align: right; }
.it i { flex: none; width: 46px; height: 46px; border-radius: 50%; background: #00843D; font: 900 32px/46px "Cairo"; font-style: normal; text-align: center; }
.card .until { margin-top: 24px; font: 800 38px/1.2 "Cairo"; color: #ddd; }
.card .until b { color: #fff; font-weight: 900; }
.views { position: absolute; top: 520px; left: 0; right: 0; text-align: center; }
.views .l1 { font: 900 80px/1.2 "Cairo"; }
.views .l2 { display: inline-block; margin-top: 12px; padding: 4px 30px 10px; border-radius: 20px; background: #00843D; font: 900 54px/1.2 "Cairo"; }
.views .cnt { font: 1000 260px/1.05 "Cairo"; color: #F5C842; direction: ltr; margin-top: 30px; text-shadow: 0 0 50px rgba(245,200,66,.4); }
.views .unit { font: 900 92px/1 "Cairo"; }
.end .card { top: 440px; padding: 0 0 46px; }
.end .t1 { font: 900 76px/1.2 "Cairo"; margin-top: 46px; }
.end .t2 { font: 1000 120px/1.15 "Cairo"; color: #F5C842; }
.end .cta { display: inline-block; margin-top: 30px; padding: 8px 60px 18px; border-radius: 30px; background: #00843D; font: 1000 92px/1.15 "Cairo"; box-shadow: 0 0 0 5px #fff; }
.end .ph { margin-top: 34px; font: 900 64px/1 "Cairo"; direction: ltr; color: #F2A8F5; }
.end .phs { font: 800 34px/1.4 "Cairo"; color: #ccc; }
.end img { width: 150px; height: 150px; border-radius: 50%; margin-top: 30px; box-shadow: 0 0 0 4px #fff; }
.cap { position: absolute; top: 1110px; left: 40px; right: 40px; text-align: center; z-index: 20; }
.cap .t { display: inline; font: 900 78px/1.3 "Cairo"; text-shadow: 0 5px 0 #000, 0 0 18px rgba(0,0,0,.85); }
.cap span.on { color: #F5C842; }
"""

def build(ad):
    c, w = AD[ad], os.path.join(R, ad); out = os.path.join(w, "style2"); a = os.path.join(out, "assets")
    caps = json.load(open(os.path.join(w, "caps.json"), encoding="utf-8"))
    END = round(float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(w, "cutz.mp4")], text=True)), 3)
    os.makedirs(os.path.join(a, "fonts"), exist_ok=True)
    shutil.copy2(os.path.join(R, "_nd_overlay", "assets", "fonts", "Cairo-VF.ttf"), os.path.join(a, "fonts"))
    shutil.copy2(os.path.join(w, "logo.jpg"), a)
    clean = os.path.join(a, "clean.mp4")
    if not os.path.exists(clean):   # keyframe كل ثانية عشان الـseek ميتجمّدش
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", os.path.join(w, "cutz.mp4"), "-an", "-c:v", "libx264", "-crf", "16", "-g", "30", "-preset", "veryfast", clean], check=True)
    hk, vw, ed = c["hook"], c["views"], c["end"]
    busy = [(hk[0], hk[1]), (vw[0], vw[1]), (ed[0], END)] + [(b[0], b[1]) for b in c["boards"]]
    H, T = [], []   # HTML + سطور التايملاين
    def clip(id_, s, e, inner, cls="sec"):
        H.append(f'<div id="{id_}" class="clip {cls}" data-start="{s}" data-duration="{round(e - s, 3)}" data-track-index="1">{inner}</div>')
        T.append(f'tl.fromTo("#{id_} > *", {{opacity: 0}}, {{opacity: 1, duration: 0.2, ease: "power2.out"}}, {s});')
        T.append(f'tl.to("#{id_} > *", {{opacity: 0, duration: 0.18, ease: "power2.in"}}, {round(e - 0.18, 3)});')
    # الهوك
    rows = "".join(f'<div class="{k} fit" id="h{i}">{E(t)}</div>' for i, (t, at, k) in enumerate(hk[2]))
    clip("hook", hk[0], hk[1], f'<div class="scrim" style="background:rgba(0,0,0,.55)"></div><div class="hook"><span class="flag bigflag" id="hf"></span>{rows}</div>')
    T.append('tl.fromTo("#hf", {scale: 0, rotation: -20}, {scale: 1, rotation: 0, duration: 0.4, ease: "back.out(2)"}, 0.02);')
    for i, (t, at, k) in enumerate(hk[2]):
        T.append(f'tl.fromTo("#h{i}", {{opacity: 0, y: 50, scale: 0.85}}, {{opacity: 1, y: 0, scale: 1, duration: 0.3, ease: "back.out(1.8)"}}, {max(at, 0.0)});')
    # التوثيق
    s, e, a1, ac, au = vw
    clip("views", s, e, '<div class="scrim"></div><div class="views"><div class="l1 fit" id="v1">أشهر عيادة ودكتور بيطري</div>'
         '<div class="l2" id="v2">في الوطن العربي</div><div class="cnt" id="vc">+0M</div><div class="unit" id="vu">مشاهدة</div></div>')
    T += [f'tl.fromTo("#v1", {{opacity: 0, y: 40}}, {{opacity: 1, y: 0, duration: 0.3}}, {s + 0.05});',
          f'tl.fromTo("#v2", {{opacity: 0, scale: 0.6}}, {{opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)"}}, {a1});',
          f'tl.fromTo("#vc", {{opacity: 0}}, {{opacity: 1, duration: 0.15}}, {ac - 0.1});',
          f'tl.fromTo(VC, {{v: 0}}, {{v: 20, duration: 0.9, ease: "power2.out", onUpdate: () => document.getElementById("vc").textContent = "+" + Math.round(VC.v) + "M"}}, {ac});',
          f'tl.fromTo("#vu", {{opacity: 0, y: 30}}, {{opacity: 1, y: 0, duration: 0.25}}, {au});']
    # كروت الباقات
    for k, (s, e, P, pa, its) in enumerate(c["boards"]):
        li = "".join(f'<div class="it" id="b{k}i{j}"><i>✓</i><span class="fit">{E(t)}</span></div>' for j, t in enumerate(P["items"]))
        clip(f"b{k}", s, e, f'<div class="scrim"></div><div class="card" id="b{k}c"><div class="stripe"></div><div class="tag">عرض اليوم الوطني</div>'
             f'<div class="ttl fit">{E(P["title"])}</div><div class="who">{E(P["who"])}</div>'
             f'<div class="price" id="b{k}p"><span class="num">{P["price"]}</span><span class="cur">درهم</span></div>'
             f'<div class="items{" one" if len(P["items"]) < 5 else ""}">{li}</div><div class="until">لين <b>20 ديسمبر</b> بس</div></div>')
        T.append(f'tl.fromTo("#b{k}c", {{y: 120, scale: 0.92}}, {{y: 0, scale: 1, duration: 0.4, ease: "power3.out"}}, {s});')
        T.append(f'tl.fromTo("#b{k}p", {{opacity: 0, scale: 0.3}}, {{opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.2)"}}, {pa - 0.05});')
        for j, at in enumerate(its):   # البند باين باهت من الأول، وبينور وينط وهو بيتقال
            T.append(f'tl.fromTo("#b{k}i{j}", {{opacity: 0.32}}, {{opacity: 1, duration: 0.15}}, {at - 0.05});')
            T.append(f'tl.fromTo("#b{k}i{j}", {{scale: 1}}, {{scale: 1.08, duration: 0.12, yoyo: true, repeat: 1, ease: "power2.out"}}, {at - 0.05});')
            T.append(f'tl.fromTo("#b{k}i{j} i", {{background: "#555"}}, {{background: "#00843D", duration: 0.1}}, {at - 0.05});')
    # الختام
    s, a2, a3 = ed
    clip("end", s, END, '<div class="scrim"></div><div class="end"><div class="card" id="ec"><div class="stripe"></div>'
         '<div class="t1">عروض اليوم الوطني</div><div class="t2" id="e2">لين 20 ديسمبر</div><div class="cta" id="e3">احجز الحين</div>'
         '<div class="ph">052 4299 951</div><div class="phs">رقم اتصال + واتساب</div><img src="assets/logo.jpg" alt="logo"></div></div>')
    T += [f'tl.fromTo("#ec", {{y: 120, scale: 0.92}}, {{y: 0, scale: 1, duration: 0.4, ease: "power3.out"}}, {s});',
          f'tl.fromTo("#e2", {{opacity: 0, scale: 0.5}}, {{opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)"}}, {a2 - 0.05});',
          f'tl.fromTo("#e3", {{opacity: 0, scale: 0.5}}, {{opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)"}}, {a3 - 0.05});']
    # الكابشن (برّه الأقسام اللي ليها كارت)
    n = 0
    for cd in caps["cards"]:
        cs, ce = cd["s"], cd["e"]
        if any(cs < b1 - 0.05 and ce > b0 + 0.05 for b0, b1 in busy): continue
        sp = " ".join(f'<span id="c{n}w{j}">{E(x["t"])}</span>' for j, x in enumerate(cd["w"]))
        H.append(f'<div id="c{n}" class="clip cap" data-start="{round(cs, 3)}" data-duration="{round(ce - cs, 3)}" data-track-index="2"><div class="t fit">{sp}</div></div>')
        T.append(f'tl.fromTo("#c{n} .t", {{opacity: 0, y: 20}}, {{opacity: 1, y: 0, duration: 0.12}}, {round(cs, 3)});')
        for j, x in enumerate(cd["w"]):
            T.append(f'tl.set("#c{n}w{j}", {{color: "#F5C842"}}, {round(x["s"], 3)}); tl.set("#c{n}w{j}", {{color: "#FFFFFF"}}, {round(min(x["e"] + 0.05, ce), 3)});')
        n += 1
    page = f"""<!doctype html>
<!-- {ad} · STYLE 2 «Offer Board» — generated by CREATOR/_style2.py: edit there and re-run. -->
<html lang="ar" dir="rtl" data-resolution="portrait">
<head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>{CSS}</style></head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{END}" data-width="1080" data-height="1920" data-fps="30" data-layout-allow-overflow data-layout-allow-overlap>
<video id="bg" class="clip" src="assets/clean.mp4" muted playsinline data-start="0" data-duration="{END}" data-track-index="0"></video>
<div id="ribbon" class="clip" data-start="0" data-duration="{END}" data-track-index="3"><div class="in"><span class="flag"></span><span>عرض اليوم الوطني</span><span>·</span><b>لين 20 ديسمبر</b></div></div>
{chr(10).join(H)}
</div>
<script>
const tw = el => {{ const r = document.createRange(); r.selectNodeContents(el); return r.getBoundingClientRect().width; }};
document.querySelectorAll(".fit").forEach(el => {{ const max = (el.closest(".it") ? 370 : 940); let fs = parseFloat(getComputedStyle(el).fontSize);
  while (tw(el) > max && fs > 24) {{ fs -= 2; el.style.fontSize = fs + "px"; }} }});
const tl = gsap.timeline({{ paused: true }}), VC = {{ v: 0 }};
{chr(10).join(T)}
window.__timelines["main"] = tl;
</script></body></html>"""
    open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(page)
    print(f"✅ {ad}: style2/index.html · END {END}s · {n} كابشن")

for ad in sys.argv[1:] or list(AD): build(ad)
