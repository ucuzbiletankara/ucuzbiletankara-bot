"""Tek bir rotanın güncel en ucuz direkt fiyatı (Reels'e güncel fiyat yazmak için). Paylaşmaz.
Kullanım: python tools/rota_fiyat.py VIE 2027-01 [2027-01-15]   → data/rota_fiyat.json
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from bot import config  # noqa: E402
from bot.deals import flight_times  # noqa: E402
from bot.travelpayouts import Client, load_airport_timezones  # noqa: E402

AIRLINES = config.settings().get("airlines", {})


def main(code, month, day=None):
    if "," in month:  # çok ay: her ay için rt/ow listeleri (rehber/plan için)
        out = {"city": code, "months": {}}
        for m in month.split(","):
            main(code, m, day)
            out["months"][m] = json.loads(Path("data/rota_fiyat.json").read_text(encoding="utf-8"))
        Path("data/rota_fiyat.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
        return
    org = "ESB"
    direct = True
    if code.startswith("*"):  # ör. *BCN : aktarmalılar dahil
        direct, code = False, code[1:]
    if ">" in code:  # ör. BCN>ESB : dönüş yönü
        org, code = code.split(">")
    c = Client(config.secret("TRAVELPAYOUTS_TOKEN"), config.settings().get("currency", "try"))
    tz = load_airport_timezones()
    res = {"city": code, "month": month, "day": day}
    for fmt, one_way in (("ow", True), ("rt", False)):
        rows = []
        for market in ("tr", "ru"):
            try:
                rows = c.prices_for_dates(org, month, destination=code, return_at=month if not one_way else None,
                                          one_way=one_way, direct=direct, market=market)
            except Exception as e:  # noqa: BLE001
                res[f"{fmt}_error"] = str(e)
            if rows:
                break
        rows = [r for r in rows if not direct or (r.get("transfers", 0) == 0 and r.get("return_transfers", 0) in (0, None))]
        rows.sort(key=lambda r: r["price"])
        def view(r):
            t = flight_times(r, tz)
            return {"price": r["price"], "out_date": r["departure_at"][:10], "ret_date": (r.get("return_at") or "")[:10] or None,
                    "airline": r.get("airline"), "airline_name": AIRLINES.get(r.get("airline"), r.get("airline")),
                    "destination_airport": r.get("destination_airport"), "transfers": r.get("transfers"), "duration": r.get("duration_to") or r.get("duration"), "origin_airport": r.get("origin_airport"), **t}
        res[fmt] = [view(r) for r in rows[:30]]
        if day:
            same = [r for r in rows if r["departure_at"].startswith(day)]
            res[f"{fmt}_same_day"] = view(same[0]) if same else None
    Path("data/rota_fiyat.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(month, "rt", len(res.get("rt", [])), "ow", len(res.get("ow", [])))


if __name__ == "__main__":
    main(*sys.argv[1:])
