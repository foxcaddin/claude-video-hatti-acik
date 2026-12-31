"""Ses dinleme sayfasi: bir klasordeki sesleri tek HTML'de toplar; kullanici dinler, "Iyi / Olmadi" isaretler, sonucu kopyalayip yapistirir.
Ajan sesi duyamaz; olcum sesin guzel oldugunu soylemez. Bu sayfa kullanicinin dinlemesini 2 dakikaya indirir.

  python ses_dinle.py <klasor> [--baslik "7. bolum sesleri"] [--cikti DINLE.html] [--alt]
  python ses_dinle.py sina

- <klasor>/aciklama.json varsa ({"dosya.wav": "ne sesi, filmde nerede"}) aciklama olarak yazilir.
- <klasor>/licenses.json varsa (sound-studio indirmeleri) kaynak, lisans ve sayfa adresi yazilir.
- <klasor>/LICENSES.csv ya da bir ust klasordeki LICENSES.csv varsa (cinecode sounds.py / asset_search.py indirmeleri;
  arac kaydi calistirildigi proje kokune yazar) yazar, lisans ve kaynak adresi oradan yazilir.
- --alt: alt klasorlerdeki sesleri de alir. Sayfa klasorun icine yazilir, ses dosyalarina goreli yolla baglanir (klasorle birlikte tasinir).
- Olcum: sure, tepe (dBFS), en yuksek 0,4 sn'nin duzeyi (dBFS RMS). Uyari: tepe -0,2 dB ustu (kirpilmis olabilir), duzey -40 dB alti (cok kisik).
"""
import csv, html, json, math, os, re, subprocess, sys, urllib.parse
import numpy as np

UZANTI = (".wav", ".mp3", ".ogg", ".flac", ".m4a", ".aac")


def olc(yol):
    # Tepe dosyanin KENDI ornekleme hizinda ve kanal kanal olculur. Hizi dusurup tek kanala indirince keskin vuruslarda
    # tepe 2-3 dB yanlis cikiyordu (2026-12-23: -1,0 dB'lik "tok" sesi +2,0 dB gorundu).
    b = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=sample_rate,channels", "-of", "csv=p=0", yol], capture_output=True, text=True).stdout.strip().split(",")
    try: sr, kanal = int(b[0]), max(1, int(b[1]))
    except (ValueError, IndexError): return None
    q = subprocess.run(["ffmpeg", "-v", "error", "-i", yol, "-map", "0:a:0", "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(q, np.float32).astype(np.float64)
    if len(x) < kanal: return None
    x = x[:len(x) // kanal * kanal].reshape(-1, kanal); tepe = float(np.abs(x).max()); m = x.mean(1)
    w = max(1, min(len(m), int(.4 * sr))); c = np.cumsum(np.insert((x * x).mean(1), 0, 0.0)); guc = float(((c[w:] - c[:-w]) / w).max())
    n = 220; adim = max(1, len(m) // n); zarf = [float(np.abs(m[i:i + adim]).max()) for i in range(0, adim * n, adim) if i < len(m)]
    db = lambda v: -99.0 if v <= 1e-9 else 20 * math.log10(v)
    return {"sure": len(m) / sr, "tepe_db": db(tepe), "duzey_db": db(math.sqrt(max(guc, 0))), "zarf": zarf}


def _svg(zarf, w=440, h=46):
    if not zarf: return ""
    m = max(max(zarf), 1e-6); n = len(zarf); ust = []; alt = []
    for i, v in enumerate(zarf):
        x = i * w / max(1, n - 1); y = (v / m) * (h / 2 - 2); ust.append(f"{x:.1f},{h / 2 - y:.1f}"); alt.append(f"{x:.1f},{h / 2 + y:.1f}")
    return f'<svg viewBox="0 0 {w} {h}" preserveAspectRatio="none" class="dalga"><polygon points="{" ".join(ust + alt[::-1])}"/></svg>'


def _sayi(v, hane=1): return f"{v:.{hane}f}".replace(".", ",").replace("-", "\u2212")


def yap(klasor, baslik=None, cikti="DINLE.html", alt=False):
    klasor = os.path.abspath(klasor); dosyalar = []
    for kok, _, adlar in os.walk(klasor):
        for a in adlar:
            if a.lower().endswith(UZANTI) and not a.lower().endswith(".prep.wav"): dosyalar.append(os.path.relpath(os.path.join(kok, a), klasor).replace("\\", "/"))
        if not alt: break
    dosyalar.sort(key=lambda s: [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", s)])
    if not dosyalar: raise SystemExit("ses dosyasi yok: " + klasor)
    oku = lambda ad: json.load(open(os.path.join(klasor, ad), encoding="utf-8")) if os.path.exists(os.path.join(klasor, ad)) else None
    aciklama = oku("aciklama.json") or {}
    lis = {k["file"]: k for k in (oku("licenses.json") or []) if isinstance(k, dict) and "file" in k}
    # sounds.py lisans kaydini calistirildigi klasore (proje kokune) yazar, sesler ise ses/ altindadir: iki yere de bakilir.
    for csv_yol in (os.path.join(klasor, "LICENSES.csv"), os.path.join(os.path.dirname(os.path.abspath(klasor)), "LICENSES.csv")):
        if not os.path.exists(csv_yol): continue
        for r in csv.DictReader(open(csv_yol, encoding="utf-8", newline="")):
            ad = os.path.basename((r.get("file") or "").replace("\\", "/"))
            l = (r.get("licence") or "").strip().lower()
            if ad and ad not in lis: lis[ad] = {"source": r.get("author") or "", "license": l.upper() if l else "lisans yazilmamis", "page": r.get("source_url") or "", "credit_required": not (l in ("cc0", "pd", "pdm", "public domain"))}
    baslik = baslik or os.path.basename(klasor); satirlar = []; uyarili = 0
    for i, d in enumerate(dosyalar):
        o = olc(os.path.join(klasor, d)); ad = os.path.basename(d); notlar = []
        if o is None: olcu = "okunamadı"; dalga = ""
        else:
            if o["tepe_db"] > -0.2: notlar.append("tepe tam düzeyde (filmde kısılarak kullanılır)")
            if o["duzey_db"] < -40: notlar.append("çok kısık")
            olcu = f'{_sayi(o["sure"])} sn · tepe {_sayi(o["tepe_db"])} dB · düzey {_sayi(o["duzey_db"])} dB'; dalga = _svg(o["zarf"])
        uyarili += bool(notlar)
        k = lis.get(ad); kaynak = ""
        if k:
            kaynak = f'{html.escape(str(k.get("source", "")))} · {html.escape(str(k.get("license", "")))}' + (" · atıf gerekir" if k.get("credit_required") else " · atıf gerekmez")
            if k.get("page"): kaynak += f' · <a href="{html.escape(k["page"])}" target="_blank" rel="noopener">kaynak sayfası</a>'
        satirlar.append(f'''<section class="ses" data-ad="{html.escape(d)}">
  <div class="ust"><span class="no">{i + 1}</span><span class="ad">{html.escape(d)}</span></div>
  {f'<p class="ne">{html.escape(str(aciklama.get(d) or aciklama.get(ad)))}</p>' if (aciklama.get(d) or aciklama.get(ad)) else ''}
  <audio controls preload="none" src="{urllib.parse.quote(d)}"></audio>
  {dalga}
  <p class="olcu">{olcu}{' · <b class="uyari">' + ", ".join(notlar) + '</b>' if notlar else ''}{' · ' + kaynak if kaynak else ''}</p>
  <div class="oy">
    <label><input type="radio" name="o{i}" value="iyi"> İyi</label>
    <label><input type="radio" name="o{i}" value="olmadı"> Olmadı</label>
    <label><input type="radio" name="o{i}" value="kararsız"> Kararsız</label>
    <input type="text" class="not" placeholder="İsterseniz not: çok tiz, yapay, uzun...">
  </div>
</section>''')
    sayfa = f'''<!DOCTYPE html>
<html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(baslik)} · dinleme</title>
<style>
:root{{color-scheme:light dark;--zemin:#f6f5f2;--kart:#fff;--yazi:#1c1b19;--soluk:#6b6862;--cizgi:#dedbd4;--vurgu:#1f6f5c;--uyari:#b3541e}}
@media (prefers-color-scheme:dark){{:root{{--zemin:#171614;--kart:#211f1c;--yazi:#eceae5;--soluk:#a19d95;--cizgi:#37342f;--vurgu:#58c2a6;--uyari:#f0a070}}}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--zemin);color:var(--yazi);font:16px/1.5 "Segoe UI",system-ui,sans-serif}}
main{{max-width:760px;margin:0 auto;padding:28px 18px 120px}}h1{{font-size:26px;margin:0 0 6px;text-wrap:balance}}
.giris{{color:var(--soluk);margin:0 0 22px}}.ses{{background:var(--kart);border:1px solid var(--cizgi);border-radius:10px;padding:14px 16px;margin:0 0 12px}}
.ust{{display:flex;gap:10px;align-items:baseline}}.no{{font-variant-numeric:tabular-nums;color:var(--soluk);min-width:1.6em}}.ad{{font-weight:600;overflow-wrap:anywhere}}
.ne{{margin:4px 0 8px}}audio{{width:100%;height:40px;margin:6px 0 2px}}.dalga{{width:100%;height:46px;display:block}}.dalga polygon{{fill:var(--vurgu);opacity:.55}}
.olcu{{color:var(--soluk);font-size:13.5px;margin:4px 0 10px;font-variant-numeric:tabular-nums}}.uyari{{color:var(--uyari)}}a{{color:var(--vurgu)}}
.oy{{display:flex;flex-wrap:wrap;gap:8px 16px;align-items:center}}.oy label{{cursor:pointer;padding:4px 2px}}.not{{flex:1 1 220px;font:inherit;padding:6px 9px;border:1px solid var(--cizgi);border-radius:7px;background:transparent;color:inherit}}
.alt{{position:fixed;left:0;right:0;bottom:0;background:var(--kart);border-top:1px solid var(--cizgi);padding:10px 18px}}
.alt div{{max-width:760px;margin:0 auto;display:flex;gap:12px;align-items:center;flex-wrap:wrap}}
button{{font:inherit;font-weight:600;padding:9px 16px;border-radius:8px;border:0;background:var(--vurgu);color:#fff;cursor:pointer}}
@media (prefers-color-scheme:dark){{button{{color:#0d1b17}}}}
#durum{{color:var(--soluk);font-size:14px}}textarea{{width:100%;height:0;opacity:0;border:0;padding:0;position:absolute;left:-9999px}}
</style></head><body><main>
<h1>{html.escape(baslik)}</h1>
<p class="giris">{len(dosyalar)} ses. Her birini dinleyin, <b>İyi</b> ya da <b>Olmadı</b> deyin. Bitince alttaki düğmeye basıp sonucu Claude'a yapıştırın. Seçimleriniz bu tarayıcıda saklanır; sayfayı kapatıp yeniden açabilirsiniz.{f' Ölçüm {uyarili} seste uyarı verdi; ölçüm sesin güzel olduğunu söylemez.' if uyarili else ''}</p>
{chr(10).join(satirlar)}
</main>
<div class="alt"><div><button id="kopya" type="button">Seçimleri kopyala</button><span id="durum"></span></div></div>
<textarea id="metin" aria-hidden="true" tabindex="-1"></textarea>
<script>
const anahtar = "ses_dinle:" + location.pathname, bolumler = [...document.querySelectorAll(".ses")];
let kayit = {{}}; try {{ kayit = JSON.parse(localStorage.getItem(anahtar) || "{{}}"); }} catch (e) {{}}
function yaz() {{ try {{ localStorage.setItem(anahtar, JSON.stringify(kayit)); }} catch (e) {{}} say(); }}
function say() {{ const n = bolumler.filter(b => (kayit[b.dataset.ad] || {{}}).oy).length; document.getElementById("durum").textContent = n + " / " + bolumler.length + " ses işaretlendi"; }}
bolumler.forEach(b => {{
  const ad = b.dataset.ad, k = kayit[ad] || {{}};
  b.querySelectorAll("input[type=radio]").forEach(r => {{ if (k.oy === r.value) r.checked = true; r.addEventListener("change", () => {{ (kayit[ad] = kayit[ad] || {{}}).oy = r.value; yaz(); }}); }});
  const n = b.querySelector(".not"); n.value = k.not || ""; n.addEventListener("input", () => {{ (kayit[ad] = kayit[ad] || {{}}).not = n.value; yaz(); }});
  b.querySelector("audio").addEventListener("play", e => document.querySelectorAll("audio").forEach(a => {{ if (a !== e.target) a.pause(); }}));
}});
document.getElementById("kopya").addEventListener("click", async () => {{
  const satir = bolumler.map(b => {{ const k = kayit[b.dataset.ad] || {{}}; return "- " + b.dataset.ad + ": " + (k.oy || "dinlenmedi") + (k.not ? " (" + k.not + ")" : ""); }});
  const metin = "Ses dinleme sonucu ({baslik.replace(chr(92), chr(92) * 2).replace('"', chr(92) + '"')}):\\n" + satir.join("\\n");
  const d = document.getElementById("durum");
  try {{ await navigator.clipboard.writeText(metin); d.textContent = "Kopyalandı. Claude'a yapıştırın."; }}
  catch (e) {{ const t = document.getElementById("metin"); t.value = metin; t.select(); const ok = document.execCommand("copy"); d.textContent = ok ? "Kopyalandı. Claude'a yapıştırın." : "Kopyalanamadı; seçimleri elle yazın."; }}
}});
say();
</script></body></html>'''
    yol = os.path.join(klasor, cikti); open(yol, "w", encoding="utf-8").write(sayfa)
    print(f"{len(dosyalar)} ses, {uyarili} uyari -> {yol}")
    return yol


def _sina():
    import tempfile, wave
    with tempfile.TemporaryDirectory() as k:
        def wav(ad, x):
            with wave.open(os.path.join(k, ad), "wb") as f:
                f.setnchannels(1); f.setsampwidth(2); f.setframerate(44100); f.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())
        t = np.arange(int(44100 * 1.5)) / 44100
        wav("2_bip.wav", .5 * np.sin(2 * np.pi * 440 * t)); wav("10_kisik.wav", .002 * np.sin(2 * np.pi * 300 * t)); wav("1_tam \u00e7an.wav", 1.0 * np.sign(np.sin(2 * np.pi * 200 * t)))
        json.dump({"2_bip.wav": "deneme <bip>"}, open(os.path.join(k, "aciklama.json"), "w", encoding="utf-8"))
        open(os.path.join(k, "LICENSES.csv"), "w", encoding="utf-8", newline="").write("file,title,author,source_url,licence\nses\\2_bip.wav,bip,Kenney (kenney.nl),https://kenney.nl/assets/impact-sounds,cc0\n10_kisik.wav,k,Biri,https://ornek.example/x,cc-by\n")
        o = olc(os.path.join(k, "2_bip.wav")); assert abs(o["sure"] - 1.5) < .01 and abs(o["tepe_db"] + 6.02) < .3 and abs(o["duzey_db"] + 9.03) < .4, o
        with wave.open(os.path.join(k, "3_vurus.wav"), "wb") as f:      # keskin vurus, 48 kHz, iki kanal, sagda daha yuksek: tepe -1,0 dB cikmali
            v = np.zeros((48000, 2)); v[2000:2030, 0] = .5; v[2000:2030:2, 1] = .891; v[2001:2030:2, 1] = -.891
            f.setnchannels(2); f.setsampwidth(2); f.setframerate(48000); f.writeframes((v * 32767).astype("<i2").tobytes())
        o = olc(os.path.join(k, "3_vurus.wav")); assert abs(o["tepe_db"] + 1.0) < .1 and abs(o["sure"] - 1.0) < .01, o
        s = open(yap(k, baslik='Deneme "A"'), encoding="utf-8").read()
        assert s.index("1_tam") < s.index("2_bip.wav") < s.index("10_kisik.wav"), "sira dogal degil"
        assert "deneme &lt;bip&gt;" in s and "1_tam%20%C3%A7an.wav" in s and s.count("<audio") == 4
        assert "çok kısık" in s and "tepe tam düzeyde (filmde kısılarak kullanılır)" in s and 'Deneme \\"A\\"' in s
        assert "Kenney (kenney.nl) · CC0 · atıf gerekmez" in s and "Biri · CC-BY · atıf gerekir" in s, "LICENSES.csv okunmadi"
        os.makedirs(os.path.join(k, "ses")); os.replace(os.path.join(k, "2_bip.wav"), os.path.join(k, "ses", "2_bip.wav"))   # kayit kokte, ses alt klasorde
        s2 = open(yap(os.path.join(k, "ses"), baslik="Alt"), encoding="utf-8").read()
        assert "Kenney (kenney.nl) · CC0 · atıf gerekmez" in s2, "ust klasordeki LICENSES.csv okunmadi"
    print("sinamalar gecti")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["sina"]: _sina()
    elif a and not a[0].startswith("-"):
        sec = lambda ad, v: a[a.index(ad) + 1] if ad in a else v
        yap(a[0], baslik=sec("--baslik", None), cikti=sec("--cikti", "DINLE.html"), alt="--alt" in a)
    else: print(__doc__)
