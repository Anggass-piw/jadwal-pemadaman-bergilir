"""Ekspor jadwal pemadaman bergilir dan ringkasan keadilan."""
from pathlib import Path
import pandas as pd
from rolling_scheduler import schedule_rolling, load_data
from fairness_metrics import fairness_metrics

ROOT = Path(__file__).resolve().parents[1]


def export(out=ROOT / "jadwal_pemadaman.csv"):
    schedule, feeders, deficit, counts = schedule_rolling()
    schedule.to_csv(out, index=False)
    fm = fairness_metrics(schedule, feeders)
    return schedule, fm, out, deficit


if __name__ == "__main__":
    schedule, fm, out, deficit = export()
    real = schedule[schedule["feeder_id"] != "-"]
    print("JADWAL PEMADAMAN BERGILIR - defisit", deficit.get("deficit_mw"), "MW,", int(deficit.get("jumlah_pelanggan_terdampak", 0)), "pelanggan terdampak")
    for slot, g in real.groupby("slot"):
        total_mw = g["shed_mw"].sum(); total_cust = g["customers"].sum()
        print(f"  Slot {slot} ({g['waktu'].iloc[0]}): {', '.join(g['feeder_id'] + ' ' + g['name'])} | {total_mw:.1f} MW | {total_cust:,} pelanggan".replace(",", "."))
    print("keadilan:", {k: v for k, v in fm.items() if k != "jam_padam_per_feeder"})
    print("file:", out)
