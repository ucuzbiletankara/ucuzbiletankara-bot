# Reels şablonu: biletle açılış
- `bilet.json`: bilet bilgileri ve damga yazısı (VİZESİZ, DİREKT vb.). `bilet_anim.py` içindeki `src/kaneo.jpg` = biletin arkasındaki manzara ve 1. sahne (yatay fotoğraf, yükseklik >= 1920); C0/C1 kadraj.
- Fontlar: /home/claude/car/font (google/fonts: Poppins Black/ExtraBold Italic, SpaceGrotesk, CourierPrime-Bold, BarlowCondensed-Bold/SemiBold, LibreBarcode39, BlackOpsOne) ve /home/claude/sabit/gf/ofl/{poppins,spacegrotesk}.
- Sahne kare sayıları ffprobe ile okunur, plan.json buna göre yazılır. Bilet ekrandayken logo gösterilmez (LOGO0).
- Yazı heykel/kubbe gibi önemli bir şeyi kapatıyorsa etiket top=640.
- Dışa aktarım: IG crf 17; YT scale=2160:3840 crf 16; bt709.
- İki damga: önce VİZESİZ (kare 26), sonra sol üste yuvarlak AKTARMASIZ mührü (kare 49); ikisinde de gerçek mühür sesi (`ses.py`, kaynaklar `ses/` içinde, CC0). Bilet 4,6 sn, toplam 29,8 sn.
- Ses videoya gömülür (yalnızca mühür sesi, müzik yok): `python3 ses.py SURE` -> ses/damga.wav, dışa aktarımda `-c:a aac -b:a 192k`.
- Yeni ses efekti: `klip_topla.yml` arac=ses_ara (Openverse/Freesound + Commons).

- Son kullanım: Hallstatt (28 Ara 2026). Tek konu biçimi: etiketin üst satırı soru (Nasıl gidilir? Nerede kalınır? Ne yenir? Ne yapılır?), alt satırı cevap. Kırmızı damga metni artık istenen uzunlukta olabilir (bilet.py boşlukları kırpar).

## Hızlı kurulum (27 Ara 2026 akşamı)
- `proje.py KLASOR [bilet | sahne:1,4 | hepsi]`: tek `ayar.json` dosyasından (bilet, zemin fotoğrafı, 7 sahne, etiketler, orta yazılar, konfeti) videoyu kurar. Örnekler: `ayar_koln.json`, `ayar_munih.json`. Betikler /home/claude/hal klasöründen kopyalanır.
- `cf.sh "ESB-XXX:g:d;..."`: canlı fiyatı çalıştırıp sonucu yazdırır. `kt.sh mod girdi arac hedef`: klip aramayı çalıştırıp /tmp/hedef'e indirir. `sheetc.py`: serbest_ara sonucundan numaralı önizleme.
