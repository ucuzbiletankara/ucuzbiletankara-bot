"""Kendi hesabımızın gönderi istatistikleri (yalnızca okur). Depo herkese açık olduğu için sonuç şifreli yazılır; loga sayı basılmaz."""
import base64, json, os, sys
from pathlib import Path
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from bot.publish import Instagram, IGError
ig = Instagram(os.environ["IG_ACCESS_TOKEN"], "17841480123113951"); ig.detect_host()
out = {"hesap": ig.get(ig.ig, fields="username,followers_count,media_count"), "medya": [], "hata": []}
L = ig.get(f"{ig.ig}/media", fields="id,caption,media_type,media_product_type,timestamp,permalink,like_count,comments_count", limit=int(sys.argv[1]) if len(sys.argv) > 1 else 30)["data"]
for m in L:
    m["caption"] = (m.get("caption") or "")[:110]; reel = m.get("media_product_type") == "REELS"; m["i"] = {}
    for ms in (["views,reach,saved,shares,total_interactions,follows,profile_visits"] if not reel else ["views,reach,saved,shares,total_interactions,ig_reels_avg_watch_time,ig_reels_video_view_total_time", "reels_skip_rate"]):
        try:
            for x in ig.get(f"{m['id']}/insights", metric=ms)["data"]: m["i"][x["name"]] = (x.get("values") or [{}])[0].get("value", (x.get("total_value") or {}).get("value"))
        except IGError as e: out["hata"].append(str(e)[:260])
    out["medya"].append(m)
out["hata"] = sorted(set(h.split(":", 1)[-1] for h in out["hata"]))[:5]
k = Fernet.generate_key(); pub = serialization.load_pem_public_key((Path(__file__).parent / "izlenme_acik.pem").read_bytes())
Path("/tmp/o").mkdir(exist_ok=True)
Path("/tmp/o/izlenme.json").write_text(json.dumps({"k": base64.b64encode(pub.encrypt(k, padding.OAEP(padding.MGF1(hashes.SHA256()), hashes.SHA256(), None))).decode(), "d": Fernet(k).encrypt(json.dumps(out, ensure_ascii=False).encode()).decode()}))
print("gönderi:", len(out["medya"]), "hata türü:", len(out["hata"]))
