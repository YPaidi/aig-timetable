"""Build the installable PWA version of the AIG timetable.

Usage:  python build_pwa.py
Reads timetable.html (the single-file version) and writes the folder docs/ plus pwa.zip.
GitHub Pages serves docs/ (Settings > Pages > Deploy from branch: main, folder /docs).
Run it again after every change to timetable.html so both versions stay the same.
"""
import datetime, hashlib, json, pathlib, shutil, zipfile
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parent
SRC = ROOT / "timetable.html"
OUT = ROOT / "docs"
NAME = "AIG Timetable"
ACCENT, BG_LIGHT = "#2f4b8f", "#f5f4f0"


def replace_once(s, old, new):
    if s.count(old) != 1:
        raise SystemExit(f"Could not find a unique place for: {old[:60]!r}")
    return s.replace(old, new)


HEAD = f"""<link rel="manifest" href="manifest.webmanifest">
<meta name="theme-color" content="{ACCENT}" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#16171a" media="(prefers-color-scheme: dark)">
<link rel="icon" type="image/png" sizes="192x192" href="icons/icon-192.png">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="{NAME}">
"""

APP_JS = """
/* ---- PWA: offline support and automatic updates (the Install app button lives in timetable.html) ---- */
if('serviceWorker' in navigator&&location.protocol!=='file:'){
  const hadController=!!navigator.serviceWorker.controller;let reloaded=false;
  navigator.serviceWorker.addEventListener('controllerchange',()=>{if(hadController&&!reloaded){reloaded=true;location.reload()}});
  navigator.serviceWorker.register('sw.js',{updateViaCache:'none'}).then(reg=>{
    const check=()=>reg.update().catch(()=>{});
    document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible')check()});
    setInterval(check,60*60*1000);
  }).catch(()=>{});
}
"""

SW = """/* Service worker: keeps the timetable available offline.
   Pages: network first, always checked with the server (no-cache), cached copy when offline.
   GitHub Pages sends max-age=600, so without no-cache the browser could hand back a 10-minute-old page.
   Icons and manifest: cache first. */
const CACHE='aig-timetable-__VERSION__';
const ASSETS=['./','index.html','manifest.webmanifest','icons/icon-192.png','icons/icon-512.png','icons/icon-maskable-512.png','icons/apple-touch-icon.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(ASSETS.map(u=>new Request(u,{cache:'reload'})))).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
  const req=e.request;
  if(req.method!=='GET'||new URL(req.url).origin!==location.origin)return;
  if(req.mode==='navigate'){
    e.respondWith(fetch(req.url,{cache:'no-cache',credentials:'same-origin'}).then(res=>{if(res.ok){const copy=res.clone();caches.open(CACHE).then(c=>c.put('index.html',copy))}return res})
      .catch(()=>caches.match('index.html')));
    return;
  }
  e.respondWith(caches.match(req).then(hit=>hit||fetch(req)));
});
"""

README = """# AIG Timetable — PWA version

This folder is the installable (PWA) version of the timetable. It works offline once opened.

## Put it online (HTTPS is required for installing)
Easiest: Netlify Drop
1. Go to https://app.netlify.com/drop
2. Drag this whole folder onto the page.
3. Open the link Netlify gives you.

Or GitHub Pages: push the repository, then turn on
Settings → Pages → Deploy from branch → main → /docs.

## Install
- Chrome / Edge (Windows, Android): click "Install app" on the page, or the install icon in the address bar.
- iPhone / iPad: open in Safari → Share → "Add to Home Screen".

## Update
Edit timetable.html, run `python build_pwa.py`, then commit and push (or upload this folder again).
Installed copies pick up the new version the next time they open while online.
"""


def rounded(draw, box, r, fill):
    draw.rounded_rectangle(box, radius=r, fill=fill)


def make_icon(size, maskable=False, corner=True):
    S = 1024
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if maskable or not corner:
        d.rectangle([0, 0, S, S], fill=ACCENT)
    else:
        rounded(d, [0, 0, S, S], 220, ACCENT)
    # content box: maskable icons keep everything inside the central 80% safe zone
    pad = 250 if maskable else 170
    x0, y0, x1, y1 = pad, pad + 20, S - pad, S - pad + 20
    rounded(d, [x0 + 14, y0 + 22, x1 + 14, y1 + 22], 60, (0, 0, 0, 60))   # shadow
    rounded(d, [x0, y0, x1, y1], 60, "#ffffff")                            # page
    head = y0 + (y1 - y0) * 0.22
    d.rounded_rectangle([x0, y0, x1, head], radius=60, fill="#1d2b55", corners=(True, True, False, False))
    ring_w = (x1 - x0) * 0.06
    for fx in (0.3, 0.7):                                                  # binder rings
        cx = x0 + (x1 - x0) * fx
        rounded(d, [cx - ring_w / 2, y0 - 50, cx + ring_w / 2, y0 + 60], 30, "#e8ebf5")
    colors = ["#c8452f", "#3a5fc4", "#178a72", "#a0761a", "#7a5aa6"]
    gx0, gy0, gx1, gy1 = x0 + 50, head + 45, x1 - 50, y1 - 50
    cols, rows, gap = 3, 3, 26
    cw = (gx1 - gx0 - gap * (cols - 1)) / cols
    rh = (gy1 - gy0 - gap * (rows - 1)) / rows
    layout = [(0, 0, 0), (1, 0, 1), (2, 1, 2), (0, 1, 3), (1, 2, 4), (2, 2, 0), (0, 2, 2)]
    for c, r, k in layout:
        bx, by = gx0 + c * (cw + gap), gy0 + r * (rh + gap)
        rounded(d, [bx, by, bx + cw, by + rh], 22, colors[k])
    return img.resize((size, size), Image.LANCZOS)


def main():
    html = SRC.read_text(encoding="utf-8")
    version = hashlib.sha1((html + SW + APP_JS + HEAD).encode()).hexdigest()[:10]  # changes when the page or the app code changes
    html = replace_once(html, '<meta name="viewport" content="width=device-width, initial-scale=1">',
                        '<meta name="viewport" content="width=device-width, initial-scale=1">\n' + HEAD.rstrip())
    html = replace_once(html, "openSem(SEM);\n</script>", APP_JS.strip("\n") + "\nopenSem(SEM);\n</script>")
    built = datetime.date.today().strftime("%d %b %Y")
    html = replace_once(html, '<dialog id="dlg"></dialog>',
                        f'<p style="text-align:center;color:var(--muted);font-size:12px;margin:18px 0 8px">App version {version} · updated {built}</p>\n<dialog id="dlg"></dialog>')

    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "icons").mkdir(parents=True)
    (OUT / "index.html").write_text(html, encoding="utf-8", newline="")
    (OUT / "sw.js").write_text(SW.replace("__VERSION__", version), encoding="utf-8")
    (OUT / "README.md").write_text(README, encoding="utf-8")
    manifest = {
        "id": "./", "name": NAME, "short_name": NAME,
        "description": "Weekly class timetable for Semester 1 and Semester 2, viewable by day, room, lecturer or list.",
        "start_url": "./", "scope": "./", "display": "standalone",
        "background_color": BG_LIGHT, "theme_color": ACCENT,
        "icons": [
            {"src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
            {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
            {"src": "icons/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
        ],
    }
    (OUT / "manifest.webmanifest").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    make_icon(192).save(OUT / "icons/icon-192.png")
    make_icon(512).save(OUT / "icons/icon-512.png")
    make_icon(512, maskable=True).save(OUT / "icons/icon-maskable-512.png")
    make_icon(180, corner=False).convert("RGB").save(OUT / "icons/apple-touch-icon.png")

    zp = ROOT / "pwa.zip"
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(OUT.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(OUT))
    print(f"Built {OUT} (version {version}) and {zp.name}")


if __name__ == "__main__":
    main()
