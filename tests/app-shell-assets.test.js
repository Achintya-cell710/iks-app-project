"use strict";

const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");

const root = path.resolve(__dirname, "..");
const html = fs.readFileSync(path.join(root, "index.html"), "utf8");

test("all local HTML src and href assets exist", () => {
  const references = [...html.matchAll(/(?:src|href)=["']([^"']+)["']/g)]
    .map((match) => match[1])
    .filter((value) => !/^(?:[a-z]+:|#|\/|data:)/i.test(value));
  for (const reference of references) {
    const localPath = decodeURIComponent(reference.split(/[?#]/, 1)[0]);
    assert.ok(fs.existsSync(path.join(root, localPath)), "Missing local asset: " + reference);
  }
});

test("brand name is consistent across web and Android display metadata", () => {
  const manifest = JSON.parse(fs.readFileSync(path.join(root, "manifest.json"), "utf8"));
  const workflow = fs.readFileSync(path.join(root, ".github/workflows/android-apk.yml"), "utf8");
  assert.equal(manifest.name, "KalaDrushti · कालदृष्टी");
  assert.ok(html.includes("<title>KalaDrushti · कालदृष्टी</title>"));
  assert.ok(workflow.includes('"appName":"KalaDrushti"'));
  assert.ok(workflow.includes("application: label='KalaDrushti'"));
  assert.ok(workflow.includes('"appId":"in.kaladrishti.app"'), "Keep the existing Android application ID for upgrade compatibility");
});

test("every declared manifest icon exists", () => {
  const manifest = JSON.parse(fs.readFileSync(path.join(root, "manifest.json"), "utf8"));
  for (const icon of manifest.icons || []) {
    assert.ok(fs.existsSync(path.join(root, icon.src)), "Missing manifest icon: " + icon.src);
  }
});

test("every registered service worker points to an existing file", () => {
  const registrations = [...html.matchAll(/serviceWorker\.register\(["']([^"']+)["']/g)];
  for (const registration of registrations) {
    assert.ok(fs.existsSync(path.join(root, registration[1])), "Missing service worker: " + registration[1]);
  }
});

test("inline application scripts parse successfully", () => {
  const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map((match) => match[1]);
  assert.ok(scripts.length > 0, "Expected at least one inline application script");
  for (const source of scripts) assert.doesNotThrow(() => new Function(source));
});

test("selection feedback uses an in-control pulse instead of a pointer focus box", () => {
  assert.ok(html.includes('button:focus:not(:focus-visible),a:focus:not(:focus-visible),[role="button"]:focus:not(:focus-visible){outline:none!important}'));
  assert.ok(html.includes('animation:kd-selection-wave 480ms'));
  assert.ok(html.includes('@keyframes kd-selection-wave'));
  assert.ok(html.includes('@media(prefers-reduced-motion:reduce){.kd-selection-wave'));
  assert.ok(html.includes('installSelectionFeedback'));
  assert.ok(html.includes("addEventListener('pointerdown'"));
  assert.ok(html.includes("addEventListener('keydown'"));
});


test("tablet city search keeps the search view in normal flow and refreshes results on viewport/input changes", () => {
  assert.ok(html.includes(".sheet.search-open{height:auto;max-height:calc(var(--vvh,100dvh) - 16px);min-height:0;overflow-y:auto}"));
  assert.ok(html.includes(".sheet.search-open #v-search:not([hidden]){display:block;height:auto;min-height:0;overflow:visible}"));
  assert.ok(html.includes("max-height:min(220px,calc(var(--vvh,100dvh) - 190px))"));
  assert.ok(html.includes(".sw.keyboard-open{top:var(--vvtop,0px);bottom:auto;height:var(--vvh,100dvh)"));
  assert.ok(html.includes("addEventListener('search',e=>rs(e.target.value))"));
  assert.ok(html.includes("addEventListener('keyup',e=>{if(e.key==='Backspace'||e.key==='Delete'||e.key.length===1)rs(e.target.value)}"));
  assert.ok(html.includes("visualViewport.addEventListener('resize',()=>{if(!SW.hidden"));
  assert.ok(html.includes("requestAnimationFrame(()=>{syncSheetViewport();rs(q.value)})"));
});


test("Utsav Darshan script is cache-busted and its external JavaScript parses", () => {
  const match = html.match(/<script src=["']([^"']*utsav-darshan\.js[^"']*)["']/);
  assert.ok(match, "Utsav Darshan script must be loaded");
  assert.match(match[1], /[?&]v=20270101-selected-day-festivals1$/, "Utsav script URL must change when its implementation changes");
  const scriptPath = match[1].split("?")[0];
  const source = fs.readFileSync(path.join(root, scriptPath), "utf8");
  assert.doesNotThrow(() => new Function(source), "Utsav Darshan script must parse");
  assert.match(source, /function installCalendarPicker\(/, "Calendar selector must be initialized");
  assert.match(source, /function renderLists\(/, "Observance list must be rendered");
});


test("Utsav manual calendar picker initializes its state to the visible default", () => {
  const match = html.match(/<script src=["']([^"']*utsav-darshan\.js[^"']*)["']/);
  assert.ok(match, "Expected Utsav script reference");
  const source = fs.readFileSync(path.join(root, match[1].split("?")[0]), "utf8");
  assert.match(source, /if\(!manualCalendar\)manualCalendar='marathi';/);
  assert.match(source, /value:manualCalendar/);
  assert.match(source, /return calendarMode==='manual' \? profiles\.find\(p=>p\.id===manualCalendar\) : autoProfile\(\);/);
});


test("Utsav uses accessible custom calendar pickers instead of native select controls", () => {
  const source = fs.readFileSync(path.join(root, "assets/utsav-darshan.js"), "utf8");
  assert.match(source, /function createCustomPicker\(/);
  assert.match(source, /setAttribute\('role','listbox'\)/);
  assert.match(source, /setAttribute\('role','option'\)/);
  assert.match(source, /event\.key==='Escape'/);
  assert.match(source, /event\.key==='ArrowDown'/);
  assert.doesNotMatch(source, /createElement\('select'\)/);
});

test("selecting a Utsav event scrolls to its animated detail panel with reduced-motion support", () => {
  const source = fs.readFileSync(path.join(root, "assets/utsav-darshan.js"), "utf8");
  assert.match(source, /function revealDetails\(/);
  assert.match(source, /scrollIntoView\(\{behavior:window\.matchMedia/);
  assert.match(source, /revealDetails\(\)/);
  assert.ok(html.includes("@keyframes kd-detail-rise"));
  assert.ok(html.includes("@media(prefers-reduced-motion:reduce){.kd-picker-menu"));
});


test("web identity artwork and original Android launcher source are retained", () => {
  const icon = fs.readFileSync(path.join(root, "assets/kaladrishti-golden-eye.svg"), "utf8");
  const manifest = JSON.parse(fs.readFileSync(path.join(root, "manifest.json"), "utf8"));
  const workflow = fs.readFileSync(path.join(root, ".github/workflows/android-apk.yml"), "utf8");
  assert.match(icon, /<svg/i, "Web icon artwork must remain a valid SVG");
  assert.ok(manifest.icons.some((item) => item.src === "assets/kaladrishti-golden-eye.svg"));
  assert.ok(workflow.includes("kaladrishti-launcher-original.webp"), "Android packaging must use the user-approved original artwork");
  assert.ok(fs.existsSync(path.join(root, "assets/kaladrishti-launcher-original.webp")));
});

test("Rahu Kaal preview follows the selected location instead of being Pune-only", () => {
  assert.match(html, /const segments=\[8,2,7,5,6,4,3\]/);
  assert.match(html, /locationTimeZone\(loc\)/);
  assert.match(html, /rahu-status.*loc\.name/);
  assert.match(html, /Location-specific preview estimate/);
  assert.doesNotMatch(html, /const isPune=/);
});

test("Wheel of time month labels counter-rotate and Samvat date panel avoids invented Vikram lunar dates", () => {
  assert.match(html, /class="mnd-wheel"/);
  assert.match(html, /class="mnd-label"/);
  assert.match(html, /kd-wheel-turn 240s linear infinite/);
  assert.match(html, /kd-wheel-label-counter 240s linear infinite/);
  assert.match(html, /prefers-reduced-motion:reduce/);
  assert.match(html, /function renderSamvatDates\(/);
  assert.match(html, /en-IN-u-ca-indian/);
  assert.match(html, /Vikram Samvat · year/);
  assert.match(html, /Lunar month and tithi pending verified Panchang/);
});

test("calendar shows festivals for the selected day and removes obsolete data warning", () => {
  assert.match(html, /id="calendar-selected-festivals"/);
  assert.doesNotMatch(html, /Verified daily Tithi, Nakshatra, Yoga and Karana data is not connected/);
  const source = fs.readFileSync(path.join(root, "assets/utsav-darshan.js"), "utf8");
  assert.match(source, /function renderSelectedDayFestivals\(/);
  assert.match(source, /calendarData\.events\.filter\(event=>event\.date===iso\)/);
  assert.match(source, /FESTIVALS & OBSERVANCES/);
  assert.match(source, /PRELIMINARY REFERENCE/);
});

test("location modal only closes on a deliberate backdrop pointer press", () => {
  assert.match(html, /let swBackdropPress=false/);
  assert.match(html, /SW\.addEventListener\('pointerdown',e=>\{swBackdropPress=e\.target===SW;\},true\)/);
  assert.match(html, /const backdropClick=e\.target===SW&&swBackdropPress/);
});
 
test("welcome splash is removed from rendering after its exit transition", () => {
  assert.ok(html.includes("sp.style.display='none'"));
  assert.ok(html.includes("kaladrishti:startup-ready"));
});

test("continuous starfield animation waits until the welcome transition and initial paint settle", () => {
  assert.ok(html.includes("window.addEventListener('kaladrishti:startup-ready',start,{once:true})"));
  assert.ok(html.includes("requestAnimationFrame(()=>requestAnimationFrame(()=>window.dispatchEvent(new Event('kaladrishti:startup-ready')))"));
  assert.ok(!html.includes("  start();\n})();\n\n// Pause decorative SVG motion"));
});

test("Earth and Mercury use distinct planetary colours with Earth blue-green detail", () => {
  assert.ok(html.includes("[[38,6,'#B8C5D6',3.5]"));
  assert.ok(html.includes("[80,16,'#268BD2',5]"));
  assert.ok(html.includes('fill="#59C36A"'));
});
