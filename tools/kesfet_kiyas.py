"""Herkese açık işletme hesaplarının gönderileri (Business Discovery; yalnızca okur). Sonuç şifreli yazılır.
python tools/kesfet_kiyas.py "hesap1,hesap2" 50"""
import base64, json, os, sys
from pathlib import Path
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from bot.publish import Instagram, IGError
ig = Instagram(os.environ["IG_ACCESS_TOKEN"], "17841480123113951"); ig.detect_host(); n = int(sys.argv[2]) if len(sys.argv) > 2 else 50
out = {"host": ig.host, "hesaplar": {}, "hata": {}}
for u in [x.strip().lstrip("@") for x in sys.argv[1].split(",") if x.strip()]:
    for f in ("caption,like_count,comments_count,media_type,media_product_type,timestamp,permalink,view_count", "caption,like_count,comments_count,media_type,media_product_type,timestamp,permalink"):
        try:
            d = ig.get(ig.ig, fields=f"business_discovery.username({u}){{followers_count,media_count,media.limit({n}){{{f}}}}}")["business_discovery"]
            for m in d.get("media", {}).get("data", []): m["caption"] = (m.get("caption") or "")[:220]
            out["hesaplar"][u] = {"takipci": d.get("followers_count"), "gonderi": d.get("media_count"), "medya": d.get("media", {}).get("data", [])}; break
        except IGError as e: out["hata"].setdefault(u, []).append(str(e)[-200:])
k = Fernet.generate_key(); pub = serialization.load_pem_public_key((Path(__file__).parent / "izlenme_acik.pem").read_bytes()); Path("/tmp/o").mkdir(exist_ok=True)
Path("/tmp/o/izlenme.json").write_text(json.dumps({"k": base64.b64encode(pub.encrypt(k, padding.OAEP(padding.MGF1(hashes.SHA256()), hashes.SHA256(), None))).decode(), "d": Fernet(k).encrypt(json.dumps(out, ensure_ascii=False).encode()).decode()}))
print("hesap:", len(out["hesaplar"]), "hata:", len(out["hata"]))
