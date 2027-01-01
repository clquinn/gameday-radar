// GameDay Radar — news backend
// Serverless function (Vercel). Pulls the latest headlines for a sport from CBS Sports' and Yahoo Sports'
// free public RSS feeds, merges them newest first, and keeps each story's photo and whether it's a video.
// Stories open on the publisher's own site. Cached a few minutes so new stories show up all day.

const FEEDS = {
  nfl: ["cbs:nfl", "yahoo:nfl"],
  nba: ["cbs:nba", "yahoo:nba"],
  mlb: ["cbs:mlb", "yahoo:mlb"],
  nhl: ["cbs:nhl", "yahoo:nhl"],
  "college-football": ["cbs:college-football", "yahoo:college-football"],
  "college-basketball": ["cbs:college-basketball", "yahoo:college-basketball"],
  golf: ["cbs:golf", "yahoo:golf"],
};
FEEDS.all = ["nfl", "nba", "college-football", "college-basketball", "mlb", "nhl"].map((k) => FEEDS[k][0])
  .concat(["yahoo:nfl", "yahoo:nba"]);

const SOURCE = {
  cbs: { name: "CBS Sports", url: (s) => `https://www.cbssports.com/rss/headlines/${s}/` },
  yahoo: { name: "Yahoo Sports", url: (s) => `https://sports.yahoo.com/${s}/rss/` },
};

const UA = { "User-Agent": "Mozilla/5.0 (compatible; GameDayRadar/1.0; +https://www.gamedayradarapp.com)" };

const ENT = { amp: "&", lt: "<", gt: ">", quot: '"', apos: "'", nbsp: " " };
export function decode(s) {
  return String(s || "")
    .replace(/<!\[CDATA\[([\s\S]*?)\]\]>/g, "$1")
    .replace(/&(#x?[0-9a-f]+|[a-z]+);/gi, (m, e) => {
      if (e[0] === "#") { const n = e[1].toLowerCase() === "x" ? parseInt(e.slice(2), 16) : parseInt(e.slice(1), 10); return Number.isFinite(n) ? String.fromCodePoint(n) : m; }
      return ENT[e.toLowerCase()] ?? m;
    });
}
const tag = (xml, name) => { const m = xml.match(new RegExp(`<${name}(?:\\s[^>]*)?>([\\s\\S]*?)</${name}>`, "i")); return m ? decode(m[1]).trim() : ""; };
const attr = (el, name) => { const m = el.match(new RegExp(`\\s${name}\\s*=\\s*["']([^"']*)["']`, "i")); return m ? decode(m[1]) : ""; };
const strip = (html) => decode(html).replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim();
const https = (u) => (/^https?:\/\//i.test(u) ? u.replace(/^http:/i, "https:") : "");

function imageOf(item) {
  // media:content / media:thumbnail / enclosure, then the first <img> in the description
  for (const el of item.match(/<media:(?:content|thumbnail)\b[^>]*>/gi) || []) {
    const u = attr(el, "url"), type = attr(el, "type"), medium = attr(el, "medium");
    if (u && (medium === "image" || /^image\//i.test(type) || /thumbnail/i.test(el) || /\.(jpe?g|png|webp)(\?|$)/i.test(u))) return https(u);
  }
  for (const el of item.match(/<enclosure\b[^>]*>/gi) || []) { if (/^image\//i.test(attr(el, "type"))) return https(attr(el, "url")); }
  const html = decode(tag(item, "description") + tag(item, "content:encoded"));
  const img = html.match(/<img\b[^>]*\ssrc\s*=\s*["']([^"']+)["']/i);
  return img ? https(img[1]) : "";
}

export function parseFeed(xml, source) {
  const out = [];
  for (const m of String(xml).matchAll(/<item\b[^>]*>([\s\S]*?)<\/item>/gi)) {
    const it = m[1];
    const title = strip(tag(it, "title"));
    const link = https(tag(it, "link") || attr((it.match(/<link\b[^>]*>/i) || [""])[0], "href"));
    if (!title || !link) continue;
    const when = Date.parse(tag(it, "pubDate") || tag(it, "dc:date")) || 0;
    const video = /\/videos?\//i.test(link) || /medium\s*=\s*["']video["']/i.test(it) || /^(watch|video)\s*:/i.test(title);
    let summary = strip(tag(it, "description"));
    if (summary.length > 160) summary = summary.slice(0, 157).replace(/\s+\S*$/, "") + "…";
    out.push({ title, link, summary: summary === title ? "" : summary, image: imageOf(it), video, source, when });
  }
  return out;
}

export function merge(lists, max = 30) {
  const seen = new Set(), out = [];
  for (const s of lists.flat().sort((a, b) => b.when - a.when)) {
    const k = s.title.toLowerCase().replace(/[^a-z0-9]+/g, " ").trim();
    if (seen.has(k) || seen.has(s.link)) continue;
    seen.add(k); seen.add(s.link); out.push(s);
    if (out.length >= max) break;
  }
  return out;
}

export default async function handler(req, res) {
  const sport = String(req.query.sport || "all");
  const feeds = FEEDS[sport];
  if (!feeds) { res.status(400).json({ error: "unknown sport" }); return; }
  const lists = await Promise.all(feeds.map(async (f) => {
    const [src, slug] = f.split(":");
    try {
      const r = await fetch(SOURCE[src].url(slug), { headers: UA, signal: AbortSignal.timeout(6000) });
      if (!r.ok) return [];
      return parseFeed(await r.text(), SOURCE[src].name);
    } catch (e) { return []; }
  }));
  const stories = merge(lists);
  // New stories show up within about 3 minutes; a slow feed never blocks the page.
  res.setHeader("Cache-Control", stories.length ? "s-maxage=180, stale-while-revalidate=600" : "s-maxage=60");
  res.status(200).json({ sport, stories, updated: Date.now() });
}
