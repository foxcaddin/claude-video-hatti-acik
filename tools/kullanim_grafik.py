"""Kullanım raporu grafiği (yerel, Claude kullanımı ve kredi harcamaz).

Kullanım:  python kullanim_grafik.py veri.json cikti.png

veri.json:
{
  "baslik": "Zidane Reels - kullanım",
  "ajanlar": [["Senarist", "Opus", 165290], ["Kareler (Flow)", "Sonnet", 307857], ...],
  "krediler": [["ElevenLabs", "Seslendirme", 2040], ["ElevenLabs", "Müzik", 1800], ["Flow", "Klip", 30]],
  "not": "isteğe bağlı alt not"
}
"""
import json
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

MODEL_RENK = {"Opus": "#3B5BDB", "Sonnet": "#F08C00", "Haiku": "#2F9E44", "Fable": "#AE3EC9"}
SERVIS_RENK = ["#C2255C", "#1971C2", "#2B8A3E", "#E8590C", "#5F3DC4"]


def nokta(n):
    return f"{n:,.0f}".replace(",", ".")


def main():
    v = json.load(open(sys.argv[1], encoding="utf-8"))
    ajan = sorted(v.get("ajanlar", []), key=lambda r: r[2])
    kredi = v.get("krediler", [])
    plt.rcParams.update({"font.family": "Segoe UI", "font.size": 11})
    yuk = max(4.5, 0.38 * len(ajan) + 1.5) + (0.45 * len(kredi) + 1.8 if kredi else 0)
    oranlar = [max(3, 0.38 * len(ajan) + 1)] + ([0.45 * len(kredi) + 1] if kredi else [])
    fig, axs = plt.subplots(len(oranlar), 1, figsize=(10, yuk), gridspec_kw={"height_ratios": oranlar})
    axs = axs if hasattr(axs, "__len__") else [axs]
    fig.suptitle(v.get("baslik", "Kullanım"), fontsize=16, fontweight="bold", x=0.02, ha="left")

    ax = axs[0]
    top = sum(r[2] for r in ajan) or 1
    ad = [f"{r[0]}  ({r[1]})" for r in ajan]
    ax.barh(ad, [r[2] for r in ajan], color=[MODEL_RENK.get(r[1], "#868E96") for r in ajan])
    for i, r in enumerate(ajan):
        ax.text(r[2], i, f"  {nokta(r[2])}  (%{100 * r[2] / top:.0f})", va="center", fontsize=10)
    ax.set_title(f"Claude ajanları: token (toplam {nokta(top)})", loc="left", fontsize=12)
    ax.set_xlim(0, max(r[2] for r in ajan) * 1.35 if ajan else 1)
    ax.xaxis.set_visible(False)
    for s in ("top", "right", "bottom"):
        ax.spines[s].set_visible(False)

    if kredi:
        ax = axs[1]
        servisler = list(dict.fromkeys(r[0] for r in kredi))
        renk = {s: SERVIS_RENK[i % len(SERVIS_RENK)] for i, s in enumerate(servisler)}
        ad = [f"{r[0]}: {r[1]}" for r in kredi]
        ax.barh(ad[::-1], [r[2] for r in kredi][::-1], color=[renk[r[0]] for r in kredi][::-1])
        for i, r in enumerate(kredi[::-1]):
            ax.text(r[2], i, f"  {nokta(r[2])} kredi", va="center", fontsize=10)
        ozet = "  ·  ".join(f"{s} {nokta(sum(r[2] for r in kredi if r[0] == s))}" for s in servisler)
        ax.set_title(f"Servis kredileri  ({ozet})", loc="left", fontsize=12)
        ax.set_xlim(0, max(r[2] for r in kredi) * 1.35)
        ax.xaxis.set_visible(False)
        for s in ("top", "right", "bottom"):
            ax.spines[s].set_visible(False)

    if v.get("not"):
        fig.text(0.02, 0.005, v["not"], fontsize=9, color="#495057")
    fig.tight_layout(rect=(0, 0.02, 1, 0.96))
    fig.savefig(sys.argv[2], dpi=150)
    print("kaydedildi:", sys.argv[2])


if __name__ == "__main__":
    main()
