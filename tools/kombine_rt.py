"""İki ayrı direkt tek yön biletten kısa gidiş-dönüş kombinasyonu (kullanıcı isteği, 11 Ara: "3-4 günlük gidiş-dönüş, ucuz").

Önbellekte direkt gidiş-dönüş kaydı az olduğu için: ESB→X tek yön (gün D) + X→ESB tek yön (gün D+gece) toplamı.
Sadece son tarama (data/scan_latest.json) 'deals' listesindeki, izinli şehirler denenir.
python tools/kombine_rt.py <min_gece> <max_gece>  → data/kombine.json (toplam fiyata göre sıralı)
"""
import json
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from bot import config  # noqa: E402
from bot.travelpayouts import Client  # noqa: E402

TR = timezone(timedelta(hours=3))


def months(today, n=3):
    out, y, m = [], today.year, today.month
    for _ in range(n):
        out.append(f"{y}-{m:02d}")
        m += 1
        if m == 13:
            y, m = y + 1, 1
    return out


def rows(c, o, d, ms, markets):
    got = []
    for mk in markets:
        for ym in ms:
            try:
                got += c.prices_for_dates(o, ym, destination=d, one_way=True, direct=True, market=mk)
            except Exception:  # noqa: BLE001
                pass
    best = {}
    for r in got:
        if r.get("transfers", 0) != 0:
            continue
        day = r["departure_at"][:10]
        if day not in best or r["price"] < best[day]["price"]:
            best[day] = r
    return best


def main(mn="2", mx="3"):
    mn, mx = int(mn), int(mx)
    s = config.settings()
    today = datetime.now(TR).date()
    lo = today + timedelta(days=s["scan"]["min_days_ahead"])
    scan = json.loads(Path("data/scan_latest.json").read_text(encoding="utf-8"))
    cities = {d["city"]: d for d in scan.get("deals", [])}
    import os
    if os.environ.get("SEHIRLER"):  # elle şehir listesi (rehber/plan için)
        cities = {k: {"city": k} for k in os.environ["SEHIRLER"].split(",")}
    c = Client(config.secret("TRAVELPAYOUTS_TOKEN"), s.get("currency", "try"))
    ms = os.environ["AYLAR"].split(",") if os.environ.get("AYLAR") else months(today, 3)
    res = []
    for code, d in cities.items():
        out = rows(c, "ESB", code, ms, s["markets"])
        ret = rows(c, code, "ESB", ms, s["markets"])
        best = None
        for day, o in out.items():
            od = date.fromisoformat(day)
            if od < lo:
                continue
            for n in range(mn, mx + 1):
                rd = (od + timedelta(days=n)).isoformat()
                if rd in ret:
                    tot = o["price"] + ret[rd]["price"]
                    if best is None or tot < best["toplam"]:
                        best = {"city": code, "city_name": d.get("city_name"), "country": d.get("country"), "gece": n,
                                "toplam": tot, "gidis": o, "donus": ret[rd]}
        if best:
            res.append(best)
        print(code, best and best["toplam"])
    res.sort(key=lambda x: x["toplam"])
    Path("data/kombine.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    for x in res[:15]:
        g, r = x["gidis"], x["donus"]
        print("KOMB", x["city"], x["city_name"], x["toplam"], x["gece"], g["departure_at"], g["price"], g.get("airline"), g.get("flight_number"),
              r["departure_at"], r["price"], r.get("airline"), r.get("flight_number"))


if __name__ == "__main__":
    main(*sys.argv[1:3])
