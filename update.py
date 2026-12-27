"""Write top3.json: the three Roblox games with the most players right now, small enough for a SmallTV clock (2 KiB limit)."""
import json, re, sys, textwrap, urllib.request, uuid
from datetime import datetime, timedelta, timezone


def clean(name):
    s = re.sub(r"\[[^\]]*\]|\([^)]*\)", " ", name)
    s = re.sub(r"[^\x20-\x7e]", " ", s).replace("{", "").replace("}", "")
    s = re.sub(r"\s+", " ", s).strip(" -|:")
    return s or re.sub(r"[^\x20-\x7e]", "", name).strip() or "(name n/a)"


def fit(name):
    for size in (32, 24, 16):
        cols = 236 // -(-size * 6 // 8)
        lines = textwrap.wrap(name, cols, break_long_words=(size == 16))
        if len(lines) <= 3 and all(len(x) <= cols for x in lines):
            break
    return size, lines[:3]


def short(n):
    return f"{n / 1e6:.2f}M" if n >= 1e6 else f"{n / 1e3:.0f}K" if n >= 1e3 else str(n)


def entry(game):
    size, lines = fit(clean(game["name"]))
    e = {"n": short(game["playerCount"]), "s": size}
    for m in range(3):
        used = m < len(lines)
        e["abc"[m]] = lines[m] if used else " "
        e["xyz"[m]] = 135 + round((m - (len(lines) - 1) / 2) * (size + 4)) if used else 135
    return e


url = ("https://apis.roblox.com/explore-api/v1/get-sort-content"
       f"?sessionId={uuid.uuid4()}&sortId=top-playing-now&device=computer&country=all")
with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30) as r:
    games = sorted(json.load(r)["games"], key=lambda g: g["playerCount"], reverse=True)[:3]
if len(games) < 3:
    sys.exit("fewer than 3 games in the reply")
out = {"t": datetime.now(timezone(timedelta(hours=9))).strftime("%m/%d %H:%M")}
out.update({f"r{i}": entry(g) for i, g in enumerate(games, 1)})
body = json.dumps(out, separators=(",", ":"))
if len(body) > 1900:
    sys.exit("reply too large for the clock")
open("top3.json", "w", encoding="ascii").write(body)
print(body)
