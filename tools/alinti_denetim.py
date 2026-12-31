"""Alıntı denetimi: bir yazıdaki tırnak içi alıntılar kaynakta birebir geçiyor mu?

  python -I alinti_denetim.py <kaynak.txt> <yazi.md> [<yazi2.md> ...]

- Kaynak ve alıntı aynı biçimde sadeleşir: Türkçe küçük harf, noktalama yok, tek boşluk.
  "Klavye de" / "Klavyede" gibi boşluk farkı için boşluksuz hâli de aranır.
- "(...)" ya da "..." ile bölünmüş alıntının her parçası ayrı aranır.
- Üç kelimeden kısa tırnaklar (vurgu: "küçük kardeş", "zan") atlanır.
- Kaynakta olmayanlar listelenir. Yazarın kendi önerdiği cümleler de ("Abi hafta içi ..." gibi)
  listeye düşer: onları elle ayır, kalanları düzelt. Sebep: 23.12.2026 günlük yorumunda bir söz
  tırnak içinde yanlış aktarıldı, bir alıntıdan da bir kelime düşmüştü.
Çıkış kodu: listede satır varsa 1.
"""
import pathlib
import re
import sys


def sade(s):
    s = s.replace("İ", "i").replace("I", "ı").lower()
    s = re.sub(r"[^\w%]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


kaynak = sade(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
kaynak_bosluksuz = kaynak.replace(" ", "")
eksik = 0
for yol in sys.argv[2:]:
    metin = pathlib.Path(yol).read_text(encoding="utf-8")
    for m in re.finditer(r'"([^"\n]+)"', metin):
        for parca in re.split(r"\(\.\.\.\)|\.\.\.", m.group(1)):
            sp = sade(parca)
            if len(sp.split()) < 3:
                continue
            if sp in kaynak or sp.replace(" ", "") in kaynak_bosluksuz:
                continue
            eksik += 1
            satir = metin.count("\n", 0, m.start()) + 1
            print(f'KAYNAKTA YOK  {pathlib.Path(yol).name}:{satir}  "{parca.strip()}"')
print("alıntı denetimi:", "hepsi kaynakta" if not eksik else f"{eksik} alıntı kaynakta yok (öneri cümlelerini elle ayır)")
sys.exit(1 if eksik else 0)
