# Saku — Catatan Keuangan Pribadi

Aplikasi web sederhana untuk mencatat **pemasukan** dan **pengeluaran**, melihat ringkasan bulanan, dan memantau saldo. Dibuat dengan Django, HTML, CSS, dan sedikit JavaScript.

🌐 Demo: https://sakuku2026.pythonanywhere.com

![Beranda Saku](docs/beranda.png)

## Fitur

- Akun pribadi: setiap pengguna hanya melihat transaksinya sendiri
- Catat pemasukan dan pengeluaran, lalu lihat per bulan
- Saldo total, selisih bulanan, dan persentase pengeluaran dari pemasukan
- Ubah kata sandi dan pemulihan kata sandi lewat email (Brevo)
- Tampilan responsif untuk HP dan laptop

| Halaman masuk | Tampilan HP |
|---|---|
| ![Masuk](docs/masuk.png) | ![HP](docs/hp.png) |

## Menjalankan di komputer

Butuh Python 3.12 atau lebih baru.

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python manage.py migrate
.venv/bin/python manage.py runserver 127.0.0.1:8765 --insecure
```

Buka http://127.0.0.1:8765/daftar/ lalu buat akun.

Di **Visual Studio Code**: buka folder ini, jalankan *Terminal → Run Task → Saku: siapkan (sekali saja)*, lalu tekan **F5**.

## Struktur

```
ledger/templates/        HTML (template Django)
ledger/static/saku/css/  CSS (base, home, account)
ledger/static/saku/js/   JavaScript
ledger/views.py          Halaman dan logika transaksi
ledger/recovery.py       Pemulihan kata sandi lewat email
settings.py              Pengaturan Django
```

## Tes

```bash
.venv/bin/python manage.py test ledger
```

## Keamanan

Basis data, kunci rahasia Django (`data/`), dan kunci API email (`~/.saku-brevo.json`) **tidak** disimpan di repositori ini. Lihat `README.txt` untuk panduan hosting dan pengaturan email.
