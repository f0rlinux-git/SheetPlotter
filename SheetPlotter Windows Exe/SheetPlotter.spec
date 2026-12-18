# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_data_files
from PyInstaller.utils.hooks import collect_submodules
from PyInstaller.utils.hooks import copy_metadata

datas = [('C:/Users/operg/Desktop/SheetPlotter/app.py', '.'), ('C:/Users/operg/Desktop/SheetPlotter/core', 'core'), ('C:/Users/operg/Desktop/SheetPlotter/assets', 'assets'), ('C:/Users/operg/Desktop/SheetPlotter/.streamlit', '.streamlit')]
hiddenimports = ['openpyxl', 'xlrd', 'fpdf', 'core.cleaner', 'core.demo_data', 'core.exporter', 'core.i18n', 'core.loader', 'core.plotter', 'streamlit.runtime.scriptrunner.magic_funcs']
datas += collect_data_files('streamlit')
datas += collect_data_files('plotly')
datas += collect_data_files('matplotlib')
datas += collect_data_files('fpdf')
datas += copy_metadata('streamlit')
datas += copy_metadata('plotly')
datas += copy_metadata('pandas')
datas += copy_metadata('numpy')
datas += copy_metadata('fpdf2')
datas += copy_metadata('openpyxl')
datas += copy_metadata('xlrd')
datas += copy_metadata('matplotlib')
datas += copy_metadata('altair')
datas += copy_metadata('pyarrow')
hiddenimports += collect_submodules('streamlit')


a = Analysis(
    ['C:/Users/operg/Desktop/SheetPlotter/SheetPlotter Windows Exe/launcher.py'],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['pytest', 'tkinter', 'IPython', 'jupyter', 'notebook'],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='SheetPlotter',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['C:/Users/operg/Desktop/SheetPlotter/assets/logo.ico'],
)
