# GameDay Radar

See which games are on today and **where to watch them** — free options first (broadcast / your streaming TV), with subscriptions as the fallback. A radar sweep lights up the games near you.

## What's here (MVP)

- **`index.html`** — the app UI (dark neon theme, live scoreboards, Upcoming/Live/Final tabs, per-provider channel view, demo mode).
- **`api/scores.js`** — a small serverless backend that pulls the day's games and live scores from ESPN's free public scoreboard feed and normalizes them for the app. No API key needed.

## How it works

The page calls `/api/scores?league=nhl&date=20261216` (one league, or several separated by commas). The sports shown are listed in `SPORTS` in `index.html`; their feed paths are in `LEAGUE_PATHS` in `api/scores.js`. The backend fetches ESPN, normalizes the games, and the page renders them. **Demo mode** (Settings → Demo mode) shows sample "live" games with ticking scores so the app looks alive even when nothing is really on — handy for showing people.

## Deploy (Vercel)

Zero-config. Vercel serves `index.html` as the site and `api/scores.js` as a serverless function automatically. Import the repo at [vercel.com/new](https://vercel.com/new) and deploy.

## Notes

- Team names and colors come from the free feed. **Official team logos are trademarked** and need a license for public use — the app uses drawn color crests as a stand-in for now.
- The live-scores feed is informational and unofficial (ESPN public endpoints); fine for an MVP, revisit terms before a public launch.
