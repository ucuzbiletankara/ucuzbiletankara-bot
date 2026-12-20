"""Google Flights canlı fiyat (SerpApi).

Kullanım:
  python tools/canli_fiyat.py "ESB-TGD:2027-01-08:2027-01-15;ESB-LED:2027-04-07" [aktarma]

Her sorgu: KALKIŞ-VARIŞ:GİDİŞ[:DÖNÜŞ]. Dönüş yoksa tek yön.
aktarma: "0" (varsayılan) sadece direkt, "1" aktarmalılar dahil.
Çıktı: data/canli_fiyat.json
"""
import json
import os
import sys
import time
from pathlib import Path

import requests

API = "https://serpapi.com/search.json"


def one(org, dst, out, ret, nonstop, pax=(1, 0, 0, 0)):
    p = {
        "engine": "google_flights",
        "departure_id": org,
        "arrival_id": dst,
        "outbound_date": out,
        "type": "1" if ret else "2",
        "currency": "TRY",
        "hl": "tr",
        "gl": "tr",
        "adults": str(pax[0]),
        "children": str(pax[1]),
        "infants_in_seat": str(pax[2]),
        "infants_on_lap": str(pax[3]),
        "api_key": os.environ["SERPAPI_KEY"],
    }
    if ret:
        p["return_date"] = ret
    if nonstop:
        p["stops"] = "1"  # yalnızca aktarmasız
    r = requests.get(API, params=p, timeout=90)
    d = r.json()
    if "error" in d:
        return {"error": d["error"]}
    rows = []
    for grp in ("best_flights", "other_flights"):
        for it in d.get(grp, []) or []:
            legs = it.get("flights", [])
            if not legs:
                continue
            rows.append({
                "price": it.get("price"),
                "airline": legs[0].get("airline"),
                "flight_number": " / ".join(l.get("flight_number", "") for l in legs),
                "dep": legs[0].get("departure_airport", {}).get("time"),
                "arr": legs[-1].get("arrival_airport", {}).get("time"),
                "from": legs[0].get("departure_airport", {}).get("id"),
                "to": legs[-1].get("arrival_airport", {}).get("id"),
                "stops": len(legs) - 1,
                "duration_min": it.get("total_duration"),
                "group": grp,
            })
    rows = [x for x in rows if x["price"]]
    rows.sort(key=lambda x: x["price"])
    pi = d.get("price_insights") or {}
    return {
        "cheapest": rows[0] if rows else None,
        "options": rows[:8],
        "price_level": pi.get("price_level"),
        "typical_range": pi.get("typical_price_range"),
        "google_url": (d.get("search_metadata") or {}).get("google_flights_url"),
    }


def main(q, aktarma="0", yolcu="1,0,0,0"):
    pax = tuple(int(x) for x in yolcu.split(","))
    nonstop = aktarma != "1"
    res = []
    for part in [x.strip() for x in q.split(";") if x.strip()]:
        bits = part.split(":")
        org, dst = bits[0].split("-")
        out = bits[1]
        ret = bits[2] if len(bits) > 2 and bits[2] else None
        try:
            r = one(org, dst, out, ret, nonstop, pax)
        except Exception as e:  # ağ hatası vb.
            r = {"error": str(e)}
        r.update({"query": part, "origin": org, "dest": dst, "out": out, "ret": ret, "nonstop_only": nonstop})
        res.append(r)
        c = r.get("cheapest")
        print(part, "→", (c or {}).get("price"), (c or {}).get("flight_number"), r.get("error", ""))
        time.sleep(1)
    Path("data").mkdir(exist_ok=True)
    Path("data/canli_fiyat.json").write_text(
        json.dumps({"checked_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "results": res},
                   ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "0", sys.argv[3] if len(sys.argv) > 3 else "1,0,0,0")
