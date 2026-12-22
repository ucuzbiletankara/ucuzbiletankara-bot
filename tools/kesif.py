"""Google Travel Explore (SerpApi): ESB'den aktarmasız uçulan TÜM noktaların en ucuz fiyatları, tek sorguda.

Kullanım:
  python tools/kesif.py [ay] [tipler]
    ay: "0" = önümüzdeki 6 ay (varsayılan), "1".."12" = belirli ay (yalnız önümüzdeki 6 ay)
        virgülle birden çok: "2,3,4,5,6"
        6 aydan uzak için kesin tarih: "2027-07-06:2027-07-13" (gidiş:dönüş; tek yönde dönüş yok sayılır)
    tipler: "rt,ow" (varsayılan) — rt: gidiş-dönüş (1 hafta), ow: tek yön
Her tip 1 SerpApi sorgusu harcar.
Çıktı: data/kesif.json
"""
import json
import os
import sys
import time
from pathlib import Path

import requests

API = "https://serpapi.com/search.json"


def explore(typ, month, duration="2", area=None):
    p = {"engine": "google_travel_explore", "departure_id": "ESB", "currency": "TRY", "hl": "tr", "gl": "tr",
         "stops": "1", "travel_mode": "1", "type": "1" if typ == "rt" else "2",
         "api_key": os.environ["SERPAPI_KEY"]}
    if "-" in month:
        o, _, r = month.partition(":")
        p["outbound_date"] = o
        if typ == "rt":
            p["return_date"] = r
    else:
        p["month"] = month
        if typ == "rt":
            p["travel_duration"] = duration
    if area:
        p["arrival_area_id"] = area
    d = requests.get(API, params=p, timeout=120).json()
    if "error" in d:
        return {"error": d["error"]}
    rows = []
    for x in d.get("destinations", []):
        ap = (x.get("destination_airport") or {})
        rows.append({"name": x.get("name"), "country": x.get("country"), "airport": ap.get("code"),
                     "price": x.get("flight_price"), "start": x.get("start_date"), "end": x.get("end_date"),
                     "stops": x.get("number_of_stops"), "airline": x.get("airline"), "code": x.get("airline_code"),
                     "duration_min": x.get("flight_duration")})
    rows.sort(key=lambda r: (r["price"] is None, r["price"] or 0))
    return {"rows": rows, "url": (d.get("search_metadata") or {}).get("google_travel_explore_url")}


# Bölgeler (Freebase kgmid): Avrupa /m/02j9z, Afrika /m/0dg3n1, Asya /m/0j0k, Rusya /m/06bnz
AREAS = {"avrupa": None, "afrika": "/m/0dg3n1", "asya": "/m/0j0k", "rusya": "/m/06bnz"}


def main(month="0", types="rt,ow", bolgeler="avrupa"):
    out = {"checked_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "month": month, "results": {}}
    aylar = [m.strip() for m in month.split(",") if m.strip()]
    for month in aylar:
     for b in [x.strip() for x in bolgeler.split(",") if x.strip()]:
      for t in types.split(","):
        key = f"{b}:{t.strip()}" + (f"@{month}" if len(aylar) > 1 else "")
        res = explore(t.strip(), month, area=AREAS.get(b, b if b.startswith("/") else None))
        out["results"][key] = res
        print(f"== {key} (ay={month}) ==")
        if "error" in res:
            print("HATA", res["error"]); continue
        for r in res["rows"]:
            if r["price"] is None: continue
            print(f"{r['airport'] or '?':4} {r['name'] or '?':22} {r['country'] or '':18} {r['price']} TL  {r['start']}→{r['end'] or '-'}  {r['airline']} stops={r['stops']}")
    try:
        a = requests.get("https://serpapi.com/account.json", params={"api_key": os.environ["SERPAPI_KEY"]}, timeout=60).json()
        out["kalan_sorgu"] = a.get("total_searches_left"); out["bu_ay"] = a.get("this_month_usage")
    except Exception:
        out["kalan_sorgu"] = None
    print("SerpApi kalan:", out["kalan_sorgu"])
    Path("data").mkdir(exist_ok=True)
    Path("data/kesif.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:])
