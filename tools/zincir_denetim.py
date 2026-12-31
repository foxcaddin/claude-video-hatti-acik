"""Neden-sonuc zinciri denetimi (yalniz standart kutuphane; 'kurgu' komutu icin ffprobe).

Neden var: uc film ayni turden hatayla reddedildi (yaprak bir anda farenin ustunde, kirildiktan sonra
butun gorunen baston, sonuca baglanmayan final). Bu kurallar metin olarak duruyordu ve her seferinde
bir modelin gozune kaliyordu. Burada cekim listesi bir "durum defteri" olarak yazilir, betik denetler.

Komutlar:
  python zincir_denetim.py senaryo <cekimler.json> [--html zincir.html]
      Kredi harcanmadan ONCE. Her degisikligin nedeni ekranda gorunuyor mu, kesmelerde durum tutuyor mu,
      film degismis bir duruma baglaniyor mu. --html: kullaniciya gosterilecek gorsel zincir.
  python zincir_denetim.py kurgu <timeline.json> <cekimler.json>
      Kurgudan SONRA. Hikayeyi tasiyan an kirpilmis mi, tasiyici cekim filmde mi, olay sesi olay karesinde mi.
  python zincir_denetim.py ornek > cekimler.json      (bos kalip)

Cikis kodu: 0 = hata yok (uyari olabilir), 1 = hata var (devam etme), 2 = dosya/bicim sorunu.

cekimler.json alanlari (alan adlari ASCII; degerler Turkce olabilir):
  film, hedef_sure_sn
  varliklar: {"kirpi": {"tur": "karakter", "boy": 1.0}, "yaprak": {"tur": "nesne", "boy": 0.8}}
      boy = birbirine oran (bible'daki sayi). Kare denetiminde bu oran olculur.
  kozmetik: ["isik", "duygu", "hava"]   yalniz bunlar degisirse film "sonuca baglanmamis" sayilir
  geri_donmez: ["kirik", "yanmis", ...] bu degerden sonra ozellik bir daha degisemez
  yol: "kukla"   butun film ayni yolla yapiliyorsa bir kez;  veo_neden: {"K1": "iki karakter sariliyor"}
  cekimler: sirali liste, her biri:
      id, sure (sn)
      baglac: "kurulum" | "tetik" | "bu_yuzden" | "ama" | "devam"      ("ve sonra" yoktur)
      neden: ["S03"]         bu_yuzden/ama icin zorunlu: hangi ONCEKI cekim yuzunden
      gorunen: ["kirpi", "fare", "yaprak"]   kadrajda olanlar
      eylem: {"yapan": "kirpi", "ne": "yapragi fareye dogru egiyor", "etki": ["yaprak"]}
      bas / son: {"yaprak": {"yer": "kirpinin sirtinda"}}   cekim basindaki / sonundaki durum
          serbest ozellik adlari: yer, kimde, durum, taraf (ic/dis), poz ... Ayni seyi hep ayni sozle yaz.
      gecis: "kesme" (varsayilan) | "cozulme" | "kararma";  atlama: "yagmur dindi" (atlamanin nedeni)
      atlama_degisen: ["fare.durum"]   atlama sirasinda degismesine izin verilen ozellikler; yazilmayan her
          degisim hatadir (cozulme, beliren nesneyi mazur gostermez)
      an: carpma | tepki | yeni | ugras | yol | manzara | bekleme | yakinlik   (cekimin izleyiciye verdigi sey; ilgi denetimi)
      klip: "K1", yol: kadraj | kamera | kare-kukla | kukla | blender | veo   (veosuz-canlandirma tablosundan)
      tasiyici: true         hikayeyi tasiyan an: kirpilamaz, sese birakilamaz, filmde bulunmak zorunda
      saat: "1 18:30"        filmin kacinci gunu ve saati; hic geri gitmez (geri donus sahnesi: "saat_geri": "neden")
      mekan: "Adana Gari"    cekimin gectigi yer; 45 sn'den uzun film tek yerde gecmesin. Yer defterinde
          (mekan_defteri.py) varsa onceki filmin gorseli yazilir: ayni yer iki filmde iki ayri bina olmasin
  kapi: {"cekim": "S18", "nesne": "saat", "soru": "Bu gaga kimin?", "cevap": "siradaki film"}   ZORUNLU
      Film izleyicinin aklinda TEK soruyla biter (son 2-3 sn). cekim: son iki cekimden biri; nesne: o cekimde
      kadraja giren ya da degisen sey; soru: izleyicinin soracagi soru; cevap: nerede yanitlanacak. Bitmis filmde
      kapi_olc.py ile olculur. Bilerek sorusuz bitiyorsa: "kapi": "yok: tek filmlik is, devami yok"
      2026-12-23: 73 hikayenin yalniz biri soruyla bitiyordu; izleyenin siradaki filme gecmesi icin neden yoktu.
      Eski film dosyalarinda --eski ver: soru ve mekan eksigi hata yerine uyari olur.
"""
import argparse
import html
import json
import subprocess
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(errors="replace")
except Exception:
    pass

BAGLACLAR = ("kurulum", "tetik", "bu_yuzden", "ama", "devam")
KOZMETIK = ["isik", "duygu", "hava"]
GERI_DONMEZ = ["kirik", "yanmis", "kul", "yenmis", "erimis", "yirtik"]
_TR = str.maketrans("çğıöşüÇĞİÖŞÜâîû", "cgiosuCGIOSUaiu")


def norm(x):
    return " ".join(str(x).translate(_TR).casefold().replace("_", " ").split())


class Rapor:
    def __init__(self):
        self.hata, self.uyari = [], []

    def h(self, cekim, kod, mesaj):
        self.hata.append((cekim, kod, mesaj))

    def u(self, cekim, kod, mesaj):
        self.uyari.append((cekim, kod, mesaj))

    def yaz(self):
        for ad, liste in (("HATA", self.hata), ("UYARI", self.uyari)):
            for cekim, kod, mesaj in liste:
                print(f"{ad:5s} {cekim or '-':6s} [{kod}] {mesaj}")
        print(f"\n{len(self.hata)} hata, {len(self.uyari)} uyari.")


def yukle(yol):
    try:
        return json.loads(Path(yol).read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        print(f"HATA: dosya yok: {yol}")
        sys.exit(2)
    except json.JSONDecodeError as e:
        print(f"HATA: JSON okunamadi ({yol}): {e}")
        sys.exit(2)


# ---------------------------------------------------------------- senaryo
def kapi_denetle(d, cekimler, r, eski=False):
    """Film acik bir soruyla bitiyor mu? Alan bossa hata: kural yazili kalinca kimse uygulamamisti."""
    k, son = d.get("kapi"), cekimler[-2:]
    yaz = r.u if eski else r.h
    if not k:
        return yaz(None, "soru", "'kapi' yazilmamis: film izleyicinin aklinda hangi tek soruyla bitiyor? Ornek: \"kapi\": "
                                 '{"cekim": "%s", "nesne": "...", "soru": "Bu gaga kimin?", "cevap": "siradaki film"}. '
                                 'Bilerek sorusuzsa "yok: nedeni"' % son[-1]["id"])
    if isinstance(k, str):
        if norm(k).startswith("yok:") and len(k.split(":", 1)[1].split()) >= 3:
            return r.u(None, "soru", f"film bilerek sorusuz bitiyor ({k.split(':', 1)[1].strip()})")
        return yaz(None, "soru", "sorusuz bitis icin nedenini en az uc sozcukle yaz: \"kapi\": \"yok: tek filmlik is, devami yok\"")
    if not isinstance(k, dict):
        return yaz(None, "soru", "'kapi' sozluk olmali: cekim, nesne, soru, cevap")
    c = next((c for c in cekimler if str(c.get("id")) == str(k.get("cekim"))), None)
    if c is None:
        yaz(None, "soru", f"kapi.cekim '{k.get('cekim')}' cekim listesinde yok")
    elif c not in son:
        yaz(c["id"], "soru", "soru son iki cekimden birinde sorulmali; ortada sorulan soru filmin kendi olayi olur")
    n = norm(k.get("nesne") or "")
    if n not in {norm(v) for v in (d.get("varliklar") or {})}:
        yaz(None, "soru", f"kapi.nesne '{k.get('nesne')}' varliklarda yok: soruyu doguran sey ekranda gorunen bir sey olmali")
    elif c is not None and n not in {norm(g) for g in (c.get("gorunen") or [])}:
        yaz(c["id"], "soru", f"kapi.nesne '{k.get('nesne')}' bu cekimin 'gorunen' listesinde yok")
    s = str(k.get("soru") or "").strip()
    if not s.endswith("?") or len(s.split()) < 3:
        yaz(None, "soru", f"kapi.soru gercek bir soru olmali (en az uc sozcuk, sonu ?): '{s}'")
    if not str(k.get("cevap") or "").strip():
        r.u(None, "soru", "kapi.cevap bos: soru hangi filmde yanitlanacak? Yanitlanmayan soru izleyeni kusturur")


def yer_denetle(d, cekimler, r):
    """2026-12-23: ayni gunu anlatan iki filmde iki ayri Buyuk Saat cikti; istemi yazan onceki filmin gorseline bakmamisti."""
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import mekan_defteri
        for m in mekan_defteri.uyari([c["mekan"] for c in cekimler if str(c.get("mekan") or "").strip()], str(d.get("film") or "")):
            r.u(None, "yer", m)
    except Exception as e:                 # yer defteri yoksa zincir denetimi yine calisir
        r.u(None, "yer", f"yer defteri okunamadi ({type(e).__name__}: {e})")


def senaryo_denetle(d, eski=False):
    """(rapor, degisimler, ilk_durum, son_durum). degisimler: zincir tablosu icin."""
    r = Rapor()
    varlik = {norm(k): v for k, v in (d.get("varliklar") or {}).items()}
    cekimler = d.get("cekimler") or []
    if not varlik:
        r.h(None, "bicim", "'varliklar' bos: karakterleri ve hikaye nesnelerini boy oraniyla yaz")
    if not cekimler:
        r.h(None, "bicim", "'cekimler' bos")
        return r, [], {}, {}, 0.0
    for ad, v in varlik.items():
        if v.get("tur") not in ("karakter", "nesne"):
            r.h(None, "bicim", f"varlik '{ad}': tur 'karakter' ya da 'nesne' olmali")
        if not isinstance(v.get("boy"), (int, float)):
            r.h(None, "boy", f"varlik '{ad}': 'boy' sayi olarak yazilmali (boy orani olculemez)")
    kozmetik = {norm(x) for x in d.get("kozmetik", KOZMETIK)}
    donmez = {norm(x) for x in d.get("geri_donmez", GERI_DONMEZ)}
    idler = [str(c.get("id", "")) for c in cekimler]
    if len(set(idler)) != len(idler) or "" in idler:
        r.h(None, "bicim", "her cekimin benzersiz bir 'id'si olmali")
    sira = {i: n for n, i in enumerate(idler)}

    durum, ilk, kilit, degisimler = {}, {}, {}, []   # durum[(varlik, ozellik)] = (deger, cekim)
    tetik_goruldu, tasiyici_var, toplam = False, False, 0.0

    def durumlar(c, alan):
        for v, oz in (c.get(alan) or {}).items():
            if norm(v) not in varlik:
                r.h(c["id"], "bicim", f"'{alan}' icinde tanimsiz varlik: {v}")
                continue
            for o, deger in (oz or {}).items():
                yield norm(v), norm(o), deger

    for n, c in enumerate(cekimler):
        cid = str(c.get("id", f"#{n + 1}"))
        c["id"] = cid
        sure = c.get("sure")
        if not isinstance(sure, (int, float)) or sure <= 0:
            r.h(cid, "sure", "'sure' (sn) sayi olmali")
        else:
            toplam += sure
            if c.get("kadraj"):
                if not 1.5 <= sure <= 8:
                    r.u(cid, "sure", f"{sure:g} sn: tek kadraj 1,5-8 sn surer")
            elif not 3 <= sure <= 15:
                r.u(cid, "sure", f"{sure:g} sn: video modelleri 3-15 sn uretir (Seedance 4-12 tam sayi)")
        gorunen = {norm(x) for x in c.get("gorunen") or []}
        for g in gorunen - set(varlik):
            r.h(cid, "bicim", f"'gorunen' icinde tanimsiz varlik: {g}")
        if not gorunen:
            r.h(cid, "bicim", "'gorunen' bos: kadrajda kim/ne var?")
        tasiyici_var |= bool(c.get("tasiyici"))

        # --- baglac zinciri
        b = norm(c.get("baglac", "")).replace(" ", "_")
        if b not in BAGLACLAR:
            r.h(cid, "baglac", f"baglac '{c.get('baglac')}' gecersiz. 've sonra' ile baglanan vurus hikaye degildir: "
                               f"{', '.join(BAGLACLAR)} kullan")
        elif n == 0 and b not in ("kurulum", "tetik"):
            r.h(cid, "baglac", "ilk cekim 'kurulum' ya da 'tetik' olmali")
        elif b == "kurulum" and tetik_goruldu:
            r.h(cid, "baglac", "tetikten sonra 'kurulum' olmaz: her vurus 'bu_yuzden' ya da 'ama' ile baglanir")
        elif b == "tetik":
            if tetik_goruldu:
                r.h(cid, "baglac", "ikinci 'tetik': hikayede tek tetikleyici olay olur")
            tetik_goruldu = True
        elif b in ("bu_yuzden", "ama"):
            if not tetik_goruldu:
                r.h(cid, "baglac", f"'{b}' tetikten once gelemez")
            neden = [str(x) for x in c.get("neden") or []]
            if not neden:
                r.h(cid, "neden", f"'{b}' icin 'neden' bos: hangi onceki cekim yuzunden? (bos kalan bu-yuzden = kopuk zincir)")
            for x in neden:
                if x not in sira:
                    r.h(cid, "neden", f"neden '{x}' diye bir cekim yok")
                elif sira[x] >= n:
                    r.h(cid, "neden", f"neden '{x}' bu cekimden once degil: sonuc nedenden once gosterilemez")

        # --- kesmede sureklilik: cekim basi, bilinen son durumla ayni mi
        atlama = norm(c.get("gecis", "kesme")) in ("cozulme", "kararma") and bool(str(c.get("atlama", "")).strip())
        if norm(c.get("gecis", "kesme")) in ("cozulme", "kararma") and not atlama:
            r.h(cid, "gecis", "cozulme/kararma yalniz zaman-mekan atlamasinda kullanilir: 'atlama' alanina nedenini yaz")
        for v, o, deger in durumlar(c, "bas"):
            onceki = durum.get((v, o))
            if onceki and norm(onceki[0]) != norm(deger):
                mesaj = (f"{v}.{o}: {onceki[1]} sonunda '{onceki[0]}' idi, burada '{deger}' ile basliyor. "
                         f"Cocuk sorar: bu nasil oldu? Degisimi gosteren cekim yok")
                izinli = {norm(x) for x in c.get("atlama_degisen") or []}
                if atlama and o in kozmetik:
                    pass
                elif atlama and f"{v}.{o}" in izinli:
                    r.u(cid, "kesme", f"{v}.{o}: '{onceki[0]}' -> '{deger}' zaman atlamasina baglandi "
                                      f"({c.get('atlama')}); atlamanin nedeni karede gorunmeli")
                else:
                    r.h(cid, "kesme", mesaj)
            if (v, o) in kilit and norm(deger) != norm(kilit[(v, o)]):
                r.h(cid, "geri_donmez", f"{v}.{o} '{kilit[(v, o)]}' olmustu; '{deger}' olamaz")
            durum[(v, o)] = (deger, cid)
            ilk.setdefault((v, o), deger)
            if v not in gorunen:
                r.u(cid, "gorunen", f"{v} icin durum yazilmis ama 'gorunen' listesinde yok")

        # --- cekim ici degisim: yapan -> eylem -> sonuc
        e = c.get("eylem") or {}
        yapan, etki = norm(e.get("yapan", "")), {norm(x) for x in e.get("etki") or []}
        if e and not str(e.get("ne", "")).strip():
            r.h(cid, "eylem", "eylem.ne bos")
        if e and yapan and yapan not in gorunen:
            r.h(cid, "eylem", f"yapan '{e.get('yapan')}' kadrajda degil: eylemi yapan gorunmeli")
        ne = norm(e.get("ne", ""))
        if any(k in f" {ne} " for k in (" sonra ", " ardindan ", " ve sonra ")) or ne.count(",") >= 2:
            r.u(cid, "tek_eylem", "eylem birden cok adim iceriyor gibi: model yalniz ilkini yapar, cekimi bol")
        # giydirme/ortme: alanin o an ne giydigi defterde yazili olmali (Ar-Ge 2a/2: yagmurluklu cocuga ceket ortuluyordu)
        GIYSI = ("ceket", "mont", "palto", "hirka", "yelek", "pelerin", "battaniye", "atki")
        if any(k in ne for k in GIYSI) and \
                any(k in ne for k in ("orter", "ortuyor", "ortup", "giydir", "omzuna", "sarar")):
            for v in sorted(etki - {yapan}):
                if not any(k in v for k in GIYSI) and not any(vv == v and o in ("kiyafet", "giysi") for vv, o in durum):
                    r.u(cid, "kiyafet", f"{v} uzerine giysi geliyor ama o an ne giydigi yazmiyor: '{v}.kiyafet' ekle, celisiyorsa eylemi degistir")
        # saklama/gizleme: kadrajda uyanik duran tanik sonradan habersiz gorunemez (Sarman & Karabas 5: kirik kap saklanirken kopek bakiyordu)
        if any(k in ne for k in ("sakla", "gizle")):
            for v in sorted(gorunen - etki - {yapan}):
                hal = " ".join(norm(x[0]) for (vv, _), x in durum.items() if vv == v)
                if varlik.get(v, {}).get("tur") == "karakter" and not any(k in hal for k in ("uyu", "baygin", "arkasi don", "gozu kapali")):
                    r.u(cid, "tanik", f"{v} saklamayi goruyor: sonradan habersiz davranamaz. Uyut, arkasini dondur ya da kadrajdan cikar")
        degisti = False
        for v, o, deger in durumlar(c, "son"):
            onceki = durum.get((v, o))
            ilk.setdefault((v, o), deger)
            if onceki is None or norm(onceki[0]) == norm(deger):
                durum[(v, o)] = (deger, cid)
                continue
            degisti = True
            if (v, o) in kilit:
                r.h(cid, "geri_donmez", f"{v}.{o} '{kilit[(v, o)]}' olmustu; '{deger}' olamaz")
            sorun = None
            if not e:
                sorun = "eylem yazilmamis: sonuc var, yapan ve eylem yok"
            elif v not in gorunen:
                sorun = f"{v} kadrajda degil: degisim gorunmuyor"
            elif v != yapan and v not in etki:
                sorun = f"eylem.etki icinde {v} yok: bu degisikligi hangi eylem yapti?"
            if o == "kimde" and not sorun:
                for kisi in (norm(onceki[0]), norm(deger)):
                    if kisi in varlik and kisi not in gorunen:
                        sorun = f"nesne el degistiriyor ama {kisi} kadrajda degil: veren ve alan birlikte gorunmeli"
            if sorun:
                r.h(cid, "neden_sonuc", f"{v}.{o}: '{onceki[0]}' -> '{deger}' ama {sorun}")
            degisimler.append(dict(cekim=cid, varlik=v, ozellik=o, once=onceki[0], sonra=deger,
                                   yapan=e.get("yapan", "?"), eylem=e.get("ne", "?"), tamam=not sorun))
            if norm(deger) in donmez:
                kilit[(v, o)] = deger
            durum[(v, o)] = (deger, cid)
        if tetik_goruldu and b in ("bu_yuzden", "ama") and not e:
            r.u(cid, "eylem", "eylem yok: bu vurus neyi degistiriyor?")
        if c.get("tasiyici") and not degisti:
            r.h(cid, "tasiyici", "tasiyici cekim hicbir durumu degistirmiyor: hikayeyi tasiyan an burada gorunmuyor")

    # --- film geneli
    if not tetik_goruldu:
        r.h(None, "baglac", "'tetik' cekimi yok: hikayeyi baslatan olay hangisi?")
    if not tasiyici_var:
        r.h(None, "tasiyici", "hicbir cekim 'tasiyici' degil: hikayeyi tasiyan ani isaretle (kirpilmasin diye)")
    hedef = d.get("hedef_sure_sn")
    if isinstance(hedef, (int, float)) and hedef > 0 and abs(toplam - hedef) > 0.1 * hedef:
        r.h(None, "sure", f"cekim sureleri toplami {toplam:g} sn, hedef {hedef:g} sn (%10'dan fazla sapma)")
    if any(c.get("kadraj") for c in cekimler):
        kadraj_denetle(cekimler, toplam, r)
        ilgi_denetle(cekimler, r)
    veo_denetle(d, cekimler, r)
    zaman_mekan_denetle(cekimler, toplam, r, eski)
    kapi_denetle(d, cekimler, r, eski)
    yer_denetle(d, cekimler, r)
    kalici = [(k, ilk[k], v[0]) for k, v in durum.items() if norm(ilk[k]) != norm(v[0])]
    anlamli = [x for x in kalici if x[0][1] not in kozmetik]
    if not anlamli:
        ek = " (yalniz isik/duygu degisiyor)" if kalici else ""
        r.h(None, "sonuc", "film sonuca baglanmiyor: acilistaki durum ile kapanistaki durum ayni" + ek +
            ". Son cekim, acilisin degismis yeni durumu olmali")
    # ayni seyin iki farkli yazimi
    sozluk = {}
    for (v, o), (deger, _) in list(durum.items()):
        sozluk.setdefault((v, o), set())
    for c in cekimler:
        for alan in ("bas", "son"):
            for v, oz in (c.get(alan) or {}).items():
                for o, deger in (oz or {}).items():
                    sozluk.setdefault((norm(v), norm(o)), set()).add(norm(deger))
    for (v, o), degerler in sozluk.items():
        dl = sorted(degerler)
        for i, a in enumerate(dl):
            for b2 in dl[i + 1:]:
                if a in b2 or b2 in a:
                    r.u(None, "sozluk", f"{v}.{o}: '{a}' ile '{b2}' ayni sey mi? Ayni durumu hep ayni sozle yaz")
    return r, degisimler, {k: v for k, v in ilk.items()}, {k: v[0] for k, v in durum.items()}, toplam


def zaman_mekan_denetle(cekimler, toplam, r, eski=False):
    """Sarman & Karabas 6 (2026-12-22): 23. sn alacakaranlik, 25. sn yeniden gun batimiydi; Gemini buldu, biz kacirdik.
    Ayni film icin kullanici: "hep ayni yerde geciyor"."""
    onceki, eksik = None, []
    for c in cekimler:
        try:
            g, s = str(c["saat"]).split()
            t = int(g) * 1440 + int(s.split(":")[0]) * 60 + int(s.split(":")[1])
        except (KeyError, ValueError, IndexError):
            eksik.append(c["id"])
            continue
        if onceki and t < onceki[0] and not str(c.get("saat_geri", "")).strip():
            r.h(c["id"], "zaman", f"saat geri gidiyor: {onceki[1]} '{onceki[2]}' idi, burada '{c['saat']}'. "
                                  "Isigi zaman sirasina koy (bilerek geri donusse 'saat_geri' alanina nedenini yaz)")
        onceki = (t, c["id"], c["saat"])
    if eksik:
        r.u(None, "zaman", f"'saat' yazilmayan cekim: {', '.join(eksik[:6])}{' ...' if len(eksik) > 6 else ''}. "
                           'Ornek "1 18:30": gun batimi ile gece karissa kimse fark etmiyor')
    yer = {norm(c.get("mekan")) for c in cekimler if str(c.get("mekan") or "").strip()}
    if not yer:
        # yer yazilmazsa yer defteri hic calismaz; "bu yer onceki filmde vardi" uyarisi sessizce kaybolur
        (r.u if eski else r.h)(None, "mekan", "'mekan' yazilmamis: her cekime gectigi yeri yaz (or. \"Seyhan rihtimi\")")
    elif len(yer) == 1 and toplam > 45:
        r.u(None, "mekan", f"butun film tek yerde ({next(iter(yer))}): kullanici 'hep ayni yerde geciyor' dedi, en az 2 yer")


CEKICI, DURGUN = ("carpma", "tepki", "yeni"), ("ugras", "yol", "manzara", "bekleme", "yakinlik")


def ilgi_denetle(cekimler, r):
    """Izleyici nerede sikilir: 32 sozsuz filmde tekrar izlenen anlarin %56'si carpma/dusme/kovalama, yuz tepkisi ya da yeni bir seydi,
    atlanan anlarin %25'i; atlananlarin ucte biri bir isle uzun ugrasmaydi (YouTube 'en cok tekrar izlenen' egrileri, 2026-12-24)."""
    A = [norm(c.get("an")) if c.get("an") else "" for c in cekimler]
    if not any(A):
        return r.u(None, "ilgi", "cekimlere 'an' yaz: " + " | ".join(CEKICI + DURGUN) + " (izleyicinin sikilacagi yer boyle bulunur)")
    t = son = 0.0
    for i, (c, a) in enumerate(zip(cekimler, A)):
        sn = c["sure"] if isinstance(c.get("sure"), (int, float)) else 0
        if a not in CEKICI + DURGUN:
            r.u(c["id"], "ilgi", "'an' eksik ya da taninmiyor: " + " | ".join(CEKICI + DURGUN))
        if a in CEKICI:
            if t - son > 8.4:   # iyi filmlerde hizli an gecmeyen en uzun aranin ortancasi
                r.u(c["id"], "ilgi", f"{son:g}-{t:g}. sn arasi carpma, tepki ya da yeni bir sey yok ({t - son:.0f} sn): kisalt ya da araya bir tepki koy")
            son = t + sn
        if a == "ugras" and sn > 4:
            r.u(c["id"], "ilgi", f"{sn:g} sn ugras: en cok atlanan an turu, 4 sn'nin altina indir ya da ikiye bolup araya tepki koy")
        t += sn
    if t - son > 8.4:
        r.u(None, "ilgi", f"{son:g}-{t:g}. sn arasi (son) carpma, tepki ya da yeni bir sey yok")
    ilk = next((sum(x["sure"] for x in cekimler[:i] if isinstance(x.get("sure"), (int, float))) for i, a in enumerate(A) if a in CEKICI), None)
    if ilk is None or ilk >= 3:
        r.u(None, "ilgi", "ilk 3 sn'de carpma, tepki ya da yeni bir sey baslamiyor: izleyicinin en cok gectigi yer burasi")


def kadraj_denetle(cekimler, toplam, r):
    """Izlenme kurallari: kanca, gorunen kadraj sayisi, ayni kadrajin uzamasi, klip siniri, surprizin yeri."""
    sn = [c["sure"] if isinstance(c.get("sure"), (int, float)) else 0 for c in cekimler]
    kd = [str(c.get("kadraj") or "").upper()[:1] for c in cekimler]
    for c, k in zip(cekimler, kd):
        if k not in ("G", "O", "Y", "D"):
            r.u(c["id"], "kadraj", "kadraj yaz: G genis, O orta, Y yakin, D nesne ayrintisi")
    if kd[0] == "G" or sn[0] > 5:
        r.u(cekimler[0]["id"], "kanca", "ilk goruntu genis ya da 5 sn'den uzun: olayin icinden, yakin ya da orta kadrajla basla")
    if toplam and len(cekimler) / toplam * 60 < 12:
        r.u(None, "kadraj", f"{len(cekimler)} gorunen kadraj, {toplam:g} sn: 60 sn'de en az 12 olsun")
    for a, b, x, y in zip(cekimler, cekimler[1:], kd, kd[1:]):
        if x and x == y and a.get("klip") and a.get("klip") == b.get("klip"):
            r.u(b["id"], "kadraj", f"{a['id']} ile ayni klip, ayni kadraj ({x}): izleyici kesme gormez, olcegi degistir")
    klip = {}
    for c, s in zip(cekimler, sn):
        if c.get("klip"):
            klip[c["klip"]] = klip.get(c["klip"], 0) + s
    for k, s in klip.items():
        if s > 8:
            r.u(None, "klip", f"{k}: icinden {s:g} sn kullaniliyor, klip en cok 8 sn")
    t, yer = 0, None
    for c, s in zip(cekimler, sn):
        if c.get("surpriz"):
            yer = t / toplam if toplam else 0
        t += s
    if yer is None:
        r.u(None, "surpriz", "hicbir kadraj '\"surpriz\": true' degil: seyircinin beklemedigi donus nerede?")
    elif not 0.5 <= yer <= 0.88:
        r.u(None, "surpriz", f"surpriz filmin %{yer * 100:.0f}'inde; %60-80 arasi en iyisi")


def veo_denetle(d, cekimler, r):
    """Veo son care: yolu ya da nedeni yazilmayan klip icin kredisiz yol aranmamis sayilir (uyari, durdurmaz)."""
    neden = d.get("veo_neden") if isinstance(d.get("veo_neden"), dict) else {}
    yolsuz, nedensiz = [], []
    for c in cekimler:
        k, y = str(c.get("klip") or ""), norm(c.get("yol") or d.get("yol") or "")
        if k and not y and k not in yolsuz:
            yolsuz.append(k)
        if k and y == "veo" and k not in nedensiz and not str(neden.get(k) or "").strip():
            nedensiz.append(k)
    if yolsuz:
        r.u(None, "veo", f"yolu yazilmayan klip: {', '.join(yolsuz)}. veosuz-canlandirma tablosundan 'yol' sec "
                         "(butun film ayni yolsa en uste bir kez yaz)")
    if nedensiz:
        r.u(None, "veo", f"Veo secilmis, nedeni yok: {', '.join(nedensiz)}. Neden kredisiz olmuyor? 'veo_neden'e yaz")


def html_yaz(d, r, degisimler, ilk, son, toplam, yol):
    e = html.escape
    hatali = {}
    for cekim, kod, mesaj in r.hata:
        hatali.setdefault(cekim, []).append(mesaj)
    uyarili = {}
    for cekim, kod, mesaj in r.uyari:
        uyarili.setdefault(cekim, []).append(mesaj)
    etiket = {"kurulum": "kurulum", "tetik": "bir gün…", "bu_yuzden": "bu yüzden", "ama": "ama", "devam": "devam"}
    kart = []
    for c in d.get("cekimler", []):
        cid = c["id"]
        b = norm(c.get("baglac", "")).replace(" ", "_")
        neden = ", ".join(str(x) for x in c.get("neden") or [])
        ey = c.get("eylem") or {}
        deg = [x for x in degisimler if x["cekim"] == cid]
        sinif = "kart hata" if cid in hatali else "kart"
        kart.append(f'<div class="ok {e(b)}"><span>{e(etiket.get(b, "?? " + str(c.get("baglac"))))}'
                    f'{(" ← " + e(neden)) if neden else ""}</span></div>')
        kart.append(f'<div class="{sinif}"><div class="bas"><b>{e(cid)}</b> <i>{e(str(c.get("sure", "?")))} sn</i>'
                    f'{" <em>hikayeyi taşıyan an</em>" if c.get("tasiyici") else ""}'
                    f'<small>{e(", ".join(c.get("gorunen") or []))}</small></div>')
        if ey:
            kart.append(f'<div class="eylem"><b>{e(str(ey.get("yapan", "?")))}</b> → {e(str(ey.get("ne", "")))}</div>')
        for x in deg:
            kart.append(f'<div class="deg{"" if x["tamam"] else " kopuk"}">{e(x["varlik"])}.{e(x["ozellik"])}: '
                        f'{e(str(x["once"]))} <b>→</b> {e(str(x["sonra"]))}</div>')
        for m in hatali.get(cid, []):
            kart.append(f'<div class="h">✖ {e(m)}</div>')
        for m in uyarili.get(cid, []):
            kart.append(f'<div class="u">! {e(m)}</div>')
        kart.append("</div>")
    genel = "".join(f'<div class="h">✖ {e(m)}</div>' for m in hatali.get(None, [])) + \
            "".join(f'<div class="u">! {e(m)}</div>' for m in uyarili.get(None, []))
    fark = "".join(f"<tr><td>{e(v)}.{e(o)}</td><td>{e(str(ilk[(v, o)]))}</td><td>{e(str(son[(v, o)]))}</td></tr>"
                   for (v, o) in son if norm(ilk[(v, o)]) != norm(son[(v, o)]))
    durum_ad = "ZİNCİR SAĞLAM" if not r.hata else f"{len(r.hata)} KOPUKLUK"
    sayfa = f"""<!DOCTYPE html><html lang="tr"><meta charset="utf-8"><title>Neden-sonuç zinciri</title><style>
body{{font:15px/1.45 system-ui,Segoe UI,Arial,sans-serif;background:#f6f4ef;color:#222;max-width:860px;margin:24px auto;padding:0 16px}}
h1{{font-size:22px;margin:0 0 4px}} .ozet{{padding:10px 14px;border-radius:8px;color:#fff;font-weight:600;background:{'#2e7d4f' if not r.hata else '#b3261e'}}}
.kart{{background:#fff;border:2px solid #cfc9bb;border-radius:10px;padding:10px 14px}} .kart.hata{{border-color:#b3261e;background:#fff5f4}}
.bas i{{color:#666;margin-left:6px}} .bas em{{background:#f2c94c;border-radius:4px;padding:1px 6px;font-style:normal;font-size:12px;margin-left:6px}}
.bas small{{float:right;color:#777}} .eylem{{margin:6px 0 2px}} .deg{{color:#1b5e20;font-size:14px}} .deg.kopuk{{color:#b3261e;font-weight:600}}
.h{{color:#b3261e;font-size:14px;margin-top:4px}} .u{{color:#8a5a00;font-size:14px;margin-top:4px}}
.ok{{text-align:center;color:#555;font-size:13px;margin:2px 0}} .ok span{{display:inline-block;padding:8px 10px 2px;border-left:3px solid #999}}
.ok.bu_yuzden span{{border-color:#2e7d4f;color:#2e7d4f;font-weight:600}} .ok.ama span{{border-color:#c77700;color:#c77700;font-weight:600}}
table{{border-collapse:collapse;width:100%;background:#fff}} td,th{{border:1px solid #cfc9bb;padding:5px 8px;text-align:left;font-size:14px}}
</style><h1>{e(str(d.get("film", "Film")))} — neden-sonuç zinciri</h1>
<p>{len(d.get("cekimler", []))} çekim · {toplam:g} sn (hedef {e(str(d.get("hedef_sure_sn", "?")))}) · yeşil ok = bu yüzden, turuncu = ama</p>
<div class="ozet">{durum_ad} · {len(r.uyari)} uyarı</div>{genel}
<h3>Açılıştan kapanışa ne değişti?</h3>
<table><tr><th>Ne</th><th>Açılışta</th><th>Kapanışta</th></tr>{fark or '<tr><td colspan=3>Hiçbir şey değişmiyor</td></tr>'}</table>
<h3>Çekimler</h3>{''.join(kart)}</html>"""
    Path(yol).write_text(sayfa, encoding="utf-8")


# ---------------------------------------------------------------- kurgu
def _sure(dosya):
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                              "default=nw=1:nk=1", str(dosya)], capture_output=True, text=True)
        return float(out.stdout.strip())
    except (ValueError, OSError):
        return None


def kurgu_denetle(tl, d, taban):
    r = Rapor()
    cekimler = d.get("cekimler") or []
    idler = [str(c["id"]) for c in cekimler]
    harita = {norm(i): i for i in idler}
    tasiyici = {str(c["id"]) for c in cekimler if c.get("tasiyici")}
    t, aralik, sirada = 0.0, {}, []
    for i, v in enumerate(tl.get("video", []), 1):
        ad = Path(str(v["file"]).replace("\\", "/")).stem
        cid = harita.get(norm(v.get("cekim", ""))) if v.get("cekim") else None
        if cid is None:   # dosya adindan: s04, s04_v2, s04x ...
            aday = [x for x in idler if norm(ad).startswith(norm(x))]
            cid = max(aday, key=len) if aday else None
        ts = float(v.get("trim_start", 0))
        dur = v.get("duration")
        if dur is None:
            p = Path(str(v["file"]).replace("\\", "/"))
            tam = _sure(p if p.is_absolute() else taban / p)
            if tam is None:
                r.h(cid, "dosya", f"video {i} ({ad}): sure yazilmamis ve dosyadan okunamadi")
                continue
            dur = tam - ts
        dur = float(dur)
        if cid is None:
            r.u(None, "esleme", f"video {i} ({ad}) hicbir cekimle eslesmedi: timeline'a \"cekim\": \"S..\" yaz")
        else:
            sirada.append(cid)
            olay = v.get("olay_sn")
            if olay is None:
                if cid in tasiyici and cid not in aralik:
                    r.u(cid, "olay", f"tasiyici cekim ({ad}) icin 'olay_sn' yok: olayin klipteki saniyesini olc ve yaz")
            elif not ts <= float(olay) <= ts + dur:
                mesaj = (f"{ad}: olay klibin {float(olay):g}. saniyesinde ama kullanilan bolum {ts:g}-{ts + dur:g}: "
                         f"olay KIRPILMIS")
                (r.h if cid in tasiyici else r.u)(cid, "kirpma", mesaj + (
                    ". Hikayeyi tasiyan an kirpilamaz: klibi yeniden uret ya da ani ayri yakin planla goster"
                    if cid in tasiyici else ""))
            else:
                aralik.setdefault(cid, []).append((t, t + dur, t + float(olay) - ts))
            if olay is None:
                aralik.setdefault(cid, []).append((t, t + dur, None))
        t += dur
    toplam = t
    for cid in sorted(tasiyici - set(sirada), key=idler.index):
        r.h(cid, "tasiyici", "hikayeyi tasiyan cekim filmde YOK: bu film teslim edilmez")
    if sirada and idler and sirada[-1] != idler[-1]:
        r.h(idler[-1], "sonuc", f"film {sirada[-1]} ile bitiyor; senaryonun son cekimi ({idler[-1]}, degismis yeni durum) yok")
    gorulen = []
    for cid in sirada:
        if cid not in gorulen:
            gorulen.append(cid)
    if [x for x in idler if x in gorulen] != gorulen:
        r.u(None, "sira", f"cekim sirasi senaryodan farkli: {' '.join(gorulen)}. Sonuc nedenden once gelmesin")
    for i, a in enumerate(tl.get("audio", []), 1):
        if not a.get("cekim"):
            continue
        cid = harita.get(norm(a["cekim"]))
        ad = Path(str(a["file"]).replace("\\", "/")).name
        bas = float(a.get("start", 0))
        if cid is None or cid not in aralik:
            r.h(cid, "ses", f"ses {i} ({ad}) '{a['cekim']}' cekimine bagli ama o cekim filmde yok: "
                            f"goruntude olmayan olayi ses tek basina anlatamaz")
            continue
        if not any(b0 - 0.5 <= bas <= b1 for b0, b1, _ in aralik[cid]):
            r.h(cid, "ses", f"ses {i} ({ad}) {bas:g}. saniyede; {cid} filmde "
                            f"{', '.join(f'{b0:.2f}-{b1:.2f}' for b0, b1, _ in aralik[cid])} arasinda")
            continue
        olaylar = [o for _, _, o in aralik[cid] if o is not None]
        if a.get("olay") and olaylar and min(abs(bas - o) for o in olaylar) > 0.25:
            r.u(cid, "ses", f"ses {i} ({ad}) {bas:.2f} sn; olay filmde {olaylar[0]:.2f} sn: "
                            f"sesi cekim listesindeki saniyeye degil olayin karesine koy")
    print(f"Film {toplam:.2f} sn, {len(tl.get('video', []))} klip; eslesen cekimler: {' '.join(gorulen) or '-'}")
    return r


ORNEK = {
    "film": "Film adi", "hedef_sure_sn": 30,
    "varliklar": {"kirpi": {"tur": "karakter", "boy": 1.0}, "fare": {"tur": "karakter", "boy": 0.5},
                  "yaprak": {"tur": "nesne", "boy": 0.8}},
    "kozmetik": KOZMETIK, "geri_donmez": GERI_DONMEZ,
    "cekimler": [
        {"id": "S01", "sure": 3.5, "kadraj": "Y", "klip": "K1", "an": "yeni", "surpriz": False, "baglac": "kurulum", "mekan": "Seyhan rihtimi", "saat": "1 08:00", "gorunen": ["kirpi", "yaprak"],
         "eylem": {"yapan": "kirpi", "ne": "yapragi basinin ustunde tutarak yurur"},
         "bas": {"yaprak": {"kimde": "kirpi"}, "kirpi": {"yaninda": "kimse yok"}},
         "son": {"yaprak": {"kimde": "kirpi"}}},
    ],
    "kapi": {"cekim": "S01", "nesne": "yaprak", "soru": "Bu yaprak nereye gidiyor?", "cevap": "siradaki film"},
}


def main():
    ap = argparse.ArgumentParser(description="Neden-sonuc zinciri denetimi", epilog=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    alt = ap.add_subparsers(dest="komut", required=True)
    p = alt.add_parser("senaryo"); p.add_argument("cekimler"); p.add_argument("--html"); p.add_argument("--eski", action="store_true", help="2026-12-23 oncesi film: acik soru ve mekan eksigi hata degil uyari")
    p = alt.add_parser("kurgu"); p.add_argument("timeline"); p.add_argument("cekimler")
    alt.add_parser("ornek")
    a = ap.parse_args()
    if a.komut == "ornek":
        print(json.dumps(ORNEK, ensure_ascii=False, indent=2))
        return 0
    d = yukle(a.cekimler)
    if a.komut == "senaryo":
        r, deg, ilk, son, toplam = senaryo_denetle(d, a.eski)
        if a.html:
            html_yaz(d, r, deg, ilk, son, toplam, a.html)
            print(f"Gorsel zincir: {a.html}")
    else:
        for c in d.get("cekimler") or []:
            c["id"] = str(c.get("id", ""))
        r = kurgu_denetle(yukle(a.timeline), d, Path(a.timeline).resolve().parent)
    r.yaz()
    return 1 if r.hata else 0


if __name__ == "__main__":
    sys.exit(main())
