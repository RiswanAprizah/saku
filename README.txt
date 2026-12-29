SAKU — Keuangan pribadi

Untuk menjalankan di Mac, buka Terminal di folder Saku. Gunakan Python 3.12–3.14.

python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python manage.py migrate
.venv/bin/python manage.py runserver 127.0.0.1:8765

Buka http://127.0.0.1:8765/daftar/ dan buat akun. Untuk menjalankan
kembali, cukup jalankan baris runserver. Hentikan dengan Ctrl+C.
Nominal ditulis dalam rupiah bulat tanpa titik. Saldo mencakup seluruh
transaksi, termasuk yang bertanggal mendatang. Tanggal awal memakai WIB.

Data berada di folder data/ pada server, bukan di browser atau ZIP.
Cadangkan folder ini saat server berhenti. Jangan bagikan folder tersebut.
Instalasi baru tidak memuat akun atau transaksi dari instalasi lain.

AKSES DARI HP DAN LAPTOP
Gunakan satu server dengan disk persisten. Jangan publikasikan runserver.
Atur SAKU_DATA ke direktori privat di disk itu dan SAKU_HOST ke nama domain
tanpa https:// sebelum migrasi dan saat menjalankan aplikasi. Jika memindahkan
data, salin folder data secara aman saat kedua server mati, lalu jalankan migrate.
Contoh menjalankan satu instans di belakang reverse proxy lokal:

.venv/bin/gunicorn --bind 127.0.0.1:8000 manage:application

Aktifkan HTTPS di proxy, teruskan Host asli, timpa X-Forwarded-Proto dengan
skema aktual, dan batasi percobaan masuk serta pendaftaran. Batasi akses ke
pengguna yang diizinkan karena pendaftaran terbuka.
Atur cadangan berkala. Masuk dengan akun yang sama
di kedua perangkat dan muat ulang untuk melihat transaksi terbaru.
Setelah masuk, pilih Ubah kata sandi di sebelah Keluar. Masukkan kata sandi
lama dan ketik kata sandi baru dua kali. Perangkat lain perlu masuk kembali.

Email pemulihan: siapkan pengirim terverifikasi di Brevo dan tetapkan
BREVO_SENDER serta BREVO_API_KEY di lingkungan server sebelum Django dimuat.
Alternatif di PythonAnywhere: jalankan ~/.virtualenvs/saku/bin/python
setup_email.py dari direktori Saku di Bash pribadi. Berkas privat berada
di ~/.saku-brevo.json, di luar folder aplikasi. Muat ulang situs setelahnya.
Jangan simpan kunci di kode, ZIP, atau chat. Nonaktifkan pelacakan klik
untuk email pemulihan. Akun lama perlu masuk dan memilih Email pemulihan.
Kolom email akun hanya boleh diisi melalui verifikasi kode di Saku.

Jika akun lama terkunci tanpa email (admin PythonAnywhere): verifikasi pemilik melalui
kontak yang sudah dikenal, bukan nama pengguna saja. Di Bash privat:
cd ~/Saku
~/.virtualenvs/saku/bin/python manage.py shell -c "from ledger.recovery import issue_link; issue_link()"
Kirim tautan hanya kepada pemilik lewat jalur pribadi. Berlaku 15 menit
dan tidak dapat digunakan lagi setelah kata sandi berubah.


VISUAL STUDIO CODE
Buka folder ini di VS Code. Tekan F5 dan pilih "Jalankan Saku", lalu buka
http://127.0.0.1:8765/daftar/. Jika folder .venv belum ada, jalankan dulu
Terminal > Run Task > "Saku: siapkan (sekali saja)".

STRUKTUR TAMPILAN
ledger/templates/*.html       HTML (template Django)
ledger/static/saku/css/       CSS: base.css (semua halaman), home.css (beranda),
                              account.css (masuk dan daftar)
ledger/static/saku/js/saku.js JavaScript: konfirmasi sebelum menghapus
Warna utama ada di bagian :root pada base.css.

Untuk hosting, jalankan .venv/bin/python manage.py collectstatic, lalu di tab
Web PythonAnywhere tambahkan Static files: URL /static/ dan direktori
/home/Sakuku2026/Saku/staticfiles. Setelah itu klik Reload.
