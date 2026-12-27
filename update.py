"""Write top3.json: the ten Roblox games with the most players right now, small enough for a SmallTV clock (2 KiB limit)."""
import json, re, sys, textwrap, urllib.request, uuid
from datetime import datetime, timedelta, timezone


def clean(name):
    s = re.sub(r"\[[^\]]*\]|\([^)]*\)", " ", name)
    s = re.sub(r"[^\x20-\x7e]", " ", s).replace("{", "").replace("}", "")
    s = re.sub(r"\s+", " ", s).strip(" -|:")
    return s or re.sub(r"[^\x20-\x7e]", "", name).strip() or "(name n/a)"


def two_lines(name, cols=13):
    lines = textwrap.wrap(name, cols)
    if len(lines) > 2:
        lines = [lines[0], lines[1][:cols - 2].rstrip() + ".."]
    return (lines + [" "])[:2]


def short(n):
    return f"{n / 1e6:.2f}M" if n >= 1e6 else f"{n / 1e3:.0f}K" if n >= 1e3 else str(n)


url = ("https://apis.roblox.com/explore-api/v1/get-sort-content"
       f"?sessionId={uuid.uuid4()}&sortId=top-playing-now&device=computer&country=all")
with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30) as r:
    games = sorted(json.load(r)["games"], key=lambda g: g["playerCount"], reverse=True)
print("all:", json.dumps([g["universeId"] for g in games]))  # the list differs by country; used to choose games.json
games = games[:10]
if len(games) < 10:
    sys.exit("fewer than 10 games in the reply")
out = {"t": datetime.now(timezone(timedelta(hours=9))).strftime("%m/%d %H:%M")}
# i = number of the pre-drawn Korean name on the clock (0 = none), e = English name when there is none
known = json.load(open("games.json"))
for i, g in enumerate(games, 1):
    out[f"a{i}"], out[f"b{i}"] = two_lines(clean(g["name"]))
    out[f"n{i}"] = short(g["playerCount"])
    out[f"i{i}"] = known.index(g["universeId"]) + 1 if g["universeId"] in known else 0
    out[f"e{i}"] = " " if out[f"i{i}"] else clean(g["name"])[:48]
body = json.dumps(out, separators=(",", ":"))
if len(body) > 1900:
    sys.exit("reply too large for the clock")
open("top3.json", "w", encoding="ascii").write(body)
print(body)
