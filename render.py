"""Newspaper layout: masthead, lead, three columns, "Also worth a click"."""
from html import escape as e
from urllib.parse import urlencode

FONTS = ("https://fonts.googleapis.com/css2?family=Noto+Serif+SC:wght@400;900&family=Noto+Serif+JP:wght@400;900"
         "&family=Playfair+Display:wght@900&display=swap")
CSS = """
:root{--paper:#f7f3e9;--ink:#171512;--soft:#625c51;--line:#bdb5a4}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font:400 16px/1.7 Georgia,"Noto Serif SC","Songti SC",SimSun,serif}
main{max-width:920px;margin:auto;padding:28px 24px 40px}
a{color:inherit;text-decoration:none}
a:hover h2,a:hover h3,li a:hover b{text-decoration:underline;text-decoration-thickness:2px;text-underline-offset:4px}
a:focus-visible{outline:2px solid var(--ink);outline-offset:4px}
h1,h2,h3{font-family:"Playfair Display","Noto Serif SC","Songti SC",SimSun,serif;font-weight:900;margin:0;text-wrap:pretty}
h1{font-size:clamp(42px,10vw,84px);line-height:1.15;text-align:center;letter-spacing:-.02em}
[lang=ja]{font-family:Georgia,"Noto Serif JP","Yu Mincho",serif}
[lang=ja] h2,[lang=ja] h3{font-family:"Playfair Display","Noto Serif JP","Yu Mincho",serif}
.bar{display:flex;justify-content:space-between;gap:12px;margin:18px 0 24px;padding:7px 0;border-block:1px solid var(--ink);border-top-width:3px;font-size:14px}
.src{margin:12px 0 4px;color:var(--soft);font-size:13px}
p{margin:8px 0 0}
img{display:block;width:100%;object-fit:cover;background:#e6dfcf}
.lead img{aspect-ratio:2/1}
.lead h2{font-size:clamp(28px,5.2vw,46px);line-height:1.25}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:36px;margin-top:28px;padding-top:22px;border-top:1px solid var(--ink)}
.grid article{position:relative;min-width:0}
.grid article+article::before{content:"";position:absolute;inset:0 auto 0 -18px;border-left:1px solid var(--line)}
.grid img{aspect-ratio:3/2}
.grid h3{font-size:21px;line-height:1.4}
.also{margin-top:28px;padding-top:14px;border-top:3px solid var(--ink)}
.also h2{font-size:28px}
.also li{align-items:center;padding:16px 0}
.also li a:first-child{display:flex;align-items:center;justify-content:flex-start;gap:20px;padding:0}
.also .thumb{position:relative;flex:none;display:grid;place-items:center;width:190px;aspect-ratio:3/2;background:#e6dfcf;color:var(--soft);font:900 40px/1 "Playfair Display",Georgia,serif}
.also .thumb img{position:absolute;inset:0;height:100%}
.also .text{flex:1;min-width:0;color:inherit}
.also .text>*{display:block}
.also .src{margin:0 0 2px}
.also b{font-size:20px;line-height:1.4}
.also .sum{margin-top:4px;color:var(--ink);font-size:15px;line-height:1.6}
ul{list-style:none;margin:6px 0 0;padding:0}
li{border-bottom:1px solid var(--line)}
li a{display:flex;justify-content:space-between;align-items:baseline;gap:16px;padding:11px 0}
li span{flex:none;color:var(--soft);font-size:13px}
.save{display:inline-block;margin-top:6px;padding:6px 0;color:var(--soft);font-size:14px}
.save:hover{color:var(--ink);text-decoration:underline}
.lead .sum{font-size:18px}
.grid .sum{font-size:15px}
.why{color:var(--soft);font-size:14px}
.best{margin-left:6px;padding:1px 6px;border:1px solid var(--ink);color:var(--ink);font-size:12px}
li{display:flex;align-items:baseline;gap:18px}
li a:first-child{flex:1;min-width:0}
li .save{flex:none;margin:0}
footer{margin-top:24px;color:var(--soft);font-size:13px}
footer a{text-decoration:underline}
@media(max-width:640px){
main{padding:20px 18px 32px}
.grid{grid-template-columns:1fr;gap:24px}
.grid article+article{padding-top:24px;border-top:1px solid var(--line)}
.grid article+article::before{display:none}
.bar{font-size:12px;white-space:nowrap}
li a{display:block}li span{display:block;margin-top:2px}
.also li{display:block}
.also li a:first-child{align-items:flex-start;gap:14px}
.also .thumb{display:grid;width:112px;margin:4px 0 0}
.also b{font-size:18px}
.also .sum{display:none}
}
@media print{@page{size:A4;margin:10mm}main{padding:0;max-width:none}.lead img{aspect-ratio:3/1}footer{display:none}}
"""


def document(title, body, lang="en"):
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<meta name="referrer" content="no-referrer">
<title>{e(title)}</title>
<link rel="stylesheet" href="{e(FONTS)}">
<style>{CSS}</style>
</head>
<body><main>
{body}
</main></body>
</html>
"""


def _lang(s):
    code = {"en": "en", "zh": "zh-CN", "ja": "ja"}.get(s.get("lang"))
    return f' lang="{code}"' if code else ""


def _save(s, library):
    """Link that opens My Collections with this story filled in."""
    if not library:
        return ""
    story = urlencode({"url": s["url"], "title": s["title"], "description": s["summary"], "cover": s["image"]})
    return (f'<a class="save" href="{e(library)}#save?{e(story)}" target="_blank" rel="noopener" '
            f'aria-label="Save: {e(s["title"])}">♡ Save</a>')


def _story(s, level, library):
    image = f'<img src="{e(s["image"])}" alt="" onerror="this.remove()">' if s["image"] else ""
    best = ' <b class="best">Good for a video</b>' if s.get("best") else ""
    why = f'<p class="why">Why it matters: {e(s["why"])}</p>' if s.get("why") else ""
    return (f'<article{_lang(s)}><a href="{e(s["url"])}">{image}<p class="src">{e(s["source"])}{best}</p>'
            f'<{level}>{e(s["title"])}</{level}><p class="sum">{e(s["summary"])}</p>{why}</a>{_save(s, library)}</article>')


def _more(s, library):
    """A story below the main four: a photo beside its headline. Without a photo, the source's first letter."""
    image = f'<img src="{e(s["image"])}" alt="" loading="lazy" onerror="this.remove()">' if s["image"] else ""
    return (f'<li{_lang(s)}><a href="{e(s["url"])}"><span class="thumb"><i aria-hidden="true">{e(s["source"][:1])}</i>{image}</span>'
            f'<span class="text"><span class="src">{e(s["source"])}</span><b>{e(s["title"])}</b>'
            f'<span class="sum">{e(s["summary"])}</span></span></a>{_save(s, library)}</li>')


def render_page(title, now, stories, note, base, library=""):
    date = f"{now:%A, %B} {now.day}, {now.year}"
    noun = "story" if len(stories) == 1 else "stories"
    parts = [f"<header><h1>{e(title)}</h1><div class=\"bar\"><span>{date}</span>"
             f"<span>{len(stories)} {noun} from your sources</span></div></header>",
             f'<section class="lead">{_story(stories[0], "h2", library)}</section>']
    if stories[1:4]:
        parts.append('<section class="grid">' + "".join(_story(s, "h3", library) for s in stories[1:4]) + "</section>")
    if stories[4:]:
        rows = "".join(_more(s, library) for s in stories[4:])
        parts.append(f'<section class="also"><h2>Also worth a click</h2><ul>{rows}</ul></section>')
    parts.append(f'<footer>{e(note)} <a href="{base}archive/index.html">Past editions</a></footer>')
    return document(title, "\n".join(parts))


def render_archive(title, dates):
    rows = "".join(f'<li><a href="{d}.html"><b>{d}</b></a></li>' for d in dates)
    return document(title, f'<h1>{e(title)}</h1><div class="bar"><span>Past editions</span>'
                           f'<a href="../index.html">Today</a></div><ul>{rows}</ul>')
