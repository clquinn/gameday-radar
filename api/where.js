// GameDay Radar — rough location from the visitor's internet address (Vercel's geo headers).
// Used only when the phone won't share its GPS location, so the app still follows you
// to a new city and can look up that area's channel numbers. No key, nothing stored.
export default function handler(req, res) {
  const h = (k) => {
    const v = req.headers[k];
    if (!v) return null;
    try { return decodeURIComponent(String(v)); } catch (e) { return String(v); }
  };
  res.setHeader("Cache-Control", "no-store");
  res.status(200).json({
    ok: true,
    city: h("x-vercel-ip-city"),
    region: h("x-vercel-ip-country-region"),
    country: h("x-vercel-ip-country"),
    zip: h("x-vercel-ip-postal-code"),
  });
}
