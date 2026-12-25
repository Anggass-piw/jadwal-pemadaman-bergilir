# jadwal-pemadaman-bergilir

![Language](https://img.shields.io/badge/Language-Python-3776AB?style=flat-square)
![Category](https://img.shields.io/badge/Domain-Energi%20%26%20Air-F59E0B?style=flat-square)
![Portfolio](https://img.shields.io/badge/Portfolio-Indonesia%20Applied%20Math-0F172A?style=flat-square)

Penjadwalan pemadaman listrik bergilir dengan MILP bergulir (PuLP): alokasi defisit beban per slot waktu, prioritaskan beban kritis, metrik keadilan, dan ekspor jadwal.

![Preview jadwal-pemadaman-bergilir](assets/preview.png)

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

---

> Bagian dari portofolio **100 Proyek Matematika Terapan & Pemodelan Data Indonesia** oleh [@Anggass-piw](https://github.com/Anggass-piw).
