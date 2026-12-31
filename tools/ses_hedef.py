"""Yalniz sesi kurar (film basina ~3 sn): timeline.json'daki sesleri render.py ile ayni zincirle karistirir, sinirlayicidan SONRA
hedef LUFS'a oturan kazanci arar, goruntuyu yeniden cizmeden filmin sesini degistirir ve en yuksek anlari o anda calan seslerle yazar.
Kullanim (film klasorunde): python ../_ortak/ses_hedef.py timeline.json film.mp4 [-16.4] [ortam LUFS, -24]
Sakin, seyrek sesli film: python ../_ortak/ses_hedef.py timeline.json film.mp4 sabit -34   (LUFS hedefi kovalanmaz: vurus ve hapsirik -11, doku -14,5;
hedefi kovalamak vuruslari sinirlayiciya dayiyor, -24'teki ruzgar bile "kis firtinasi" gibi duyuluyor: Gemini, 23 Aralik 2026)
Ses turu tavani (anlik LUFS): doku sesi (hisirti, kanat, kumas, kum, yaprak) -14, vurus -11,5, hapsirik -8,5, ortam yatagi -24, kapanis tonu -28; hedefe
yetmezse olay sesleri birlikte (k dB) kayar, ortam kaymaz.
Neden: tepe degeriyle ayarlanan uzun, genis bantli hisirti kulaga vurustan yuksek gelir; tek vurus (tas suruklenmesi, hisirti) karisimin LUFS'unu tek basina tasiyordu; Gemini "sert vurus, ugultu" duydu (23 Aralik 2026)."""
import json, os, re, subprocess, sys
import numpy as np
TL, FILM = sys.argv[1:3]; HEDEF = float(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3] != "sabit" else -16.4
SABIT = len(sys.argv) > 3 and sys.argv[3] == "sabit"; ORTAM = float(sys.argv[4]) if len(sys.argv) > 4 else -24.0
tl = json.load(open(TL, encoding="utf-8")); A = tl["audio"]; V = tl["video"]; kr = tl.get("kararma", .5)
top = round(sum(v["duration"] for v in V) - sum(v.get("gecis", 0) for v in V[1:]) + tl.get("son_tutus", 0), 3); inp, fc, lab = [], [], []
for a in A:
    if SABIT and "hapsu" in a["file"]: a["lp"] = 2800                     # kodla uretilen hapsirik tiz haliyle "carpma" gibi duyuldu
    if "golge" in a["file"] or (a.get("dongu") and "kabarcik" in a["file"]) or "bahar_su" in a["file"]: a["hp"] = max(a.get("hp") or 0, 170)   # su alti yatagi ve golge gurlemesi ugultu yapmasin
    if "bacak_tikirti" in a["file"]: a["hp"] = max(a.get("hp") or 0, 220)   # tikirti ince kalsin, altindaki gurleme gitsin
    if "hisirti" in a["file"]: a["lp"] = min(a.get("lp", 3200), 3200); a["fade_in"] = max(a.get("fade_in", 0), .12)   # keskin "vuus" degil, yumusak hisirti
for j, a in enumerate(A):
    if a.get("dongu"): inp += ["-stream_loop", "-1"]
    inp += ["-i", a["file"]]; d = a.get("duration", top - a["start"] if a.get("dongu") else None); ts = a.get("trim_start", 0)
    f = f"[{j}:a]atrim=start={ts}" + (f":duration={d}" if d else "") + ",asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo"
    if a.get("hp"): f += f",highpass=f={a['hp']}"
    if a.get("lp"): f += f",lowpass=f={a['lp']}"
    f += f",volume={a.get('volume', 1)}"
    if a.get("fade_in"): f += f",afade=t=in:d={a['fade_in']}"
    if a.get("fade_out") and d: f += f",afade=t=out:st={max(d-a['fade_out'],0)}:d={a['fade_out']}"
    ms = round(a["start"] * 1000); fc.append(f + f",adelay={ms}|{ms},apad=whole_dur={top}[a{j}]"); lab.append(f"[a{j}]")
DOKU = re.compile("hisirti|kanat|silkelenme|cloth|tuy|kum_akisi|yuzgec|golge|supurge|surtunme|kayar|yaprak_konma|yontma|gicirti|kabarcik|ton_pad")
def karistir():
    """zinciri guncel volume degerleriyle kurar; donus: karisimin LUFS'u"""
    z = [re.sub(r",volume=[-\d.e]+", f",volume={A[j].get('volume', 1)}", s, count=1) for j, s in enumerate(fc[:-1])] + fc[-1:]
    subprocess.run(["ffmpeg", "-y", "-v", "error"] + inp + ["-filter_complex", ";".join(z), "-map", "[mix]", "-c:a", "pcm_f32le", HAM], check=True); return olc(HAM)[0]
def tekler(j):
    """bir sesin (ya da birlikte calan ortam yataklarinin) en yuksek anlik LUFS'u; volume=1 icin"""
    s = re.sub(r",volume=[-\d.e]+", ",volume=1", fc[j], count=1); s = s[:s.rindex("[a")] ; s = "[0:a]" + s[s.index("]") + 1:]
    a = A[j]; g_ = (["-stream_loop", "-1"] if a.get("dongu") else []) + ["-i", a["file"]]
    q = subprocess.run(["ffmpeg", "-hide_banner", "-nostats"] + g_ + ["-filter_complex", s + ",ebur128=framelog=info[o]", "-map", "[o]", "-t", str(top), "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    v = [float(y) for x, y in re.findall(r"t:\s*([\d.]+)\s.*?M:\s*(-?[\d.]+)", q)]; return (np.median(v) if a.get("dongu") else max(v)) if v else -90.0
fc.append("".join(lab) + f"amix=inputs={len(lab)}:normalize=0:dropout_transition=0,atrim=0:{top},afade=t=out:st={top-kr}:d={kr}[mix]")
HAM, SON, YENI = FILM + ".ham.wav", FILM + ".ses.m4a", FILM + ".yeni.mp4"
def olc(f, on=""):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", f, "-vn", "-af", on + "ebur128=peak=true:framelog=info", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    s = r.split("Summary:")[1]; M = np.array([(float(x), float(y)) for x, y in re.findall(r"t:\s*([\d.]+)\s.*?M:\s*(-?[\d.]+)", r)])
    return float(s.split("I:")[1].split("LUFS")[0]), float(s.split("Peak:")[1].split("dBFS")[0]), M[M[:, 0] > .4]
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(4) as ex: TEK = list(ex.map(tekler, range(len(A))))
# ayni cizelgeye ikinci kez calisinca kendi yazdigi duzeyi baslangic sanmasin: ilk duzey cizelgede durur, elle degistirilen ses yeni baslangictir
ILK = [a["volume_ilk"] if "volume_ilk" in a and a.get("volume") == a.get("volume_son") else a.get("volume", 1) for a in A]; sin = tl.get("limit", .8)
zincir = lambda g: f"volume={g:.2f}dB,alimiter=limit={sin}:level=false:attack=3:release=80"
g = 26.0                                                          # sabit kazanc: duzeyler asagida mutlak LUFS olarak kurulur
sinif = ["yatak" if a.get("dongu") else "ton" if "ton_pad" in a["file"] else "hapsu" if "hapsu" in a["file"] else "gurleme" if "golge" in a["file"] else "doku" if DOKU.search(a["file"]) else "vurus" for a in A]
TAVAN = {"hapsu": -11.0, "doku": -14.5, "vurus": -11.0, "gurleme": -25.0} if SABIT else {"gurleme": -20.0, "hapsu": -9.0, "doku": -14.0, "vurus": -12.0}; ny = max(1, sinif.count("yatak"))
EK = float(sys.argv[5]) if len(sys.argv) > 5 else 0.0; TAVAN = {s: v + EK for s, v in TAVAN.items()}   # 5. arguman: butun olay seslerine ek dB
ham_ = [20 * np.log10(max(v, 1e-6)) + T for v, T in zip(ILK, TEK)]; ort = {s: np.median([h for h, q in zip(ham_, sinif) if q == s]) for s in set(sinif)}
def kur(k):
    """k: olay seslerinin ortak kaymasi (dB). Sinif ortancasinin altindaki ses, farkinin 0,6'si kadar geride kalir (ikincil sesler ikincil kalsin)"""
    for j, a in enumerate(A):
        s = sinif[j]; L_ = ORTAM - 10 * np.log10(ny) if s == "yatak" else min(-28.0, ORTAM - 4) if s == "ton" else TAVAN[s] + k + .6 * min(0, ham_[j] - ort[s])
        a["volume"] = round(float(10 ** ((L_ - g - TEK[j]) / 20)), 5)
    h = karistir(); return (h,) + olc(HAM, zincir(g) + ",")
k = 0.0
for _ in range(7):
    h, I, P, M = kur(k)
    if SABIT or abs(I - HEDEF) < .12: break
    k += float(np.clip((HEDEF - I) * 1.15, -5, 5))
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", HAM, "-af", zincir(g), "-c:a", "aac", "-b:a", "192k", "-ar", "48000", SON], check=True)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", FILM, "-i", SON, "-map", "0:v", "-map", "1:a", "-c", "copy", "-movflags", "+faststart", YENI], check=True)
I, P, M = olc(YENI); os.replace(YENI, FILM); os.remove(HAM); os.remove(SON)
for a, v in zip(A, ILK): a["volume_ilk"], a["volume_son"] = v, a["volume"]
tl["lufs"] = round(h + g, 2); json.dump(tl, open(TL, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{os.path.basename(FILM)}: {I:.1f} LUFS, tepe {P:.1f}; ham {h:.1f}, kazanc {g:+.1f} dB (tl lufs={h+g:.1f}); anlik %10/%50/%95: " + "/".join(f"{x:.0f}" for x in np.percentile(M[:, 1], [10, 50, 95])))
sec = []
for t, m in sorted(M.tolist(), key=lambda x: -x[1]):
    if all(abs(t - q[0]) > .6 for q in sec): sec.append((t, m))
    if len(sec) == 5: break
print(f"   olay kaymasi k={k:+.1f} dB: doku {TAVAN['doku'] + k:.1f}, vurus {TAVAN['vurus'] + k:.1f} LUFS; ortam {ORTAM:.0f}, kapanis tonu {min(-28, ORTAM - 4):.0f}")
for t, m in sec:
    ad = [f"{a['file'].split('/')[-1]}@{a['start']:.2f}" for a in A if not a.get("dongu") and t - .75 <= a["start"] <= t + .05]
    print(f"   {t:5.1f} sn {m:6.1f}  {', '.join(ad)}")
