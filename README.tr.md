[English](README.md) | Türkçe

[![CI](https://github.com/f0rlinux-git/SheetPlotter/actions/workflows/ci.yml/badge.svg)](https://github.com/f0rlinux-git/SheetPlotter/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/f0rlinux-git/SheetPlotter)](https://github.com/f0rlinux-git/SheetPlotter/releases/latest)

# <img src="assets/logo.svg" alt="SheetPlotter" width="36" height="36" align="absmiddle" /> SheetPlotter

SheetPlotter; dağınık CSV ve Excel tablolarını yerel ortamda incelemek, temizlemek, grafikleştirmek ve A4 PDF raporlarına dönüştürmek için yazdığım bir araçtır. Python, Streamlit, Pandas, Plotly, Matplotlib ve `fpdf2` kullanır; verileriniz bilgisayarınızdan dışarı çıkmaz, buluta hiçbir dosya yüklenmez.

## Neden Geliştirdim?

Elime geçen tabloların çoğu temiz veritabanı çıktıları olmuyor. Genelde Windows-1254 veya Latin-1 kodlamalı, noktalı virgülle ayrılmış, ondalık ayracı virgül olan (`12,5`), başlıklarında fazladan boşluk bulunan, tekrarlı satırlar içeren ya da `data_only=True` ile okunduğunda boş hücre (`NaN`) gibi görünen Excel `=HYPERLINK(...)` formülleri barındıran dosyalarla uğraşıyorum.

Şirket içi bütçeleri, sensör kayıtlarını veya tedarikçi fiyat listelerini birkaç sütunu düzeltip PDF almak için üçüncü parti web sitelerine yüklemek istemedim. Dosyayı yerelde açıp sorunları görebileceğim, adım adım temizlik kaydı tutabileceğim, grafik çıkarıp tek tıkla A4 PDF üretebileceğim bir araç olsun diye SheetPlotter'ı yazdım.

## Özellikler

- **CSV Kodlama ve Ayraç Algılama**
  - `.csv`, `.xlsx` ve `.xls` dosyalarını destekler.
  - Türkçe ve Avrupa formatlı CSV çıktılarında sorun yaşamamak için yaygın karakter kodlamalarını (`utf-8-sig`, `utf-8`, `cp1254`, `latin-1`) ve ayraçları (`,`, `;`, `\t`) otomatik dener.
- **Çoklu Excel Sayfası ve Köprü (Hyperlink) Desteği**
  - Çok sayfalı `.xlsx` / `.xls` çalışma kitaplarından istediğiniz sayfayı seçebilirsiniz.
  - `openpyxl` dosyayı `data_only=True` ile açtığında önbellek değeri `None` dönen `=HYPERLINK("url", "etiket")` hücrelerinden görünen metin etiketini ayıklar, hücreyi `NaN` bırakmaz.
- **Tek Tıkla Veri Temizleme ve Denetim Kaydı**
  - Başlangıçta veri sağlığı özetini gösterir (satır/sütun sayısı, eksik hücreler, tekrarlar, bellek kullanımı, çıkarılan veri tipleri ve sütun istatistikleri).
  - Başlık ve hücre boşluklarını temizler, birebir tekrarlı satırları siler, metin olarak kalmış sayıları ve virgüllü ondalıkları dönüştürür, karışık tarih formatlarını ayrıştırır ve eksik değerler için seçilebilir doldurma/silme stratejileri uygular.
  - Öncesi/Sonrası farklarını ve Türkçe/İngilizce Temizlik Denetim Kaydını canlı gösterir; tek tıkla ham veriye geri dönebilirsiniz.
- **6 Grafik Türü ve 3 Tema**
  - **Grafikler:** Çizgi Grafik, Çubuk Grafik, Dağılım Grafiği (OLS eğilim çizgisi ve R² ile), Histogram, Kutu Grafiği ve Korelasyon Isı Haritası.
  - **Temalar:** Publication Light, Engineering Mono ve Modern Dark.
  - Her grafiği doğrudan PNG olarak indirebilir veya PDF raporu için en fazla 5 grafik sıraya ekleyebilirsiniz.
- **İngilizce / Türkçe Arayüz**
  - Kenar çubuğundan dili istediğiniz an değiştirebilirsiniz. Arayüz, temizlik denetim kaydı, grafik etiketleri ve üretilen PDF raporu seçilen dile göre güncellenir.
- **Açık ve Koyu Mod (Light / Dark Mode)**
  - Kenar çubuğundan göz yormayan **Açık** ve **Koyu** görünüm modları arasında tek tıkla geçiş yapabilirsiniz; arayüz ve varsayılan grafik teması birlikte uyum sağlar.
- **Matplotlib Yedekli Unicode A4 PDF Çıktısı**
  - `fpdf2` ile kapak başlığı, özet metrikler, temizlik denetim kaydı ve sıradaki grafikleri içeren çok sayfalı A4 PDF üretir.
  - Matplotlib ile birlikte gelen `DejaVuSans` TrueType yazı tiplerini kaydeder; böylece Türkçe karakterler (`ğ`, `ş`, `ı`, `İ`, `ö`, `ü`, `ç`), `€` ve `R²` simgeleri Linux, macOS ve Windows üzerinde sorunsuz basılır.
  - Kaleido kuruluysa statik grafik üretimi için onu kullanır, yoksa otomatik olarak saf Python Matplotlib motoruna geçer; tarayıcı/Chrome bağımlılığı gerektirmez.

## Ekran Görüntüleri

| Genel Bakış (İngilizce) | Veri Temizleme & Denetim Kaydı (Türkçe) |
|---|---|
| ![Genel Bakış](docs/screenshots/overview-en.png) | ![Temizleme](docs/screenshots/clean-tr.png) |

| Grafik Stüdyosu (Türkçe) |
|---|
| ![Grafikler](docs/screenshots/charts-tr.png) |

## Kurulum ve Çalıştırma

Python 3.10 veya üzeri gerekir.

### Linux

**Seçenek A — Başlatıcı betik (önerilen)**

```bash
git clone https://github.com/f0rlinux-git/SheetPlotter.git
cd SheetPlotter
chmod +x scripts/run.sh
./scripts/run.sh
```

`scripts/run.sh` yoksa `.venv` ortamını oluşturur, `streamlit` kurulu değilse `requirements.txt` bağımlılıklarını yükler ve uygulamayı başlatır.

**Seçenek B — Düzenlenebilir kurulum ve CLI**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
sheetplotter
```

### macOS

**Seçenek A — Başlatıcı betik (önerilen)**

```bash
git clone https://github.com/f0rlinux-git/SheetPlotter.git
cd SheetPlotter
chmod +x scripts/run.sh
./scripts/run.sh
```

**Seçenek B — Düzenlenebilir kurulum ve CLI**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
sheetplotter
```

### Windows

**Seçenek A — Tek Dosya `.exe` (Python gerekmez)**

[Son GitHub Sürümü](https://github.com/f0rlinux-git/SheetPlotter/releases/latest) sayfasından `SheetPlotter.exe` veya `SheetPlotter-Windows-v1.1.0.zip` dosyasını indirip `SheetPlotter.exe` üzerine çift tıklamanız yeterlidir. Yerelde `http://127.0.0.1:8501` adresinde sunucuyu başlatır ve tarayıcınızı otomatik açar.

> [!NOTE]
> **Windows Defender / SmartScreen Uyarısı (Virüs Değildir)**
>
> `SheetPlotter.exe` tamamen açık kaynaklıdır ve kesinlikle virüs veya zararlı yazılım **değildir**. Uygulama, ücretli bir EV Kod İmzalama Sertifikası (EV Code Signing Certificate) olmadan PyInstaller ile tek dosya olarak paketlendiği için Windows Defender / SmartScreen *"Windows bilgisayarınızı korudu"* / *"Bilinmeyen yayıncı"* uyarısı gösterebilir.
>
> - **Nasıl çalıştırılır:** **Ek bilgi** -> **Yine de çalıştır** adımlarını izleyin.
> - **Bağımsız doğrulama:** Her GitHub Sürümüne eklenen `SHA256SUMS.txt` dosyasını `Get-FileHash SheetPlotter.exe -Algorithm SHA256` komutuyla karşılaştırabilir, [`.github/workflows/release-windows-exe.yml`](.github/workflows/release-windows-exe.yml) derleme iş akışını inceleyebilir veya doğrudan kaynak koddan çalıştırıp derleyebilirsiniz.

`SheetPlotter.exe` dosyasını yerelde `SheetPlotter Windows Exe/` klasörüne yeniden derlemek için:

```powershell
.\.venv\Scripts\pip.exe install pyinstaller
.\.venv\Scripts\python.exe "SheetPlotter Windows Exe\build_exe.py"
```

**Seçenek B — Başlatıcı betik (PowerShell)**

```powershell
git clone https://github.com/f0rlinux-git/SheetPlotter.git
cd SheetPlotter
.\scripts\run.ps1
```

**Seçenek C — Düzenlenebilir kurulum ve CLI**

```powershell
.\.venv\Scripts\Activate.ps1
pip install -e .
sheetplotter
```

## Testler

Geliştirici bağımlılıklarını kurup `pytest` çalıştırın:

```bash
pip install -e ".[dev]"
pytest
```

Windows PowerShell'de sanal ortamı etkinleştirmeden çalıştırmak için:

```powershell
.\.venv\Scripts\python.exe -m pytest
```

## Proje Yapısı

```text
SheetPlotter/
├── .streamlit/
│   └── config.toml         # Streamlit tema ve sunucu ayarları
├── assets/
│   ├── fonts/              # Figtree yazı tipi CSS ve OFL lisansı
│   ├── logo.ico            # Çok çözünürlüklü Windows uygulama simgesi
│   ├── logo.png            # 512x512 uygulama simgesi ve favicon
│   └── logo.svg            # Vektörel marka logosu
├── core/
│   ├── __init__.py
│   ├── cleaner.py          # Veri profili, temizleyici ve denetim kaydı
│   ├── cli.py              # `sheetplotter` CLI giriş noktası
│   ├── demo_data.py        # Dahili örnek veri setleri
│   ├── exporter.py         # CSV, XLSX ve Unicode A4 PDF üreticisi
│   ├── i18n.py             # İngilizce ve Türkçe çeviri sözlükleri
│   ├── loader.py           # CSV/Excel okuma ve köprü etiketi ayıklama
│   └── plotter.py          # Plotly grafikleri ve Matplotlib PNG yedeği
├── docs/
│   └── screenshots/        # Arayüz ekran görüntüleri
├── scripts/
│   ├── generate_logo.py    # Pillow marka görseli üreticisi
│   ├── run.ps1             # Windows PowerShell başlatıcısı
│   └── run.sh              # Linux / macOS başlatıcısı
├── SheetPlotter Windows Exe/
│   ├── build_exe.py        # PyInstaller tek dosya .exe derleyicisi
│   ├── launcher.py         # Paketlenmiş Streamlit başlatıcısı
│   ├── README.md           # Tek dosya .exe kullanım kılavuzu
│   └── SheetPlotter.spec   # PyInstaller spec dosyası
├── tests/                  # Pytest test paketi ve örnek dosyalar
├── app.py                  # 4 sekmeli Streamlit uygulaması
├── LICENSE                 # MIT Lisansı
├── pyproject.toml          # PEP 621 paket meta verisi
├── README.md               # İngilizce dokümantasyon
├── README.tr.md            # Türkçe dokümantasyon
└── requirements.txt        # Çalışma zamanı bağımlılıkları
```

## Kullanılan Teknolojiler

- **Arayüz:** Streamlit
- **Veri İşleme:** Pandas, NumPy, OpenPyXL, xlrd
- **Görselleştirme:** Plotly, Matplotlib (statik PNG yedeği)
- **PDF Üretimi:** `fpdf2` (DejaVuSans Unicode TTF yazı tipleri ile)
- **Test:** `pytest`

## Güncellemeler

### v1.1.0
- **Özel Logo ve Windows İkonu:** `SheetPlotter.exe`, tarayıcı sekme ikonu (favicon), kenar çubuğu başlığı ve dokümantasyon için geometrik SheetPlotter logosu (`assets/logo.svg`, `assets/logo.png`, çoklu çözünürlüklü `assets/logo.ico`) eklendi.
- **Göz Yormayan Koyu Mod:** Kenar çubuğuna Açık / Koyu görünüm seçicisi eklendi; düşük parlamalı koyu arduvaz palet, koyu tema uyumlu tablolar/bileşenler ve otomatik `Modern Koyu` / `Yayın Açık` grafik eşleştirmesi sağlandı.
- **CMD Başlangıç Ekranı ve ANSI Düzeltmesi:** `SheetPlotter.exe` ve CLI açılış ekranlarına yapımcı bilgisi (`f0rlinux-git`) ile GitHub bağlantıları, pencere başlığı ve bozuk `←[34m` karakterlerini gideren Windows VT100 ANSI desteği eklendi.
- **Sade Araç Çubuğu ve Arayüz Yerelleştirmesi:** Sağ üstteki İngilizce `Deploy` butonu ve geliştirici menüsü (`toolbarMode = "minimal"`) gizlendi; kenar çubuğuna yerelleştirilmiş `Önbelleği Temizle` butonu ve tıklanabilir `f0rlinux-git` GitHub bağlantısı eklendi.
- **Windows Defender / SmartScreen Rehberi ve SHA-256 Doğrulama:** İmzasız PyInstaller `.exe` dosyalarının neden SmartScreen uyarısı verdiğini açıklayan TR/EN kılavuzları ve otomatik `SHA256SUMS.txt` sürüm özetleri eklendi.

### v1.0.0
- İlk sürüm: yerel CSV/Excel okuma, tek tıkla veri temizleme ve denetim kaydı, Matplotlib PNG yedekli 6 Plotly grafik türü, Unicode A4 PDF dışa aktarma, EN/TR arayüz ve tek dosya Windows `.exe`.

## Lisans

MIT Lisansı — Telif Hakkı (c) 2026 [f0rlinux-git](LICENSE).
