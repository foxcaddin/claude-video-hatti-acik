# Kodla çizim tarzları (anidoodle, Apache-2.0)

Yer: `D:\calisma\skill_kutuphanesi\anidoodle\skills\anidoodle`. Resmi ve filmi tamamen kodla çizer: kredi yok, aynı kod hep aynı görüntüyü verir. Tarz listesi `references/styles/INDEX.md`, örnek sayfası `assets/styles.jpg`.

Hayvan hikâyelerine uyanlar: `folkTale` (masal kitabı), `midCentury` (guaş), `foxDraw` ve `paperCraft` (kesme kâğıt), `storybookDraw` (kalem ve sulu boya).

**Nerede işe yarar:** kapak, açılış ya da kapanış resmi, kendini çizen masal sayfası, mevsim geçişi. Bütün film için yalnız kullanıcı isterse; önce tek kare göster.

## Kurulum (her film için ayrı klasör, yaklaşık 1 dakika)
```bash
A=D:/calisma/skill_kutuphanesi/anidoodle/skills/anidoodle
node $A/engine/tools/scaffold.mjs <klasor> --film <ad> --format 9x16 --duration 6
cd <klasor> && npm install --no-audit --no-fund            # PowerShell'de npm.cmd; --omit=optional KULLANMA, esbuild eksik kalır
mkdir -p node_modules/.remotion && cp -r /c/Users/kullanici/my-shorts/node_modules/.remotion/chrome-headless-shell node_modules/.remotion/
node tools/still.mjs <ad> --frame 40 --out out/bak.png      # tek kare
node tools/render.mjs <ad> --out out/film.mp4               # 90 karelik 1080x1920 film 10 sn'de çıktı
```
Klasör 600 MB'ı bulur; iş bitince içindeki `node_modules` silinebilir.

## Tuzaklar
- Hazır örnekler boş kâğıttan başlar: 0. kare boştur, bitmiş hâl son karededir (`folkTale` 539, `foxDraw` 479).
- `engine/tools/detect.mjs` Windows'ta tarayıcıyı bulamıyordu (`.exe` uzantısını aramıyordu). Kitaplıktaki kopyada düzeltildi; depo yeniden indirilirse `"chrome-headless-shell"` karşılaştırmasına `.exe` yeniden eklenir.
- Kendi talimatı üç kez onay ister, müzik ve ses paketi önerir. Uygulama: kullanıcı ara durak ve müzik istemiyor.
