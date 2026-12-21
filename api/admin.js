// GameDay Radar — owner dashboard API (sign in with one password, then read the numbers).
//
//   POST /api/admin  {action:"login", password}  -> sets a signed, HttpOnly cookie (7 days)
//   POST /api/admin  {action:"logout"}           -> clears it
//   GET  /api/admin?action=stats                 -> dashboard numbers (needs the cookie)
//   GET  /api/admin?action=connections           -> every site and feed behind the app, with a live check (needs the cookie)
//
// Vercel env vars:
//   ADMIN_PASSWORD           the owner's password (required; set it in Vercel, never in code)
//   TVMEDIA_MONTHLY_LIMIT    TV Media lookups included per month (default 50)
import crypto from "node:crypto";
import { LEAGUE_PATHS } from "./scores.js";

const SB_URL = "https://vnsfoasqtpwlvopxqxlm.supabase.co";
const SB_KEY = "sb_publishable_cLIfeR83mveGjIHZWqSxZg_1vK7NtWG";   // same read-only key as api/channels.js
const COOKIE = "gdr_admin";
const DAYS = 7;

function signingKey() {
  // Tied to the password, so changing the password signs everyone out.
  return crypto.createHash("sha256").update("gdr-admin|" + process.env.ADMIN_PASSWORD).digest();
}
function makeToken() {
  const exp = String(Date.now() + DAYS * 86400000);
  const mac = crypto.createHmac("sha256", signingKey()).update(exp).digest("hex");
  return exp + "." + mac;
}
function validToken(tok) {
  if (!tok || !process.env.ADMIN_PASSWORD) return false;
  const [exp, mac] = String(tok).split(".");
  if (!exp || !mac || Number(exp) < Date.now()) return false;
  const want = crypto.createHmac("sha256", signingKey()).update(exp).digest("hex");
  return mac.length === want.length && crypto.timingSafeEqual(Buffer.from(mac), Buffer.from(want));
}
function sameText(a, b) {
  const x = crypto.createHash("sha256").update(String(a)).digest();
  const y = crypto.createHash("sha256").update(String(b)).digest();
  return crypto.timingSafeEqual(x, y);
}
function readCookie(req, name) {
  const m = String(req.headers.cookie || "").match(new RegExp("(?:^|;\\s*)" + name + "=([^;]+)"));
  return m ? decodeURIComponent(m[1]) : null;
}
function setCookie(res, value, maxAge) {
  res.setHeader("Set-Cookie", `${COOKIE}=${value}; Path=/api/admin; HttpOnly; Secure; SameSite=Strict; Max-Age=${maxAge}`);
}

async function rows(table, select) {
  const r = await fetch(`${SB_URL}/rest/v1/${table}?select=${select}`, { headers: { apikey: SB_KEY, Authorization: "Bearer " + SB_KEY } });
  if (!r.ok) throw new Error("db " + r.status);
  return r.json();
}

async function stats() {
  const now = new Date();
  const monthStart = new Date(Date.UTC(now.getUTCFullYear(), now.getUTCMonth(), 1));
  const [areas, lineups, seen] = await Promise.all([rows("gd_tv_area", "refreshed_at"), rows("gd_tv_lineup", "refreshed_at"),
    rows("gd_tv_seen", "zip,src").catch(() => null)]);   // null until the gd_tv_seen table exists
  const inMonth = (list) => list.filter((x) => x.refreshed_at && new Date(x.refreshed_at) >= monthStart).length;
  const all = [...areas, ...lineups].map((x) => x.refreshed_at).filter(Boolean).sort();
  const limit = Number(process.env.TVMEDIA_MONTHLY_LIMIT) || 50;
  const used = inMonth(areas) + inMonth(lineups);
  const nextMonth = new Date(Date.UTC(now.getUTCFullYear(), now.getUTCMonth() + 1, 1));
  return {
    asOf: now.toISOString(),
    tvmedia: {
      keySet: !!process.env.TVMEDIA_API_KEY,
      limit, used, left: Math.max(0, limit - used),
      areaLookups: inMonth(areas), lineupLookups: inMonth(lineups),
      libraryAreas: areas.length, libraryLineups: lineups.length,
      lastLookup: all.length ? all[all.length - 1] : null,
      resets: nextMonth.toISOString(),
    },
    // ZIPs people opened the app from: how many had their own lineup vs. borrowed a nearby one
    coverage: seen ? { zips: seen.length, own: seen.filter((x) => x.src === "own").length,
      nearby: seen.filter((x) => x.src === "nearby").length, none: seen.filter((x) => x.src === "none").length } : null,
    // Not connected yet: these need Google Play and AdMob reporting access.
    downloads: { connected: false },
    adRevenue: { connected: false },
    affiliates: { connected: false },
  };
}

// ---- Connections: everything the app depends on, in one list ------------------
// Add a row here when the app starts using something new. The repo is public: no passwords or private emails.
const ESPN = "https://site.api.espn.com/apis/site/v2/sports/";
const CONNECTIONS = [
  { group: "Data feeds", items: [
    { name: "ESPN scores", what: "Games, scores and TV networks", url: ESPN + "football/nfl/scoreboard",
      test: (d) => Array.isArray(d.events) },
    { name: "TV Media", what: "Channel numbers by ZIP code", url: "https://developer.tvmedia.ca",
      note: "Not tested here, because a test could use up a lookup" },
    { name: "BigDataCloud", what: "Turns a phone's location into a city and ZIP",
      url: "https://api.bigdatacloud.net/data/reverse-geocode-client?latitude=41.8781&longitude=-87.6298&localityLanguage=en",
      test: (d) => !!(d.city || d.locality) },
    { name: "Channel library (Supabase)", what: "Database of saved channel lineups",
      url: "https://supabase.com/dashboard/project/vnsfoasqtpwlvopxqxlm",
      testUrl: SB_URL + "/rest/v1/gd_tv_area?select=zip&limit=1", headers: { apikey: SB_KEY, Authorization: "Bearer " + SB_KEY },
      test: (d) => Array.isArray(d) },
  ] },
  // "here" rows are tested by the dashboard page itself.
  { group: "The app's own feeds", items: [
    { name: "Scores", what: "Today's games, as the app gets them", url: "/api/scores?league=nfl", here: true },
    { name: "Channels", what: "Saved TV providers for 92691", url: "/api/channels?zip=92691&saved=1", here: true },
    { name: "Location", what: "Rough city from the internet address", url: "/api/where", here: true },
  ] },
  { group: "Your site", items: [
    { name: "The app", url: "/", here: true }, { name: "About", url: "/about", here: true },
    { name: "Privacy policy", url: "/privacy", here: true }, { name: "Support", url: "/support", here: true },
    { name: "app-ads.txt", what: "Tells AdMob the ads are yours", url: "/app-ads.txt", here: true },
  ] },
  { group: "Money", items: [
    { name: "AdMob", what: "Banner ads", url: "https://admob.google.com" },
    { name: "Impact", what: "Affiliate account for Fubo and Sling", url: "https://app.impact.com" },
    { name: "Fubo affiliate program", url: "https://www.fubo.tv/stream/affiliate/" },
    { name: "Sling affiliate program", url: "https://www.sling.com/deals/partner/affiliate" },
  ] },
  { group: "App stores and hosting", items: [
    { name: "Google Play Console", what: "Publishing the Android app", url: "https://play.google.com/console" },
    { name: "Vercel", what: "Hosts the site and its settings", url: "https://vercel.com/dashboard" },
    { name: "GitHub code", what: "The app's code and updates to merge", url: "https://github.com/clquinn/gameday-radar" },
    { name: "Android builds", what: "Download the Android app", url: "https://github.com/clquinn/gameday-radar/actions" },
  ] },
];

async function check(c) {
  const started = Date.now();
  try {
    const r = await fetch(c.testUrl || c.url, { headers: c.headers || {}, signal: AbortSignal.timeout(8000) });
    if (!r.ok) return { ok: false, detail: "error " + r.status };
    if (!c.test(await r.json())) return { ok: false, detail: "unexpected answer" };
    return { ok: true, detail: Date.now() - started + " ms" };
  } catch (e) {
    return { ok: false, detail: e && e.name === "TimeoutError" ? "no answer in 8 seconds" : "can't connect" };
  }
}
async function connections() {
  const groups = await Promise.all(CONNECTIONS.map(async (g) => ({
    group: g.group,
    items: await Promise.all(g.items.map(async (c) => ({
      name: c.name, what: c.what || "", url: c.url, here: !!c.here, note: c.note || "", status: c.test ? await check(c) : null,
    }))),
  })));
  const leagues = Object.entries(LEAGUE_PATHS).map(([id, path]) => ({ id, url: ESPN + path + "/scoreboard" }));
  return { checkedAt: new Date().toISOString(), groups, leagues };
}

export default async function handler(req, res) {
  res.setHeader("Cache-Control", "no-store");
  if (!process.env.ADMIN_PASSWORD) return res.status(200).json({ ok: false, error: "not_configured" });

  const action = req.method === "POST" ? (req.body && req.body.action) : req.query.action;
  if (req.method === "POST" && action === "login") {
    const pw = (req.body && req.body.password) || "";
    if (!sameText(pw, process.env.ADMIN_PASSWORD)) {
      await new Promise((r) => setTimeout(r, 900));   // slow down guessing
      return res.status(401).json({ ok: false, error: "wrong_password" });
    }
    setCookie(res, makeToken(), DAYS * 86400);
    return res.status(200).json({ ok: true });
  }
  if (req.method === "POST" && action === "logout") {
    setCookie(res, "", 0);
    return res.status(200).json({ ok: true });
  }
  if (!validToken(readCookie(req, COOKIE))) return res.status(401).json({ ok: false, error: "signed_out" });
  if (action === "stats") {
    try { return res.status(200).json({ ok: true, ...(await stats()) }); }
    catch (e) { return res.status(200).json({ ok: false, error: String(e.message || e) }); }
  }
  if (action === "connections") {
    try { return res.status(200).json({ ok: true, ...(await connections()) }); }
    catch (e) { return res.status(200).json({ ok: false, error: String(e.message || e) }); }
  }
  return res.status(200).json({ ok: true });
}
