// GameDay Radar — highlights backend
// Serverless function (Vercel). Reads the leagues' own official YouTube channels through YouTube's free public
// channel feeds (no API key) and returns the newest clips. Clips play in YouTube's own player in the app.
import { decode } from "./news.js";

const CHANNELS = {
  nfl: [["NFL", "UCDVYQ4Zhbm3S2dlz7P1GBDg"]],
  nba: [["NBA", "UCWJ2lWNubArHWmf3FIHbfcQ"]],
  mlb: [["MLB", "UCoLrcjPV5PbUrUyXq5mjc_A"]],
  nhl: [["NHL", "UCqFMzb-4AUf6WAIbl132QKA"]],
};
CHANNELS.all = [...CHANNELS.nfl, ...CHANNELS.nba, ...CHANNELS.mlb, ...CHANNELS.nhl];

const UA = { "User-Agent": "Mozilla/5.0 (compatible; GameDayRadar/1.0; +https://www.gamedayradarapp.com)" };
const tag = (xml, name) => { const m = xml.match(new RegExp(`<${name}(?:\\s[^>]*)?>([\\s\\S]*?)</${name}>`, "i")); return m ? decode(m[1]).trim() : ""; };

export function parseChannel(xml, league) {
  const out = [];
  for (const m of String(xml).matchAll(/<entry\b[^>]*>([\s\S]*?)<\/entry>/gi)) {
    const e = m[1], id = tag(e, "yt:videoId");
    if (!/^[\w-]{6,20}$/.test(id)) continue;
    const views = +(e.match(/<media:statistics\b[^>]*views="(\d+)"/i) || [])[1] || 0;
    const link = (e.match(/<link\b[^>]*href="([^"]+)"/i) || [])[1] || "";
    out.push({ id, title: tag(e, "title"), league, when: Date.parse(tag(e, "published")) || 0, views,
      short: /\/shorts\//.test(link), thumb: `https://i.ytimg.com/vi/${id}/hqdefault.jpg` });
  }
  return out;
}

export default async function handler(req, res) {
  const sport = String(req.query.sport || "all"), chans = CHANNELS[sport];
  if (!chans) { res.status(400).json({ error: "unknown sport" }); return; }
  const feeds = [];   // what each channel feed answered, so an empty feed can be traced
  const lists = await Promise.all(chans.map(async ([league, id]) => {
    try {
      const r = await fetch(`https://www.youtube.com/feeds/videos.xml?channel_id=${id}`, { headers: UA, signal: AbortSignal.timeout(6000) });
      const body = await r.text();
      const got = r.ok ? parseChannel(body, league) : [];
      feeds.push({ league, status: r.status, clips: got.length, start: got.length ? undefined : body.slice(0, 120) });
      return got;
    } catch (e) { feeds.push({ league, error: String(e && e.message || e) }); return []; }
  }));
  const clips = lists.flat().sort((a, b) => b.when - a.when).slice(0, 40);
  if (!clips.length) console.warn("highlights: no clips", JSON.stringify(feeds));
  res.setHeader("Cache-Control", clips.length ? "s-maxage=300, stale-while-revalidate=900" : "s-maxage=60");
  res.status(200).json({ sport, clips, feeds, updated: Date.now() });
}
