# Aplik ve ölçülü ürün modeli

Genel kurallar `SKILL.md`'de. Bu dersler 2026-12-25'te oradan olduğu gibi taşındı.

## Blender FBX → Corona (2026-12-23, aplik)
- FBX'ten gelen parça %10000 ölçekli olur: üstten ayır, `resetXForm` + `convertToPoly`, 1 m'lik boş Dummy'yi sil. Örnek: `Desktop\aplik\max\aplik_corona c,02.ms`.
- Cam arkasındaki parlak mercek duvara nokta nokta parazit saçar: mercek `CoronaLightMtl` + `emitLight=false`, cam `useThinMode=true`, aydınlatan ayrı CoronaLight.
- Düz renk ortam (ölçüldü 2026-12-24): `bg_source = 0` rengi `backgroundColor`'dan, `bg_source = 1` rengi `renderers.current.bg_color`'dan alır (varsayılanı beyaz; gece karesi gri çıkarsa neden budur). Başka dosyanın fonksiyonunu çağıran blokta o adları önce `global` bildir.

## Fotoğraftan ölçülü ürün modeli (2026-12-24, ürün A)
- Bilinen tek çapla çizime ve fotoğrafa kamera oturt, ara ölçüleri hesapla, aynı kameradan render ile bindir. Araçlar ve örnek: `Desktop\aplik\urun_a\kaynak` (`olcum\icp2.py`, `urun_a_model.py` = dörtgen ağ + açık kenar + çarpışma denetimi).
- `float_limit` dönüş denetleyicisinde sınır radyandır (`degToRad 85`); derece yazılırsa sınır çalışmaz, hata da vermez.
- `.hdr` render için `outputHDRbitmap:true` şart; yoksa parlaklık 1'de kırpılır, renk bantları çıkar.
- `CoronaLightMtl` lümen eşitliği (beyaz ya da kelvin renkli): şiddet = 117,42 × (lümen/802) × 100 / ışıyan alan (cm²).

## Üründen ölçülü model (2026-12-24, ürün B)
- Önce teknik çizim: yazılı ölçülerle px/mm'yi üç yönde sına, tutuyorsa kalan her şey çizimden ölçülür. Standart parçayı (LEDiL lens, ISO 7380 vida) üreticinin veri sayfasıyla doğrula, modeli çizimin üstüne bindirip bak.
- Site fotoğrafı eğilmiş olabilir, kamera eşleşmeyebilir: oranı düzlem düzlem homografiyle ölç. Çizimle çelişirse çizim geçerli, farkı notta yaz.
- Yanan mercek/LED `CoronaRaySwitchMtl` ile: direct + refract = parlayan cam, GI = düz gri, reflect = ılımlı `CoronaLightMtl` (`emitLight=false`). Duvardaki parlak nokta 20'den 0'a indi. Aydınlatma gizli `CoronaLight`'tan. Sönük takımda bu malzemeyi kullanma, LED'i karartır; sade cam ver.
- `CoronaLight.shape`: 1 dikdörtgen, 2 disk. Işığın şeklini ve yerini de ölçüm script'ine koy (yanlışlıkla disk kurulmuş, yalnız açılış görüntüsünde fark edildi). Düz yüzdeki çarpık dörtgeni render göstermez: gri malzeme + kenarlar açık görüntüye bak.
- Örnek üretici (yalnız quad, iç içe bölgeli ızgara): `Desktop\aplik\urun_b\kaynak`.
