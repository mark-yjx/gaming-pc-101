// Optional browser regressions for the standalone publication.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { pathToFileURL } = require("node:url");
const playwright = require("playwright");

const url = pathToFileURL(path.resolve(__dirname, "../index.html")).href;
const names = process.argv.slice(2);
const widths = [320, 390, 768, 1440];

async function check(engine) {
  const browser = await playwright[engine].launch();
  try {
    const errors = [];
    async function localPage(options = {}) {
      // WebKit's network-offline switch also blocks file: URLs. Intercept HTTP(S)
      // in every engine so a missing embedded asset still fails the regression.
      const context = await browser.newContext({
        offline: engine !== "webkit",
        locale: "en",
        acceptDownloads: true,
        ...options,
      });
      await context.route(/^https?:/, async (route) => {
        errors.push("External resource: " + route.request().url());
        await route.abort();
      });
      return context.newPage();
    }
    const page = await localPage();
    page.on("pageerror", (error) => errors.push(String(error)));

    await page.goto(url);
    assert.equal(await page.locator("main > section.chapter").count(), 14);
    assert.equal(await page.locator("nav.index li").count(), 14);
    assert.equal(
      await page.locator("a.start").getAttribute("href"),
      "#journey",
    );
    // Focus the skip link explicitly so the test also works with platform-specific Tab preferences.
    await page.locator(".skip").focus();
    await page.keyboard.press("Enter");
    assert.equal(
      await page.evaluate(() => document.activeElement.id),
      "journey",
    );

    for (const [key, value] of [
      ["idle", "3%"],
      ["playing", "40%"],
      ["quit", "4%"],
    ]) {
      await page.locator('button[data-stage="' + key + '"]').click();
      const rows = page.locator(".usage-state:visible .usage-row");
      assert.equal(await rows.last().locator(".value").innerText(), value);
      assert.notEqual(
        await rows.nth(1).locator(".value").innerText(),
        "0 / 16 GB",
      );
    }
    for (const [profile, expected] of [
      ["8400,34", "8.10 ns"],
      ["6400,28", "8.75 ns"],
      ["6000,26", "8.67 ns"],
    ]) {
      await page.locator('button[data-profile="' + profile + '"]').click();
      assert.ok(
        (await page.locator("#cas-output .formula").innerText()).includes(
          expected,
        ),
      );
    }
    const slider = page.locator("#pipe-clock");
    await slider.focus();
    await page.keyboard.press("End");
    assert.equal(await slider.inputValue(), "7");
    assert.match(
      await page.locator("#pipe-readout").innerText(),
      /All four instructions have finished/,
    );
    await page.locator('button[data-ssdspace="tight"]').click();
    assert.match(
      await page.locator(".write-case:visible .formula").innerText(),
      /43\.5 seconds/,
    );
    assert.equal(await page.locator(".rate-cards li").count(), 3);
    assert.deepEqual(await page.locator(".net-clock li b").allTextContents(), [
      "0 ms",
      "16 ms",
      "21 ms",
      "40 ms",
    ]);
    await page.goto(url + "#irq");
    assert.equal(await page.locator("#irq").getAttribute("open"), "");

    assert.equal(await page.locator("html").getAttribute("lang"), "en");
    const switcher = page.locator(".language-link");
    assert.equal(await switcher.getAttribute("hreflang"), "zh-CN");
    assert.equal(await switcher.evaluate((a) => a.href), "https://mark-yjx.github.io/gaming-pc-101/zh-cn/#irq");

    const flipbookText = await page
      .locator(".shot")
      .evaluateAll((frames) =>
        frames.every(
          (frame) =>
            frame.querySelector("img").alt === "" &&
            frame.querySelector("figcaption").textContent.trim().length > 10,
        ),
      );
    assert.equal(
      flipbookText,
      true,
      "Each diagram has a single spoken step description",
    );
    for (const id of ["rt", "rs"]) {
      const book = page.locator("#" + id + "-book");
      const next = book.locator("[data-next]");
      await next.focus();
      await page.keyboard.press("Enter");
      assert.equal(
        await book.locator(".shot:visible").getAttribute("data-shot"),
        "1",
      );
      assert.ok(
        (await book.locator("[data-step-announce]").innerText()).includes(
          "2 /",
        ),
      );
      const download = page.waitForEvent("download");
      await book.locator("a.gif-save").click();
      const file = await download;
      assert.equal(file.suggestedFilename(), id + "-keyboard.gif");
      const data = fs.readFileSync(await file.path());
      assert.equal(data.subarray(0, 3).toString("ascii"), "GIF");
      await file.delete();
    }

    for (const width of widths) {
      await page.setViewportSize({ width, height: 850 });
      await page.locator("main details").evaluateAll((nodes) =>
        nodes.forEach((n) => {
          n.open = true;
        }),
      );
      assert.equal(
        await page.evaluate(() => document.documentElement.scrollWidth),
        width,
        engine + " viewport " + width,
      );
    }
    await page.emulateMedia({ media: "print" });
    assert.equal(await page.locator("#credits").isVisible(), true);
    assert.equal(await page.locator(".usage-summary").isVisible(), true);
    assert.deepEqual(errors, []);
    await page.context().close();

    const plain = await localPage({ javaScriptEnabled: false });
    await plain.goto(url);
    assert.equal(await plain.locator("#cas-lab .ram-specs").isVisible(), true);
    assert.equal(
      await plain.locator("#capacity-lab .fallback").isVisible(),
      true,
    );
    assert.equal(await plain.locator(".aspect-case:visible").count(), 4);
    assert.equal(
      await plain.locator("#credits a[rel=license]").isVisible(),
      true,
    );
    assert.deepEqual(errors, []);
    await plain.context().close();
    console.log(engine + " " + browser.version() + " passed");
  } finally {
    await browser.close();
  }
}

(async () => {
  for (const name of names.length ? names : ["chromium", "firefox", "webkit"]) {
    assert.ok(
      ["chromium", "firefox", "webkit"].includes(name),
      "Unknown engine: " + name,
    );
    await check(name);
  }
})().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
