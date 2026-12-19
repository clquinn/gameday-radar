// GameDay Radar — owner dashboard API (sign in with one password, then read the numbers).
//
//   POST /api/admin  {action:"login", password}  -> sets a signed, HttpOnly cookie (7 days)
//   POST /api/admin  {action:"logout"}           -> clears it
//   GET  /api/admin?action=stats                 -> dashboard numbers (needs the cookie)
//
// Vercel env vars:
//   ADMIN_PASSWORD           the owner's password (required; set it in Vercel, never in code)
//   TVMEDIA_MONTHLY_LIMIT    TV Media lookups included per month (default 100)
import crypto from "node:crypto";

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
  const [areas, lineups] = await Promise.all([rows("gd_tv_area", "refreshed_at"), rows("gd_tv_lineup", "refreshed_at")]);
  const inMonth = (list) => list.filter((x) => x.refreshed_at && new Date(x.refreshed_at) >= monthStart).length;
  const all = [...areas, ...lineups].map((x) => x.refreshed_at).filter(Boolean).sort();
  const limit = Number(process.env.TVMEDIA_MONTHLY_LIMIT) || 100;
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
    // Not connected yet: these need Google Play and AdMob reporting access.
    downloads: { connected: false },
    adRevenue: { connected: false },
    affiliates: { connected: false },
  };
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
  return res.status(200).json({ ok: true });
}
