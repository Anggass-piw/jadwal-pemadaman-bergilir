# jadwal-pemadaman-bergilir

Penjadwalan pemadaman listrik bergilir dengan MILP bergulir (PuLP): alokasi defisit beban per slot waktu, prioritaskan beban kritis, metrik keadilan, dan ekspor jadwal.

## Struktur Proyek

```
jadwal-pemadaman-bergilir/
├── .gitignore
├── requirements.txt
├── data/
│   ├── feeders.csv
│   ├── load_deficit.json
├── src/
│   ├── export_table.py
│   ├── fairness_metrics.py
│   ├── rolling_scheduler.py
```

## Cara Menjalankan

```bash
pip install -r requirements.txt
python src/rolling_scheduler.py
python src/fairness_metrics.py
python src/export_table.py
```

Jadwal tersimpan di `jadwal_pemadaman.csv`.

## Catatan Data

Data di folder `data/` adalah data sintetis/contoh yang dihasilkan dengan seed tetap
agar proyek dapat dijalankan langsung. Ganti dengan data asli (BMKG, BPS, OpenStreetMap,
dsb.) dengan skema kolom yang sama.

## Lisensi

MIT
