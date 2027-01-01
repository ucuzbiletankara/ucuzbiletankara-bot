"""Hazır bir klasörü (1.jpg..N.jpg + caption.txt) Instagram'a carousel olarak paylaşır.
Yalnızca kullanıcı "paylaş" dediğinde elle tetiklenir (publish_klasor.yml). Aynı klasör ikinci kez paylaşılmaz (sonuc.json).
    python -m bot.publish_klasor elle/2026-12-27-carousel"""
from __future__ import annotations

import json
import re
import sys

from . import config
from .publish import IGError, Instagram, host_on_github, summary

# Marka adı ya da satış ortaklığı linki geçen her gönderide #reklam zorunlu; yalnızca resmî tutar anlatan bilgi gönderisinde gerekmez.
TANITIM = re.compile(r"link|ortaklık|aviasales|pegasus|ajet|wizz|thy|türk hava|sunexpress|lufthansa|ryanair|easyjet|booking|skyscanner", re.I)


def reklam_eksik(caption: str) -> bool:
    return bool(TANITIM.search(caption)) and "#reklam" not in caption.lower()


def main() -> None:
    d = config.ROOT / sys.argv[1]
    sonuc = d / "sonuc.json"
    if sonuc.exists():
        summary(f"Zaten paylaşılmış: {json.loads(sonuc.read_text()).get('permalink')}")
        return
    jpgs = sorted(d.glob("[0-9]*.jpg"), key=lambda p: int(p.stem))
    caption = (d / "caption.txt").read_text(encoding="utf-8").strip()
    if not 2 <= len(jpgs) <= 10:
        raise IGError(f"2-10 görsel gerekli, {len(jpgs)} bulundu")
    if len(caption) > 2200 or reklam_eksik(caption):
        raise IGError("Açıklama 2.200 karakteri aşıyor ya da marka/link var ama #reklam yok")
    s = config.settings().get("publish") or {}
    ig = Instagram(config.secret("IG_ACCESS_TOKEN"), str(s["ig_user_id"]))
    print("hesap:", ig.detect_host().get("username"), "| görsel:", len(jpgs), "| karakter:", len(caption))
    res = ig.publish_carousel(host_on_github(jpgs, d.name), caption)
    sonuc.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    summary(f"Paylaşıldı: {res.get('permalink')}")


if __name__ == "__main__":
    main()
