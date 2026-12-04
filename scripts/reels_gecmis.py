"""Günün seçimini (Reels için) history.json'a ekler — tekrar eden şehirleri puanlamada cezalandırmak için."""
import json, sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

TR = timezone(timedelta(hours=3))
pick = json.loads(Path("data/scan_latest.json").read_text(encoding="utf-8")).get("pick")
if not pick:
    sys.exit("Seçim yok")
p = Path("data/history.json")
h = json.loads(p.read_text(encoding="utf-8")) if p.exists() else []
now = datetime.now(TR)
h = [x for x in h if not (x.get("date") == now.date().isoformat() and x.get("type") == "reels")]
h.append({"date": now.date().isoformat(), "time": now.isoformat(timespec="minutes"), "type": "reels",
          "city": pick["city"], "country": pick.get("country"), "price": pick.get("price"),
          "format": pick.get("format"), "out_date": pick.get("out_date"), "ret_date": pick.get("ret_date")})
p.write_text(json.dumps(h, ensure_ascii=False, indent=1), encoding="utf-8")
print(pick["city"], pick.get("format"), pick.get("price"))
