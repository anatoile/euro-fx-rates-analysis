# Euro FX Rates Analysis

This project looks at how the euro moved against the dollar and the pound in 2026. It pulls the ECB reference rates from the [Frankfurter API](https://frankfurter.dev), stores them, and turns them into a few statistics and charts.

The default period runs from 1 January to 1 September 2026, which gives 171 trading days.

![EUR/USD and EUR/GBP with 7-day moving average](graphiques/evolution.png)

## Results

| | EUR/USD | EUR/GBP |
|---|---|---|
| First rate (31 Dec 2025) | 1.1750 | 0.8726 |
| Last rate (1 Sep 2026) | 1.1590 | 0.85655 |
| Change over the period | -1.36% | -1.84% |
| Average | 1.1624 | 0.8640 |
| High | 1.1974 (28 Jan) | 0.8763 (27 Feb) |
| Low | 1.1340 (24 Jun) | 0.84873 (16 Jul) |
| Annualised volatility | 5.8% | 3.1% |
| Maximum drawdown | -5.3% | -3.1% |

The euro ended the period slightly weaker against both currencies, but the two paths look nothing alike. Against the dollar it peaked at the end of January, fell more than 5% from that high by late June and then recovered some ground in August. Against the pound it drifted down much more quietly.

That shows up in the volatility: EUR/USD moved almost twice as much as EUR/GBP. It makes sense, since the UK and the euro area are closely linked economies, while EUR/USD reacts to any gap between what the ECB and the Fed are doing.

The other interesting point is that the daily moves of the two pairs are almost unrelated (correlation of 0.05). A day when the euro rises against the dollar tells you close to nothing about what it does against the pound.

![Both pairs rebased to 100](graphiques/base_100.png)

![Distribution of daily changes](graphiques/rendements.png)

## How to run it

```bash
git clone https://github.com/anatoile/euro-fx-rates-analysis.git
cd euro-fx-rates-analysis
pip install -r requirements.txt

python main.py tout          # fetch the data, print the analysis, draw the charts
```

Each step can also be run on its own, and you can pick another period or other currencies:

```bash
python main.py recuperer --debut 2025-01-01 --fin 2025-12-31 --devises USD GBP JPY
python main.py analyser
python main.py graphiques
```

The API response is cached in `donnees/cache/`, so if the API is down or you are offline, the program falls back on the last saved response. Add `--forcer` to call the API again anyway. Every run is logged to `logs/projet.log`.

The code, comments and terminal output are in French, as I wrote it for a French course.

## Project structure

```
main.py                    command-line tool (argparse)
taux_change/
    api.py                 HTTP call (urllib), error handling, logging, JSON cache
    donnees.py             JSON to pandas DataFrame, CSV, business-day calendar
    serie.py               SerieTaux class: statistics and risk measures
    graphiques.py          matplotlib charts
donnees/
    cache/                 raw API response
    taux.csv               cleaned rates, one column per currency
graphiques/                generated charts
```

## A few methodological choices

The ECB does not publish rates on public holidays (1 January, Good Friday, Easter Monday, 1 May). For the monthly averages I put the series on a business-day calendar and fill those days with the last known rate, which amounts to assuming the rate did not move. For the statistics and the volatility I only use days with an actual fixing, otherwise the filled days would add fake zero changes.

Annualised volatility is the standard deviation of daily changes multiplied by √252, roughly the number of trading days in a year. This assumes daily changes are independent from one day to the next.

Maximum drawdown is the largest fall from a previous high. It is the worst loss someone would have taken by buying at the wrong moment.

The two pairs trade at very different levels (around 1.16 and 0.86), so I rebased both to 100 on the first day to compare how they moved on a single chart.

## Background

This started as a group project in the Python course of the Magistère Banque Finance Assurance at Université Paris-Dauphine, which I did with Léopold, Eliott and Robin over several sessions. This repository is my own version: I brought the code together into one tool and added the risk measures (volatility, drawdown, correlation) and the base-100 comparison.

Built with Python, pandas, NumPy, matplotlib, urllib, argparse and logging.
