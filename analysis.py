"""Irish outpatient waiting lists, 2026 (NTPF open data).

Independent portfolio exercise on public data. Not employer work.
No personal or patient data: the file is aggregate counts by hospital.

Source: National Treatment Purchase Fund, Open Data, "OP Waiting List by
Hospital 2026" (OpenData_OPNational01_2026.csv),
https://www.ntpf.ie/waiting-list-data/open-data/

Run: python3 analysis.py
Writes: chart.png and the numbers printed to stdout.
"""
import csv
from collections import defaultdict
from datetime import datetime

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

CSV_PATH = "OpenData_OPNational01_2026.csv"


def rows(path=CSV_PATH):
    with open(path, encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def n(value):
    return int((value or "0").replace(",", "").strip() or 0)


def key(date_str):
    return datetime.strptime(date_str, "%d/%m/%Y")


def national(records):
    """Adults only, summed across hospitals, per snapshot."""
    per = defaultdict(lambda: [0, 0, 0])
    for r in records:
        if r["Adult_Child"] != "Adult":
            continue
        d = r["ArchiveDate"]
        per[d][0] += n(r["Total"])
        per[d][1] += n(r["12-18 Months"])
        per[d][2] += n(r["18 Months +"])
    out = []
    for d in sorted(per, key=key):
        total, twelve, eighteen = per[d]
        out.append(
            {
                "date": d,
                "total": total,
                "share_12plus": (twelve + eighteen) / total * 100,
                "share_18plus": eighteen / total * 100,
            }
        )
    return out


def national_bands(records):
    """Adults, national share in each waiting band, per snapshot."""
    per = defaultdict(lambda: defaultdict(int))
    for r in records:
        if r["Adult_Child"] != "Adult":
            continue
        d = r["ArchiveDate"]
        for col in ["0-6 Months", "6-12 Months", "12-18 Months", "18 Months +", "Total"]:
            per[d][col] += n(r[col])
    out = []
    for d in sorted(per, key=key):
        total = per[d]["Total"]
        out.append(
            {
                "date": d,
                "total": total,
                "0-6": per[d]["0-6 Months"] / total * 100,
                "6-12": per[d]["6-12 Months"] / total * 100,
                "12-18": per[d]["12-18 Months"] / total * 100,
                "18+": per[d]["18 Months +"] / total * 100,
            }
        )
    return out


def by_hospital(records):
    """Adults, hospital-level series of the 12+ month share."""
    per = defaultdict(dict)
    for r in records:
        if r["Adult_Child"] != "Adult":
            continue
        total = n(r["Total"])
        twelve = n(r["12-18 Months"]) + n(r["18 Months +"])
        per[r["HospitalName"]][r["ArchiveDate"]] = (total, twelve)
    out = {}
    for hospital, snaps in per.items():
        series = []
        for d in sorted(snaps, key=key):
            total, twelve = snaps[d]
            series.append({"date": d, "total": total, "share_12plus": twelve / total * 100})
        out[hospital] = series
    return out


def main():
    records = rows()
    nat = national(records)
    first, last = nat[0], nat[-1]
    print(f"snapshots: {len(nat)}  ({first['date']} to {last['date']})")
    print(
        f"adults waiting: {first['total']:,} -> {last['total']:,} "
        f"({last['total'] - first['total']:+,})"
    )
    print(
        f"share waiting 12+ months: {first['share_12plus']:.1f}% -> {last['share_12plus']:.1f}%"
    )
    print(f"share waiting 18+ months: {first['share_18plus']:.1f}% -> {last['share_18plus']:.1f}%")

    hosp = by_hospital(records)
    movers = []
    for hospital, series in hosp.items():
        if len(series) < 2 or series[-1]["total"] < 1000:
            continue
        change = series[-1]["share_12plus"] - series[0]["share_12plus"]
        # largest single month-on-month jump, as a share of the total change
        jumps = [
            abs(series[i]["share_12plus"] - series[i - 1]["share_12plus"])
            for i in range(1, len(series))
        ]
        movers.append(
            {
                "hospital": hospital,
                "start": series[0]["share_12plus"],
                "end": series[-1]["share_12plus"],
                "change": change,
                "biggest_jump": max(jumps) if jumps else 0.0,
                "latest_total": series[-1]["total"],
            }
        )
    movers.sort(key=lambda m: -m["change"])
    print("\nhospitals with 1,000+ adults on the latest list, ranked by change in 12+ share:")
    for m in movers[:6] + movers[-3:]:
        print(
            f"  {m['hospital'][:44]:44s} {m['start']:5.1f}% -> {m['end']:5.1f}% "
            f"({m['change']:+5.1f} pp), largest single-month jump {m['biggest_jump']:4.1f} pp"
        )

    print("\nshare by band, adults:")
    bands = national_bands(records)
    for b in bands:
        print(
            f"  {b['date']}  total {b['total']:7,}  0-6 {b['0-6']:.1f}%  6-12 {b['6-12']:.1f}%"
            f"  12-18 {b['12-18']:.1f}%  18+ {b['18+']:.1f}%"
        )

    # Chart: national adults waiting, with the 12+ month share on a second axis.
    dates = [datetime.strptime(r["date"], "%d/%m/%Y") for r in nat]
    totals = [r["total"] / 1000 for r in nat]
    shares = [r["share_12plus"] for r in nat]

    fig, (ax, axb) = plt.subplots(1, 2, figsize=(12, 5))
    ax.bar(dates, totals, width=18, color="#9fb8d4", label="Adults waiting (thousands)")
    ax.set_ylabel("Adults waiting (thousands)")
    ax.set_ylim(0, max(totals) * 1.25)
    ax2 = ax.twinx()
    ax2.plot(dates, shares, color="#b03030", marker="o", linewidth=2,
             label="Waiting 12+ months (%)")
    ax2.set_ylabel("Waiting 12+ months (%)")
    ax2.set_ylim(0, max(shares) * 1.25)
    ax.set_title("Adults on the outpatient list, 2026 (NTPF open data)", fontsize=11)
    fig.autofmt_xdate()
    lines = ax.get_legend_handles_labels()[0] + ax2.get_legend_handles_labels()[0]
    labels = ax.get_legend_handles_labels()[1] + ax2.get_legend_handles_labels()[1]
    ax.legend(lines, labels, loc="upper left", frameon=False, fontsize=9)
    axb.plot(dates, [b["12-18"] for b in bands], color="#b03030", marker="o",
             linewidth=2, label="12-18 months")
    axb.plot(dates, [b["18+"] for b in bands], color="#444444", marker="s",
             linewidth=2, label="18+ months")
    axb.set_ylabel("Share of the adult list (%)")
    axb.set_ylim(0, max(b["12-18"] for b in bands) * 1.4)
    axb.set_title("The middle band grows, the 18+ tail does not", fontsize=11)
    axb.legend(frameon=False, fontsize=9, loc="lower right")
    axb.grid(axis="y", alpha=0.3)
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig("chart.png", dpi=150)
    print("\nwrote chart.png")


if __name__ == "__main__":
    main()
