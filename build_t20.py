"""Convert Cricsheet T20 international JSON files into a batter-innings table.

Usage: unzip t20s_json.zip into a folder called t20/ next to this script, then run
    python build_t20.py
which writes t20i_batter_innings.csv.
"""
import json, glob, os
import pandas as pd

rows = []
for f in glob.glob("t20/*.json"):
    d = json.load(open(f))
    info = d["info"]
    if info.get("gender") != "male" or info.get("team_type") != "international":
        continue
    reg = info["registry"]["people"]
    mid = os.path.basename(f).replace(".json", "")
    teams = info["teams"]
    for inn_no, inn in enumerate(d["innings"], start=1):
        if inn.get("super_over"):
            continue
        team = inn["team"]
        opp = [t for t in teams if t != team][0]
        stats, order, out = {}, [], set()
        for ov in inn["overs"]:
            for dl in ov["deliveries"]:
                b, ns = dl["batter"], dl["non_striker"]
                for p in (b, ns):
                    if p not in order:
                        order.append(p)
                s = stats.setdefault(b, {"runs": 0, "balls": 0, "fours": 0, "sixes": 0})
                ex = dl.get("extras", {})
                s["runs"] += dl["runs"]["batter"]
                if "wides" not in ex:
                    s["balls"] += 1
                if dl["runs"]["batter"] == 4 and not dl["runs"].get("non_boundary"):
                    s["fours"] += 1
                if dl["runs"]["batter"] == 6:
                    s["sixes"] += 1
                for w in dl.get("wickets", []):
                    out.add(w["player_out"])
        for p, s in stats.items():
            rows.append(dict(match_id=mid, date=info["dates"][0], venue=info.get("venue"),
                             city=info.get("city"), batter_id=reg[p], batter=p, team=team, opposition=opp,
                             innings_no=inn_no, bat_pos=order.index(p) + 1,
                             runs=s["runs"], balls=s["balls"], fours=s["fours"],
                             sixes=s["sixes"], dismissed=int(p in out),
                             toss_winner=info.get("toss", {}).get("winner"),
                             toss_decision=info.get("toss", {}).get("decision")))
        # non-strikers dismissed (run out) without facing a ball
        for p in out:
            if p not in stats:
                rows.append(dict(match_id=mid, date=info["dates"][0], venue=info.get("venue"),
                                 city=info.get("city"), batter_id=reg[p], batter=p, team=team, opposition=opp,
                                 innings_no=inn_no, bat_pos=order.index(p) + 1,
                                 runs=0, balls=0, fours=0, sixes=0, dismissed=1,
                                 toss_winner=info.get("toss", {}).get("winner"),
                                 toss_decision=info.get("toss", {}).get("decision")))

df = pd.DataFrame(rows)
df["date"] = pd.to_datetime(df["date"])
df = df.sort_values(["date", "match_id", "innings_no", "bat_pos"]).reset_index(drop=True)
df.to_csv("t20i_batter_innings.csv", index=False)
print(df.shape)
print(df["date"].min(), df["date"].max(), df["match_id"].nunique(), "matches", df["batter_id"].nunique(), "batters;", df["batter"].nunique(), "names")
print(df.isnull().sum()[lambda s: s > 0])
print(df["runs"].describe())
print(df["dismissed"].mean())
n = df.groupby("batter").size()
for k in (10, 15, 20, 30):
    print(k, (n >= k).sum(), "batters;", df[df.batter.isin(n[n >= k].index)].shape[0], "rows")
print(df.groupby(df.date.dt.year).size())
print(df.head())
