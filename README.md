# SDG 15: Where is forest still being lost?

An interactive dashboard on forest lost and gained since 1990, and whether protected land goes with less loss. Part of a series with one project for each Sustainable Development Goal.

**Finding.** Uganda has lost 48% of its forest since 1990, while Kenya recovered from a sharp drop and had 5% more in 2025 than in 1990.

![Two charts. Left: Uganda's forest falls steadily to about half its 1990 area, while Kenya's dips around 2015 and recovers. Right: across 158 countries, land protected in 2015 shows no link with forest change afterwards.](results/forest_and_protection.png)

## Open the dashboard

Download the project and open `dashboard/index.html` in a browser. It needs no server and no internet connection. You can:

- guess how much of Uganda's forest is left, then check
- compare any two countries or regions since 1990
- see who lost and gained most, by area or by share
- see whether countries with more protected land lost less forest

## Problem

SDG 15 aims to halt deforestation and protect life on land. This project asks where forest is still being lost, and whether protecting more land goes with losing less.

## Key findings

- Between 1990 and 2025, 84 countries lost forest and 68 gained it. Brazil lost the most by area and China gained the most.
- The world had 819,524 km² less forest in 2023 than in 2000.
- Protecting more land does not go with less forest loss at country level (rank correlation −0.05 across 158 countries). By 2015, 25 countries had protected at least 30% of their land, and 13 of the 25 countries still lost forest afterwards. National totals cannot show what happened inside the protected areas, so this does not mean that protection fails.

## Data and ethics

| Series | World Bank code | Original source |
|---|---|---|
| Forest area, km² | `AG.LND.FRST.K2` | FAO |
| Forest, share of land | `AG.LND.FRST.ZS` | FAO |
| Protected land, share of land | `ER.LND.PTLD.ZS` | Protected Planet (UNEP-WCMC) |

Licence: CC BY 4.0, as stated in the World Bank's record for each series. Download date, web address and checksum for each file are in [`data/sources.json`](data/sources.json).

The data are national and regional totals, with no personal information. Limits to keep in mind:

- Countries report forest area themselves. Methods differ, and a sudden bend can come from a new survey method.
- Forest is surveyed every few years and the years between are filled in.
- Planted forest counts as forest, so a gain in area can hide the loss of older forest.
- Protected land is land with legal status. The data do not show how well it is managed.

## Methods

1. **Change in forest.** Area in 2025 minus area in 1990 (and in 2015), in km² and as a share of the starting area. Rankings by share leave out countries that started with less than 1,000 km².
2. **Protection and loss.** Spearman rank correlation between the share of land protected in 2015 and forest change from 2015 to 2025. Using the earlier protection figure keeps the order right: protection first, change afterwards.
3. **No forecast.** The yearly values between surveys are filled in, so a forecast test on them would look better than it should.

## Reproduce it

Python 3.13.

```
pip install -r requirements.txt
python src/build.py
python src/check.py
```

`build.py` rebuilds every table and the dashboard data from the files in `data/raw`. `check.py` recalculates the published figures with separate code and confirms they match. To refresh the data, run `python src/download_data.py` first; newer files will change the results. [`notebooks/main.ipynb`](notebooks/main.ipynb) walks through the analysis.

## Future improvements

- Use satellite data on tree cover to measure loss inside and outside protected areas.
- Separate natural forest from planted forest.

Author: Clarence Karanja
