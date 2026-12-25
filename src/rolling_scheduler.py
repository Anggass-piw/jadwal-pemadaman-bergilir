"""Penjadwalan pemadaman bergilir (rolling blackout) dengan MILP bergulir."""
import json
from pathlib import Path
import pandas as pd
import pulp

ROOT = Path(__file__).resolve().parents[1]
SLOT_HOURS = 4


def load_data():
    feeders = pd.read_csv(ROOT / "data/feeders.csv")
    deficit = json.loads((ROOT / "data/load_deficit.json").read_text())
    return feeders, deficit


def schedule_rolling(n_slots=6, max_outages_per_day=2, fairness_weight=3.0):
    feeders, deficit = load_data()
    feeders["shed_capacity_mw"] = (feeders["capacity_mw"] - feeders["critical_load_mw"]).clip(lower=0)
    target_mw = float(deficit["deficit_mw_by_slot"][0]) if isinstance(deficit["deficit_mw_by_slot"], list) else float(deficit["deficit_mw"])
    slots = [f"S{i+1} ({i*SLOT_HOURS:02d}.00-{(i+1)*SLOT_HOURS:02d}.00)" for i in range(n_slots)]
    counts = {f: 0 for f in feeders["feeder_id"]}
    rows = []
    for s_idx, slot in enumerate(slots):
        need = float(deficit["deficit_mw_by_slot"][s_idx]) if isinstance(deficit["deficit_mw_by_slot"], list) else target_mw
        prob = pulp.LpProblem(f"rolling_{s_idx}", pulp.LpMinimize)
        x = {f: pulp.LpVariable(f"padam_{f}", cat="Binary") for f in feeders["feeder_id"]}
        # biaya: pelanggan terdampak x bobot keadilan (yang sering padam lebih mahal) + penalti kelebihan beban
        cost = []
        for _, r in feeders.iterrows():
            f = r["feeder_id"]
            weight = 1.0 + fairness_weight * counts[f]
            cost.append(x[f] * r["customers"] * weight / 1000.0)
        excess = pulp.LpVariable("kelebihan_mw", lowBound=0)
        prob += pulp.lpSum(cost) + excess * 1e6
        prob += pulp.lpSum(feeders.loc[i, "shed_capacity_mw"] * x[feeders.loc[i, "feeder_id"]] for i in feeders.index) >= need
        prob += pulp.lpSum(feeders.loc[i, "shed_capacity_mw"] * x[feeders.loc[i, "feeder_id"]] for i in feeders.index) - excess <= need + 1.0
        for _, r in feeders.iterrows():
            if counts[r["feeder_id"]] >= max_outages_per_day:
                prob += x[r["feeder_id"]] == 0
        prob += pulp.lpSum(x[f] for f in feeders["feeder_id"]) <= len(feeders) - 2  # jangan padamkan hampir semua
        prob.solve(pulp.PULP_CBC_CMD(msg=False))
        shed = []
        for _, r in feeders.iterrows():
            f = r["feeder_id"]
            if pulp.value(x[f]) and pulp.value(x[f]) > 0.5:
                counts[f] += 1
                shed.append(f)
                rows.append({"slot": s_idx + 1, "waktu": slot, "feeder_id": f, "name": r["name"], "substation": r["substation"],
                             "shed_mw": round(float(r["shed_capacity_mw"]), 2), "customers": int(r["customers"]),
                             "area_type": r["area_type"], "durasi_jam": SLOT_HOURS})
        rows.append({"slot": s_idx + 1, "waktu": slot, "feeder_id": "-", "name": f"TOTAL (kebutuhan {need} MW)",
                     "substation": "-", "shed_mw": round(float(sum(feeders.loc[feeders.feeder_id == f, "shed_capacity_mw"].sum() for f in shed)), 2),
                     "customers": int(feeders.loc[feeders.feeder_id.isin(shed), "customers"].sum()), "area_type": "-", "durasi_jam": SLOT_HOURS})
    return pd.DataFrame(rows), feeders, deficit, counts


if __name__ == "__main__":
    df, feeders, deficit, counts = schedule_rolling()
    print(df[df.feeder_id != "-"][["slot", "feeder_id", "name", "shed_mw", "customers"]].head(12).to_string(index=False))
    print("frekuensi padam per feeder:", counts)
