// GameDay Radar — small photos for the "Eat and drink nearby" spots on stadium guides.
// Uses Google's Places API (New) so almost every restaurant has a real photo.
//
//   GET /api/placephoto?id=sofi-randys  ->  { uri, author, authorUrl, mapsUrl }  or  { none: true }
//
// Only the spots listed in PLACES below can be looked up, so nobody can use this
// address to run up the Google bill with other searches.
//
// Google's rules: photos are shown live (not stored), with the photographer's name
// and "Google Maps" next to them. Only the place ID is kept between requests.
//
// Vercel env var:
//   GOOGLE_MAPS_KEY   a key with "Places API (New)" turned on. Never returned.
//                     Without it, every spot gets { none: true } and the page shows an icon.

const PLACES = {
  "sofi-hollywood-park-casino": "Hollywood Park Casino, 3883 W Century Blvd, Inglewood, CA",
  "sofi-fiesta-martin":         "Fiesta Martin Bar and Grill, Inglewood, CA",
  "sofi-dulans":                "Dulan's Soul Food Kitchen, Inglewood, CA",
  "sofi-coni-seafood":          "Coni'Seafood, 3544 W Imperial Hwy, Inglewood, CA",
  "sofi-serving-spoon":         "The Serving Spoon, 1403 Centinela Ave, Inglewood, CA",
  "sofi-the-nile":              "The Nile sports bar, Inglewood, CA",
  "sofi-randys":                "Randy's Donuts, 805 W Manchester Blvd, Inglewood, CA",
};

const placeIds = new Map();   // spot id -> Google place ID (allowed to be kept)
const API = "https://places.googleapis.com/v1";

async function findPlace(key, query) {
  const r = await fetch(`${API}/places:searchText`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-Goog-Api-Key": key,
      "X-Goog-FieldMask": "places.id",
    },
    body: JSON.stringify({ textQuery: query, maxResultCount: 1 }),
  });
  if (!r.ok) throw new Error(`search ${r.status}`);
  const j = await r.json();
  return j.places && j.places[0] && j.places[0].id;
}

async function placePhoto(key, placeId) {
  const r = await fetch(`${API}/places/${encodeURIComponent(placeId)}`, {
    headers: { "X-Goog-Api-Key": key, "X-Goog-FieldMask": "photos,googleMapsUri" },
  });
  if (!r.ok) throw new Error(`details ${r.status}`);
  const d = await r.json();
  const p = d.photos && d.photos[0];
  if (!p) return null;
  const m = await fetch(`${API}/${p.name}/media?maxWidthPx=240&skipHttpRedirect=true`, {
    headers: { "X-Goog-Api-Key": key },
  });
  if (!m.ok) throw new Error(`media ${m.status}`);
  const mj = await m.json();
  const a = (p.authorAttributions && p.authorAttributions[0]) || {};
  return {
    uri: mj.photoUri,
    author: a.displayName || "",
    authorUrl: a.uri || "",
    mapsUrl: d.googleMapsUri || "",
  };
}

export default async function handler(req, res) {
  const id = String((req.query && req.query.id) || "");
  const key = process.env.GOOGLE_MAPS_KEY;
  res.setHeader("Content-Type", "application/json");
  if (!PLACES[id]) { res.statusCode = 404; return res.end(JSON.stringify({ none: true })); }
  if (!key) { res.setHeader("Cache-Control", "no-store"); return res.end(JSON.stringify({ none: true })); }
  try {
    let pid = placeIds.get(id);
    if (!pid) { pid = await findPlace(key, PLACES[id]); if (pid) placeIds.set(id, pid); }
    const out = pid ? await placePhoto(key, pid) : null;
    // A short shared copy keeps the cost down when many people open the same guide.
    res.setHeader("Cache-Control", "public, max-age=0, s-maxage=3600");
    return res.end(JSON.stringify(out || { none: true }));
  } catch (e) {
    res.setHeader("Cache-Control", "no-store");
    return res.end(JSON.stringify({ none: true }));
  }
}
