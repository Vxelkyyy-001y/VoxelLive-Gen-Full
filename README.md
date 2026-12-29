# VoxelLive 4.0.1 — Android + Windows Desktop

Satu repository menghasilkan dua aplikasi terpisah: **VoxelLive Android (APK)** dan **VoxelLive Windows Desktop (EXE)**. Windows Bridge lama sudah dikeluarkan. Fitur lain dari source 3.3.1 dipertahankan sejauh tetap relevan, termasuk Gift Catalog, Gift Rules, Follow Mapping, Preset Manager, LIVE Auto Connect, Real Chat, notifikasi Finity, dan Minecraft WebSocket.

## Struktur aplikasi

- `android.yml` membangun APK Android.
- `windows.yml` membangun EXE Windows.
- `app/src/main/python/event_system.py` menambahkan pengaturan Like/Share, penyimpanan Follow/Share, dan pemrosesan placeholder baru.
- `windows/desktop_app.py` menjalankan backend yang sama pada Windows dan menampilkan dashboard di jendela aplikasi desktop tertanam (WebView2), bukan browser eksternal.
- `app/src/main/assets/voxel_payload/app.imy` memuat backend legacy dan aset dashboard yang dipertahankan.

**Catatan UI Windows:** EXE membuka jendela aplikasi VoxelLive sendiri menggunakan pywebview + Microsoft Edge WebView2. Browser eksternal tidak dibuka. Microsoft Edge WebView2 Runtime perlu tersedia di Windows.

## Koneksi Minecraft

### VoxelLive Android

VoxelLive dan Minecraft berjalan pada HP yang sama. Setelah VoxelLive aktif, jalankan di chat Minecraft:

```mcfunction
/connect ws://127.0.0.1:6464
```

### VoxelLive Windows

VoxelLive berjalan di laptop Windows dan menjalankan WebSocket Server pada alamat LAN laptop, port `6464`. Minecraft tetap dimainkan di HP. Laptop dan HP harus berada di Wi-Fi/LAN yang sama. Dashboard Windows menampilkan alamat `/connect` yang sesuai, misalnya:

```mcfunction
/connect ws://192.168.1.5:6464
```

IP tersebut hanya contoh; gunakan alamat yang ditampilkan aplikasi. Windows Firewall harus mengizinkan VoxelLive pada jaringan Private. Jangan membuka atau meneruskan port `6464` ke internet publik.

## Event Rules 4.0.1

Follow, Like, dan Share memiliki satu tombol **Save Event Settings** bersama. Pengaturan ketiganya disimpan dari satu tindakan; tombol Test Follow serta tombol Clear Follow/Share History tetap terpisah karena merupakan tindakan uji/hapus riwayat.

Menu Gift mencakup empat jenis event:

- **Gift:** Gift Catalog dan Gift Rules lama tetap digunakan.
- **Follow:** tetap memakai Follow Mapping lama dan memiliki pilihan penyimpanan `Per LIVE` atau `Permanen`, serta tombol `Clear Follow History`.
- **Like:** target Like dapat diatur per pengguna. Jika target 18 dan event membawa 20 Like, command dijalankan sekali dan sisa 2 Like tetap dihitung. Akumulasi terpisah per penonton dan per akun LIVE.
- **Share:** command dapat dijalankan sekali per pengguna per LIVE atau sekali secara permanen. Tersedia tombol `Clear Share History`.

Penyimpanan Follow dan Share dipisahkan per akun kreator TikTok di `data/accounts/<account>/`. Histori permanen tidak dihapus saat LIVE selesai. Histori Per LIVE dan penghitung Like disegarkan saat LIVE berakhir atau ID room LIVE berubah.

## Placeholder

Placeholder yang didukung pada Gift, Follow, Like, dan Share:

| Placeholder | Sumber TikTok | Contoh |
|---|---|---|
| `{Username}` | Nama profil / field **Nama** | `志丹` |
| `{PlayerName}` | Username/handle / field **Nama pengguna** | `vxelkyyy` |
| `{NameGift}` | Nama gift | `Rose` |
| `{AmountGift}` | Jumlah gift | `5` |

`NameGift` dan `AmountGift` relevan untuk Gift. `Username` dan `PlayerName` adalah dua field profil berbeda dan tidak boleh ditukar.


## Gift Icon + Public OBS Overlay

Gift Icon terintegrasi langsung di dalam modal **Add a gift rule / Edit gift rule** pada Gift Rules, tepat setelah field Emoji. Setiap gift memiliki toggle dan pengaturan sendiri: upload gambar PNG/JPG/WebP (dikompres otomatis), Custom Text, URL icon opsional, Show Gift Information, pilihan sender, animasi, dan durasi. Pengaturan per-gift disimpan terpisah per akun VoxelLive melalui `gift_overlay.py`; alur Minecraft Gift command lama tetap dipertahankan.

- **Show Gift Information** mengendalikan jumlah gift (`×79`) dan baris `By ...` sekaligus.
- Sender dapat memakai `{PlayerName}` (handle/Nama pengguna) atau `{Username}` (Nama tampilan).
- Custom Text memakai Minecraft Ten v2; baris sender memakai Minecraft Seven v2. Font dirujuk dari server resmi Minecraft, bukan disertakan sebagai file font. OBS memerlukan internet agar font eksternal dapat dimuat.
- Halaman `http://127.0.0.1:8766/gift-overlay-settings` hanya digunakan untuk memasukkan HTTPS Cloudflare Worker URL dan membuat/mengambil Public Overlay URL. Pengaturan tiap gift tidak lagi dibuat di halaman terpisah.
- Worker publik berada di `public-overlay/`. Deploy/ redeploy Worker ke Cloudflare Workers + Durable Objects setelah mengunggah source yang diperbarui. URL publik hanya menampilkan overlay; token tulis tetap privat di data lokal.

Public Overlay URL serta pengujian OBS tetap memerlukan konfigurasi dan deployment Cloudflare dari pemilik akun. Build lokal tidak mengonfirmasi Worker sudah aktif.

## Data dan kompatibilitas

- Android menyimpan data di direktori privat aplikasi.
- Windows menyimpan data di `%APPDATA%\VoxelLive\data`.
- Histori Follow dan Share dipisah berdasarkan akun TikTok yang sedang aktif.
- Data pengguna dipisahkan dari folder runtime agar pembaruan payload tidak sengaja menghapus histori.
- `server.pyc` pada payload sumber adalah bytecode backend yang sudah dikompilasi; file itu dipertahankan, bukan ditulis ulang.

## Build dengan GitHub Actions

1. Buat repository GitHub **Private**.
2. Upload isi ZIP source ini ke root repository, termasuk folder tersembunyi `.github`.
3. Jalankan workflow **Build VoxelLive Android APK** untuk APK.
4. Jalankan workflow **Build VoxelLive Windows Desktop EXE** untuk EXE.
5. Unduh artifact dari job yang berhasil.

Jika GitHub uploader melewatkan `.github`, buat file `.github/workflows/android.yml` dan `.github/workflows/windows.yml` melalui **Add file → Create new file**, lalu salin isi masing-masing file.

## Fitur lama yang dipertahankan

- Gift Catalog dan Gift Rules.
- Follow Mapping, multi-command Follow, dan cooldown.
- Preset Manager, import/export/share preset.
- TikTok LIVE connection dan LIVE Auto Connect.
- Real Chat → Minecraft.
- Notifikasi status TikTok, Minecraft, dan Finity.
- Minecraft WebSocket Server port `6464`.
- Dashboard VoxelLive dan responsive layout.

Windows Bridge, PC keybind bridge/controller, dan menu Event-to-Keybind lama dihapus sesuai permintaan. Penghapusan ini tidak mencakup Minecraft WebSocket atau Real Chat → Minecraft.

## Verifikasi

Unit test Python, pemeriksaan syntax Python/JavaScript, dan pemeriksaan integritas ZIP dijalankan secara lokal untuk source ini. Build APK/EXE melalui GitHub Actions dan uji langsung dengan TikTok LIVE serta Minecraft Bedrock belum dilakukan dari lingkungan ini. Karena backend legacy hanya tersedia sebagai `server.pyc`, integrasi event harus tetap diverifikasi melalui build dan pengujian perangkat.

## Cloudflare Public Gift Overlay deployment

Lihat `DEPLOY-CLOUDFLARE-GITHUB.md` untuk menyiapkan GitHub Actions secrets dan menjalankan deployment Worker. Workflow tersedia di `.github/workflows/deploy-cloudflare.yml`. Catatan: deployment Worker adalah tahap backend; auto-provision Public Overlay URL saat akun aplikasi dibuat/login masih memerlukan integrasi sisi aplikasi.
