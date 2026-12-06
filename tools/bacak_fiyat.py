"""Gidiş-dönüş seçiminin iki bacağının o günlerdeki tek yön direkt fiyatları (Reels'teki hesap makinesi için).
Kullanım: python tools/bacak_fiyat.py [data/scan_latest.json]  → data/bacaklar.json
Bulunamazsa ilgili bacak null kalır; hesap makinesi sahnesi o zaman bacak toplamı göstermez.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from bot import config  # noqa: E402
from bot.travelpayouts import Client  # noqa: E402


def cheapest(c, origin, dest, day, airport=None):
    for market in ("tr", "ru"):
        rows = []
        for q in (day, day[:7]):  # önce gün, yoksa ay sorgusu içinden o gün
            try:
                rows = c.prices_for_dates(origin, q, destination=dest, one_way=True, direct=True, market=market)
            except Exception:  # noqa: BLE001
                rows = []
            rows = [r for r in rows if r.get("transfers", 0) == 0 and r["departure_at"].startswith(day)]
            if rows:
                break
        if rows:
            r = min(rows, key=lambda r: r["price"])
            return {"price": r["price"], "airline": r.get("airline"), "flight_number": r.get("flight_number"),
                    "departure_at": r["departure_at"], "origin_airport": r.get("origin_airport"),
                    "destination_airport": r.get("destination_airport")}
    return None


def main(path="data/scan_latest.json"):
    p = json.loads(Path(path).read_text(encoding="utf-8")).get("pick") or {}
    res = {"city": p.get("city"), "rt_price": p.get("price"), "gidis": None, "donus": None}
    if p.get("format") == "rt":
        c = Client(config.secret("TRAVELPAYOUTS_TOKEN"), config.settings().get("currency", "try"))
        res["gidis"] = cheapest(c, "ESB", p["city"], p["out_date"])
        res["donus"] = cheapest(c, p["city"], "ESB", p["ret_date"])
        if res["gidis"] and res["donus"]:
            res["toplam"] = res["gidis"]["price"] + res["donus"]["price"]
    Path("data/bacaklar.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
