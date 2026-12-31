# Claude video hattı

Claude Code ile kısa animasyon, Shorts ve 3ds Max işi yaparken kullandığım skill'ler, ajanlar ve araçlar. Belgeler Türkçedir.

- `skills/` – senaryo, istem yazımı, ses, kurgu, kukla animasyonu, 3ds Max kuralları, penceresiz Max/Corona otomasyonu, videodan sahne kurma ve tarayıcıda gezinti
- `agents/` – senarist, görsel yönetmen, ses tasarımcısı, kurgucu, tarayıcı ve yayın paketi ajanları
- `tools/` – denetim, ölçüm ve kurgu betikleri (çoğu Python; bazıları ffmpeg ister)

## Kullanım

İstediğiniz klasörü `~/.claude/skills`, `~/.claude/agents` ya da `~/.claude/tools` altına kopyalayın.

Bu depo, kişisel bir çalışma deposunun ayıklanmış kopyasıdır:

- `D:\calisma\...` ve `C:\Users\kullanici\...` örnek yollardır, kendi yollarınızla değiştirin.
- Bazı belgeler burada olmayan dosyalara değinir (`dersler.md`, hikâye ve mekân defterleri, `kanal-karnesi`, `kanal_olc.py`). Hikâye ve mekân defteri araçları kendi veri dosyanızı ister.
- Belgelerde adı geçen `hyperframes`, `media-use`, `papercraft`, `humanizer` ve `ricksclips-style-shorts` başkalarının skill'leridir, burada yer almaz.

## Lisans

Şu klasörler başkalarının MIT lisanslı işleridir, lisans metni kendi klasöründedir: `skills/cartoon-shorts-kit`, `skills/storytelling`, `skills/viral-hooks`, `skills/threejs-motoru`, `skills/watch`, `skills/yumurta-stili`, `tools/kullanim-paneli`. `yumurta-stili` içindeki referans kareleri buraya alınmadı.

`skills/corona-web-gezinti` içindeki three.js parçaları MIT lisanslıdır (`LISANSLAR.md`).

Geri kalan her şey MIT lisanslıdır, © 2026 foxcaddin (`LICENSE`).
