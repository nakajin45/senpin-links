#!/usr/bin/env python3
"""Generate SEO article pages for 日本選品情報局 from articles-data/*.json.

Usage: python3 gen_article.py
Outputs: articles/<slug>.html, articles/index.html, sitemap.xml, robots.txt
"""
import json, glob, os, html, datetime

BASE = "https://nakajin45.github.io/senpin-links"
HERE = os.path.dirname(os.path.abspath(__file__))

CSS = """
  * { margin:0; padding:0; box-sizing:border-box; }
  body { font-family:-apple-system,"PingFang TC","Microsoft JhengHei",sans-serif; background:#f7f5f2; color:#222; line-height:1.85; }
  header { background:#14213d; color:#fff; padding:24px 20px 18px; text-align:center; }
  header a { color:#fff; text-decoration:none; }
  header h1.site { font-size:20px; letter-spacing:2px; }
  header p { margin-top:6px; font-size:12.5px; color:#fca311; }
  main { max-width:680px; margin:0 auto; padding:18px 16px 30px; }
  .crumb { font-size:12px; color:#888; margin-bottom:10px; }
  .crumb a { color:#888; }
  article { background:#fff; border-radius:14px; padding:22px 20px; box-shadow:0 1px 4px rgba(0,0,0,.07); }
  article h1 { font-size:21px; line-height:1.5; margin-bottom:8px; }
  .asof { font-size:12px; color:#888; margin-bottom:14px; }
  article h2 { font-size:17px; margin:22px 0 8px; padding-left:10px; border-left:4px solid #fca311; }
  article p { font-size:14.5px; margin-bottom:10px; }
  article ul { font-size:14.5px; margin:0 0 10px 20px; }
  .facts { background:#f2f4f8; border-radius:10px; padding:14px 16px; margin:14px 0; }
  .facts div { font-size:14px; padding:3px 0; }
  .facts b { color:#14213d; }
  .cta { background:#14213d; border-radius:12px; padding:18px; margin:24px 0 6px; text-align:center; }
  .cta p { color:#fff; font-size:14.5px; margin-bottom:12px; }
  .cta a { display:block; background:#fca311; color:#14213d; text-decoration:none; font-weight:700; font-size:15.5px; padding:12px; border-radius:10px; }
  .faq dt { font-weight:700; font-size:14.5px; margin-top:12px; }
  .faq dd { font-size:14.5px; margin:2px 0 0 0; }
  footer { text-align:center; font-size:12px; color:#888; padding:0 20px 34px; line-height:1.8; }
  footer a { color:#888; }
  .list-card { background:#fff; border-radius:14px; padding:16px; margin-top:12px; box-shadow:0 1px 4px rgba(0,0,0,.07); }
  .list-card a { color:#14213d; text-decoration:none; }
  .list-card h2 { font-size:16px; line-height:1.5; }
  .list-card p { font-size:13px; color:#555; margin-top:4px; }
"""

def esc(s): return html.escape(str(s), quote=True)

def article_page(a):
    slug = a["slug"]
    url = f"{BASE}/articles/{slug}.html"
    facts = "\n".join(f"      <div><b>{esc(k)}：</b>{esc(v)}</div>" for k, v in a["facts"])
    secs = []
    for s in a["sections"]:
        h = f'    <h2>{esc(s["heading"])}</h2>\n'
        body = ""
        for p in s.get("paragraphs", []):
            body += f"    <p>{esc(p)}</p>\n"
        if s.get("list"):
            body += "    <ul>\n" + "\n".join(f"      <li>{esc(i)}</li>" for i in s["list"]) + "\n    </ul>\n"
        secs.append(h + body)
    faq_html = ""
    if a.get("faq"):
        items = "\n".join(f"      <dt>Q：{esc(f['q'])}</dt>\n      <dd>{esc(f['a'])}</dd>" for f in a["faq"])
        faq_html = f'    <h2>常見問題</h2>\n    <dl class="faq">\n{items}\n    </dl>\n'
    ld = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": a["h1"],
        "description": a["description"],
        "datePublished": a["date_published"],
        "author": {"@type": "Organization", "name": "日本選品情報局"},
        "mainEntityOfPage": url,
    }
    if a.get("faq"):
        ld2 = {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": f["q"],
                            "acceptedAnswer": {"@type": "Answer", "text": f["a"]}} for f in a["faq"]],
        }
        ld_json = json.dumps(ld, ensure_ascii=False) + "</script>\n<script type=\"application/ld+json\">" + json.dumps(ld2, ensure_ascii=False)
    else:
        ld_json = json.dumps(ld, ensure_ascii=False)
    intro = "\n".join(f"    <p>{esc(p)}</p>" for p in a["intro"])
    return f"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(a['title'])}</title>
<meta name="description" content="{esc(a['description'])}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article">
<meta property="og:title" content="{esc(a['title'])}">
<meta property="og:description" content="{esc(a['description'])}">
<meta property="og:url" content="{url}">
<script type="application/ld+json">{ld_json}</script>
<style>{CSS}</style>
</head>
<body>
<header>
  <a href="{BASE}/tw.html"><h1 class="site">日本選品情報局</h1></a>
  <p>日本最新商品・限定款選品情報</p>
</header>
<main>
  <p class="crumb"><a href="{BASE}/tw.html">完整版一覽</a> ＞ <a href="{BASE}/articles/">選品文章</a> ＞ No.{a['no']}</p>
  <article>
    <h1>{esc(a['h1'])}</h1>
    <p class="asof">情報截至：{esc(a['date_asof'])}（日本時間）</p>
{intro}
    <div class="facts">
{facts}
    </div>
{''.join(secs)}{faq_html}    <div class="cta">
      <p>{esc(a['cta']['text'])}</p>
      <a href="{esc(a['cta']['url'])}">{esc(a['cta']['button'])}</a>
    </div>
  </article>
</main>
<footer>
  <a href="{BASE}/articles/">選品文章一覽</a>｜<a href="{BASE}/tw.html">完整版一覽</a><br>
  日本選品情報局
</footer>
</body>
</html>
"""

def main():
    os.makedirs(os.path.join(HERE, "articles"), exist_ok=True)
    articles = []
    for path in sorted(glob.glob(os.path.join(HERE, "articles-data", "*.json"))):
        with open(path, encoding="utf-8") as f:
            a = json.load(f)
        articles.append(a)
        with open(os.path.join(HERE, "articles", a["slug"] + ".html"), "w", encoding="utf-8") as f:
            f.write(article_page(a))
        print("wrote articles/%s.html" % a["slug"])
    articles.sort(key=lambda x: x["no"], reverse=True)
    cards = "\n".join(
        f'    <section class="list-card"><a href="{BASE}/articles/{a["slug"]}.html">'
        f'<h2>{esc(a["h1"])}</h2><p>{esc(a["description"])}</p></a></section>' for a in articles)
    index = f"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>選品文章一覽｜日本選品情報局</title>
<meta name="description" content="日本最新商品・限定款的發售日、價格與購買通路整理文章一覽。">
<link rel="canonical" href="{BASE}/articles/">
<style>{CSS}</style>
</head>
<body>
<header>
  <a href="{BASE}/tw.html"><h1 class="site">日本選品情報局</h1></a>
  <p>日本最新商品・限定款選品情報</p>
</header>
<main>
{cards}
</main>
<footer><a href="{BASE}/tw.html">完整版一覽</a><br>日本選品情報局</footer>
</body>
</html>
"""
    with open(os.path.join(HERE, "articles", "index.html"), "w", encoding="utf-8") as f:
        f.write(index)
    urls = [f"{BASE}/tw.html", f"{BASE}/articles/"] + [f"{BASE}/articles/{a['slug']}.html" for a in articles]
    today = datetime.date.today().isoformat()
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        sm.append(f"  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>")
    sm.append("</urlset>")
    with open(os.path.join(HERE, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write("\n".join(sm) + "\n")
    with open(os.path.join(HERE, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    print("wrote articles/index.html, sitemap.xml, robots.txt (%d articles)" % len(articles))

if __name__ == "__main__":
    main()
