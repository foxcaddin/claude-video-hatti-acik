# Page test in a hidden Edge or Chrome on the real graphics card: opens a page, runs JS, sends keys and mouse to the page only, takes pictures.
# Standard library only, so 3ds Max's own Python is enough:   python -I cdp.py job.json      (comfortable front end: sayfa_dene.ps1)
# job.json: {"url":"file:///D:/x.html", "w":1600, "h":900, "dpr":1, "browser":"edge|chrome", "exe":"", "args":[],
#   "ready":"window.hazir===true"  (default: document complete), "timeout":60 (s, page ready and every single step), "enCok":480 (s, hard limit for everything),
#   "indir":""  (downloads are ALWAYS refused and only noted; a folder here allows them into that folder), "log":"konsol.txt",
#   "steps":[ {"js":"expression","await":true,"save":"x.json"}, {"bekle":"condition","sure":20}, {"shot":"x.png"}, {"sleep":1.0},
#             {"key":"w","down":true}, {"key":"w","down":false}, {"mouse":[x,y],"type":"mouseMoved|mousePressed|mouseReleased","button":"left","clickCount":1},
#             {"cdp":"Domain.method","params":{}} ] }
# Prints one JSON object: hazir_sn, gpu, js<step no>, indirilen, konsol_ozet, hata ... Exit code 0 good, 1 failed (see "hata"), 3 hard limit reached.
import base64, collections, json, os, shutil, socket, struct, subprocess, sys, tempfile, threading, time, urllib.request

ADAY = {"edge": ("msedge.exe", [r"%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe", r"%ProgramFiles%\Microsoft\Edge\Application\msedge.exe"]),
        "chrome": ("chrome.exe", [r"%ProgramFiles%\Google\Chrome\Application\chrome.exe", r"%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe",
                                  r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"])}


def tarayici_bul(ad):
    exe, yerler = ADAY[ad]
    import winreg
    for kok in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
        try:
            y = winreg.QueryValue(kok, r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths" + "\\" + exe).strip('"')
            if os.path.isfile(y):
                return y
        except OSError:
            pass
    for y in map(os.path.expandvars, yerler):
        if os.path.isfile(y):
            return y
    raise RuntimeError("tarayici kurulu degil: " + ad)


class WS:
    def __init__(self, url):
        rest = url.split("://", 1)[1]
        host, path = rest.split("/", 1)
        h, p = host.split(":")
        self.s = socket.create_connection((h, int(p)), timeout=30)
        key = base64.b64encode(os.urandom(16)).decode()
        self.s.sendall(("GET /%s HTTP/1.1\r\nHost: %s\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                        "Sec-WebSocket-Key: %s\r\nSec-WebSocket-Version: 13\r\n\r\n" % (path, host, key)).encode())
        self.buf = b""
        while b"\r\n\r\n" not in self.buf:
            self.buf += self.s.recv(4096)
        head, self.buf = self.buf.split(b"\r\n\r\n", 1)
        if b"101" not in head.split(b"\r\n")[0]:
            raise RuntimeError(head.decode("latin1"))

    def _n(self, n):
        parts, have = [self.buf], len(self.buf)
        while have < n:
            d = self.s.recv(1 << 20)
            if not d:
                raise EOFError("baglanti kapandi")
            parts.append(d)
            have += len(d)
        b = b"".join(parts)
        self.buf = b[n:]
        return b[:n]

    def send(self, t):
        d = t.encode()
        m = os.urandom(4)
        n = len(d)
        h = b"\x81" + (struct.pack("!B", 128 | n) if n < 126 else struct.pack("!BH", 254, n) if n < 65536 else struct.pack("!BQ", 255, n))
        k = (m * (n // 4 + 1))[:n]
        self.s.sendall(h + m + (int.from_bytes(d, "big") ^ int.from_bytes(k, "big")).to_bytes(n, "big") if n else h + m)

    def recv(self, timeout):
        self.s.settimeout(timeout)
        out = b""
        while True:
            a, b = self._n(2)
            n = b & 127
            if n == 126:
                n = struct.unpack("!H", self._n(2))[0]
            elif n == 127:
                n = struct.unpack("!Q", self._n(8))[0]
            d = self._n(n)
            op = a & 15
            if op == 9:
                continue
            if op == 8:
                raise EOFError("kapandi")
            out += d
            if a & 128:
                return out.decode("utf-8", "replace")


KOD = {"Escape": 27, "Shift": 16, "Control": 17, "Alt": 18, "ArrowUp": 38, "ArrowDown": 40, "ArrowLeft": 37, "ArrowRight": 39, "PageUp": 33, "PageDown": 34,
       "Home": 36, "End": 35, "Enter": 13, "Tab": 9, "Backspace": 8, "Delete": 46, " ": 32}
KODAD = {" ": "Space", "Shift": "ShiftLeft", "Control": "ControlLeft", "Alt": "AltLeft"}


def main(cfg):
    prof = tempfile.mkdtemp(prefix="cdp_")
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    w, h = cfg.get("w", 1600), cfg.get("h", 900)
    logs, res, t0, inen = [], {}, time.time(), []
    limit = cfg.get("timeout", 60)
    p = None

    def oldur():
        # our own browser by process id, with its children
        if p and p.poll() is None:
            subprocess.call(["taskkill", "/PID", str(p.pid), "/T", "/F"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def bitir():
        if inen:
            res["indirilen"] = inen
        res["toplam_sn"] = round(time.time() - t0, 2)
        res["konsol_hata"] = sum(1 for x in logs if x.startswith(("[error]", "[ISTISNA]")))
        res["konsol_ozet"] = ["%dx %s" % (n, x[:240]) for x, n in collections.Counter(logs).most_common(10)]
        if cfg.get("log"):
            with open(cfg["log"], "w", encoding="utf-8") as f:
                f.write("\n".join(logs))
        print(json.dumps(res, ensure_ascii=True, indent=1), flush=True)

    def bekci():
        # nothing below may hang longer than this, whatever the page or the browser does
        res["hata"] = "SERT SINIR: %s sn icinde bitmedi, tarayici kapatildi" % cfg.get("enCok", 480)
        oldur()
        bitir()
        time.sleep(0.5)
        shutil.rmtree(prof, ignore_errors=True)
        os._exit(3)

    saat = threading.Timer(cfg.get("enCok", 480), bekci)
    saat.daemon = True
    saat.start()
    try:
        args = [cfg.get("exe") or tarayici_bul(cfg.get("browser", "edge")), "--headless=new", "--remote-debugging-port=%d" % port, "--remote-allow-origins=*",
                "--user-data-dir=" + prof, "--window-size=%d,%d" % (w, h), "--hide-scrollbars", "--no-first-run", "--no-default-browser-check",
                "--disable-extensions", "--disable-sync", "--disable-background-networking", "--mute-audio", "--use-angle=" + cfg.get("angle", "d3d11"),
                "--ignore-gpu-blocklist", "--enable-gpu", "--disable-gpu-sandbox"] + cfg.get("args", []) + ["about:blank"]
        # the browser leaves files in TEMP: give it a place that is deleted with the profile
        os.makedirs(os.path.join(prof, "tmp"))
        p = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=dict(os.environ, TEMP=os.path.join(prof, "tmp"), TMP=os.path.join(prof, "tmp")))
        ws = None
        while time.time() - t0 < 40:
            try:
                l = json.load(urllib.request.urlopen("http://127.0.0.1:%d/json" % port, timeout=3))
                u = [x for x in l if x["type"] == "page"]
                if u:
                    ws = WS(u[0]["webSocketDebuggerUrl"])
                    break
            except (OSError, ValueError):
                pass
            time.sleep(0.2)
        if ws is None:
            raise RuntimeError("tarayici acilmadi")
        seq = [0]

        def on(m):
            ad, q = m.get("method"), m.get("params", {})
            if ad == "Runtime.consoleAPICalled":
                logs.append("[%s] %s" % (q["type"], " ".join(str(a.get("value", a.get("description", ""))) for a in q["args"])))
            elif ad == "Runtime.exceptionThrown":
                e = q["exceptionDetails"]
                logs.append("[ISTISNA] %s %s" % (e.get("text"), (e.get("exception") or {}).get("description", "")))
            elif ad == "Log.entryAdded":
                logs.append("[%s] %s %s" % (q["entry"]["level"], q["entry"]["text"], q["entry"].get("url", "")))
            elif ad in ("Browser.downloadWillBegin", "Page.downloadWillBegin"):
                if q.get("suggestedFilename") not in inen:
                    inen.append(q.get("suggestedFilename"))
            elif ad == "Page.javascriptDialogOpening":
                # alert/confirm would block every following command
                logs.append("[PENCERE] %s: %s" % (q.get("type"), q.get("message")))
                seq[0] += 1
                ws.send(json.dumps({"id": seq[0], "method": "Page.handleJavaScriptDialog", "params": {"accept": True}}))

        def call(method, params=None, to=None):
            seq[0] += 1
            i = seq[0]
            ws.send(json.dumps({"id": i, "method": method, "params": params or {}}))
            end = time.time() + (to or limit)
            while True:
                if time.time() > end:  # a page that floods the console must not keep us here
                    raise TimeoutError("%s: %s sn icinde cevap yok" % (method, to or limit))
                m = json.loads(ws.recv(max(0.1, end - time.time())))
                if m.get("id") == i:
                    if "error" in m:
                        raise RuntimeError("%s: %s" % (method, m["error"]))
                    return m["result"]
                on(m)

        def ev(js, aw=False, to=None):
            r = call("Runtime.evaluate", {"expression": js, "awaitPromise": aw, "returnByValue": True, "userGesture": True}, to)
            if "exceptionDetails" in r:
                raise RuntimeError("JS: " + json.dumps(r["exceptionDetails"], ensure_ascii=False)[:900])
            return r["result"].get("value")

        def kosul(js, sure, ne):
            son = time.time() + sure
            while True:
                try:
                    if ev("(function(){try{return !!(%s)}catch(e){return false}})()" % js):
                        return
                except RuntimeError:
                    pass  # context replaced during navigation
                if time.time() > son:
                    try:
                        d = ev("JSON.stringify([location.href,document.readyState,(document.body?document.body.innerText:'').slice(0,300)])", to=5)
                    except Exception as e:
                        d = "sayfa cevap vermiyor: %s" % e
                    raise RuntimeError("%s, %s sn; kosul: %s; sayfanin durumu: %s" % (ne, sure, js[:200], d))
                time.sleep(0.25)

        for d in ("Page", "Runtime", "Log"):
            call(d + ".enable")
        if cfg.get("indir"):
            os.makedirs(cfg["indir"], exist_ok=True)
            call("Browser.setDownloadBehavior", {"behavior": "allow", "downloadPath": os.path.abspath(cfg["indir"]), "eventsEnabled": True})
        else:
            call("Browser.setDownloadBehavior", {"behavior": "deny", "eventsEnabled": True})
        call("Emulation.setDeviceMetricsOverride", {"width": w, "height": h, "deviceScaleFactor": cfg.get("dpr", 1), "mobile": False})
        t1 = time.time()
        r = call("Page.navigate", {"url": cfg["url"]})
        if r.get("errorText"):
            raise RuntimeError("SAYFA ACILMADI: %s  %s" % (r["errorText"], cfg["url"]))
        kosul(cfg.get("ready") or "document.readyState==='complete'", limit, "sayfa hazir olmadi")
        res["hazir_sn"] = round(time.time() - t1, 2)
        res["gpu"] = ev("(function(){try{var g=document.createElement('canvas').getContext('webgl');return g.getParameter(g.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL)}catch(e){return 'WebGL yok'}})()")
        for k, st in enumerate(cfg.get("steps", [])):
            res["adim"] = k
            for a in ("save", "shot"):
                if st.get(a) and os.path.dirname(st[a]):
                    os.makedirs(os.path.dirname(st[a]), exist_ok=True)
            if "sleep" in st:
                e = time.time() + st["sleep"]
                while time.time() < e:
                    ev("1")
                    time.sleep(0.05)
            elif "bekle" in st:
                kosul(st["bekle"], st.get("sure", limit), "adim %d: kosul gerceklesmedi" % k)
            elif "js" in st:
                v = ev(st["js"], st.get("await", False), st.get("timeout"))
                if st.get("save"):
                    if isinstance(v, str) and v.startswith("data:"):
                        open(st["save"], "wb").write(base64.b64decode(v.split(",", 1)[1]))
                    else:
                        open(st["save"], "w", encoding="utf-8").write(json.dumps(v, ensure_ascii=False))
                else:
                    res["js%d" % k] = v
            elif "cdp" in st:
                res["cdp%d" % k] = call(st["cdp"], st.get("params", {}))
            elif "shot" in st:
                r = call("Page.captureScreenshot", {"format": "png"})
                open(st["shot"], "wb").write(base64.b64decode(r["data"]))
            elif "key" in st:
                key = st["key"]
                code = st.get("code") or KODAD.get(key) or ("Key" + key.upper() if len(key) == 1 and key.isalpha() else "Digit" + key if key.isdigit() else key)
                vk = st.get("vk") or KOD.get(key) or (ord(key.upper()) if len(key) == 1 else 0)
                call("Input.dispatchKeyEvent", {"type": "keyDown" if st.get("down", True) else "keyUp", "key": key, "code": code, "windowsVirtualKeyCode": vk})
            elif "mouse" in st:
                call("Input.dispatchMouseEvent", {"type": st.get("type", "mouseMoved"), "x": st["mouse"][0], "y": st["mouse"][1], "button": st.get("button", "none"),
                                                  "buttons": st.get("buttons", 0), "clickCount": st.get("clickCount", 0)})
            else:
                raise RuntimeError("adim %d taninmadi: %s" % (k, json.dumps(st)[:200]))
        res.pop("adim", None)
        ev("1")  # collect late console lines
        try:
            call("Browser.close", to=5)
        except Exception:
            pass
    except Exception as e:
        res["hata"] = "%s: %s" % (type(e).__name__, e)
    if p:
        try:
            p.wait(6 if "hata" not in res else 0.1)
        except subprocess.TimeoutExpired:
            oldur()
    saat.cancel()
    for _ in range(10):
        shutil.rmtree(prof, ignore_errors=True)
        if not os.path.exists(prof):
            break
        time.sleep(0.3)
    bitir()
    return 1 if "hata" in res else 0


if __name__ == "__main__":
    sys.exit(main(json.load(open(sys.argv[1], encoding="utf-8-sig"))))
