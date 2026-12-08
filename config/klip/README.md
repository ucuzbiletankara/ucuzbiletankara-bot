# Günlük Reels akışı (4 Aralık'tan itibaren)

Karusel post otomatik paylaşılmıyor (daily.yml devre dışı). Her gün:
1. `gunluk_reels.yml` → tarar, gidiş-dönüş öncelikli şehri seçer, history.json'a `type: reels` kaydı, çıktı `gunluk` dalında.
2. `klip_topla.yml` (aday) → `config/klip/<kod>_plan.json` ile Pixabay adayları (`klipler` dalı); görsel kontrol edilip seçilir.
3. `klip_topla.yml` (indir) → `config/klip/<kod>_sec.json`; parçalı dosyalar birleştirilir.
4. Yerelde kurgu (KURAL 5 Ara: her sahne tam ekran, zoom yok, bant yok → sadece dikey foto (ori=vertical, mod s) ve 4K video (mod v)) + `tools/reels_kurgu_ornek.py`, yazılar/logo için `tools/kullanici_reels.py`.
5. Kanca: `config/reels_kancalar.yaml` sırayla (Ankaralılar kancası yok). Rehber CTA'sı: "📌 Kaydet: gezilecek yerler ve yemekler açıklamada";
   açıklamaya kısa gezi + yemek rehberi yazılır. Video 12:00'de kullanıcıya teslim; müzik ekleyip kendisi paylaşır.
Kancalar: 4 Ara = 1. kanca. Sonraki gün bir sonraki.

## 8 Ara kararları
- Açılış dönüşümlü: tek günler (9, 11, 13 Ara…) yeşil ekran kedi (`tools/kedi_sahne.py`, klavye sesi korunur, geçiş vuruştan sonra),
  çift günler uçak kanadı hikâyesi. Hikâye başlığında hesabın gerçek profil resmi (`assets/profil.png`).
- Kanca: listeden değil, her gün o rotaya/aya özel esprili cümle (ör. "Toplanın, şubatta Amsterdam'a gidiyoruz 🇳🇱✈️",
  "Kar mı yağdı, üşüdün mü? ❄️ E hadi o zaman adaya 🏝️").
