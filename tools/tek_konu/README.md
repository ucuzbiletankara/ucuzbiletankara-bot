# Tek konu videosu (kullanıcı kuralı, 27 Ara 2026 21:26) — güncel şablon
Akış: bilet (~3,8 sn) -> "Her gün Ankara'dan direkt uçuş fırsatı. Kaçırma, takip et" reklam arası (~2,5 sn) -> aynı konudan 5 uzun sahne (4,4–5,6 sn) = ~32 sn.
- **Fotoğraf yasak.** `kur.py` yalnızca .mp4 kabul eder, yüksekliği 1920'den küçükse durur. Klip yoksa kullanıcıdan istenir.
- Damga: yalnızca sol üstte AKTARMASIZ; vize gerekmiyorsa (`"vizesiz": true`) sağ altta VİZESİZ. Başka damga yok.
- Her video tek içerik: süre, ulaşım ücreti, otopark ücreti/saati, giriş bileti. Satırlar sırayla gelir, `*yıldız*` arası sarı yazılır.
- `python3 kur.py KLASOR on` önizleme (on.jpg), `hepsi` tam kurulum (Instagram 1080p + YouTube 4K + v.jpg).
- Hareketli sahne: `"kesit": [[başlangıç, süre], ...]` ile bir sahnede 2-3 hızlı kesme; `"konfeti": true`; `"dusuk": true` yalnızca kullanıcının kendi gönderdiği düşük çözünürlüklü klip için. `zemin_ss`: biletin arkasında bulanık akan bölüm.
- Renk kontrolü (kullanıcı, 27 Ara): sarı-kırmızı-yeşil bir arada olan görüntü (davul, bayrak, atkı) kullanılmaz, siyasi sembol sanılabilir.
- Kesite özel klip: `[ss, süre, "dosya.mp4", {"x":.86,"gr":"..."}]`.
