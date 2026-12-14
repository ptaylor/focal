import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const read = (rel) => fs.readFileSync(path.join(ROOT, rel), "utf8");
const exists = (rel) => fs.existsSync(path.join(ROOT, rel));

function pngSize(rel) {
  const buf = fs.readFileSync(path.join(ROOT, rel));
  assert.equal(buf.subarray(0, 8).toString("hex"), "89504e470d0a1a0a", `${rel} is not a PNG`);
  return { width: buf.readUInt32BE(16), height: buf.readUInt32BE(20) };
}

test("web app manifest is valid and installable", () => {
  const manifest = JSON.parse(read("manifest.webmanifest"));
  assert.equal(manifest.name, "Focal — Irish pronunciation");
  assert.equal(manifest.short_name, "Focal");
  assert.equal(manifest.start_url, "./");
  assert.equal(manifest.scope, "./");
  assert.equal(manifest.display, "standalone");
  assert.match(manifest.background_color, /^#[0-9a-f]{6}$/i);
  assert.match(manifest.theme_color, /^#[0-9a-f]{6}$/i);
  const sizes = new Set(manifest.icons.map((i) => i.sizes));
  assert.ok(sizes.has("192x192"));
  assert.ok(sizes.has("512x512"));
  assert.ok(manifest.icons.some((i) => i.purpose === "maskable" && i.sizes === "512x512"));
  for (const icon of manifest.icons) assert.ok(exists(icon.src), `missing ${icon.src}`);
});

test("icons have the sizes they claim", () => {
  assert.deepEqual(pngSize("icons/icon-192.png"), { width: 192, height: 192 });
  assert.deepEqual(pngSize("icons/icon-512.png"), { width: 512, height: 512 });
  assert.deepEqual(pngSize("icons/icon-512-maskable.png"), { width: 512, height: 512 });
  assert.deepEqual(pngSize("icons/icon-180.png"), { width: 180, height: 180 });
  const manifest = JSON.parse(read("manifest.webmanifest"));
  for (const icon of manifest.icons) {
    const [w, h] = icon.sizes.split("x").map(Number);
    assert.deepEqual(pngSize(icon.src), { width: w, height: h }, icon.src);
  }
});

test("index.html is a static PWA shell with no inline script", () => {
  const html = read("index.html");
  assert.match(html, /^<!doctype html>/);
  assert.match(html, /<html lang="en">/);
  assert.match(html, /<meta name="viewport" content="[^"]*viewport-fit=cover/);
  assert.match(html, /<meta name="theme-color" content="#123d2e">/);
  assert.match(html, /<meta name="apple-mobile-web-app-capable" content="yes">/);
  assert.match(html, /<meta name="version" content="v\d+\.\d+">/);
  assert.match(html, /<link rel="manifest" href="manifest\.webmanifest">/);
  assert.match(html, /<link rel="apple-touch-icon" href="icons\/icon-180\.png">/);
  assert.match(html, /<script type="module" src="\.\/js\/app\.js"><\/script>/);
  assert.equal((html.match(/<script/g) || []).length, 1, "only the module entry may be a script");
  assert.ok(!/<script(?![^>]*\bsrc=)/.test(html), "inline <script> is not allowed under CSP script-src 'self'");
  assert.match(html, /http-equiv="Content-Security-Policy" content="[^"]*connect-src 'self' https:\/\/synthesis\.abair\.ie/);
  assert.match(html, /script-src 'self'/);
  assert.ok(!html.includes("/api/pronounce"));
  assert.ok(!html.includes("/api/audio"));
  assert.ok(html.includes("Works offline"));
  assert.ok(html.includes("Pressing play sends this word directly from your browser to synthesis.abair.ie"));
});

test("every local href/src in index.html resolves to a file", () => {
  const html = read("index.html");
  const refs = [...html.matchAll(/\b(?:href|src)="([^"]+)"/g)].map((m) => m[1]);
  for (const ref of refs) {
    if (ref.startsWith("#") || ref.startsWith("http://") || ref.startsWith("https://") || ref.startsWith("data:")) continue;
    const clean = ref.split("#")[0].split("?")[0];
    assert.ok(exists(clean), `index.html references missing file: ${ref}`);
  }
});

test("service worker shell is versioned and every shell URL exists", () => {
  const sw = read("sw.js");
  const version = sw.match(/const VERSION = "(v\d+\.\d+)";/);
  assert.ok(version, "sw.js needs a const VERSION = \"vX.Y\" stamp");
  const html = read("index.html");
  assert.equal(html.match(/<meta name="version" content="(v\d+\.\d+)">/)[1], version[1],
    "index.html and sw.js versions must match (publish.sh stamps both)");
  const urlsBlock = sw.match(/const SHELL_URLS = \[([\s\S]*?)\];/)[1];
  const urls = [...urlsBlock.matchAll(/"([^"]+)"/g)].map((m) => m[1]);
  assert.ok(urls.includes("./"));
  for (const required of ["./index.html", "./manifest.webmanifest", "./js/app.js", "./js/engine.js",
    "./icons/icon-192.png", "./icons/icon-512.png", "./icons/icon-512-maskable.png", "./icons/icon-180.png"]) {
    assert.ok(urls.includes(required), `shell is missing ${required}`);
  }
  for (const url of urls) {
    assert.ok(url.startsWith("./"), `${url} must be relative so GitHub Pages subpaths work`);
    assert.ok(!url.includes("abair"), "audio is not cached by the service worker");
    const rel = url === "./" ? "index.html" : url.slice(2);
    assert.ok(exists(rel), `shell URL has no file: ${url}`);
  }
  assert.ok(sw.includes('key.startsWith("focal-shell-")'));
  assert.ok(sw.includes("url.origin !== self.location.origin"));
  assert.ok(sw.includes("cache.match(request, { ignoreSearch: true })"));
});

test("app module is local, imports the engine and has no API calls", () => {
  const app = read("js/app.js");
  assert.match(app, /import \{ pronounce, listRules \} from "\.\/engine\.js";/);
  assert.ok(!app.includes("/api/"));
  assert.ok(!app.includes("fetchJSON"));
  assert.ok(app.includes("navigator.serviceWorker.register(\"./sw.js\")"));
  assert.ok(app.includes("beforeinstallprompt"));
  assert.ok(app.includes("appinstalled"));
  assert.ok(app.includes("data.audio.url"));
  // Audio goes straight to ABAIR from the static page, not via a server proxy.
  assert.ok(!app.includes("/api/audio"));
  const engine = read("js/engine.js");
  assert.ok(engine.includes("https://synthesis.abair.ie/api/synthesise"));
  assert.ok(!/document\.|window\.|localStorage/.test(engine), "engine.js must stay DOM-free and storage-free");
});

test("publish.sh is valid, executable and whitelists only site files", () => {
  const st = fs.statSync(path.join(ROOT, "publish.sh"));
  assert.ok((st.mode & 0o111) !== 0, "publish.sh must be executable");
  const syntax = spawnSync("bash", ["-n", "publish.sh"], { cwd: ROOT, encoding: "utf8" });
  assert.equal(syntax.status, 0, syntax.stderr);
  const script = read("publish.sh");
  assert.ok(script.includes("URL=\"https://ptaylor.github.io/focal/\""));
  assert.ok(script.includes('PAGES_BRANCH="${PUBLISH_BRANCH:-public}"') || script.includes('PAGES_BRANCH="public"'));
  const whitelist = script.match(/SITE_FILES=\(([\s\S]*?)\)/)[1];
  for (const entry of ["index.html", "manifest.webmanifest", "sw.js", "js", "icons"]) {
    assert.match(whitelist, new RegExp(`(^|\\s)${entry.replace(".", "\\.")}(\\s|$)`), `SITE_FILES must include ${entry}`);
  }
  for (const privateEntry of ["test", "tools", "node_modules", "README.md", "publish.sh"]) {
    assert.ok(!new RegExp(`(^|\\s)${privateEntry.replace(".", "\\.")}(\\s|$)`).test(whitelist),
      `SITE_FILES must not publish ${privateEntry}`);
  }
  assert.ok(script.includes("focal-shell-") || script.includes("const VERSION"));
  assert.ok(script.includes("content=\\\"${NEXT_VERSION}\\\"") || script.includes("content=\"${NEXT_VERSION}\""));
});

test("icon tooling is executable and documents its outputs", () => {
  const st = fs.statSync(path.join(ROOT, "tools/make-icons.sh"));
  assert.ok((st.mode & 0o111) !== 0, "tools/make-icons.sh must be executable");
  const syntax = spawnSync("sh", ["-n", "tools/make-icons.sh"], { cwd: ROOT, encoding: "utf8" });
  assert.equal(syntax.status, 0, syntax.stderr);
  const script = read("tools/make-icons.sh");
  assert.ok(script.includes("icons/icon-512-maskable.png"));
  assert.ok(script.includes("Assisted-by:"));
});

test("the static site has no Python or server-side dependency", () => {
  for (const legacy of ["focal.py", "test_focal.py", "install.sh"]) {
    assert.ok(!exists(legacy), `${legacy} should be gone after the PWA rewrite`);
  }
  const html = read("index.html");
  assert.ok(!html.includes("/api/"));
  assert.ok(!read("js/app.js").includes("/api/"));
});
