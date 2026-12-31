#!/usr/bin/env python3
"""Playwright kullanan bir Python betiğini, ayrıca Chromium indirmeden kurulu Chrome ile çalıştırır.

    python chrome_ile.py <betik.py> [betiğin kendi argümanları...]

Kitaplıktaki bazı paketler (huashu-art-motion `render.py`, `qa.py`) `p.chromium.launch()` çağırır;
bu çağrı normalde ~170 MB'lık ayrı bir Chromium ister. Bu sarmalayıcı aynı çağrıyı bilgisayardaki
Chrome'a yönlendirir. Betiğin kendisine dokunmaz. Betik kendi klasöründen çalışmış gibi davranır.
"""
import os
import runpy
import sys


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    betik = os.path.abspath(sys.argv[1])
    if not os.path.isfile(betik):
        sys.exit(f"betik bulunamadı: {betik}")

    try:
        from playwright.sync_api import BrowserType
    except ImportError:
        sys.exit("playwright kurulu değil: python -m pip install playwright")

    asil = BrowserType.launch

    def chrome_ile_ac(self, *a, **kw):
        # Betik kanal ya da yol vermediyse kurulu Chrome'u kullan.
        if self.name == "chromium" and "channel" not in kw and "executable_path" not in kw:
            kw["channel"] = os.environ.get("CHROME_KANALI", "chrome")
        return asil(self, *a, **kw)

    BrowserType.launch = chrome_ile_ac

    sys.argv = [betik] + sys.argv[2:]
    sys.path.insert(0, os.path.dirname(betik))
    runpy.run_path(betik, run_name="__main__")


if __name__ == "__main__":
    main()
