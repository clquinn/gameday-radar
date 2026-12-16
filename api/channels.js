// GameDay Radar — channel lineup lookup (TV Media), with a PERMANENT library.
// Maps a game's network (callsign like ESPN / FOX) to the local channel number
// for a provider in the user's ZIP.
//
// Two-layer cache so the free-tier TV Media lookups stretch far:
//   L1  in-memory Map  — instant within a warm serverless instance
//   L2  Supabase       — permanent; survives cold starts, shared by all users,
//                        accumulates into an owned lineup library.
// A TV Media lookup only happens on a true miss (not in L1, not in L2, or stale).
//
// Endpoints:
//   GET /api/channels?zip=92691            -> providers (lineups) available in that ZIP
//   GET /api/channels?zip=92691&lineup=ID  -> { CALLSIGN: channelNumber } map for that lineup
//
// Needs env var TVMEDIA_API_KEY (set in Vercel) only to FETCH new/stale areas.
// Once the library has an area, it is served from Supabase with no key needed.
// Never returns the key.

const BASE = "https://api.tvmedia.ca/tv/v4";
const TTL_MS = 30 * 24 * 60 * 60 * 1000;     // ~30 days — lineups barely change
const cache = new Map();                      // key -> { ts, data }   (L1, per warm instance)

// ---- Supabase (L2, permanent) -------------------------------------------------
// Publishable key: safe to embed. Row-level security limits it to the two gd_*
// cache tables only — it cannot read or write any other table in the project.
const SB_URL = "https://vnsfoasqtpwlvopxqxlm.supabase.co";
const SB_KEY = "sb_publishable_cLIfeR83mveGjIHZWqSxZg_1vK7NtWG";
const DB_TTL_MS = 30 * 24 * 60 * 60 * 1000;   // refresh an area from TV Media ~monthly

function fresh(ts) { return ts && (Date.now() - new Date(ts).getTime() < DB_TTL_MS); }

async function sb(path, { method = "GET", body = null, prefer = null } = {}) {
  const headers = { apikey: SB_KEY, Authorization: "Bearer " + SB_KEY, "Content-Type": "application/json" };
  if (prefer) headers.Prefer = prefer;
  const r = await fetch(SB_URL + "/rest/v1/" + path, {
    method, headers, body: body ? JSON.stringify(body) : null,
  });
  if (!r.ok) throw new Error("db " + r.status);
  const t = await r.text();
  return t ? JSON.parse(t) : null;
}

async function dbGetArea(zip) {
  const rows = await sb("gd_tv_area?zip=eq." + encodeURIComponent(zip) + "&select=providers,refreshed_at");
  return (rows && rows[0] && fresh(rows[0].refreshed_at)) ? rows[0].providers : null;
}
async function dbPutArea(zip, providers) {
  await sb("gd_tv_area", {
    method: "POST", prefer: "resolution=merge-duplicates,return=minimal",
    body: [{ zip, providers, refreshed_at: new Date().toISOString() }],
  });
}
async function dbGetLineup(lineupID) {
  const rows = await sb("gd_tv_lineup?lineup_id=eq." + encodeURIComponent(lineupID) + "&select=channels,refreshed_at");
  return (rows && rows[0] && fresh(rows[0].refreshed_at)) ? rows[0].channels : null;
}
async function dbPutLineup(lineupID, channels) {
  await sb("gd_tv_lineup", {
    method: "POST", prefer: "resolution=merge-duplicates,return=minimal",
    body: [{ lineup_id: lineupID, channels, refreshed_at: new Date().toISOString() }],
  });
}

// ---- TV Media ----------------------------------------------------------------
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
  // L1
  const ck = "lineups:" + zip;
  const hit = getCached(ck);
  if (hit) return { cached: true, src: "mem", providers: hit };
  // L2 (permanent)
  try { const db = await dbGetArea(zip); if (db) return { cached: true, src: "db", providers: setCached(ck, db) }; }
  catch (e) { /* DB unavailable — fall through to live */ }
  // Live lookup (costs one TV Media lookup), then save to the library
  const data = await tv("/lineups", { postalCode: zip });
  const rows = Array.isArray(data) ? data : (data.lineups || data.data || []);
  const providers = rows.map((l) => ({
    lineupID: l.lineupID ?? l.lineupId ?? l.id,
    providerName: l.providerName ?? l.lineupName ?? l.name ?? "",
    lineupName: l.lineupName ?? "",
    lineupType: l.lineupType ?? l.type ?? "",
  })).filter((p) => p.lineupID != null);
  setCached(ck, providers);
  try { await dbPutArea(zip, providers); } catch (e) { /* best-effort save */ }
  return { cached: false, src: "live", providers };
}

async function getChannels(lineupID) {
  const ck = "channels:" + lineupID;
  const hit = getCached(ck);
  if (hit) return { cached: true, src: "mem", channels: hit };
  try { const db = await dbGetLineup(lineupID); if (db) return { cached: true, src: "db", channels: setCached(ck, db) }; }
  catch (e) { /* fall through */ }
  const data = await tv("/lineups/" + lineupID + "/listings", { detail: "brief" });
  const rows = Array.isArray(data) ? data : (data.listings || data.stations || data.data || []);
  const channels = {};
  for (const it of rows) {
    const cs = String(it.callsign ?? it.callSign ?? it.stationCallsign ?? it.callsignSuffix ?? "").toUpperCase().trim();
    const num = it.channelNumber ?? it.channel ?? it.vcn ?? it.majorChannel;
    if (cs && num != null && channels[cs] == null) channels[cs] = String(num);
  }
  setCached(ck, channels);
  try { await dbPutLineup(lineupID, channels); } catch (e) { /* best-effort save */ }
  return { cached: false, src: "live", channels };
}

export default async function handler(req, res) {
  try {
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
    const msg = String((e && e.message) || e);
    const error = /TVMEDIA_API_KEY/.test(msg) ? "key_not_set" : msg;
    return res.status(200).json({ ok: false, error });
  }
}
