"""timeline.json dosyasindan CapCut (masaustu, Windows) taslagi olusturur.

Kullanim:
  python capcut_build.py D:/calisma/hikaye/1/timeline.json

  python capcut_build.py <timeline.json> --kuru   -> yalniz on denetim + kesme saniyeleri; taslaga dokunmaz

ONEMLI: Calistirmadan once CapCut'i KAPAT. Sonra CapCut'i ac, taslak listede gorunur.
Disa aktarma (Export) CapCut icinden elle yapilir.

Guvenlik (2026-12-07): once butun dosyalar denetlenir; hata varsa taslaga hic dokunulmaz.
Ayni adli taslak varsa (kullanicinin CapCut'ta elle yaptigi duzeltmeler dahil) proje klasorunde
kurgu/taslak_yedek/<ad>_<tarih>/ altina kopyalanir; kurulum yarida kalirsa yedek geri konur.
"fps" yazilmazsa ilk klibin kare hizi kullanilir (kaynak 24 ise 24; 30'a cevirme takilma yapar).

timeline.json formati (yollar timeline.json'a goreli veya mutlak olabilir):
{
  "name": "sicak_hikaye_01",
  "width": 1920, "height": 1080, "fps": 30,
  "mute_video_audio": true,
  "transition": "叠化",             # klipler arasi gecis (Cross dissolve). Bos birak = yok
  "transition_duration": 0.5,
  "video": [
    {"file": "klipler/s01.mp4", "duration": 8.0},           # duration bos ise dosya suresi kullanilir
    {"file": "klipler/s02.mp4", "trim_start": 0.5, "duration": 6.5}
  ],
  "audio": [
    {"file": "ses/ambiyans.mp3", "start": 0, "duration": 60, "volume": 0.5, "track": "ambiyans", "fade_in": 1, "fade_out": 2},
    {"file": "ses/s03_dal.mp3",  "start": 17.2, "volume": 1.0, "track": "efekt"}
  ]
}
"""
import datetime
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

SEC = 1000000  # pycapcut ile ayni birim (mikrosaniye); --kuru modunda pycapcut gerekmesin diye burada


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "default=nw=1:nk=1", str(path)], capture_output=True, text=True)
    try:
        return float(out.stdout.strip())
    except ValueError:
        return None


def probe_fps(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=r_frame_rate", "-of", "default=nw=1:nk=1", str(path)],
                         capture_output=True, text=True)
    try:
        a, b = out.stdout.strip().split("/")
        return float(a) / float(b)
    except (ValueError, ZeroDivisionError):
        return None


def on_denetim(tl, res):
    """Taslaga dokunmadan once her seyi denetler. (hatalar, uyarilar, plan) dondurur.
    plan: video = [(dosya, trim_start, sure, film_bas)], ses = [(dosya, bas, sure, iz)], toplam, fps."""
    hata, uyari, video, ses = [], [], [], []
    t, fpsler = 0.0, []
    for i, v in enumerate(tl.get("video", []), 1):
        f = res(v["file"])
        if not Path(f).is_file():
            hata.append(f"video {i}: dosya yok: {f}")
            continue
        full = probe(f)
        if full is None:
            hata.append(f"video {i}: sure okunamadi (bozuk dosya?): {f}")
            continue
        ts = float(v.get("trim_start", 0))
        if ts >= full:
            hata.append(f"video {i}: trim_start {ts:g} sn klipten ({full:.2f} sn) uzun: {f}")
            continue
        istenen = float(v.get("duration") or (full - ts))
        dur = min(istenen, full - ts)
        if istenen - dur > 0.02:
            uyari.append(f"video {i} ({Path(f).name}): istenen {istenen:.2f} sn, klipte kalan {dur:.2f} sn; "
                         f"film {istenen - dur:.2f} sn kisaldi, SONRAKI SESLERIN saniyesi kayar")
        fp = probe_fps(f)
        if fp:
            fpsler.append((round(fp, 2), Path(f).name))
        video.append((f, ts, dur, t))
        t += dur
    toplam = t
    if not video and not hata:
        hata.append("video listesi bos")
    kaynak_fps = fpsler[0][0] if fpsler else None
    farkli = sorted({a for a, _ in fpsler})
    if len(farkli) > 1:
        uyari.append(f"kliplerin kare hizi farkli: {farkli}; kesme basinda/sonunda bosta kare denetle")
    fps = tl.get("fps") or (int(round(kaynak_fps)) if kaynak_fps else 30)
    if kaynak_fps and abs(float(fps) - kaynak_fps) > 0.6:
        uyari.append(f"timeline fps {fps}, kaynak klipler {kaynak_fps:g}; kaynak hizini kullan (takilma yapar)")
    izler = {}
    for i, a in enumerate(tl.get("audio", []), 1):
        f = res(a["file"])
        if not Path(f).is_file():
            hata.append(f"ses {i}: dosya yok: {f}")
            continue
        full = probe(f)
        if full is None:
            hata.append(f"ses {i}: sure okunamadi: {f}")
            continue
        start = float(a.get("start", 0))
        if start < 0:
            hata.append(f"ses {i}: baslangic eksi: {f}")
            continue
        if not hata and start >= toplam:
            hata.append(f"ses {i} ({Path(f).name}): {start:g}. saniyede basliyor ama film {toplam:.2f} sn")
            continue
        dur = min(float(a.get("duration") or full), full, max(0.1, toplam - start))
        iz = a.get("track", "efekt")
        for b0, b1, ad in izler.get(iz, []):
            if start < b1 - 1e-6 and b0 < start + dur - 1e-6:
                hata.append(f"ses {i} ({Path(f).name}): '{iz}' izinde {ad} ile cakisiyor "
                            f"({start:.2f}-{start + dur:.2f} / {b0:.2f}-{b1:.2f}); baska iz adi ver")
        izler.setdefault(iz, []).append((start, start + dur, Path(f).name))
        ses.append((f, start, dur, iz))
    return hata, uyari, dict(video=video, ses=ses, toplam=toplam, fps=int(fps))


def us(sec):
    return int(round(float(sec) * SEC))


def capcut_running():
    r = subprocess.run(["tasklist", "/FI", "IMAGENAME eq CapCut.exe"], capture_output=True, text=True)
    return "CapCut.exe" in r.stdout


def main(tl_path, kuru=False):
    tl_path = Path(tl_path).resolve()
    base = tl_path.parent
    tl = json.loads(tl_path.read_text(encoding="utf-8-sig"))

    def res(p):
        p = Path(str(p).replace("\\", "/"))
        return str(p if p.is_absolute() else (base / p).resolve())

    hata, uyari, plan = on_denetim(tl, res)
    for u in uyari:
        print("UYARI: " + u)
    kesmeler = [round(b, 3) for _, _, _, b in plan["video"][1:]]
    print(f"Plan: {len(plan['video'])} klip, {len(plan['ses'])} ses, toplam {plan['toplam']:.2f} sn, {plan['fps']} fps")
    print("Kesme saniyeleri (klip_denetim.py film --kesmeler icin): " + ",".join(f"{k:g}" for k in kesmeler))
    if hata:
        for h in hata:
            print("HATA: " + h)
        sys.exit("DUR: yukaridaki hatalar duzeltilmeden taslak olusturulmaz. Mevcut taslaga DOKUNULMADI.")
    if kuru:
        print("Kuru mod: taslak olusturulmadi.")
        return
    if capcut_running():
        sys.exit("HATA: CapCut acik. Once CapCut'i kapat, sonra tekrar calistir.")

    import pycapcut as cc
    from pycapcut import trange
    drafts = Path(os.environ["LOCALAPPDATA"]) / "CapCut" / "User Data" / "Projects" / "com.lveditor.draft"
    eski = drafts / tl["name"]
    yedek = None
    if eski.is_dir():
        yedek = base / "kurgu" / "taslak_yedek" / f"{tl['name']}_{datetime.datetime.now():%Y%m%d_%H%M%S}"
        shutil.copytree(eski, yedek)
        print(f"Ayni adli taslak vardi; yedegi alindi: {yedek}")
    try:
        folder = cc.DraftFolder(str(drafts))
        script = folder.create_draft(tl["name"], tl.get("width", 1920), tl.get("height", 1080),
                                     plan["fps"], allow_replace=True)
        _doldur(script, tl, res, cc, trange)
        script.save()
    except Exception as e:
        if eski.exists():
            shutil.rmtree(eski, ignore_errors=True)
        if yedek:
            shutil.copytree(yedek, eski)
            sys.exit(f"HATA: taslak kurulamadi ({type(e).__name__}: {e}). Eski taslak yedekten GERI KONDU.")
        sys.exit(f"HATA: taslak kurulamadi ({type(e).__name__}: {e}). Yarim taslak silindi.")
    print(f"OK: CapCut taslagi '{tl['name']}' olusturuldu ({plan['toplam']:.1f} sn, {len(plan['video'])} klip, "
          f"{len(plan['ses'])} ses). CapCut'i acip kontrol et ve Export yap.")


def _doldur(script, tl, res, cc, trange):
    script.add_track(cc.TrackType.video, "ana")
    mute = tl.get("mute_video_audio", True)
    trans_name = tl.get("transition")
    trans = getattr(cc.TransitionType, trans_name) if trans_name else None
    trans_dur = us(tl.get("transition_duration", 0.5))

    t = 0
    vids = tl["video"]
    for i, v in enumerate(vids):
        f = res(v["file"])
        full = probe(f)
        ts = float(v.get("trim_start", 0))
        dur = float(v.get("duration") or (full - ts))
        dur = min(dur, full - ts)
        # istege bagli: "scale" (or. 1.15), "transform_x"/"transform_y" (pycapcut birimi: yarim tuval; y+ = yukari)
        cs = None
        if any(k in v for k in ("scale", "transform_x", "transform_y")):
            sc = float(v.get("scale", 1.0))
            cs = cc.ClipSettings(scale_x=sc, scale_y=sc, transform_x=float(v.get("transform_x", 0.0)),
                                 transform_y=float(v.get("transform_y", 0.0)))
        seg = cc.VideoSegment(f, trange(us(t), us(dur)),
                              source_timerange=trange(us(ts), us(dur)),
                              volume=0.0 if mute else float(v.get("volume", 1.0)),
                              clip_settings=cs)
        # istege bagli, klip basina: "transition_out" (TransitionType adi, or. "叠化") + "transition_out_duration" sn
        #   = bu klipten SONRAKI klibe gecis (genel "transition"i bu kesme icin gecersiz kilar)
        # "alpha_in"/"alpha_out" sn = klip basinda siyahtan acilis / sonunda kararma (opaklik anahtar karesi)
        if v.get("transition_out") and i < len(vids) - 1:
            seg.add_transition(getattr(cc.TransitionType, v["transition_out"]),
                               duration=us(v.get("transition_out_duration", 0.5)))
        elif trans and i < len(vids) - 1:
            seg.add_transition(trans, duration=trans_dur)
        if v.get("alpha_in"):
            seg.add_keyframe(cc.KeyframeProperty.alpha, 0, 0.0)
            seg.add_keyframe(cc.KeyframeProperty.alpha, us(v["alpha_in"]), 1.0)
        if v.get("alpha_out"):
            seg.add_keyframe(cc.KeyframeProperty.alpha, us(dur - float(v["alpha_out"])), 1.0)
            seg.add_keyframe(cc.KeyframeProperty.alpha, us(dur) - 1, 0.0)
        script.add_segment(seg, "ana")
        t += dur
    total = t

    tracks = set()
    for a in tl.get("audio", []):
        name = a.get("track", "efekt")
        if name not in tracks:
            script.add_track(cc.TrackType.audio, name)
            tracks.add(name)
        f = res(a["file"])
        full = probe(f)
        start = float(a.get("start", 0))
        dur = float(a.get("duration") or full)
        dur = min(dur, full, max(0.1, total - start))
        seg = cc.AudioSegment(f, trange(us(start), us(dur)), volume=float(a.get("volume", 1.0)))
        if a.get("fade_in") or a.get("fade_out"):
            seg.add_fade(us(a.get("fade_in", 0)), us(a.get("fade_out", 0)))
        script.add_segment(seg, name)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--kuru"]
    if len(args) != 1:
        sys.exit(__doc__)
    main(args[0], kuru="--kuru" in sys.argv[1:])
