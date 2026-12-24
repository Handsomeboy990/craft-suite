// Films each page in Chromium at 1920x1080 and notes when its timeline
// starts, so the caption file lines up with the picture.
const { chromium } = require("playwright");
const fs = require("fs");
(async () => {
  const [dir, out, ...names] = process.argv.slice(2);
  const b = await chromium.launch({ executablePath: process.env.CHROME_EXE });
  const timing = {};
  for (const n of names) {
    const ctx = await b.newContext({ viewport: { width: 1920, height: 1080 }, recordVideo: { dir: out + "/raw-" + n, size: { width: 1920, height: 1080 } } });
    const t0 = Date.now();
    const p = await ctx.newPage();
    await p.goto("file://" + dir + "/" + n + ".html");
    await p.evaluate(() => document.fonts.ready);
    await p.waitForTimeout(300);
    const startAt = (Date.now() - t0) / 1000;
    await p.evaluate(() => window.__start());
    await p.waitForFunction(() => window.__done === true, null, { timeout: 600000, polling: 100 });
    timing[n] = { start: startAt };
    await ctx.close();
    const f = fs.readdirSync(out + "/raw-" + n).find(x => x.endsWith(".webm"));
    fs.renameSync(out + "/raw-" + n + "/" + f, out + "/" + n + ".webm");
    fs.rmdirSync(out + "/raw-" + n);
  }
  fs.writeFileSync(out + "/timing.json", JSON.stringify(timing, null, 1));
  await b.close();
})();
