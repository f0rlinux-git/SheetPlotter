# SheetPlotter Windows Exe

## Türkçe

Bu klasör, Python veya sanal ortam kurmadan Windows üzerinde doğrudan çalıştırılabilen tek dosyalık `SheetPlotter.exe` başlatıcısını ve derleme betiklerini içerir.

- Hazır `SheetPlotter.exe` dosyasını veya `SheetPlotter-Windows-v1.1.0.zip` arşivini [GitHub Releases](https://github.com/f0rlinux-git/SheetPlotter/releases/latest) sayfasından indirebilir ya da yerelde kendiniz derleyebilirsiniz.
- Çalıştırmak için `SheetPlotter.exe` dosyasına çift tıklamanız yeterlidir. Uygulama yerel adres (`http://127.0.0.1:8501`) üzerinden tarayıcınızı otomatik olarak açar; kapatmak için açılan konsol penceresinde `Ctrl+C` yapabilirsiniz.

### Yerelde Yeniden Derleme

```powershell
.\.venv\Scripts\pip.exe install pyinstaller
.\.venv\Scripts\python.exe "SheetPlotter Windows Exe\build_exe.py"
```

### Windows Defender / SmartScreen Uyarısı (Virüs Değildir)

`SheetPlotter.exe` tamamen açık kaynaklıdır ve virüs değildir. PyInstaller ile tek dosya olarak paketlendiği ve ücretli bir EV Kod İmzalama Sertifikası bulunmadığı için Windows Defender / SmartScreen *"Windows bilgisayarınızı korudu"* uyarısı gösterebilir.

- Çalıştırmak için **Ek bilgi** -> **Yine de çalıştır** seçeneğine tıklayın.
- Sürüm dosyalarını doğrulamak için GitHub Release altındaki `SHA256SUMS.txt` dosyasını `Get-FileHash SheetPlotter.exe -Algorithm SHA256` komutuyla kontrol edebilir veya `.github/workflows/release-windows-exe.yml` üzerinden kaynak koddan derleme sürecini inceleyebilirsiniz.

---

## English

This folder holds the standalone single-file `SheetPlotter.exe` launcher and build scripts for Windows — no Python installation required.

- Download the prebuilt `SheetPlotter.exe` or `SheetPlotter-Windows-v1.1.0.zip` archive from [GitHub Releases](https://github.com/f0rlinux-git/SheetPlotter/releases/latest) or build it locally.
- Double-click `SheetPlotter.exe` to start the local server (`http://127.0.0.1:8501`) and open your browser automatically. Press `Ctrl+C` in the console window to stop.

### Rebuild Locally

```powershell
.\.venv\Scripts\pip.exe install pyinstaller
.\.venv\Scripts\python.exe "SheetPlotter Windows Exe\build_exe.py"
```

### Windows Defender / SmartScreen Warning (Not a Virus)

`SheetPlotter.exe` is 100% open-source and is NOT a virus or malware. Because it is packaged as a single-file PyInstaller executable without a paid EV Code Signing Certificate, Windows Defender / SmartScreen may show a *"Windows protected your PC"* warning.

- Click **More info** -> **Run anyway** to launch the app.
- To verify integrity, compare `Get-FileHash SheetPlotter.exe -Algorithm SHA256` against `SHA256SUMS.txt` on the GitHub Release, or inspect `.github/workflows/release-windows-exe.yml` and build from source.
