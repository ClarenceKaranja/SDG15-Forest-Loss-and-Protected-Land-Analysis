"""Turn the raw World Bank files into the results tables and the dashboard data.

Run from anywhere:  python src/build.py
"""
import json

import pandas as pd

import worldbank as wb

MEASURES = {"area": "AG.LND.FRST.K2", "share": "AG.LND.FRST.ZS", "protected": "ER.LND.PTLD.ZS"}
FIRST, RECENT, LAST = 1990, 2015, 2025
SMALLEST = 1000            # km2 of forest in the starting year; percentages mislead below this


def change(area, people, start):
    """Forest gained or lost between two years, in km2 and as a share of the starting area."""
    table = pd.DataFrame({"start": area[start], "end": area[LAST]}).reindex(people.index).dropna()
    table.insert(0, "country", people["name"])
    table["km2"] = table["end"] - table["start"]
    table["percent"] = 100 * table["km2"] / table["start"].where(table["start"] > 0)
    return table


def compare_protection(recent, share, protected):
    """Protected land ten years ago beside forest change since, so that protection comes first."""
    table = recent[recent["start"] >= SMALLEST][["country", "percent"]].copy()
    table["protected_then"] = protected[RECENT]
    table["protected_now"] = protected[LAST]
    table["forest_share"] = share[share.columns[share.notna().sum() > 100].max()]
    return table.dropna()


def main():
    """Build everything."""
    data = {key: wb.load(code) for key, code in MEASURES.items()}
    people = wb.countries(MEASURES["area"])
    since = {str(y): change(data["area"], people, y) for y in (FIRST, RECENT)}
    compared = compare_protection(since[str(RECENT)], data["share"], data["protected"])
    kenya, uganda, world = (data["area"].loc[c].dropna() for c in ("KEN", "UGA", "WLD"))
    long, wide = since[str(FIRST)], compared["protected_then"] >= 30
    head = {
        "last": LAST, "recent": RECENT,
        "kenya_first": round(kenya[FIRST]), "kenya_low_year": int(kenya.idxmin()), "kenya_low": round(kenya.min()),
        "kenya_last": round(kenya[LAST]), "kenya_change": round(float(long.loc["KEN", "percent"])),
        "uganda_first": round(uganda[FIRST]), "uganda_last": round(uganda[LAST]), "uganda_lost": round(-float(long.loc["UGA", "percent"])),
        "world_2000": round(world[2000]), "world_last_year": int(world.index.max()), "world_last": round(world.iloc[-1]),
        "countries": len(long), "lost": int((long["km2"] < 0).sum()), "gained": int((long["km2"] > 0).sum()),
        "compared": len(compared), "link": round(float(compared["protected_then"].corr(compared["percent"], method="spearman")), 2),
        "wide": int(wide.sum()), "wide_lost": int((compared["percent"][wide] < 0).sum()),
        "protected_world": round(float(data["protected"].loc["WLD", LAST]), 1),
    }

    keep = [*people.index, *wb.REGIONS]
    series = pd.concat(
        [table.loc[table.index.isin(keep)].rename_axis("code").reset_index()
         .melt("code", var_name="year", value_name="value").dropna().assign(measure=key) for key, table in data.items()])
    series["value"] = series["value"].round(1)
    series = series.sort_values(["measure", "code", "year"])[["measure", "code", "year", "value"]]
    changes = pd.concat([t.assign(since=int(y)) for y, t in since.items()]).round(1).rename_axis("code").reset_index()

    wb.write_table("measures", series)
    wb.write_table("changes", changes)
    wb.write_table("protection", compared.round(1).rename_axis("code").reset_index())
    wb.write_json(wb.ROOT / "results" / "headline.json", head)

    nested = {}
    for (code, key), part in series.groupby(["code", "measure"]):
        nested.setdefault(code, {})[key] = part[["year", "value"]].to_numpy().tolist()
    wb.write_dashboard({
        "goal": 15, "head": head, "smallest": SMALLEST,
        "regions": {c: {"name": n, "s": nested[c]} for c, n in wb.REGIONS.items()},
        "countries": {c: {"name": r["name"], "region": r["region"], "s": nested.get(c, {})} for c, r in people.iterrows()},
        "changes": {y: {c: [round(r["start"], 1), round(r["km2"], 1), None if pd.isna(r["percent"]) else round(r["percent"], 1)]
                        for c, r in t.iterrows()} for y, t in since.items()},
        "protection": {c: [round(r["protected_then"], 1), round(r["protected_now"], 1), round(r["percent"], 1)] for c, r in compared.iterrows()},
    })
    print(json.dumps(head, indent=2))
    return compared, since


if __name__ == "__main__":
    main()
