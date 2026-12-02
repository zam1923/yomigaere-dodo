"""queue/ の投稿を X に出す。

- approved が true で、posted_id が空で、when が過ぎたものを、古い順に1件だけ投稿する
- reply_to(相手の投稿ID)がついたものは返信として出す。返信は1回に10件まで
- `delete_first`(投稿IDのリスト)があれば、出す前にその自分の古い投稿を消す(差し替え用)
- `video`(mp4のパス)があれば動画つきで出す(images より優先。分割アップロード→処理待ち)
- 投稿したら posted_id と posted_at を書き戻す(コミットはワークフロー側)
- `python scripts/post_x.py check` はキーが使えるかだけを確かめる(投稿しない)

キーは環境変数から読む: X_API_KEY / X_API_SECRET / X_ACCESS_TOKEN / X_ACCESS_TOKEN_SECRET
"""
import json, os, sys, glob, datetime
import requests
from requests_oauthlib import OAuth1

API = "https://api.x.com/2"

def auth():
    return OAuth1(os.environ["X_API_KEY"], os.environ["X_API_SECRET"],
                  os.environ["X_ACCESS_TOKEN"], os.environ["X_ACCESS_TOKEN_SECRET"])

def check():
    r = requests.get(f"{API}/users/me", auth=auth(), timeout=30)
    print("status", r.status_code)
    if r.ok:
        print("account:", r.json()["data"]["username"])
    else:
        print(r.text[:500]); sys.exit(1)

def upload(path):
    with open(path, "rb") as f:
        r = requests.post(f"{API}/media/upload", auth=auth(), timeout=120,
                          files={"media": (os.path.basename(path), f, "image/jpeg")},
                          data={"media_category": "tweet_image"})
    if not r.ok:
        print("upload failed", path, r.status_code, r.text[:500]); sys.exit(1)
    return r.json()["data"]["id"]

def upload_video(path):
    """動画は分割アップロード(initialize → append → finalize → 処理待ち)。X API v2 の /2/media/upload/..."""
    import time
    size = os.path.getsize(path)
    r = requests.post(f"{API}/media/upload/initialize", auth=auth(), timeout=60,
                      json={"media_type": "video/mp4", "total_bytes": size, "media_category": "tweet_video"})
    if not r.ok:
        print("video init failed", path, r.status_code, r.text[:500]); sys.exit(1)
    mid = r.json()["data"]["id"]
    with open(path, "rb") as f:
        i = 0
        while True:
            chunk = f.read(4 * 1024 * 1024)
            if not chunk:
                break
            r = requests.post(f"{API}/media/upload/{mid}/append", auth=auth(), timeout=180,
                              data={"segment_index": str(i)}, files={"media": ("chunk", chunk, "application/octet-stream")})
            if not r.ok:
                print("video append failed", i, r.status_code, r.text[:500]); sys.exit(1)
            i += 1
    r = requests.post(f"{API}/media/upload/{mid}/finalize", auth=auth(), timeout=60)
    if not r.ok:
        print("video finalize failed", r.status_code, r.text[:500]); sys.exit(1)
    info = (r.json().get("data") or {}).get("processing_info")
    for _ in range(60):
        if not info or info.get("state") == "succeeded":
            return mid
        if info.get("state") == "failed":
            print("video processing failed", info); sys.exit(1)
        time.sleep(info.get("check_after_secs", 5))
        r = requests.get(f"{API}/media/upload", auth=auth(), timeout=60, params={"command": "STATUS", "media_id": mid})
        info = (r.json().get("data") or {}).get("processing_info") if r.ok else info
    print("video processing timeout"); sys.exit(1)

def due_items():
    now = datetime.datetime.now(datetime.timezone.utc)
    items = []
    for p in sorted(glob.glob("queue/*.json")):
        it = json.load(open(p, encoding="utf-8"))
        if not it.get("approved") or it.get("posted_id"):
            continue
        when = datetime.datetime.fromisoformat(it["when"])
        if when <= now:
            items.append((when, p, it))
    return sorted(items)

def delete_old(path, it):
    """delete_first にある自分の古い投稿を消す(差し替え用)。消えたら deleted_at を書く。すでに無いもの(404)も消えた扱い"""
    for tid in it.get("delete_first", []):
        r = requests.delete(f"{API}/tweets/{tid}", auth=auth(), timeout=60)
        if not (r.ok or r.status_code == 404):
            print("delete failed", tid, r.status_code, r.text[:300]); return False
        print("deleted", tid)
    it["deleted_at"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    json.dump(it, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    return True

def send(path, it):
    if it.get("delete_first") and not it.get("deleted_at"):
        if not delete_old(path, it): return False
    if it.get("video"):
        media_ids = [upload_video(it["video"])]
    else:
        media_ids = [upload(img) for img in it.get("images", [])][:4]
    body = {"text": it["text"]}
    if media_ids:
        body["media"] = {"media_ids": media_ids}
    if it.get("reply_to"):
        body["reply"] = {"in_reply_to_tweet_id": str(it["reply_to"])}
    r = requests.post(f"{API}/tweets", auth=auth(), json=body, timeout=60)
    if not r.ok:
        print("post failed", path, r.status_code, r.text[:500]); return False
    it["posted_id"] = r.json()["data"]["id"]
    it["posted_at"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    json.dump(it, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("posted", path, it["posted_id"])
    self_reply(path, it)
    return True

def resolve_links(text):
    """{post:0001_ep01.json} を、その投稿のURLに置きかえる。まだ出ていない投稿があれば None"""
    import re
    def url(m):
        p = os.path.join("queue", m.group(1))
        pid = json.load(open(p, encoding="utf-8")).get("posted_id") if os.path.exists(p) else None
        if not pid:
            raise KeyError(m.group(1))
        return f"https://x.com/yomigaere_dodo/status/{pid}"
    try:
        return re.sub(r"\{post:([\w.-]+)\}", url, text)
    except KeyError as e:
        print("self_reply skipped: not posted yet", e); return None

def self_reply(path, it):
    """self_reply があれば、出した投稿にぶら下げて『第1話から読む』などの導線を出す。失敗しても本投稿は成功扱い"""
    if not it.get("self_reply") or it.get("self_reply_id"):
        return
    text = resolve_links(it["self_reply"])
    if not text:
        return
    r = requests.post(f"{API}/tweets", auth=auth(), timeout=60,
                      json={"text": text, "reply": {"in_reply_to_tweet_id": str(it["posted_id"])}})
    if not r.ok:
        print("self_reply failed", path, r.status_code, r.text[:300]); return
    it["self_reply_id"] = r.json()["data"]["id"]
    json.dump(it, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("self_reply", path, it["self_reply_id"])

def post():
    items = due_items()
    # 返信(reply_to つき)は、時刻が来たものを1回に10件まで出す
    for _, path, it in [x for x in items if x[2].get("reply_to")][:10]:
        send(path, it)
    # ふつうの投稿は1回に1件だけ
    main = [x for x in items if not x[2].get("reply_to")]
    if not main:
        print("nothing due"); return
    _, path, it = main[0]
    if not send(path, it): sys.exit(1)
    return

if __name__ == "__main__":
    check() if (len(sys.argv) > 1 and sys.argv[1] == "check") else post()
