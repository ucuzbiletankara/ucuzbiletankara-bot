"""Türk havalimanlarından direkt dış hat rota sayısı ve ucuz fiyatlar (yeni hesap fizibilitesi). Paylaşmaz.
Kullanım: python tools/havalimani_tara.py "DLM,BJV,GZT" "2027-01,2027-05"  → data/havalimani_tara.json
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from bot import config  # noqa: E402
from bot.travelpayouts import Client, load_cities  # noqa: E402

def main(origins, months):
    c = Client(config.secret("TRAVELPAYOUTS_TOKEN"), config.settings().get("currency", "try"))
    cities = load_cities()
    res = {}
    for o in origins.split(","):
        per = {}
        for m in months.split(","):
            dests = {}
            for market in ("tr", "ru"):
                try:
                    rows = c.prices_for_dates(o, m, one_way=True, direct=True, market=market)
                except Exception as e:  # noqa: BLE001
                    print("ERR", o, m, market, e); rows = []
                for r in rows:
                    d = r.get("destination"); cc = (cities.get(d) or {}).get("country")
                    if cc in (None, "TR"): continue
                    if d not in dests or r["price"] < dests[d]["price"]:
                        dests[d] = {"price": r["price"], "cc": cc, "date": r["departure_at"][:10], "airline": r.get("airline")}
            per[m] = dests
            cheap = sorted(dests.items(), key=lambda kv: kv[1]["price"])
            print(f"{o} {m}: {len(dests)} dış hat | <5000TL: {sum(1 for _,v in dests.items() if v['price']<5000)} | en ucuz: " +
                  ", ".join(f"{k}({v['cc']}) {v['price']}" for k, v in cheap[:8]))
        res[o] = per
    Path("data/havalimani_tara.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")

if __name__ == "__main__":
    main(*sys.argv[1:])
