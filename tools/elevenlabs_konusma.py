"""ElevenLabs konusma (TTS), ses tasarlama, toplu efekt ve bakiye araci.

elevenlabs_sfx.py'nin kardesi; o dosyaya dokunmaz. Yalniz standart kutuphane (urllib).

Komutlar (her komutta --kuru ile API cagrisi olmadan plan + tahmini kredi):
  bakiye       GET /v1/user/subscription -> kalan kredi
  ses-tasarla  POST /v1/text-to-voice/design -> 3 onizleme mp3 + generated_voice_id listesi
  ses-kaydet   POST /v1/text-to-voice -> secilen onizlemeyi kalici sese cevirir, voice_id yazar
  konus        POST /v1/text-to-speech/{voice_id} -> tek replik ya da JSON 'replikler' listesi
  efekt        POST /v1/sound-generation -> JSON 'efektler' listesi (nesne icindeki anahtar)

Ornekler:
  python elevenlabs_konusma.py bakiye
  python elevenlabs_konusma.py konus --json ses/ses_listesi_s01_s02.json --kuru
  python elevenlabs_konusma.py konus --json ses/ses_listesi_s01_s02.json --tavan 700
  python elevenlabs_konusma.py konus --metin "Merhaba!" --voice-id ID --cikti ses/replik/deneme.mp3
  python elevenlabs_konusma.py efekt --json ses/ses_listesi_s01_s02.json --tavan 1600
  python elevenlabs_konusma.py ses-tasarla --json ses/ses_listesi_s01_s02.json --sec volta_A
  python elevenlabs_konusma.py ses-kaydet --onizleme-json ses/tasarim/volta_A_onizlemeler.json --secim 2 --karakter volta

Anahtar sirasi: ELEVENLABS_API_KEY ortam degiskeni (Windows'ta kullanici kayit defteri dahil)
-> --env ile verilen dosya -> proje kokunden (--kok) yukari dogru ilk .env. Deger hicbir yere yazdirilmaz.

Proje koku (--kok): verilmezse, --json dosyasi 'ses' adli klasordeyse onun ust klasoru, degilse calisma klasoru.
Varsayilan yollar koke gore: ses/sesler.json, ses/tasarim/, ses/harcama_gunlugu.csv.

Kredi kurallari (elevenlabs.io/docs, 2026-12 okundu):
  - TTS: 1 kredi/karakter x modelin character_cost_multiplier'i (gercek modda GET /v1/models'tan okunur).
  - Efekt: sure verilirse 40 kredi/sn; sure verilmezse uretim basi 200 (fiyat sayfasi).
  - Voice Design: yalniz onizleme metninin karakteri kadar, 3 onizleme icin bir kez. Kaydetmek kredi harcamaz.
"""
import argparse
import base64
import csv
import datetime
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

try:
    sys.stdout.reconfigure(errors="replace")
    sys.stderr.reconfigure(errors="replace")
except Exception:
    pass

API_TABAN = "https://api.elevenlabs.io"
ANAHTAR_ADI = "ELEVENLABS_API_KEY"

TTS_MODEL = "eleven_v4"              # docs/models: "Our most emotive..." ; Turkce destekli
TASARIM_MODEL = "eleven_ttv_v3"      # docs: eleven_ttv_v3 | eleven_multilingual_ttv_v2 (API varsayilani)
EFEKT_MODEL = "eleven_text_to_sound_v3"
BICIM = "mp3_44100_128"

EFEKT_KREDI_SN = 40.0
EFEKT_KREDI_SABIT = 200.0
TASARIM_METIN_MIN, TASARIM_METIN_MAX = 100, 1000

CIKIS_TAMAM, CIKIS_HATA, CIKIS_AYAR, CIKIS_TAVAN = 0, 1, 2, 3


class ApiHata(Exception):
    def __init__(self, durum, mesaj):
        super().__init__(f"{durum}: {mesaj}")
        self.durum = durum
        self.mesaj = mesaj


class TavanDur(Exception):
    pass


# --------------------------------------------------------------------------- anahtar

def env_dosyasi_oku(yol):
    try:
        for satir in Path(yol).read_text(encoding="utf-8-sig").splitlines():
            satir = satir.strip()
            if not satir or satir.startswith("#") or "=" not in satir:
                continue
            ad, deger = satir.split("=", 1)
            ad = ad.strip()
            if ad.startswith("export "):
                ad = ad[7:].strip()
            if ad == ANAHTAR_ADI:
                deger = deger.strip()
                if len(deger) >= 2 and deger[0] == deger[-1] and deger[0] in "\"'":
                    deger = deger[1:-1]
                return deger.strip() or None
    except OSError:
        return None
    return None


def anahtar_bul(env_yolu, kok):
    """(anahtar, kaynak, aranan_yerler) dondurur; anahtar degeri asla yazdirilmaz."""
    aranan = [f"{ANAHTAR_ADI} ortam degiskeni"]
    k = os.environ.get(ANAHTAR_ADI, "").strip()
    if k:
        return k, "ortam degiskeni", aranan
    if os.name == "nt":
        aranan.append("Windows kullanici ortam degiskeni (kayit defteri)")
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as h:
                k = str(winreg.QueryValueEx(h, ANAHTAR_ADI)[0]).strip()
            if k:
                return k, "kullanici ortam degiskeni (kayit defteri)", aranan
        except Exception:
            pass
    if env_yolu:
        aranan.append(f"--env dosyasi: {env_yolu}")
        k = env_dosyasi_oku(env_yolu)
        if k:
            return k, f".env: {env_yolu}", aranan
        return None, None, aranan
    d = Path(kok).resolve()
    for klasor in [d, *d.parents]:
        aday = klasor / ".env"
        aranan.append(str(aday))
        if aday.is_file():
            k = env_dosyasi_oku(aday)
            if k:
                return k, f".env: {aday}", aranan
    return None, None, aranan


def anahtar_hatasi(aranan):
    print("\nHATA: ElevenLabs API anahtari bulunamadi; hicbir API cagrisi yapilmadi, kredi harcanmadi.")
    print("Aranan yerler:")
    for a in aranan:
        print(f"  - {a}")
    print("Cozum (birini yapin):")
    print(f"  1) Proje kokundeki .env dosyasina su satiri ekleyin:  {ANAHTAR_ADI}=<anahtariniz>")
    print("  2) Baska bir .env dosyasini gosterin:  --env <yol>")
    print(f"  3) Kullanici ortam degiskeni tanimlayin:  setx {ANAHTAR_ADI} \"<anahtariniz>\"  (yeni terminalde gecerli)")
    print("Denemek icin once --kuru ile calistirin (anahtar gerekmez).")
    sys.exit(CIKIS_AYAR)


# --------------------------------------------------------------------------- HTTP

def istek(yontem, yol, anahtar, taban, sorgu=None, govde=None, zaman_asimi=180):
    """(icerik_bayt, content_type) dondurur. POST'ta zaman asimi tekrar denenmez (cift harcama riski)."""
    url = taban.rstrip("/") + yol
    if sorgu:
        url += "?" + urllib.parse.urlencode(sorgu)
    veri = json.dumps(govde, ensure_ascii=False).encode("utf-8") if govde is not None else None
    basliklar = {"xi-api-key": anahtar, "Accept": "*/*"}
    if veri is not None:
        basliklar["Content-Type"] = "application/json"
    tekrar_kodlari = (409, 429, 503) if yontem == "POST" else (409, 429, 500, 502, 503, 504)
    for deneme in range(3):
        req = urllib.request.Request(url, data=veri, method=yontem, headers=basliklar)
        try:
            with urllib.request.urlopen(req, timeout=zaman_asimi) as r:
                return r.read(), r.headers.get("Content-Type", "")
        except urllib.error.HTTPError as e:
            try:
                metin = e.read()[:400].decode("utf-8", "replace")
            except Exception:
                metin = ""
            if e.code in tekrar_kodlari and deneme < 2:
                print(f"    ({e.code}, {5 * (deneme + 1)} sn sonra yeniden deneniyor)")
                time.sleep(5 * (deneme + 1))
                continue
            raise ApiHata(e.code, metin)
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as e:
            if yontem == "GET" and deneme < 2:
                time.sleep(5 * (deneme + 1))
                continue
            raise ApiHata(0, f"baglanti hatasi: {getattr(e, 'reason', e)}")
    raise ApiHata(0, "3 denemede basarisiz")


def api_hata_aciklama(h):
    m = h.mesaj.lower()
    if h.durum == 401:
        return "Anahtar gecersiz ya da yetkisiz (401). Anahtari kontrol edin."
    if h.durum == 402 or "quota_exceeded" in m or "insufficient" in m:
        return f"Kredi yetersiz ({h.durum}): {h.mesaj[:200]}"
    if h.durum == 422:
        return f"Gecersiz istek (422) - parametre/model kimligi reddedildi: {h.mesaj[:300]}"
    return f"API hatasi {h.durum}: {h.mesaj[:300]}"


def durdurucu_hata(h):
    m = h.mesaj.lower()
    return h.durum in (401, 402, 403) or "quota_exceeded" in m


# --------------------------------------------------------------------------- bakiye / oturum

def bakiye_oku(anahtar, taban):
    icerik, _ = istek("GET", "/v1/user/subscription", anahtar, taban)
    d = json.loads(icerik.decode("utf-8"))
    kullanilan = int(d.get("character_count", 0))
    limit = int(d.get("character_limit", 0))
    return {
        "kullanilan": kullanilan,
        "limit": limit,
        "kalan": limit - kullanilan,
        "tier": d.get("tier", "?"),
        "yenilenme": d.get("next_character_count_reset_unix"),
        "asim_izni": d.get("max_credit_limit_extension"),
    }


class Oturum:
    """Kuru/gercek mod, tavan korumasi ve harcama gunlugu."""

    def __init__(self, a, komut):
        self.a = a
        self.komut = komut
        self.kuru = a.kuru
        self.tavan = a.tavan
        self.taban = a.api_taban
        self.kok = Path(a.kok)
        self.gunluk = Path(a.gunluk) if a.gunluk else self.kok / "ses" / "harcama_gunlugu.csv"
        self.anahtar = None
        self.ilk = None
        self.son = None
        self.tahmin_toplam = 0.0
        self.tamamlanan_tahmin = 0.0
        self.uretilen = 0
        self.durum = "tamam"
        self.notlar = []
        self.anahtar, self.anahtar_kaynak, self.aranan = anahtar_bul(a.env, self.kok)

    # -- baslangic
    def baslat(self):
        if self.kuru:
            if self.anahtar:
                print(f"Anahtar: bulundu ({self.anahtar_kaynak}); kuru modda kullanilmayacak.")
            else:
                print("Anahtar: BULUNAMADI (kuru mod icin sorun degil; gercek modda hata verip cikar).")
            return
        if not self.anahtar:
            anahtar_hatasi(self.aranan)
        print(f"Anahtar: {self.anahtar_kaynak}")
        try:
            self.ilk = bakiye_oku(self.anahtar, self.taban)
            print(f"Bakiye (baslangic): kalan {self.ilk['kalan']} / {self.ilk['limit']} kredi  (plan: {self.ilk['tier']})")
        except ApiHata as h:
            print("HATA: bakiye okunamadi - " + api_hata_aciklama(h))
            if durdurucu_hata(h) or self.tavan is not None:
                print("Tavan korumasi bakiyesiz calisamaz; hicbir uretim yapilmadi.")
                sys.exit(CIKIS_AYAR)
            print("UYARI: bakiye farki gunluge yazilamayacak.")

    def harcanan(self):
        """Baslangictan beri harcama: bakiye farki ile tamamlanan tahminlerin buyugu (gecikmeye karsi)."""
        fark = None
        if self.son is not None and self.ilk is not None:
            fark = self.son["kullanilan"] - self.ilk["kullanilan"]
            if fark < 0:  # donem yenilendi
                fark = None
        return max(fark or 0, self.tamamlanan_tahmin), fark

    def on_denetim(self, toplam_tahmin):
        self.tahmin_toplam = toplam_tahmin
        if self.tavan is not None and toplam_tahmin > self.tavan:
            print(f"\nDUR: tahmini toplam {fmt(toplam_tahmin)} kredi, tavan {fmt(self.tavan)}. Hicbir uretim yapilmadi.")
            print("Cozum: --sec ile kalem secin, --deneme'yi azaltin ya da tavani yukseltin.")
            self.durum = "tavan: on denetimde durdu"
            raise TavanDur()
        if self.ilk is not None and toplam_tahmin > self.ilk["kalan"]:
            print(f"\nDUR: tahmini toplam {fmt(toplam_tahmin)} kredi, hesapta kalan {self.ilk['kalan']}. Hicbir uretim yapilmadi.")
            self.durum = "bakiye yetersiz: on denetimde durdu"
            raise TavanDur()

    def uretim_oncesi(self, ad, tahmin):
        if self.kuru:
            return
        try:
            self.son = bakiye_oku(self.anahtar, self.taban)
        except ApiHata as h:
            if self.tavan is not None:
                self.durum = "tavan: bakiye okunamadi"
                print(f"DUR: bakiye okunamadi ({api_hata_aciklama(h)}); tavan korumasi icin durduruldu.")
                raise TavanDur()
            print(f"UYARI: bakiye okunamadi ({h.durum}).")
            return
        h_top, _ = self.harcanan()
        if self.son["kalan"] < tahmin:
            self.durum = "bakiye yetersiz"
            print(f"DUR: {ad} icin {fmt(tahmin)} kredi gerekli, hesapta {self.son['kalan']} kaldi.")
            raise TavanDur()
        if self.tavan is not None and h_top + tahmin > self.tavan:
            self.durum = "tavanda durdu"
            print(f"DUR: {ad} uretilirse harcama {fmt(h_top)} + {fmt(tahmin)} > tavan {fmt(self.tavan)}.")
            raise TavanDur()

    def uretim_sonrasi(self, ad, tahmin):
        self.uretilen += 1
        self.tamamlanan_tahmin += tahmin
        if self.kuru:
            return
        onceki = self.son["kullanilan"] if self.son else None
        try:
            self.son = bakiye_oku(self.anahtar, self.taban)
        except ApiHata as h:
            if self.tavan is not None:
                self.durum = "tavan: bakiye okunamadi"
                print(f"DUR: uretimden sonra bakiye okunamadi ({h.durum}); tavan korumasi icin durduruldu.")
                raise TavanDur()
            return
        if onceki is not None:
            gercek = self.son["kullanilan"] - onceki
            print(f"    kredi: tahmini {fmt(tahmin)}, bakiye farki {gercek}")
            if gercek == 0 and tahmin > 0:
                self.notlar.append(f"{ad}: bakiye farki 0 (gecikme olabilir)")
        h_top, _ = self.harcanan()
        if self.tavan is not None and h_top > self.tavan:
            self.durum = "tavan asildi"
            print(f"DUR: harcama {fmt(h_top)} tavani ({fmt(self.tavan)}) asti.")
            raise TavanDur()

    def bitir(self):
        if self.kuru:
            print(f"\nKuru mod: hicbir API cagrisi yapilmadi, kredi harcanmadi. (Gercek modda gunluk: {self.gunluk})")
            return
        try:
            self.son = bakiye_oku(self.anahtar, self.taban)
        except ApiHata as h:
            self.notlar.append(f"son bakiye okunamadi ({h.durum})")
        once = self.ilk["kalan"] if self.ilk else ""
        sonra = self.son["kalan"] if self.son else ""
        harcanan = (once - sonra) if (self.ilk and self.son) else ""
        print(f"\nBakiye: once {once}, sonra {sonra}, harcanan {harcanan} kredi (tahmin {fmt(self.tahmin_toplam)}).")
        yeni = not self.gunluk.exists()
        try:
            self.gunluk.parent.mkdir(parents=True, exist_ok=True)
            with open(self.gunluk, "a", newline="", encoding="utf-8-sig" if yeni else "utf-8") as f:
                w = csv.writer(f)
                if yeni:
                    w.writerow(["tarih_saat", "komut", "uretilen", "tahmini_kredi", "bakiye_once",
                                "bakiye_sonra", "harcanan_kredi", "tavan", "durum", "not"])
                w.writerow([datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), self.komut, self.uretilen,
                            fmt(self.tahmin_toplam), once, sonra, harcanan,
                            "" if self.tavan is None else fmt(self.tavan), self.durum, "; ".join(self.notlar)])
            print(f"Gunluk: {self.gunluk}")
        except OSError as e:
            print(f"UYARI: gunluk yazilamadi: {e}")


# --------------------------------------------------------------------------- yardimcilar

def fmt(x):
    if x is None:
        return "-"
    return str(int(x)) if float(x).is_integer() else f"{x:.1f}"


def yol_coz(kok, goreli):
    p = Path(str(goreli).replace("\\", "/"))
    return p if p.is_absolute() else Path(kok) / p


def deneme_yolu(yol, n):
    yol = Path(yol)
    return yol.with_name(f"{yol.stem}_d{n}{yol.suffix or '.mp3'}")


def json_yukle(yol):
    try:
        return json.loads(Path(yol).read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        sys.exit(f"HATA: dosya yok: {yol}")
    except json.JSONDecodeError as e:
        sys.exit(f"HATA: JSON okunamadi ({yol}): {e}")


def liste_sec(veri, anahtar, yol):
    if isinstance(veri, list):
        return veri
    if isinstance(veri, dict) and isinstance(veri.get(anahtar), list):
        return veri[anahtar]
    mevcut = ", ".join(k for k, v in veri.items() if isinstance(v, list)) if isinstance(veri, dict) else "-"
    sys.exit(f"HATA: {yol} icinde '{anahtar}' listesi yok. Liste olan anahtarlar: {mevcut}. --anahtar ile secin.")


def secimle_suz(kalemler, sec, kimlik):
    if not sec:
        return kalemler
    parcalar = [s.strip().lower() for s in sec.split(",") if s.strip()]
    sonuc = [k for k in kalemler if any(p in kimlik(k).lower() for p in parcalar)]
    if not sonuc:
        sys.exit(f"HATA: --sec '{sec}' hicbir kalemle eslesmedi.")
    return sonuc


def ffprobe_bul(a):
    if a.ffprobe:
        return a.ffprobe if Path(a.ffprobe).exists() else None
    return shutil.which("ffprobe")


def sure_olc(dosya, ffprobe):
    """(ham_sure, kirpilmis_sure) - kirpilmis: bas/son sessizlik (-45 dB) cikarilmis, ffmpeg yoksa None."""
    ham = None
    try:
        r = subprocess.run([ffprobe, "-v", "error", "-show_entries", "format=duration",
                            "-of", "default=nw=1:nk=1", str(dosya)], capture_output=True, text=True, timeout=60)
        ham = float(r.stdout.strip())
    except Exception:
        return None, None
    ffmpeg = str(Path(ffprobe).with_name(Path(ffprobe).name.replace("ffprobe", "ffmpeg")))
    if not Path(ffmpeg).exists():
        ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return ham, None
    try:
        r = subprocess.run([ffmpeg, "-hide_banner", "-nostats", "-i", str(dosya), "-af",
                            "silencedetect=noise=-45dB:d=0.05", "-f", "null", "-"],
                           capture_output=True, text=True, timeout=60, encoding="utf-8", errors="replace")
        baslar = [float(x) for x in re.findall(r"silence_start:\s*(-?[\d.]+)", r.stderr)]
        biter = [float(x) for x in re.findall(r"silence_end:\s*([\d.]+)", r.stderr)]
        if not baslar:
            return ham, ham
        if len(biter) < len(baslar):          # son sessizlik dosya sonuna kadar suruyor
            biter.append(ham)
        bas = biter[0] if baslar[0] <= 0.01 else 0.0
        son = baslar[-1] if biter[-1] >= ham - 0.02 else ham
        if son <= bas:                         # tum dosya sessiz
            return ham, 0.0
        return ham, son - bas
    except Exception:
        return ham, None


def sure_raporu(kayitlar, oneri="Plan kurali: once --speed 1.1 ile yeni deneme, sonra CapCut'ta en cok %10 hizlandirma."):
    """kayitlar: (ad, dosya, hedef, tavan, ham, kirpilmis)"""
    if not kayitlar:
        return []
    print("\nSure denetimi (ffprobe; kirpilmis = bas/son sessizlik cikarilmis):")
    asanlar = []
    for ad, dosya, hedef, tavan, ham, kirp in kayitlar:
        if ham is None:
            print(f"  ?  {dosya.name}: olculemedi")
            continue
        olcu = kirp if kirp is not None else ham
        isaret = "ok"
        if tavan is not None and olcu > tavan + 0.02:
            isaret = "TAVANI ASIYOR"
        elif hedef is not None and olcu > hedef + 0.05:
            isaret = "hedefi asiyor"
        kirp_m = f", kirpilmis {kirp:.2f}" if kirp is not None else ""
        print(f"  {isaret:14s} {dosya.name}: ham {ham:.2f} sn{kirp_m}  (hedef {fmt(hedef)}, tavan {fmt(tavan)})")
        if isaret != "ok":
            asanlar.append((dosya.name, isaret))
    if asanlar:
        print(f"  -> {len(asanlar)} dosya sureyi asiyor. {oneri}")
    else:
        print("  -> hedef/tavan asan dosya yok.")
    return asanlar


# --------------------------------------------------------------------------- komut: bakiye

def komut_bakiye(a):
    o = Oturum(a, "bakiye")
    if a.kuru:
        o.baslat()
        print("Kuru mod: GET /v1/user/subscription cagrilacakti (kredi harcamaz).")
        return CIKIS_TAMAM
    if not o.anahtar:
        anahtar_hatasi(o.aranan)
    try:
        b = bakiye_oku(o.anahtar, o.taban)
    except ApiHata as h:
        print("HATA: " + api_hata_aciklama(h))
        return CIKIS_HATA
    yen = ""
    if b["yenilenme"]:
        yen = datetime.datetime.fromtimestamp(int(b["yenilenme"])).strftime("%Y-%m-%d %H:%M")
    print(f"Plan: {b['tier']}")
    print(f"Kullanilan: {b['kullanilan']} / {b['limit']} kredi")
    print(f"KALAN: {b['kalan']} kredi")
    if yen:
        print(f"Donem yenilenmesi: {yen}")
    if b["asim_izni"] not in (None, 0):
        print(f"Kullanima dayali asim izni: {b['asim_izni']} (0 = kapali)")
    return CIKIS_TAMAM


# --------------------------------------------------------------------------- komut: konus

def ses_eslemesi(a, kok):
    harita = {}
    sesler = Path(a.sesler) if a.sesler else Path(kok) / "ses" / "sesler.json"
    if sesler.is_file():
        try:
            d = json.loads(sesler.read_text(encoding="utf-8-sig"))
            harita.update({str(k).lower(): v for k, v in d.items() if isinstance(v, str)})
        except json.JSONDecodeError as e:
            sys.exit(f"HATA: {sesler} okunamadi: {e}")
    for s in a.ses or []:
        if "=" not in s:
            sys.exit(f"HATA: --ses 'konusan=voice_id' biciminde olmali: {s}")
        k, v = s.split("=", 1)
        harita[k.strip().lower()] = v.strip()
    return harita, sesler


def model_bilgisi(o, model_id, dil):
    """Gercek modda GET /v1/models: model var mi, dil destekli mi, kredi carpani, azami metin."""
    icerik, _ = istek("GET", "/v1/models", o.anahtar, o.taban)
    modeller = json.loads(icerik.decode("utf-8"))
    for m in modeller:
        if m.get("model_id") == model_id:
            diller = [l.get("language_id", "").lower() for l in (m.get("languages") or [])]
            oran = m.get("model_rates") or {}
            carpan = float(oran.get("character_cost_multiplier", 1.0)) * float(oran.get("cost_discount_multiplier", 1.0) or 1.0)
            return {"tts": m.get("can_do_text_to_speech", True), "diller": diller, "carpan": carpan,
                    "azami": m.get("maximum_text_length_per_request")}
    mevcut = ", ".join(m.get("model_id", "?") for m in modeller if m.get("can_do_text_to_speech"))
    raise ApiHata(0, f"model '{model_id}' hesapta yok. TTS modelleri: {mevcut}")


def komut_konus(a):
    if not a.json and not a.metin:
        sys.exit("HATA: --json <liste> ya da --metin \"...\" verin.")
    o = Oturum(a, "konus")
    harita, sesler_yolu = ses_eslemesi(a, o.kok)

    # kalemleri kur
    kalemler = []
    if a.json:
        liste = liste_sec(json_yukle(a.json), a.anahtar or "replikler", a.json)
        liste = secimle_suz(liste, a.sec, lambda k: str(k.get("dosya", "")) + " " + str(k.get("konusan", "")))
        for k in liste:
            if a.metin_turu == "etiketli":
                metin = k.get("gonderilecek_metin_etiketli") or k.get("metin_elevenlabs") or k.get("text")
            else:
                metin = k.get("metin_elevenlabs") or k.get("text")
            if not metin or not k.get("dosya"):
                sys.exit(f"HATA: replikte 'dosya' ya da metin eksik: {k}")
            konusan = str(k.get("konusan", "")).lower()
            kalemler.append({
                "ad": Path(str(k["dosya"]).replace("\\", "/")).stem,
                "dosya": yol_coz(o.kok, k["dosya"]),
                "metin": metin,
                "konusan": konusan,
                "voice_id": k.get("voice_id") or harita.get(konusan),
                "deneme": a.deneme or int(k.get("deneme_sayisi", 1)),
                "hedef": k.get("hedef_sure_sn"),
                "tavan": k.get("tavan_sure_sn"),
                "ayar": k.get("voice_settings") or {},
            })
    else:
        if not a.cikti:
            sys.exit("HATA: --metin ile --cikti <dosya.mp3> gerekli.")
        konusan = (a.konusan or "").lower()
        kalemler.append({
            "ad": Path(a.cikti).stem, "dosya": yol_coz(o.kok, a.cikti), "metin": a.metin,
            "konusan": konusan or "-", "voice_id": a.voice_id or harita.get(konusan),
            "deneme": a.deneme or 1, "hedef": a.hedef_sure, "tavan": a.tavan_sure, "ayar": {},
        })

    ayar = {}
    for ad_, deger in (("stability", a.stability), ("similarity_boost", a.similarity), ("style", a.style),
                       ("speed", a.speed), ("use_speaker_boost", a.speaker_boost)):
        if deger is not None:
            ayar[ad_] = deger

    o.baslat()
    carpan = a.kredi_carpan
    if not o.kuru:
        try:
            mb = model_bilgisi(o, a.model, a.dil)
        except ApiHata as h:
            print("HATA: model denetlenemedi - " + (h.mesaj if h.durum == 0 else api_hata_aciklama(h)))
            return CIKIS_AYAR
        if not mb["tts"]:
            print(f"HATA: {a.model} konusma (TTS) modeli degil.")
            return CIKIS_AYAR
        if mb["diller"] and a.dil.lower() not in mb["diller"]:
            print(f"HATA: {a.model} '{a.dil}' dilini listelemiyor. Diller: {', '.join(mb['diller'])}")
            return CIKIS_AYAR
        if carpan is None:
            carpan = mb["carpan"]
        print(f"Model {a.model}: dil '{a.dil}' destekli, kredi carpani {carpan:g}")
        uzun = [k["ad"] for k in kalemler if mb["azami"] and len(k["metin"]) > mb["azami"]]
        if uzun:
            print(f"HATA: azami metin ({mb['azami']}) asiliyor: {', '.join(uzun)}")
            return CIKIS_AYAR
    if carpan is None:
        carpan = 1.0

    # is listesi (mevcut denemeler atlanir)
    isler, atlanan, eksik_ses = [], [], set()
    for k in kalemler:
        if not k["voice_id"]:
            eksik_ses.add(k["konusan"])
        for n in range(1, k["deneme"] + 1):
            hedef = deneme_yolu(k["dosya"], n)
            if hedef.exists():
                atlanan.append(hedef)
                continue
            isler.append((k, n, hedef, len(k["metin"]) * carpan))
    toplam = sum(t for *_, t in isler)

    print(f"\nKONUS - model {a.model}, dil {a.dil}, metin {a.metin_turu if a.json else 'verilen'}, "
          f"bicim {a.bicim}, ses ayari {ayar or 'sesin varsayilani'}")
    print(f"{'#':>3} {'dosya':34s} {'konusan':11s} {'kar':>4} {'kredi':>6} {'hedef':>5} {'tavan':>5}  metin")
    for i, (k, n, hedef, t) in enumerate(isler, 1):
        print(f"{i:>3} {hedef.name:34s} {k['konusan'][:11]:11s} {len(k['metin']):>4} {fmt(t):>6} "
              f"{fmt(k['hedef']):>5} {fmt(k['tavan']):>5}  {k['metin']}")
    for y in atlanan:
        print(f"  VAR (atlanacak): {y}")
    print(f"Toplam: {len(isler)} uretim, {sum(len(k['metin']) for k, *_ in isler)} karakter, "
          f"TAHMINI {fmt(toplam)} kredi (1 kredi/karakter x carpan {carpan:g}).")
    if a.tavan is not None:
        print(f"Tavan {fmt(a.tavan)}: {'SIGAR' if toplam <= a.tavan else 'SIGMAZ - calistirilmaz'}")
    if eksik_ses:
        msg = f"voice_id yok: {', '.join(sorted(eksik_ses))} (--ses konusan=ID ya da {sesler_yolu})"
        if o.kuru:
            print("UYARI: " + msg)
        else:
            print("HATA: " + msg + ". Hicbir uretim yapilmadi.")
            return CIKIS_AYAR

    if o.kuru:
        o.tahmin_toplam = toplam
        o.bitir()
        return CIKIS_TAMAM

    ffprobe = ffprobe_bul(a)
    sureler, hata = [], 0
    try:
        o.on_denetim(toplam)
        for k, n, hedef, t in isler:
            print(f"\n[{hedef.name}] {k['metin']}")
            o.uretim_oncesi(hedef.name, t)
            govde = {"text": k["metin"], "model_id": a.model, "language_code": a.dil}
            vs = {**ayar, **k["ayar"]}
            if vs:
                govde["voice_settings"] = vs
            if a.seed is not None:
                govde["seed"] = a.seed + n - 1
            try:
                icerik, _ = istek("POST", f"/v1/text-to-speech/{urllib.parse.quote(k['voice_id'])}", o.anahtar,
                                  o.taban, sorgu={"output_format": a.bicim}, govde=govde)
            except ApiHata as h:
                print("    " + api_hata_aciklama(h))
                o.notlar.append(f"{hedef.name}: {h.durum}")
                hata += 1
                if durdurucu_hata(h):
                    o.durum = "api hatasi ile durdu"
                    break
                continue
            hedef.parent.mkdir(parents=True, exist_ok=True)
            hedef.write_bytes(icerik)
            print(f"    OK {hedef} ({len(icerik) // 1024} KB)")
            if ffprobe:
                ham, kirp = sure_olc(hedef, ffprobe)
                sureler.append((k["ad"], hedef, k["hedef"], k["tavan"], ham, kirp))
            o.uretim_sonrasi(hedef.name, t)
    except TavanDur:
        pass
    finally:
        if not ffprobe and o.uretilen:
            print("UYARI: ffprobe bulunamadi; sure denetimi yapilmadi (--ffprobe <yol>).")
        sure_raporu(sureler)
        if hata and o.durum == "tamam":
            o.durum = f"{hata} hata"
        o.bitir()
    return CIKIS_TAVAN if any(x in o.durum for x in ("dur", "tavan", "yetersiz")) else (CIKIS_HATA if hata else CIKIS_TAMAM)


# --------------------------------------------------------------------------- komut: efekt

def komut_efekt(a):
    o = Oturum(a, "efekt")
    liste = liste_sec(json_yukle(a.json), a.anahtar or "efektler", a.json)
    liste = secimle_suz(liste, a.sec, lambda k: str(k.get("name", "")))
    outdir = Path(a.outdir) if a.outdir else o.kok / "ses"
    isler, atlanan = [], []
    for k in liste:
        if not k.get("name") or not k.get("text"):
            sys.exit(f"HATA: efektte 'name' ya da 'text' eksik: {k}")
        hedef = yol_coz(o.kok, k["dosya"]) if k.get("dosya") and not a.outdir else outdir / f"{k['name']}.mp3"
        sure = k.get("duration")
        if sure is not None:
            sure = max(0.5, min(30.0, float(sure)))
        t = sure * a.kredi_sn if sure is not None else a.kredi_sabit
        if hedef.exists():
            atlanan.append(hedef)
            continue
        isler.append((k, hedef, sure, t))
    toplam = sum(t for *_, t in isler)

    o.baslat()
    print(f"\nEFEKT - model {a.model}, bicim {a.bicim}, {fmt(a.kredi_sn)} kredi/sn (sure yoksa {fmt(a.kredi_sabit)}/uretim)")
    print(f"{'#':>3} {'ad':32s} {'sure':>5} {'dongu':>5} {'infl':>5} {'kredi':>6}  dosya")
    for i, (k, hedef, sure, t) in enumerate(isler, 1):
        print(f"{i:>3} {k['name'][:32]:32s} {fmt(sure):>5} {'evet' if k.get('loop') else '':>5} "
              f"{k.get('influence', 0.3):>5} {fmt(t):>6}  {hedef}")
    for y in atlanan:
        print(f"  VAR (atlanacak): {y}")
    print(f"Toplam: {len(isler)} efekt, {fmt(sum(s or 0 for _, _, s, _ in isler))} sn, TAHMINI {fmt(toplam)} kredi.")
    if a.tavan is not None:
        print(f"Tavan {fmt(a.tavan)}: {'SIGAR' if toplam <= a.tavan else 'SIGMAZ - calistirilmaz'}")
    if o.kuru:
        o.tahmin_toplam = toplam
        o.bitir()
        return CIKIS_TAMAM

    ffprobe = ffprobe_bul(a)
    sureler, hata = [], 0
    try:
        o.on_denetim(toplam)
        for k, hedef, sure, t in isler:
            print(f"\n[{k['name']}]")
            o.uretim_oncesi(k["name"], t)
            govde = {"text": k["text"], "model_id": a.model, "loop": bool(k.get("loop", False)),
                     "prompt_influence": float(k.get("influence", 0.3))}
            if sure is not None:
                govde["duration_seconds"] = sure
            try:
                icerik, _ = istek("POST", "/v1/sound-generation", o.anahtar, o.taban,
                                  sorgu={"output_format": a.bicim}, govde=govde)
            except ApiHata as h:
                print("    " + api_hata_aciklama(h))
                o.notlar.append(f"{k['name']}: {h.durum}")
                hata += 1
                if durdurucu_hata(h):
                    o.durum = "api hatasi ile durdu"
                    break
                continue
            hedef.parent.mkdir(parents=True, exist_ok=True)
            hedef.write_bytes(icerik)
            print(f"    OK {hedef} ({len(icerik) // 1024} KB)")
            if ffprobe:
                ham, _ = sure_olc(hedef, ffprobe)
                # mp3 kodlayici dolgusu (~0.05 sn) icin hedefe 0.1 sn pay
                sureler.append((k["name"], hedef, None if sure is None else sure + 0.05, None, ham, None))
            o.uretim_sonrasi(k["name"], t)
    except TavanDur:
        pass
    finally:
        if not ffprobe and o.uretilen:
            print("UYARI: ffprobe bulunamadi; sure denetimi yapilmadi (--ffprobe <yol>).")
        sure_raporu(sureler, "Istenen sureden uzun: CapCut'ta kirpin ya da yeniden uretin.")
        if hata and o.durum == "tamam":
            o.durum = f"{hata} hata"
        o.bitir()
    return CIKIS_TAVAN if any(x in o.durum for x in ("dur", "tavan", "yetersiz")) else (CIKIS_HATA if hata else CIKIS_TAMAM)


# --------------------------------------------------------------------------- komut: ses-tasarla

def komut_ses_tasarla(a):
    o = Oturum(a, "ses-tasarla")
    kalemler = []
    if a.json:
        liste = liste_sec(json_yukle(a.json), a.anahtar or "ses_tasarlama", a.json)
        liste = secimle_suz(liste, a.sec, lambda k: str(k.get("aday", "")) + " " + str(k.get("karakter", "")))
        for k in liste:
            kalemler.append({"aday": k.get("aday") or k.get("karakter"), "karakter": k.get("karakter", ""),
                             "tarif": k.get("tarif_en") or k.get("tarif"), "ornek": k.get("ornek_tr") or k.get("ornek")})
    elif a.tarif and a.aday:
        kalemler.append({"aday": a.aday, "karakter": a.karakter or a.aday, "tarif": a.tarif, "ornek": a.ornek})
    else:
        sys.exit("HATA: --json <liste> ya da --tarif \"...\" --aday <ad> [--ornek \"...\"] verin.")

    klasor = Path(a.cikti_klasor) if a.cikti_klasor else o.kok / "ses" / "tasarim"
    isler, hatali, atlanan = [], [], []
    for k in kalemler:
        if not k["tarif"]:
            hatali.append(f"{k['aday']}: tarif yok")
            continue
        kayit = klasor / f"{k['aday']}_onizlemeler.json"
        if kayit.exists() and not a.yeniden:
            atlanan.append(kayit)
            continue
        if a.otomatik_metin:
            t = float(TASARIM_METIN_MAX)  # uretilecek metnin uzunlugu bilinmez; ust sinirla tahmin
        else:
            n = len(k["ornek"] or "")
            if not (TASARIM_METIN_MIN <= n <= TASARIM_METIN_MAX):
                hatali.append(f"{k['aday']}: ornek metin {n} karakter (API sarti {TASARIM_METIN_MIN}-{TASARIM_METIN_MAX})")
                continue
            t = float(n)
        isler.append((k, kayit, t))
    toplam = sum(t for *_, t in isler)

    o.baslat()
    print(f"\nSES-TASARLA - model {a.model}, guidance {fmt(a.guidance) if a.guidance is not None else 'API varsayilani'}, "
          f"loudness {fmt(a.loudness) if a.loudness is not None else 'API varsayilani'}, cikti {klasor}")
    for i, (k, kayit, t) in enumerate(isler, 1):
        ornek = "(otomatik metin)" if a.otomatik_metin else f"{len(k['ornek'])} kar"
        print(f"{i:>3} {k['aday']:16s} {ornek:>16s} {fmt(t):>6} kredi  -> {k['aday']}_o1..3.mp3")
        print(f"      tarif: {k['tarif'][:110]}{'...' if len(k['tarif']) > 110 else ''}")
    for y in atlanan:
        print(f"  VAR (atlanacak, --yeniden ile tekrar): {y}")
    for h in hatali:
        print(f"  HATA: {h}")
    print(f"Toplam: {len(isler)} tasarim (her biri 3 onizleme), TAHMINI {fmt(toplam)} kredi; kaydetmek (ses-kaydet) kredi harcamaz.")
    if a.tavan is not None:
        print(f"Tavan {fmt(a.tavan)}: {'SIGAR' if toplam <= a.tavan else 'SIGMAZ - calistirilmaz'}")
    if o.kuru:
        o.tahmin_toplam = toplam
        o.bitir()
        return CIKIS_HATA if hatali else CIKIS_TAMAM
    if hatali:
        print("Hatali kalem var; hicbir uretim yapilmadi.")
        return CIKIS_AYAR

    hata = 0
    try:
        o.on_denetim(toplam)
        for k, kayit, t in isler:
            print(f"\n[{k['aday']}]")
            o.uretim_oncesi(k["aday"], t)
            govde = {"voice_description": k["tarif"], "model_id": a.model}
            if a.otomatik_metin:
                govde["auto_generate_text"] = True
            else:
                govde["text"] = k["ornek"]
            for ad_, deger in (("guidance_scale", a.guidance), ("loudness", a.loudness),
                               ("seed", a.seed), ("quality", a.kalite)):
                if deger is not None:
                    govde[ad_] = deger
            if a.gelistir:
                govde["should_enhance"] = True
            try:
                icerik, _ = istek("POST", "/v1/text-to-voice/design", o.anahtar, o.taban,
                                  sorgu={"output_format": a.bicim}, govde=govde, zaman_asimi=300)
            except ApiHata as h:
                print("    " + api_hata_aciklama(h))
                o.notlar.append(f"{k['aday']}: {h.durum}")
                hata += 1
                if durdurucu_hata(h):
                    o.durum = "api hatasi ile durdu"
                    break
                continue
            d = json.loads(icerik.decode("utf-8"))
            klasor.mkdir(parents=True, exist_ok=True)
            onizlemeler = []
            for i, p in enumerate(d.get("previews", []), 1):
                uzanti = ".mp3" if "mpeg" in (p.get("media_type") or "audio/mpeg") else "." + (p.get("media_type", "audio/bin").split("/")[-1])
                dosya = klasor / f"{k['aday']}_o{i}{uzanti}"
                dosya.write_bytes(base64.b64decode(p.get("audio_base_64", "")))
                onizlemeler.append({"secim": i, "generated_voice_id": p.get("generated_voice_id"),
                                    "dosya": str(dosya), "sure_sn": p.get("duration_secs"), "dil": p.get("language")})
                print(f"    {i}) {dosya.name}  {p.get('duration_secs')} sn  dil={p.get('language')}  generated_voice_id={p.get('generated_voice_id')}")
            kayit.write_text(json.dumps({"aday": k["aday"], "karakter": k["karakter"], "tarif": k["tarif"],
                                         "ornek_metin": d.get("text"), "model": a.model, "govde_ayarlari":
                                         {x: govde[x] for x in govde if x not in ("voice_description", "text")},
                                         "onizlemeler": onizlemeler,
                                         "tarih": datetime.datetime.now().isoformat(timespec="seconds")},
                                        ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"    Kayit: {kayit}  (dinleyip: ses-kaydet --onizleme-json \"{kayit}\" --secim N --karakter {k['karakter'].lower() or k['aday']})")
            o.uretim_sonrasi(k["aday"], t)
    except TavanDur:
        pass
    finally:
        if hata and o.durum == "tamam":
            o.durum = f"{hata} hata"
        o.bitir()
    return CIKIS_TAVAN if any(x in o.durum for x in ("dur", "tavan", "yetersiz")) else (CIKIS_HATA if hata else CIKIS_TAMAM)


# --------------------------------------------------------------------------- komut: ses-kaydet

def komut_ses_kaydet(a):
    o = Oturum(a, "ses-kaydet")
    tarif, oynanan, gid, ad = a.tarif, [], a.generated_voice_id, a.ad
    if a.onizleme_json:
        d = json_yukle(a.onizleme_json)
        onz = d.get("onizlemeler", [])
        if not a.secim:
            sys.exit("HATA: --onizleme-json ile --secim N (1-%d) gerekli." % len(onz))
        secilen = [p for p in onz if p.get("secim") == a.secim]
        if not secilen:
            sys.exit(f"HATA: secim {a.secim} yok (mevcut: {[p.get('secim') for p in onz]}).")
        gid = secilen[0]["generated_voice_id"]
        oynanan = [p["generated_voice_id"] for p in onz if p.get("secim") != a.secim and p.get("generated_voice_id")]
        tarif = tarif or d.get("tarif")
        ad = ad or f"{d.get('aday', 'ses')}_o{a.secim}"
    if not gid or not tarif or not ad:
        sys.exit("HATA: --onizleme-json + --secim ya da --generated-voice-id + --tarif + --ad verin.")
    karakter = (a.karakter or "").lower()
    sesler = Path(a.sesler) if a.sesler else o.kok / "ses" / "sesler.json"

    o.baslat()
    print(f"\nSES-KAYDET - ad '{ad}', generated_voice_id {gid}, karakter '{karakter or '-'}'")
    print(f"  tarif: {tarif[:110]}{'...' if len(tarif) > 110 else ''}")
    print(f"  voice_id yazilacak: {sesler if karakter else '(yalniz ekrana; --karakter ile sesler.json)'}")
    print("  Tahmini kredi: 0 (belgeye gore kaydetmek kredi harcamaz; bir ses yuvasi kullanir).")
    if o.kuru:
        o.bitir()
        return CIKIS_TAMAM
    try:
        o.on_denetim(0)
        o.uretim_oncesi(ad, 0)
        govde = {"voice_name": ad, "voice_description": tarif, "generated_voice_id": gid}
        if oynanan:
            govde["played_not_selected_voice_ids"] = oynanan
        if karakter:
            govde["labels"] = {"karakter": karakter}
        try:
            icerik, _ = istek("POST", "/v1/text-to-voice", o.anahtar, o.taban, govde=govde)
        except ApiHata as h:
            print("HATA: " + api_hata_aciklama(h))
            o.durum = f"hata {h.durum}"
            return CIKIS_HATA
        vid = json.loads(icerik.decode("utf-8")).get("voice_id")
        print(f"\nvoice_id: {vid}")
        if karakter and vid:
            harita = json.loads(sesler.read_text(encoding="utf-8-sig")) if sesler.is_file() else {}
            if harita.get(karakter) and harita[karakter] != vid:
                print(f"  (onceki {karakter} = {harita[karakter]} degistirildi)")
            harita[karakter] = vid
            sesler.parent.mkdir(parents=True, exist_ok=True)
            sesler.write_text(json.dumps(harita, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"  {sesler} -> {karakter}")
        o.uretim_sonrasi(ad, 0)
    except TavanDur:
        pass
    finally:
        o.bitir()
    return CIKIS_TAMAM if o.durum == "tamam" else CIKIS_HATA


# --------------------------------------------------------------------------- arguman

def main():
    ortak = argparse.ArgumentParser(add_help=False)
    ortak.add_argument("--kuru", action="store_true", help="API cagrisi yapmadan plan ve tahmini kredi")
    ortak.add_argument("--tavan", type=float, help="bu calistirmada harcanabilecek azami kredi")
    ortak.add_argument("--env", help=".env dosyasi yolu")
    ortak.add_argument("--kok", help="proje koku (.env aramasi ve goreli yollar)")
    ortak.add_argument("--gunluk", help="harcama gunlugu CSV (varsayilan <kok>/ses/harcama_gunlugu.csv)")
    ortak.add_argument("--api-taban", default=API_TABAN, help="API sunucusu (bolgesel sunucu icin)")
    ortak.add_argument("--ffprobe", help="ffprobe yolu (varsayilan PATH)")
    ortak.add_argument("--bicim", default=BICIM, help="output_format (varsayilan mp3_44100_128)")

    ap = argparse.ArgumentParser(description="ElevenLabs konusma/tasarim/efekt/bakiye araci",
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    alt = ap.add_subparsers(dest="komut", required=True)

    alt.add_parser("bakiye", parents=[ortak], help="kalan krediyi yazdir")

    p = alt.add_parser("konus", parents=[ortak], help="konusma (TTS) uret")
    p.add_argument("--json", help="ses listesi JSON (nesne ise --anahtar listesi, varsayilan 'replikler')")
    p.add_argument("--anahtar", help="JSON icindeki liste anahtari")
    p.add_argument("--sec", help="virgullu alt dizgi listesi; yalniz eslesen replikler")
    p.add_argument("--metin", help="tek replik metni")
    p.add_argument("--cikti", help="tek replik dosyasi (deneme eki _dN otomatik)")
    p.add_argument("--konusan", help="tek replikte sesler.json'daki karakter adi")
    p.add_argument("--voice-id", help="tek replikte dogrudan voice_id")
    p.add_argument("--hedef-sure", type=float, help="tek replik hedef sure (sn)")
    p.add_argument("--tavan-sure", type=float, help="tek replik tavan sure (sn)")
    p.add_argument("--ses", action="append", help="konusan=voice_id (tekrarlanabilir)")
    p.add_argument("--sesler", help="konusan->voice_id JSON (varsayilan <kok>/ses/sesler.json)")
    p.add_argument("--metin-turu", choices=["etiketli", "etiketsiz"], default="etiketli")
    p.add_argument("--deneme", type=int, help="replik basina deneme sayisi (varsayilan JSON deneme_sayisi ya da 1)")
    p.add_argument("--model", default=TTS_MODEL)
    p.add_argument("--dil", default="tr", help="language_code (ISO 639-1)")
    p.add_argument("--stability", type=float)
    p.add_argument("--similarity", type=float, help="similarity_boost")
    p.add_argument("--style", type=float)
    p.add_argument("--speed", type=float)
    p.add_argument("--speaker-boost", action=argparse.BooleanOptionalAction, default=None)
    p.add_argument("--seed", type=int, help="deneme N icin seed+N-1 gonderilir")
    p.add_argument("--kredi-carpan", type=float, help="tahmin carpani (gercek modda verilmezse /v1/models'tan)")

    p = alt.add_parser("efekt", parents=[ortak], help="efektleri toplu uret")
    p.add_argument("--json", required=True)
    p.add_argument("--anahtar", help="JSON icindeki liste anahtari (varsayilan 'efektler')")
    p.add_argument("--sec")
    p.add_argument("--outdir", help="verilirse <outdir>/<name>.mp3; verilmezse kalemdeki 'dosya' ya da <kok>/ses/<name>.mp3")
    p.add_argument("--model", default=EFEKT_MODEL)
    p.add_argument("--kredi-sn", type=float, default=EFEKT_KREDI_SN)
    p.add_argument("--kredi-sabit", type=float, default=EFEKT_KREDI_SABIT)

    p = alt.add_parser("ses-tasarla", parents=[ortak], help="Voice Design onizlemeleri uret")
    p.add_argument("--json", help="liste JSON (varsayilan anahtar 'ses_tasarlama': aday, tarif_en, ornek_tr)")
    p.add_argument("--anahtar")
    p.add_argument("--sec")
    p.add_argument("--tarif", help="tek tarif (voice_description)")
    p.add_argument("--ornek", help="onizleme metni (100-1000 karakter)")
    p.add_argument("--aday", help="tek tarifte dosya adi oneki")
    p.add_argument("--karakter")
    p.add_argument("--otomatik-metin", action="store_true", help="auto_generate_text (ornek metin yerine)")
    p.add_argument("--model", default=TASARIM_MODEL, choices=["eleven_ttv_v3", "eleven_multilingual_ttv_v2"])
    p.add_argument("--guidance", type=float, help="guidance_scale (API varsayilani 5)")
    p.add_argument("--loudness", type=float, help="-1..1 (API varsayilani 0.5)")
    p.add_argument("--kalite", type=float, help="quality")
    p.add_argument("--seed", type=int)
    p.add_argument("--gelistir", action="store_true", help="should_enhance")
    p.add_argument("--cikti-klasor", help="varsayilan <kok>/ses/tasarim")
    p.add_argument("--yeniden", action="store_true", help="onizleme kaydi varsa da yeniden uret")

    p = alt.add_parser("ses-kaydet", parents=[ortak], help="onizlemeyi kalici sese cevir")
    p.add_argument("--onizleme-json", help="ses-tasarla'nin yazdigi <aday>_onizlemeler.json")
    p.add_argument("--secim", type=int, help="1-3")
    p.add_argument("--generated-voice-id")
    p.add_argument("--tarif")
    p.add_argument("--ad", help="voice_name")
    p.add_argument("--karakter", help="sesler.json'a yazilacak karakter adi (or. volta)")
    p.add_argument("--sesler")

    a = ap.parse_args()
    if not a.kok:
        j = getattr(a, "json", None) or getattr(a, "onizleme_json", None)
        jp = Path(j).resolve() if j else None
        if jp and jp.parent.name.lower() == "ses":
            a.kok = str(jp.parent.parent)
        elif jp and jp.parent.name.lower() == "tasarim" and jp.parent.parent.name.lower() == "ses":
            a.kok = str(jp.parent.parent.parent)
        else:
            a.kok = os.getcwd()
    if a.tavan is not None and a.tavan < 0:
        sys.exit("HATA: --tavan negatif olamaz.")
    print(f"Proje koku: {a.kok}{'   [KURU MOD]' if a.kuru else ''}")

    komutlar = {"bakiye": komut_bakiye, "konus": komut_konus, "efekt": komut_efekt,
                "ses-tasarla": komut_ses_tasarla, "ses-kaydet": komut_ses_kaydet}
    sys.exit(komutlar[a.komut](a))


if __name__ == "__main__":
    main()
