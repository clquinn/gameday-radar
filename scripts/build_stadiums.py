#!/usr/bin/env python3
"""Build the stadium guide pages from scripts/stadiums_data.py.

    python3 scripts/build_stadiums.py

Writes stadiums/<slug>/index.html for each stadium, the /stadiums/ list page,
and the STADIUM_GUIDES list in index.html (so the app shows a guide button
on games at those stadiums). SoFi's page is hand-written and is left alone.
"""
import html, os, re, sys, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import stadiums_data as D  # noqa: E402
import stadiums_college as DC  # noqa: E402
D.COORDS.update(getattr(DC, 'COORDS', {}))
D.PHOTOS.update(getattr(DC, 'PHOTOS', {}))

LICENSE_URLS = {
    "CC BY-SA 4.0": "https://creativecommons.org/licenses/by-sa/4.0/",
    "CC BY-SA 2.0": "https://creativecommons.org/licenses/by-sa/2.0/",
    "CC BY 4.0": "https://creativecommons.org/licenses/by/4.0/",
    "CC BY 3.0": "https://creativecommons.org/licenses/by/3.0/",
    "CC BY 2.0": "https://creativecommons.org/licenses/by/2.0/",
    "CC0": "https://creativecommons.org/publicdomain/zero/1.0/",
}

# The hand-written SoFi page is listed too, so the list page and the app include it.
SOFI = dict(slug="sofi", name="SoFi Stadium", match=r"sofi stadium",
            teams="Home of the Los Angeles Rams and Los Angeles Chargers",
            address="1001 Stadium Dr, Inglewood, CA 90301")

esc = html.escape

BACKBAR = """<nav class="backbar"><a class="back" href="/" data-back>‹ Back to games</a>{extra}</nav>"""
BACKJS = """<script>
// Back to games: return to the app screen you came from (keeps your place); otherwise open the app.
document.querySelectorAll('[data-back]').forEach(function(a){a.addEventListener('click',function(e){
  try{var r=document.referrer&&new URL(document.referrer);
    if(r&&r.origin===location.origin&&!/^\\/stadiums\\//.test(r.pathname)&&history.length>1){e.preventDefault();history.back();}}catch(_){}
});});
</script>"""

FAVJS = """<script>
// My stadiums: tap the star to save a stadium on this device. Saved ones go to the top of the stadium list.
(function(){
  var KEY='gdr_fav_stadiums';
  function load(){try{var v=JSON.parse(localStorage.getItem(KEY)||'[]');return Array.isArray(v)?v:[];}catch(_){return [];}}
  function save(a){try{localStorage.setItem(KEY,JSON.stringify(a));}catch(_){}}
  function paint(){
    var f=load();
    document.querySelectorAll('[data-fav]').forEach(function(b){
      var on=f.indexOf(b.getAttribute('data-fav'))>=0;
      b.setAttribute('aria-pressed',on?'true':'false');b.classList.toggle('on',on);
      var st=b.querySelector('.st');if(st)st.textContent=on?'\\u2605':'\\u2606';
      var l=b.querySelector('.lbl');if(l)l.textContent=on?'In my stadiums':'Add to my stadiums';
      if(!l)b.setAttribute('aria-label',(on?'Remove ':'Add ')+b.getAttribute('data-name')+(on?' from':' to')+' my stadiums');
    });
    var box=document.getElementById('myfavs');
    if(box){
      var list=box.querySelector('.slist');list.innerHTML='';
      f.forEach(function(slug){
        var row=document.querySelector('.allrows .srow[data-slug="'+slug+'"]');
        if(row)list.appendChild(row.cloneNode(true));
      });
      box.hidden=!list.children.length;
    }
  }
  document.addEventListener('click',function(e){
    var b=e.target.closest&&e.target.closest('[data-fav]');if(!b)return;
    e.preventDefault();var slug=b.getAttribute('data-fav'),f=load(),i=f.indexOf(slug);
    if(i>=0)f.splice(i,1);else f.push(slug);save(f);paint();
  });
  paint();
})();
</script>"""


def li(items):
    return "<ul>\n" + "".join(f"  <li>{x}</li>\n" for x in items) + "</ul>\n"


def cards(rows, cls):
    out = '<div class="spots">\n'
    for emoji, name, kind, desc in rows:
        out += (f'  <div class="spot {cls}"><div class="sthumb" aria-hidden="true">{emoji}</div>'
                f'<div class="sbody"><b>{esc(name)}</b><span>{esc(kind)}</span><p>{esc(desc)}</p></div></div>\n')
    return out + "</div>\n"


def page(s):
    name, slug = s["name"], s["slug"]
    co = D.COORDS.get(s["key"])
    p = D.PHOTOS.get(s["key"])
    city = s["address"].split(",")[-2].strip()
    q = urllib.parse.quote_plus(f'{name}, {s["address"]}')
    if co:
        lat, lon = co
        bbox = f"{lon-0.0165:.4f}%2C{lat-0.0095:.4f}%2C{lon+0.0165:.4f}%2C{lat+0.0095:.4f}"
        map_src = f"https://www.openstreetmap.org/export/embed.html?bbox={bbox}&amp;layer=mapnik&amp;marker={lat}%2C{lon}"
    else:  # no map point yet: Google's keyless embed, found by name and address
        map_src = f"https://maps.google.com/maps?q={q}&amp;z=15&amp;output=embed"
    photo_html = ""
    if p:
        lic = p["license"]
        lic_html = (f'<a href="{LICENSE_URLS[lic]}" target="_blank" rel="noopener">{lic}</a>'
                    if lic in LICENSE_URLS else esc(lic.lower() if lic == "Public domain" else lic))
        photo_html = f"""<figure class="hero-photo">
  <img src="{p["src"]}" alt="{esc(name)} in {esc(city)}" loading="eager" width="{p["w"]}" height="{p["h"]}">
  <figcaption>Photo: <a href="{p["page"]}" target="_blank" rel="noopener">{esc(p["author"])}</a>, {lic_html}, via Wikimedia Commons</figcaption>
</figure>
"""
    body = BACKBAR.format(extra='<a href="/stadiums/">All stadiums</a>') + f"""
<p class="kicker">Stadium guide</p>
<h1>{esc(name)}</h1>
<button type="button" class="favbtn" data-fav="{slug}" data-name="{esc(name)}" aria-pressed="false"><span class="st">☆</span><span class="lbl">Add to my stadiums</span></button>
<p class="lead">{esc(s["address"])} · {esc(s["teams"])}</p>

{photo_html}<iframe class="smap" title="Map of {esc(name)}" loading="lazy"
  src="{map_src}"></iframe>
<div class="sbtns">
  <a class="sbtn" href="https://www.google.com/maps/dir/?api=1&amp;destination={q}" target="_blank" rel="noopener">🧭<span>Directions to the stadium<small>Opens in your maps app</small></span><span class="go">›</span></a>
</div>

<div class="tipbox">
  <b>💡 Our top tip</b>
  {s["tip"]}
</div>

<h2>Getting there</h2>
<h3>🅿️ Parking</h3>
{li(s["parking"])}
<h3>🚕 Uber and Lyft</h3>
{li(s["rideshare"])}"""
    if s["transit"]:
        body += f"<h3>🚆 Public transit</h3>\n{li(s['transit'])}"
    body += f"""
<h2>Seats</h2>
<p>{s["seats"]}</p>
<div class="sbtns">
  <a class="sbtn" href="https://www.google.com/search?q={urllib.parse.quote_plus(name + ' seating chart')}" target="_blank" rel="noopener">🗺️<span>See the seating map<small>Find your section</small></span><span class="go">›</span></a>
</div>
"""
    if s["food"] or s["favs"]:
        body += "\n<h2>Food and drink</h2>\n"
        if s["food"]:
            body += li(s["food"])
        if s["favs"]:
            body += '<h3 class="favs">Fan favorites</h3>\n' + cards(s["favs"], "food")
    if s["nearby"]:
        body += "\n<h2>Eat and drink nearby</h2>\n" + cards(s["nearby"], "food")
    if not s["nearby"]:
        more = "the best spots to eat and drink nearby" if (s["food"] or s["favs"]) else "food inside, and the best spots to eat and drink nearby"
        body += f'\n<p class="soon">More for this stadium is on the way: {more}.</p>\n'
    srcs = " · ".join(f'<a href="{esc(u)}" target="_blank" rel="noopener">{esc(t)}</a>' for t, u in s["sources"])
    body += f"""
<p class="updated">Last checked December 2026. Prices and rules change, especially for big games, so check the stadium's own site before you go. Something wrong? <a href="/support#contact">Tell us</a>.</p>
<p class="srcs">Sources: {srcs}</p>"""
    desc = f"{name} game-day guide: directions, parking, rideshare drop-off and pick-up, public transit, seats and food."
    return wrap(f"{name} guide — GameDay Radar", desc, body)


def wrap(title, desc, body):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="theme-color" content="#0b0f14">
<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/icon-180.png">
<link rel="stylesheet" href="/site.css">
</head>
<body>
<header class="nav"><div class="wrap">
  <a class="brand" href="/about"><img src="/icon-192.png" alt=""><span>Game<b>Day</b> <i>Radar</i></span></a>
  <nav><a href="/about">About</a><a href="/support">Support</a><a href="/">Open the app</a></nav>
</div></header>

<main class="wrap doc stadium">
{body}
</main>

<footer><div class="wrap">
  <span>© 2026 GameDay Radar · gamedayradarapp@gmail.com</span>
  <span><a href="/about">About</a><a href="/support">Support</a><a href="/privacy">Privacy</a><a href="/terms">Terms</a></span>
</div></footer>
{BACKJS}
{FAVJS}
</body>
</html>
"""


def list_page(all_s):
    def rows_for(group):
        return "".join(
            f'  <div class="srow" data-slug="{s["slug"]}"><a class="sbtn" href="/stadiums/{s["slug"]}/">🏟️<span>{esc(s["name"])}<small>{esc(s["teams"].replace("Home of the ", ""))} · {esc(s["address"].split(",")[-2].strip())}</small></span><span class="go">›</span></a>'
            f'<button type="button" class="favstar" data-fav="{s["slug"]}" data-name="{esc(s["name"])}" aria-pressed="false" aria-label="Add {esc(s["name"])} to my stadiums"><span class="st">☆</span></button></div>\n'
            for s in sorted((x for x in all_s if x.get("group", "NFL") == group), key=lambda s: s["name"].replace("The ", "")))
    body = BACKBAR.format(extra="") + f"""
<p class="kicker">Stadium guides</p>
<h1>Stadium guides</h1>
<p class="lead">Parking, rideshare spots, public transit, seats and food for every NFL stadium, plus college bowl games and Top 25 teams. Tap the ☆ to put your stadiums at the top.</p>
<section id="myfavs" hidden>
<h2>★ My stadiums</h2>
<div class="sbtns slist"></div>
</section>
<div class="allrows">
<h2>NFL</h2>
<div class="sbtns slist">
{rows_for("NFL")}</div>
<h2>College football</h2>
<div class="sbtns slist">
{rows_for("College")}</div>
</div>
<p class="updated">Something wrong or missing? <a href="/support#contact">Tell us</a>.</p>"""
    return wrap("Stadium guides — GameDay Radar",
                "Game-day guides for every NFL stadium: parking, rideshare, transit, seats and food.", body)


def main():
    for s in D.S + DC.S:
        d = os.path.join(ROOT, "stadiums", s["slug"])
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "index.html"), "w") as f:
            f.write(page(s))
    all_s = [SOFI] + D.S + DC.S
    with open(os.path.join(ROOT, "stadiums", "index.html"), "w") as f:
        f.write(list_page(all_s))
    # The app's guide button: one entry per stadium, matched against ESPN's venue name.
    entries = ",".join(
        "{m:/%s/i,name:%s,url:'/stadiums/%s/'}" % (s["match"].replace("/", r"\/"), repr(s["name"]), s["slug"])
        for s in DC.S + [SOFI] + D.S)  # college first: "Jones AT&T Stadium" must not open the Dallas guide
    p = os.path.join(ROOT, "index.html")
    src = open(p).read()
    new, n = re.subn(r"const STADIUM_GUIDES=\[.*?\];", lambda m: "const STADIUM_GUIDES=[" + entries + "];", src, count=1, flags=re.S)
    if n != 1:
        sys.exit("STADIUM_GUIDES not found in index.html")
    open(p, "w").write(new)
    print(f"Built {len(D.S) + len(DC.S)} stadium pages, the list page, and {len(all_s)} app links.")


if __name__ == "__main__":
    main()
