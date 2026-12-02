# Hamburg After 10 PM

ReDI Data Analytics capstone by Noah Nentwig

How long could someone arriving after 10 p.m. expect to wait for Hamburg’s U3? I compared scheduled departures in direction 0 at Landungsbrücken, Rathaus and Schlump on Wednesday, 25 November 2026 and Saturday, 28 November 2026.

[View the three-page Looker Studio dashboard export](docs/looker-dashboard.pdf)

![Looker Studio chart showing a maximum scheduled wait of 9 minutes on Wednesday and 4 minutes on Saturday at all three stations](docs/dashboard-preview.png)

## Findings

| Measure | Wed, 25 Nov | Sat, 28 Nov |
| --- | ---: | ---: |
| Median wait by station | 2–2.5 min | 2 min |
| Longest wait at each station | 9 min | 4 min |
| Possible arrivals with a wait over 5 min, across all three stations | 43 | 0 |
| Possible arrivals with a wait over 10 min | 0 | 0 |

Schlump on Wednesday had the only median above two minutes. On Wednesday, 36 of the 43 waits over five minutes fell between 23:30 and 23:59. That final half-hour is where I’d look first when reviewing this timetable for longer gaps in scheduled service.

## How I worked

1. **Pandas and Google Colab.** I joined the GTFS trips and stop times, selected one U3 direction and three stops, and applied the weekly calendar and service exceptions. I kept departure times beyond 24:00 on their original service date so that arrivals shortly before midnight could still match a train. [Pandas method notes](docs/pandas-method.pdf)
2. **BigQuery.** I loaded the 197 station-departure records and independently recalculated the wait for every minute from 22:00 to 23:59 at each station and date. I used the earliest qualifying departure at or after each arrival. All 720 possible arrivals matched. [BigQuery method notes](docs/bigquery-method.pdf)
3. **Looker Studio.** I built charts for median waits, longest waits and the half-hour distribution of waits over five minutes.

The comparison assumes that each arrival minute is equally likely. The results describe scheduled service for two evenings, three stations and one direction. Actual waits and passenger arrival patterns would require observed data.

## Reproduce the results from the export

Run `python verify_waits.py` from the repository root with Python 3. The script uses the standard library, reads [the exported departures](data/hvv_departures.csv), checks all six station/date results against [the BigQuery export](data/wait_summary.csv), and prints the half-hour counts for waits over five minutes. It verifies the calculations from the exported departures. The method notes describe the earlier GTFS preparation and BigQuery workflow.

## Data attribution

Source data from Hamburger Verkehrsverbund GmbH, [hvv Fahrplandaten (GTFS), October–December 2026](https://suche.transparenz.hamburg.de/dataset/hvv-fahrplandaten-gtfs-oktober-2026-bis-dezember-2026), published under the [Datenlizenz Deutschland – Namensnennung – Version 2.0](https://www.govdata.de/dl-de/by-2-0). The departure export filters the feed to the selected U3 direction, stations and dates. The summary and dashboard derive from that export. The original feed is available from the source page.
