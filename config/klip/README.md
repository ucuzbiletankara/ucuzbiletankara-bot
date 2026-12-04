# Günlük Reels akışı (4 Aralık'tan itibaren)

Karusel post otomatik paylaşılmıyor (daily.yml devre dışı). Her gün:
1. `gunluk_reels.yml` → tarar, gidiş-dönüş öncelikli şehri seçer, history.json'a `type: reels` kaydı, çıktı `gunluk` dalında.
2. `klip_topla.yml` (aday) → `config/klip/<kod>_plan.json` ile Pixabay adayları (`klipler` dalı); görsel kontrol edilip seçilir.
3. `klip_topla.yml` (indir) → `config/klip/<kod>_sec.json`; parçalı dosyalar birleştirilir.
4. Yerelde kurgu (2–3 sn sahneler; yatay foto → bulanık arka planlı bant) + `tools/kullanici_reels.py` ile yazılar/logo.
5. Kanca: `config/reels_kancalar.yaml` sırayla (Ankaralılar kancası yok). Rehber CTA'sı: "📌 Kaydet: gezilecek yerler ve yemekler açıklamada";
   açıklamaya kısa gezi + yemek rehberi yazılır. Video 12:00'de kullanıcıya teslim; müzik ekleyip kendisi paylaşır.
Kancalar: 4 Ara = 1. kanca. Sonraki gün bir sonraki.
