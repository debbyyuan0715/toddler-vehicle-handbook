# Buku Panduan Pilihan Lin Benwan — situs statis v1

Bahasa: [English](README.md) · [繁體中文](README.zh-Hant.md) · [Bahasa Indonesia](README.id.md) · [日本語](README.ja.md) · [Português (Brasil)](README.pt-BR.md)

Generator statis yang hanya memakai pustaka standar Python 3. Tidak ada dependensi, tidak ada panggilan jaringan. README ini sendiri tidak menayangkan situs.

```
toddler-vehicle-handbook/
├── site.json                 pengaturan bersama: bahasa, base_path, buku bergambar, URL afiliasi
├── locales/<lang>.json       nama situs, kategori, teks antarmuka, keterangan halaman buku
├── build.py                  generator (build / --prod / new / next / check)
├── assets/                   style.css, calc.js, serta gambar + PDF bersama di picture-books/<slug>/
├── content/
│   ├── PLAN.md               rencana 30 halaman; kolom status todo/done
│   └── <lang>/<category>/<slug>.md
├── README*.md                panduan ini dalam lima bahasa
├── deploy-templates/         alur GitHub Pages (templat yang belum aktif)
└── public/                   keluaran build (diabaikan git, bisa dibangun ulang)
```

Bahasa: `zh-Hant` (bawaan, URL asli), `en`, `id`, `ja`, `pt-BR`.

URL setelah Pages aktif: `https://debbyyuan0715.github.io/toddler-vehicle-handbook/`
Bahasa lain: `/en/`, `/id/`, `/ja/`, `/pt-BR/`.

Gambar buku dan PDF contoh hanya disimpan sekali di `assets/picture-books/`. Generator menulis satu halaman keterangan untuk tiap bahasa dan mengarahkan semua halaman ke berkas bersama itu.

## Menambah satu halaman baru (kelima bahasa)

1. `python3 build.py next` -> mencetak baris `todo` berikutnya di `content/PLAN.md`.
2. `python3 build.py new --category <cat> --slug <slug> --title "<judul>"` -> membuat draf di setiap folder bahasa.
3. Teliti dulu sumber resmi (BSMI, TCC/ttrd.org.tw, Kementerian Kesehatan dan Kesejahteraan, Badan Promosi Kesehatan, CPSC), lalu sumber sekunder yang tepercaya.
   - Setiap angka harus ada di sumber yang tercantum. Jika dua sumber berbeda, tampilkan keduanya dan katakan begitu.
   - Jika sesuatu belum bisa dicek, tulis “belum terverifikasi” — jangan mengisi celah.
   - Jangan mengarang volume pencarian, harga, atau ulasan.
   - Tulis Mandarin Tradisional dulu (kesimpulan dulu, lalu rincian), lalu terjemahkan fakta yang sama ke empat bahasa lain. Nada hangat, lugas, dan singkat.
4. Isi front matter di setiap berkas bahasa: `description`, `updated`, `affiliate`, dan `sources` sebagai `- judul | url | tanggal-baca`. `slug` dan `category` sama di semua bahasa.
5. Ubah `PLAN.md`: setel baris itu ke `done`.
6. `python3 build.py check` (gagal jika sumber kurang, terjemahan kurang, kolom salah, atau masih ada `TODO`), lalu `python3 build.py` dan buka `public/index.html`.
7. Terbitkan hanya setelah hosting disetujui: commit + push ke `main`; alur Pages membangun dengan `--prod`. Perubahan multibahasa ini tidak menayangkan sendiri.

Subset Markdown: `##`/`###`, paragraf, daftar `- `, tabel `|`, kotak `> `, `**tebal**`, `[teks](https://url)`, `[teks](/jalur/situs/)`, dan `{{calc:idr-twd}}` (tidak dipakai di situs ini).

## Kotak afiliasi

`site.json -> affiliates` punya `shopee` dengan `url` kosong. Label ada di tiap berkas locale.
- Build pengembangan: yang kosong tampil sebagai kotak merah putus-putus **[AFFILIATE PLACEHOLDER]**.
- Build `--prod`: yang kosong disembunyikan; yang terisi memakai `rel="sponsored"` dan kalimat pengungkapan.
- Belum ada pendaftaran. Tautan pelacakan ditempel hanya setelah pemilik mendaftar.

## Hosting

Disarankan: GitHub Pages. Jangan taruh situs ini di paket gratis Netlify (berbagi batas kredit dengan proyek lain).
1. Buat atau pertahankan repo publik bernama `toddler-vehicle-handbook`.
2. Dorong folder ini (`public/` diabaikan git; CI yang membangun).
3. `.github/workflows/pages.yml` menjalankan `python3 build.py check && python3 build.py --prod`.
4. Repo Settings -> Pages -> Source = GitHub Actions.
5. Dilayani di `https://debbyyuan0715.github.io/toddler-vehicle-handbook/`.
