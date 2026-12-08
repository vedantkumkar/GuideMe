const assert = require("node:assert/strict");
const {spawnSync} = require("node:child_process");
const {mkdirSync, readFileSync, writeFileSync} = require("node:fs");
const {join, resolve} = require("node:path");
const {pathToFileURL} = require("node:url");

const root = resolve(__dirname, "../../..");
const edge = process.argv[2] || "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe";
const previous = join(root, "evidence/sessions/S011-accessible-design/check-prototype.cjs");
const runV1 = spawnSync(process.execPath, [previous, edge], {
  encoding: "utf8", timeout: 60000, windowsHide: true
});
process.stdout.write("v1 regression\n" + runV1.stdout);
assert.equal(runV1.status, 0, runV1.stderr || runV1.error?.message);

const out = join(root, "out/s011a-review-check");
const source = readFileSync(join(root, "docs/design/ticket-034/guide-me-review-v2.html"), "utf8");
mkdirSync(out, {recursive: true});
assert.match(source, /default-src 'none'/);
assert.match(source, /prefers-reduced-motion:\s*reduce/);
assert.doesNotMatch(source, /<(?:script|link|img|iframe)\b[^>]*(?:src|href)=|@import|url\(/i);
assert.doesNotMatch(source, /\b(?:fetch|XMLHttpRequest|WebSocket|getUserMedia|speechSynthesis|localStorage)\b/);

function checkHome(check, summary, luminance) {
  const cards = [...learner.querySelectorAll(".lesson")];
  const keys = ["document", "task", "bluetooth"];
  const action = cards[1]?.querySelector("button");
  const voice = learner.querySelector(".voice-entry");
  const request = document.getElementById("ask");
  check(cards.length === 3, "Exactly three planned lesson cards");
  cards.forEach((card, index) => {
    const heading = document.getElementById(card.getAttribute("aria-labelledby"));
    check(heading.textContent === t(keys[index]), "Card title and accessible name");
    check(card.querySelector(".lesson-state").textContent === t(index === 1 ? "sample" : "planned"), "Card availability");
    check(card.querySelectorAll("button, a, input, [tabindex]").length === Number(index === 1), "Planned card interaction");
    const rect = card.getBoundingClientRect();
    check(rect.width >= 180 && rect.left >= 0 && rect.right <= document.documentElement.clientWidth, "Card width and alignment");
  });
  check(action.textContent === t("openSample") && action.getAttribute("aria-describedby") === "task-lesson lesson-demo-note", "Named sample action");
  check(voice.textContent === t("voice") && voice.getAttribute("aria-describedby") === "voice-demo-note", "Named voice demo");
  check(document.getElementById("voice-demo-note").textContent === t("voiceDemo"), "Visible voice demo disclosure");
  check(request.labels[0].textContent === t("ask"), "Visible text request label");
  check(status.textContent === t("off"), "Visible home privacy status");

  function computedRatio(foreground, background) {
    const toHex = rgb => rgb.match(/\d+/g).map(channel => Number(channel).toString(16).padStart(2, "0")).join("");
    const light = [foreground, background].map(value => luminance(toHex(value)));
    return (Math.max(...light) + .05) / (Math.min(...light) + .05);
  }

  const noteRatios = cards.map(card => computedRatio(
    getComputedStyle(card.querySelector(".lesson-state")).color, getComputedStyle(card).backgroundColor
  ));
  const mic = getComputedStyle(voice.querySelector(".mic-disc"));
  const intro = getComputedStyle(learner.querySelector(".demo-note"));
  const paper = getComputedStyle(document.body).backgroundColor;
  const statusStyle = getComputedStyle(status);
  const textMinimum = Math.min(...noteRatios, computedRatio(intro.color, paper),
    computedRatio(statusStyle.color, statusStyle.backgroundColor));
  const micContrast = computedRatio(mic.color, mic.backgroundColor);
  check(textMinimum >= 4.5 && micContrast >= 3, "Home contrast");
  summary.homeChecks = (summary.homeChecks || 0) + 1;
  summary.homeMinimumText = Number(Math.min(summary.homeMinimumText || Infinity, textMinimum).toFixed(2));
  summary.micContrast = Number(micContrast.toFixed(2));

  if (innerWidth >= 1000 && document.documentElement.dataset.size === "normal") {
    const bounds = cards.map(card => card.getBoundingClientRect());
    check(bounds.every(rect => rect.top === bounds[0].top && rect.width >= 250), "One spacious desktop row");
    const bottom = Math.round(Math.max(...bounds.map(rect => rect.bottom)));
    check(bottom <= innerHeight, "Cards fit in standard desktop viewport: " + bottom + " / " + innerHeight);
    summary.compactChecks = (summary.compactChecks || 0) + 1;
    summary.lowestCardEdge = Math.max(summary.lowestCardEdge || 0, bottom);
  }
}

// Reuse every baseline browser assertion. Only Home's revised tab order, the renamed
// sample action and the added Home checks differ from the preserved v1 checker.
const baseline = readFileSync(previous, "utf8");
const browser = baseline.slice(baseline.indexOf("function browserChecks()"), baseline.indexOf("\nconst fixture"));
function adapt(sourceText, oldCode, newCode) {
  assert.equal(sourceText.split(oldCode).length, 2, "Expected one baseline hook: " + oldCode);
  return sourceText.replace(oldCode, newCode);
}
let adapted = adapt(browser, '    const control = [...content.querySelectorAll("button")]', '    if (key === "task") key = "openSample";\n    const control = [...learner.querySelectorAll("button")]');
adapted = adapt(adapted, 'const ordered = [...content.querySelectorAll("button, input, select")]', 'const ordered = [...learner.querySelectorAll("button, input, select")]');
adapted = adapt(adapted, 'checkOrder(["task", "voice", "ask", "find", "language", "preferences"]);',
  'checkOrder(["language", "preferences", "voice", "ask", "find", "openSample"]);');
adapted = adapt(adapted, "          summary.layouts++;", '          if (sample === "home") checkHome(check, summary, luminance);\n          summary.layouts++;');
const fixture = join(out, "verification.html");
const testScript = "\n" + checkHome.toString() + "\n(" + adapted + ")()\n";
writeFileSync(fixture, source.replace("</body>", "<script>" + testScript + "</script></body>"));

console.log("v2 regression and Home");
for (const size of ["1440,900", "500,900"]) {
  const edgeRun = spawnSync(edge, [
    "--headless", "--disable-gpu", "--disable-background-networking", "--no-first-run",
    "--user-data-dir=" + join(out, "edge-" + size.split(",")[0]),
    "--window-size=" + size, "--dump-dom", pathToFileURL(fixture).href
  ], {encoding: "utf8", timeout: 25000, windowsHide: true});
  assert.equal(edgeRun.status, 0, edgeRun.error?.message || "Edge exited early");
  const result = edgeRun.stdout.match(/<pre id="verification">([^<]*)<\/pre>/)?.[1];
  assert.ok(result && !result.startsWith("FAIL"), result || "No result from browser");
  const summary = JSON.parse(result);
  assert.ok(Math.abs(summary.viewport[0] - Number(size.split(",")[0])) <= 48, JSON.stringify(summary.viewport));
  assert.equal(summary.homeChecks, 6);
  assert.equal(summary.compactChecks || 0, summary.viewport[0] >= 1000 ? 3 : 0);
  console.log(JSON.stringify(summary));
}
console.log("PASS: v2 keeps the offline restrictions and reduced-motion rule.");
