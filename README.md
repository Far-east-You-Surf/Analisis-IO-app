# Input-Output (I-O) Network Analysis App

An application designed to visualize and analyze economic Input-Output tables using Network Science. This tool transforms complex I-O matrices into interactive graphs, enabling researchers and economists to identify key sectors, detect industrial clusters, and visualize supply chain dependencies.

[**🇮🇩 Baca versi Bahasa Indonesia di bawah**](#-aplikasi-analisis-jaringan-input-output-io)

---

## Features

### 1. Smart Data Processing
* **Flexible Input:** Supports `.xlsx` and `.csv` files (N x N structure).
* **Auto-Detection:** Automatically identifies sector name columns (text) and numeric transaction data.
* **Robust Handling:** Handles duplicate sector names and forces matrix symmetry to prevent errors.

### 2. Advanced Analysis
* **Key Sector Analysis (Centrality):** Calculates Degree, Betweenness, and Eigenvector centrality to find the most influential sectors. Includes Top-20 Bar Charts.
* **Community Detection:** Uses the **Louvain Algorithm** to identify industrial clusters or communities.
* **Heatmaps:** Visualizes transaction intensity with a customizable Top-N sector view using the Viridis color scale.

### 3. Interactive Visualization (Pyvis)
* **Dynamic Network Graph:** Zoom, pan, and drag nodes.
* **Dual Layout Modes:** Choose between **Physics** (Force-directed) or **Ordered Circular** layout (sorted by size).
* **Sector Focus (Ego Graph):** Isolate a specific sector to see only its direct suppliers and consumers.
* **Smart Styling:**
    * **Node Size:** Proportional to total transaction value (logarithmic scale).
    * **Edge Thickness:** Represents transaction volume.
    * **Distinct Colors:** Auto-generated unique colors for distinct sectors.
* **Filtering:** Filter out small transactions (thin edges) to reduce visual clutter.

---

## Installation & Usage

### Prerequisites
Make sure you have Python installed.

1.  **Clone or Download this repository.**
2.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
    *(If `requirements.txt` is missing, install manually: `pip install streamlit pandas networkx plotly pyvis matplotlib openpyxl`)*

3.  **Run the App:**
    ```bash
    streamlit run app.py
    ```

---

## Input Data Format

The application expects a standard Input-Output table format:
* **Rows:** Selling Sectors (Outputs).
* **Columns:** Buying Sectors (Inputs).
* **Content:** Transaction values (e.g., in Million IDR/USD).

**Example Structure:**
| Code | Sector Name | Padi | Jagung | ... |
|------|-------------|------|--------|-----|
| 1    | Padi        | 100  | 50     | ... |
| 2    | Jagung      | 20   | 200    | ... |

*(The app automatically detects the "Sector Name" column and ignores the "Code" column).*

---

# Aplikasi Analisis Jaringan Input-Output (I-O)

Aplikasi yang dirancang untuk memvisualisasikan dan menganalisis tabel Input-Output ekonomi menggunakan pendekatan *Network Science*. Alat ini mengubah matriks I-O yang rumit menjadi grafik interaktif, memungkinkan peneliti untuk mengidentifikasi sektor kunci, mendeteksi klaster industri, dan memvisualisasikan ketergantungan rantai pasok.

##  Fitur Utama

### 1. Pemrosesan Data Cerdas
* **Input Fleksibel:** Mendukung file `.xlsx` dan `.csv` (struktur N x N).
* **Deteksi Otomatis:** Secara otomatis mencari kolom nama sektor dan memisahkannya dari data angka.
* **Penanganan Error:** Menangani nama sektor ganda dan memotong kolom kosong (ghost columns) secara otomatis.

### 2. Analisis Mendalam
* **Analisis Sektor Kunci (Sentralitas):** Menghitung *Degree*, *Betweenness*, dan *Eigenvector Centrality* untuk menemukan sektor paling strategis. Dilengkapi Grafik Batang Top-20.
* **Deteksi Komunitas:** Menggunakan **Algoritma Louvain** untuk mengelompokkan sektor-sektor yang saling terkait erat (klaster).
* **Heatmap:** Memvisualisasikan intensitas transaksi antar sektor (Top-N) dengan skema warna Viridis.

### 3. Visualisasi Interaktif (Pyvis)
* **Grafik Dinamis:** Bisa di-zoom, digeser, dan ditarik.
* **Dua Mode Tata Letak:** Pilih antara **Fisika** (Acak/Otomatis) atau **Lingkaran Terurut** (Besar ke Kecil).
* **Fokus Sektor (Ego Graph):** Fitur untuk memfilter dan hanya melihat satu sektor beserta mitra dagang langsungnya.
* **Styling Cerdas:**
    * **Ukuran Node:** Proporsional dengan nilai transaksi (skala logaritmik).
    * **Ketebalan Garis:** Menggambarkan besar nilai uang.
    * **Warna-Warni:** Warna unik untuk setiap sektor agar mudah dibedakan.
* **Filter:** Sembunyikan garis tipis (nilai kecil) agar grafik tidak kusut.

---

##  Cara Instalasi & Penggunaan

### Persiapan
Pastikan Python sudah terinstal di komputer Anda.

1.  **Unduh kode program ini.**
2.  **Instal Library yang Dibutuhkan:**
    ```bash
    pip install -r requirements.txt
    ```
    *(Atau instal manual: `pip install streamlit pandas networkx plotly pyvis matplotlib openpyxl`)*

3.  **Jalankan Aplikasi:**
    ```bash
    streamlit run app.py
    ```

## Format Data Masukan

Aplikasi ini menerima format tabel Input-Output standar:
* **Baris:** Sektor Penjual (Output).
* **Kolom:** Sektor Pembeli (Input).
* **Isi:** Nilai transaksi (Rupiah/Dolar).

**Contoh Struktur Excel:**
| Kode | Nama Produk | Padi | Jagung | ... |
|------|-------------|------|--------|-----|
| 1    | Padi        | 100  | 50     | ... |
| 2    | Jagung      | 20   | 200    | ... |

*(Aplikasi akan otomatis mendeteksi kolom "Nama Produk" dan mengabaikan kolom "Kode" atau nomor urut).*

---

