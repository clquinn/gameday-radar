// GameDay Radar — live scores backend
// Serverless function (Vercel). Pulls the day's games + live scores from ESPN's
// free public scoreboard feed and normalizes them to the shape the app renders.
// No API key required. Data is informational; team names/logos belong to the leagues.

export const LEAGUE_PATHS = {
  // Professional
  nfl: "football/nfl",
  ufl: "football/ufl",
  cfl: "football/cfl",
  nba: "basketball/nba",
  wnba: "basketball/wnba",
  mlb: "baseball/mlb",
  nhl: "hockey/nhl",
  pll: "lacrosse/pll",
  nll: "lacrosse/nll",
  // Tournaments, races and fight cards (no home/away teams)
  pga: "golf/pga",
  lpga: "golf/lpga",
  atp: "tennis/atp",
  wta: "tennis/wta",
  f1: "racing/f1",
  nascar: "racing/nascar-premier",
  indycar: "racing/irl",
  ufc: "mma/ufc",
  // College
  "college-football": "football/college-football",
  "mens-college-basketball": "basketball/mens-college-basketball",
  "womens-college-basketball": "basketball/womens-college-basketball",
  "college-baseball": "baseball/college-baseball",
  "college-softball": "baseball/college-softball",
  "college-hockey": "hockey/mens-college-hockey",
  "womens-college-hockey": "hockey/womens-college-hockey",
  "mens-college-soccer": "soccer/usa.ncaa.m.1",
  "womens-college-soccer": "soccer/usa.ncaa.w.1",
  "mens-college-volleyball": "volleyball/mens-college-volleyball",
  "womens-college-volleyball": "volleyball/womens-college-volleyball",
  "mens-college-lacrosse": "lacrosse/mens-college-lacrosse",
  "womens-college-lacrosse": "lacrosse/womens-college-lacrosse",
  "college-field-hockey": "field-hockey/womens-college-field-hockey",
  "mens-college-water-polo": "water-polo/mens-college-water-polo",
  "womens-college-water-polo": "water-polo/womens-college-water-polo",
  // Soccer leagues
  "soccer-epl": "soccer/eng.1",
  "soccer-laliga": "soccer/esp.1",
  "soccer-seriea": "soccer/ita.1",
  "soccer-bundesliga": "soccer/ger.1",
  "soccer-ligue1": "soccer/fra.1",
  "soccer-ligamx": "soccer/mex.1",
  "soccer-ucl": "soccer/uefa.champions",
  "soccer-uel": "soccer/uefa.europa",
  "soccer-mls": "soccer/usa.1",
  "soccer-nwsl": "soccer/usa.nwsl",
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
  "Netflix", "Disney+", "FloSports", "ESPN Unlmtd",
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

// Where to watch. Broadcasts can sit on the competition or the event; some sports only fill geoBroadcasts.
function watchOn(sources) {
  const names = [];
  const add = (n) => { if (n && !names.includes(n)) names.push(n); };
  sources.forEach((x) => (x.broadcasts || []).forEach((b) => (b.names || [b.name]).forEach(add)));
  if (!names.length) sources.forEach((x) => (x.geoBroadcasts || []).forEach((b) => add(b.media && b.media.shortName)));
  return names.map((n) => (isStreaming(n) ? { s: n, stream: 1 } : { s: n }));
}

// ESPN marks postponed/canceled games as finished ("post"), which would look like a 0-0 final.
function calledOff(st) {
  const n = st?.type?.name || "";
  if (n.includes("POSTPONED")) return "Postponed";
  if (n.includes("CANCELED") || n.includes("CANCELLED")) return "Canceled";
  return "";
}

const etDay = (iso) => new Intl.DateTimeFormat("en-CA", { timeZone: "America/New_York" }).format(new Date(iso)).replace(/-/g, "");
const who = (c) => (c && c.athlete && (c.athlete.displayName || c.athlete.fullName)) || "";
const NO_TEAM = { ab: "", name: "", city: "", c: "#2a3441" };

// Golf, tennis, racing and MMA have no two teams, so they become one titled card each.
function mapSpecial(ev, league) {
  const sport = LEAGUE_PATHS[league].split("/")[0];
  const comps = ev.competitions || [];
  const base = { kind: "event", a: NO_TEAM, b: NO_TEAM };

  if (sport === "racing") {
    const label = { FP1: "Practice 1", FP2: "Practice 2", FP3: "Practice 3", Qual: "Qualifying", SS: "Sprint Qualifying", SR: "Sprint" };
    return comps.map((c) => {
      const st = c.status || ev.status || {};
      const type = c.type?.abbreviation || "";
      const status = stateToStatus(st?.type?.state);
      const win = status === "final" && (c.competitors || []).find((x) => x.winner);
      const off = calledOff(st);
      return {
        ...base, id: c.id || ev.id, startISO: c.date || ev.date, status: off ? "final" : status, ...(off && { off }),
        title: ev.shortName || ev.name, sub: [label[type] || type || "Race", win && "Winner: " + who(win)].filter(Boolean).join(" · "),
        watch: watchOn([c, ev]),
      };
    });
  }

  if (sport === "mma") {
    const st = ev.status || comps[0]?.status || {};
    const off = calledOff(st);
    return [{
      ...base, id: ev.id, startISO: ev.date, status: off ? "final" : stateToStatus(st?.type?.state), ...(off && { off }),
      title: ev.name, sub: comps.length ? comps.length + " fights" : "", watch: watchOn([...comps, ev]),
    }];
  }

  // Golf and tennis run for several days: one card, shown on each day of the tournament.
  const st = ev.status || comps[0]?.status || {};
  const state = st?.type?.state;
  const off = calledOff(st);
  const today = etDay(Date.now());
  const startDay = etDay(ev.date), endDay = etDay(ev.endDate || ev.date);
  // Go by the tournament's dates: ESPN says "post" as soon as a day's play ends, even with days left to go.
  const status = off ? "final" : today < startDay ? "sched" : today < endDay ? "live"
    : today > endDay ? "final" : state ? stateToStatus(state) : "live";
  const top = sport === "golf" && status !== "sched" && (comps[0]?.competitors || []).find((c) => c.order === 1);
  const lead = top && who(top) ? (status === "final" ? "Winner: " : "Leader: ") + who(top) + (typeof top.score === "string" ? " " + top.score : "") : "";
  return [{
    ...base, id: ev.id, startISO: ev.date, startDay, endDay, status, ...(off && { off }),
    title: ev.name, sub: lead, watch: watchOn([...comps, ev]),
  }];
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
      // AP / Playoff ranking for college teams (ESPN sends 99 when unranked)
      ...(c.curatedRank && c.curatedRank.current >= 1 && c.curatedRank.current <= 25 ? { rank: c.curatedRank.current } : {}),
    };
  };

  const g = {
    id: ev.id,
    startISO: ev.date,
    status,
    a: team(away),
    b: team(home),
    watch: watchOn([comp, ev]),
    ...(comp.venue && comp.venue.fullName && { venue: String(comp.venue.fullName).slice(0, 80) }),   // for stadium guides
    ...(comp.venue && comp.venue.address && comp.venue.address.city && {   // tells apart stadiums with the same name (e.g. Memorial Stadium)
      venueCity: String(comp.venue.address.city + (comp.venue.address.state ? ", " + comp.venue.address.state : "")).slice(0, 60) }),
  };
  const off = calledOff(st);
  if (off) { g.off = off; g.status = "final"; return g; }

  if (status === "live" || status === "final") {
    g.score = { a: parseInt(away.score, 10) || 0, b: parseInt(home.score, 10) || 0 };
  }
  if (status === "live") g.clock = liveClock(league, st);
  return g;
}

// College football filter from Settings: FBS (80), FCS (81) or one conference.
const CF_GROUPS = new Set(["80", "81", "1", "4", "5", "8", "9", "12", "15", "17", "18", "37", "151"]);

async function loadLeague(league, date, group) {
  const path = LEAGUE_PATHS[league];
  const params = new URLSearchParams();
  if (date) params.set("dates", date);
  if (LEAGUE_GROUPS[league]) params.set("groups", league === "college-football" && CF_GROUPS.has(group) ? group : LEAGUE_GROUPS[league]);
  params.set("limit", "500");
  const url = `https://site.api.espn.com/apis/site/v2/sports/${path}/scoreboard?${params}`;
  const r = await fetch(url, { headers: { "User-Agent": "GameDayRadar/1.0" }, signal: AbortSignal.timeout(8000) });
  if (!r.ok) throw new Error("ESPN responded " + r.status);
  const data = await r.json();
  const special = /^(golf|tennis|racing|mma)\//.test(path);
  return (data.events || [])
    .flatMap((ev) => (special ? mapSpecial(ev, league) : [mapEvent(ev, league)]))
    .map((g) => ({ ...g, lg: league }));
}

export default async function handler(req, res) {
  // One league, or several separated by commas (so "All games" is one request, not dozens).
  const asked = String(req.query.league || "nhl").toLowerCase().split(",");
  const leagues = [...new Set(asked.filter((l) => Object.hasOwn(LEAGUE_PATHS, l)))];
  if (!leagues.length) leagues.push("nhl");
  const league = leagues.join(",");
  // Optional date, YYYYMMDD (8 digits). Omitted => ESPN picks the slate,
  // which can still be yesterday's in the morning, so the app always sends a date.
  const date = /^\d{8}$/.test(req.query.date || "") ? req.query.date : "";

  const group = String(req.query.group || "");
  const results = await Promise.allSettled(leagues.map((l) => loadLeague(l, date, group)));
  const games = results.flatMap((r) => (r.status === "fulfilled" ? r.value : []));
  // One league being down shouldn't hide the others; report it and carry on.
  const errors = {};
  results.forEach((r, i) => { if (r.status === "rejected") errors[leagues[i]] = String(r.reason?.message || r.reason); });
  const failed = Object.keys(errors).length;

  if (failed === leagues.length) {
    res.status(502).json({ league, date: date || null, error: Object.values(errors)[0], errors, games: [] });
    return;
  }
  res.setHeader("Cache-Control", "s-maxage=30, stale-while-revalidate=60");
  res.status(200).json({ league, date: date || null, updated: new Date().toISOString(), count: games.length, games, ...(failed && { errors }) });
}
