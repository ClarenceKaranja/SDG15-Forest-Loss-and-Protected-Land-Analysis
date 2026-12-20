"""Check the published figures against the raw files, without using build.py.

Run:  python src/check.py
"""
import sys
from statistics import correlation

from checklib import expect, finish, headline, opening, read, series_match, text

CODES = {"area": "AG.LND.FRST.K2", "share": "AG.LND.FRST.ZS", "protected": "ER.LND.PTLD.ZS"}


def ranks(values):
    """Average ranks, as Spearman's correlation needs."""
    order = sorted(values)
    return [order.index(v) + (order.count(v) - 1) / 2 for v in values]


def main():
    """Run every check."""
    head, data = opening()
    raw = {key: read(code) for key, code in CODES.items()}
    area, guarded, real = raw["area"], raw["protected"], list(data["countries"])
    expect(not set(real) & {"WLD", "SSF", "EUU", "HIC", "AFE"}, "no regional totals are counted as countries")

    for since, shown in data["changes"].items():
        start = int(since)
        both = [c for c in real if start in area.get(c, {}) and 2025 in area.get(c, {})]
        off = [c for c in both if abs(area[c][2025] - area[c][start] - shown[c][1]) > 0.051
               or (area[c][start] > 0 and abs(100 * (area[c][2025] / area[c][start] - 1) - shown[c][2]) > 0.051)]
        expect(not off and set(both) == set(shown), f"forest change since {since} matches for {len(both)} countries")

    moved = {c: area[c][2025] - area[c][1990] for c in data["changes"]["1990"]}
    pairs = {c: (guarded[c][2015], 100 * (area[c][2025] / area[c][2015] - 1)) for c in real
             if area.get(c, {}).get(2015, 0) >= data["smallest"] and 2025 in area[c]
             and {2015, 2025} <= set(guarded.get(c, {})) and max(raw["share"].get(c, {0: 0})) >= 2024}
    expect(set(pairs) == set(data["protection"]), f"the same {len(pairs)} countries are compared on protection")
    wide = [p for p in pairs.values() if p[0] >= 30]
    kenya, uganda, world = area["KEN"], area["UGA"], area["WLD"]
    low, end = min(kenya, key=kenya.get), max(world)
    headline(head, {
        "last": max(kenya), "recent": 2015, "kenya_first": kenya[1990], "kenya_low_year": low, "kenya_low": kenya[low],
        "kenya_last": kenya[2025], "kenya_change": 100 * (kenya[2025] / kenya[1990] - 1),
        "uganda_first": uganda[1990], "uganda_last": uganda[2025], "uganda_lost": 100 * (1 - uganda[2025] / uganda[1990]),
        "world_2000": world[2000], "world_last_year": end, "world_last": world[end],
        "countries": len(moved), "lost": sum(v < 0 for v in moved.values()), "gained": sum(v > 0 for v in moved.values()),
        "compared": len(pairs), "link": correlation(ranks([p[0] for p in pairs.values()]), ranks([p[1] for p in pairs.values()])),
        "wide": len(wide), "wide_lost": sum(p[1] < 0 for p in wide), "protected_world": guarded["WLD"][2025],
    }, {k: 0.51 for k in ("kenya_first", "kenya_low", "kenya_last", "kenya_change", "uganda_first", "uganda_last", "uganda_lost", "world_2000", "world_last")} | {"link": 0.0051})
    series_match(data, raw)

    claim = (f"Uganda has lost {head['uganda_lost']}% of its forest since 1990, while Kenya recovered from a sharp drop "
             f"and had {head['kenya_change']}% more in {head['last']} than in 1990.")
    for path in ("dashboard/index.html", "README.md"):
        expect(claim in text(path), f"{path} states the computed finding")
        expect(f"{head['lost']} countries lost forest and {head['gained']} gained it" in text(path), f"{path} states the computed counts")
    expect(f"{head['world_2000'] - head['world_last']:,} km²" in text("README.md"), "README states the computed world loss")
    expect(f"{head['wide_lost']} of the {head['wide']} countries" in text("README.md"), "README states the computed protection figures")
    return finish()


if __name__ == "__main__":
    sys.exit(main())
