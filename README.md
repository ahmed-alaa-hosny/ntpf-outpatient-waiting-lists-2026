# Irish outpatient waiting lists, 2026: the middle of the list is growing, not the tail

Independent portfolio exercise on public data. Not employer work. No patient or personal data: the source is aggregate counts by hospital.

**Question.** Ireland's inpatient and day-case lists are covered elsewhere in this portfolio. The outpatient list is the bigger one, roughly six times the size, and is rarely looked at the same way. So: how did it move in 2026, and where inside the list is the movement?

**Source.** National Treatment Purchase Fund (NTPF), Open Data, "OP Waiting List by Hospital 2026", file `OpenData_OPNational01_2026.csv`, included here unchanged, downloaded from https://www.ntpf.ie/waiting-list-data/open-data/. Eleven monthly snapshots, 29 January to 26 November 2026, adults and children separately, by hospital. Adults only in this analysis.

**Method.** Read the CSV with the standard library, sum the bands per snapshot, and express each band as a share of the adult total. For hospitals, compute the 12+ month share (12-18 months plus 18 months and over, divided by total) at the first and last snapshot, keep hospitals with at least 1,000 adults on the latest list, and also compute the largest single month-on-month jump in that share, so a one-off re-coding can be told apart from a drift. `python3 analysis.py` regenerates every number below and `chart.png`.

**What the data shows, adults.**

- Waiting: 560,219 on 29 January, 628,909 on 26 November. Up 68,690, about 12%.
- Waiting 12 months or more: 16.7% to 18.3% of the list.
- Waiting 18 months or more: 7.8% at both ends of the year.
- The 12-18 month band: 8.9% to 10.5%. The 6-12 month band: 25.1% to 23.9%.

So the list got longer and the middle band thickened, while the 18+ tail stayed where it was. The growth is in people who have been waiting between one and one and a half years, not in the very long waits.

**Hospitals, adults, 1,000+ on the latest list.** Largest rises in the 12+ share: Midland Regional Hospital Tullamore 5.6% to 18.7% (+13.1 points), National Maternity Hospital Holles Street 4.4% to 17.2% (+12.8), Royal Victoria Eye and Ear 22.3% to 33.8% (+11.4), Our Lady's Hospital Navan 6.4% to 13.5% (+7.1), St John's Limerick 6.5% to 12.3% (+5.7), Naas General 19.0% to 24.6% (+5.6). Largest falls: National Orthopaedic Hospital Cappagh 30.8% to 14.2% (-16.6), Mallow General 18.1% to 7.1% (-11.0), South Infirmary Victoria 28.0% to 21.5% (-6.5).

**Caveat, stated plainly.** NTPF publishes how many people are waiting, not what was done for them. It collects no activity data, so a falling share cannot be attributed to treatment rather than to a list being validated, de-duplicated or re-coded. I checked whether the two large falls are a single step, which would point at re-coding: they are not. Cappagh's largest single-month jump is 3.8 points against a 16.6-point fall over ten months, and Mallow's is 4.0 against 11.0, so both are gradual and consistent with months of list work. That does not prove clinical improvement either. The honest reading is that the direction is real in the data and the cause is not in the data.

Two smaller limits: hospitals with fewer than 20 people in a category are aggregated by NTPF under a "Small Volume" heading, and the child and adult lists are reported separately, so neither is comparable with the other.

**Files.** `analysis.py` (analysis and chart), `chart.png`, `OpenData_OPNational01_2026.csv` (source file as downloaded, unedited).
