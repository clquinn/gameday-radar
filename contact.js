// Shared by /about and /support.
// Contact form: tester sign-ups, problems and ideas, all to gamedayradarapp@gmail.com.
// With a Web3Forms access key it sends directly; without one it opens a pre-filled email instead.
(() => {
  const ACCESS_KEY = window.GDR_FORM_KEY || "";   // Web3Forms key for gamedayradarapp@gmail.com (meant to be public)
  const TO = "gamedayradarapp@gmail.com";
  const f = document.getElementById("cform"), st = document.getElementById("cstatus"), btn = document.getElementById("csend");
  const T = {
    tester: { hint: "Use the Google (Gmail) account that's on your Android phone or tablet. We'll add you to the test and email you a link to install the app from Google Play.", email: "Your Gmail on Android", msg: "Anything you'd like us to know? (optional)", need: false, subj: "Android tester sign-up" },
    problem: { hint: "Tell us what you were doing and what went wrong. The game or screen you were on helps a lot.", email: "Your email, so we can follow up", msg: "What happened?", need: true, subj: "Problem report" },
    idea: { hint: "What would make the app more useful for you?", email: "Your email, so we can follow up", msg: "Your idea", need: true, subj: "Suggestion" }
  };
  const type = () => f.type.value, say = (t, bad) => { st.textContent = t; st.classList.toggle("bad", !!bad); };
  function show() { const t = T[type()];
    document.getElementById("chint").textContent = t.hint;
    document.getElementById("clabEmail").textContent = t.email;
    document.getElementById("clabMsg").textContent = t.msg;
    f.message.required = t.need; say(""); }
  f.addEventListener("change", e => { if (e.target.name === "type") show(); });
  const start = f.dataset.start || "problem"; f.type.value = start;
  if (location.hash === "#problem" || location.hash === "#idea") f.type.value = location.hash.slice(1);
  show();
  f.addEventListener("submit", async e => {
    e.preventDefault(); const t = T[type()];
    const email = f.email.value.trim(), msg = f.message.value.trim();
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) { say("Please enter a valid email address.", true); f.email.focus(); return; }
    if (t.need && !msg) { say("Please add a short message.", true); f.message.focus(); return; }
    if (f.botcheck.value) return;
    const fields = { Type: t.subj, Name: f.name.value.trim(), Email: email, Device: f.device.value.trim(), Message: msg };
    if (!ACCESS_KEY) {
      const body = Object.entries(fields).filter(([k, v]) => v).map(([k, v]) => k + ": " + v).join("\n");
      window.lastMailto = "mailto:" + TO + "?subject=" + encodeURIComponent("GameDay Radar: " + t.subj) + "&body=" + encodeURIComponent(body);
      location.href = window.lastMailto;
      say("Your email app should open with this filled in. Just press Send there. If nothing opens, email us at " + TO + ".");
      return;
    }
    btn.disabled = true; say("Sending…");
    try {
      const r = await fetch("https://api.web3forms.com/submit", { method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json" },
        body: JSON.stringify({ access_key: ACCESS_KEY, subject: "GameDay Radar: " + t.subj, from_name: "GameDay Radar website", replyto: email, ...fields }) });
      const d = await r.json().catch(() => ({}));
      if (!r.ok || !d.success) throw 0;
      const wasTester = type() === "tester"; f.reset(); f.type.value = start; show();
      say(wasTester ? "Thanks! You're on the list. We'll email you a link when the test opens." : "Thanks! We got your message.");
    } catch (err) { say("Sorry, that didn't send. Please try again, or email us at " + TO + ".", true); }
    btn.disabled = false;
  });
})();
