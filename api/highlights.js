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

// YouTube's feed server often answers 503 to cloud servers, especially several requests at once.
// So: ask one channel at a time, retry a busy answer twice, and fall back to the last clips we got.
const lastGood = new Map();   // channel id -> { clips, at }, kept while this server instance is warm
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// With a YouTube Data API key (free, set as YT_API_KEY in Vercel), clips come from the official API,
// which doesn't have the feed server's busy spells. Each call reads a channel's uploads list: 1 quota unit.
export function parseApi(json, league) {
  return ((json && json.items) || []).map((it) => {
    const id = it.contentDetails && it.contentDetails.videoId, sn = it.snippet || {};
    return { id, title: sn.title || "", league, when: Date.parse((it.contentDetails || {}).videoPublishedAt || sn.publishedAt) || 0,
      views: 0, short: false, thumb: `https://i.ytimg.com/vi/${id}/hqdefault.jpg` };
  }).filter((c) => /^[\w-]{6,20}$/.test(c.id || "") && c.title !== "Private video" && c.title !== "Deleted video");
}
async function fetchApi(league, id, key) {
  const u = `https://www.googleapis.com/youtube/v3/playlistItems?part=snippet,contentDetails&maxResults=15&playlistId=UU${id.slice(2)}&key=${encodeURIComponent(key)}`;
  const r = await fetch(u, { signal: AbortSignal.timeout(5000) });
  if (!r.ok) throw new Error("api " + r.status);
  const clips = parseApi(await r.json(), league);
  // Shorts are tall, phone-shaped clips. The uploads list doesn't say which ones they are, so look up
  // each clip's length (one more quota unit for all 15) and treat 3 minutes or less as a Short.
  try {
    const v = await fetch(`https://www.googleapis.com/youtube/v3/videos?part=contentDetails&id=${clips.map((c) => c.id).join(",")}&key=${encodeURIComponent(key)}`, { signal: AbortSignal.timeout(5000) });
    if (v.ok) { const len = new Map(((await v.json()).items || []).map((x) => [x.id, seconds(x.contentDetails && x.contentDetails.duration)]));
      for (const c of clips) { const n = len.get(c.id); if (n) c.short = n <= 180; } }
  } catch (e) { /* lengths are a nice-to-have */ }
  return clips;
}
export function seconds(iso) {   // "PT1M5S" -> 65
  const m = String(iso || "").match(/^P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?$/);
  return m ? ((+m[1] || 0) * 86400 + (+m[2] || 0) * 3600 + (+m[3] || 0) * 60 + (+m[4] || 0)) : 0;
}

async function fetchChannel(league, id, feeds) {
  let status = 0, start;
  const key = process.env.YT_API_KEY;
  if (key) {
    try { const got = await fetchApi(league, id, key); if (got.length) { lastGood.set(id, { clips: got, at: Date.now() }); feeds.push({ league, status: 200, clips: got.length, via: "api" }); return got; } }
    catch (e) { start = String((e && e.message) || e); }   // falls through to the public feed
  }
  for (const wait of [0, 600, 1800]) {
    if (wait) await sleep(wait);
    try {
      const r = await fetch(`https://www.youtube.com/feeds/videos.xml?channel_id=${id}`, { headers: UA, signal: AbortSignal.timeout(5000) });
      status = r.status;
      const body = await r.text();
      if (r.ok) {
        const got = parseChannel(body, league);
        if (got.length) { lastGood.set(id, { clips: got, at: Date.now() }); feeds.push({ league, status, clips: got.length }); return got; }
        start = body.slice(0, 120);
      }
      if (status && status < 500 && status !== 429) break;   // not a busy answer: retrying won't help
    } catch (e) { start = String((e && e.message) || e); }
  }
  const old = lastGood.get(id);
  feeds.push({ league, status, clips: 0, start, stale: old ? old.clips.length : 0 });
  return old ? old.clips : [];
}

export default async function handler(req, res) {
  const sport = String(req.query.sport || "all"), chans = CHANNELS[sport];
  if (!chans) { res.status(400).json({ error: "unknown sport" }); return; }
  const feeds = [], lists = [];
  for (const [league, id] of chans) lists.push(await fetchChannel(league, id, feeds));
  const clips = lists.flat().sort((a, b) => b.when - a.when).slice(0, 40);
  if (feeds.some((f) => !f.clips)) console.warn("highlights: feed trouble", JSON.stringify(feeds));
  const allFresh = feeds.every((f) => f.clips);
  res.setHeader("Cache-Control", !clips.length ? "s-maxage=30" : allFresh ? "s-maxage=300, stale-while-revalidate=900" : "s-maxage=90, stale-while-revalidate=900");
  res.status(200).json({ sport, clips, feeds, updated: Date.now() });
}
