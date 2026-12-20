#!/usr/bin/env python3
"""promotion.rubiworkshop.com builder.

Reads data/promotions.json and writes index.html, sitemap.xml and the asset version stamp.
Promotions with "active": false, or whose "end" date (Korea time) has passed, are left out.

    python3 tools/build.py           build
    python3 tools/build.py --check   only report whether index.html is up to date
"""
import datetime as dt
import hashlib
import json
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GA_ID = "G-JL1KFMCJLL"
KST = dt.timezone(dt.timedelta(hours=9))


def e(s):
    return escape(str(s), quote=True)


def today_kst():
    return dt.datetime.now(KST).date()


def end_label(end):
    if not end:
        return "상시 진행"
    d = dt.date.fromisoformat(end)
    return f"{d.month}월 {d.day}일 마감"


def asset_version():
    h = hashlib.sha1()
    for p in ("assets/site.css", "assets/site.js"):
        h.update((ROOT / p).read_bytes())
    return h.hexdigest()[:8]


def running(promos, today):
    out = []
    for p in promos:
        if not p.get("active", True):
            continue
        if p.get("end") and dt.date.fromisoformat(p["end"]) < today:
            continue
        if p.get("start") and dt.date.fromisoformat(p["start"]) > today:
            continue
        out.append(p)
    return out


def image_tag(img, first):
    attrs = [f'src="{e(img["src"])}"', f'alt="{e(img["alt"])}"']
    if img.get("w") and img.get("h"):
        attrs.append(f'width="{img["w"]}" height="{img["h"]}"')
    if img.get("pos"):
        attrs.append(f'style="object-position:{e(img["pos"])}"')
    attrs.append('fetchpriority="high"' if first else 'loading="lazy"')
    attrs.append('decoding="async"')
    if img["src"].startswith("http"):
        attrs.append('referrerpolicy="no-referrer"')
    return "<img " + " ".join(attrs) + ">"


def link_attrs(href, pid):
    ext = href.startswith("http")
    return f'href="{e(href)}" data-promo="{e(pid)}"' + (' target="_blank" rel="noopener"' if ext else "")


def banner(p, n, first):
    pid = p["id"]
    b = p["benefit"]
    meta = "".join(f"<dt>{e(k)}</dt><dd>{e(v)}</dd>" for k, v in p.get("meta", []))
    acts = "".join(
        f'<a class="btn{" solid" if a.get("solid") else ""}" {link_attrs(a["href"], pid)}>{e(a["label"])}</a>'
        for a in p.get("actions", [])
    )
    terms = ""
    if p.get("terms"):
        terms = ('<details class="terms"><summary>유의사항</summary><ul>'
                 + "".join(f"<li>{e(t)}</li>" for t in p["terms"]) + "</ul></details>")
    lab = end_label(p.get("end"))
    end_attr = f' data-end="{e(p["end"])}"' if p.get("end") else ""
    return f"""
    <article class="bn" id="{e(pid)}"{end_attr} aria-labelledby="{e(pid)}-t">
      <figure class="plate">{image_tag(p["image"], first)}</figure>
      <div class="bn-body">
        <div>
          <div class="bn-top">
            <p class="bn-n">{n:02d}<span>{e(p["label"])}</span></p>
            <span class="st" data-label="{e(lab)}">{e(lab)}</span>
          </div>
          <h2 id="{e(pid)}-t">{e(p["title"])}<span class="sub">{e(p["titleKo"])}</span></h2>
          <p class="desc">{e(p["desc"])}</p>
        </div>
        <div>
          <div class="benefit"><div class="big">{e(b["value"])}<small>{e(b["unit"])}</small></div><div class="k">{e(b["label"])}</div></div>
          <dl class="meta">{meta}</dl>
          <div class="acts">{acts}</div>
          {terms}
        </div>
      </div>
    </article>"""


def index_row(p, n):
    lab = end_label(p.get("end"))
    return (f'<li data-for="{e(p["id"])}"><a href="#{e(p["id"])}" data-promo="{e(p["id"])}">'
            f'<span class="n">{n:02d}</span><span class="t">{e(p.get("summary") or p["titleKo"])}</span>'
            f'<span class="s">{e(lab)}</span></a></li>')


def jsonld(site, promos):
    url = site["url"]
    data = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebPage",
                "@id": url + "#webpage",
                "url": url,
                "name": site["title"],
                "description": site["description"],
                "inLanguage": "ko-KR",
                "publisher": {"@id": "https://rubiworkshop.com/#store"},
                "primaryImageOfPage": {"@type": "ImageObject", "url": site["ogImage"]},
                "mainEntity": {"@id": url + "#promotions"},
            },
            {
                "@type": "ItemList",
                "@id": url + "#promotions",
                "name": "루비워크샵 진행 중인 프로모션",
                "numberOfItems": len(promos),
                "itemListElement": [
                    {"@type": "ListItem", "position": i + 1, "name": f'{p["title"]}, {p["titleKo"]}', "url": url + "#" + p["id"]}
                    for i, p in enumerate(promos)
                ],
            },
            {
                "@type": "BicycleStore",
                "@id": "https://rubiworkshop.com/#store",
                "name": "루비워크샵",
                "alternateName": "Rubi Workshop",
                "url": "https://rubiworkshop.com/",
                "telephone": "1551-5320",
                "address": {
                    "@type": "PostalAddress",
                    "streetAddress": "신반포로 320 루비빌딩",
                    "addressLocality": "서초구",
                    "addressRegion": "서울",
                    "addressCountry": "KR",
                },
            },
        ],
    }
    return json.dumps(data, ensure_ascii=False, indent=1)


def page(site, promos, ver):
    url = site["url"]
    rows = "\n        ".join(index_row(p, i + 1) for i, p in enumerate(promos))
    banners = "".join(banner(p, i + 1, i == 0) for i, p in enumerate(promos))
    count = len(promos)
    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<!-- 이 파일은 tools/build.py 가 data/promotions.json 으로 만듭니다. 직접 고치지 말고 JSON을 고친 뒤 빌드하세요. -->
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', '{GA_ID}', {{ content_group: 'promotion' }});
</script>
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(site["title"])}</title>
<meta name="description" content="{e(site["description"])}">
<link rel="canonical" href="{e(url)}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#fafaf9">
<!-- 네이버 서치어드바이저, 구글 서치 콘솔 소유 확인 메타 태그는 이 자리에 붙여 넣습니다 -->
<meta property="og:type" content="website">
<meta property="og:site_name" content="루비워크샵">
<meta property="og:locale" content="ko_KR">
<meta property="og:url" content="{e(url)}">
<meta property="og:title" content="{e(site["ogTitle"])}">
<meta property="og:description" content="{e(site["ogDescription"])}">
<meta property="og:image" content="{e(site["ogImage"])}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(site["ogImageAlt"])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(site["ogTitle"])}">
<meta name="twitter:description" content="{e(site["ogDescription"])}">
<meta name="twitter:image" content="{e(site["ogImage"])}">
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<link rel="stylesheet" href="/assets/site.css?v={ver}">
<script type="application/ld+json">
{jsonld(site, promos)}
</script>
</head>
<body>
<a class="skip" href="#main">본문으로 건너뛰기</a>

<header class="top">
  <div class="wrap">
    <a class="logo" href="/" aria-label="루비워크샵 Promotion">
      <span class="logo-word">Rubi Workshop</span>
      <span class="logo-sub">Promotion</span>
    </a>
    <nav class="gnav-top" aria-label="사이트">
      <a href="/" aria-current="page">프로모션</a>
      <a href="https://bike.rubiworkshop.com/">Bikes</a>
      <a href="https://rubiworkshop.com" class="opt">rubiworkshop.com</a>
    </nav>
  </div>
</header>

<main id="main">
  <section class="wrap intro">
    <div>
      <p class="eyebrow badge">{e(site["eyebrow"])} <b>{e(site["monthLabel"])}</b></p>
      <h1>{e(site["heading"])}<span class="sub">{e(site["headingKo"])}</span></h1>
    </div>
    <div>
      <p class="desc">{e(site["intro"])}</p>
    </div>
  </section>

  <nav class="wrap" aria-label="진행 중인 프로모션 {count}개">
    <ol class="idx">
        {rows}
    </ol>
  </nav>

  <div class="wrap banners" style="margin-top:56px">{banners}
    <p class="empty"{"" if not promos else " hidden"}>지금은 진행 중인 프로모션이 없습니다. 새 프로모션은 루비워크샵 인스타그램 @rubi.workshop에서 가장 먼저 알려 드립니다.</p>
  </div>

  <div class="band">
    <div class="wrap">
      <p>프로모션 적용이나 사용 방법이 궁금하시면 카카오톡 채널로 편하게 물어봐 주세요.</p>
      <a class="link" href="{e(site["consult"])}" data-promo="consult" target="_blank" rel="noopener">카카오톡으로 문의하기</a>
    </div>
  </div>
</main>

<footer>
  <div class="wrap">
    <div><p class="eyebrow">루비워크샵</p><p>서울시 서초구 신반포로 320 루비빌딩</p></div>
    <div><p class="eyebrow">상담</p><p style="user-select:all">1551-5320</p><p>월~금 12:00~19:00, 토 10:00~15:30</p></div>
    <div><p class="eyebrow">Online</p><p><a href="https://rubiworkshop.com" target="_blank" rel="noopener">rubiworkshop.com</a></p><p><a href="https://instagram.com/rubi.workshop" target="_blank" rel="noopener">@rubi.workshop</a></p></div>
    <div class="copy">Founded in 2015, Seoul · Ride Tastefully · Rubi Company</div>
  </div>
</footer>

<script src="/assets/site.js?v={ver}" defer></script>
</body>
</html>
"""


def sitemap(site, today):
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">
  <url>
    <loc>{e(site["url"])}</loc>
    <lastmod>{today.isoformat()}</lastmod>
    <changefreq>weekly</changefreq>
    <image:image><image:loc>{e(site["ogImage"])}</image:loc></image:image>
  </url>
</urlset>
"""


def main():
    data = json.loads((ROOT / "data/promotions.json").read_text(encoding="utf-8"))
    site = data["site"]
    today = today_kst()
    promos = running(data["promotions"], today)
    html = page(site, promos, asset_version())
    out = ROOT / "index.html"
    if "--check" in sys.argv:
        ok = out.exists() and out.read_text(encoding="utf-8") == html
        print("up to date" if ok else "index.html needs a rebuild")
        sys.exit(0 if ok else 1)
    out.write_text(html, encoding="utf-8")
    (ROOT / "sitemap.xml").write_text(sitemap(site, today), encoding="utf-8")
    print(f"index.html: {len(promos)} promotions ({', '.join(p['id'] for p in promos)})")


if __name__ == "__main__":
    main()
