"""Kredisiz derinlikli kamera: tek kareden 1080x1920 klip. On plan arka plandan ayri kayar (2,5B); karakter ayni kalir, morf olmaz.

  python derinlik_kamera.py kare.png cikti.mp4 [--hareket yaklas|uzaklas|sag|sol|yukari|asagi|yay] [--sn 4] [--guc 0.8]
         [--olcek 1.0 --odak 0.5,0.4]  yakin plandan basla (odak = yuzun yeri, 0-1)   [--fps 24] [--boyut 1080x1920]
         [--parca toz|kar|ates]  havada derinlikli parcacik     [--derinlik d.png]  derinlik haritasini da yaz

Yanina <cikti>_serit.jpg yazar (ilk, orta, son kare ve son karenin en riskli iki kenari buyutulmus): bakmadan kurguya koyma.
Nerede: klip gerektirmeyen saniyeler - mekan tanitimi, bakisma, bekleyis, son kare. Duz yakinlastirma yerine kullan.
Nerede degil: karakterin eylem yapmasi gereken an (o is kare_kukla.py, kukla ya da Veo).
Guc 0.6-1.2 guvenli; ustunde nesnelerin arkasinda acilan yer genisler ve bulanik gorunur.
Model: Depth Anything V2 Small (Apache-2.0), islemcide birkac sn. Dosya: D:/calisma/skill_kutuphanesi/modeller/depth_anything_v2_small.onnx
"""
import argparse, os, subprocess, sys
import cv2, numpy as np

ONNX = os.environ.get("DERINLIK_MODEL", "D:/calisma/skill_kutuphanesi/modeller/depth_anything_v2_small.onnx")
EL = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def oku(p):
    g = cv2.imdecode(np.fromfile(p, np.uint8), cv2.IMREAD_COLOR)
    if g is None: sys.exit(f"Kare acilmadi: {p}")
    return g


def kirp(g, W, H, olcek, odak):
    """Kareyi hedef orana ve yakinliga gore kirpar."""
    h, w = g.shape[:2]; o = W / H; kw, kh = (w, w / o) if w / h < o else (h * o, h)
    kw, kh = kw / olcek, kh / olcek; cx, cy = min(max(odak[0] * w, kw / 2), w - kw / 2), min(max(odak[1] * h, kh / 2), h - kh / 2)
    M = np.array([[W / kw, 0, W / 2 - cx * W / kw], [0, H / kh, H / 2 - cy * H / kh]], np.float32)
    return cv2.warpAffine(g, M, (W, H), flags=cv2.INTER_LANCZOS4 if W / kw > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT_101)


def doldur(z, m):
    """Maskeli yeri cevresinden yumusakca doldurur (piramit). cv2.inpaint ondalik resimde bozuk sonuc verdigi icin kullanilmaz."""
    w = 1 - m.astype(np.float32); z = z.astype(np.float32); uc = z.ndim == 3; A, B = [z * (w[..., None] if uc else w)], [w]
    while min(B[-1].shape) > 6: A.append(cv2.pyrDown(A[-1])); B.append(cv2.pyrDown(B[-1]))
    r = None
    for a, b in zip(A[::-1], B[::-1]):
        k = np.clip(b * 4, 0, 1); v = a / np.maximum(b, 1e-4)[..., None] if uc else a / np.maximum(b, 1e-4); k = k[..., None] if uc else k
        r = v if r is None else v * k + cv2.pyrUp(r, dstsize=(b.shape[1], b.shape[0])) * (1 - k)
    m = m.astype(bool)[..., None] if uc else m.astype(bool); return np.where(m, r, z)


def derinlik(g, kisa=770):
    """0 = en uzak, 1 = en yakin. Kenarlar basamak yapilir ve nesne lehine genisletilir: ince ayak, tuy ve kablo dalgalanmaz."""
    import onnxruntime as ort
    if not os.path.exists(ONNX): sys.exit(f"Derinlik modeli yok: {ONNX}\nBir kez indir (99 MB, ucretsiz, Apache-2.0):\n  curl -L --create-dirs -o {ONNX} https://huggingface.co/onnx-community/depth-anything-v2-small/resolve/main/onnx/model.onnx\n  sha256 afb6a5c28f3b6bf1618c6e43f02073ef9dfdc70e937502d51603e57b0a1df10c")
    h, w = g.shape[:2]; k = kisa / min(h, w); nh, nw = 14 * round(h * k / 14), 14 * round(w * k / 14)
    x = cv2.cvtColor(cv2.resize(g, (nw, nh), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
    x = ((x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]).transpose(2, 0, 1)[None].astype(np.float32)
    o = ort.SessionOptions(); o.intra_op_num_threads = 5
    d = ort.InferenceSession(ONNX, o, providers=["CPUExecutionProvider"]).run(None, {"pixel_values": x})[0][0]
    a, b = np.percentile(d, [1, 99]); d = np.clip((d - a) / (b - a + 1e-6), 0, 1).astype(np.float32)
    d = cv2.resize(d, (w, h), interpolation=cv2.INTER_LINEAR); s = w / 1080
    def basamak(d, R):   # yumusak gecis seridini tek basamaga indirir
        for r in R:
            c = EL(max(2, round(r * s))); mn, mx = cv2.erode(d, c), cv2.dilate(d, c); d = np.where(mx - mn > 0.06, np.where(d - mn > (mx - mn) * 0.42, mx, mn), d).astype(np.float32)
        return d
    ham, d = d, cv2.morphologyEx(cv2.medianBlur(basamak(d, (18, 18, 10)), 5), cv2.MORPH_CLOSE, EL(max(2, round(9 * s))))   # delikler ve dar araliklar kapanir
    k = 540 / w; kuc = lambda z: cv2.resize(z, None, fx=k, fy=k, interpolation=cv2.INTER_NEAREST); dk = kuc(d)
    ac = cv2.morphologyEx(cv2.copyMakeBorder(dk, 130, 130, 130, 130, cv2.BORDER_REPLICATE), cv2.MORPH_OPEN, np.ones((225, 225), np.uint8))[130:-130, 130:-130]
    n, E, st, _ = cv2.connectedComponentsWithStats(((dk - ac > 0.05) & (cv2.erode(dk, EL(22)) < dk - 0.05)).astype(np.uint8)); buyuk = st[:, 4] > dk.size * 0.0008; buyuk[0] = False
    t = dk - ac; on = (t > 0.05) & (t > 0.55 * cv2.dilate(t, EL(20))) & (cv2.dilate(buyuk[E].astype(np.uint8), EL(24)) > 0)   # nesnenin dibindeki alcak basamaklar zemine sayilir
    on = cv2.morphologyEx(cv2.copyMakeBorder(on.astype(np.uint8), 40, 40, 40, 40, cv2.BORDER_CONSTANT), cv2.MORPH_CLOSE, EL(12))[40:-40, 40:-40] > 0
    ters, E, st, _ = cv2.connectedComponentsWithStats((~on).astype(np.uint8), connectivity=4); on |= (st[:, 4] < dk.size * 0.004)[E]      # nesne icindeki delikler kapanir
    hale = (cv2.dilate(on.astype(np.uint8), EL(13)) > 0).astype(np.uint8)                       # nesnenin cevresindeki bulasik serit zeminden yeniden kurulur
    zemin = basamak(cv2.resize(doldur(kuc(ham), hale), (w, h), interpolation=cv2.INTER_LINEAR), (14, 8))
    return cv2.dilate(np.where(cv2.resize(on.astype(np.uint8), (w, h), interpolation=cv2.INTER_NEAREST) > 0, d, zemin).astype(np.float32), EL(max(2, round(5 * s))))


def arka_plan(g, d):
    """On plan nesnelerini siler, yerlerini yalniz arka planla doldurur; aynalamanin yetmedigi dar yerler buradan gorunur."""
    h, w = g.shape[:2]; k = 360 / w; kuc = lambda z: cv2.resize(z, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); gk, dk = kuc(g), kuc(d)
    ac = cv2.morphologyEx(cv2.copyMakeBorder(dk, 90, 90, 90, 90, cv2.BORDER_REPLICATE), cv2.MORPH_OPEN, np.ones((151, 151), np.uint8))[90:-90, 90:-90]
    m = cv2.dilate(((dk - ac > 0.05) | (dk - cv2.erode(dk, EL(16)) > 0.12)).astype(np.uint8), EL(3))
    if m.mean() > 0.92: return g
    ag = doldur(gk, m)
    M = cv2.GaussianBlur(cv2.resize(m.astype(np.float32), (w, h)), (0, 0), 1.5)[..., None]
    return (cv2.resize(ag, (w, h), interpolation=cv2.INTER_CUBIC) * M + g * (1 - M)).clip(0, 255).astype(np.uint8)


def yol(ad, t, guc):
    """t 0-1 -> kamera (x, y, yakinlasma). Hic durmaz; hizi basta ve sonda biraz azalir."""
    e = t - 0.25 * np.sin(2 * np.pi * t) / (2 * np.pi); s = 2 * e - 1
    x, y, z = {"yaklas": (0.010 * s, 0, 0.10 * e), "uzaklas": (-0.010 * s, 0, 0.10 * (1 - e)), "sag": (0.036 * s, 0, 0.012), "sol": (-0.036 * s, 0, 0.012),
               "yukari": (0, -0.030 * s, 0.012), "asagi": (0, 0.030 * s, 0.012), "yay": (0.032 * s, 0.008 * np.cos(np.pi * e), 0.05 * e)}[ad]
    return x * guc, y * guc, z * guc


VS = "#version 330\nin vec2 p; out vec2 uv; void main(){ uv=vec2(p.x*.5+.5,.5-p.y*.5); gl_Position=vec4(p,0,1); }"
FS = """#version 330
in vec2 uv; out vec4 o; uniform sampler2D im, dz, ba; uniform vec3 cam; uniform float pay, oran; uniform vec2 px;
vec2 yer(vec2 q,float d){ return .5+(q+vec2(cam.x,cam.y*oran)*(d-.40))/(1.+pay+cam.z*(.25+1.5*d)); }
vec3 bak(vec2 q){ const int N=80; float ust=1.02, d=1.02; bool v=false;
  for(int i=0;i<=N;i++){ d=1.-float(i)/float(N); if(texture(dz,yer(q,d)).r>=d){v=true;break;} ust=d; }
  if(!v) return texture(im,yer(q,0.)).rgb;
  float alt=d; for(int i=0;i<7;i++){ float m=.5*(alt+ust); if(texture(dz,yer(q,m)).r>=m) alt=m; else ust=m; }
  vec2 p=yer(q,alt); float b=texture(dz,yer(q,ust)).r;                                    // b: kenarin obur yanindaki yuzey
  if(texture(dz,p).r-alt<.015 || texture(dz,p).r-b<.05) return texture(im,p).rgb;           // yuzey ya da kucuk basamak
  vec2 g=yer(q,b), m=2.*p-g; vec3 r=texture(ba,g).rgb; float a=1.-smoothstep(.03,.09,abs(texture(dz,m).r-b));
  return mix(r,texture(im,m).rgb,a); }                                                    // acilan yer: gorunen yandaki doku aynalanir
void main(){ vec2 q=uv-.5; o=vec4((bak(q+px*vec2(-.25,-.25))+bak(q+px*vec2(.25,-.25))+bak(q+px*vec2(-.25,.25))+bak(q+px*vec2(.25,.25)))*.25,1.); }"""
PVS = """#version 330
in vec4 a; uniform vec3 cam; uniform float boy, oran; out float al;
void main(){ vec2 q=(a.xy-.5)*(1.+cam.z*(.25+1.5*a.z))-vec2(cam.x,cam.y*oran)*(a.z-.40)*2.2; gl_Position=vec4(q.x*2.,-q.y*2.,0,1); gl_PointSize=boy*(.35+a.z*1.3); al=a.w; }"""
PFS = """#version 330
in float al; uniform vec3 renk; out vec4 o; void main(){ float r=length(gl_PointCoord-.5)*2.; o=vec4(renk,al*exp(-3.2*r*r)*step(r,1.)); }"""


def parcaciklar(tur, t, R):
    x, y, z, f = R; S = lambda h: np.sin(6.2832 * (t * h + f))
    if tur == "kar": return np.c_[(x + .03 * S(.22) + .02 * t) % 1.1 - .05, (y + t * (.05 + .10 * z)) % 1.1 - .05, z, .35 + .5 * z]
    if tur == "ates": return np.c_[(x + .02 * S(.5)) % 1, (y - t * (.05 + .06 * z)) % 1.1 - .05, z, (.5 + .5 * S(.9)) * .8]
    return np.c_[(x + .015 * S(.11) + .006 * t) % 1, (y + .012 * S(.09) - .004 * t) % 1, z, .10 + .22 * (.5 + .5 * S(.25))]


def uret(kare, cikti, hareket="yaklas", sn=4.0, guc=1.0, olcek=1.0, odak=(.5, .5), fps=24, boyut=(1080, 1920), parca=None, dcikti=None, tohum=3):
    import moderngl
    W, H = boyut; g = kirp(oku(kare), W, H, olcek, odak); d = derinlik(g)
    if dcikti: cv2.imencode(".png", (d * 255).astype(np.uint8))[1].tofile(dcikti)
    ag = arka_plan(g, d); c = moderngl.create_standalone_context()

    def doku(z, no):
        t = c.texture((W, H), 3 if z.ndim == 3 else 1, np.ascontiguousarray(z).tobytes(), dtype="f1" if z.ndim == 3 else "f4")
        k = moderngl.NEAREST if no == 1 else moderngl.LINEAR; t.filter, t.repeat_x, t.repeat_y = (k, k), False, False; t.use(no); return t
    T = [doku(g[..., ::-1], 0), doku(d.astype("f4"), 1), doku(ag[..., ::-1], 2)]
    pr = c.program(vertex_shader=VS, fragment_shader=FS); va = c.vertex_array(pr, [(c.buffer(np.array([-1, -1, 1, -1, -1, 1, 1, 1], "f4").tobytes()), "2f", "p")])
    for i, a in enumerate(("im", "dz", "ba")): pr[a] = i
    pr["px"], pr["oran"], pr["pay"] = (1 / W, 1 / H), W / H, 0.05 * max(0.7, guc); fb = c.framebuffer([c.renderbuffer((W, H), 3)]); fb.use()
    r = np.random.default_rng(tohum); n = {"kar": 260, "ates": 60, "toz": 90}.get(parca, 0); R = (r.random(n), r.random(n), r.random(n) ** 1.6, r.random(n))
    if n:
        pp = c.program(vertex_shader=PVS, fragment_shader=PFS); pb = c.buffer(reserve=n * 16); pv = c.vertex_array(pp, [(pb, "4f", "a")]); c.enable(moderngl.PROGRAM_POINT_SIZE); pp["oran"] = W / H
        pp["boy"], pp["renk"] = {"kar": 15.0, "ates": 13.0}.get(parca, 8.0) * W / 1080, {"kar": (.95, .97, 1.), "ates": (1., .62, .22)}.get(parca, (1., .93, .78)); c.blend_func = moderngl.SRC_ALPHA, moderngl.ONE
    N = max(2, round(sn * fps)); S = {}; q = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-vf", "vflip", "-c:v", "libx264", "-crf", "15", "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart", cikti], stdin=subprocess.PIPE)
    for f in range(N):
        cam = tuple(float(v) for v in yol(hareket, f / (N - 1), guc)); pr["cam"] = cam; c.disable(moderngl.BLEND); va.render(moderngl.TRIANGLE_STRIP)
        if n: c.enable(moderngl.BLEND); pb.write(parcaciklar(parca, f / fps, R).astype("f4").tobytes()); pp["cam"] = cam; pv.render(moderngl.POINTS)
        b = fb.read(components=3); q.stdin.write(b)
        if f in (0, N // 2, N - 1): S[f] = np.frombuffer(b, np.uint8).reshape(H, W, 3)[::-1, :, ::-1]
    q.stdin.close()
    if q.wait(): sys.exit("ffmpeg yazamadi")
    serit(cikti, [S[k] for k in sorted(S)], d); return N


def serit(cikti, K, d):
    """Ilk/orta/son kare + son karede derinlik basamagi en yogun iki bolgenin yakini (kusur orada olur)."""
    H, W = d.shape; e = cv2.boxFilter((cv2.dilate(d, EL(2)) - cv2.erode(d, EL(2)) > .08).astype(np.float32), -1, (W // 3, W // 3), normalize=False); y = []
    for _ in range(2):
        cy, cx = np.unravel_index(np.argmax(e[W // 6:H - W // 6, W // 6:W - W // 6]), (H - 2 * (W // 6), W - 2 * (W // 6))); cy, cx = cy + W // 6, cx + W // 6
        y.append(cv2.resize(K[-1][cy - W // 6:cy + W // 6, cx - W // 6:cx + W // 6], (480, 480))); cv2.circle(e, (int(cx), int(cy)), W // 3, 0, -1)
    s = np.hstack([cv2.resize(k, (round(960 * W / H), 960), interpolation=cv2.INTER_AREA) for k in K] + [np.vstack(y)]); cv2.imencode(".jpg", s, [1, 90])[1].tofile(os.path.splitext(cikti)[0] + "_serit.jpg")


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument("kare"); a.add_argument("cikti")
    a.add_argument("--hareket", default="yaklas", choices=["yaklas", "uzaklas", "sag", "sol", "yukari", "asagi", "yay"]); a.add_argument("--sn", type=float, default=4); a.add_argument("--guc", type=float, default=0.8)
    a.add_argument("--olcek", type=float, default=1.0); a.add_argument("--odak", default="0.5,0.5"); a.add_argument("--fps", type=int, default=24); a.add_argument("--boyut", default="1080x1920")
    a.add_argument("--parca", choices=["toz", "kar", "ates"]); a.add_argument("--derinlik"); a.add_argument("--tohum", type=int, default=3); a = a.parse_args()
    import time; t = time.time()
    n = uret(a.kare, a.cikti, a.hareket, a.sn, a.guc, a.olcek, tuple(float(x) for x in a.odak.split(",")), a.fps, tuple(int(x) for x in a.boyut.split("x")), a.parca, a.derinlik, a.tohum)
    print(f"{a.cikti}: {n} kare, {time.time() - t:.0f} sn; serite bak: {os.path.splitext(a.cikti)[0]}_serit.jpg")
