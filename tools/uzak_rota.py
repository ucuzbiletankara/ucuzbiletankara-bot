"""Uzak rota gidiş-dönüş taraması (aktarmalı dahil). Paylaşmaz.
Kullanım: python tools/uzak_rota.py SEL "ESB,IST" "2027-01,2027-02"  → data/uzak_rota.json
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from bot import config  # noqa: E402
from bot.travelpayouts import Client  # noqa: E402

AIRLINES = config.settings().get("airlines", {})

def nxt(m):
    y, mo = map(int, m.split("-")); mo += 1
    if mo == 13: y, mo = y + 1, 1
    return f"{y}-{mo:02d}"

def main(dest, origins, months, direct="0"):
    dest = None if dest in ("-", "") else dest
    direct = direct == "1"
    c = Client(config.secret("TRAVELPAYOUTS_TOKEN"), config.settings().get("currency", "try"))
    out = []
    for o in origins.split(","):
        for m in months.split(","):
            for rm in (m, nxt(m)):
                for market in ("tr", "ru"):
                    try:
                        rows = c.prices_for_dates(o, m, destination=dest, return_at=rm, one_way=False, direct=direct, market=market)
                    except Exception as e:  # noqa: BLE001
                        print("ERR", o, m, rm, market, e); rows = []
                    for r in rows:
                        out.append({"origin": o, "price": r["price"], "out": r["departure_at"][:16], "ret": (r.get("return_at") or "")[:16],
                                    "airline": AIRLINES.get(r.get("airline"), r.get("airline")), "transfers": r.get("transfers"),
                                    "return_transfers": r.get("return_transfers"), "duration": r.get("duration"),
                                    "dest": r.get("destination"), "oa": r.get("origin_airport"), "da": r.get("destination_airport"), "market": market, "link": r.get("link")})
    seen=set(); res=[]
    for r in sorted(out, key=lambda r: r["price"]):
        k=(r["origin"],r.get("dest"),r["out"],r["ret"],r["airline"])
        if k in seen: continue
        seen.add(k); res.append(r)
    Path("data/uzak_rota.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    for r in res[:40]:
        print(r["origin"], r["oa"], r["da"], r["price"], r["out"], r["ret"], r["airline"], r["transfers"], r["return_transfers"], r["duration"], r["market"])

if __name__ == "__main__":
    main(*sys.argv[1:])
