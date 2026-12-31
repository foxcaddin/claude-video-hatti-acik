# -*- coding: utf-8 -*-
"""Yayin metni kapisi: YAYIN.md ya da YouTube aciklamasinda yapistirilmamasi gereken seyleri arar.

  python yayin_denetim.py YAYIN.md [baska.md ...] [--ozet]

Neden var: 2026-12-23'te yayindaki bir YouTube aciklamasinda "(confirm with user)" ic notu ve bir baskasinda
bos "[link]" bulundu; ikisi de Claude'un hazirladigi metinden kopyalanmisti. Karakter adlari da iki turlu
yazilmisti (Morgan/Margon, Handi/Hendi).

KALDI  ic not, bos yer tutucu, yanlis karakter adi (cikis kodu 1)
UYARI  "cocuklar icin / for kids / bedtime" sozleri: kitle ayari "cocuklara ozel degil" ise metinle celisir
"""
import argparse
import re
import sys

NOT = re.compile(r"confirm with|kullan[ıi]c[ıi]ya sor|\bTODO\b|\bTBD\b|\bXXX\b|lorem ipsum|"
                 r"\[(?:link|ba[ğg]lant[ıi]|url|ad|isim|name|tarih|date)\](?!\()", re.I)
AD = {"Margon": "Morgan", "Hendi": "Handi", "Vitan": "Vitam"}
COCUK = re.compile(r"çocuklar için|çocuk (?:hikayesi|hikâyesi|filmi|masal[ıi])|for kids|kids? cartoon|for children|"
                   r"children'?s|bedtime|uyku öncesi", re.I)
# Kitle ayarini anlatan satirlar yayin metni degildir
AYAR = re.compile(r"kitle|audience|made for kids|yap[ıi]lmad[ıi]|çocuklara özel", re.I)


def bak(yol):
    kaldi, uyari = [], []
    with open(yol, encoding="utf-8-sig", errors="replace") as f:
        for n, s in enumerate(f, 1):
            m = NOT.search(s)
            if m:
                kaldi.append(f"{n}. satir: ic not ya da bos yer tutucu: {m.group(0)}")
            for yanlis, dogru in AD.items():
                if re.search(rf"\b{yanlis}\b", s):
                    kaldi.append(f"{n}. satir: ad yanlis: {yanlis} -> {dogru}")
            if not AYAR.search(s):
                m = COCUK.search(s)
                if m:
                    uyari.append(f"{n}. satir: '{m.group(0)}' (kitle 'cocuklara ozel degil' ise cikar)")
    return kaldi, uyari


def main():
    p = argparse.ArgumentParser(description="Yayin metni kapisi")
    p.add_argument("dosya", nargs="+")
    p.add_argument("--ozet", action="store_true", help="yalniz sayilar ve KALDI satirlari")
    a = p.parse_args()
    say = {"GECTI": 0, "UYARI": 0, "KALDI": 0}
    for y in a.dosya:
        kaldi, uyari = bak(y)
        durum = "KALDI" if kaldi else "UYARI" if uyari else "GECTI"
        say[durum] += 1
        if a.ozet and durum != "KALDI":
            continue
        print(f"{durum}  {y}")
        for x in kaldi:
            print("   KALDI ", x)
        for x in ([] if a.ozet else uyari):
            print("   UYARI ", x)
    if len(a.dosya) > 1:
        print("toplam:", ", ".join(f"{k} {v}" for k, v in say.items()))
    sys.exit(1 if say["KALDI"] else 0)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
