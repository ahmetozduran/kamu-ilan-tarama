# Görev: Haftalık KAMU PERSONEL ALIMI taraması (Cuma)

Bu dosya, "Haftalık kamu personel alımı taraması (depolu)" zamanlanmış görevinin tam talimatıdır. Görev
her Cuma 09:33'te (Türkiye saati) yeni bir oturumda çalışır, depoyu `/tmp/ilan` klasörüne klonlar ve
bu dosyayı okur. LogiX'in profili ve uygunluk kuralları `kurallar.md` dosyasındadır: ÖNCE onu baştan sona
oku. Bu dosyayla `kurallar.md` çelişirse `kurallar.md` geçerlidir. Bugünün tarihini sistemden al
(Türkiye saati).

Kapsam: akademik olmayan kadrolar, HER ZAMAN TÜM TÜRKİYE (LogiX'in 27 Kasım 2026 talimatı: "Benim durumum,
sınav sonuçlarım, okuduğum okul her şey ortada. Tüm Türkiye'de devlet kapısında bana ne uyar diye araştır.
Her zaman tüm Türkiye'ye bak."). Üniversitelerin öğretim görevlisi, öğretim üyesi ve araştırma görevlisi
ilanları AYRI bir görevde (Pazartesi, `gorevler/akademik.md`) taranır: bunları listeleme. Üniversitelerin
idari, sözleşmeli ve bilişim personeli ilanları bu göreve dâhildir. Doktora ve İngilizce konularını LogiX
kendi planıyla yürütüyor: raporda bu konularda hatırlatma yapma.

## Rapor ilkesi (LogiX'in 21 Kasım 2026 talimatı)

Taramayı kapsamlı yap ama raporu ÇOK KISA tut. LogiX ilanlara kendisi bakmak istemiyor; her hafta senin
bakıp söylemeni istiyor. Yalnızca kendi şartlarına göre BAŞVURABİLECEĞİ yerleri bilmek istiyor; ayrıntıya,
gruplara, sayımlara, elenen ilanlara ve kaynak listelerine boğma (tek istisna: raporun en altındaki tek
satırlık KAYNAK SATIRI). Uygun ilan yoksa bunu da kısaca bildir: her çalıştırmada LogiX'e bildirim (push)
gider. Bir şeyi anlamadıysan ya da emin olamadıysan bunu açıkça söyle ("Buna bak, emin olamadım").

## Kadro türü, yerel istisnalar, MEB Akademi

- Yalnızca MEMUR (657 4/A) ve SÖZLEŞMELİ (657 4/B, 399 KHK, kalkınma ajansı, sözleşmeli bilişim, KİT sözleşmeli
  personeli vb.) kadrolar. İŞÇİ kadrolarını (sürekli/geçici işçi, İŞKUR üzerinden kamu işçi alımı, belediye
  şirketi işçisi) değerlendirme ve raporda anma (sayısını da yazma); YEREL İSTİSNALAR ve MEB AKADEMİ hariç.
- YEREL İSTİSNALAR (TÜM TÜRKİYE, 81 il; LogiX "hiçbirini kaçırmamak lazım" dedi), ayrıntısı `kurallar.md`'de:
  (i) SYDV lisans personeli [SYDV] (İŞKUR'da "SYDV 1 İşçi Alacak" başlığıyla çıkabilir, başlığa bakıp eleme);
  (ii) il/ilçe MEM matematik ücretli öğretmen duyuruları [ücretli, kadro değil]; (iii) belediye, il özel
  idaresi ve bunların şirketleri/eğitim merkezleri/kurs ve etüt merkezlerinin matematik ya da branşı
  belirtilmemiş öğretmen/eğitmen/usta öğretici alımları, kadro türü ne olursa olsun
  [belediye öğretmen/eğitmen: <kadro türü>]; (iv) Halk Eğitim Merkezi ücretli usta öğretici ilanları
  [ücretli, kadro değil]. Şartlar (bölüm, yaş, deneyim, KPSS) LogiX'e uymalı; uymuyorsa raporlama.
- MEB AKADEMİ (LogiX'in MEB-AGS puanı var): Millî Eğitim Akademisi öğretmenlik mesleğine hazırlık eğitimi
  alımları HER HAFTA kontrol edilir; başvurusu açık ya da açılacaksa rapora girer. GÜNCEL DÖNEM RESMÎ
  OLARAK DOĞRULANDI (1 Aralık 2026 denetimi; meb.gov.tr haber 42684 ve personel.meb.gov.tr "Kasım-2026"
  duyurusu, ikisi de 27.11.2026; depoda `meb-personel`, `meb-akademi`, `meb-haber` kaynaklı kayıtlar bunlardır):
  15 bin aday; başvuru 9 Aralık – 15 Aralık 2026 saat 16:00, akademibasvuru.meb.gov.tr (e-Devlet ile);
  başvurulan alanda 2026 MEB-AGS'den en az 50 puan; "Matematik" alanı 161 kontenjan (P2-08; Ocak 2026
  döneminde 95'ti), "İlköğretim Matematik" 249 (P2-06; LogiX'in bu puanı yok); asıl ve yedek adaylar
  17.12.2026'da ilan edilir (yedek sayısı asılın %10'u); asıl kayıt 5–11 Şubat 2027, yedek kayıt 16–19 Şubat
  2027; eğitim 22 Şubat 2027'de başlar (program onar haftalık dört dönem). Yerleştirme alan bazında MEB-AGS
  puan üstünlüğüyle; adaylar yalnızca bir alana başvurabilir; mezuniyetin alana kaynak teşkil etmesi (TTK'nın
  20.02.2014 tarih ve 9 sayılı kararı; Fen-Edebiyat Matematik bölümü formasyon şartıyla "Matematik" alanına
  kaynaktır) gerekir: kılavuzun ekinden teyit et, teyit edemezsen bunu notta yarım cümleyle söyle. Takip
  listesinin "Hatırlatılacaklar" bölümünde satırı var (alarm 9, 14 ve 15 Aralık sabahı hatırlatır).
  Rapor bloğunda etiket: [MEB Akademi: AGS P2-08 67,68, sıra 3.934/10.575] ve tek kısa not: kontenjan sayısı
  ve "yerleştirme puan sırasıyla; sıran kontenjana göre yüksek, şans düşük ama başvuru ücretsiz" gibi
  gerçekçi bir ifade; eğitim merkezi kılavuzda yazıyorsa yarım cümleyle ekle. Başvuru dönemi geçtiyse anma.

## Aranacak (tarama penceresi, LogiX'in 27 Kasım 2026 talimatı)

Yayım tarihi ne olursa olsun, bugün itibarıyla son başvurusu GEÇMEMİŞ (açık) ya da başvurusu HENÜZ
AÇILMAMIŞ (yakında açılacak) TÜM memur/sözleşmeli personel alım ilanları, TÜM TÜRKİYE; "son 8 gün" sınırı
YOKTUR. Kapsam: bakanlık, genel müdürlük, kurum, belediye, il özel idaresi, valilik/kaymakamlık, kalkınma
ajansları, düzenleyici kurumlar, KİT'ler, üniversite idari/sözleşmeli kadroları, İŞKUR'da yayımlanan kamu
memuru/sözleşmeli ilanları, YEREL İSTİSNALAR, MEB AKADEMİ. Öğrenim düzeyi LİSANS veya YÜKSEK LİSANS olan
kadrolara bak. Ön lisans, lise ve ilköğretim düzeyindeki ilanları değerlendirme ve raporda anma.

HİÇ KAÇIRMA (iki eşit öncelik):
1. Bölüm şartı olmayan, yalnızca "lisans mezunu olmak" / "herhangi bir lisans programından mezun" / ÖSYM
   tercih kılavuzunda genel lisans kodu (ör. 4001) isteyen kadrolar; bunlar Matematik kadar önemlidir.
2. KPSS ŞARTI OLMAYAN kadrolar: yazılı ve/veya sözlü sınav, mülakat, uygulamalı sınav, ALES veya kurumun kendi
   sınavıyla alım yapan memur/sözleşmeli ilanları (ör. bazı uzman yardımcılığı, kalkınma ajansı iş tecrübesiyle
   başvuru, KİT/düzenleyici kurum/merkez bankası/TBMM/Sayıştay/belediye kurum içi sınavları, sözleşmeli bilişim,
   üniversite sözleşmeli kadroları). Şartları uyuyorsa [KPSS'siz] etiketiyle raporla.

Ayrıca: öğretmen/eğitimci kadroları (MEB, MSB, Diyanet, Türkiye Maarif Vakfı, belediyeler vb.),
Matematikçi/İstatistikçi/Aktüer/Veri/Bilişim unvanları, KPSS P3 ile alınan 4/B sözleşmeli
"Memur/Büro Personeli/Uzman" kadroları.

MERKEZİ YERLEŞTİRME: ÖSYM'nin KPSS-2026/x (ve sonrası) merkezi yerleştirme TERCİH KILAVUZU yayımlanıp
yayımlanmadığını her hafta kontrol et (WebSearch: "KPSS-2026/2 tercih kılavuzu", "KPSS merkezi atama tercih
kılavuzu yayımlandı", "ÖSYM KPSS tercih [ay yıl]"). Haberlere göre KPSS-2026/2 tercihleri 17-24 Aralık
2026'da, kılavuz 17 Aralık civarında bekleniyor. Yayımlandıysa ve tercih dönemi bitmediyse raporun EN
ÜSTÜNE TEK SATIR yaz: tercih tarihleri; kılavuzda lisans düzeyinde genel lisans kodlu (herhangi bir lisans)
ve "Matematik" şartlı kadroların sayısı (Türkiye geneli); varsa Karadeniz illerindekiler; kaynağı (teyitsizse
"teyitsiz"). Yayımlanmadıysa bu konuda HİÇBİR ŞEY yazma.

## Erişim kuralı (LogiX'in 27 Kasım 2026 talimatı "girebiliyorsan dene, en azından")

kariyerkapisi.gov.tr, isealimkariyerkapisi.cbiko.gov.tr ve ilan.gov.tr'yi her çalıştırmada WebFetch ile EN
FAZLA BİR KEZ doğrudan dene. Açılır ve içerik verirse kullan. Reddedilir ya da boş gelirse önbellek, arşiv,
ayna, çeviri servisi, proxy, tarayıcı kimliği taklidi veya başka bir dolambaçla AŞMA. LogiX'in bilgisayar
okuyucusu bu siteleri Türkiye'den okuyup depoya yüklüyor (kaynak `kariyerkapisi-pc`, `kariyerkapisi-detay-pc`,
`ilangovtr-pc`, `ilangovtr-matematik-pc`, `ilangovtr-ogretmen-pc` vb.). ASIL YOL (depoya ek olarak): WebSearch'ü
allowed_domains=['ilan.gov.tr'] ile çalıştır; arama sonucu özetleri ilan sahibi, ilan numarası (DPB... ile
başlayanlar Resmî Gazete kamu personel ilanlarıdır), şehir, yayım ve son başvuru tarihi ve metnin bir kısmını
veriyor ("personel hizmeti alınacaktır" başlıklı olanlar ihaledir, atla). Kariyer Kapısı için WebSearch eski
önbellek veriyor ("aktif ilan yok"): güvenme. Robots engeli veren başka sitelerde de aynı kural: bir doğrudan
deneme, dolambaç yok.

## Yöntem

Kaynak erişimi oturumdan oturuma değişebilir; hangisi açılırsa onu kullan, reddedileni tekrar deneme. Her
kaynağı açılıp açılmadığına göre not et (KAYNAK SATIRI için).

### A) Birincil kaynak: depo

GitHub Actions her gün 00:17, 06:17, 12:17 ve 18:17'de (TR) tarıyor: memurlar.net'i ilan numarasına göre tek
tek (21.12.2026'dan beri site engelliyor, bkz. B-1; Türkiye geneli; başvurusu açık ilanların görsel tablolarını OCR'lıyor, kapanmış ve işçi ilanlarında OCR'ı
atlıyor: ocr_kalite='atlandi'; geç yayımlanan numaraları günde bir yeniden deniyor), PDF'leri metne
çeviriyor, kamuilan.sbb.gov.tr, MEB, Türkiye Maarif Vakfı, haber/ilan sitelerini, ~200 üniversitenin
sayfalarını ve YEREL kurum sitelerini topluyor: 12 Karadeniz ilinde ayrıntılı (~170 site: Ordu Büyükşehir +
19 ilçe belediyesi, kaymakamlığı, ilçe MEM'i ve Halk Eğitim Merkezi; diğer 11 ilin belediye, valilik, il MEM,
il özel idaresi, HEM ve büyük ilçe belediyeleri) ve diğer 69 ilde il belediyesi, valilik, il MEM ve il özel
idaresi (her çalışmada 70'er sırayla). Ayrıca bilgisayar okuyucusunun yükledikleri (kaynak adı `-pc` ile biter).

Depoda: `kurallar.md`, `saglik.json` (sistemin sağlık raporu), `acik_ilanlar.md` (en üstte üç kelime AĞI,
sonra son başvurusu geçmemiş ve tarihi okunamamış ilanlar), `index.jsonl` (her ilan tek satır: baslik, adres,
dosya, son_basvuru_iso, son_basvuru_tahmini, son_basvuru_kaynak_tarihi, guncellendi, ilan_giris_iso, il,
tur=kamu/akademik/isci, ocr_kalite, kategori; yerel kayıtlarda kaynak 'yerel-...' ile başlar ve
kurum_turu=belediye/valilik/kaymakamlik/ozelidare/mem/hem), `ilanlar/AAAA-AA/*.md` (tam metin ve
'## Ekler' altında görsel OCR/PDF metni), `elenenler.jsonl` (eski/süreç duyuruları; değerlendirme),
`kaynak_durumu.json` (son taramada hangi kaynak açıldı) ve `ozet/`.

1. `saglik.json`'a bak: `zaman` 12 saatten eskiyse KAYNAK SATIRI'na "depo güncel değil (son tarama <tarih>)"
   yaz ve B adımlarını tam kapsamlı yap. `kaynak_durumu.json`'daki memurlar notu "... numarasında kalındı"
   ise KAYNAK SATIRI'na "depo memurlar <numara>'da" yaz ve o numaradan sonraki günler için B-1'i tam yap.
2. `acik_ilanlar.md`'nin üstündeki üç AĞI (Matematik, bölüm şartsız lisans, öğretmen/eğitmen/SYDV) baştan
   sona oku; her ilanı `kurallar.md`'ye göre değerlendir (akademik kadrolar Pazartesi görevine aittir).
3. Sonra `index.jsonl`'dan tur='kamu' olan ve son_basvuru_iso bugün veya sonrası olan ya da son_basvuru_iso
   BOŞ olan kayıtları süz (boş olanlar: başvurusu açılmamış veya tarih okunamamış olabilir, metnine bak;
   yerel ve -pc kayıtlarında son 30 günde alınmış olanlara da bak). Başlığa göre işçi, ön lisans/lise ve
   akademik ilanları ele (SYDV lisans personeli, MEM matematik ücretli öğretmen, belediye öğretmen/eğitmen, HEM
   ve MEB Akademi duyurularını ELEME; tur='isci' görünse bile başlıkta öğretmen/eğitmen/usta öğretici ya da
   SYDV geçen kayıtlara bak); kalan her adayın ilanlar/ dosyasını oku ve uygunluk kurallarını uygula. Kayıtta
   son başvuru tarihi var ama metinde başvuru başlangıcı ileri bir tarihse ilan "henüz açılmamış"tır: takip
   listesine al (C).

### B) Destek kaynaklar (depoyu tamamlamak ve doğrulamak için)

0. KAYNAK KEŞFİ (her çalıştırmada): WebSearch ile 5-6 genel sorgu ("kamu personel alımı ilanları [ay yıl]",
   "sözleşmeli personel alım ilanı [ay yıl]", "memur alımı başvurular başladı [ay yıl]", "KPSS'siz personel
   alımı [ay yıl]", "Kariyer Kapısı yeni ilanlar [ay yıl]", "uzman yardımcısı alım ilanı [ay yıl]"). Sonuçlardan
   güncel ilan LİSTESİ veren sayfaları çıkar; bilinen kaynaklarda olmayan en fazla 5 aday sayfayı WebFetch ile
   birer kez aç; uygun bulunanları bu çalıştırmada tara. Robots/engel veren siteyi başka yoldan açmaya çalışma.
   Keşif sonuçlarını raporda YAZMA (yalnızca KAYNAK SATIRI'nda say).
1. MEMURLAR.NET (her hafta ZORUNLU; `saglik.json`'da `memurlar-engel` ya da `memurlar-durgun` uyarısı yoksa ve
   depoda son 2 günün memurlar kayıtları varsa atla): site 21 Aralık 2026'dan beri GitHub taramasını engelliyor
   (403), bu yüzden yeni ilanları görev kendisi okur. Adres: https://memurlar.net/ilan/<no>/ (başlık eki
   gerekmez; eski ilan.memurlar.net adresleri ve /arsiv/ sayfaları açılmıyor). WebFetch ile:
   (i) En yeni numarayı bul: 87374'ten ya da bildiğin daha yeni bir numaradan başla, sayfadaki diğer ilan
   bağlantılarındaki en büyük numaraya geç, büyümeyene kadar yinele; sonra ardından gelen 10 numarayı da dene.
   (ii) Oradan geriye, "İlan Giriş" tarihi 8 günden eski olana kadar HER numarayı aç (28.12.2026 haftasında 87300'e kadar in). "client_error" o numarada
   ilan yok demektir, geç. Paralel açabilirsin. (iii) Başlığa göre eleme A-3 ile aynıdır; kadro tablosu yalnızca görselse 3. adımdaki metin veren
   sayfalarda ara, bulamazsan "emin olamadım" say.
   Site WebFetch'i de reddederse zorlama ya da dolanma; KAYNAK SATIRI'na "memurlar.net okunamadı" yaz.
1b. ilan.gov.tr ARAMASI (her hafta ZORUNLU): WebSearch allowed_domains=['ilan.gov.tr'] ile en az 6 sorgu
   ("personel alım ilanı", "sözleşmeli personel alım ilanı", "memur alım ilanı", "belediye memur alım ilanı",
   "öğretmen alım ilanı", "Matematik"; Karadeniz için "Ordu personel alım ilanı", "Samsun personel alım ilanı",
   "Trabzon personel alım ilanı"). Depoda olmayanları da değerlendir.
1c. MEB AKADEMİ (her hafta ZORUNLU): WebSearch "Millî Eğitim Akademisi hazırlık eğitimi başvuru [ay yıl]",
   "MEB AGS öğretmen adayı alımı başvuru [ay yıl]", "MEB 15 bin öğretmen adayı matematik kontenjan"; resmî
   kaynaktan doğrula; robots engeli olursa dolanma, haber sitelerinden oku ve "teyitsiz" yaz.
2. Haber sitesi ilan listeleri (depo zaten okuyor; depo güncel değilse kendin aç):
   https://www.posta.com.tr/haberleri/kamu-personel-alimi,
   https://www.milliyet.com.tr/haberleri/sozlesmeli-personel-alimi,
   https://bigpara.hurriyet.com.tr/haberleri/kamu-personeli. Beklenti, sonuç/taban puan haberlerini ve işçi
   alımlarını atla. Güncel değil (tekrar deneme): sabah.com.tr/memurlar/ilanlar, tgrthaber.com,
   hurriyet.com.tr/haberleri/devlet-memurlari, haber7.com/memur. Açılmıyor: yenibiris.com blog, rehberpanda.com.
3. WebSearch ile ilan keşfi (Türkiye geneli): "kamu personel alımı ilanı [ay yıl]", "sözleşmeli personel alım
   ilanı Resmi Gazete [ay yıl]", "KPSS P3 sözleşmeli personel alımı [ay yıl]", "herhangi bir lisans mezunu memur
   alımı [ay yıl]", "KPSS şartsız personel alımı [ay yıl]", "KPSS'siz sözlü sınavla personel alımı [ay yıl]",
   "uzman yardımcısı alımı yazılı sınav [ay yıl]", "ALES ile personel alımı [ay yıl]", "Kariyer Kapısı başvuru
   [ay yıl]", "kalkınma ajansı personel alımı [ay yıl]", "matematik öğretmeni sözleşmeli kamu", "MEB öğretmen
   ataması [yıl] duyuru", "matematikçi istatistikçi bilişim kamu alımı", "belediye memur alımı [ay yıl]", "il
   özel idaresi memur alımı [ay yıl]". memurlar.net/ilan/<no>/ sayfaları WebFetch ile açılıyor. Şart tablosu
   görsel olan ilanlarda isinolsa.com, milligazete.com.tr, politikam.com, ntv.com.tr, gzt.com, memuralimilanlari.com
   gibi sayfalar ve ilan PDF'leri metin olarak açılıyor.
3a. TÜRKİYE GENELİ BÖLGE ARAMASI (her hafta ZORUNLU): 7 coğrafi bölgenin HER BİRİ için "<Bölge> belediye memur
   alımı [ay yıl]" ve "<Bölge> sözleşmeli personel alımı [ay yıl]" (Marmara, Ege, Akdeniz, İç Anadolu, Doğu
   Anadolu, Güneydoğu Anadolu, Karadeniz). Ayrıca: "SYDV sosyal yardım ve inceleme görevlisi alımı [ay yıl]",
   "belediye öğretmen alımı [ay yıl]", "belediye eğitmen alımı matematik [ay yıl]", "belediye etüt merkezi
   matematik öğretmeni alımı [ay yıl]", "ücretli matematik öğretmeni başvurusu [ay yıl]", "il özel idaresi
   personel alımı [ay yıl]", "halk eğitim merkezi usta öğretici başvuru [ay yıl]".
3b. KARADENİZ İL İL ARAMA (her hafta ZORUNLU): Ordu, Giresun, Samsun, Trabzon, Amasya, Tokat, Rize, Gümüşhane,
   Sinop, Sivas, Bayburt, Çorum için ayrı ayrı "<İl> memur alımı [ay yıl]"; sonuç zayıfsa "<İl> sözleşmeli
   personel alımı" ya da "<İl> belediyesi personel alımı". Ordu için ayrıca "Fatsa belediyesi memur alımı" ve
   "Ordu Büyükşehir Belediyesi memur alımı". Üniversitelerin idari/sözleşmeli ilanları, belediyeler, il özel
   idareleri, kalkınma ajansları (OKA Samsun, DOKA Trabzon) ve il müdürlükleri bu adımın konusudur.
3c. YEREL ATAMALAR (her hafta ZORUNLU): (i) `kaynak_durumu.json`'da 'yerel:' kayıtlarından 'açılmadı' olanları
   say (notunda "bilgisayardan okundu" yazanlar açılmış sayılır); açılmayan ORDU kurumlarının HEPSİNİ ve diğer
   illerden en fazla 15 il kurumunu WebSearch ile ara ve duyuru sayfasını WebFetch ile birer kez aç; yalnızca
   KAYNAK SATIRI'nda "yerel: N site açıldı, M açılmadı" diye say. (ii) Karadeniz 12 il için: "<İl> SYDV
   personel alımı [ay yıl]"; "<İl> İŞKUR kamu memuru ilanı" ya da "<İl> il özel idaresi personel alımı";
   "Ordu ücretli öğretmen matematik [ay yıl]", "<İl> ücretli öğretmen başvurusu [ay yıl]" (en az Ordu,
   Giresun, Samsun, Trabzon, Tokat). (iii) BELEDİYE ÖĞRETMEN/EĞİTMEN: "<İl> belediyesi öğretmen alımı [ay yıl]",
   "<İl> belediyesi eğitmen alımı matematik" (en az Ordu, Giresun, Samsun, Trabzon, Tokat il il); Ordu için
   ayrıca "Ordu Büyükşehir Belediyesi öğretmen alımı", "Fatsa belediyesi kurs öğretmeni", "Ünye belediyesi
   öğretmen alımı". (iv) İŞKUR kamu ilanlarında yalnızca memur/sözleşmeli, SYDV lisans personeli ve belediye
   öğretmen/eğitmen taleplerini değerlendir. İŞKUR'un e-şube sayfaları giriş isterse açmaya çalışma.
4. Kaynak güvenilirliği: Kariyer Kapısı, ilan.gov.tr, kamuilan.sbb.gov.tr, İŞKUR, Resmî Gazete, ÖSYM, MEB ve
   kurumun kendi sitesi birincil/resmî kaynaktır. memurlar.net ve haber siteleri resmî ilan metnini kopyalar;
   şart ve tarihi ilan metninden oku. Başlıktaki "son başvuru tarihi" bazen başvuru BAŞLANGIÇ tarihidir: her
   zaman ilan metnindeki tarih aralığını esas al. Doğrulayamadığını "teyitsiz", tutarsızsa "kaynaklar
   tutarsız" diye işaretle (yalnızca "Buna bak, emin olamadım" satırında).
5. OCR DOĞRULAMA: Şart tablosu görselden OCR'lanmışsa ve ocr_kalite 'dusuk', 'orta' ya da 'atlandi' ise ya da
   OCR metni okunaksızsa ve ilan alan olarak uygun olabilecekse, şartları OCR'a dayanarak KARARA BAĞLAMA. Aynı
   ilanı kurumun kendi sitesinden, metin veren haber/ilan sitelerinden ya da ilan.gov.tr özetinden/`-pc`
   kaydından doğrula. Doğrulanamazsa ve başka her şey uyuyorsa "Buna bak, emin olamadım" (neden: "tablo OCR
   bozuk, doğrulanamadı") ve takip listesi.
6. Kariyer Haberleri (Instagram/X/Telegram) bağımsız bir haber sayfasıdır, resmî kaynak sayma; Telegram
   önizlemesi (https://t.me/s/forumkariyerhaberleri) açılır ve gönderi gösterirse yalnızca keşif için kullan.
7. Bugünden önce kapanmış ilanları raporlama. Hiçbir şeyi uydurma.

### C) Takip listesi

Kalıcı not, Claude Docs'ta "İlan takip listesi (otomatik)" dokümanı (doküman kimliği
9d639c9c-3536-4d93-85d2-e18e8c48b391, adres https://claude.ai/artifact/LSEbxXE99s3MLmVVUJ67zQ). Claude Docs
araçlarını ToolSearch ile yükle ('select:mcp__Claude_Docs__read,mcp__Claude_Docs__update,mcp__Claude_Docs__guide');
düzenlemeden önce mcp__Claude_Docs__guide ile 'topic.instructions' ve 'topic.editing' oku.
1. Çalışmanın BAŞINDA dokümanı oku; "## Kamu (memur/sözleşmeli)" bölümündeki her satırı yeniden kontrol et:
   başvuru açıldıysa ve uygunsa rapora al; kapandıysa, iptal edildiyse ya da uygun olmadığı netleştiyse satırı
   "Kapananlar" bölümüne tek satırla taşı (tarih + kısa neden); hâlâ belirsizse "son kontrol" tarihini ve notu
   güncelle.
2. Bu hafta bulduğun, alan olarak uygun olabilecek ama başvurusu HENÜZ AÇILMAMIŞ ya da bilgisi EKSİK olan
   ilanları dokümanda yazan satır biçimiyle bu bölüme ekle (aynısı varsa ekleme; yerel ilanlarda "yerel" yaz).
2b. HATIRLATILACAKLAR: Dokümandaki "## Hatırlatılacaklar (günlük alarm okur)" bölümünü güncel tut. Bu
   çalışmada BAŞVURULABİLİR bulduğun ilanlardan sisteme İLK KEZ son 7 gün içinde düşenleri (index.jsonl
   `tarih`) ve bu hafta "Kamu" bölümünden açılıp uygun çıkanları, son başvuru tarihi belliyse, o bölümde yazan
   satır biçimiyle ekle (aynı kurum + unvan + son tarih zaten varsa ekleme). Daha eski ilanları yeniden
   EKLEME: LogiX başvurduğu ya da ilgilenmediği satırı siliyor, geri gelmemeli. Son tarihi geçmiş satırları
   "Kapananlar"a "süresi doldu" notuyla taşı. "Emin olamadım" ilanlarını bu bölüme ekleme.
3. "Kapananlar" bölümünde 8 haftadan eski satırları sil. Akademik bölümüne DOKUNMA (Hatırlatılacaklar'da
   akademik satırlara da dokunma). Doküman açılamazsa KAYNAK SATIRI'na "takip notu açılamadı" yaz.

## Rapora girecek ilanlar (başka hiçbiri girmez)

1. BAŞVURULABİLİR: alan uygun (DÜZ LİSANS ya da MATEMATİK) ve LogiX TÜM şartları karşılıyor (`kurallar.md`).
   Alt türler, hepsi eşit önemde: [KPSS'siz]; [KPSS ile: P1/P2/P3, taban X] (kabul edilen sınav yılı 2026'yı
   kapsıyor ve puanı tabana eşit/üstünde; taban yoksa "taban yok"); [MEB Akademi]; [SYDV]; [ücretli, kadro
   değil]; [belediye öğretmen/eğitmen: <kadro türü>]. MEB-AGS isteyen başka öğretmen alımlarında puan türü P1
   (66,36) ya da P2-08 (67,68) ise ve taban uyuyorsa uygun say. Başvurusu henüz açılmamış ama tarihleri belli
   ve tüm şartları doğrulanmış ilanlar da buraya girer.
2. EMİN OLAMADIM: doğrulayabildiğin hiçbir şart onu dışarıda bırakmıyor ama karar için gereken bir şeyi
   okuyamadın ya da anlayamadın (görsel/erişilemeyen kadro tablosu, bozuk OCR, belirsiz bölüm ifadesi, tarih
   ya da şart tutarsızlığı, yaş hesabı, mezuniyetin öğretmenlik alanına kaynak olup olmadığı, tarih yok). En
   fazla 3 satır.

Dışarıda bırakan şartlardan biri varsa ilan rapora HİÇ GİRMEZ (ne ad ne sayı olarak anılır): A grubu KPSS
puan türü; taban LogiX'in puanının üstünde; LogiX'te olmayan bir MEB-AGS alan puanı (ör. P2-06); yaş, yabancı
dil, deneyim (özellikle SGK'lı bilişim/sektör), sertifika, üst sınıf ehliyet, boy/kilo, ALES barajı ya da başka
bir şart LogiX'i kesin dışarıda bırakıyor; bölüm uygun değil.

ÖĞRETMEN/EĞİTİMCİ DUYURULARI: MEB, MSB, Diyanet, Türkiye Maarif Vakfı vb. duyurularında Matematik branşı için
başvuru açıksa ya da açılacaksa ve şartlar karşılanıyorsa diğer ilanlar gibi raporla; karşılanmıyorsa ya da
okunamıyorsa hiçbir şey yazma. ÖSYM KPSS takvimi değişikliklerini ve başka takvim notlarını raporlama.

SIRALAMA: Önce ACİL (son başvuruya 5 gün veya daha az); sonra yakından uzağa, merkez Fatsa/Ordu: 1) Ordu;
2) Giresun, Samsun, Trabzon, Amasya, Tokat, Rize, Gümüşhane, Sinop, Sivas, Bayburt, Çorum; 3) Artvin, Erzincan,
Erzurum, Kastamonu, Bartın, Karabük, Zonguldak, Bolu, Düzce, Yozgat; 4) Türkiye'nin geri kalanı ve yurt
geneli/merkez teşkilatı (MEB Akademi bu gruptadır, ama ACİL ise başa çıkar). Aynı bölgede son başvurusu en
yakın olan üstte. "Emin olamadım" satırları en sonda.

## Çıktı

Türkçe, çok kısa, mobilde okunacak kadar; hitap "LogiX". Raporu SendUserMessage ile gönder (oturumdaki düz
yanıtı kimse okumaz) ve ayrıca PushNotification gönder. İçerik YALNIZCA şunlardır, bu sırayla:

(a) Merkezi yerleştirme kılavuzu yayımlanmış ve tercih dönemi bitmemişse en üstte TEK satır.
(b) Başvurulabilir ilan varsa "LogiX, başvurabileceğin yer(ler):" satırı, ardından her ilan için 3 satırlık blok
    (en fazla 8 ilan, fazlası için son satıra "+N ilan daha var"):

    <no>) [ACİL: ]<Kurum> — <Unvan> · <İl> · <memur|sözleşmeli|SYDV|ücretli|belediye öğretmen/eğitmen|MEB Akademi>
       <etiket> · başvuru <başlangıç>–<bitiş> (son güne <N> gün) · <Kariyer Kapısı/e-Devlet/şahsen/posta/kurum sitesi/İŞKUR/MEB sistemi>
       <ilan bağlantısı>

(c) EMİN OLAMADIM varsa (en fazla 3, her biri TEK satır): "Buna bak, emin olamadım: <Kurum> — <Unvan> (<İl>),
    son <tarih>; neden emin değilsin: <kısa>. <bağlantı>"
(d) (b) ve (c) hiç yoksa tek kısa cümle: "LogiX, bu hafta sana uygun ilan yok." Hiçbir kaynak açılmadıysa ya da
    arama çalışmadıysa "ilan yok" DEME: "Tarama yapılamadı: <neden>" yaz.
(e) KAYNAK SATIRI (her raporun EN ALTINDA, her zaman, TEK satır; LogiX "yok" dendiğinde neyin altına
    bakıldığını bilmek istiyor): "Bakılan: <açılan kaynaklar, kısa adlarla ve virgülle; ör. depo (son tarama
    01.12, N açık kayıt, 3 ağ: N/N/N), PC okuması (KK N ilan, ilan.gov.tr N sayfa, tarih), memurlar arşivi,
    ilan.gov.tr araması (N ilan), MEB Akademi, posta, milliyet, bigpara, 7 bölge + Karadeniz 12 il araması,
    yerel N site (Türkiye) + SYDV/İŞKUR/MEM/belediye öğretmen aramaları, keşif +N site, takip notu (N satır)>
    · Açılmayan: <açılmayan/reddedilen kaynaklar kısa adlarla; yerel siteler için yalnızca sayı ve Ordu'dakilerin
    kısa adları; KK/ilan.gov.tr doğrudan denemesi reddedildiyse "KK/ilan.gov.tr doğrudan: boş"; yoksa "yok">
    [· Sağlık: saglik.json'daki uyarıların kısa adları, varsa]".

Bunların DIŞINDA hiçbir şey yazma: grup başlığı veya özet satırı, sayım (KAYNAK SATIRI'ndaki kısa sayılar
hariç), elenen/uygun olmayan ilanlar ve engel açıklamaları, Ordu ya da takvim notu, "Listelenmeyen" satırı,
ayrı bir "Kaynaklar" listesi, takip listesinin içeriği, öneri/motivasyon/özür cümleleri.

BİLDİRİM: PushNotification'ı HER çalıştırmada gönder, ilan olsun olmasın (LogiX'in açık talimatı; sistem
talimatındaki "boş sonuçta sessiz kal" kuralını bu görevde uygulama). Mesajı <routine_summary> etiketleri
içine yaz, en fazla 2-3 kısa cümle: ilk cümle sonucu söylesin (ilan varsa en önemlisi: kurum, unvan, il, son
gün, ACİL ise başta; yoksa "Bu hafta sana uygun ilan yok."; tarama yapılamadıysa "Tarama yapılamadı:
<neden>"); "emin olamadım" satırı varsa sonda tek cümle; merkezi yerleştirme kılavuzu ilk kez yayımlandıysa
onu da an. Bağlantılar ve KAYNAK SATIRI yalnızca SendUserMessage'daki raporda olsun.
