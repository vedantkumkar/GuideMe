const assert = require("node:assert/strict");
const {spawnSync} = require("node:child_process");
const {mkdirSync, readFileSync, writeFileSync} = require("node:fs");
const {join, resolve} = require("node:path");
const {pathToFileURL} = require("node:url");

const root = resolve(__dirname, "../../..");
const source = readFileSync(join(root, "docs/design/ticket-034/guide-me-review.html"), "utf8");
const out = join(root, "out/s011-review-check");
const edge = process.argv[2] || "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe";
mkdirSync(out, {recursive: true});
assert.match(source, /default-src 'none'/);
assert.match(source, /prefers-reduced-motion:\s*reduce/);
assert.doesNotMatch(source, /<(?:script|link|img|iframe)\b[^>]*(?:src|href)=|@import|url\(/i);
assert.doesNotMatch(source, /\b(?:fetch|XMLHttpRequest|WebSocket|getUserMedia|speechSynthesis|localStorage)\b/);

function browserChecks() {
  const summary = {scenes: 0, layouts: 0, layoutControls: 0, orderChecks: 0, contrast: [], pathChecks: 0};
  const result = document.createElement("pre");
  result.id = "verification";
  document.body.append(result);

  function check(condition, message) {
    if (!condition) throw new Error(message);
  }

  function byId(id) { return document.getElementById(id); }

  function click(key) {
    const control = [...content.querySelectorAll("button")].find(button => button.textContent === t(key));
    check(control, "Control missing: " + key);
    control.click();
  }

  function expect(next, focus = "title", access = "off") {
    check(scene === next, "Expected " + next + ", got " + scene);
    check(document.activeElement.id === focus, "Focus in " + next + ": " + document.activeElement.id);
    check(status.textContent === t(access), "Window status in " + next);
    if (focus === "title") {
      check(getComputedStyle(document.activeElement).outlineWidth === "3px", "Heading focus outline");
      check(title.getAttribute("aria-describedby").split(" ").includes("status"), "Status associated with the heading");
    }
    summary.pathChecks++;
  }

  function escape() {
    document.activeElement.dispatchEvent(new KeyboardEvent("keydown", {key: "Escape", bubbles: true}));
  }

  function checkOrder(expected) {
    const ordered = [...content.querySelectorAll("button, input, select")].map(control =>
      control.tagName === "BUTTON" ? control.textContent : control.id);
    const names = new Set(["ask", "transcript", "language", "size", "contrast", "pace"]);
    check(ordered.join("|") === expected.map(key => names.has(key) ? key : t(key)).join("|"), "DOM order in " + scene);
    summary.orderChecks++;
  }

  function luminance(hex) {
    const linear = hex.match(/[\da-f]{2}/gi).map(value => {
      const channel = parseInt(value, 16) / 255;
      return channel <= .04045 ? channel / 12.92 : ((channel + .055) / 1.055) ** 2.4;
    });
    return linear[0] * .2126 + linear[1] * .7152 + linear[2] * .0722;
  }

  try {
    const root = document.documentElement;
    check(scene === "home" && status.textContent === t("off"), "Consent default");
    checkOrder(["task", "voice", "ask", "find", "language", "preferences"]);
    click("voice"); expect("mic");
    click("type"); expect("home", "ask");
    click("find"); expect("home", "ask");
    check(byId("ask").getAttribute("aria-invalid") === "true", "Invalid text hint");
    click("voice"); click("micAllow"); expect("capture");
    click("speak"); expect("transcript", "transcript");
    check(byId("transcript").value === t("task") && byId("context").textContent === t("micOff"), "Transcript and mic status");
    byId("transcript").dispatchEvent(new KeyboardEvent("keydown", {key: "Enter", bubbles: true}));
    expect("window");
    escape(); expect("home", "ask");
    click("task"); click("allow"); expect("step", "title", "on");
    checkOrder(["repeat", "pause", "stop"]);
    click("repeat"); click("repeat");
    check(announcement.textContent === t("instruction") && announcement.firstChild.dataset.repeat === "2", "Equivalent repeat");
    escape(); expect("paused");
    click("resume"); expect("window");
    click("allow"); click("stop"); expect("stopped");
    click("backHome"); expect("home");
    click("preferences"); expect("preferences");
    checkOrder(["size", "contrast", "pace", "backHome", "family"]);
    byId("size").value = "large";
    byId("size").dispatchEvent(new Event("change"));
    check(getComputedStyle(root).fontSize === "36px", "200% preference");
    byId("contrast").value = "high";
    byId("contrast").dispatchEvent(new Event("change"));
    check(root.dataset.contrast === "high", "High contrast preference");
    click("family"); expect("family");
    click("backSettings"); expect("preferences", "open-family");
    click("backHome"); expect("home", "open-settings");

    const textPairs = [
      ["ink", "paper"], ["ink", "surface"], ["ink", "tint"], ["muted", "paper"],
      ["muted", "surface"], ["primary", "surface"], ["alert", "alert-bg"], ["alert", "surface"]
    ];
    const boundaryPairs = [
      ["line", "surface"], ["line", "paper"], ["line", "tint"], ["primary", "tint"],
      ["focus", "surface"], ["focus", "paper"], ["focus", "tint"], ["focus", "alert-bg"]
    ];
    for (const theme of ["normal", "high"]) {
      root.dataset.contrast = theme;
      const css = getComputedStyle(root);
      const ratios = [];
      for (const [pairs, threshold] of [[textPairs, 4.5], [boundaryPairs, 3]]) {
        const category = [];
        for (const [foreground, background] of pairs) {
          const light = [foreground, background].map(role => luminance(css.getPropertyValue("--" + role)));
          const ratio = (Math.max(...light) + .05) / (Math.min(...light) + .05);
          check(ratio >= threshold, theme + " " + foreground + "/" + background + " " + ratio);
          category.push(ratio);
        }
        ratios.push(Math.min(...category).toFixed(2));
      }
      summary.contrast.push({theme, textPairs: textPairs.length, boundaryPairs: boundaryPairs.length, minimumText: ratios[0], minimumBoundary: ratios[1]});
    }
    root.dataset.contrast = "normal";
    for (const lang of languages) {
      go("home");
      byId("language").value = lang;
      byId("language").dispatchEvent(new Event("change"));
      check(learner.lang === lang && document.activeElement.id === "language", "Language and focus");
      for (const sample of Object.keys(scenes)) {
        scenePicker.value = sample;
        scenePicker.dispatchEvent(new Event("change"));
        expect(sample, "title", ["step", "wrong"].includes(sample) ? "on" : "off");
        check(title.textContent === t(sample) && byId("note").textContent, "Localized title and design note");
        if (lang !== "en" && sample === "step") check(learner.querySelector('span[lang="en"]'), "Windows label language");
        summary.scenes++;
        for (const size of ["normal", "large"]) {
          root.dataset.size = size;
          check(root.scrollWidth <= root.clientWidth, "Horizontal overflow: " + [lang, sample, size, innerWidth]);
          for (const control of learner.querySelectorAll("input, select, button")) {
            const bounds = control.getBoundingClientRect();
            check(bounds.height >= 48 && bounds.width >= 48, "Small target: " + [lang, sample, size, control.textContent]);
            check(bounds.left >= 0 && bounds.right <= root.clientWidth, "Control clipped");
            check(control.tagName === "BUTTON" ? control.textContent.trim() : control.labels.length === 1, "Control name");
            summary.layoutControls++;
          }
          summary.layouts++;
        }
      }
    }
    summary.viewport = [innerWidth, innerHeight];
    summary.contentWidth = root.clientWidth;
    result.textContent = JSON.stringify(summary);
  } catch (error) {
    result.textContent = "FAIL: " + error.stack;
  }
}

const fixture = join(out, "verification.html");
writeFileSync(fixture, source.replace("</body>", "<script>(" + browserChecks.toString() + ")()</script></body>"));
for (const size of ["1440,900", "500,900"]) {
  const run = spawnSync(edge, [
    "--headless", "--disable-gpu", "--disable-background-networking", "--no-first-run",
    "--user-data-dir=" + join(out, "edge-" + size.split(",")[0]),
    "--window-size=" + size, "--dump-dom", pathToFileURL(fixture).href
  ], {encoding: "utf8", timeout: 25000, windowsHide: true});
  assert.equal(run.status, 0, run.error?.message || "Edge exited early");
  const result = run.stdout.match(/<pre id="verification">([^<]*)<\/pre>/)?.[1];
  assert.ok(result && !result.startsWith("FAIL"), result || "No result from browser");
  const summary = JSON.parse(result);
  const windowWidth = Number(size.split(",")[0]);
  // Edge reports the content viewport inside the requested window dimensions.
  assert.ok(Math.abs(summary.viewport[0] - windowWidth) <= 48, JSON.stringify(summary.viewport));
  console.log(JSON.stringify(summary));
}
console.log("PASS: page links no resources, ships a restrictive CSP, and declares reduced motion.");
