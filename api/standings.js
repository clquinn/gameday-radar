// GameDay Radar — standings backend
// Serverless function (Vercel). Pulls a league's standings (and, for college sports with a poll, the Top 25)
// from ESPN's free public feeds and normalizes them to groups of teams: a conference or division each.
// No API key required. Data is informational; team names belong to the leagues.
import { LEAGUE_PATHS } from "./scores.js";

// Pro leagues people follow by division; ESPN's level 3 is the division table.
const DIVISION_LEAGUES = new Set(["nfl", "mlb", "nhl"]);
// College sports with a weekly Top 25 poll.
const POLL_LEAGUES = new Set(["college-football", "mens-college-basketball", "womens-college-basketball"]);
// Golf, tennis, racing and fights have no team standings.
const NO_STANDINGS = /^(golf|tennis|racing|mma)\//;

const UA = { "User-Agent": "GameDayRadar/1.0" };

function stat(entry, ...keys) {
  const stats = entry.stats || [];
  for (const k of keys) {
    const s = stats.find((x) => x.name === k || x.type === k || x.abbreviation === k || x.shortDisplayName === k);
    if (s) return s;
  }
  return null;
}
const text = (s) => (s ? String(s.summary ?? s.displayValue ?? s.value ?? "") : "");

function record(entry) {
  const total = stat(entry, "total", "overall");
  if (total && (total.summary || total.displayValue)) return text(total);
  const w = stat(entry, "wins"), l = stat(entry, "losses"), t = stat(entry, "ties"), otl = stat(entry, "otLosses", "overtimeLosses");
  if (!w || !l) return "";
  const extra = (otl && Number(otl.value)) || (t && Number(t.value)) ? "-" + ((otl && otl.value) ?? t.value) : "";
  return `${w.value}-${l.value}${extra}`;
}

function mapTeam(entry, ranks) {
  const t = entry.team || {};
  const conf = stat(entry, "vsconf", "vs. Conf.", "CONF");
  const pct = stat(entry, "winPercent", "leagueWinPercent");
  const gb = stat(entry, "gamesBehind");
  const streak = stat(entry, "streak");
  const pts = stat(entry, "points");
  return {
    id: String(t.id || ""),
    name: t.displayName || t.name || "",
    short: t.shortDisplayName || t.displayName || t.abbreviation || "",
    abbr: t.abbreviation || "",
    color: t.color ? "#" + t.color : null,
    rank: ranks.get(String(t.id)) || null,
    record: record(entry),
    conf: conf ? text(conf) : "",
    pct: pct ? text(pct) : "",
    gb: gb ? text(gb) : "",
    streak: streak ? text(streak) : "",
    points: pts ? text(pts) : "",
  };
}

// Walk the tree: every node that holds standings is one group (a conference or division).
function groups(node, ranks, out = []) {
  if (node?.standings?.entries?.length) {
    out.push({ name: node.name || node.abbreviation || "Standings", abbr: node.abbreviation || "", teams: node.standings.entries.map((e) => mapTeam(e, ranks)) });
  }
  (node?.children || []).forEach((c) => groups(c, ranks, out));
  return out;
}

async function loadRanks(path) {
  const ranks = new Map();
  try {
    const r = await fetch(`https://site.api.espn.com/apis/site/v2/sports/${path}/rankings`, { headers: UA, signal: AbortSignal.timeout(8000) });
    if (!r.ok) return { ranks, poll: null };
    const data = await r.json();
    const poll = (data.rankings || []).find((p) => /ap/i.test(p.shortName || p.name || "")) || (data.rankings || [])[0];
    (poll?.ranks || []).forEach((x) => { if (x.team?.id) ranks.set(String(x.team.id), x.current); });
    const top = (poll?.ranks || []).slice(0, 25).map((x) => ({
      rank: x.current, id: String(x.team?.id || ""), name: [x.team?.location, x.team?.name].filter(Boolean).join(" ") || x.team?.nickname || "",
      record: x.recordSummary || "", trend: x.trend || "",
    }));
    return { ranks, poll: top.length ? { name: poll.name || "Top 25", teams: top } : null };
  } catch {
    return { ranks, poll: null };
  }
}

export default async function handler(req, res) {
  const league = String(req.query.league || "nfl").toLowerCase();
  const path = LEAGUE_PATHS[league];
  if (!path || league === "soccer") {
    res.status(400).json({ league, error: "Unknown league", groups: [] });
    return;
  }
  if (NO_STANDINGS.test(path)) {
    res.setHeader("Cache-Control", "s-maxage=3600");
    res.status(200).json({ league, groups: [], note: "This sport has no team standings." });
    return;
  }
  const params = new URLSearchParams();
  if (DIVISION_LEAGUES.has(league)) params.set("level", "3");
  try {
    const [r, polled] = await Promise.all([
      fetch(`https://site.api.espn.com/apis/v2/sports/${path}/standings?${params}`, { headers: UA, signal: AbortSignal.timeout(8000) }),
      POLL_LEAGUES.has(league) ? loadRanks(path) : Promise.resolve({ ranks: new Map(), poll: null }),
    ]);
    if (!r.ok) throw new Error("ESPN responded " + r.status);
    const data = await r.json();
    const out = groups(data, polled.ranks);
    res.setHeader("Cache-Control", "s-maxage=600, stale-while-revalidate=1800");
    res.status(200).json({ league, season: data.seasons?.[0]?.displayName || data.season?.displayName || null, updated: new Date().toISOString(), poll: polled.poll, groups: out });
  } catch (e) {
    res.status(502).json({ league, error: String(e?.message || e), groups: [] });
  }
}
