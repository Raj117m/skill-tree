"""Walk through the page like a person and take pictures.   python test/look.py OUT_PREFIX [URL] [live]"""
import functools, http.server, pathlib, sys, threading
import cv2, numpy as np
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parents[1]


class Q(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, ".js": "text/javascript"}
    def log_message(self, *a): pass


s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=str(ROOT))); threading.Thread(target=s.serve_forever, daemon=True).start(); url = sys.argv[2] if len(sys.argv) > 2 else f"http://127.0.0.1:{s.server_port}/"
FPS = "()=>new Promise(r=>{const T=[];let l=performance.now(),n=0;(function f(t){T.push(t-l);l=t;if(++n<90)requestAnimationFrame(f);else{T.sort((a,b)=>a-b);r([Math.round(T[45]),Math.round(T[86])])}})(l)})"
with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-angle=d3d11", "--enable-gpu", "--ignore-gpu-blocklist"])
    for name, w, h, dpr, width, n in (("phone", 390, 844, 1.5, 390, 6), ("small", 320, 568, 1.5, 320, 6), ("laptop", 1440, 860, 1, 960, 2)):
        if name == "small" and "live" in sys.argv: continue
        g = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=dpr, has_touch=name != "laptop").new_page(); err = []; g.on("pageerror", lambda e: err.append(str(e)[:200])); g.on("console", lambda m: m.type == "error" and err.append(m.text[:200])); g.goto(url); F = []; bad = []; wide = lambda: g.evaluate("window.__b.wide()"); where = lambda: g.inner_text("#where b")
        def shot(ms=0): g.wait_for_timeout(ms); F.append(cv2.imdecode(np.frombuffer(g.screenshot(), np.uint8), 1))
        def ok(what, x): x or bad.append(what)
        shot(2500); fps = g.evaluate(FPS); ok("opens on the whole brain", wide() == 1 and g.locator("#all").count() == 0)
        box = g.evaluate("[...document.querySelectorAll('#names button')].map(e=>{const r=e.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]})"); ok("names inside the screen", all(q[0] >= 0 and q[1] >= 0 and q[2] <= w and q[3] <= h - 50 for q in box)); ok("knobs inside", g.evaluate("window.__b.spots.every(p=>p.x>2&&p.y>2&&p.x<innerWidth-2&&p.y<innerHeight-40)")); ok("names apart", not any(a is not c and a[0] < c[2] - 8 and c[0] < a[2] - 8 and a[1] < c[3] - 8 and c[1] < a[3] - 8 for a in box for c in box))
        g.click("#where"); shot(1100); ok("menu fits", g.evaluate("(()=>{const r=document.querySelector('#map>div').getBoundingClientRect();return r.top>=0&&r.bottom<=innerHeight+1})()")); g.keyboard.press("Escape")
        g.mouse.move(w / 2, h / 2); g.mouse.wheel(0, int(h * .5)); shot(1300); g.evaluate("scrollTo(0,innerHeight*1.2)"); shot(1800); ok("scrolling in shows the title", wide() < .01 and g.evaluate("+getComputedStyle(document.querySelector('#start')).opacity") > .9 and g.is_visible("#start h1"))
        g.evaluate("window.__b.jump(1)"); shot(2600); g.click("#where"); g.click("#map li:nth-child(1) button"); g.wait_for_timeout(3000); ok("menu goes back out", wide() == 1 and g.evaluate("scrollY") == 0)
        g.click("#names button:nth-child(3)"); shot(2900); ok("area tap lands on Sales", where() == "Sales" and wide() < .01 and not g.evaluate("window.__b.busy()"))
        g.click("#where"); shot(1000); g.click("#map li:nth-child(1) button"); g.wait_for_timeout(3000); q = g.evaluate("(()=>{const n=[...document.querySelectorAll('#names button')].map(e=>e.getBoundingClientRect());const p=window.__b.spots.find(p=>p.a.id==='mind'&&!n.some(r=>p.x>r.left-4&&p.x<r.right+4&&p.y>r.top-4&&p.y<r.bottom+4));return [p.x,p.y,p.it.n]})()"); g.mouse.click(q[0], q[1]); g.wait_for_timeout(3000); ok("skill tap lands on it", g.evaluate("[...document.querySelectorAll('.tag')].filter(e=>e.style.visibility==='visible').map(e=>e.querySelector('b').textContent)").count(q[2]) == 1)
        g.evaluate("scrollTo(0,0)"); g.wait_for_timeout(1800); g.click("#newest"); g.wait_for_timeout(3000); ok("Newest works from the top", g.evaluate("document.querySelector('.tag.new').style.visibility") == "visible")
        y = g.evaluate("scrollY"); g.mouse.wheel(0, 500); g.wait_for_timeout(600); ok("scroll still travels", g.evaluate("scrollY") > y + 200); ok("no sideways scroll", not g.evaluate("document.documentElement.scrollWidth>innerWidth"))
        print(name, "| frame ms", fps, "| errors", err[:3] or "none", "| not right:", bad or "nothing")
        F = [cv2.resize(f, (width, int(f.shape[0] * width / f.shape[1])), interpolation=cv2.INTER_AREA) for f in F]
        while len(F) % n: F.append(np.zeros_like(F[0]))
        cv2.imwrite(sys.argv[1] + name + ".jpg", np.vstack([np.hstack(F[i:i + n]) for i in range(0, len(F), n)]), [1, 92])
    b.close()
