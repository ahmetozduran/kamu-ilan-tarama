#!/usr/bin/env python3
"""
Kamu ilan tarama botu (GitHub Actions'ta her gün çalışır).  Sürüm 2

Ne yapar:
  1) memurlar.net/ilan/ altında son bakılan numaradan itibaren her ilanı sırayla açar.
     İlandaki görsel tabloları OCR ile, PDF ekleri pdftotext ile metne çevirir.
     OCR kalitesini ölçer; düşükse kayda "ocr_kalite: dusuk" yazar (doğrulama gerekir).
  2) İlan listesi veren sitelerin (haber/ilan siteleri, akademiktr) liste sayfalarındaki
     ilan bağlantılarını toplar, yeni olanların metnini kaydeder.
  3) Üniversitelerin ana sayfa / personel daire başkanlığı sayfalarındaki
     ilan-duyuru bağlantılarını toplar (öncelik Karadeniz ve çevresi).
  4) Her kaynağın o gün açılıp açılmadığını kaynak_durumu.json'a yazar.

Kurallar:
  - robots.txt'ye uyar; robots.txt 5xx/ağ hatası veren siteye girmez.
  - Erişime kapalı tutulan resmi portallara (ENGELLI_ALANLAR) hiç istek atmaz.
  - İstekler arasında bekler; toplam süre bütçesini aşmaz (SURE_LIMIT_DK).

Çıktılar (depoya yazılır):
  ilanlar/AAAA-AA/<kaynak>-<kimlik>.md   her ilanın tam metni (+ OCR/PDF metni)
  index.jsonl                            her ilan için tek satır özet (tarihler ISO)
  acik_ilanlar.md                        son başvurusu geçmemiş / tarihi okunamamış ilanlar
  ozet/AAAA-AA-GG.md                     o gün yeni bulunanlar + kaynak durumu
  kaynak_durumu.json                     son çalışmada her kaynağın durumu
  durum.json                             kaldığı yer (son numara, görülen adresler)
"""

import datetime as dt
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.robotparser
from collections import defaultdict
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

try:
    from PIL import Image, ImageOps
except ImportError:  # Pillow yoksa OCR ön işleme atlanır
    Image = None

# ---------------------------------------------------------------- ayarlar
KOK = os.path.dirname(os.path.abspath(__file__))
DURUM_DOSYASI = os.path.join(KOK, "durum.json")
INDEX_DOSYASI = os.path.join(KOK, "index.jsonl")
ELENEN_DOSYASI = os.path.join(KOK, "elenenler.jsonl")  # eski/süreç duyuruları (index dışı)
KAYNAK_DOSYASI = os.path.join(KOK, "kaynak_durumu.json")
ACIK_DOSYASI = os.path.join(KOK, "acik_ilanlar.md")

UA = "kamu-ilan-tarama/2.0 (kisisel ilan takibi; github.com/ahmetozduran/kamu-ilan-tarama)"
BEKLEME = 1.5            # istekler arası saniye
ZAMAN_ASIMI = 20         # istek zaman aşımı (sn)
SURE_LIMIT_DK = float(os.environ.get("SURE_LIMIT_DK", "105"))  # toplam süre bütçesi
BASLANGIC_ZAMANI = time.time()

# durum.json yoksa buradan başlar. 86607 = 2 Ekim 2026, 86694 = 13 Ekim (OKA, son başvuru 22 Kasım).
# Başvuru süresi uzun ilanları da yakalamak için ~Eylül ortasından başlanır; ilk günlerde süre
# bütçesi dolarsa kalan numaralar ertesi günlere bölünür.
MEMURLAR_BASLANGIC = 86300
# İlanlar 19-21 Aralık 2026'da ilan.memurlar.net'ten buraya taşındı; eski adres yanlış yere yönleniyor (404).
MEMURLAR_ILAN_ADRESI = "https://memurlar.net/ilan/{n}/"
MEMURLAR_TUR_LIMIT = 600     # bir çalışmada en fazla kaç numara denensin
MEMURLAR_ARDISIK_BOS = 40    # art arda bu kadar YOK numara görülürse dur
MEMURLAR_ARDISIK_HATA = 15   # art arda bu kadar ağ/erişim hatası olursa site kapalı say, dur
MEMURLAR_ENGEL_SINIRI = 3    # ilk istekler art arda bu kadar 403 dönerse site bizi engelliyor say, zorlamadan dur
MEMURLAR_PAY = 0.45          # süre bütçesinin en fazla bu kadarı memurlar.net'e

# Hiç istek atılmayacak alanlar (bu alan adları ve alt alan adları)
ENGELLI_ALANLAR = [
    "kariyerkapisi.gov.tr",
    "cbiko.gov.tr",
    "ilan.gov.tr",
    "resmigazete.gov.tr",
    "osym.gov.tr",
    "turkiye.gov.tr",
]

MEB_DUYURU_DESENI = (r"(akademi|haz[ıi]rl[ıi]k e[ğg]itimi|s[öo]zle[şs]meli [öo]ğretmen|[öo]ğretmen ata|ags|"
                     r"kontenjan|[üu]cretli [öo]ğretmen|personel al[ıi]m|s[öo]zle[şs]meli personel|uzman yard[ıi]mc|"
                     r"s[ıi]nav duyuru|ba[şs]vuru)")
MEB_HARIC = (r"(yer de[ğg]i[şs]tir|il i[çc]i|iller aras[ıi]|mazeret|norm kadro|y[öo]netici g[öo]revlendir|bilsem|"
             r"[öo]ğrenci|lgs|bursluluk|ders kitab|sonu[çc]lar[ıi] a[çc][ıi]kland|tebrik|ziyaret)")
# Liste sayfaları: (kaynak adı, adres, bağlantı süzgeci[, hariç deseni])
# Süzgeç: bağlantı metninde ya da adresinde geçmesi gereken desen.
ILAN_DESENI = (r"(al[ıi]m|alacak|al[ıi]nacak|personel|memur|s[öo]zle[şs]meli|uzman|kadro|"
               r"ilan|[öo]ğretim|ara[şs]t[ıi]rma g[öo]revlisi|bili[şs]im|m[üu]fetti[şs]|denetç)")
LISTE_SAYFALARI = [
    # haber/ilan siteleri (21 Kasım 2026'da elle denendi: güncel kurum+kadro ilanı veriyor)
    ("posta", "https://www.posta.com.tr/haberleri/kamu-personel-alimi", ILAN_DESENI),
    ("milliyet", "https://www.milliyet.com.tr/haberleri/sozlesmeli-personel-alimi", ILAN_DESENI),
    ("bigpara", "https://bigpara.hurriyet.com.tr/haberleri/kamu-personeli", ILAN_DESENI),
    # resmî: Cumhurbaşkanlığı SBB kamu personeli alım ilanları (LogiX 30.11.2026; GitHub'dan açılmazsa PC okur)
    ("kamuilan-sbb", "https://kamuilan.sbb.gov.tr/", ILAN_DESENI),
    # MEB: Millî Eğitim Akademisi hazırlık eğitimi, sözleşmeli öğretmen ve personel alım duyuruları
    # (30.11.2026 denetimi: LogiX'in MEB-AGS puanı var; duyurular personel.meb.gov.tr ve akademi.meb.gov.tr'de)
    ("meb-personel", "https://personel.meb.gov.tr/", MEB_DUYURU_DESENI, MEB_HARIC),
    ("meb-akademi", "https://akademi.meb.gov.tr/", MEB_DUYURU_DESENI, MEB_HARIC),
    ("meb-haber", "https://www.meb.gov.tr/", MEB_DUYURU_DESENI, MEB_HARIC),
    # Türkiye Maarif Vakfı: yurt içi/dışı öğretmen havuzu ilanları
    ("maarif", "https://turkiyemaarif.org/", r"([öo]ğretmen|e[ğg]itimci|istihdam|ilan|ba[şs]vuru|havuz|kariyer)", None),
    # ilan toplayıcı siteler (ana sayfa)
    ("memurjet", "https://www.memurjet.com/", ILAN_DESENI),
    ("kariyerbankasi", "https://kariyerbankasi.net/", ILAN_DESENI),
    ("kamukadro", "https://kamukadro.com/", ILAN_DESENI),
    ("memuralimilanlari", "https://memuralimilanlari.com/", ILAN_DESENI),
    ("isbilgileri", "https://www.isbilgileri.com/", ILAN_DESENI),
    # akademik (kadro tablosu metin olarak veriliyor)
    ("akademiktr", "https://akademiktr.com/ilan/ogretim-gorevlisi", r"/ilan/"),
    ("akademiktr", "https://akademiktr.com/bolum/matematik/ogretim-gorevlisi", r"/ilan/"),
    ("omu-mezun", "https://mezun.omu.edu.tr/tr/is-hayati/is-staj/akademik-ilanlar", ILAN_DESENI),
]

# Her taramada açık ilanların TAMAMI görülsün (LogiX'in 28 Aralık 2026 talimatı: "önce güncel ilanların hepsini
# tara, ardından yeni çıkan her ilanı"). Yukarıdaki ana sayfalar yalnızca son 10-20 ilanı gösteriyordu
# (memurjet 112 açık ilanın 10'u); bu liste ve kategori sayfaları sayfa sayfa sonuna kadar gezilir.
LISTE_TAM_SAYFALAR = {
    "memurjet": ["https://www.memurjet.com/is-ilanlari"],
    "memuralimilanlari": ["https://memuralimilanlari.com/kategori/" + k for k in (
        "sozlesmeli-personel", "kadrolu-memur", "akademik-personel", "uzman-yardimcisi", "ogretmen",
        "surekli-isci", "gecici-isci", "diger")],
    "kariyerbankasi": ["https://kariyerbankasi.net/kategori/kamu-personeli-alimlari/" + k for k in (
        "", "memur-alimi/", "sozlesmeli-personel-alimlari/", "isci-alimi/")],
    "isbilgileri": ["https://www.isbilgileri.com/haberler/" + k + "/" for k in (
        "kamu-personeli-alimi", "akademik-personel", "belediye-is-ilanlari")],
    "isinolsa": ["https://www.isinolsa.com/" + k + "/" for k in (
        "guncel-kamu-ilanlari", "memur-alimi", "sozlesmeli-personel-alimi", "belediye-personel-alimi",
        "sydv-personel-alimi", "personel-alimi")],
}
LISTE_SAYFALARI.append(("isinolsa", "https://www.isinolsa.com/", ILAN_DESENI))
LISTE_SAYFA_SINIRI = 15      # bir listenin en fazla kaç sayfası gezilsin
LISTE_LINK_LIMIT = 150       # bir kaynaktan bir taramada en fazla kaç yeni ilan açılsın (kalanı sonraki taramada)
SONRAKI_SAYFA_RE = re.compile(r"(?:[?&](?:sayfa|page)=|/(?:page|sayfa)/)(\d+)/?$", re.I)
# İŞKUR "kurum dışı kamu işçi alımı" ilan formları (SYDV, belediye şirketi). İŞKUR'un kendi il listesi robots.txt ile
# kapalı ('/*?*'), form PDF'leri (/medya/) açık; bağlantıları bu sayfa topluyor.
ISKUR_LISTESI = "https://kariyeragaci.com/kamu-isci-alimi/"
ISKUR_LIMIT = 60
ISKUR_AYLAR = ["oca", "sub", "mar", "nis", "may", "haz", "tem", "agu", "eyl", "eki", "kas", "ara"]

# Üniversite sayfaları: ana alan adı; ana sayfa + personel/pdb alt alanları denenir.
# Sıra = öncelik (Ordu'dan uzaklaşarak). Açılmayanlar kaynak_durumu.json'da görünür.
UNIVERSITELER = [
    ("Ordu", "odu.edu.tr"),
    ("Giresun", "giresun.edu.tr"),
    ("Samsun", "omu.edu.tr"), ("Samsun", "samsun.edu.tr"),
    ("Trabzon", "ktu.edu.tr"), ("Trabzon", "trabzon.edu.tr"),
    ("Amasya", "amasya.edu.tr"),
    ("Tokat", "gop.edu.tr"),
    ("Rize", "erdogan.edu.tr"),
    ("Gümüşhane", "gumushane.edu.tr"),
    ("Sinop", "sinop.edu.tr"),
    ("Sivas", "cumhuriyet.edu.tr"), ("Sivas", "sivas.edu.tr"),
    ("Bayburt", "bayburt.edu.tr"),
    ("Çorum", "hitit.edu.tr"),
    ("Artvin", "artvin.edu.tr"),
    ("Erzincan", "ebyu.edu.tr"),
    ("Erzurum", "atauni.edu.tr"),
    ("Kastamonu", "kastamonu.edu.tr"),
    ("Bartın", "bartin.edu.tr"),
    ("Karabük", "karabuk.edu.tr"),
    ("Zonguldak", "beun.edu.tr"),
    ("Bolu", "ibu.edu.tr"),
    ("Düzce", "duzce.edu.tr"),
    ("Yozgat", "bozok.edu.tr"),
]
# Tüm Türkiye (LogiX'in 27 Kasım 2026 talimatı). Karadeniz listesi her çalışmada taranır;
# diğerleri her çalışmada UNI_TUR_ADEDI kadar sırayla (durum.json'daki uni_sira kaldığı yeri tutar).
# Kaynak: Hipo/university-domains-list (TR) + elle eklenenler; eski/öğrenci alan adları çıkarıldı.
TUM_UNIVERSITELER = [
    '29mayis.edu.tr', 'acibadem.edu.tr', 'adiyaman.edu.tr', 'adu.edu.tr', 'afsu.edu.tr', 'agri.edu.tr',
    'agu.edu.tr', 'ahap.edu.tr', 'ahievran.edu.tr', 'akdeniz.edu.tr', 'aksaray.edu.tr', 'aku.edu.tr',
    'alanyaaku.edu.tr', 'alparslan.edu.tr', 'amasya.edu.tr', 'anadolu.edu.tr', 'ankara.edu.tr', 'ankarabilim.edu.tr',
    'ankaramedipol.edu.tr', 'antalya.edu.tr', 'ardahan.edu.tr', 'arel.edu.tr', 'artuklu.edu.tr', 'artvin.edu.tr',
    'asbu.edu.tr', 'atauni.edu.tr', 'atilim.edu.tr', 'atu.edu.tr', 'avrasya.edu.tr', 'aybu.edu.tr',
    'aydin.edu.tr', 'bahcesehir.edu.tr', 'bakircay.edu.tr', 'balikesir.edu.tr', 'bandirma.edu.tr', 'bartin.edu.tr',
    'baskent.edu.tr', 'batman.edu.tr', 'bayburt.edu.tr', 'beu.edu.tr', 'beun.edu.tr', 'beykent.edu.tr',
    'bezmialem.edu.tr', 'bilecik.edu.tr', 'bilgi.edu.tr', 'bilkent.edu.tr', 'bingol.edu.tr', 'biruni.edu.tr',
    'bitlis.edu.tr', 'bogazici.edu.tr', 'bozok.edu.tr', 'btu.edu.tr', 'cag.edu.tr', 'cankaya.edu.tr',
    'cbu.edu.tr', 'comu.edu.tr', 'cu.edu.tr', 'cumhuriyet.edu.tr', 'deu.edu.tr', 'dicle.edu.tr',
    'dogus.edu.tr', 'dpu.edu.tr', 'duzce.edu.tr', 'ebyu.edu.tr', 'ege.edu.tr', 'erbakan.edu.tr',
    'erciyes.edu.tr', 'erdogan.edu.tr', 'erzurum.edu.tr', 'esenyurt.edu.tr', 'eskisehir.edu.tr', 'etu.edu.tr',
    'fatihsultan.edu.tr', 'fbu.edu.tr', 'firat.edu.tr', 'gantep.edu.tr', 'gazi.edu.tr', 'gedik.edu.tr',
    'gelisim.edu.tr', 'gidatarim.edu.tr', 'giresun.edu.tr', 'gop.edu.tr', 'gsu.edu.tr', 'gtu.edu.tr',
    'gumushane.edu.tr', 'hacettepe.edu.tr', 'hakkari.edu.tr', 'halic.edu.tr', 'harran.edu.tr', 'hbv.edu.tr',
    'hitit.edu.tr', 'hku.edu.tr', 'hun.edu.tr', 'ibnhaldun.edu.tr', 'ibu.edu.tr', 'idu.edu.tr',
    'ieu.edu.tr', 'igdir.edu.tr', 'ikcu.edu.tr', 'iku.edu.tr', 'inonu.edu.tr', 'isikun.edu.tr',
    'isparta.edu.tr', 'istanbul.edu.tr', 'istanbulticaret.edu.tr', 'iste.edu.tr', 'istiklal.edu.tr', 'istinye.edu.tr',
    'iszu.edu.tr', 'itu.edu.tr', 'iuc.edu.tr', 'iyte.edu.tr', 'kafkas.edu.tr', 'kapadokya.edu.tr',
    'karabuk.edu.tr', 'karatay.edu.tr', 'karatekin.edu.tr', 'kastamonu.edu.tr', 'kayseri.edu.tr', 'kemerburgaz.edu.tr',
    'khas.edu.tr', 'kilis.edu.tr', 'kirklareli.edu.tr', 'kku.edu.tr', 'kmu.edu.tr', 'konya.edu.tr',
    'kou.edu.tr', 'ksbu.edu.tr', 'ksu.edu.tr', 'ktu.edu.tr', 'ktun.edu.tr', 'ku.edu.tr',
    'lokmanhekim.edu.tr', 'maltepe.edu.tr', 'marmara.edu.tr', 'medeniyet.edu.tr', 'medipol.edu.tr', 'mef.edu.tr',
    'mehmetakif.edu.tr', 'mersin.edu.tr', 'metu.edu.tr', 'mku.edu.tr', 'msgsu.edu.tr', 'msu.edu.tr',
    'mu.edu.tr', 'munzur.edu.tr', 'mus.edu.tr', 'nevsehir.edu.tr', 'nigde.edu.tr', 'nisantasi.edu.tr',
    'nku.edu.tr', 'nny.edu.tr', 'odu.edu.tr', 'ogu.edu.tr', 'ohu.edu.tr', 'okan.edu.tr',
    'omu.edu.tr', 'osmaniye.edu.tr', 'ostimteknik.edu.tr', 'ozal.edu.tr', 'ozu.edu.tr', 'ozyegin.edu.tr',
    'pau.edu.tr', 'pirireis.edu.tr', 'rumeli.edu.tr', 'sabanciuniv.edu', 'sakarya.edu.tr', 'samsun.edu.tr',
    'sanko.edu.tr', 'sau.edu.tr', 'sbu.edu.tr', 'sdu.edu.tr', 'selcuk.edu.tr', 'siirt.edu.tr',
    'sinop.edu.tr', 'sirnak.edu.tr', 'subu.edu.tr', 'tarsus.edu.tr', 'tau.edu.tr', 'tedu.edu.tr',
    'thk.edu.tr', 'ticaret.edu.tr', 'tinaztepe.edu.tr', 'topkapi.edu.tr', 'toros.edu.tr', 'trakya.edu.tr',
    'ufuk.edu.tr', 'uludag.edu.tr', 'usak.edu.tr', 'uskudar.edu.tr', 'yalova.edu.tr', 'yasar.edu.tr',
    'ybu.edu.tr', 'yeditepe.edu.tr', 'yeniyuzyil.edu.tr', 'yildiz.edu.tr', 'yuksekihtisasuniversitesi.edu.tr', 'yyu.edu.tr',
    'zonguldak.edu.tr',
]
UNI_TUR_ADEDI = 45
# Ana sayfa bazen 404/yönlendirme verir (ör. /tr); bu yüzden birkaç adres denenir.
UNI_ALT_ALANLAR = ["www.{d}/", "www.{d}/tr", "{d}/", "personel.{d}/", "pdb.{d}/"]
UNI_DESENI = (r"(ilan|al[ıi]m|[öo]ğretim (g[öo]revlisi|eleman|[üu]yesi)|akademik personel|"
              r"s[öo]zle[şs]meli|personel al|kadro|duyuru)")
UNI_HARIC = r"(yeme[ğk]|men[üu]|sat[ıi]n alma|ihale|kiralama|i[şs]g[üu]c[üu] uyum|sonu[çc]|kazanan|mezuniyet t[öo]ren|kutla|tebrik)"
UNI_LINK_LIMIT = 12          # üniversite başına en fazla kaç yeni bağlantı açılsın

# ---- Yerel kurumlar (LogiX'in 27 Kasım 2026 talimatı: 12 Karadeniz ili)
# Belediye, il özel idaresi, valilik/kaymakamlık (SYDV duyuruları dâhil), il/ilçe MEM.
# Alan adları kalıptan üretilir; açılmayanlar kaynak_durumu.json'da "açılmadı" görünür
# ve haftalık görev o kurumu WebSearch ile tamamlar.
ORDU_ILCELER = ["altinordu", "fatsa", "unye", "persembe", "golkoy", "korgan", "kumru",
                "aybasti", "ulubey", "mesudiye", "akkus", "caybasi", "ikizce", "kabaduz",
                "kabatas", "camas", "catalpinar", "gulyali", "gurgentepe"]
KARADENIZ_ILLER = [("Giresun", "giresun"), ("Samsun", "samsun"), ("Trabzon", "trabzon"),
                   ("Amasya", "amasya"), ("Tokat", "tokat"), ("Rize", "rize"),
                   ("Gümüşhane", "gumushane"), ("Sinop", "sinop"), ("Sivas", "sivas"),
                   ("Bayburt", "bayburt"), ("Çorum", "corum")]
KARADENIZ_IL_ADLARI = {il for il, _ in KARADENIZ_ILLER}
OZEL_IDARELI = ["giresun", "amasya", "tokat", "rize", "gumushane", "sinop", "sivas", "bayburt", "corum"]
BUYUK_ILCELER = {
    "Samsun": ["atakum", "ilkadim", "canik", "tekkekoy", "bafra", "carsamba", "terme", "vezirkopru", "havza"],
    "Trabzon": ["ortahisar", "akcaabat", "of", "arakli", "yomra", "vakfikebir"],
    "Giresun": ["bulancak", "espiye", "gorele", "tirebolu", "sebinkarahisar"],
    "Tokat": ["erbaa", "niksar", "turhal", "zile"],
    "Amasya": ["merzifon", "suluova"],
    "Rize": ["cayeli", "ardesen"],
    "Sivas": ["susehri", "sarkisla"],
    "Çorum": ["sungurlu", "osmancik", "iskilip"],
    "Sinop": ["boyabat", "gerze"],
    "Gümüşhane": ["kelkit"],
}
# Konu: bağlantı metninde kadro/personel türü geçmeli
YEREL_KONU = (r"(memur|personel|s[öo]zle[şs]meli|zab[ıi]ta|itfaiye|istihdam|kadro|g[öo]revli|"
              r"sosyal yard[ıi]m ve inceleme|sydv|vakf|[öo]ğretmen|e[ğg]itmen|usta [öo]ğretici|"
              r"kurs [öo]ğret|et[üu]t merkez|eleman|uzman|b[üu]ro)")
# Eylem: ayrıca bir alım/ilan/başvuru sözcüğü geçmeli (yalnızca "Zabıta Müdürlüğü" menüsü,
# "Öğretmenler Günü mesajı" gibi bağlantılar 27.11.2026 taramasında boş yere kotayı dolduruyordu)
YEREL_EYLEM = (r"(al[ıi]m|al[ıi]nacak|alacak|al[ıi]yor|ilan|ba[şs]vuru|s[ıi]nav|istihdam|aran[ıi]yor|"
               r"ihtiya[çc]|g[öo]revlendir|i[şs]e al|m[üu]lakat|duyuru)")
PERSONEL_DESENI = rf"(sosyal yard[ıi]m ve inceleme g[öo]revlisi|^(?=.*{YEREL_KONU})(?=.*{YEREL_EYLEM}))"
MEM_DESENI = (r"([üu]cretli [öo]ğretmen|s[öo]zle[şs]meli [öo]ğretmen|usta [öo]ğretici|"
              rf"^(?=.*(matematik|[öo]ğretmen|personel|e[ğg]itmen))(?=.*{YEREL_EYLEM}))")
YEREL_HARIC = (r"(ihale|kiraya|kiralama|sat[ıi][şs] ilan|imar plan|meclis karar|asfalt|konser|festival|"
               r"etkinli|yar[ıi][şs]ma|anma|tebrik|ziyaret|[öo]ğretmenler g[üu]n|mesaj|kutla|"
               r"e[ğg]itimi ver|toplant|denetim|y[öo]netmeli|g[öo]revde y[üu]kselme|unvan de[ğg]i[şs]|"
               r"sonu[çc]|kazanan|ba[şs][ıi]m[ıi]z sa[ğg]|ta[şs][ıi]n[ıi]r mal|as[ıi]l.{0,3}yedek|zirve|projeler)")
YEREL_LINK_LIMIT = 8
# Halk Eğitim Merkezi duyuruları (30.11.2026 denetimi): ücretli usta öğretici başvuruları her yıl Ağustos'ta
# e-Yaygın'dan alınır, dönem dışı ihtiyaç ilanları HEM sitelerinde yayımlanır.
HEM_DESENI = (r"(usta [öo]ğretici|[üu]cretli [öo]ğretmen|kurs [öo]ğretmen|e[ğg]itici ihtiya|e-yayg[ıi]n|"
              rf"^(?=.*(matematik|[öo]ğretmen|e[ğg]itmen|e[ğg]itici|usta))(?=.*{YEREL_EYLEM}))")


def _yerel_listesi():
    k = []  # (il, tür, alan adı, desen)
    k.append(("Ordu", "belediye", "ordu.bel.tr", PERSONEL_DESENI))
    k.append(("Ordu", "valilik", "ordu.gov.tr", PERSONEL_DESENI))
    k.append(("Ordu", "mem", "ordu.meb.gov.tr", MEM_DESENI))
    for d in ORDU_ILCELER:
        k.append(("Ordu", "belediye", f"{d}.bel.tr", PERSONEL_DESENI))
        k.append(("Ordu", "kaymakamlik", f"{d}.gov.tr", PERSONEL_DESENI))
        k.append(("Ordu", "mem", f"{d}.meb.gov.tr", MEM_DESENI))
        k.append(("Ordu", "hem", f"{d}hem.meb.k12.tr", HEM_DESENI))
    for il, d in KARADENIZ_ILLER:
        k.append((il, "hem", f"{d}hem.meb.k12.tr", HEM_DESENI))
        k.append((il, "belediye", f"{d}.bel.tr", PERSONEL_DESENI))
        k.append((il, "valilik", f"{d}.gov.tr", PERSONEL_DESENI))
        k.append((il, "mem", f"{d}.meb.gov.tr", MEM_DESENI))
        if d in OZEL_IDARELI:
            k.append((il, "ozelidare", f"{d}ozelidare.gov.tr", PERSONEL_DESENI))
        for ilce in BUYUK_ILCELER.get(il, []):
            k.append((il, "belediye", f"{ilce}.bel.tr", PERSONEL_DESENI))
    return k


YEREL_KURUMLAR = _yerel_listesi()

# ---- Türkiye geneli yerel kurumlar (LogiX'in 27 Kasım 2026 talimatı: "her zaman tüm Türkiye")
# Karadeniz dışındaki 69 ilde il belediyesi, valilik, il MEM ve (büyükşehir olmayan illerde) il özel idaresi.
# Her çalışmada YEREL_TUR_ADEDI kadarı sırayla taranır (durum.json'da yerel_sira).
BUYUKSEHIRLER = {"Adana", "Ankara", "Antalya", "Aydın", "Balıkesir", "Bursa", "Denizli", "Diyarbakır",
                 "Erzurum", "Eskişehir", "Gaziantep", "Hatay", "İstanbul", "İzmir", "Kahramanmaraş",
                 "Kayseri", "Kocaeli", "Konya", "Malatya", "Manisa", "Mardin", "Mersin", "Muğla", "Ordu",
                 "Sakarya", "Samsun", "Tekirdağ", "Trabzon", "Şanlıurfa", "Van"}
IL_SLUG_OZEL = {"Afyonkarahisar": "afyon"}
YEREL_TUR_ADEDI = 70


def _slug(ad):
    t = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")
    return IL_SLUG_OZEL.get(ad, ad.translate(t).lower().replace(" ", ""))


def _turkiye_yerel_listesi():
    karadeniz = {"Ordu"} | {il for il, _ in KARADENIZ_ILLER}
    k = []
    for il in ILLER:
        if il in karadeniz:
            continue
        d = _slug(il)
        tam = il.translate(str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")).lower()
        k.append((il, "belediye", "ibb.istanbul" if il == "İstanbul" else f"{d}.bel.tr", PERSONEL_DESENI))
        k.append((il, "valilik", f"{tam}.gov.tr", PERSONEL_DESENI))
        k.append((il, "mem", f"{d}.meb.gov.tr", MEM_DESENI))
        if il not in BUYUKSEHIRLER:
            k.append((il, "ozelidare", f"{d}ozelidare.gov.tr", PERSONEL_DESENI))
    return k


YEREL_TURKIYE = None  # main() içinde doldurulur (ILLER aşağıda tanımlı)
YEREL_ALT_YOLLAR = ["", "duyurular", "ilanlar"]

# ---- Bilgisayar okuyucusu görevleri (LogiX'in 27 Kasım 2026 talimatı: GitHub'dan açılmayanlar otomatik
# bilgisayara kaysın). Bu çalışmada GitHub'dan açılamayan (robots engeli OLMAYAN) sayfalar pc/pc_gorevleri.json'a
# yazılır; LogiX'in bilgisayarındaki pc/kk_tara.ps1 bunları Edge ile açıp pc/pc_sonuclar.json olarak geri yükler.
def _ILANGOV_ARAMA(sorgu, ad, limit):
    return {"anahtar": f"ilangovtr-{ad}", "url": [f"https://www.ilan.gov.tr/ilan/tum-ilanlar?q={sorgu}"],
            "href_deseni": r"/ilan/\d{6,}/", "baglanti_deseni": "",
            "haric": r"tebligat|ihale|kiralama|sat[ıi][şs]|icra|acente|kira|arsa|ta[şs][ıi]nmaz|alacakl|konkordato|iflas|tasfiye",
            "limit": limit, "ek": {},
            "liste_sayfa_deseni": r"tum-ilanlar.*[?&](p|page|sayfa|currentpage|pagenumber|pageindex)=\d+",
            "liste_sayfa_sayisi": 2}


PC_GOREVLERI = [{
    "anahtar": "ilangovtr", "url": ["https://www.ilan.gov.tr/ilan/tum-ilanlar/personel-alimi?ats=5"],
    "href_deseni": r"/ilan/\d{6,}/", "baglanti_deseni": "",
    "haric": r"tebligat|ihale|kiralama|sat[ıi][şs]|icra|acente|alacakl|konkordato|iflas|tasfiye", "limit": 40, "ek": {},
    "liste_sayfa_deseni": r"personel-alimi.*[?&](p|page|sayfa|currentpage|pagenumber|pageindex)=\d+",
    "liste_sayfa_sayisi": 3}, {
    # LogiX 30.11.2026: ilan.gov.tr'de anahtar kelime aramaları (tüm kategoriler; ihale/icra vb. elenir).
    # PC okuyucusu bir görevin url listesini YEDEK adres sayar (ilk açılanı okur), bu yüzden her arama ayrı görev.
    **_ILANGOV_ARAMA("Matematik", "matematik", 20)}, {
    **_ILANGOV_ARAMA("%C3%B6%C4%9Fretim%20g%C3%B6revlisi", "ogretim-gorevlisi", 15)}, {
    **_ILANGOV_ARAMA("%C3%B6%C4%9Fretmen", "ogretmen", 15)}]
for _g in PC_GOREVLERI:
    _g.setdefault("oncelik", 1)

# Ordu Üniversitesi (LogiX'e en yakın üniversite) GitHub'dan (yurt dışı) hiç açılmıyor: 30.11.2026 denetimi.
# Personel Daire Başkanlığı (tüm ilanlar ve sonuçlar), Fatsa MYO, Ünye MYO ve ana sayfa bilgisayardan okunur.
ODU_BIRIMLERI = [("odu-pdb", "https://pdb.odu.edu.tr/"), ("odu-fatsa-myo", "https://fmyo.odu.edu.tr/"),
                 ("odu-unye-myo", "https://umyo.odu.edu.tr/"), ("odu-ana", "https://www.odu.edu.tr/")]
for _ad, _url in ODU_BIRIMLERI:
    PC_GOREVLERI.append({"anahtar": _ad, "url": [_url], "href_deseni": "", "haric": "",
                         "baglanti_deseni": r"(ilan|al[ıi]m|[öo]ğretim (g[öo]revlisi|eleman|[üu]yesi)|akademik personel|"
                                            r"s[öo]zle[şs]meli|personel al|kadro|ders [üu]cret|2547|31\. madde|50/d)",
                         "limit": 10, "ek": {"il": "Ordu"}, "oncelik": 1})
# Kariyer Kapısı ilan ayrıntıları (liste API'si yalnızca başlık ve tarih veriyor): ana sayfadaki "İlana Git"
# bağlantıları Edge ile açılır. Bağlantı biçimi bilinmediği için GUID içeren her bağlantı denenir.
# Kariyer Kapısı ilan ayrıntı sayfaları: robots.txt izin vermiyor (1.12.2026, bilgisayar okuyucusu); görev kaldırıldı.
# İlan listesi (başlık, kurum, tarihler) bilgisayar okuyucusunun Kariyer Kapısı API okumasından gelmeye devam ediyor.
# Ayrıntı sayfası oturuma bağlı olan, ama liste satırı kurum/kadro/tarih bilgisini taşıyan kaynaklar: sayfa açılmaz,
# satır metni kayıt olur (kamuilan.sbb.gov.tr 'ilanDetay.aspx?kod=...' yeni oturumda 404 veriyor).
YALNIZ_LISTE_KAYNAKLARI = {"kamuilan-sbb"}


def pc_gorev_ekle(anahtar, urller, desen, haric, limit, ek=None, tum_url=False, oncelik=None, yalniz_liste=False):
    if kaynak[anahtar]["robots"]:
        return   # robots.txt gerçekten yasaklıyorsa bilgisayardan da açılmaz
    if any(g["anahtar"] == anahtar for g in PC_GOREVLERI):
        return
    il = (ek or {}).get("il", "")
    if oncelik is None:
        oncelik = 2 if il == "Ordu" else (3 if il in KARADENIZ_IL_ADLARI else 5)
    PC_GOREVLERI.append({"anahtar": anahtar, "url": urller, "href_deseni": "", "baglanti_deseni": desen,
                         "haric": haric or "", "limit": limit, "ek": ek or {}, "tum_url": tum_url,
                         "oncelik": oncelik, **({"yalniz_liste": True} if yalniz_liste else {})})

ILLER = ["Adana", "Adıyaman", "Afyonkarahisar", "Ağrı", "Aksaray", "Amasya", "Ankara", "Antalya",
         "Ardahan", "Artvin", "Aydın", "Balıkesir", "Bartın", "Batman", "Bayburt", "Bilecik",
         "Bingöl", "Bitlis", "Bolu", "Burdur", "Bursa", "Çanakkale", "Çankırı", "Çorum", "Denizli",
         "Diyarbakır", "Düzce", "Edirne", "Elazığ", "Erzincan", "Erzurum", "Eskişehir", "Gaziantep",
         "Giresun", "Gümüşhane", "Hakkari", "Hatay", "Iğdır", "Isparta", "İstanbul", "İzmir",
         "Kahramanmaraş", "Karabük", "Karaman", "Kars", "Kastamonu", "Kayseri", "Kilis",
         "Kırıkkale", "Kırklareli", "Kırşehir", "Kocaeli", "Konya", "Kütahya", "Malatya", "Manisa",
         "Mardin", "Mersin", "Muğla", "Muş", "Nevşehir", "Niğde", "Ordu", "Osmaniye", "Rize",
         "Sakarya", "Samsun", "Şanlıurfa", "Siirt", "Sinop", "Şırnak", "Sivas", "Tekirdağ", "Tokat",
         "Trabzon", "Tunceli", "Uşak", "Van", "Yalova", "Yozgat", "Zonguldak"]
# İl adı geçmeyen kurum adları -> il
KURUM_IL = {
    "ondokuz mayıs": "Samsun", "karadeniz teknik": "Trabzon", "recep tayyip erdoğan": "Rize",
    "gaziosmanpaşa": "Tokat", "hitit": "Çorum", "sivas cumhuriyet": "Sivas", "cumhuriyet üniversitesi": "Sivas",
    "atatürk üniversitesi": "Erzurum", "bülent ecevit": "Zonguldak", "abant izzet baysal": "Bolu",
    "bozok": "Yozgat", "binali yıldırım": "Erzincan", "çoruh": "Artvin", "doğu karadeniz kalkınma": "Trabzon",
    "orta karadeniz kalkınma": "Samsun", "fatsa": "Ordu", "ünye": "Ordu", "altınordu": "Ordu",
    "bafra": "Samsun", "çarşamba": "Samsun", "atakum": "Samsun", "ilkadım": "Samsun",
}
AYLAR = {"ocak": 1, "şubat": 2, "subat": 2, "mart": 3, "nisan": 4, "mayıs": 5, "mayis": 5,
         "haziran": 6, "temmuz": 7, "ağustos": 8, "agustos": 8, "eylül": 9, "eylul": 9,
         "ekim": 10, "kasım": 11, "kasim": 11, "aralık": 12, "aralik": 12}

# ---------------------------------------------------------------- yardımcılar
oturum = requests.Session()
oturum.headers.update({"User-Agent": UA, "Accept-Language": "tr-TR,tr;q=0.9"})
_robots = {}
_son_istek = {}  # site -> son istek zamanı (siteye göre nazik bekleme)
gunluk_yeni = []  # bu çalışmada bulunanlar
kaynak = defaultdict(lambda: {"istek": 0, "ok": 0, "kayit": 0, "kodlar": {}, "robots": 0,
                              "hata": 0, "not": ""})


def log(*a):
    print(*a, flush=True)


def gecen_dk():
    return (time.time() - BASLANGIC_ZAMANI) / 60


def sure_bitti(pay=1.0):
    return gecen_dk() >= SURE_LIMIT_DK * pay


def bugun():
    return dt.date.today()


def engelli_mi(url):
    host = (urlparse(url).hostname or "").lower()
    return any(host == d or host.endswith("." + d) for d in ENGELLI_ALANLAR)


ROBOTS_ULASILAMADI = object()


def robots_izin(url):
    p = urlparse(url)
    kok = f"{p.scheme}://{p.netloc}"
    if kok not in _robots:
        rp = urllib.robotparser.RobotFileParser()
        try:
            r = oturum.get(kok + "/robots.txt", timeout=ZAMAN_ASIMI)
            if r.status_code >= 500:
                rp = ROBOTS_ULASILAMADI        # okunamadı -> girme (ama yasak sayma)
            elif r.status_code >= 400:
                rp.parse([])                   # robots yok -> serbest (RFC 9309)
            else:
                rp.parse(r.text.splitlines())
        except requests.RequestException:
            rp = ROBOTS_ULASILAMADI
        _robots[kok] = rp
    rp = _robots[kok]
    if rp is ROBOTS_ULASILAMADI:
        return False
    return bool(rp and rp.can_fetch(UA, url))


def robots_ulasilamadi(url):
    """robots.txt'ye hiç ulaşılamadıysa (yurt dışı engeli, zaman aşımı, 5xx) True.
    Bu durum 'yasak' değildir: site GitHub'dan açılmıyor demektir; bilgisayar okuyucusu Türkiye'den
    robots.txt'yi kendisi okuyup karar verir (30.11.2026 denetimi: odu.edu.tr, ulubey.meb.gov.tr vb.
    bu yüzden hiç taranmıyordu)."""
    p = urlparse(url)
    return _robots.get(f"{p.scheme}://{p.netloc}") is ROBOTS_ULASILAMADI


def getir(url, kaynak_adi=None):
    """Sayfayı getirir. Engelli/robots yasaklıysa ya da hata olursa None döner.
    404/410 yanıtı nesne olarak döner (memurlar.net'te 'böyle ilan yok' demektir)."""
    k = kaynak[kaynak_adi] if kaynak_adi else None
    if engelli_mi(url):
        log("  atlandı (engelli alan):", url)
        return None
    if not robots_izin(url):
        if robots_ulasilamadi(url):
            log("  atlandı (robots.txt'ye ulaşılamadı, site erişilemez):", url)
            if k is not None:
                k["hata"] += 1
                k["ulasilamadi"] = k.get("ulasilamadi", 0) + 1
        else:
            log("  atlandı (robots):", url)
            if k is not None:
                k["robots"] += 1
        return None
    host = urlparse(url).hostname or ""
    gecen = time.time() - _son_istek.get(host, 0)
    if gecen < BEKLEME:
        time.sleep(BEKLEME - gecen)
    _son_istek[host] = time.time()
    if k is not None:
        k["istek"] += 1
    try:
        r = oturum.get(url, timeout=ZAMAN_ASIMI, allow_redirects=True)
    except requests.RequestException as e:
        log("  hata:", url, type(e).__name__)
        if k is not None:
            k["hata"] += 1
        return None
    if k is not None:
        kod = str(r.status_code)
        k["kodlar"][kod] = k["kodlar"].get(kod, 0) + 1
        if r.status_code == 200:
            k["ok"] += 1
    if r.status_code != 200:
        log("  durum", r.status_code, url)
        return r if r.status_code in (404, 410) else None
    return r


def temiz_metin(el):
    for t in el(["script", "style", "noscript", "nav", "header", "footer", "form", "iframe"]):
        t.decompose()
    satirlar = [s.strip() for s in el.get_text("\n").splitlines()]
    cikti, onceki = [], None
    for s in satirlar:
        if s and s != onceki:
            cikti.append(s)
        onceki = s
    return "\n".join(cikti)


def ana_icerik(soup):
    """Başlığın (h1) bulunduğu, yeterince metin içeren en küçük kapsayıcıyı alır."""
    h1 = soup.find("h1")
    el = h1
    while el is not None and el.parent is not None:
        el = el.parent
        if len(el.get_text(" ", strip=True)) > 1500:
            return el
    return soup.body or soup


# ---------------------------------------------------------------- tarih / il / tür
def tarih_iso(metin):
    """'4 Aralık 2026', '04.12.2026', '2026-12-04T..' -> '2026-12-04'."""
    if not metin:
        return ""
    m = re.search(r"(20\d\d)-(\d\d)-(\d\d)", metin)
    if m:
        return f"{m.group(1)}-{m.group(2)}-{m.group(3)}"
    m = re.search(r"\b(\d{1,2})[./](\d{1,2})[./](20\d\d)\b", metin)
    if m:
        return _gun_yap(int(m.group(3)), int(m.group(2)), int(m.group(1)))
    m = re.search(r"\b(\d{1,2})\s+([A-Za-zÇĞİÖŞÜçğıöşü]+)\s+(20\d\d)\b", metin)
    if m:
        ay = AYLAR.get(m.group(2).lower().replace("i̇", "i"))
        if ay:
            return _gun_yap(int(m.group(3)), ay, int(m.group(1)))
    return ""


def _gun_yap(yil, ay, gun):
    """Geçersiz günü (ilan metnindeki '31 Kasım' gibi yazım hataları) ay sonuna çeker."""
    if not (1 <= ay <= 12 and 1 <= gun <= 31):
        return ""
    import calendar
    gun = min(gun, calendar.monthrange(yil, ay)[1])
    return dt.date(yil, ay, gun).isoformat()


_TARIH = r"(\d{1,2}[./]\d{1,2}[./]20\d\d|\d{1,2}\s+[a-zçğıöşü]+\s+20\d\d)"


def son_tarih_ara(metin):
    """Başlıkta son başvuru yoksa metinden bulmaya çalışır (ör. 'son başvuru tarihi (11.12.2026)',
    '23/11/2026 tarihinden başlayarak 06/12/2026', '2 Kasım 2026 ile 16 Kasım 2026 tarihleri arasında')."""
    k = kucuk(metin or "")
    m = re.search(r"son\s+ba[şs]vuru[^0-9\n]{0,40}?" + _TARIH, k)
    if m and tarih_iso(m.group(1)):
        return m.group(1)
    m = re.search(_TARIH + r"[^0-9\n]{0,60}?(?:-|–|ile|ila|ba[şs]layarak|itibaren)[^0-9\n]{0,40}?" + _TARIH, k)
    if m and tarih_iso(m.group(2)):
        return m.group(2)
    m = re.search(r"(\d{1,2})\s*(?:-|–)\s*(\d{1,2})\s+([a-zçğıöşü]+)\s+(20\d\d)", k)  # '7-10 aralık 2026'
    if m and tarih_iso(f"{m.group(2)} {m.group(3)} {m.group(4)}"):
        return f"{m.group(2)} {m.group(3)} {m.group(4)}"
    return ""


# Bitiş bildiren bağlamlar: "... 31 Aralık 2026 ... sona erecek", "başlayıp 31.12.2026", "tarihine kadar" vb.
_BITIS_ONCE = r"(?:ba[şs]lay[ıi]p|ba[şs]layarak|ile|ila|-|–)\s*(?:[a-zçğıöşü]+\s+)?"
_BITIS_SONRA = r"[^.\n]{0,40}?(?:sona erecek|sona erer|bitecek|biter|tarihine kadar|tarihleri aras[ıi]nda|mesai bitimine kadar)"


def bitis_tarihleri(metin):
    """Metindeki başvuru BİTİŞ tarihlerini (ISO) döndürür; son başvuru tarihini düzeltmek için."""
    k = kucuk(metin or "")
    bulunan = set()

    def basvuru_baglami(bas):
        # Tarihten önceki 150 karakterde 'başvuru' geçmeli; ondan sonra sınav/mülakat sözü geçmemeli
        # (sınav tarih aralıkları başvuru bitişi sanılmasın).
        onu = k[max(0, bas - 150):bas]
        i = max(onu.rfind("başvur"), onu.rfind("basvur"), onu.rfind("müracaat"))
        return i >= 0 and not re.search(r"s[ıi]nav|m[üu]lakat|s[öo]zl[üu]|yaz[ıi]l[ıi]|tebli[ğg]|ilan edilecek", onu[i:])

    for m in re.finditer(_TARIH + _BITIS_SONRA, k):
        t = tarih_iso(m.group(1))
        if t and basvuru_baglami(m.start()):
            bulunan.add(t)
    for m in re.finditer(_BITIS_ONCE + _TARIH + r"[^.\n]{0,40}?(?:sona|bit|kadar|aras[ıi]nda)", k):
        t = tarih_iso(m.group(1))
        if t and basvuru_baglami(m.start()):
            bulunan.add(t)
    return sorted(bulunan)


def son_tarihleri_duzelt(durum=None):
    """Kaynağın verdiği son başvuru tarihi (ör. memurlar.net başlığı) ilan metnindeki bitiş tarihinden
    ERKENSE metindeki tarihi esas alır. Örnek: Sağlık Bakanlığı 35 müfettiş yardımcısı — başlık
    '12 Aralık', metin 'başvurular 21 Aralık'ta başlayıp 31 Aralık'ta sona erecektir'. Erken tarih
    ilanı vaktinden önce 'kapandı' saydırıp kaçırır; geç tarih yalnızca ilanı listede tutar."""
    if not os.path.exists(INDEX_DOSYASI):
        return
    with open(INDEX_DOSYASI, encoding="utf-8") as f:
        satirlar = [json.loads(x) for x in f if x.strip()]
    degisen = 0
    for k in satirlar:
        sb = k.get("son_basvuru_iso")
        if not sb or k.get("son_basvuru_metin_kontrol"):
            continue
        yol = k.get("dosya") and (k["dosya"] if os.path.isabs(k["dosya"]) else os.path.join(KOK, k["dosya"]))
        if not yol or not os.path.exists(yol):
            continue
        with open(yol, encoding="utf-8") as f:
            metin = f.read()
        govde = metin.split("## Metin", 1)[-1]
        sinir = (dt.date.fromisoformat(sb) + dt.timedelta(days=60)).isoformat()
        adaylar = [t for t in bitis_tarihleri(govde) if sb < t <= sinir]
        k["son_basvuru_metin_kontrol"] = 1
        if adaylar:
            k["son_basvuru_kaynak_tarihi"] = sb
            k["son_basvuru_iso"] = adaylar[-1]
            k["guncellendi"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
            degisen += 1
            # Kapanmış sanıldığı için tablo OCR'ı atlanmışsa yeniden okunsun
            if (durum is not None and k.get("kaynak") == "memurlar" and k.get("ocr_kalite") == "atlandi"
                    and k.get("tur") != "isci" and adaylar[-1] >= bugun().isoformat() and k.get("ilan_no")):
                kuyruk = durum.setdefault("ocr_bekleyen", [])
                if k["ilan_no"] not in kuyruk:
                    kuyruk.append(k["ilan_no"])
            log(f"[tarih] {k.get('baslik', '')[:60]}: {sb} -> {adaylar[-1]} (ilan metninden)")
    with open(INDEX_DOSYASI, "w", encoding="utf-8") as f:
        for k in satirlar:
            f.write(json.dumps(k, ensure_ascii=False) + "\n")
    if degisen:
        log(f"[tarih] {degisen} kaydın son başvuru tarihi metne göre ileri alındı")


def kucuk(s):
    return s.replace("I", "ı").replace("İ", "i").lower()


def il_bul(baslik, metin):
    for parca in (baslik, metin[:800]):
        kp = kucuk(parca)
        for anahtar, il in KURUM_IL.items():
            if anahtar in kp:
                return il
        for il in ILLER:
            if re.search(r"(?<![a-zçğıöşü])" + re.escape(kucuk(il)), kp):
                return il
    return ""


def tur_bul(baslik):
    b = kucuk(baslik)
    if re.search(r"i̇şçi|işçi|isci", b):
        return "isci"
    if re.search(r"öğretim (üyesi|elemanı|görevlisi)|araştırma görevlisi|akademik", b):
        return "akademik"
    return "kamu"


# ---------------------------------------------------------------- OCR / PDF
def ocr_kalite(metin):
    """Kaba kalite ölçüsü: anlamlı görünen sözcük oranı. 0..1"""
    sozcukler = re.findall(r"\S+", metin)
    if len(sozcukler) < 15:
        return 0.0
    iyi = sum(1 for s in sozcukler
              if re.fullmatch(r"[A-Za-zÇĞİÖŞÜçğıöşü]{3,}[.,:;)]?|\(?\d+[.,)]?|[\d.,/-]+", s))
    return round(iyi / len(sozcukler), 2)


def _tesseract(yol, psm):
    out = subprocess.run(["tesseract", yol, "stdout", "-l", "tur+eng", "--psm", str(psm)],
                         capture_output=True, text=True, timeout=180)
    return out.stdout.strip()


def ocr_gorsel(icerik):
    """Görseli büyütüp gri tona çevirerek OCR'lar; iki sayfa düzeninden iyisini alır.
    Döner: (metin, kalite)"""
    with tempfile.TemporaryDirectory() as d:
        yol = os.path.join(d, "g.png")
        try:
            if Image is not None:
                im = Image.open(io.BytesIO(icerik))
                im = ImageOps.grayscale(im)
                if im.width < 2000:
                    oran = 2000 / im.width
                    im = im.resize((2000, int(im.height * oran)), Image.LANCZOS)
                im = ImageOps.autocontrast(im)
                im.save(yol)
            else:
                with open(yol, "wb") as f:
                    f.write(icerik)
            en_iyi, en_iyi_k = "", -1.0
            for psm in (6, 4):
                m = _tesseract(yol, psm)
                k = ocr_kalite(m)
                if k > en_iyi_k:
                    en_iyi, en_iyi_k = m, k
                if en_iyi_k >= 0.6:   # yeterliyse ikinci düzeni deneme (hız)
                    break
            return en_iyi, en_iyi_k
        except Exception as e:
            return f"[OCR hatası: {e}]", 0.0


def pdf_metin(icerik):
    """Döner: (metin, kalite). Metin katmanı yoksa sayfaları OCR'lar."""
    with tempfile.TemporaryDirectory() as d:
        yol = os.path.join(d, "a.pdf")
        with open(yol, "wb") as f:
            f.write(icerik)
        try:
            out = subprocess.run(["pdftotext", "-layout", "-l", str(EK_PDF_SAYFA), yol, "-"],
                                 capture_output=True, text=True, timeout=180)
            metin = out.stdout.strip()
        except Exception as e:
            return f"[PDF hatası: {e}]", 0.0
        if len(metin) >= 200:
            return metin, 1.0
        try:
            subprocess.run(["pdftoppm", "-r", "250", "-png", "-l", str(EK_OCR_SAYFA), yol, os.path.join(d, "s")],
                           capture_output=True, timeout=300)
            parcalar, kaliteler = [], []
            for ad in sorted(os.listdir(d)):
                if ad.startswith("s") and ad.endswith(".png"):
                    with open(os.path.join(d, ad), "rb") as f:
                        m, k = ocr_gorsel(f.read())
                    parcalar.append(m)
                    kaliteler.append(k)
            k = round(sum(kaliteler) / len(kaliteler), 2) if kaliteler else 0.0
            return (metin + "\n" + "\n".join(parcalar)).strip(), k
        except Exception as e:
            return metin + f"\n[PDF OCR hatası: {e}]", 0.0


GORSEL_ATTR = ("data-src", "data-original", "data-lazy-src", "src")
GORSEL_RE = re.compile(r"\.(jpe?g|png|gif|webp)(\?|$)", re.I)
ATLA_RE = re.compile(r"(headline|thumb|logo|icon|avatar|banner|reklam|ads?/|sprite)", re.I)
# memurlar.net kapak görseli: ilan metni içermez (1.12.2026: 790 kaydın hiçbirinde okunur metin vermedi, 164 kaydın
# OCR kalitesini yalnızca o "düşük" gösteriyordu). Kadro tabloları /common/job/advert/documents/<no>/ altında.
KAPAK_RE = re.compile(r"/common/job/images/\d+/", re.I)


def gorsel_adresleri(soup, sayfa_url, anahtar=None):
    adresler = []
    for img in soup.find_all(["img", "amp-img", "source"]):
        adaylar = [img.get(a) for a in GORSEL_ATTR if img.get(a)]
        if img.get("srcset"):
            adaylar += [p.strip().split(" ")[0] for p in img["srcset"].split(",")]
        for src in adaylar:
            adresler.append(urljoin(sayfa_url, src))
    for a in soup.find_all("a", href=True):          # görsele verilen bağlantılar
        if GORSEL_RE.search(a["href"]):
            adresler.append(urljoin(sayfa_url, a["href"]))
    sonuc, gorulen = [], set()
    for u in adresler:
        if u in gorulen or not GORSEL_RE.search(u) or ATLA_RE.search(u) or KAPAK_RE.search(u):
            continue
        if anahtar and anahtar not in u:
            continue
        gorulen.add(u)
        sonuc.append(u)
    return sonuc


# Ek okuma sınırları (1.12.2026 denetimi: üniversite haber sayfalarının galeri görselleri ve kenar çubuğundaki
# mevzuat PDF'leri her kayda yeniden okunup dosya başına 2-5 MB metin biriktiriyordu; depo bir ayda 325 MB oldu)
EK_PDF_SAYFA = 60          # pdftotext en fazla bu kadar sayfa
EK_OCR_SAYFA = 20          # metin katmanı olmayan PDF'de en fazla bu kadar sayfa OCR'lanır
EK_PARCA_SINIR = 150_000   # tek görsel/PDF metni en fazla (karakter)
EK_TOPLAM_SINIR = 250_000  # bir kaydın ek metni en fazla (karakter)
_EK_OKUNDU = set()         # bu çalışmada okunmuş ek adresleri (aynı eki her sayfada yeniden okumamak için)
# Ana metni uzun olan (haber gibi) sayfalarda eklere yalnızca ilan/alım işareti varsa girilir.
_EK_KAPI = re.compile(r"(al[ıi]m[ıi]?\b|al[ıi]nacak|\balacak|ilan[ıi]?\b|ba[şs]vuru|istihdam|g[öo]revlendirme|"
                      r"s[öo]zle[şs]meli|[üu]cretli|usta [öo]ğretici|[öo]ğretmen|e[ğg]itmen|sydv|"
                      r"[öo]ğretim (?:g[öo]revlisi|eleman)|ara[şs]t[ıi]rma g[öo]revlisi|kadro)")
_EK_SITE_GENELI = re.compile(r"(kvkk|ayd[ıi]nlatma|veri[-_ ]?sahibi|ki[şs]isel[-_ ]?veri|[çc]erez|gizlilik|"
                             r"bilgi[-_ ]?edinme|organizasyon[-_ ]?[şs]emas|orgsema|logo)", re.I)
_EK_KAPI_HARIC = re.compile(r"([öo]ğrenci al|lisans[üu]st[üu] [öo]ğrenci|y[üu]ksek lisans program|doktora program|"
                            r"erasmus|staj hareketlili|burs|sonu[çc]lar[ıi]? (?:a[çc][ıi]kland|ilan)|kazanan)")


def ekleri_coz(soup, sayfa_url, kaynak_adi, anahtar=None, gorsel=True, pdf=True, baslik_metin=None):
    """Sayfadaki ilan görsellerini ve PDF eklerini metne çevirir.
    anahtar (memurlar.net ilan numarası yolu) yoksa yalnızca sayfanın ana içeriğindeki ekler okunur;
    baslik_metin=(başlık, ana metin) verilirse ve metin uzunsa, ilan/alım işareti olmayan sayfada eklere girilmez.
    Döner: (ek_metni, en_dusuk_kalite veya None, görsel adresleri)"""
    parcalar, kaliteler = [], []
    alan = soup if anahtar else ana_icerik(soup)
    gorseller = gorsel_adresleri(alan, sayfa_url, anahtar)
    if anahtar is None and baslik_metin is not None:
        bas, met = (baslik_metin[0] or ""), (baslik_metin[1] or "")
        if _EK_KAPI_HARIC.search(kucuk(bas)) or (
                len(met) >= 300 and not _EK_KAPI.search(kucuk(bas + "\n" + met[:3000]))):
            return "", None, gorseller[:12]
    toplam = 0

    def ekle(baslik, u, metin, k):
        nonlocal toplam
        if len(metin) > EK_PARCA_SINIR:
            metin = metin[:EK_PARCA_SINIR] + f"\n[… kısaltıldı: toplam {len(metin)} karakter]"
        kaliteler.append(k)
        parcalar.append(f"\n--- {baslik}: {u}\n{metin}")
        toplam += len(metin)

    for u in (gorseller[:(12 if anahtar else 6)] if gorsel else []):
        if toplam >= EK_TOPLAM_SINIR:
            break
        if u in _EK_OKUNDU:
            parcalar.append(f"\n--- GÖRSEL (bu çalışmada başka kayıtta okundu): {u}")
            continue
        r = getir(u, kaynak_adi)
        if r is not None and r.status_code == 200 and len(r.content) > 5000:
            _EK_OKUNDU.add(u)
            m, k = ocr_gorsel(r.content)
            ekle(f"GÖRSEL (OCR, kalite {k})", u, m, k)
    gorulen = set()
    for a in alan.find_all("a", href=True):
        u = urljoin(sayfa_url, a["href"])
        if not pdf or not re.search(r"\.pdf(\?|$)", u, re.I) or u in gorulen or _EK_SITE_GENELI.search(u):
            continue
        gorulen.add(u)
        if len(gorulen) > (8 if anahtar else 4) or toplam >= EK_TOPLAM_SINIR:
            break
        if u in _EK_OKUNDU:
            parcalar.append(f"\n--- PDF (bu çalışmada başka kayıtta okundu): {u}")
            continue
        r = getir(u, kaynak_adi)
        if r is not None and r.status_code == 200:
            _EK_OKUNDU.add(u)
            m, k = pdf_metin(r.content)
            ekle(f"PDF (kalite {k})", u, m, k)
    return "\n".join(parcalar), (min(kaliteler) if kaliteler else None), gorseller


def bul(desen, metin):
    m = re.search(desen, metin, re.I)
    return m.group(1).strip() if m else ""


def kalite_etiketi(k):
    if k is None:
        return ""
    return "iyi" if k >= 0.75 else ("orta" if k >= 0.55 else "dusuk")


def kaydet(kaynak_adi, kimlik, url, baslik, metin, ek_metin, meta, sayac=None):
    ay = bugun().strftime("%Y-%m")
    klasor = os.path.join(KOK, "ilanlar", ay)
    os.makedirs(klasor, exist_ok=True)
    dosya = os.path.join(klasor, f"{kaynak_adi}-{kimlik}.md")
    tum = baslik + "\n" + metin + "\n" + (ek_metin or "")
    meta.setdefault("il", il_bul(baslik, metin))
    meta.setdefault("tur", tur_bul(baslik))
    if not meta.get("son_basvuru_iso"):
        sb = meta.get("son_basvuru") or bul(
            r"son\s+ba[şs]vuru(?:\s+tarihi)?\s*:?\s*([0-9]{1,2}[\s./]+[A-Za-zÇĞİÖŞÜçğıöşü0-9]+[\s./]+20[0-9]{2})", tum)
        if not tarih_iso(sb):
            aday = son_tarih_ara(tum)
            # ilan girişinden önceki bir tarih yanlış eşleşmedir (ör. '01 Ekim 2025 – 01 Ekim 2026' konu aralığı)
            esik = meta.get("ilan_giris_iso") or bugun().isoformat()   # giriş tarihi yoksa yalnızca ileri tarih
            if aday and tarih_iso(aday) >= esik:
                # son_basvuru_iso boş kalır (ilan 'tarihi okunamadı' sayılır, elenmez); tahmin ayrı alanda
                meta["son_basvuru_tahmini"] = tarih_iso(aday)
        meta["son_basvuru"] = sb
        meta["son_basvuru_iso"] = tarih_iso(sb)
    with open(dosya, "w", encoding="utf-8") as f:
        f.write(f"# {baslik}\n\n")
        f.write(f"- kaynak: {kaynak_adi}\n- adres: {url}\n"
                f"- alındı: {dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')}\n")
        for k, v in meta.items():
            if v:
                f.write(f"- {k}: {v if not isinstance(v, list) else ' '.join(v)}\n")
        f.write("\n## Metin\n\n" + metin + "\n")
        if ek_metin:
            f.write("\n## Ekler (görsel/PDF metni)\n" + ek_metin + "\n")
    kayit = {"tarih": bugun().isoformat(), "kaynak": kaynak_adi, "kimlik": str(kimlik),
             "adres": url, "baslik": baslik, "dosya": os.path.relpath(dosya, KOK),
             **{k: v for k, v in meta.items() if k != "gorseller"},
             "gorsel_sayisi": len(meta.get("gorseller") or [])}
    with open(INDEX_DOSYASI, "a", encoding="utf-8") as f:
        f.write(json.dumps(kayit, ensure_ascii=False) + "\n")
    gunluk_yeni.append(kayit)
    kaynak[sayac or kaynak_adi]["kayit"] += 1


def durumu_yaz(durum):
    with open(DURUM_DOSYASI, "w", encoding="utf-8") as f:
        json.dump(durum, f, ensure_ascii=False, indent=1)


# ---------------------------------------------------------------- 1) memurlar.net
def memurlar_engelli():
    """Bu çalışmada memurlar.net'e giden her istek 403 aldıysa True (21.12.2026'dan beri Cloudflare engeli).
    Engel dolanılmaz: birkaç istekle denenir, kalkmışsa tarama kaldığı numaradan kendiliğinden sürer."""
    k = kaynak["memurlar"]
    return k["istek"] >= MEMURLAR_ENGEL_SINIRI and k["kodlar"].get("403", 0) == k["istek"]


def memurlar(durum):
    ad = "memurlar"
    son = durum.get("memurlar_son", MEMURLAR_BASLANGIC)
    tekrar = [x for x in durum.get("memurlar_tekrar", []) if x <= son]  # önceki hatalılar
    log(f"[memurlar] {son + 1} numarasından başlanıyor; {len(tekrar)} numara yeniden denenecek")
    hatali = []
    for n in tekrar:
        if sure_bitti(MEMURLAR_PAY) or memurlar_engelli():
            hatali.append(n)
            continue
        if memurlar_tek(n) is None:
            hatali.append(n)
    bos, ardisik_hata, n, bulunan = 0, 0, son + 1, 0
    while n <= son + MEMURLAR_TUR_LIMIT and bos < MEMURLAR_ARDISIK_BOS:
        if sure_bitti(MEMURLAR_PAY):
            kaynak[ad]["not"] = f"süre bütçesi doldu, {n} numarasında kalındı"
            break
        sonuc = memurlar_tek(n)
        if sonuc is None:          # ağ/sunucu/erişim hatası: sonra tekrar dene
            hatali.append(n)
            ardisik_hata += 1
            if ardisik_hata >= MEMURLAR_ENGEL_SINIRI and memurlar_engelli():
                kaynak[ad]["not"] = "site GitHub sunucularını engelliyor (403); yeni ilanlar buradan okunamıyor"
                break
            if ardisik_hata >= MEMURLAR_ARDISIK_HATA:
                kaynak[ad]["not"] = f"art arda {ardisik_hata} erişim hatası: site bu çalışmada kapalı sayıldı"
                break
            n += 1
            continue
        ardisik_hata = 0
        if sonuc is False:         # böyle bir ilan yok
            bos += 1
            n += 1
            continue
        bos = 0
        bulunan += 1
        durum["memurlar_son"] = n
        durum["memurlar_son_ilerleme"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
        if bulunan % 20 == 0:
            durumu_yaz(durum)
        n += 1
    son_bulunan = durum.get("memurlar_son", son)
    if bos >= MEMURLAR_ARDISIK_BOS and not kaynak[ad]["not"]:
        # Art arda 'ilan yok' (404) = en yeni ilana yetişildi; site açık sayılır
        kaynak[ad]["ok"] = max(kaynak[ad]["ok"], 1)
        kaynak[ad]["not"] = f"güncel: en yeni ilan {son_bulunan}, sonrası henüz yayımlanmamış"
    durum["memurlar_tekrar"] = sorted(set(x for x in hatali if x <= son_bulunan))[-300:]
    log(f"[memurlar] {bulunan} ilan kaydedildi, son numara {son_bulunan}, "
        f"{len(durum['memurlar_tekrar'])} numara sonraki tura kaldı")


MEMURLAR_BOSLUK_PENCERE = 600   # son N numara içindeki boşluklar
MEMURLAR_BOSLUK_LIMIT = 40      # bir çalışmada en fazla kaç boşluk denensin


def memurlar_bosluklar(durum):
    """Taranırken 404 dönen numaralar daha sonra yayımlanabiliyor (30.11.2026 denetimi: 86301-87120 arasında
    13 boşluk vardı). Son MEMURLAR_BOSLUK_PENCERE numaradaki boşluklar günde bir kez yeniden denenir."""
    ad = "memurlar"
    son = durum.get("memurlar_son")
    if not son or memurlar_engelli():
        return
    bilinen = set()
    for dosya in (INDEX_DOSYASI, ELENEN_DOSYASI):
        if os.path.exists(dosya):
            with open(dosya, encoding="utf-8") as f:
                for x in f:
                    try:
                        k = json.loads(x)
                    except ValueError:
                        continue
                    if k.get("kaynak") == ad and k.get("ilan_no"):
                        bilinen.add(int(k["ilan_no"]))
    bugun_s = bugun().isoformat()
    kontrol = durum.get("memurlar_bosluk_kontrol", {})
    alt = max(MEMURLAR_BASLANGIC + 1, son - MEMURLAR_BOSLUK_PENCERE)
    adaylar = [n for n in range(alt, son) if n not in bilinen and kontrol.get(str(n)) != bugun_s]
    yeni = 0
    for n in adaylar[-MEMURLAR_BOSLUK_LIMIT:]:
        if sure_bitti(MEMURLAR_PAY + 0.08):
            break
        sonuc = memurlar_tek(n)
        if sonuc is None:
            continue           # erişim hatası: yarın değil, sonraki çalışmada yeniden
        kontrol[str(n)] = bugun_s
        if sonuc is True:
            yeni += 1
            log(f"[memurlar] boşluk {n}: geç yayımlanmış ilan bulundu ve kaydedildi")
    durum["memurlar_bosluk_kontrol"] = {a: v for a, v in kontrol.items() if int(a) >= alt}
    if adaylar:
        log(f"[memurlar] boşluk denetimi: {len(adaylar)} boş numara, {yeni} geç yayımlanan ilan")


_MEMURLAR_DIGER = re.compile(r"^\s*(?:[İi]lgili [İi]lanlar|[ÇC]ok Okunan(?: [İi]lanlar)?)\s*$", re.I | re.M)


def memurlar_kirp(metin):
    """Yeni sayfa düzeninde ilanın altında başka ilanların kartları var ("İlgili İlanlar", "Çok Okunan İlanlar");
    onların tarihi ve başlığı bu ilana karışmasın diye metin orada kesilir."""
    giris = re.search(r"[İI]lan Giri[şs]", metin)
    m = _MEMURLAR_DIGER.search(metin, giris.end() if giris else 0)
    return metin[:m.start()].rstrip() if giris and m else metin


def memurlar_tek(n):
    """True: kaydedildi, False: ilan yok, None: hata (sonra tekrar denenmeli)."""
    ad = "memurlar"
    url = MEMURLAR_ILAN_ADRESI.format(n=n)
    r = getir(url, ad)
    if r is None:
        return None
    if r.status_code != 200:
        return False
    soup = BeautifulSoup(r.text, "html.parser")
    h1 = soup.find("h1")
    baslik = h1.get_text(" ", strip=True) if h1 else (
        soup.title.string.strip() if soup.title and soup.title.string else "")
    # Var olmayan numara ana sayfaya ya da başka ilana yönlenebilir
    if f"/ilan/{n}/" not in r.url or not baslik:
        return False
    tam = memurlar_kirp(temiz_metin(BeautifulSoup(r.text, "html.parser")))
    metin = memurlar_kirp(temiz_metin(ana_icerik(BeautifulSoup(r.text, "html.parser"))))
    aciklama = soup.find("meta", attrs={"name": "description"})
    sb_metni = ((aciklama.get("content") or "") if aciklama else "") + "\n" + tam   # açıklama her zaman bu ilana ait
    sb = bul(r"Son Ba[şs]vuru(?: Tarihi)?\s*:?\s*([0-9]{1,2}[\s./]+\w+,?[\s./]+[0-9]{4})", sb_metni).replace(",", "")
    sb_on = tarih_iso(sb)
    # memurlar.net başlık tarihi bazen yanlış (ör. Gündoğmuş Bld.: başlık 19 Kasım, metin 21.12–05.01):
    # metinde daha geç bir başvuru bitişi varsa ilan kapanmış sayılmaz
    if sb_on:
        gec = [t for t in bitis_tarihleri(metin) if t > sb_on]
        if gec:
            sb_on = gec[-1]
    # Hız: başvurusu kapanmış ya da işçi ilanında tablo OCR'ı gerekmez (görsel adresleri yine kaydedilir)
    ocr_gerek = not ((sb_on and sb_on < bugun().isoformat()) or tur_bul(baslik) == "isci")
    # Görseller memurlar.net'te ilan numarasını içeren yollarda durur
    # (ör. /common/job/images/<n>/...). Kapak görseli (headline) atlanır.
    ek, kalite, gorseller = ekleri_coz(BeautifulSoup(r.text, "html.parser"), r.url, ad,
                                       anahtar=f"/{n}/", gorsel=ocr_gerek, pdf=ocr_gerek)
    if not gorseller and ocr_gerek:   # AMP sürümünde görseller farklı etiketle olabilir
        r2 = getir(r.url.split("?")[0] + "?amp=1", ad)
        if r2 is not None and r2.status_code == 200:
            ek2, k2, g2 = ekleri_coz(BeautifulSoup(r2.text, "html.parser"), r2.url, ad,
                                     anahtar=f"/{n}/", gorsel=ocr_gerek, pdf=ocr_gerek)
            if g2:
                ek, kalite, gorseller = ek2, k2, g2
    giris = bul(r"[İI]lan Giri[şs]\s*:?\s*([0-9]{1,2}\s+\w+\s+[0-9]{4}|20\d\d-\d\d-\d\d)", tam)
    meta = {
        "ilan_no": n,
        "ilan_giris": giris,
        "ilan_giris_iso": tarih_iso(giris),
        "son_basvuru": sb,
        "son_basvuru_iso": tarih_iso(sb),
        "kategori": bul(r"Kategori\s*:?\s*([^\n]{2,60})", tam),
        "kaynak_notu": bul(r"Kaynak\s*:\s*([^\n]{2,40})", tam),
        "ocr_kalite": kalite_etiketi(kalite) if ocr_gerek else ("atlandi" if gorseller else ""),
        "gorseller": gorseller,
    }
    kaydet(ad, n, r.url, baslik, metin, ek, meta)
    return True


def memurlar_yeniden_ocr(durum):
    """Başvurusu kapanmış sanılıp tablo OCR'ı atlanmış, sonradan açık olduğu anlaşılan memurlar ilanlarının
    görsellerini okur; mevcut dosyaya Ekler bölümünü yazar ve index'teki ocr_kalite'yi günceller."""
    ad = "memurlar"
    kuyruk = list(durum.get("ocr_bekleyen", []))
    if not kuyruk or memurlar_engelli():
        return
    with open(INDEX_DOSYASI, encoding="utf-8") as f:
        satirlar = [json.loads(x) for x in f if x.strip()]
    bitti = []
    for n in kuyruk:
        if sure_bitti(MEMURLAR_PAY + 0.05):
            break
        r = getir(MEMURLAR_ILAN_ADRESI.format(n=n), ad)
        if r is None or r.status_code != 200:
            continue
        ek, kalite, gorseller = ekleri_coz(BeautifulSoup(r.text, "html.parser"), r.url, ad,
                                           anahtar=f"/{n}/", gorsel=True, pdf=True)
        if not gorseller:
            r2 = getir(r.url.split("?")[0] + "?amp=1", ad)
            if r2 is not None and r2.status_code == 200:
                ek, kalite, gorseller = ekleri_coz(BeautifulSoup(r2.text, "html.parser"), r2.url, ad,
                                                   anahtar=f"/{n}/", gorsel=True, pdf=True)
        etiket = kalite_etiketi(kalite) if gorseller else ""
        for k in satirlar:
            if k.get("kaynak") == ad and str(k.get("ilan_no")) == str(n):
                k["ocr_kalite"] = etiket
                k["guncellendi"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
                yol = os.path.join(KOK, k["dosya"])
                if os.path.exists(yol):
                    with open(yol, encoding="utf-8") as f:
                        icerik = f.read()
                    icerik = icerik.replace("- ocr_kalite: atlandi", f"- ocr_kalite: {etiket or 'yok'}", 1)
                    if ek and "## Ekler" not in icerik:
                        icerik += "\n## Ekler (görsel/PDF metni)\n" + ek + "\n"
                    with open(yol, "w", encoding="utf-8") as f:
                        f.write(icerik)
        bitti.append(n)
        log(f"[ocr] memurlar {n}: tablo yeniden okundu ({etiket or 'görsel yok'})")
    with open(INDEX_DOSYASI, "w", encoding="utf-8") as f:
        for k in satirlar:
            f.write(json.dumps(k, ensure_ascii=False) + "\n")
    durum["ocr_bekleyen"] = [n for n in kuyruk if n not in bitti]


# ---------------------------------------------------------------- 2) liste sayfaları
def _sonraki_sayfalar(soup, taban):
    """Aynı listenin sayfalama bağlantıları: [(sayfa no, adres)]. Başka listelerin sayfaları alınmaz."""
    kok = SONRAKI_SAYFA_RE.sub("", taban).rstrip("/")
    bulunan = {}
    for a in soup.find_all("a", href=True):
        u = urljoin(taban, a["href"]).split("#")[0]
        m = SONRAKI_SAYFA_RE.search(u)
        if m and SONRAKI_SAYFA_RE.sub("", u).rstrip("/") == kok:
            bulunan[int(m.group(1))] = u
    return sorted(bulunan.items())


def _liste_gez(ad, baslangic):
    """Bir listeyi ilk sayfadan son sayfasına (en fazla LISTE_SAYFA_SINIRI) kadar gezer; (soup, adres) verir."""
    bekleyen, acilan = {1: baslangic}, set()
    while bekleyen and len(acilan) < LISTE_SAYFA_SINIRI and not sure_bitti(0.60):
        no = min(bekleyen)
        u = bekleyen.pop(no)
        acilan.add(no)
        r = getir(u, ad)
        if r is None or r.status_code != 200:
            kaynak[ad]["not"] = f"liste sayfası açılmadı: {u}"
            continue
        soup = BeautifulSoup(r.text, "html.parser")
        yield soup, r.url
        for n, adres in _sonraki_sayfalar(soup, r.url):
            if n not in acilan:
                bekleyen.setdefault(n, adres)
    if bekleyen:
        kaynak[ad]["not"] = f"liste {LISTE_SAYFA_SINIRI} sayfadan uzun, kalanı gezilmedi: {baslangic}"


def iskur_formlari(durum):
    """İŞKUR'da ilan edilen SYDV ve belediye şirketi alımlarının resmî ilan formları (PDF, çoğu taranmış)."""
    ad = "iskur"
    gorulen = set(durum.get("iskur_gorulen", []))
    r = getir(ISKUR_LISTESI, ad)
    if r is None or r.status_code != 200:
        kaynak[ad]["not"] = "ilan formu listesi açılmadı"
        return
    adaylar = []
    for a in BeautifulSoup(r.text, "html.parser").find_all("a", href=True):
        u = urljoin(r.url, a["href"]).split("#")[0]
        if not re.search(r"^https?://(?:www\.|web\.)?iskur\.gov\.tr/medya/.+\.pdf$", u, re.I):
            continue
        h = hashlib.sha1(u.encode()).hexdigest()[:16]
        if h in gorulen or any(h == x[2] for x in adaylar):
            continue
        satir = a.find_parent(["tr", "li", "article"]) or a.parent
        yazi = re.sub(r"\s+", " ", satir.get_text(" ", strip=True))[:220] or a.get_text(" ", strip=True)
        adaylar.append((u, yazi, h))
    # Lisans mezunu alabilen vakıf ve eğitmen ilanları önce okunur
    adaylar.sort(key=lambda x: not re.search(r"sydv|yard[ıi]mla[şs]ma|[öo]ğret|e[ğg]it", kucuk(x[1])))
    log(f"[{ad}] {len(adaylar)} yeni ilan formu")
    if not adaylar:
        kaynak[ad]["not"] = "açıldı, yeni form yok"
    for u, yazi, h in adaylar[:ISKUR_LIMIT]:
        if sure_bitti(0.70):
            break
        r2 = getir(u, ad)
        if r2 is None or r2.status_code != 200:
            continue   # görüldü sayılmaz, sonraki taramada yeniden denenir
        gorulen.add(h)
        m, k = pdf_metin(r2.content)
        # Listede son gün kısaltılmış ay adıyla yazıyor: "4 Oca 2027, 17:30"
        t = re.search(r"(\d{1,2}) (oca|[şs]ub|mar|nis|may|haz|tem|a[ğg]u|eyl|eki|kas|ara)[a-zçğıöşü]* (20\d\d)", kucuk(yazi))
        son = _gun_yap(int(t.group(3)), ISKUR_AYLAR.index(t.group(2).replace("ş", "s").replace("ğ", "g")) + 1, int(t.group(1))) if t else ""
        kaydet(ad, h, u, yazi, "", f"--- PDF (kalite {k}): {u}\n{m}",
               {"ocr_kalite": kalite_etiketi(k), "son_basvuru_iso": son})
    durum["iskur_gorulen"] = list(gorulen)[-5000:]


def liste_sayfalari(durum):
    gorulen = set(durum.get("gorulen", []))
    gezilen = set()
    liste_adresleri = {u.rstrip("/") for liste in LISTE_TAM_SAYFALAR.values() for u in liste}
    for oge in LISTE_SAYFALARI:
        ad, ana, desen = oge[:3]
        haric = oge[3] if len(oge) > 3 else None
        if sure_bitti(0.60):
            kaynak[ad]["not"] = "süre bütçesi doldu, atlandı"
            continue
        r = getir(ana, ad)
        if r is None or r.status_code != 200:
            kaynak[ad]["not"] = kaynak[ad]["not"] or "liste sayfası açılmadı"
            yl = ad in YALNIZ_LISTE_KAYNAKLARI
            pc_gorev_ekle(ad, [ana], desen, haric, 200 if yl else 20, oncelik=1,   # ulusal liste kaynağı
                          yalniz_liste=yl)
            continue
        kok_alan = kurum_alani(urlparse(r.url).hostname or "")
        adaylar, aday_ozetleri = [], set()
        sayfalar = [(BeautifulSoup(r.text, "html.parser"), r.url)]
        for liste in LISTE_TAM_SAYFALAR.get(ad, []) if ad not in gezilen else []:
            sayfalar.extend(_liste_gez(ad, liste))
        gezilen.add(ad)
        for soup, sayfa_url in sayfalar:
            for a in soup.find_all("a", href=True):
                u = urljoin(sayfa_url, a["href"]).split("#")[0]
                yazi = a.get_text(" ", strip=True)
                uh = urlparse(u).hostname or ""
                if not (uh == kok_alan or uh.endswith("." + kok_alan)) or u.rstrip("/") == ana.rstrip("/"):
                    continue
                if SONRAKI_SAYFA_RE.search(u) or u.rstrip("/") in liste_adresleri:
                    continue   # listenin kendisi ilan değildir
                yk = kucuk(yazi)   # Türkçe 'İ/I' büyük harfleri için önce küçült
                if len(yazi) < 15 or not (re.search(desen, yk, re.I) or re.search(desen, kucuk(u), re.I)):
                    continue
                if haric and re.search(haric, yk, re.I):
                    continue
                h = hashlib.sha1(u.encode()).hexdigest()[:16]
                if h in gorulen or h in aday_ozetleri:
                    continue
                aday_ozetleri.add(h)
                adaylar.append((u, yazi, h))
        log(f"[{ad}] {len(adaylar)} yeni bağlantı")
        if not adaylar and not kaynak[ad]["not"]:
            kaynak[ad]["not"] = "açıldı, yeni bağlantı yok"
        for u, yazi, h in adaylar[:LISTE_LINK_LIMIT]:
            if sure_bitti(0.60):
                break
            r2 = getir(u, ad)
            gorulen.add(h)
            if r2 is None or r2.status_code != 200:
                continue
            s2 = BeautifulSoup(r2.text, "html.parser")
            h1 = s2.find("h1")
            baslik = h1.get_text(" ", strip=True) if h1 else yazi
            metin = temiz_metin(ana_icerik(BeautifulSoup(r2.text, "html.parser")))
            ek, kalite, gorseller = ekleri_coz(s2, r2.url, ad, gorsel=False, baslik_metin=(baslik, metin))
            yayin = ""
            m = s2.find("meta", attrs={"property": "article:published_time"}) or \
                s2.find("meta", attrs={"name": "pubdate"})
            if m and m.get("content"):
                yayin = tarih_iso(m["content"])
            kaydet(ad, h, r2.url, baslik, metin[:60000], ek,
                   {"yayin_iso": yayin, "ocr_kalite": kalite_etiketi(kalite), "gorseller": gorseller})
    durum["gorulen"] = list(gorulen)[-12000:]


# ---------------------------------------------------------------- 3) kurum sayfaları (üniversite + yerel)
def kurum_alani(host):
    """'personel.meb.gov.tr' -> 'meb.gov.tr', 'www.memurjet.com' -> 'memurjet.com' (aynı kurumun alt alanları)."""
    parca = host.lower().split(".")
    if len(parca) >= 3 and ".".join(parca[-2:]) in ("gov.tr", "edu.tr", "org.tr", "bel.tr", "k12.tr", "com.tr",
                                                    "net.tr", "av.tr", "pol.tr", "tsk.tr"):
        return ".".join(parca[-3:]) if not (len(parca) >= 4 and parca[-3] == "meb" and parca[-2] == "k12") \
            else ".".join(parca[-4:])
    return ".".join(parca[-2:])


def _baglanti_topla(r, alan, desen, haric, gorulen, adaylar):
    soup = BeautifulSoup(r.text, "html.parser")
    for a in soup.find_all("a", href=True):
        u = urljoin(r.url, a["href"]).split("#")[0]
        h_ = (urlparse(u).hostname or "")
        if not (h_ == alan or h_.endswith("." + alan)):
            continue
        yazi = a.get_text(" ", strip=True)
        yk = kucuk(yazi)  # Türkçe büyük harf (İ/I) için önce küçült
        if len(yazi) < 12 or not re.search(desen, yk, re.I | re.S):
            continue
        if haric and re.search(haric, yk, re.I | re.S):
            continue
        h = hashlib.sha1(u.encode()).hexdigest()[:16]
        if h in gorulen or any(h == x[2] for x in adaylar):
            continue
        adaylar.append((u, yazi, h))


def _adaylari_kaydet(ad, il, adaylar, gorulen, limit, ek_meta):
    for u, yazi, h in adaylar[:limit]:
        gorulen.add(h)
        meta = ({"il": il} if il else {}) | ek_meta
        if re.search(r"\.pdf(\?|$)", u, re.I):
            r2 = getir(u, ad)
            if r2 is not None and r2.status_code == 200:
                m, k = pdf_metin(r2.content)
                kaydet(ad.replace(":", "-"), h, u, yazi, "", f"--- PDF (kalite {k}): {u}\n{m}",
                       {**meta, "ocr_kalite": kalite_etiketi(k)}, sayac=ad)
            continue
        r2 = getir(u, ad)
        if r2 is None or r2.status_code != 200:
            continue
        s2 = BeautifulSoup(r2.text, "html.parser")
        h1 = s2.find("h1")
        baslik = h1.get_text(" ", strip=True) if h1 else yazi
        if len(baslik) < 8:
            baslik = yazi
        metin = temiz_metin(ana_icerik(BeautifulSoup(r2.text, "html.parser")))
        ek, kalite, gorseller = ekleri_coz(s2, r2.url, ad, baslik_metin=(baslik, metin))
        kaydet(ad.replace(":", "-"), h, r2.url, baslik, metin[:60000], ek,
               {**meta, "ocr_kalite": kalite_etiketi(kalite), "gorseller": gorseller}, sayac=ad)


def universiteler(durum):
    gorulen = set(durum.get("uni_gorulen", []))
    karadeniz = {a for _, a in UNIVERSITELER}
    digerleri = [a for a in TUM_UNIVERSITELER if a not in karadeniz]
    sira = durum.get("uni_sira", 0) % max(1, len(digerleri))
    parti = (digerleri[sira:] + digerleri[:sira])[:UNI_TUR_ADEDI]
    durum["uni_sira"] = (sira + len(parti)) % max(1, len(digerleri))
    for il, alan in list(UNIVERSITELER) + [("", a) for a in parti]:
        ad = "uni:" + alan
        if sure_bitti(0.95):
            kaynak[ad]["not"] = "süre bütçesi doldu, atlandı"
            continue
        acilan, adaylar = 0, []
        for kalip in UNI_ALT_ALANLAR:
            if kalip.endswith("/tr") and acilan:
                continue   # ana sayfa zaten açıldıysa /tr denemesine gerek yok
            r = getir("https://" + kalip.format(d=alan), ad)
            if r is None or r.status_code != 200:
                continue
            acilan += 1
            _baglanti_topla(r, alan, UNI_DESENI, UNI_HARIC, gorulen, adaylar)
        if not acilan:
            kaynak[ad]["not"] = "ana/personel sayfası açılmadı"
            pc_gorev_ekle(ad, ["https://" + k.format(d=alan) for k in UNI_ALT_ALANLAR if not k.endswith("/tr")],
                          UNI_DESENI, UNI_HARIC, UNI_LINK_LIMIT, {"il": il} if il else {}, tum_url=True)
            continue
        log(f"[{ad}] {len(adaylar)} yeni bağlantı")
        if not adaylar:
            kaynak[ad]["not"] = "açıldı, yeni duyuru yok"
        _adaylari_kaydet(ad, il, adaylar, gorulen, UNI_LINK_LIMIT, {})
    durum["uni_gorulen"] = list(gorulen)[-8000:]


def yerel_kurumlar(durum):
    """12 Karadeniz ilinde belediye, il özel idaresi, valilik/kaymakamlık ve MEM duyuruları."""
    global YEREL_TURKIYE
    if YEREL_TURKIYE is None:
        YEREL_TURKIYE = _turkiye_yerel_listesi()
    gorulen = set(durum.get("yerel_gorulen", []))
    sira = durum.get("yerel_sira", 0) % max(1, len(YEREL_TURKIYE))
    parti = (YEREL_TURKIYE[sira:] + YEREL_TURKIYE[:sira])[:YEREL_TUR_ADEDI]
    durum["yerel_sira"] = (sira + len(parti)) % max(1, len(YEREL_TURKIYE))
    for il, tur, alan, desen in list(YEREL_KURUMLAR) + parti:
        ad = f"yerel:{tur}:{alan}"
        if sure_bitti(0.75):
            kaynak[ad]["not"] = "süre bütçesi doldu, atlandı"
            continue
        taban = None
        for on in ("https://www.", "https://"):
            r = getir(on + alan + "/", ad)
            if r is not None and r.status_code == 200:
                taban = r.url
                break
        if not taban:
            kaynak[ad]["not"] = "site açılmadı (alan adı yanlış olabilir)"
            pc_gorev_ekle(ad, [f"https://www.{alan}/", f"https://{alan}/"], desen, YEREL_HARIC,
                          YEREL_LINK_LIMIT, {"il": il, "kurum_turu": tur})
            continue
        adaylar = []
        _baglanti_topla(r, alan, desen, YEREL_HARIC, gorulen, adaylar)
        for yol in YEREL_ALT_YOLLAR[1:]:
            r = getir(urljoin(taban, "/" + yol), ad)
            if r is not None and r.status_code == 200:
                _baglanti_topla(r, alan, desen, YEREL_HARIC, gorulen, adaylar)
        log(f"[{ad}] {len(adaylar)} yeni bağlantı")
        if not adaylar:
            kaynak[ad]["not"] = "açıldı, yeni duyuru yok"
        _adaylari_kaydet(ad, il, adaylar, gorulen, YEREL_LINK_LIMIT, {"kurum_turu": tur})
    durum["yerel_gorulen"] = list(gorulen)[-12000:]


# ---------------------------------------------------------------- raporlar
_MATEMATIK = re.compile(r"matemati[kğ]")
_DUZ_LISANS = re.compile(r"herhangi bir (?:lisans|bölüm|alan|fakülte|yükseköğretim)|"
                         r"bölüm (?:ayrımı|şartı) (?:yapılmaksızın|gözetilmeksizin|aranmaksızın|aranmamaktadır|yoktur)|"
                         r"(?:tüm|bütün) lisans (?:programlarından|bölümlerinden)|her lisans programından|"
                         r"(?:en az )?(?:4|dört) yıllık (?:lisans|fakülte|yüksekokul)|\b4001\b")
# Öğretmen / eğitmen / usta öğretici / SYDV (belediye kursları, HEM, ücretli öğretmenlik, SYDV personeli);
# işçi statüsündeki ilanlar da dahil (belediye şirketi öğretmenleri İŞKUR'dan 'işçi' olarak ilan ediliyor)
_OGRETMEN = re.compile(r"[öo]ğretmen(?!evi|ler g[üu]n)|e[ğg]itmen|usta [öo]ğretici|kurs [öo]ğretici|"
                       r"e[ğg]itici (?:personel|al[ıi]m)|sosyal yard[ıi]m ve inceleme|sydv|"
                       r"sosyal yard[ıi]mla[şs]ma ve dayan[ıi][şs]ma vakf")
_OGRETMEN_EYLEM = re.compile(r"al[ıi]m|al[ıi]nacak|alacak|ba[şs]vuru|istihdam|aran[ıi]yor|ihtiya[çc]|"
                             r"g[öo]revlendirilmek|i[şs]e al|kurs a[çc]")
_OGRETMEN_HARIC = re.compile(r"kutlama|mesaj|anma|ziyaret|jest|tebrik|[öo]ğretmenler g[üu]n|program[ıi] d[üu]zenlen")
_GUCLU_BAGLAM = ("lisans", "mezun", "öğretim görevlisi", "öğr. gör", "kadro", "şart", "unvan", "pozisyon", "branş")
_KURUM_SON = {"üniversitesi", "belediyesi", "bakanlığı", "başkanlığı", "müdürlüğü", "kurumu", "ajansı",
              "valiliği", "kaymakamlığı", "vakfı", "idaresi", "komutanlığı", "kurulu", "enstitüsü", "birliği",
              "akademisi", "rektörlüğü", "şirketi", "a.ş", "aş"}
_KAYNAK_ONCELIK = ["memurlar", "akademiktr", "memuralimilanlari", "kariyerbankasi", "memurjet", "ilangovtr-pc"]


def _alinti(metin, bas, son, pay=90):
    """Eşleşmenin çevresinden tek satırlık kısa alıntı (geri izlemeli düzenli ifade kullanmadan)."""
    return " ".join(metin[max(0, bas - pay):son + pay].split())


def ilan_anahtari(k):
    """Aynı ilanın farklı sitelerdeki kopyalarını gruplamak için (kurum adı, son başvuru) anahtarı.
    Tarihsiz kayıtlar gruplanmaz."""
    sb = k.get("son_basvuru_iso") or ""
    if not sb:
        return None
    kel = re.sub(r"[^a-zçğıöşü0-9 ]", " ", kucuk(k.get("baslik", ""))).split()
    kurum = []
    for w in kel:
        if w.isdigit():
            break
        kurum.append(w)
        if w in _KURUM_SON or len(kurum) >= 4:
            break
    return (" ".join(kurum), sb) if kurum else None


def _grupla(liste):
    """[(kayıt, alıntı)] -> [(temsilci, alıntı, [kopyalar])]; temsilci resmî metni en iyi veren kaynaktan seçilir."""
    gruplar, sira = {}, []
    for k, alinti in liste:
        a = ilan_anahtari(k) or ("#", k.get("adres"))
        if a not in gruplar:
            gruplar[a] = []
            sira.append(a)
        gruplar[a].append((k, alinti))
    sonuc = []
    for a in sira:
        uyeler = sorted(gruplar[a], key=lambda x: _KAYNAK_ONCELIK.index(x[0].get("kaynak"))
                        if x[0].get("kaynak") in _KAYNAK_ONCELIK else len(_KAYNAK_ONCELIK))
        sonuc.append((uyeler[0][0], uyeler[0][1], [u[0] for u in uyeler[1:]]))
    return sonuc


def _ag_yaz(f, baslik, aciklama, ogeler):
    f.write(f"## {baslik} ({len(ogeler)} ilan)\n\n{aciklama}\n\n")
    for k, alinti, kopyalar in ogeler:
        isaret = " · GÜNCELLENDİ " + k["guncellendi"][:16] if k.get("guncellendi") else ""
        f.write(f"- {k.get('son_basvuru_iso') or 'tarih yok'} · {k.get('il') or '-'} · {k.get('tur')} · "
                f"{k['baslik']} · {k['adres']} (`{k['dosya']}`){isaret}\n  > {alinti}\n")
        if kopyalar:
            f.write("  kopyalar: " + "; ".join(f"{c.get('kaynak')} `{c['dosya']}`" for c in kopyalar[:6]) + "\n")
    f.write("\n")


def acik_ilanlari_yaz():
    """index.jsonl'dan son başvurusu geçmemiş ya da tarihi okunamamış (son 60 gün) kayıtlar.
    En üstte üç 'ağ': metninde Matematik, bölüm şartsız lisans ya da öğretmen/eğitmen/SYDV geçen ilanlar
    (aynı ilanın farklı sitelerdeki kopyaları tek satırda gruplanır)."""
    if not os.path.exists(INDEX_DOSYASI):
        return 0
    bugun_s = bugun().isoformat()
    sinir = (bugun() - dt.timedelta(days=60)).isoformat()
    acik, belirsiz, isci = [], [], []
    with open(INDEX_DOSYASI, encoding="utf-8") as f:
        for satir in f:
            try:
                k = json.loads(satir)
            except ValueError:
                continue
            if k.get("elendi"):
                continue
            sb = k.get("son_basvuru_iso", "")
            guncel = (sb and sb >= bugun_s) or (not sb and k.get("tarih", "") >= sinir)
            if not guncel:
                continue
            if k.get("tur") == "isci":
                isci.append(k)
            elif sb:
                acik.append(k)
            else:
                belirsiz.append(k)
    acik.sort(key=lambda k: k["son_basvuru_iso"])
    matematik, duz_lisans, ogretmen = [], [], []
    for k in acik + belirsiz + isci:
        yol = os.path.join(KOK, k.get("dosya", ""))
        if not os.path.exists(yol):
            continue
        with open(yol, encoding="utf-8") as f:
            metin = f.read()
        km = kucuk(metin)
        # İlk eşleşme menü/kenar çubuğu olabilir: şart bağlamındaki (lisans, mezun, kadro...) ilk eşleşme tercih edilir
        ilk, guclu = None, None
        for m in _MATEMATIK.finditer(km):
            ilk = ilk or m
            cevre = km[max(0, m.start() - 150):m.end() + 150]
            if any(b in cevre for b in _GUCLU_BAGLAM):
                guclu = m
                break
        if ilk:
            m = guclu or ilk
            matematik.append((k, ("[şart bağlamında] " if guclu else "") + _alinti(km, m.start(), m.end())))
        if k.get("tur") != "isci":
            m = _DUZ_LISANS.search(km)
            if m:
                duz_lisans.append((k, _alinti(km, m.start(), m.end())))
        if k.get("tur") != "akademik":
            bas_kisim = kucuk(k.get("baslik", "")) + "\n" + km.split("## metin", 1)[-1][:2500]
            m = _OGRETMEN.search(bas_kisim)
            if (m and _OGRETMEN_EYLEM.search(bas_kisim)
                    and not _OGRETMEN_HARIC.search(kucuk(k.get("baslik", "")))):
                ogretmen.append((k, _alinti(bas_kisim, m.start(), m.end())))
    matematik.sort(key=lambda x: (not x[1].startswith("[şart bağlamında]"), x[0].get("son_basvuru_iso") or "9"))
    ag_m, ag_d, ag_o = _grupla(matematik), _grupla(duz_lisans), _grupla(ogretmen)
    with open(ACIK_DOSYASI, "w", encoding="utf-8") as f:
        f.write(f"# Açık ilanlar — {bugun_s}\n\n")
        f.write("**Raporu hazırlayan görevler için:** önce `kurallar.md` dosyasını oku ve uygula "
                "(çelişirse kurallar.md geçerlidir). Sağlık uyarıları `saglik.json` dosyasında.\n\n")
        f.write("Aşağıdaki üç AĞ, açık ya da tarihsiz her ilanın tam metninde (OCR/PDF dahil) yapılan kelime "
                "taramasıdır; başlığa bakılmaz. Her taramada üç ağdaki ilanların HEPSİ tek tek değerlendirilir. "
                "Alıntı yalnızca ipucudur (menü/kenar çubuğundan gelebilir); kararı ilan metninden ver. Aynı ilanın "
                "başka sitelerdeki kopyaları 'kopyalar' satırında; ilk satır resmî metni en iyi veren kopyadır.\n\n")
        _ag_yaz(f, "AĞ 1 — Metninde 'Matematik' geçenler",
                "İşçi statüsündekiler dahil (belediye şirketi/İŞKUR öğretmen talepleri). '[şart bağlamında]' "
                "işaretliler (Matematik, lisans/mezun/kadro/şart sözcüklerinin yanında geçiyor) en üstte.", ag_m)
        _ag_yaz(f, "AĞ 2 — Metninde bölüm şartsız lisans ifadesi geçenler",
                "'herhangi bir lisans', 'bölüm ayrımı yapılmaksızın', '4 yıllık lisans', 4001 vb.", ag_d)
        _ag_yaz(f, "AĞ 3 — Başlığında/girişinde öğretmen, eğitmen, usta öğretici ya da SYDV geçenler",
                "Akademik olmayan; işçi statüsündekiler dahil (belediye kursları, HEM, ücretli öğretmenlik, SYDV).",
                ag_o)
        f.write(f"## Son başvurusu geçmemiş ({len(acik)})\n\n")
        for k in acik:
            isaret = " · GÜNCELLENDİ" if k.get("guncellendi") else ""
            f.write(f"- {k['son_basvuru_iso']} · {k.get('il') or '-'} · {k.get('tur')} · "
                    f"{k['baslik']} · ocr:{k.get('ocr_kalite') or '-'} · {k['adres']} (`{k['dosya']}`){isaret}\n")
        f.write(f"\n## Son başvuru tarihi okunamadı, son 60 günde alınmış ({len(belirsiz)})\n\n")
        for k in belirsiz:
            f.write(f"- {k.get('tarih')} · {k.get('il') or '-'} · {k.get('tur')} · {k['baslik']} · "
                    f"{k['adres']} (`{k['dosya']}`)\n")
    return len(acik)


ESKI_GUN = 30  # metindeki en yeni tarih bundan eskiyse sayfa eski bir duyurudur
# Başvuru ilanı değil, süreç duyurusu (yedek/sonuç/sınav listesi vb.) olan başlıklar
SUREC_DESENI = (r"(yedek|sonu[çc]|liste|s[öo]zl[üu] s[ıi]nav(?:[ıi]n?a)? (?:duyuru|sonu|kat[ıi]l|giri[şs]|tarih|yer)|giri[şs] belgesi|m[üu]lakat|nihai|"
                r"kesinle[şs]en|de[ğg]erlendirme|hak kazanan|kat[ıi]laca|iptal|norm kadro|"
                r"g[öo]revde y[üu]kselme|[öo]zl[üu]k|naklen|yerle[şs]en|atanan)")
_TUM_TARIH = re.compile(r"\b(\d{1,2})[./](\d{1,2})[./](20\d\d)\b|\b(\d{1,2})\s+([a-zçğıöşü]+)\s+(20\d\d)\b")


def en_yeni_tarih(metin):
    """Metindeki tüm tarihlerin en yenisi (ISO) ya da ''."""
    en = ""
    for m in _TUM_TARIH.finditer(kucuk(metin or "")):
        if m.group(1):
            t = _gun_yap(int(m.group(3)), int(m.group(2)), int(m.group(1)))
        else:
            ay = AYLAR.get(m.group(5))
            t = _gun_yap(int(m.group(6)), ay, int(m.group(4))) if ay else ""
        if t and t <= (bugun() + dt.timedelta(days=400)).isoformat() and t > en:
            en = t
    return en


EK_BAKIM_ESIK = 100_000    # bu boyuttan büyük .md dosyalarına bakılır
EK_BAKIM_KALAN = 20_000    # "Ekler" bölümünün bu kadarı kalır


def ekleri_kisalt():
    """Depo bakımı (1.12.2026 denetimi): başvurusu bir haftadan uzun süre önce kapanmış, elenmiş, 60 günden eski
    ya da ilan olmayan (haber vb.) kayıtların .md dosyalarında "Ekler" bölümünü kısaltır. Depo ve günlük
    klonlar küçük kalır; index.jsonl'daki özet alanlar değişmez. Açık ilanlara dokunmaz."""
    bugun_ = bugun()
    s7 = (bugun_ - dt.timedelta(days=7)).isoformat()
    s60 = (bugun_ - dt.timedelta(days=60)).isoformat()
    kisalan, kazanc = 0, 0
    for dosya_adi, elenen in ((INDEX_DOSYASI, False), (ELENEN_DOSYASI, True)):
        if not os.path.exists(dosya_adi):
            continue
        with open(dosya_adi, encoding="utf-8") as f:
            satirlar = f.readlines()
        for satir in satirlar:
            try:
                k = json.loads(satir)
            except ValueError:
                continue
            yol = os.path.join(KOK, k.get("dosya") or "")
            try:
                if not k.get("dosya") or os.path.getsize(yol) < EK_BAKIM_ESIK:
                    continue
                with open(yol, encoding="utf-8") as f:
                    icerik = f.read()
            except OSError:
                continue
            i = icerik.find("\n## Ekler")
            if i < 0 or len(icerik) - i <= EK_BAKIM_KALAN or "[depo bakımı:" in icerik[i:]:
                continue
            sb, tarih_ = k.get("son_basvuru_iso") or "", k.get("tarih") or ""
            j = icerik.find("## Metin")
            met = icerik[j + 8:i] if j >= 0 else ""
            bas = k.get("baslik") or ""
            ilan_degil = bool(_EK_KAPI_HARIC.search(kucuk(bas))) or (
                len(met.strip()) >= 300 and not _EK_KAPI.search(kucuk(bas + "\n" + met[:3000])))
            neden = ("elendi" if elenen and tarih_ < s7 else "kapandı" if sb and sb < s7 else
                     "60 günden eski" if not sb and tarih_ and tarih_ < s60 else "ilan değil" if ilan_degil else "")
            if not neden:
                continue
            ek = icerik[i:]
            yeni = (icerik[:i] + ek[:EK_BAKIM_KALAN] +
                    f"\n\n[depo bakımı: ekler kısaltıldı ({len(ek)} karakterden {EK_BAKIM_KALAN}); neden: {neden}]\n")
            with open(yol, "w", encoding="utf-8") as f:
                f.write(yeni)
            kisalan += 1
            kazanc += len(icerik.encode("utf-8")) - len(yeni.encode("utf-8"))
    if kisalan:
        log(f"[bakım] {kisalan} kaydın ekleri kısaltıldı (~{kazanc // 1048576} MB)")


def eskileri_isaretle():
    """Son başvuru tarihi olmayan kayıtları ayıklar: kurum sitelerinin ilk taranışında eski duyurular
    (ör. 2021 memur ilanı, 2023 SYDV ilanı) ve yedek/sonuç/sınav listeleri 'yeni ilan' gibi görünmesin.
    Kayda 'elendi' alanı yazılır ve kayıt index'ten elenenler.jsonl'a taşınır."""
    if not os.path.exists(INDEX_DOSYASI):
        return
    with open(INDEX_DOSYASI, encoding="utf-8") as f:
        satirlar = [json.loads(x) for x in f if x.strip()]
    sinir = (bugun() - dt.timedelta(days=ESKI_GUN)).isoformat()
    bugun_s = bugun().isoformat()
    degisen = 0
    for k in satirlar:
        if k.get("son_basvuru_iso") or k.get("elendi"):
            continue
        neden = ""
        if re.search(SUREC_DESENI, kucuk(k.get("baslik", ""))):
            neden = "süreç duyurusu (yedek/sonuç/sınav listesi), başvuru ilanı değil"
        else:
            metin = ""
            yol = k.get("dosya") and (k["dosya"] if os.path.isabs(k["dosya"]) else os.path.join(KOK, k["dosya"]))
            if yol and os.path.exists(yol):
                with open(yol, encoding="utf-8") as f:
                    metin = f.read()
                metin = re.sub(r"^- alındı:.*$", "", metin, flags=re.M)  # tarama zamanı sayılmasın
            tahmin = k.get("son_basvuru_tahmini") or ""
            en = en_yeni_tarih(k.get("baslik", "") + "\n" + metin)
            if tahmin and tahmin < bugun_s:
                neden = f"son başvuru (metinden) {tahmin}, geçmiş"
            elif not tahmin and en and en < sinir:
                neden = f"eski duyuru (metindeki en yeni tarih {en})"
        if neden:
            k["elendi"] = neden
            degisen += 1
    if degisen:
        # Elenenler index'ten çıkarılıp elenenler.jsonl'a taşınır: haftalık görevler ve alarm index'i
        # okuduğu için onları hiç görmez; kayıtlar silinmez, gerekirse geri alınabilir.
        with open(ELENEN_DOSYASI, "a", encoding="utf-8") as f:
            for k in satirlar:
                if k.get("elendi"):
                    f.write(json.dumps(k, ensure_ascii=False) + "\n")
        with open(INDEX_DOSYASI, "w", encoding="utf-8") as f:
            for k in satirlar:
                if not k.get("elendi"):
                    f.write(json.dumps(k, ensure_ascii=False) + "\n")
        log(f"[eleme] {degisen} kayıt eski/süreç duyurusu olarak elenenler.jsonl'a taşındı")


def tarih_tamamla():
    """Eski kayıtlarda son başvuru tarihi boşsa ilan dosyasının metninden bir kez daha dener."""
    if not os.path.exists(INDEX_DOSYASI):
        return
    with open(INDEX_DOSYASI, encoding="utf-8") as f:
        satirlar = [json.loads(x) for x in f if x.strip()]
    degisen = 0
    for k in satirlar:
        if (k.get("son_basvuru_iso") or k.get("son_basvuru_tahmini") or not k.get("dosya")
                or not k.get("ilan_giris_iso")):
            continue
        yol = k["dosya"] if os.path.isabs(k["dosya"]) else os.path.join(KOK, k["dosya"])
        if not os.path.exists(yol):
            continue
        with open(yol, encoding="utf-8") as f:
            metin = f.read()
        sb = k.get("son_basvuru") or ""
        if tarih_iso(sb):
            k["son_basvuru_iso"] = tarih_iso(sb)  # ör. '31 Kasım 2026' artık ay sonuna çekiliyor
            degisen += 1
            continue
        aday = son_tarih_ara(metin)
        if aday and tarih_iso(aday) >= k["ilan_giris_iso"]:
            k["son_basvuru_tahmini"] = tarih_iso(aday)
            degisen += 1
    if degisen:
        with open(INDEX_DOSYASI, "w", encoding="utf-8") as f:
            for k in satirlar:
                f.write(json.dumps(k, ensure_ascii=False) + "\n")
        log(f"[tarih] {degisen} eski kayda son başvuru tarihi/tahmini eklendi")


def kariyerkapisi_pc(durum):
    """LogiX'in bilgisayarından (pc/kk_tara.ps1) yüklenen Kariyer Kapısı ilan listesini index'e ekler.
    Kariyer Kapısı'nın ilan servisi yurt dışından (GitHub) yanıt vermiyor; okuma Türkiye'deki
    bilgisayarda yapılıyor ve pc/kariyerkapisi.json olarak depoya geliyor."""
    ad = "kariyerkapisi-pc"
    yol = os.path.join(KOK, "pc", "kariyerkapisi.json")
    if not os.path.exists(yol):
        kaynak[ad]["not"] = "pc/kariyerkapisi.json yok (bilgisayar okuyucusu henüz çalışmadı)"
        return
    with open(yol, encoding="utf-8-sig") as f:
        veri = json.load(f)
    zaman = veri.get("zaman", "")[:16]
    kk = (veri.get("kaynaklar") or {}).get("kariyerkapisi") or {}
    yas_gun = (bugun() - dt.date.fromisoformat(zaman[:10])).days if zaman[:10] else 99
    if kk.get("durum") != 200:
        kaynak[ad]["not"] = f"bilgisayardaki son okuma başarısız (HTTP {kk.get('durum')}, {zaman})"
        return
    kaynak[ad]["ok"] = 1
    gorulen = set(durum.get("kk_gorulen", []))
    yeni = 0
    for x in veri.get("kariyerkapisi_ilanlar") or []:
        guid = x.get("guid") or ""
        bit = (x.get("bitTarih") or "")[:10]
        if not guid or guid in gorulen or (bit and bit < bugun().isoformat()):
            continue
        gorulen.add(guid)
        baslik = x.get("ilanBaslik") or x.get("kurumAdi") or "Kariyer Kapısı ilanı"
        metin = (f"Kurum: {x.get('kurumAdi', '')}\nBirim: {x.get('birimAdi', '')}\n"
                 f"İlan türü: {x.get('ilanTuru', '')}\nBaşvuru: {(x.get('basTarih') or '')[:10]} – {bit}\n"
                 f"Kaynak: Kariyer Kapısı kamu işe alım listesi (LogiX'in bilgisayarından {zaman} okuması). "
                 f"İlan metni ve şartlar Kariyer Kapısı'nda; aynı ilanı memurlar.net/haber/kurum sitesinde ara.")
        tur = "akademik" if re.search(r"[öo]ğretim|akademik", kucuk(x.get("ilanTuru", "") + baslik)) else tur_bul(baslik)
        kaydet(ad, guid, x.get("basvuruLinki") or "https://kariyerkapisi.gov.tr/isealim", baslik, metin, "",
               {"son_basvuru": bit, "son_basvuru_iso": bit, "baslangic_iso": (x.get("basTarih") or "")[:10],
                "kurum": x.get("kurumAdi", ""), "ilan_turu": x.get("ilanTuru", ""), "tur": tur,
                "kategori": "kariyerkapisi"})
        yeni += 1
    durum["kk_gorulen"] = list(gorulen)[-5000:]
    kaynak[ad]["not"] = (f"bilgisayar okuması {zaman}: {kk.get('ilan_sayisi')} aktif ilan, {yeni} yeni kayıt"
                         + (f" (okuma {yas_gun} gün eski)" if yas_gun >= 2 else ""))
    log(f"[{ad}] {kaynak[ad]['not']}")


_YILSIZ_ARALIK = re.compile(r"(\d{1,2})\s+([a-zçğıöşü]+)\s*[-–]\s*(\d{1,2})\s+([a-zçğıöşü]+)")
_HATA_SAYFASI = re.compile(r"(\b404\b|sayfa bulunamad|aradığınız sayfa|page not found|not found|eri[şs]im engellendi|"
                           r"access denied|forbidden|503 service)")


def _yilsiz_bitis(metin, referans):
    """'9 Kasım - 3 Aralık' gibi yılsız başvuru aralığının bitişi (ISO); yıl, okunduğu tarihe göre
    (Aralık'ta okunan '13 Ocak - 20 Ocak' gelecek yıl sayılır)."""
    mt = _YILSIZ_ARALIK.search(kucuk(metin or ""))
    if not mt or not AYLAR.get(mt.group(2)) or not AYLAR.get(mt.group(4)):
        return ""
    ay = AYLAR[mt.group(4)]
    try:
        ref = dt.date.fromisoformat((referans or "")[:10])
    except ValueError:
        ref = bugun()
    yil = ref.year + (1 if ay < ref.month - 6 else (-1 if ay > ref.month + 6 else 0))
    return _gun_yap(yil, ay, int(mt.group(3)))


def pc_sonuclari(durum):
    """Bilgisayar okuyucusunun Edge ile açtığı sayfaları (pc/pc_sonuclar.json) index'e ekler."""
    ad = "pc-sayfalar"
    yol = os.path.join(KOK, "pc", "pc_sonuclar.json")
    if not os.path.exists(yol):
        kaynak[ad]["not"] = "pc/pc_sonuclar.json yok (bilgisayar okuyucusu sürüm 2 henüz çalışmadı)"
        return
    with open(yol, encoding="utf-8-sig") as f:
        veri = json.load(f)
    kaynak[ad]["ok"] = 1
    gorulen = set(durum.get("pc_gorulen", []))
    yeni = 0
    for k in veri.get("kayitlar") or []:
        url = k.get("url") or ""
        h = hashlib.sha1(url.encode()).hexdigest()[:16]
        if not url or h in gorulen:
            continue
        gorulen.add(h)
        anahtar = k.get("anahtar") or "pc"
        ek = k.get("ek") or {}
        # Hata sayfası (404, erişim engeli) kayıt yapılmaz (1.12.2026: kamuilan ayrıntı bağlantıları 404 döndü)
        if not k.get("yalniz_liste") and _HATA_SAYFASI.search(kucuk((k.get("baslik") or "") + " " + (k.get("metin") or "")[:300])):
            log(f"[pc-sayfalar] hata sayfası atlandı: {url[:90]}")
            continue
        kaynak_adi = re.sub(r"[^a-z0-9.]+", "-", kucuk(anahtar)).strip("-") + "-pc"
        meta = {"bilgisayardan": k.get("zaman", ""), "liste": k.get("liste", "")}
        if ek.get("il"):
            meta["il"] = ek["il"]
        if ek.get("kurum_turu"):
            meta["kurum_turu"] = ek["kurum_turu"]
        if k.get("yalniz_liste"):
            bit = _yilsiz_bitis(k.get("baglanti_yazisi") or k.get("metin") or "", k.get("zaman") or "")
            if bit:
                meta["son_basvuru"] = bit
                meta["son_basvuru_iso"] = bit
        kaydet(kaynak_adi, h, url, k.get("baslik") or k.get("baglanti_yazisi") or url,
               (k.get("metin") or "")[:60000], "", meta, sayac=anahtar)
        if anahtar in kaynak and not kaynak[anahtar]["ok"]:
            kaynak[anahtar]["not"] = "GitHub'dan açılmadı; bilgisayardan okundu"
        yeni += 1
    durum["pc_gorulen"] = list(gorulen)[-8000:]
    gd = veri.get("gorevler") or {}
    sorunlu = [a for a, d in gd.items() if not str(d).startswith("açıldı")]
    kaynak[ad]["not"] = (f"bilgisayar okuması {str(veri.get('zaman', ''))[:16]}: {len(gd)} görev, "
                         f"{yeni} yeni kayıt" + (f"; açılmayan: {', '.join(sorunlu[:10])}" if sorunlu else ""))
    log(f"[{ad}] {kaynak[ad]['not']}")


SAGLIK_DOSYASI = os.path.join(KOK, "saglik.json")


def durum_son(durum):
    return (durum or {}).get("memurlar_son") or MEMURLAR_BASLANGIC


def saglik_yaz(acik_sayi, durum=None):
    """Sistemin kendi sağlık raporu (30.11.2026 denetimi). Günlük alarm bu dosyayı okur:
    'bildir': true olan uyarıları LogiX'e iletir; dosyanın 'zaman'ı 12 saatten eskiyse GitHub taraması
    durmuş demektir. Aynı uyarının her gün tekrarlanmaması için 'bildir' yalnızca eşik günlerinde açılır."""
    simdi = dt.datetime.now(dt.timezone.utc)
    uyarilar = []

    def uyar(kod, seviye, mesaj, bildir):
        uyarilar.append({"kod": kod, "seviye": seviye, "mesaj": mesaj, "bildir": bool(bildir)})

    # memurlar.net (Resmî Gazete ilanlarının ana kaynağı)
    mn = kaynak["memurlar"]["not"] if "memurlar" in kaynak else ""
    engelli = memurlar_engelli()
    if engelli:
        # Bilinen durum: haftalık görevler bu ilanları kendileri okur (gorevler/*.md, B-1); her raporda uyarılmaz.
        uyar("memurlar-engel", "orta", f"memurlar.net GitHub taramasını engelliyor (403); {durum_son(durum)} "
             "sonrası ilanlar zamanlanmış görevlerde tek tek okunmalı.", False)
    elif not kaynak["memurlar"]["ok"]:
        uyar("memurlar", "yuksek", f"memurlar.net bu taramada okunamadı ({mn or 'erişim yok'}).", True)
    elif "kalındı" in mn:
        uyar("memurlar-gecikme", "orta", f"memurlar.net taraması güne yetişemedi: {mn}.", False)
    durum = durum if durum is not None else {}
    # Sessiz arıza (1.12.2026 denetimi): site yapısı değişirse tarama "yeni ilan yok" sanır, hata vermez.
    # memurlar.net günde onlarca ilan yayımlar; numara 36 saattir ilerlemiyorsa bir şey bozuktur.
    ilerleme = durum.get("memurlar_son_ilerleme")
    if not ilerleme:
        durum["memurlar_son_ilerleme"] = simdi.isoformat(timespec="seconds")   # ilk çalışma: saymaya başla
    else:
        try:
            saat = (simdi - dt.datetime.fromisoformat(ilerleme)).total_seconds() / 3600
            if saat >= 36 and not engelli:
                gun = int(saat // 24)
                uyar("memurlar-durgun", "yuksek",
                     f"memurlar.net'te {int(saat)} saattir yeni ilan numarası bulunamadı (son: "
                     f"{durum.get('memurlar_son')}); site yapısı değişmiş olabilir, tara.py denetlenmeli.",
                     gun in (1, 3, 7, 14))
        except ValueError:
            pass
    # Hiçbir kaynaktan yeni kayıt gelmiyorsa (tüm tarama sessizce bozulmuş olabilir)
    try:
        en_yeni = ""
        with open(INDEX_DOSYASI, encoding="utf-8") as f:
            for satir in f:
                try:
                    t = json.loads(satir).get("tarih", "")
                except ValueError:
                    continue
                if t > en_yeni:
                    en_yeni = t
        if en_yeni:
            bos_gun = (bugun() - dt.date.fromisoformat(en_yeni)).days
            if bos_gun >= 2:
                uyar("yeni-kayit-yok", "yuksek",
                     f"{bos_gun} gündür hiçbir kaynaktan yeni kayıt gelmedi (son: {en_yeni}); tarama bozulmuş olabilir.",
                     bos_gun in (2, 4, 7, 14))
    except (OSError, ValueError):
        pass
    # Bilgisayar okuyucusu (Kariyer Kapısı ve ilan.gov.tr yalnızca bilgisayardan okunuyor)
    pc_gun, token_bitis = None, ""
    yol = os.path.join(KOK, "pc", "kariyerkapisi.json")
    if os.path.exists(yol):
        try:
            with open(yol, encoding="utf-8-sig") as f:
                pcv = json.load(f)
            z = dt.datetime.fromisoformat(str(pcv.get("zaman", ""))[:19])   # bilgisayarın yerel (TR) saati
            pc_gun = (simdi.replace(tzinfo=None) + dt.timedelta(hours=3) - z).days
            token_bitis = str(pcv.get("token_bitis") or "")
            kkd = (pcv.get("kaynaklar") or {}).get("kariyerkapisi") or {}
            if kkd.get("durum") == 200 and not kkd.get("ilan_sayisi") and pc_gun < 3:
                ilk = durum.setdefault("kk_bos_ilk", bugun().isoformat())
                kg = (bugun() - dt.date.fromisoformat(ilk)).days
                uyar("kk-bos", "yuksek",
                     "Kariyer Kapısı bilgisayardan açıldı ama 0 aktif ilan döndü; sitenin veri yapısı değişmiş "
                     "olabilir, kk_tara.ps1 denetlenmeli.", kg in (0, 3, 7))
            else:
                durum.pop("kk_bos_ilk", None)
        except (ValueError, OSError):
            pass
    if pc_gun is not None and pc_gun >= 3:
        uyar("pc-okuma", "orta" if pc_gun < 7 else "yuksek",
             f"Bilgisayar okuyucusu {pc_gun} gündür veri göndermedi. Kariyer Kapısı ve ilan.gov.tr yalnızca bilgisayar "
             "açıkken okunuyor; bilgisayarı açman yeterli (açıksa token süresi dolmuş olabilir).",
             pc_gun in (3, 7, 14, 21, 30))
    if token_bitis:
        try:
            kalan = (dt.datetime.fromisoformat(token_bitis[:19]) - simdi.replace(tzinfo=None)).days
            if kalan <= 14:
                uyar("token", "yuksek" if kalan <= 3 else "orta",
                     f"Bilgisayar okuyucusunun GitHub anahtarının (token) süresi {kalan} gün sonra doluyor "
                     f"({token_bitis[:10]}). Dolarsa bilgisayar veri gönderemez; yeni token alıp kur.ps1 yeniden çalıştırılmalı.",
                     kalan in (14, 7, 3, 1, 0) or kalan < 0)
        except ValueError:
            pass
    # Ordu kaynakları
    ordu_acilmayan = [ad.split(":")[-1] for ad, k in kaynak.items()
                      if ad.startswith("yerel:") and not k["ok"] and k["istek"] + k.get("ulasilamadi", 0) > 0
                      and any(ad.endswith(x) for x in [f"{d}.bel.tr" for d in ORDU_ILCELER + ["ordu"]] +
                              [f"{d}.gov.tr" for d in ORDU_ILCELER + ["ordu"]] +
                              [f"{d}.meb.gov.tr" for d in ORDU_ILCELER + ["ordu"]])]
    if ordu_acilmayan:
        uyar("ordu-siteler", "bilgi", "GitHub'dan açılmayan Ordu siteleri (bilgisayar okuyucusuna devredildi): "
             + ", ".join(sorted(ordu_acilmayan)[:15]), False)
    with open(SAGLIK_DOSYASI, "w", encoding="utf-8") as f:
        json.dump({"zaman": simdi.isoformat(timespec="seconds"), "sure_dk": round(gecen_dk(), 1),
                   "acik_ilan": acik_sayi, "memurlar": mn, "pc_son_okuma_gun": pc_gun,
                   "token_bitis": token_bitis, "uyarilar": uyarilar}, f, ensure_ascii=False, indent=1)
    for u in uyarilar:
        log(f"[sağlık] {u['seviye']}: {u['mesaj']}" + (" (bildirilecek)" if u["bildir"] else ""))


def pc_gorevlerini_yaz():
    PC_GOREVLERI.sort(key=lambda g: g.get("oncelik", 5))   # Ordu ve sabit kaynaklar önce okunur
    os.makedirs(os.path.join(KOK, "pc"), exist_ok=True)
    with open(os.path.join(KOK, "pc", "pc_gorevleri.json"), "w", encoding="utf-8") as f:
        json.dump({"zaman": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                   "aciklama": "GitHub taramasının açamadığı (robots engeli olmayan) sayfalar; bilgisayar okuyucusu açar.",
                   "gorevler": PC_GOREVLERI}, f, ensure_ascii=False, indent=1)


def main():
    durum = {}
    if os.path.exists(DURUM_DOSYASI):
        with open(DURUM_DOSYASI, encoding="utf-8") as f:
            durum = json.load(f)
    tarih_tamamla()
    try:
        son_tarihleri_duzelt(durum)   # eski kayıtlar: erken tarihleri düzelt, OCR'ı atlananları kuyruğa al
    except Exception as e:
        log(f"[tarih] beklenmeyen hata: {e!r}")
    # Yerel kurumlar üniversitelerden önce: kısa süreli belediye/SYDV ilanları önceliklidir (28.11.2026:
    # üniversitelerin ilk tur birikimi süreyi doldurup yerel siteleri tümden atlatmıştı)
    adimlar = [kariyerkapisi_pc, memurlar, memurlar_bosluklar, memurlar_yeniden_ocr, liste_sayfalari, iskur_formlari, yerel_kurumlar, universiteler, pc_sonuclari]
    for adim in adimlar:
        try:
            adim(durum)
        except Exception as e:  # bir kaynak çökerse diğerleri devam etsin
            log(f"[{adim.__name__}] beklenmeyen hata: {e!r}")
            kaynak[adim.__name__]["not"] = f"beklenmeyen hata: {e!r}"[:200]
        durumu_yaz(durum)

    pc_gorevlerini_yaz()
    try:
        son_tarihleri_duzelt(durum)
        durumu_yaz(durum)
    except Exception as e:
        log(f"[tarih] beklenmeyen hata: {e!r}")
    try:
        eskileri_isaretle()
    except Exception as e:
        log(f"[eleme] beklenmeyen hata: {e!r}")
    try:
        ekleri_kisalt()
    except Exception as e:
        log(f"[bakım] beklenmeyen hata: {e!r}")
    acik_sayi = acik_ilanlari_yaz()
    try:
        saglik_yaz(acik_sayi, durum)
        durumu_yaz(durum)
    except Exception as e:
        log(f"[sağlık] beklenmeyen hata: {e!r}")
    gun = bugun().isoformat()
    ozet_kaynak = {}
    for ad, k in sorted(kaynak.items()):
        durum_s = "açıldı" if k["ok"] else ("robots engeli" if k["robots"] and not k["istek"]
                                            else "açılmadı")
        ozet_kaynak[ad] = {**k, "durum": durum_s}
    with open(KAYNAK_DOSYASI, "w", encoding="utf-8") as f:
        json.dump({"tarih": gun, "sure_dk": round(gecen_dk(), 1),
                   "memurlar_son": durum.get("memurlar_son"), "kaynaklar": ozet_kaynak},
                  f, ensure_ascii=False, indent=1)

    os.makedirs(os.path.join(KOK, "ozet"), exist_ok=True)
    with open(os.path.join(KOK, "ozet", f"{gun}.md"), "w", encoding="utf-8") as f:
        f.write(f"# {gun} — {len(gunluk_yeni)} yeni kayıt · açık ilan {acik_sayi} · "
                f"{round(gecen_dk())} dk\n\n## Kaynaklar\n\n")
        for ad, k in ozet_kaynak.items():
            f.write(f"- {ad}: {k['durum']} (istek {k['istek']}, 200: {k['ok']}, kayıt {k['kayit']}, "
                    f"kodlar {k['kodlar']}, robots {k['robots']}, ağ hatası {k['hata']}) {k['not']}\n")
        f.write("\n## Yeni kayıtlar\n\n")
        for k in gunluk_yeni:
            sb = f" — son başvuru: {k['son_basvuru_iso'] or k.get('son_basvuru', '')}" \
                if k.get("son_basvuru_iso") or k.get("son_basvuru") else ""
            oc = " — OCR düşük" if k.get("ocr_kalite") == "dusuk" else ""
            f.write(f"- [{k['kaynak']}] {k['baslik']}{sb}{oc} — {k['adres']} (`{k['dosya']}`)\n")
    log(f"Bitti: {len(gunluk_yeni)} yeni kayıt, {round(gecen_dk(), 1)} dk")
    return 0


if __name__ == "__main__":
    sys.exit(main())
