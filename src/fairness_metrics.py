"""Metrik keadilan jadwal pemadaman: Gini jam padam dan maksimum beruntun."""
import numpy as np
import pandas as pd


def fairness_metrics(schedule, feeders=None):
    real = schedule[schedule["feeder_id"] != "-"].copy()
    if feeders is not None:
        all_f = feeders.set_index("feeder_id")
        hours = {f: float(real.loc[real.feeder_id == f, "durasi_jam"].sum()) for f in all_f.index}
        customers = {f: float(all_f.loc[f, "customers"]) for f in all_f.index}
        outage_customer_hours = sum(hours[f] * customers[f] for f in hours)
        total_customers = sum(customers.values())
    else:
        hours = real.groupby("feeder_id")["durasi_jam"].sum().to_dict(); customers = {}
        outage_customer_hours = float((real["durasi_jam"] * real["customers"]).sum()); total_customers = float(real["customers"].sum())
    vals = np.array(list(hours.values()), dtype=float)
    # Gini jam padam antar feeder
    if vals.sum() == 0:
        gini = 0.0
    else:
        s = np.sort(vals); n = len(s)
        gini = float((2 * np.sum((np.arange(1, n + 1)) * s) / (n * s.sum())) - (n + 1) / n)
    # maksimum slot beruntun per feeder
    max_consecutive = 0
    for f, g in real.sort_values("slot").groupby("feeder_id"):
        slots = sorted(g["slot"].tolist()); best = cur = 1
        for a, b in zip(slots, slots[1:]):
            cur = cur + 1 if b == a + 1 else 1
            best = max(best, cur)
        max_consecutive = max(max_consecutive, best)
    return {"gini_jam_padam": round(gini, 3), "jam_padam_min_max": [float(vals.min()), float(vals.max())],
            "rata_jam_padam": round(float(vals.mean()), 2), "maks_slot_beruntun": int(max_consecutive),
            "total_customer_hours": round(float(outage_customer_hours), 0),
            "avg_outage_per_customer_jam": round(float(outage_customer_hours / max(total_customers, 1)), 2),
            "jam_padam_per_feeder": {k: v for k, v in hours.items()}}


if __name__ == "__main__":
    from rolling_scheduler import schedule_rolling
    df, feeders, deficit, counts = schedule_rolling()
    print(fairness_metrics(df, feeders))
