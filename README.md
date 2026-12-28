# kamu-ilan-tarama

Her gün otomatik çalışan kamu ilanı toplayıcısı (GitHub Actions, 06:17 Türkiye saati).

- **Kaynaklar:**
  - memurlar.net/ilan/ altındaki her ilan numarası tek tek açılır. Site 21 Aralık 2026'dan beri GitHub sunucularını engelliyor (403); engel dolanılmaz, `memurlar-engel` uyarısı yazılır ve yeni ilanları zamanlanmış görevler okur (`gorevler/*.md`, B-1). Engel kalkarsa tarama kaldığı numaradan sürer.
  - Haber ve ilan sitelerinin liste sayfaları ile akademiktr taranır. `LISTE_TAM_SAYFALAR` içindeki sitelerde (memurjet, memuralimilanlari, kariyerbankasi, isbilgileri, isinolsa) liste ve kategori sayfaları son sayfaya kadar gezilir; böylece ilk çalışmada açık ilanların tamamı, sonrakilerde yeni çıkanlar alınır.
  - İŞKUR'un "kurum dışı kamu işçi alımı" ilan formları (SYDV, belediye şirketi): İŞKUR'un il listesi robots.txt ile kapalı olduğu için form bağlantıları kariyeragaci.com'dan alınır, PDF'in kendisi iskur.gov.tr'den okunur.
  - Üniversiteler (tüm Türkiye, ~200): Karadeniz ve çevresindeki 25 üniversite her çalışmada, diğerleri her çalışmada 45'er sırayla (yaklaşık 2 günde bir tam tur) ana sayfa ve personel sayfalarından taranır.
  - Yerel kurumlar — tüm Türkiye: Karadeniz dışındaki 69 ilin belediye, valilik, il MEM ve il özel idaresi siteleri her çalışmada 70'er sırayla (yaklaşık 2 günde bir tam tur). Ayrıntılı olarak 12 Karadeniz ili: belediyeler (Ordu'nun 19 ilçesi ve diğer illerin büyük ilçeleri dâhil), il özel idareleri, valilik ve kaymakamlıklar (SYDV duyuruları dâhil), il ve ilçe milli eğitim müdürlükleri (ücretli/sözleşmeli öğretmen duyuruları). Yerel kayıtların `kurum_turu` alanı vardır.
- **Ekler:** Görsel tablolar büyütülüp OCR'lanır; PDF'ler pdftotext ile metne çevrilir. Her OCR için bir kalite puanı tutulur. `ocr_kalite: dusuk` olan ilan başka bir kaynaktan doğrulanmalıdır.
- **Uyulan kurallar:** robots.txt'ye uyulur. Erişime kapalı resmi portallara (Kariyer Kapısı, ilan.gov.tr vb.) hiç istek atılmaz.
- **Süre:** Tarama kendi süre bütçesiyle (95 dk) durur. Yarıda kalsa bile o ana kadar toplananlar commit edilir.
- **Çıktılar:**
  - `ilanlar/`: her ilanın tam metni.
  - `index.jsonl`: her ilan için tek satır özet. Alanlar: `son_basvuru_iso`, `son_basvuru_tahmini` (başlıkta tarih yoksa metinden çıkarılan tahmin; doğrulanmalı, `son_basvuru_iso` boş kalır), `ilan_giris_iso`, `il`, `tur` (kamu/akademik/isci), `ocr_kalite`.
  - `elenenler.jsonl`: son başvuru tarihi olmayan ve eski olduğu (metindeki en yeni tarih 30 günden eski) ya da süreç duyurusu olduğu (yedek, sonuç, sözlü sınav listesi vb.) anlaşılan kayıtlar. Kurum siteleri ilk tarandığında eski duyurular da düştüğü için bunlar `index.jsonl`'dan buraya taşınır; `elendi` alanı nedeni yazar.
  - `acik_ilanlar.md`: son başvurusu geçmemiş ilanlar ile tarihi okunamamış ilanlar.
  - `ozet/AAAA-AA-GG.md`: o gün yeni bulunanlar ve her kaynağın durumu.
  - `kaynak_durumu.json`: son çalışmada her kaynak açıldı mı, kaç istek atıldı, hangi HTTP kodları döndü.
  - `durum.json`: taramanın kaldığı yer.

Elle çalıştırmak için: **Actions** sekmesinde **ilan-tarama**'yı aç, **Run workflow**'a bas.

## Bilgisayar okuyucusu (Kariyer Kapısı)

Kariyer Kapısı'nın ilan servisi yurt dışından (GitHub sunucuları) yanıt vermiyor. Bu yüzden LogiX'in
Windows bilgisayarında `pc/kk_tara.ps1` çalışıyor (oturum açılışında ve her gün 07:30, 14:30 ve 22:00'de; en sık 3 saatte
bir; 28 Aralık 2026'dan beri günde üç okuma; tek okumada görev başına 60, toplam 500 sayfa, 60 dk). Kamu işe alım sayfasının herkese açık ilan listesini bir kez okuyup `pc/kariyerkapisi.json`
olarak buraya yükler; `tara.py` bunu `kariyerkapisi-pc` kaynağıyla index'e ekler.
Sürüm 2'den itibaren ayrıca `pc/pc_gorevleri.json`'daki sayfaları (ilan.gov.tr personel listesi her zaman,
artı o gün GitHub'dan açılamayan ve robots.txt yasağı olmayan üniversite/yerel/liste sayfaları) Edge'i
ekran açmadan kullanarak okur ve `pc/pc_sonuclar.json`'a yükler; `tara.py` bunları `<kaynak>-pc`
adlarıyla index'e ekler. Betik her çalışmada GitHub'daki en yeni sürüme kendini günceller.
Kurulum: `irm https://raw.githubusercontent.com/ahmetozduran/kamu-ilan-tarama/main/pc/kur.ps1 | iex`
Kaldırma: `irm https://raw.githubusercontent.com/ahmetozduran/kamu-ilan-tarama/main/pc/kaldir.ps1 | iex`

## Denetim (1 Aralık 2026) ile gelenler

- **Talimatlar depoda:** üç zamanlanmış görevin (alarm, Pazartesi akademik, Cuma memurluk) tam talimatı
  `gorevler/*.md`, ortak kurallar `kurallar.md`. Görevlerin kendi metni yalnızca depoyu klonlayıp bu dosyaları
  okumalarını söyler; kural değişikliği için görevleri yeniden yazmak gerekmez.
- **Kelime ağları:** `acik_ilanlar.md` en üstte üç ağ: metninde Matematik geçenler, bölüm şartsız lisans
  ifadesi geçenler, öğretmen/eğitmen/usta öğretici/SYDV geçenler (işçi statüsündekiler dahil). Aynı ilanın
  farklı sitelerdeki kopyaları tek satırda gruplanır.
- **Sağlık raporu:** `saglik.json` (memurlar.net okunamadı, bilgisayar okuyucusu N gündür veri göndermedi,
  token süresi doluyor). Günlük alarm `bildir: true` uyarıları ve 12 saatten eski taramayı LogiX'e bildirir.
- **robots.txt'ye ulaşılamaması artık "yasak" sayılmıyor:** yurt dışından açılmayan siteler (Ordu Üniversitesi,
  bazı MEM ve özel idareler) bilgisayar okuyucusuna devrediliyor; okuyucu robots.txt'yi Türkiye'den okur.
- **Yeni kaynaklar:** MEB (personel, Akademi, haberler), Türkiye Maarif Vakfı, kamuilan.sbb.gov.tr, 30 Halk
  Eğitim Merkezi (Ordu'nun 19 ilçesi + 11 Karadeniz ili), Ordu Üniversitesi PDB/Fatsa MYO/Ünye MYO (PC),
  Kariyer Kapısı ilan ayrıntıları (PC), ilan.gov.tr kelime aramaları (PC).
- **memurlar.net boşluk denetimi:** taranırken 404 dönüp sonradan yayımlanan numaralar günde bir yeniden denenir.
- **Tarih düzeltme:** kaynağın son başvuru tarihi ilan metnindeki başvuru bitişinden erkense metindeki esas
  alınır; kapanmış sanılıp tablosu okunmamış ilanların tabloları yeniden OCR'lanır. Değişen kayıtlar
  `guncellendi` alanı alır ve alarm onları yeni gibi değerlendirir.
- **Bilgisayar okuyucusu (sürüm 3):** token süresini GitHub'a bildirir (süresi dolarsa masaüstüne uyarı dosyası
  bırakır), üniversite görevlerinde ana sayfa + personel sayfalarının hepsini okur, çalışma başına 500 sayfa /
  60 dakika (görev başına 60 sayfa), zamanlanmış görev süre sınırı 90 dakika; açılış + 07:30, 14:30, 22:00. `ps-denetim` iş akışı her değişiklikte betiği Windows
  PowerShell 5.1 ile sözdizimi denetiminden geçirir.
- **Son gün hatırlatmaları:** Claude Docs'taki "İlan takip listesi (otomatik)" notunda "Hatırlatılacaklar"
  bölümü var. Görevler doğrulanmış (başvurulabilir) ilanları oraya yazar; günlük alarm (her sabah 09:37)
  başvurunun açıldığı gün, son günden bir önceki gün ve saati geçmediyse son gün hatırlatır, süresi geçeni
  Kapananlar'a taşır. Satırı silmek hatırlatmayı
  durdurur. İlk satır: MEB Akademi hazırlık eğitimi (başvuru 9–15 Aralık 2026 16:00).
- **Sessiz arıza denetimleri:** `saglik.json` artık memurlar.net 36 saattir ilerlemiyorsa, 2 gündür hiçbir
  kaynaktan kayıt gelmediyse ve Kariyer Kapısı 0 ilan döndürdüyse de uyarır (site yapısı değişince tarama hata
  vermeden "ilan yok" sanabiliyordu).
- **Depo bakımı:** ekler yalnızca sayfanın ana içeriğinden okunur; haber sayfalarında eklere girilmez; görsel/PDF
  sayısı ve uzunluğu sınırlıdır; memurlar.net kapak görseli OCR'lanmaz. Kapanmış, elenmiş ya da ilan olmayan
  kayıtların ekleri her çalışmada kısaltılır (`ekleri_kisalt`). 1 Aralık 2026'da `ilanlar/` 347 MB'tan 67 MB'a
  indi; derin olmayan klon 4 saniye sürüyor.
