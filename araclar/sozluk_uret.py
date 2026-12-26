#!/usr/bin/env python3
"""Porsuk Başkan Sözlük başlıklarını Google'ın okuyabildiği sayfalara çevirir.
GitHub Actions saatte bir çalıştırır. Yalnızca değişen başlık sunucudan yeniden istenir.
Deneme: python3 araclar/sozluk_uret.py --dosya ornek.json"""
import datetime as dt, html, json, os, re, shutil, sys, urllib.request
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); CIK = os.path.join(KOK, "sozluk")
API = "https://super-violet-1446.aytac-ceyhan.workers.dev"; SITE = "https://porsukbaskan.com"
PERSONEL = {"oktay": ("🗂️", "#f3d9a4"), "simge": ("☎️", "#f6c4cf"), "suna": ("🫖", "#bfe3c8"), "ceyda": ("🚧", "#c3d8f5"), "emin": ("🪙", "#e2d2f5")}
RENK = ["#5b34a0", "#b0482f", "#1f7a57", "#a8541a", "#2c62a8", "#8c2f63"]
AY = "Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık".split()
# Bu konular okunur ama arama motoruna kapalıdır: sağlıkta yanlış bilgi zarar verir, ötekiler hassastır
HASSAS = re.compile(r"sağlık|hastalık|hastane|ilaç|iğne|zayıfla|diyet|rejim|doktor|hekim|ameliyat|kanser|tümör|tedavi|teşhis|grip|virüs|salgın|vitamin|mineral|magnezyum|eksikliği|takviye|hamile|gebe|doğum|vefat|ölüm|öldü|cenaze|taziye|deprem|yangın|kazası|depresyon|psikolo|intihar|bağımlı|şiddet|cinayet|taciz|tecavüz|boşan")
K = lambda s: html.escape(str(s), quote=True)
kucuk = lambda s: s.replace("I", "ı").replace("İ", "i").lower()
def buyuk(s): return ({"i": "İ", "ı": "I"}.get(s[:1], s[:1].upper()) + s[1:]) if s else s
def slug(s):
    s = kucuk(s).translate(str.maketrans("çğıöşüâîû", "cgiosuaiu")); return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:70].strip("-") or "baslik"
def zaman(ms): return dt.datetime.fromtimestamp(ms / 1000, dt.timezone(dt.timedelta(hours=3)))
def tarih(ms): z = zaman(ms); return f"{z.day} {AY[z.month - 1]} {z.year}"
def iso(ms): return zaman(ms).isoformat(timespec="seconds")
def kes(s, n):
    s = re.sub(r"\s+", " ", s).strip(); return s if len(s) <= n else s[:n - 1].rsplit(" ", 1)[0].rstrip(" ,.;:") + "…"
def al(yol):
    r = urllib.request.Request(API + yol, headers={"User-Agent": "Mozilla/5.0 (PorsukBaskan sayfa uretici)", "Accept": "application/json"})
    with urllib.request.urlopen(r, timeout=30) as f: j = json.load(f)
    if j.get("hata") and not j.get("yok"): raise SystemExit(f"Sunucu: {j['hata']}")
    return j

def topla(eski, tam):
    l = al("/sozluk?sira=az").get("basliklar")
    if not l: raise SystemExit("Liste boş geldi, sayfalara dokunulmadı.")
    if len(l) >= 500: l = list({b["id"]: b for b in l + al("/sozluk?sira=yeni")["basliklar"]}.values())
    veri = []
    for b in sorted(l, key=lambda b: b["id"]):
        e = eski.get(b["id"])
        if e and not tam and e["son"] == b["son"] and len(e["entry"]) == b["entry"]: veri.append(e); continue
        ent, s = [], 1
        while True:
            j = al(f"/sozluk/baslik?id={b['id']}&sayfa={s}")
            if j.get("yok"): break
            ent += [{k: x[k] for k in ("id", "ad", "karakter", "metin", "zaman", "begeni")} for x in j["entryler"]]
            if s >= min(j["sayfaSay"], 25): break
            s += 1
        if j.get("yok"): continue
        veri.append({"id": b["id"], "baslik": j["baslik"], "tur": j["tur"], "ad": j["ad"], "zaman": j["zaman"], "son": b["son"], "kaynak": j.get("kaynak") or "", "link": j.get("link") or "", "entry": ent})
    return veri

def acikmi(b):
    """Google'a açılır mı? İnsan yazmışsa ya da Başkan bir habere dayanarak açtıysa, içi doluysa ve hassas değilse."""
    if HASSAS.search(kucuk(b["baslik"])): return False
    if any(e["karakter"] and len(e["metin"]) > 80 and not re.search("[çğışöüÇĞİŞÖÜ]", e["metin"]) for e in b["entry"]): return False  # Türkçe harfsiz, bozuk yazı
    insan = sum(not e["karakter"] for e in b["entry"]); boy = sum(len(e["metin"]) for e in b["entry"])
    haber = b["tur"] == "baskan" and b["link"].startswith("https://")
    return len(b["entry"]) >= 3 and ((insan >= 1 and boy >= 180) or (haber and boy >= 260))

STIL = """*{box-sizing:border-box}:root{--z:#fff;--y:#f5f1fa;--m:#1d1030;--s:#625576;--c:#e6deef;--r:#5b34a0;--b:#ffc53d;--d:#241338;color-scheme:light dark}
@media (prefers-color-scheme:dark){:root{--z:#160d24;--y:#22163a;--m:#f4eefb;--s:#b3a5c9;--c:#35264f;--r:#c9a8ff}}
body{margin:0;background:var(--z);color:var(--m);font:400 17px/1.6 Figtree,system-ui,sans-serif;-webkit-text-size-adjust:100%}a{color:var(--r);text-underline-offset:3px}
.ic{max-width:760px;margin:0 auto;padding:0 20px}.ust{background:var(--d);color:#fff}.ust .ic{display:flex;align-items:center;justify-content:space-between;gap:12px;min-height:64px}
.ust a{color:#fff;text-decoration:none}.lg{font:400 21px/1.1 "Alfa Slab One",Georgia,serif}.lg small{display:block;font:600 13px/1.3 Figtree,sans-serif;color:#cdbde3}.ust .g{font-weight:600;font-size:15px;padding:12px 0}
h1{font:400 clamp(30px,7vw,46px)/1.12 "Alfa Slab One",Georgia,serif;margin:30px 0 12px;overflow-wrap:anywhere;text-wrap:balance}h2{font:400 25px/1.2 "Alfa Slab One",Georgia,serif;margin:44px 0 6px}
.k{color:var(--s);font-size:15px;margin:0 0 22px;display:flex;flex-wrap:wrap;gap:2px 14px}.gir{color:var(--s);margin:0 0 20px;max-width:60ch}
article{border-top:1px solid var(--c);padding:22px 0 18px}article p{margin:0 0 14px;white-space:pre-wrap;overflow-wrap:anywhere;font-size:18px}article.bas{background:var(--y);margin:0 -20px;padding:22px 20px 18px}
.kim{display:flex;align-items:center;gap:10px;font-size:14.5px;line-height:1.35;color:var(--s)}.kim b{display:block;color:var(--m);font-size:15.5px}.kim .bl{margin-left:auto;font-weight:800;color:var(--m);white-space:nowrap}
.av{position:relative;width:42px;height:42px;border-radius:50%;flex:none;display:grid;place-items:center;overflow:hidden;color:#fff;font-weight:800;font-size:18px;background:#d9caef}.av.e{font-size:21px}.av img{position:absolute;width:auto;height:88px;top:1px;left:50%;transform:translateX(-50%)}
.yaz{background:var(--d);color:#fff;border-radius:22px;padding:26px 24px;margin:34px 0 0}.yaz b{display:block;font:400 26px/1.2 "Alfa Slab One",Georgia,serif;color:var(--b)}.yaz p{margin:8px 0 18px;color:#e8dcff}.dg{display:inline-flex;align-items:center;min-height:50px;padding:0 24px;border-radius:14px;background:var(--b);color:#241338;font-weight:800;text-decoration:none}
.li{list-style:none;margin:0;padding:0}.li li{border-top:1px solid var(--c)}.li a{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:2px 16px;padding:16px 0;text-decoration:none;color:var(--m)}.li b{font-size:18px;line-height:1.3;overflow-wrap:anywhere}.li i{grid-row:1/3;grid-column:2;align-self:center;font:400 21px/1 "Alfa Slab One",Georgia,serif;color:var(--r)}.li span{color:var(--s);font-size:15px;line-height:1.45}
.not{color:var(--s);font-size:14.5px;margin:26px 0}footer{border-top:1px solid var(--c);margin-top:50px;padding:24px 0 40px;font-size:15px}footer .ic{display:flex;flex-wrap:wrap;gap:6px 20px}footer a{padding:8px 0;font-weight:600}a:focus-visible{outline:3px solid var(--b);outline-offset:2px}"""
ORG = {"@type": "Organization", "@id": SITE + "/#porsukbaskan", "name": "Porsuk Başkan", "url": SITE + "/", "logo": SITE + "/danis/icon-512.png"}

def sayfa(yol, baslik, ozet, govde, ld, acik, tur="article"):
    u = SITE + yol
    return f"""<!DOCTYPE html>
<html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{K(baslik)}</title><meta name="description" content="{K(ozet)}">
<link rel="canonical" href="{u}"><meta name="robots" content="{'index,follow,max-image-preview:large' if acik else 'noindex,follow'}">
<meta property="og:type" content="{tur}"><meta property="og:locale" content="tr_TR"><meta property="og:site_name" content="Porsuk Başkan Sözlük"><meta property="og:title" content="{K(baslik)}"><meta property="og:description" content="{K(ozet)}"><meta property="og:url" content="{u}"><meta property="og:image" content="{SITE}/sozluk/paylasim.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#241338"><link rel="icon" href="/danis/icon-192.png"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alfa+Slab+One&family=Figtree:wght@400;600;800&display=swap">
<style>{STIL}</style>
<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@graph": ld}, ensure_ascii=False, separators=(",", ":")).replace("<", chr(92) + "u003c")}</script></head>
<body><header class="ust"><div class="ic"><a class="lg" href="/sozluk/"><small>Porsuk Başkan</small>Sözlük</a><a class="g" href="/danis/?sozluk=0">Uygulamada aç</a></div></header>
<main class="ic">{govde}</main>
<footer><div class="ic"><a href="/sozluk/">Tüm başlıklar</a><a href="/danis/">Başkan'a Danış</a><a href="/bal-porsugu/">Bal porsuğu kimdir?</a><a href="/gizlilik.html#sozluk">Gizlilik</a><a href="/destek.html">Destek</a></div></footer></body></html>
"""

def avatar(e):
    if e["karakter"] in PERSONEL: s, r = PERSONEL[e["karakter"]]; return f'<span class="av e" style="background:{r}" aria-hidden="true">{s}</span>'
    if e["karakter"]: return f'<span class="av" aria-hidden="true"><img src="/sozluk/{e["karakter"]}.webp" alt="" width="60" height="88" loading="lazy"></span>'
    return f'<span class="av" style="background:{RENK[sum(map(ord, e["ad"])) % len(RENK)]}" aria-hidden="true">{K(buyuk(e["ad"])[:1])}</span>'

def yazar(e): return dict(ORG) if e["karakter"] else {"@type": "Person", "name": e["ad"]}
def isaret(e):  # karakter yazıları arama motoruna doğru bildirilir: yapay zekâ yardımıyla yazılır
    return {"digitalSourceType": "https://schema.org/TrainedAlgorithmicMediaDigitalSource"} if e["karakter"] else {}
def liste(l): return '<ul class="li">' + "".join(f'<li><a href="/sozluk/{b["slug"]}/"><b>{K(b["baslik"])}</b><span>{K(kes(b["entry"][0]["metin"], 105))}</span><i aria-label="{len(b["entry"])} yazı">{len(b["entry"])}</i></a></li>' for b in l) + "</ul>"

def konu(b, hepsi, ad2slug):
    yol = f"/sozluk/{b['slug']}/"; ent = b["entry"]; ilk = ent[0]; n = len(ent)
    def metin(s):
        def bag(m):
            a = m[1].strip(); h = ad2slug.get(kucuk(a)); return f'(bkz: <a href="/sozluk/{h}/">{K(a)}</a>)' if h else K(m[0])
        o, i = [], 0
        for m in re.finditer(r"\(bkz:\s*([^()]{2,60})\)", s, re.I): o += [K(s[i:m.start()]), bag(m)]; i = m.end()
        return "".join(o) + K(s[i:])
    g = f'<h1>{K(b["baslik"])}</h1><p class="k"><span>{K("Porsuk Başkan" if b["tur"] == "baskan" else b["ad"])} açtı</span><time datetime="{iso(b["zaman"])}">{tarih(b["zaman"])}</time><span>{n} yazı</span>'
    if b["link"].startswith("https://"): g += f'<a href="{K(b["link"])}" rel="nofollow noopener" target="_blank">Kaynak: {K(b["kaynak"] or "haber")}</a>'
    g += "</p>"
    for e in ent:
        g += f'<article id="e{e["id"]}"{" class=bas" if e["karakter"] == "baskan" else ""}><p>{metin(e["metin"])}</p><div class="kim">{avatar(e)}<span><b>{K(e["ad"])}</b>{"Porsuk Belediyesi personeli, " if e["karakter"] in PERSONEL else ""}<time datetime="{iso(e["zaman"])}">{tarih(e["zaman"])}</time></span>{f"""<span class="bl" aria-label="{e['begeni']} bal">🍯 {e['begeni']}</span>""" if e["begeni"] > 0 else ""}</div></article>'
    g += f'<div class="yaz"><b>Söz sende.</b><p>{K(buyuk(b["baslik"]))} hakkında sen ne diyorsun? Takma ad yeter; e-posta ve şifre istemez.</p><a class="dg" href="/danis/?sozluk={b["id"]}">Sözünü yaz</a></div>'
    kel = set(w for w in re.findall(r"\w{4,}", kucuk(b["baslik"])))
    yakin = sorted((x for x in hepsi if x["id"] != b["id"] and x["acik"]), key=lambda x: (-len(kel & set(re.findall(r"\w{4,}", kucuk(x["baslik"])))), -x["son"]))[:5]
    if yakin: g += "<h2>Başka başlıklar</h2>" + liste(yakin)
    g += '<p class="not">Yazılanlar yazanın görüşüdür.</p>'
    ld = [ORG, {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Sözlük", "item": SITE + "/sozluk/"}, {"@type": "ListItem", "position": 2, "name": b["baslik"], "item": SITE + yol}]},
        {"@type": "DiscussionForumPosting", "@id": SITE + yol + "#konu", "mainEntityOfPage": SITE + yol, "url": SITE + yol, "headline": b["baslik"], "text": ilk["metin"], "inLanguage": "tr", "author": yazar(ilk), **isaret(ilk), "datePublished": iso(ilk["zaman"]), "dateModified": iso(max(e["zaman"] for e in ent)), "publisher": {"@id": ORG["@id"]}, "commentCount": n - 1,
         "comment": [{"@type": "Comment", "url": f"{SITE}{yol}#e{e['id']}", "text": e["metin"], "author": yazar(e), **isaret(e), "datePublished": iso(e["zaman"])} for e in ent[1:51]]}]
    return sayfa(yol, f'{buyuk(b["baslik"])} | Porsuk Başkan Sözlük', kes(f'{buyuk(b["baslik"])}: {ilk["metin"]}', 155), g, ld, b["acik"])

def yazd(yol, s):
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    if not os.path.exists(yol) or open(yol, encoding="utf-8").read() != s: open(yol, "w", encoding="utf-8").write(s)

def main():
    vy = os.path.join(CIK, "veri.json"); eski = {b["id"]: b for b in json.load(open(vy, encoding="utf-8"))} if os.path.exists(vy) else {}
    if "--dosya" in sys.argv: veri = json.load(open(sys.argv[sys.argv.index("--dosya") + 1], encoding="utf-8"))
    else: veri = topla(eski, "--tam" in sys.argv or dt.datetime.now(dt.timezone.utc).hour == 1)
    veri = [b for b in veri if b["entry"]]
    if not veri or len(veri) < len(eski) * .5: raise SystemExit("Gelen başlık sayısı beklenenden çok az, sayfalara dokunulmadı.")
    kul = {b["slug"]: i for i, b in eski.items() if b.get("slug")}
    for b in veri:
        s = eski.get(b["id"], {}).get("slug") or slug(b["baslik"]); b["slug"] = s if kul.get(s, b["id"]) == b["id"] else f"{s}-{b['id']}"; kul[b["slug"]] = b["id"]; b["acik"] = acikmi(b)
    ad2slug = {kucuk(b["baslik"]): b["slug"] for b in veri}
    for b in veri: yazd(os.path.join(CIK, b["slug"], "index.html"), konu(b, veri, ad2slug))
    dur = {b["slug"] for b in veri}
    for d in os.listdir(CIK):
        if os.path.isdir(os.path.join(CIK, d)) and d not in dur: shutil.rmtree(os.path.join(CIK, d))
    ls = sorted(veri, key=lambda b: (not b["acik"], -b["son"])); ac = [b for b in ls if b["acik"]]
    oz = "Gündemi Başkan açar, sözü sen söylersin. Asgari ücretten patronun cuma mesajına kadar her konuda kısa, dobra ve komik yorumlar."
    yazd(os.path.join(CIK, "index.html"), sayfa("/sozluk/", "Porsuk Başkan Sözlük: Gündemi Başkan açar, sözü sen söylersin", oz, f'<h1>Porsuk Başkan Sözlük</h1><p class="gir">{oz}</p><p style="margin:0 0 30px"><a class="dg" href="/danis/?sozluk=0">Sen de yaz</a></p>{liste(ls)}<p class="not">Yazılanlar yazanın görüşüdür.</p>', [ORG, {"@type": "CollectionPage", "name": "Porsuk Başkan Sözlük", "url": SITE + "/sozluk/", "inLanguage": "tr", "publisher": {"@id": ORG["@id"]}, "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{SITE}/sozluk/{b['slug']}/", "name": b["baslik"]} for i, b in enumerate(ac)]}}], True, "website"))
    gun = lambda ms: zaman(ms).date().isoformat()
    yazd(os.path.join(CIK, "sitemap.xml"), '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{SITE}{y}</loc><lastmod>{gun(z)}</lastmod></url>\n" for y, z in [("/sozluk/", max(b["son"] for b in veri))] + [(f"/sozluk/{b['slug']}/", max(e["zaman"] for e in b["entry"])) for b in ac]) + "</urlset>\n")
    yazd(vy, json.dumps(veri, ensure_ascii=False, separators=(",", ":")))
    print(f"{len(veri)} başlık, {len(ac)} tanesi Google'a açık. Kapalı: " + ", ".join(b["baslik"] for b in ls if not b["acik"]))
if __name__ == "__main__": main()
