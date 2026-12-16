// GameDay Radar — live scores backend
// Serverless function (Vercel). Pulls the day's games + live scores from ESPN's
// free public scoreboard feed and normalizes them to the shape the app renders.
// No API key required. Data is informational; team names/logos belong to the leagues.

const LEAGUE_PATHS = {
  // Professional
  nfl: "football/nfl",
  nba: "basketball/nba",
  wnba: "basketball/wnba",
  mlb: "baseball/mlb",
  nhl: "hockey/nhl",
  // College (free on the same ESPN feed)
  "college-football": "football/college-football",
  "mens-college-basketball": "basketball/mens-college-basketball",
  "womens-college-basketball": "basketball/womens-college-basketball",
  "college-baseball": "baseball/college-baseball",
  "college-hockey": "hockey/mens-college-hockey",
  // Soccer leagues
  "soccer-epl": "soccer/eng.1",
  "soccer-laliga": "soccer/esp.1",
  "soccer-ucl": "soccer/uefa.champions",
  "soccer-mls": "soccer/usa.1",
  soccer: "soccer/eng.1", // default soccer = EPL (in season in December)
};

// By default ESPN's college scoreboards only list games with ranked teams.
// These groups ask for every Division I game (FBS for football).
const LEAGUE_GROUPS = {
  "college-football": "80",
  "mens-college-basketball": "50",
  "womens-college-basketball": "50",
};

// Streaming services (subscription) vs. broadcast/cable (treated as "free over your TV provider").
const STREAMING = [
  "ESPN+", "Peacock", "Paramount+", "Max", "Fubo", "Sling", "Prime Video",
  "Amazon", "Apple TV", "NFL+", "NBA League Pass", "MLB.TV", "ESPN Deportes+",
];
function isStreaming(name) {
  const n = (name || "").toLowerCase();
  return STREAMING.some((s) => n.includes(s.toLowerCase())) || n.includes("+");
}

function stateToStatus(state) {
  if (state === "in") return "live";
  if (state === "post") return "final";
  return "sched"; // "pre"
}

// Hockey => "P2 · 11:48"; others => ESPN's own short detail (e.g. "7:23 - 2nd").
function liveClock(league, status) {
  const clock = status?.displayClock || "";
  const period = status?.period || 0;
  if (league === "nhl" && period) {
    const p = period > 3 ? "OT" : "P" + period;
    return clock ? p + " · " + clock : p;
  }
  return status?.type?.shortDetail || clock || "Live";
}

function pickColor(hex, fallback) {
  if (hex && /^[0-9a-fA-F]{6}$/.test(hex)) return "#" + hex;
  return fallback || "#2a3441";
}

function mapEvent(ev, league) {
  const comp = (ev.competitions && ev.competitions[0]) || {};
  const competitors = comp.competitors || [];
  const home = competitors.find((c) => c.homeAway === "home") || competitors[0] || {};
  const away = competitors.find((c) => c.homeAway === "away") || competitors[1] || {};
  const st = ev.status || comp.status || {};
  const state = st?.type?.state;
  const status = stateToStatus(state);

  const team = (c) => {
    const t = c.team || {};
    return {
      ab: t.abbreviation || "",
      name: t.shortDisplayName || t.name || t.displayName || "",
      city: t.location || "",
      c: pickColor(t.color),
    };
  };

  // Broadcasts can be at the competition or event level.
  const bcasts = comp.broadcasts || ev.broadcasts || [];
  const names = [];
  bcasts.forEach((b) => (b.names || [b.name]).forEach((n) => { if (n && !names.includes(n)) names.push(n); }));
  const watch = names.map((n) => (isStreaming(n) ? { s: n, stream: 1 } : { s: n }));

  const g = {
    id: ev.id,
    startISO: ev.date,
    status,
    a: team(away),
    b: team(home),
    watch,
  };

  if (status === "live" || status === "final") {
    g.score = { a: parseInt(away.score, 10) || 0, b: parseInt(home.score, 10) || 0 };
  }
  if (status === "live") g.clock = liveClock(league, st);
  return g;
}

export default async function handler(req, res) {
  const league = (req.query.league || "nhl").toLowerCase();
  const path = LEAGUE_PATHS[league] || LEAGUE_PATHS.nhl;
  // Optional date, YYYYMMDD (8 digits). Omitted => ESPN picks the slate,
  // which can still be yesterday's in the morning, so the app sends a date for daily sports.
  const date = /^\d{8}$/.test(req.query.date || "") ? req.query.date : "";
  const params = new URLSearchParams();
  if (date) params.set("dates", date);
  if (LEAGUE_GROUPS[league]) {
    params.set("groups", LEAGUE_GROUPS[league]);
    params.set("limit", "500");
  }
  const query = params.toString();
  const url = `https://site.api.espn.com/apis/site/v2/sports/${path}/scoreboard` + (query ? `?${query}` : "");

  try {
    const r = await fetch(url, { headers: { "User-Agent": "GameDayRadar/1.0" } });
    if (!r.ok) throw new Error("ESPN responded " + r.status);
    const data = await r.json();
    const events = data.events || [];
    const games = events.map((ev) => mapEvent(ev, league));

    res.setHeader("Cache-Control", "s-maxage=30, stale-while-revalidate=60");
    res.status(200).json({ league, date: date || null, updated: new Date().toISOString(), count: games.length, games });
  } catch (err) {
    res.status(502).json({ league, date: date || null, error: String(err && err.message || err), games: [] });
  }
}
