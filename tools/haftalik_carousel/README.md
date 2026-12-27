# Haftalık carousel (pazar 19:00)

"Bu fiyatın altına Ankara'dan direkt N şehir": kapak + pahalıdan ucuza şehirler + özet sayfası, 1080x1350.

1. `veri.json` güncellenir (en pahalıdan en ucuza sıralı; `ust` = kapaktaki üst sınır, `kontrol` = fiyat tarihi).
2. Fontlar `font/` klasörüne iner (google/fonts: Poppins-BlackItalic, Poppins-ExtraBoldItalic, SpaceGrotesk[wght] -> SpaceGrotesk.ttf).
3. Kareler `fr/` klasörüne çıkar: `ffmpeg -ss SN -i KLIP -frames:v 1 -vf scale=1620:-2 fr/ad.jpg`
4. `python3 yap.py` -> `cikti/01.png ...`

Kareler (kullanıcının Pexels klipleri): otp2 = 15833606 sn 3 (Peleş, kapak) · otp1 = 19840174 sn 3 (Romen Atheneumu) · vie2 = 9453399 sn 3 (Gloriette) ·
ssh1 = 16117127 sn 4 · cgn1 = 16544915 sn 2 · bud2 = 16296417 sn 2 · bak_full = Commons "Gobustan and Absheron - GobustanAbsheron8379.jpg" (lumoplank, CC0; `data/ids_gyd_yanardag.json`, 2400 px'e küçültülür).

**27 Ara 2026:** Bakü çıkarıldı (İran savaşı sürüyor, Azerbaycan hava sahası kapanabilir; ABD uyarısı 3. seviye). Kapak: "7.000 TL'nin altına 5 şehir". Savaş bitene kadar Bakü ne reels'te ne carousel'de önerilir.
