# SheetPlotter Windows Exe

## Türkçe

Bu klasör, Python veya sanal ortam kurmadan Windows üzerinde doğrudan çalıştırılabilen tek dosyalık `SheetPlotter.exe` başlatıcısını ve derleme betiklerini içerir.

- Hazır `SheetPlotter.exe` dosyasını veya `SheetPlotter-Windows-v1.0.0.zip` arşivini [GitHub Releases](https://github.com/f0rlinux-git/SheetPlotter/releases/latest) sayfasından indirebilir ya da yerelde kendiniz derleyebilirsiniz.
- Çalıştırmak için `SheetPlotter.exe` dosyasına çift tıklamanız yeterlidir. Uygulama yerel adres (`http://127.0.0.1:8501`) üzerinden tarayıcınızı otomatik olarak açar; kapatmak için açılan konsol penceresinde `Ctrl+C` yapabilirsiniz.

### Yerelde Yeniden Derleme

```powershell
.\.venv\Scripts\pip.exe install pyinstaller
.\.venv\Scripts\python.exe "SheetPlotter Windows Exe\build_exe.py"
```

---

## English

This folder holds the standalone single-file `SheetPlotter.exe` launcher and build scripts for Windows — no Python installation required.

- Download the prebuilt `SheetPlotter.exe` or `SheetPlotter-Windows-v1.0.0.zip` archive from [GitHub Releases](https://github.com/f0rlinux-git/SheetPlotter/releases/latest) or build it locally.
- Double-click `SheetPlotter.exe` to start the local server (`http://127.0.0.1:8501`) and open your browser automatically. Press `Ctrl+C` in the console window to stop.

### Rebuild Locally

```powershell
.\.venv\Scripts\pip.exe install pyinstaller
.\.venv\Scripts\python.exe "SheetPlotter Windows Exe\build_exe.py"
```
