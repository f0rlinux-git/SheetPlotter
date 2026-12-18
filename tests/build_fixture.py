"""Build tests/fixtures/messe_kahve_test.xlsx verbatim for QA verification."""

from __future__ import annotations

from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill


HEADER_FILL = PatternFill(fill_type="solid", start_color="14264A", end_color="14264A")
HEADER_FONT = Font(bold=True, color="FFFFFF")

SHEET1_NAME = "Kahve makineleri"
SHEET1_HEADERS = [
    "#",
    "Sağlayıcı",
    "Tür",
    "Makine / hizmet",
    "Fiyat",
    "Fiyat durumu",
    "Teslimat ve kurulum",
    "Web sitesi",
    "E-posta",
    "Telefon",
    "Not",
]
SHEET1_ROWS = [
    [
        1,
        "Messe München – Aussteller-Shop",
        "Fuarın resmi mağazası",
        "Jura X7 veya X9 tam otomatik (tanklı): kahve, espresso, sütlü içecekler",
        "149 € (fuar süresi, KDV hariç)",
        "Portalda yazıyor",
        "Standa teslim",
        '=HYPERLINK("https://messe-muenchen.my.site.com/BAU2027/s/global-search/Kaffeevollautomat?language=de","Portalda aç: Kaffeevollautomat")',
        None,
        None,
        "ÖNERİLEN. Su bağlantısı gerekmez. Sipariş için portala giriş yapılmalı.",
    ],
    [
        2,
        "Messe München – Aussteller-Shop",
        "Fuarın resmi mağazası",
        "Jura X10 / Jura GigaX3 tam otomatik (daha yüksek kapasite)",
        "264 € / 314 € (KDV hariç)",
        "Portalda yazıyor",
        "Standa teslim",
        '=HYPERLINK("https://messe-muenchen.my.site.com/BAU2027/s/global-search/Kaffeevollautomat?language=de","Portalda aç: Kaffeevollautomat")',
        None,
        None,
        "Kalabalık beklenirse.",
    ],
    [
        3,
        "Messe München – Aussteller-Shop",
        "Fuarın resmi mağazası",
        "Bonamat Mondo 2 / Bonamat TH 10 filtre kahve makinesi",
        "100 € / 120 € (KDV hariç)",
        "Portalda yazıyor",
        "Standa teslim",
        '=HYPERLINK("https://messe-muenchen.my.site.com/BAU2027/s/global-search/Kaffeemaschine?language=de","Portalda aç: Kaffeemaschine")',
        None,
        None,
        "En ucuzu; sütlü içecek yok.",
    ],
    [
        4,
        "Messe München – Aussteller-Shop",
        "Fuarın resmi mağazası",
        "Espresso makinesi 1 gruplu / 2 gruplu; Dallmayr fuar paketi; barista",
        "450 € / 1.090 €; Dallmayr ve barista teklif üzerine",
        "Portalda yazıyor",
        "Standa teslim",
        '=HYPERLINK("https://messe-muenchen.my.site.com/BAU2027/s/global-search/Kaffeemaschine?language=de","Portalda aç: Kaffeemaschine")',
        None,
        None,
        "Portafiltreli makineler genelde su bağlantısı ve 400 V ister; bizim stand için gereksiz.",
    ],
    [
        5,
        "WL Coffee&Stuff GmbH",
        "Messe München resmi servis partneri",
        "Jura, WMF, Nivona tam otomatik; portafiltre; filtre makinesi; istenirse barista",
        "Teklif üzerine (tahmin 80–150 €/gün)",
        "Tahmin",
        "Teslimat, kurulum, kullanım eğitimi; arızada yedek makine",
        '=HYPERLINK("https://www.coffee-stuff.de","coffee-stuff.de")',
        '=HYPERLINK("mailto:info@coffee-stuff.de","info@coffee-stuff.de")',
        "+49 89 379160741",
        "Fuar alanında çalışma yetkisi var.",
    ],
    [
        6,
        "Kaffeegruppe (Genusstechniker GmbH)",
        "Münih, kiralama firması",
        "Thermoplan Black&White, Bartscher tam otomatik; Rancilio 2 gruplu",
        "Teklif üzerine (tahmin 100–175 €/gün)",
        "Tahmin",
        "Teslimat, kurulum ve toplama dahil; arızada 4 saat içinde servis",
        '=HYPERLINK("https://www.kaffeegruppe.de/saisonbetrieb/","kaffeegruppe.de")',
        '=HYPERLINK("mailto:die@kaffeegruppe.de","die@kaffeegruppe.de")',
        "+49 89 371 561 400",
        "Günde ~80 ile 300+ fincan kapasite.",
    ],
    [
        7,
        "Käfer Gastronomie",
        "Messe München resmi catering partneri",
        "Tanklı kahve makinesi + kahve ve sarf malzemesi (fuar catering mağazası)",
        "Fiyat görülemedi",
        "Bilinmiyor",
        "Fuar alanında hazır",
        '=HYPERLINK("https://messe.feinkost-kaefer.de/en/Products/Themes/Themenbereich-Coffee","Käfer fuar mağazası – Coffee")',
        '=HYPERLINK("mailto:messe.catering@feinkost-kaefer.de","messe.catering@feinkost-kaefer.de")',
        "+49 89 4168-0",
        "Mağaza sayfası bizim ağda açılmadı; fiyat sorulmalı.",
    ],
    [
        8,
        "Kaffee Dienstleistungen / Event Laboratory",
        "Stuttgart, kiralama firması",
        "Franke A300 / A600 / A800 tam otomatik; La Marzocco, Astoria",
        "Günde 1–50 fincan 125 €, 50–100 fincan 150 €, 100+ fincan 175 €; kurulum 250 €, toplama 150 €",
        "Sitede yazıyor",
        "Münih'e teslim edip etmediği belirsiz",
        '=HYPERLINK("https://kaffee-dienstleistungen.de/tagesmiete/","kaffee-dienstleistungen.de")',
        '=HYPERLINK("mailto:info@kaffee-dienstleistungen.de","info@kaffee-dienstleistungen.de")',
        "+49 171 9988910",
        "Kahve, süt, bardak talep üzerine.",
    ],
    [
        9,
        "Kaffeemaschinen Vermietung",
        "Berlin, kargo ile kiralama",
        "Jura Giga X7 Pro, X8, XJ9 tam otomatik (tanklı)",
        "Giga X7: ilk gün 89 €, sonraki günler 69 €, haftalık 298 €; kargo 198 € (KDV dahil)",
        "Sitede yazıyor",
        "Fuar alanına teslim yok, yalnızca şirket adresine kargo",
        '=HYPERLINK("https://www.espresso-kaffeemaschinen-vermietung.de/muenchen.html","espresso-kaffeemaschinen-vermietung.de")',
        None,
        "+49 30 398 077 95",
        "Makineyi standa kendimiz taşımamız gerekir.",
    ],
    [
        10,
        "MESA Mietmöbel",
        "Münih, etkinlik mobilyası",
        "Kaffeebar Noir: tam otomatik makineli tasarım kahve barı",
        "210 € (KDV dahil, süre belirtilmemiş)",
        "Sitede yazıyor",
        "Teslimat ayrıca ücretli veya kendimiz alırız",
        '=HYPERLINK("https://mesa-mietmoebel.de/eventausstattung/kaffeebar-noir-vollautomat/","mesa-mietmoebel.de")',
        '=HYPERLINK("mailto:sales@mesa-mietmoebel.de","sales@mesa-mietmoebel.de")',
        "+49 179 7287402",
        "Tank ve süt bilgisi yok.",
    ],
    [
        11,
        "Barista Express GmbH",
        "Münih şubesi, baristalı kahve barı",
        "Mobil kahve barı + barista (tam servis)",
        "Teklif üzerine (tahmin 800–1.500 €/gün)",
        "Tahmin",
        "Planlama, kurulum, fuar boyunca servis",
        '=HYPERLINK("https://www.barista-express.de","barista-express.de")',
        '=HYPERLINK("mailto:kaffee@barista-express.de","kaffee@barista-express.de")',
        "+49 30 3393 7914",
        "Referanslarında BAU var; bütçeyi aşar.",
    ],
    [
        12,
        "m-presso Feinstes Kaffeecatering",
        "Münih, barista hizmeti",
        "Fuar standına barista espresso barı",
        "Teklif üzerine",
        "Bilinmiyor",
        "Barista ve ekipman dahil",
        '=HYPERLINK("https://www.m-presso.de","m-presso.de")',
        '=HYPERLINK("mailto:maite.taubert@googlemail.com","maite.taubert@googlemail.com")',
        "+49 179 677 99 61",
        "Bilgi için.",
    ],
    [
        13,
        "heycater",
        "Aracı platform, Münih",
        "Baristalı mobil kahve barı",
        "Kişi başı 7,90 € / 11,90 € / 12,90 €'dan başlayan paketler",
        "Sitede yazıyor",
        "Barista ve ekipman dahil",
        '=HYPERLINK("https://www.heycater.com/en/mobile-kaffeebar-muenchen","heycater.com")',
        None,
        "+49 30 568 37200",
        "WhatsApp: +49 155 63365120",
    ],
]

SHEET2_NAME = "Sarf ve Messe hizmetleri"
SHEET2_HEADERS = ["Kalem", "Fiyat (KDV hariç)", "Bağlantı", "Not"]
SHEET2_ROWS = [
    [
        "Alpenröstung kahve çekirdeği (Das Original / Die Milde / Die Wilde)",
        "31,80–37,40 €",
        '=HYPERLINK("https://messe-muenchen.my.site.com/BAU2027/s/global-search/Kaffee?language=de","Portalda aç: Kaffee")',
        "Messe portalı",
    ],
    [
        "BIO Trio espresso karışımı",
        "39,80 €",
        '=HYPERLINK("https://messe-muenchen.my.site.com/BAU2027/s/global-search/Kaffee?language=de","Portalda aç: Kaffee")',
        "Messe portalı",
    ],
    [
        "Bio taze süt / H-süt laktozsuz / H-süt / yulaf sütü",
        "2,60 € / 2,80 € / 2,50 € / 3,20 €",
        '=HYPERLINK("https://messe-muenchen.my.site.com/BAU2027/s/global-search/Kaffee?language=de","Portalda aç: Kaffee")',
        "Messe portalı",
    ],
    [
        "Bio şeker porsiyonları",
        "6,80 €",
        '=HYPERLINK("https://messe-muenchen.my.site.com/BAU2027/s/global-search/Kaffee?language=de","Portalda aç: Kaffee")',
        "Messe portalı",
    ],
    [
        "Elektrik ana bağlantısı 3 kW (Elektrohauptanschluss)",
        "309 €",
        '=HYPERLINK("https://messe-muenchen.my.site.com/BAU2027/s/global-search/Kaffeemaschine?language=de","Portalda aç")',
        "meplan paketine dahil mi, soruldu",
    ],
    [
        "Bir cihazın bağlantısı (Anschluß eines Verbrauchers)",
        "99 €",
        '=HYPERLINK("https://messe-muenchen.my.site.com/BAU2027/s/global-search/Kaffeemaschine?language=de","Portalda aç")',
        "Messe portalı",
    ],
    [
        "Messe München – kahve ve kahve makinesi partnerleri listesi",
        "–",
        '=HYPERLINK("https://messe-muenchen.de/en/services/coffee-coffee-makers/","messe-muenchen.de")',
        "Resmi partner listesi",
    ],
]


def _populate_sheet(ws, headers: list[str], rows: list[list], filter_ref: str) -> None:
    ws.append(headers)
    for col_idx in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT

    for row in rows:
        ws.append(row)

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = filter_ref


def build_fixture(output_path: Path | None = None) -> Path:
    if output_path is None:
        output_path = Path(__file__).resolve().parent / "fixtures" / "messe_kahve_test.xlsx"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    wb = Workbook()
    ws1 = wb.active
    ws1.title = SHEET1_NAME
    _populate_sheet(ws1, SHEET1_HEADERS, SHEET1_ROWS, "A1:K14")

    ws2 = wb.create_sheet(title=SHEET2_NAME)
    _populate_sheet(ws2, SHEET2_HEADERS, SHEET2_ROWS, "A1:D8")

    wb.save(output_path)
    return output_path


if __name__ == "__main__":
    out = build_fixture()
    print(f"Generated {out}")
