"""ElevenLabs ses efekti uretici.

Kullanim:
  Tek ses:  python elevenlabs_sfx.py --text "Crackling campfire at night" --duration 8 --loop --out ses/ates.mp3
  Toplu:    python elevenlabs_sfx.py --batch ses_listesi.json --outdir D:/proje/ses

Toplu JSON formati (liste):
  [{"name": "s01_ates", "text": "...", "duration": 8, "loop": true, "influence": 0.4}, ...]

API anahtari: ELEVENLABS_API_KEY ortam degiskeni -> Windows kullanici degiskeni -> proje kokunden
yukari dogru ilk .env (elevenlabs_konusma.py ile ayni arama). Deger hicbir yere yazdirilmaz.
Yalniz standart kutuphane (2026-12-07: 'requests' bagimliligi kaldirildi, .env okuma eklendi).

Kredi tavani ve kuru calistirma gerekiyorsa bunun yerine:
  python elevenlabs_konusma.py efekt --json ses_listesi.json --kuru      (plan + tahmini kredi)
  python elevenlabs_konusma.py efekt --json ses_listesi.json --tavan N   (N krediyi asmaz)
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from elevenlabs_konusma import anahtar_bul  # noqa: E402

API = "https://api.elevenlabs.io/v1/sound-generation"
MODEL = "eleven_text_to_sound_v3"


def get_key(kok="."):
    key, _kaynak, aranan = anahtar_bul(None, kok)
    if not key:
        sys.exit("HATA: ELEVENLABS_API_KEY bulunamadi. Aranan yerler:\n  - " + "\n  - ".join(aranan))
    return key


def generate(key, text, out, duration=None, loop=False, influence=0.5, fmt="mp3_44100_128"):
    body = {"text": text, "model_id": MODEL, "prompt_influence": influence, "loop": loop}
    if duration:
        body["duration_seconds"] = max(0.5, min(30.0, float(duration)))
    veri = json.dumps(body).encode("utf-8")
    url = API + "?" + urllib.parse.urlencode({"output_format": fmt})
    for attempt in range(3):
        req = urllib.request.Request(url, data=veri, method="POST",
                                     headers={"xi-api-key": key, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                icerik = r.read()
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and attempt < 2:   # 500/502'de yeniden deneme yok: cift harcama riski
                time.sleep(5 * (attempt + 1))
                continue
            print(f"HATA {e.code}: {e.read()[:300].decode('utf-8', 'replace')}")
            return False
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            print(f"HATA: baglanti ({getattr(e, 'reason', e)}); yeniden denenmedi (cift harcama riski)")
            return False
        out = Path(out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(icerik)
        print(f"OK  {out}  ({len(icerik)//1024} KB)")
        return True
    print("HATA: 3 denemede basarisiz")
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--text")
    ap.add_argument("--duration", type=float)
    ap.add_argument("--loop", action="store_true")
    ap.add_argument("--influence", type=float, default=0.5)
    ap.add_argument("--out")
    ap.add_argument("--batch")
    ap.add_argument("--outdir", default=".")
    ap.add_argument("--skip-existing", action="store_true", default=True)
    a = ap.parse_args()
    key = get_key(a.outdir if a.batch else (str(Path(a.out).parent) if a.out else "."))

    if a.batch:
        items = json.loads(Path(a.batch).read_text(encoding="utf-8-sig"))
        ok = 0
        for it in items:
            out = Path(a.outdir) / f"{it['name']}.mp3"
            if a.skip_existing and out.exists():
                print(f"VAR {out} (atlandi)")
                ok += 1
                continue
            ok += generate(key, it["text"], out, it.get("duration"), it.get("loop", False),
                           it.get("influence", 0.5))
        print(f"\n{ok}/{len(items)} ses hazir.")
    elif a.text and a.out:
        generate(key, a.text, a.out, a.duration, a.loop, a.influence)
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
