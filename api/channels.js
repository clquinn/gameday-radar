// GameDay Radar — channel lineup lookup (TV Media), with a PERMANENT library.
// Maps a game's network (callsign like ESPN / FOX) to the local channel number
// for a provider in the user's ZIP.
//
// Two-layer cache so the free-tier TV Media lookups stretch far:
//   L1  in-memory Map  — instant within a warm serverless instance
//   L2  Supabase       — permanent; survives cold starts, shared by all users,
//                        accumulates into an owned lineup library.
// A TV Media lookup only happens on a true miss, and only while this month's budget lasts.
//
// Protecting the plan's monthly lookups:
//   - saved areas are reused for 6 months before being looked up again
//   - a new ZIP near one already saved (same first three digits) uses that one: no lookup
//   - new lookups stop with a safety margin left (default: after 35 of 50), because TV Media
//     also counts calls this library never saved (failed calls, ones from before it existed)
//   - after that the app uses what is saved (an old copy, or the closest saved ZIP) until the 1st
//
// Endpoints:
//   GET /api/channels?zip=92691                    -> providers (lineups) available in that ZIP
//   GET /api/channels?zip=92691&lineup=ID          -> { CALLSIGN: channelNumber } map for that lineup
//   GET /api/channels?zip=92691&lineup=ID&saved=1  -> same, but only if already saved (never costs a lookup)
//
// Vercel env vars:
//   TVMEDIA_API_KEY         needed only to look up new areas. Never returned.
//   TVMEDIA_MONTHLY_LIMIT   lookups in the plan per month (default 50)
//   TVMEDIA_RESERVE         lookups to always leave unused, for ones we can't count (default 15)

const BASE = "https://api.tvmedia.ca/tv/v4";
const TTL_MS = 24 * 60 * 60 * 1000;          // in-memory copy: a day
const cache = new Map();                      // key -> { ts, data }   (L1, per warm instance)

// ---- Supabase (L2, permanent) -------------------------------------------------
// Publishable key: safe to embed. Row-level security limits it to the two gd_*
// cache tables only — it cannot read or write any other table in the project.
const SB_URL = "https://vnsfoasqtpwlvopxqxlm.supabase.co";
const SB_KEY = "sb_publishable_cLIfeR83mveGjIHZWqSxZg_1vK7NtWG";
const DB_TTL_MS = 180 * 24 * 60 * 60 * 1000;  // look an area up again after ~6 months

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

// Both return { data, fresh } or null if never saved.
async function dbGetArea(zip) {
  const rows = await sb("gd_tv_area?zip=eq." + encodeURIComponent(zip) + "&select=providers,refreshed_at");
  return rows && rows[0] ? { data: rows[0].providers, fresh: !!fresh(rows[0].refreshed_at) } : null;
}
// Closest saved ZIP that shares the first three digits (same part of the state).
async function dbGetNearby(zip) {
  const rows = await sb("gd_tv_area?zip=like." + zip.slice(0, 3) + "*&select=zip,providers");
  const near = (rows || []).filter((r) => r.providers && r.providers.length)
    .sort((a, b) => Math.abs(a.zip - zip) - Math.abs(b.zip - zip))[0];
  return near || null;
}
async function dbPutArea(zip, providers) {
  await sb("gd_tv_area", {
    method: "POST", prefer: "resolution=merge-duplicates,return=minimal",
    body: [{ zip, providers, refreshed_at: new Date().toISOString() }],
  });
}
async function dbGetLineup(lineupID) {
  const rows = await sb("gd_tv_lineup?lineup_id=eq." + encodeURIComponent(lineupID) + "&select=channels,refreshed_at");
  return rows && rows[0] ? { data: rows[0].channels, fresh: !!fresh(rows[0].refreshed_at) } : null;
}
async function dbPutLineup(lineupID, channels) {
  await sb("gd_tv_lineup", {
    method: "POST", prefer: "resolution=merge-duplicates,return=minimal",
    body: [{ lineup_id: lineupID, channels, refreshed_at: new Date().toISOString() }],
  });
}

// Which ZIPs got their own lineup and which borrowed a nearby one, for the admin page. Best effort.
function noteSeen(zip, src) {
  const kind = src === "nearby" ? "nearby" : (src === "none" ? "none" : "own");
  sb("rpc/gd_seen", { method: "POST", body: { p_zip: zip, p_src: kind } }).catch(() => {});
}

// ---- TV Media ----------------------------------------------------------------
function getCached(key) { const e = cache.get(key); return (e && Date.now() - e.ts < TTL_MS) ? e.data : null; }
function setCached(key, data) { cache.set(key, { ts: Date.now(), data }); return data; }

// Lookups used this month = library rows saved since the 1st (UTC). If that can't be read, don't spend any.
async function checkBudget() {
  const now = new Date();
  const since = new Date(Date.UTC(now.getUTCFullYear(), now.getUTCMonth(), 1)).toISOString();
  const q = "&refreshed_at=gte." + encodeURIComponent(since);
  const [a, l] = await Promise.all([sb("gd_tv_area?select=zip" + q), sb("gd_tv_lineup?select=lineup_id" + q)]);
  const limit = Number(process.env.TVMEDIA_MONTHLY_LIMIT) || 50;
  const reserve = process.env.TVMEDIA_RESERVE != null ? Number(process.env.TVMEDIA_RESERVE) : 15;
  if (a.length + l.length >= limit - reserve) throw new Error("monthly_limit");
}

// Two people asking for the same new thing at once share one lookup.
const inFlight = new Map();
function once(key, fn) {
  if (!inFlight.has(key)) inFlight.set(key, fn().finally(() => inFlight.delete(key)));
  return inFlight.get(key);
}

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

async function getLineups(zip, savedOnly) {
  const ck = "lineups:" + zip;
  const hit = getCached(ck);
  if (hit) return { cached: true, src: "mem", providers: hit };
  const db = await dbGetArea(zip);           // if the library is down, stop here rather than spend a lookup
  if (db && db.fresh) return { cached: true, src: "db", providers: setCached(ck, db.data) };
  // Never saved, but a ZIP close by is: use it rather than spend a lookup. Same companies, almost always.
  if (!db) {
    const near = await dbGetNearby(zip);
    if (near) return { cached: true, src: "nearby", nearZip: near.zip, providers: near.providers };
  }
  try {
    if (savedOnly) throw new Error("not_saved");
    return await once(ck, async () => {
      await checkBudget();
      const data = await tv("/lineups", { postalCode: zip });
      const rows = Array.isArray(data) ? data : (data.lineups || data.data || []);
      const providers = rows.map((l) => ({
        lineupID: l.lineupID ?? l.lineupId ?? l.id,
        providerName: l.providerName ?? l.lineupName ?? l.name ?? "",
        lineupName: l.lineupName ?? "",
        lineupType: l.lineupType ?? l.type ?? "",
      })).filter((p) => p.lineupID != null);
      setCached(ck, providers);
      try { await dbPutArea(zip, providers); } catch (e) { console.error("area not saved", zip, e.message); }
      return { cached: false, src: "live", providers };
    });
  } catch (e) {
    if (db) return { cached: true, src: "old", providers: db.data };
    throw e;
  }
}

// TV Media lists ESPN on ESPN2's number in some DirecTV areas. DirecTV uses the same numbers
// everywhere: ESPN 206, ESPN2 209. Corrected on the way out, so saved copies are fixed for free.
export function fixKnown(ch) {
  return ch && ch.ESPN === "209" && ch.ESPN2 === "209" ? { ...ch, ESPN: "206" } : ch;
}

async function getChannels(lineupID, zip, savedOnly) {
  const ck = "channels:" + lineupID;
  const hit = getCached(ck);
  if (hit) return { cached: true, src: "mem", channels: hit };
  const db = await dbGetLineup(lineupID);
  if (db && db.fresh) return { cached: true, src: "db", channels: setCached(ck, db.data) };
  try {
    if (savedOnly) throw new Error("not_saved");
    // Only spend a lookup on a lineup that really serves this ZIP.
    const area = await getLineups(zip, true);
    if (!area.providers.some((p) => String(p.lineupID) === lineupID)) throw new Error("unknown_lineup");
    return await once(ck, async () => {
      await checkBudget();
      const data = await tv("/lineups/" + encodeURIComponent(lineupID) + "/listings", { detail: "brief" });
      const rows = Array.isArray(data) ? data : (data.listings || data.stations || data.data || []);
      const channels = {};
      for (const it of rows) {
        const cs = String(it.callsign ?? it.callSign ?? it.stationCallsign ?? it.callsignSuffix ?? "").toUpperCase().trim();
        const num = it.channelNumber ?? it.channel ?? it.vcn ?? it.majorChannel;
        if (cs && num != null && channels[cs] == null) channels[cs] = String(num);
      }
      setCached(ck, channels);
      try { await dbPutLineup(lineupID, channels); } catch (e) { console.error("lineup not saved", lineupID, e.message); }
      return { cached: false, src: "live", channels };
    });
  } catch (e) {
    if (db) return { cached: true, src: "old", channels: db.data };
    throw e;
  }
}

export default async function handler(req, res) {
  try {
    const zip = String(req.query.zip || "").trim();
    const lineup = String(req.query.lineup || "").trim();
    if (!/^\d{5}$/.test(zip)) return res.status(200).json({ ok: false, error: "zip_required" });
    // Automatic app tests run from random places, so they only ever use saved areas.
    const savedOnly = req.query.saved === "1" || /GameDayRadarCI/.test(String((req.headers || {})["user-agent"] || ""));
    const keep = (r) => res.setHeader("Cache-Control", r.src === "nearby" || r.src === "old"
      ? "s-maxage=3600" : "s-maxage=86400, stale-while-revalidate=604800");
    if (lineup) {
      const r = await getChannels(lineup, zip, savedOnly);
      r.channels = fixKnown(r.channels);
      keep(r);
      return res.status(200).json({ ok: true, lineup, ...r });
    }
    let r;
    try { r = await getLineups(zip, savedOnly); } catch (e) { if (!savedOnly) noteSeen(zip, "none"); throw e; }
    if (!savedOnly) noteSeen(zip, r.src);
    keep(r);
    return res.status(200).json({ ok: true, zip, ...r });
  } catch (e) {
    res.setHeader("Cache-Control", "no-store");   // never remember a miss
    const msg = String((e && e.message) || e);
    const error = /TVMEDIA_API_KEY/.test(msg) ? "key_not_set" : msg;
    return res.status(200).json({ ok: false, error });
  }
}
