// Captures the Control Center panels the video shows, in one language:
// CC_LANG=en node capture_control_center.js <out dir>, with the Control
// Center served on 127.0.0.1:7399. Only panels holding agent and model
// names are kept: no project name, path or person reaches a frame.
const { chromium } = require("playwright");
(async () => {
  const out = process.argv[2];
  const b = await chromium.launch({ executablePath: process.env.CHROME_EXE });
  const ctx = await b.newContext({ viewport: { width: 1920, height: 1080 }, colorScheme: "dark", deviceScaleFactor: 1 });
  await ctx.addInitScript((lang) => { localStorage.setItem("cc.lang", lang); localStorage.setItem("cc.theme", "dark"); localStorage.setItem("cc.period", "7"); localStorage.setItem("cc.tab", "consumption"); }, process.env.CC_LANG || "fr");
  const p = await ctx.newPage();
  await p.goto("http://127.0.0.1:7399/", { waitUntil: "domcontentloaded" });
  await p.waitForSelector("#view", { timeout: 240000 });
  await (await p.$(".figs")).screenshot({ path: out + "/figs.png" });
  const panels = await p.$$("#view section.panel");
  for (const s of panels) { const h = await s.$eval("h2", n => n.textContent); if (h.match(/^(Où|Where)/)) { const sub = await s.$$("div.scroll"); await sub[1].screenshot({ path: out + "/by-agent.png" }); } }
  await p.click("#tab-models"); await p.waitForTimeout(500);
  for (const s of await p.$$("#view section.panel")) {
    const h = await s.$eval("h2", n => n.textContent);
    if (h.match(/^Dispatches/)) await s.screenshot({ path: out + "/dispatches.png" });
    if (h.match(/^(Conformité|Tier conformance)/)) await s.screenshot({ path: out + "/tiers.png" });
  }
  await b.close();
})();
