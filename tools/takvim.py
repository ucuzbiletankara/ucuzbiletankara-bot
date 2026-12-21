"""Google Flights fiyat takvimi (SerpApi google_flights_calendar): bir rotanın günlere göre en ucuz fiyatları.

Kullanım:
  python tools/takvim.py "ESB-SSH:2027-01-01:2027-02-28[:7]" [aktarma] [yolcu]
    son alan: gidiş-dönüş gece sayısı (yoksa tek yön)
    aktarma: "0" = sadece direkt (varsayılan), "1" = aktarmalılar dahil
    yolcu: "yetişkin,çocuk,koltuklu bebek,kucak bebek" (varsayılan 1,0,0,0)
  Birden fazla sorgu ";" ile; her sorgu 1 SerpApi araması.
Çıktı: data/takvim.json (en ucuzdan pahalıya)
"""
import datetime as dt
import json
import os
import sys
import time
from pathlib import Path

import requests


def one(org, dst, start, end, nights, nonstop, pax):
    p = {"engine": "google_flights_calendar", "departure_id": org, "arrival_id": dst, "currency": "TRY", "hl": "tr", "gl": "tr",
         "outbound_date": start, "outbound_date_start": start, "outbound_date_end": end,
         "adults": pax[0], "children": pax[1], "infants_in_seat": pax[2], "infants_on_lap": pax[3],
         "api_key": os.environ["SERPAPI_KEY"]}
    if nonstop:
        p["stops"] = "1"
    if nights:
        rs = (dt.date.fromisoformat(start) + dt.timedelta(days=nights)).isoformat()
        re_ = (dt.date.fromisoformat(end) + dt.timedelta(days=nights)).isoformat()
        p.update({"type": "1", "return_date": rs, "return_date_start": rs, "return_date_end": re_})
    else:
        p["type"] = "2"
    d = requests.get("https://serpapi.com/search.json", params=p, timeout=120).json()
    if "error" in d:
        return {"error": d["error"]}
    rows = []
    for x in d.get("prices") or d.get("calendar") or []:
        price = x.get("price")
        if price is None or x.get("has_no_flights"):
            continue
        out = x.get("outbound_date") or x.get("departure")
        ret = x.get("return_date") or x.get("return")
        if nights and out and ret and (dt.date.fromisoformat(ret) - dt.date.fromisoformat(out)).days != nights:
            continue
        rows.append({"out": out, "ret": ret, "price": price, "lowest": x.get("is_lowest_price")})
    rows.sort(key=lambda r: r["price"])
    return {"rows": rows}


def main(q, aktarma="0", yolcu="1,0,0,0"):
    pax = [int(x) for x in yolcu.split(",")]
    out = {"checked_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "results": []}
    for part in [x.strip() for x in q.split(";") if x.strip()]:
        b = part.split(":")
        org, dst = b[0].split("-")
        nights = int(b[3]) if len(b) > 3 and b[3] else 0
        res = one(org, dst, b[1], b[2], nights, aktarma != "1", pax)
        res["query"] = part
        out["results"].append(res)
        print("==", part, res.get("error", ""))
        for r in res.get("rows", [])[:15]:
            print(f"  {r['out']} → {r['ret'] or '-'}  {r['price']} TL{'  ★' if r['lowest'] else ''}")
    Path("data").mkdir(exist_ok=True)
    Path("data/takvim.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "0", sys.argv[3] if len(sys.argv) > 3 else "1,0,0,0")
