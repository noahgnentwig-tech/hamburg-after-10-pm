"""Verify the Hamburg After 10 PM results from the cleaned departure export."""

from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from pathlib import Path
from statistics import median


DATA = Path(__file__).resolve().parent / "data"
FIRST_ARRIVAL = 22 * 3600
END_OF_WINDOW = 24 * 3600


def read_rows(filename):
    with (DATA / filename).open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def main():
    departures = defaultdict(list)
    for row in read_rows("hvv_departures.csv"):
        key = (row["station"], row["service_date"])
        departures[key].append(int(row["departure_seconds"]))

    expected = {}
    for row in read_rows("wait_summary.csv"):
        key = (row["station"], row["service_date"])
        expected[key] = (
            int(row["matched_arrivals"]),
            float(row["median_wait_minutes"]),
            float(row["longest_wait_minutes"]),
            float(row["pct_over_10_minutes"]),
        )

    if departures.keys() != expected.keys():
        raise ValueError("The departure and summary exports cover different station/date pairs.")

    longer_waits = Counter()
    matched_arrivals = 0
    for (station, service_date), times in sorted(departures.items()):
        times.sort()
        waits = []
        for arrival in range(FIRST_ARRIVAL, END_OF_WINDOW, 60):
            index = bisect_left(times, arrival)
            if index == len(times):
                raise ValueError(f"No next departure for {station}, {service_date}, {arrival}s.")
            wait = (times[index] - arrival) / 60
            waits.append(wait)
            if wait > 5:
                longer_waits[service_date, arrival // 1800] += 1

        share_over_10 = 100 * sum(wait > 10 for wait in waits) / len(waits)
        actual = (len(waits), median(waits), max(waits), share_over_10)
        if actual != expected[station, service_date]:
            raise ValueError(f"Summary mismatch for {station}, {service_date}: {actual}")
        matched_arrivals += len(waits)
        print(f"{service_date}  {station}  median {actual[1]:g} min, max {actual[2]:g} min")

    print(f"\nVerified {matched_arrivals} arrivals across {len(expected)} station/date pairs.")
    print("Arrivals with waits over five minutes (all three stations)")
    dates = sorted({service_date for _, service_date in departures})
    for start in range(FIRST_ARRIVAL, END_OF_WINDOW, 1800):
        time_label = f"{start // 3600:02d}:{start % 3600 // 60:02d}"
        counts = ", ".join(f"{date}: {longer_waits[date, start // 1800]}" for date in dates)
        print(f"{time_label}  {counts}")


if __name__ == "__main__":
    main()
