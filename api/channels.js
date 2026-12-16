// GameDay Radar — channel lineup lookup (TV Media), with server-side caching.
// Maps a game's network (callsign like ESPN / FOX) to the local channel number
// for a provider in the user's ZIP. Each area is looked up once and cached, so
// the free-tier lookups stretch a long way.
//
// Endpoints:
//   GET /api/channels?zip=92691            -> providers (lineups) available in that ZIP
//   GET /api/channels?zip=92691&lineup=ID  -> { CALLSIGN: channelNumber } map for that lineup
//
// Needs env var TVMEDIA_API_KEY (set in Vercel). Never returns the key.

const BASE = "https://api.tvmedia.ca/tv/v4";
const TTL_MS = 30 * 24 * 60 * 60 * 1000; // lineups barely change — cache ~30 days (per warm instance)
const cache = new Map();                 // key -> { ts, data }

function getCached(key) { const e = cache.get(key); return (e && Date.now() - e.ts < TTL_MS) ? e.data : null; }
function setCached(key, data) { cache.set(key, { ts: Date.now(), data }); return data; }

async function tv(path, params) {
  const key = process.env.TVMEDIA_API_KEY;
  if (!key) throw new Error("TVMEDIA_API_KEY not set");
  const u = new URL(BASE + path);
  u.searchParams.set("api_key", key);
  for (const [k, v] of Object.entries(params || {})) u.searchParams.set(k, v);
  const r = await fetch(u, { headers: { "User-Agent": "GameDayRadar/1.0" } });
  if (!r.ok) throw new Error("TV Media responded " + r.status);
  return r.json();
}

async function getLineups(zip) {
  const ck = "lineups:" + zip;
  const hit = getCached(ck);
  if (hit) return { cached: true, providers: hit };
  const data = await tv("/lineups", { postalCode: zip });
  const rows = Array.isArray(data) ? data : (data.lineups || data.data || []);
  const providers = rows.map((l) => ({
    lineupID: l.lineupID ?? l.lineupId ?? l.id,
    providerName: l.providerName ?? l.lineupName ?? l.name ?? "",
    lineupName: l.lineupName ?? "",
    lineupType: l.lineupType ?? l.type ?? "",
  })).filter((p) => p.lineupID != null);
  return { cached: false, providers: setCached(ck, providers) };
}

async function getChannels(lineupID) {
  const ck = "channels:" + lineupID;
  const hit = getCached(ck);
  if (hit) return { cached: true, channels: hit };
  const data = await tv("/lineups/" + lineupID + "/listings", { detail: "brief" });
  const rows = Array.isArray(data) ? data : (data.listings || data.stations || data.data || []);
  const channels = {};
  for (const it of rows) {
    const cs = String(it.callsign ?? it.callSign ?? it.stationCallsign ?? it.callsignSuffix ?? "").toUpperCase().trim();
    const num = it.channelNumber ?? it.channel ?? it.vcn ?? it.majorChannel;
    if (cs && num != null && channels[cs] == null) channels[cs] = String(num);
  }
  return { cached: false, channels: setCached(ck, channels) };
}

export default async function handler(req, res) {
  try {
    if (!process.env.TVMEDIA_API_KEY) return res.status(200).json({ ok: false, error: "key_not_set" });
    const zip = String(req.query.zip || "").trim();
    const lineup = String(req.query.lineup || "").trim();
    res.setHeader("Cache-Control", "s-maxage=86400, stale-while-revalidate=604800");
    if (lineup) {
      const r = await getChannels(lineup);
      return res.status(200).json({ ok: true, lineup, ...r });
    }
    if (!/^\d{5}$/.test(zip)) return res.status(200).json({ ok: false, error: "zip_required" });
    const r = await getLineups(zip);
    return res.status(200).json({ ok: true, zip, ...r });
  } catch (e) {
    return res.status(200).json({ ok: false, error: String((e && e.message) || e) });
  }
}
