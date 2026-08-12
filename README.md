# Hands-On Lab: Elastic Security Machine Learning (SIEM)

Selamat datang di sesi Hands-On Lab Elastic Security! Pada lab ini, kita akan mensimulasikan pendeteksian ancaman siber pada sistem Windows menggunakan fitur **Out-of-the-box (Prebuilt) Machine Learning** dari Elastic.

Kita akan menggunakan script Python untuk men-generate data aktivitas normal (baseline) selama 14 hari terakhir, dan menyelipkan beberapa serangan siber (anomali) di ujung waktu.

## Prasyarat
1. Python 3.7+ terinstal di laptop/mesin Anda.
2. Akses ke deployment Elastic Cloud (Serverless/ESS).

---

## Langkah 1: Persiapan Akses Elastic (URL dan API Key)

Sebelum menjalankan script, Anda perlu mengambil URL Elasticsearch dan membuat API Key dari Kibana.

1. Buka browser dan login ke **Kibana**.
2. **Ambil Elasticsearch URL:**
   - Di Elastic Cloud console, cari deployment Anda, lalu salin URL **Elasticsearch** (contoh: `https://xxxx.es.ap-southeast-1.aws.elastic.cloud`).
3. **Buat API Key:**
   - Di menu utama Kibana (kiri atas), scroll ke bawah dan pilih **Stack Management**.
   - Pilih menu **API Keys** di bawah tab Security.
   - Klik tombol **Create API key**.
   - Beri nama, misalnya `ml-lab-apikey`. Biarkan pengaturan privileges default.
   - Klik **Create** dan **Salin API Key** yang muncul.

---

## Langkah 2: Setup Environment Python

1. Buka terminal/command prompt, dan masuk ke folder `lab-scripts` ini.
2. Install library Python yang dibutuhkan:
   ```bash
   pip install elasticsearch python-dotenv
   ```
3. Copy file `.env.example` menjadi `.env`:
   - (Di Windows, Anda bisa copy-paste file tersebut dan rename menjadi `.env`)
4. Buka file `.env` menggunakan teks editor (Notepad/VSCode) dan masukkan URL serta API Key yang sudah Anda dapatkan:
   ```env
   ELASTICSEARCH_URL="https://<nama-deployment>.es.<region>.aws.elastic.cloud"
   ELASTIC_API_KEY="<Paste_API_Key_Anda_Di_Sini>"
   ```

---

## Langkah 3: Injeksi Data Skenario Serangan

Kita memiliki 4 skenario simulasi. Jalankan script berikut satu per satu di terminal Anda. Setiap script akan menginjeksi puluhan ribu data normal dan beberapa data serangan.

**Skenario 1: Anomalous PowerShell Script**
Mensimulasikan payload PowerShell berbahaya (Base64 obfuscated).
```bash
python 01_powershell_anomaly.py
```

**Skenario 2: Anomalous Network Activity**
Mensimulasikan proses Windows aneh (`rundll32.exe`) yang melakukan koneksi keluar (beaconing) ke IP Address berbahaya.
```bash
python 02_network_anomaly.py
```

**Skenario 3: Anomalous Process Path**
Mensimulasikan eksekusi file malware yang dijalankan dari direktori tidak wajar seperti `C:\Users\Public`.
```bash
python 03_process_path_anomaly.py
```

**Skenario 4: Remote Desktop (RDP) Anomaly**
Mensimulasikan user yang biasanya tidak pernah melakukan RDP, tiba-tiba melakukan akses remote ke dalam server.
```bash
python 04_rdp_auth_anomaly.py
```

---

## Langkah 4: Aktifkan Machine Learning Jobs di Kibana

Setelah data berhasil masuk, saatnya kita biarkan Machine Learning Elastic bekerja!

1. Kembali ke **Kibana**.
2. Buka menu **Security -> Explore -> Machine Learning**.
3. Klik tombol **Create job** -> pilih **Security** (Prebuilt).
4. Cari dan aktifkan (Enable) 4 jobs berikut:
   - `windows_anomalous_script`
   - `windows_anomalous_network_activity_ecs`
   - `windows_anomalous_path_activity_ecs`
   - `windows_rare_user_type10_remote_login`
5. Setelah di-enable, pastikan Anda menekan tombol **Start** pada datafeed masing-masing job. 
6. **PENTING:** Saat muncul pop-up, pilih **Start at beginning of data** agar ML memproses data historis 14 hari yang baru saja kita injeksi.

---

## Langkah 5: Investigasi Hasil Analisis (The Magic!)

1. Setelah datafeed selesai memproses, buka menu **Security -> Dashboards**.
2. Pilih tab **Machine Learning**.
3. Di sudut kanan atas Kibana, ubah **Time Filter** menjadi **Last 24 hours** atau **Today**.
4. Anda akan melihat visualisasi berupa **gelembung/bubble merah besar (Critical Anomalies)**.
5. Klik gelembung tersebut untuk menginvestigasi!
