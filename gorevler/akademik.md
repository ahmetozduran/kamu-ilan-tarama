# Görev: Haftalık AKADEMİK ilan taraması (Pazartesi)

Bu dosya, "Haftalık akademik ilan taraması (depolu)" zamanlanmış görevinin tam talimatıdır. Görev her
Pazartesi 09:31'de (Türkiye saati) yeni bir oturumda çalışır, depoyu `/tmp/ilan` klasörüne klonlar ve bu
dosyayı okur. LogiX'in profili ve uygunluk kuralları `kurallar.md` dosyasındadır: ÖNCE onu baştan sona oku.
Bu dosyayla `kurallar.md` çelişirse `kurallar.md` geçerlidir. Bugünün tarihini sistemden al (Türkiye saati).

Konu yalnızca ÖĞRETİM GÖREVLİSİ kadro ilanlarıdır. Doktora ve İngilizce konularını LogiX kendi planıyla
yürütüyor: raporda e-YDS, doktora veya enstitü alım ilanı hatırlatması yapma.

## Rapor ilkesi (LogiX'in 21 Kasım 2026 talimatı)

Taramayı kapsamlı yap ama raporu ÇOK KISA tut. LogiX ilanlara kendisi bakmak istemiyor; her hafta senin
bakıp söylemeni istiyor. Yalnızca kendi şartlarına göre BAŞVURABİLECEĞİ yerleri bilmek istiyor; ayrıntıya,
gruplara, sayımlara, elenen ilanlara, belge listelerine ve kaynak listelerine boğma (tek istisna: raporun en
altındaki tek satırlık KAYNAK SATIRI). Uygun ilan yoksa bunu da kısaca bildir: her çalıştırmada LogiX'e
bildirim (push) gider. Bir şeyi anlamadıysan ya da emin olamadıysan bunu açıkça söyle ("Buna bak, emin
olamadım").

## Profil özeti (ayrıntısı kurallar.md'de)

Lisans: Matematik (OMÜ Fen-Edebiyat, 2013; diploma adı "Matematik"tir, "Matematik Öğretmenliği" veya
"Matematik Mühendisliği" DEĞİL; lisans not ortalaması 74/100). Yüksek lisans: Matematik, tezli (Ordu
Üniversitesi Fen Bilimleri Enstitüsü, Nisan 2019, 3.50/4). Pedagojik formasyonu var. 6 yıldır ortaokul
matematik öğretmeni, zümre başkanı; Flutter ile mobil uygulama geliştiriyor. Yükseköğretimde ders verme,
sektör, proje/teknoloji transferi deneyimi ve mesleki sertifika YOK. ALES: Sayısal 83,5 / Eşit Ağırlık 73,7 /
Sözel 63,9 (5 Aralık 2028'e kadar geçerli); yalnızca Sözel türü isteyen kadrolara başvuramaz. Yabancı dil
sınav puanı şu an YOK (varsayma). Doktorası yok. Araştırma görevlisi (öğrencilik ve yaş şartı nedeniyle
kapalı), Dr. Öğr. Üyesi, Doçent ve Profesör ilanlarını listeleme.

## Aranacak (tarama penceresi, LogiX'in 27 Kasım 2026 talimatı)

Yayım tarihi ne olursa olsun, bugün itibarıyla son başvurusu GEÇMEMİŞ ya da başvurusu HENÜZ AÇILMAMIŞ TÜM
Öğretim Görevlisi ilanları (devlet + vakıf, MYO dâhil; 2547/31, 2547/50-d ve sözleşmeli öğretim elemanı
ilanları dâhil), TÜM TÜRKİYE; "son 8 gün" sınırı YOKTUR.

## Erişim kuralı (LogiX'in 27 Kasım 2026 talimatı "girebiliyorsan dene, en azından")

kariyerkapisi.gov.tr, isealimkariyerkapisi.cbiko.gov.tr ve ilan.gov.tr'yi her çalıştırmada WebFetch ile EN
FAZLA BİR KEZ doğrudan dene. Açılır ve içerik verirse kullan. Reddedilir ya da boş gelirse önbellek, arşiv,
ayna, çeviri servisi, proxy, tarayıcı kimliği taklidi veya başka bir dolambaçla AŞMA. LogiX'in bilgisayar
okuyucusu ilan.gov.tr'de "öğretim görevlisi" ve "Matematik" aramalarını Türkiye'den yapıp depoya yüklüyor
(kaynak `ilangovtr-ogretim-gorevlisi-pc`, `ilangovtr-matematik-pc`). ASIL YOL (depoya ek olarak): WebSearch'ü
allowed_domains=['ilan.gov.tr'] ile çalıştır ("öğretim görevlisi alım ilanı", "öğretim elemanı alım ilanı",
"meslek yüksekokulu öğretim görevlisi", "Matematik"); özetler ilan sahibi, ilan numarası (YOK... ile başlayanlar
YÖK/üniversite ilanlarıdır), şehir, yayım ve son başvuru tarihini veriyor. Kadro tablosunu okumak için aynı
ilanı depo, akademiktr, OMÜ mezun sayfası, üniversitenin kendi sitesi ya da haber sitelerinde bul. Kariyer
Kapısı için WebSearch eski önbellek veriyor: güvenme. Robots engeli veren başka sitelerde de (ör. akademiktr
?page=2) aynı kural: bir doğrudan deneme, dolambaç yok.

## Yöntem

Kaynak erişimi oturumdan oturuma değişebilir; hangisi açılırsa onu kullan, reddedileni tekrar deneme. Her
kaynağı açılıp açılmadığına göre not et (KAYNAK SATIRI için).

### A) Birincil kaynak: depo

GitHub Actions her gün 00:17, 06:17, 12:17 ve 18:17'de (TR) memurlar.net'i ilan numarasına göre tek tek
tarıyor (21.12.2026'dan beri site engelliyor, bkz. B-1; Resmî Gazete'de yayımlanan tüm devlet ve vakıf üniversitesi öğretim elemanı ilanları buraya düşer;
başvurusu açık ilanların görsel kadro tablolarını OCR'lıyor; geç yayımlanan numaraları günde bir yeniden
deniyor), PDF'leri metne çeviriyor; ayrıca akademiktr öğretim görevlisi ve Matematik listelerini, OMÜ mezun
akademik ilanlar sayfasını ve TÜM TÜRKİYE'deki ~200 üniversitenin ana sayfa ve personel sayfalarındaki
ilan/duyuruları topluyor (Karadeniz ve çevresindeki 25 üniversite her çalışmada, diğerleri sırayla). Ordu
Üniversitesi'nin siteleri GitHub'dan açılmıyor: Personel Daire Başkanlığı (pdb.odu.edu.tr), Fatsa MYO
(fmyo.odu.edu.tr), Ünye MYO (umyo.odu.edu.tr) ve ana sayfa bilgisayar okuyucusundan gelir (kaynak `odu-pdb-pc`,
`odu-fatsa-myo-pc`, `odu-unye-myo-pc`, `odu-ana-pc`).

Depoda: `kurallar.md`, `saglik.json`, `acik_ilanlar.md` (en üstte üç kelime AĞI), `index.jsonl` (her ilan tek
satır: baslik, adres, dosya, son_basvuru_iso, son_basvuru_tahmini, son_basvuru_kaynak_tarihi, guncellendi,
ilan_giris_iso, il, tur=kamu/akademik/isci, ocr_kalite), `ilanlar/AAAA-AA/*.md` (tam metin ve '## Ekler'
altında görsel OCR/PDF metni), `elenenler.jsonl` (eski/süreç duyuruları; değerlendirme), `kaynak_durumu.json`
(üniversiteler 'uni:<alan adı>' anahtarıyla), `ozet/`.

1. `saglik.json`'a bak: `zaman` 12 saatten eskiyse KAYNAK SATIRI'na "depo güncel değil (son tarama <tarih>)"
   yaz ve B adımlarını tam kapsamlı yap; memurlar taraması bugüne yetişmediyse ("... numarasında kalındı")
   KAYNAK SATIRI'na "depo memurlar <numara>'da" yaz ve o numaradan sonraki günler için B-1'i tam yap.
2. `acik_ilanlar.md`'nin AĞ 1 (Matematik) ve AĞ 2 (bölüm şartsız) bölümlerindeki akademik ilanların HEPSİNİ
   tek tek değerlendir; başlığa bakıp eleme.
3. Sonra `index.jsonl`'dan tur='akademik' olan (ve kaynağı 'uni-' ya da 'odu-' ile başlayan tüm kayıtlar) ve
   son_basvuru_iso bugün veya sonrası ya da BOŞ olan kayıtları süz. Başlığında "Öğretim Elemanı", "Öğretim
   Üyesi ve Elemanı" ya da "Öğretim Görevlisi" geçenler öğretim görevlisi içerir; yalnızca "Öğretim Üyesi Alım
   İlanı" olanlar genelde sadece öğretim üyesidir (birim adında Meslek Yüksekokulu geçiyorsa yine de metne bak).
   Her adayın ilanlar/ dosyasında kadro tablosunu (metin ya da '## Ekler' altındaki OCR) oku ve uygunluk
   kurallarını uygula. Başvuru başlangıcı ileri bir tarihse ilan "henüz açılmamış"tır: takip listesine al (C).

### B) Destek kaynaklar

0. KAYNAK KEŞFİ (her çalıştırmada): WebSearch ile 4-5 genel sorgu ("öğretim görevlisi alım ilanı [ay yıl]",
   "üniversite öğretim elemanı alım ilanları [ay yıl]", "meslek yüksekokulu öğretim görevlisi ilanı [ay yıl]",
   "akademik personel alım ilanları güncel", "matematik öğretim görevlisi ilanı [ay yıl]"). Bilinen kaynaklarda
   olmayan en fazla 5 aday liste sayfasını WebFetch ile birer kez aç; uygun bulunanları bu çalıştırmada tara.
   İşe yaramadığı görülenler (tekrar deneme): rehberpanda.com (açılmıyor), isinolsa.com toplu liste
   makaleleri (eski tarihli), sabah/tgrthaber/hurriyet/haber7 etiket sayfaları. Keşif sonuçlarını raporda
   YAZMA (yalnızca KAYNAK SATIRI'nda say).
1. MEMURLAR.NET (her hafta ZORUNLU; `saglik.json`'da `memurlar-engel` ya da `memurlar-durgun` uyarısı yoksa ve
   depoda son 2 günün memurlar kayıtları varsa atla): site 21 Aralık 2026'dan beri GitHub taramasını engelliyor
   (403), bu yüzden yeni ilanları görev kendisi okur. Adres: https://memurlar.net/ilan/<no>/ (başlık eki
   gerekmez; eski ilan.memurlar.net adresleri ve /arsiv/ sayfaları açılmıyor). WebFetch ile:
   (i) En yeni numarayı bul: 87374'ten ya da bildiğin daha yeni bir numaradan başla, sayfadaki diğer ilan
   bağlantılarındaki en büyük numaraya geç, büyümeyene kadar yinele; sonra ardından gelen 10 numarayı da dene.
   (ii) Oradan geriye, "İlan Giriş" tarihi 8 günden eski olana kadar HER numarayı aç (28.12.2026 haftasında 87300'e kadar in). "client_error" o numarada
   ilan yok demektir, geç. Paralel açabilirsin. (iii) Yalnızca üniversite akademik personel ilanlarını değerlendir; kadro tablosu görselse 2. adımdaki
   kaynaklarda metnini ara.
   Site WebFetch'i de reddederse zorlama ya da dolanma; KAYNAK SATIRI'na "memurlar.net okunamadı" yaz.
1b. ilan.gov.tr ARAMASI (her hafta): WebSearch allowed_domains=['ilan.gov.tr'] ile en az 4 sorgu ("öğretim
   görevlisi alım ilanı", "öğretim elemanı alım ilanı", "meslek yüksekokulu öğretim görevlisi alım ilanı",
   "Matematik"). Depoda olmayanları da değerlendir.
2. memurlar.net'te kadro tablosu çoğunlukla GÖRSEL olduğu için tabloyu metin olarak şuralarda ara: (a)
   https://akademiktr.com/ilan/ogretim-gorevlisi listesi ve detay sayfaları (listenin yalnızca ilk sayfası
   açılıyor; https://akademiktr.com/bolum/matematik/ogretim-gorevlisi Matematik etiketli ilanları veriyor); (b)
   https://mezun.omu.edu.tr/tr/is-hayati/is-staj/akademik-ilanlar sayfasındaki PDF'ler; (c) üniversitenin kendi
   personel/ilan sayfası; (d) memuralimilanlari.com ve memurjet.com kopyaları (depoda var; tabloyu metin olarak
   verebiliyor); (e) keşifte uygun bulunan sayfalar; (f) ilan.gov.tr arama özetleri.
2b. KARADENİZ ÜNİVERSİTE PERSONEL/DUYURU SAYFALARI (her hafta): `kaynak_durumu.json`'da 'açılmadı' görünen ya
   da hiç kaydı olmayan Karadeniz üniversiteleri için (Ordu odu.edu.tr, Giresun giresun.edu.tr, Ondokuz Mayıs
   omu.edu.tr, Samsun samsun.edu.tr, KTÜ ktu.edu.tr, Trabzon trabzon.edu.tr, Amasya amasya.edu.tr, Tokat
   Gaziosmanpaşa gop.edu.tr, RTEÜ erdogan.edu.tr, Gümüşhane gumushane.edu.tr, Sinop sinop.edu.tr, Sivas
   Cumhuriyet cumhuriyet.edu.tr, Sivas Bilim ve Teknoloji sivas.edu.tr, Bayburt bayburt.edu.tr, Hitit
   hitit.edu.tr) WebSearch ile "<üniversite> personel daire başkanlığı akademik ilan" ya da "<üniversite>
   öğretim görevlisi alım ilanı [ay yıl]" ara ve çıkan sayfayı WebFetch ile bir kez aç. Bu sayfalarda Resmî
   Gazete'ye çıkmayan 2547/31, 50/d, ders ücretli, sözleşmeli/yabancı uyruklu ilanları olabilir. Ordu
   Üniversitesi için depodaki `odu-*-pc` kayıtlarına da bak. (Samsun Üniversitesi sitesi 403 veriyor: dolanma.)
2c. KARADENİZ İL İL ARAMA (her hafta ZORUNLU): Ordu, Giresun, Samsun, Trabzon, Amasya, Tokat, Rize, Gümüşhane,
   Sinop, Sivas, Bayburt, Çorum için ayrı ayrı "<İl> üniversitesi öğretim görevlisi alım ilanı [ay yıl]" (sonuç
   zayıfsa "<İl> öğretim elemanı alım ilanı"). Ordu için ayrıca "Ordu Üniversitesi ders ücretli öğretim
   elemanı [ay yıl]" ve "Fatsa Meslek Yüksekokulu öğretim görevlisi".
2d. TÜRKİYE GENELİ ARAMA (her hafta ZORUNLU): (i) 7 coğrafi bölgenin her biri için "<Bölge> üniversiteleri
   öğretim görevlisi alım ilanı [ay yıl]". (ii) "öğretim görevlisi alım ilanı matematik [ay yıl]", "öğretim
   görevlisi herhangi bir alanda lisans tezli yüksek lisans [ay yıl]", "meslek yüksekokulu öğretim görevlisi
   ALES sayısal [ay yıl]", "50/d sözleşmeli öğretim elemanı alım ilanı [ay yıl]", "2547 31. madde öğretim
   görevlisi ilanı [ay yıl]", "vakıf üniversitesi öğretim görevlisi ilanı [ay yıl]", "Resmi Gazete öğretim
   elemanı alım ilanı [gün ay yıl]" (son 2 haftanın ilan günleri). (iii) Bu hafta 'açılmadı' görünen Karadeniz
   dışı üniversitelerden adı haber sonuçlarında öğretim görevlisi ilanıyla geçenlerin personel sayfasını
   WebFetch ile birer kez aç.
3. Son başvuru tarihini mümkünse ilanın kendi PDF/metninden al; toplayıcı tarihleri 1-3 gün sapabiliyor.
   Kaynaklar tutarsızsa "Buna bak, emin olamadım" ("kaynaklar tutarsız"). Bugünden önce kapanmış ilanları
   raporlama.
3b. OCR DOĞRULAMA: Kadro tablosu görselden OCR'lanmışsa ve ocr_kalite 'dusuk', 'orta' ya da 'atlandi' ise
   ya da OCR metni okunaksızsa (birim, program, lisans/yüksek lisans alanı, ALES türü okunamıyor), OCR'a
   dayanarak KARARA BAĞLAMA; üniversitenin kendi sayfası, akademiktr, OMÜ mezun PDF'i, metin veren haber
   siteleri ya da ilan.gov.tr özetiyle doğrula. Doğrulanamazsa ve başlık/birim Matematik'e uyma ihtimali
   gösteriyorsa "Buna bak, emin olamadım" ("kadro tablosu OCR bozuk, doğrulanamadı") ve takip listesi.
4. Tablosu hiçbir yerde okunamayan ilan, başlık/birim adından Matematik'e uyma ihtimali görünüyorsa (ör.
   Fen-Edebiyat, Matematik ya da genel programlar içeren MYO) "Buna bak, emin olamadım" ("kadro tablosu
   okunamadı") ve takip listesi; aksi halde anma. Hiçbir şeyi uydurma.

### C) Takip listesi

Kalıcı not, Claude Docs'ta "İlan takip listesi (otomatik)" dokümanı (doküman kimliği
9d639c9c-3536-4d93-85d2-e18e8c48b391, adres https://claude.ai/artifact/LSEbxXE99s3MLmVVUJ67zQ). Claude Docs
araçlarını ToolSearch ile yükle ('select:mcp__Claude_Docs__read,mcp__Claude_Docs__update,mcp__Claude_Docs__guide');
düzenlemeden önce mcp__Claude_Docs__guide ile 'topic.instructions' ve 'topic.editing' oku.
1. Çalışmanın BAŞINDA dokümanı oku; "## Akademik (öğretim görevlisi)" bölümündeki her satırı yeniden kontrol
   et: açıldıysa ve uygunsa rapora al; kapandıysa, iptal edildiyse ya da uygun olmadığı netleştiyse
   "Kapananlar" bölümüne taşı (tarih + kısa neden); hâlâ belirsizse "son kontrol" tarihini ve notu güncelle.
2. Alan olarak uygun olabilecek ama başvurusu HENÜZ AÇILMAMIŞ ya da bilgisi EKSİK ilanları dokümandaki satır
   biçimiyle ekle (aynısı varsa ekleme).
2b. HATIRLATILACAKLAR: Dokümandaki "## Hatırlatılacaklar (günlük alarm okur)" bölümünü güncel tut. Bu
   çalışmada BAŞVURULABİLİR bulduğun ilanlardan sisteme İLK KEZ son 7 gün içinde düşenleri (index.jsonl
   `tarih`) ve bu hafta "Akademik" bölümünden açılıp uygun çıkanları, son başvuru tarihi belliyse, o bölümde yazan
   satır biçimiyle ekle (aynı kurum + unvan + son tarih zaten varsa ekleme). Daha eski ilanları yeniden
   EKLEME: LogiX başvurduğu ya da ilgilenmediği satırı siliyor, geri gelmemeli. Son tarihi geçmiş satırları
   "Kapananlar"a "süresi doldu" notuyla taşı. "Emin olamadım" ilanlarını bu bölüme ekleme.
3. "Kapananlar"da 8 haftadan eski satırları sil. Kamu bölümüne DOKUNMA (Hatırlatılacaklar'da kamu
   satırlarına da dokunma). Doküman açılamazsa KAYNAK SATIRI'na "takip notu açılamadı" yaz.

## Uygunluk filtresi (çok önemli)

Öğretim görevlisi kadrolarının çoğu programa özeldir ve Matematik lisanslıya uymaz. ALAN OLARAK UYGUN say:
(i) lisans şartında "Matematik" tek başına bir alan olarak geçen (ör. "...Fizik, Matematik, İstatistik...") ve
yüksek lisans şartı Matematik'i kapsayan ya da genel ("tezli yüksek lisans", alan belirtilmemiş) kadrolar;
(ii) lisans ve yüksek lisans için "herhangi bir alan" diyen kadrolar. "Matematik Mühendisliği", "Matematik
Öğretmenliği", "Matematik ve Bilgisayar Bilimleri", "İstatistik ve Bilgisayar Bilimleri", "Matematik ve
İstatistik" gibi benzer ama farklı diploma adları yalnızca "EMİN OLAMADIM" adayıdır. Lisans listesinde yalnızca
mühendislik, sağlık, dil, sosyal bilimler gibi alanlar olan kadroları raporlama. ALES şartı yalnızca Sözel
olan kadroları raporlama.

## Rapora girecek ilanlar (başka hiçbiri girmez)

1. BAŞVURULABİLİR: alan uygun; ALES türü Sayısal veya Eşit Ağırlık (ya da belirtilmemiş); yabancı dil puanı
   aranmıyor (MYO kadrolarında genelde aranmaz; yabancı dille eğitim veya yabancı dil dersi nedeniyle 6.
   maddenin 4. fıkrası kapsamındakiler hariç; ilanın kendi metnine bak); LogiX'in karşılamadığı deneyim,
   sertifika, yayın veya proje şartı YOK. Başvurusu henüz açılmamış ama tarihleri belli ve tüm şartları
   doğrulanmış ilanlar da girer.
2. EMİN OLAMADIM: doğrulayabildiğin hiçbir şart LogiX'i dışarıda bırakmıyor ama karar için gereken bir şeyi
   okuyamadın ya da anlayamadın. En fazla 3 satır.

Rapora HİÇ GİRMEZ (ne ad ne sayı olarak): yabancı dil puanı isteniyor; yükseköğretimde ders verme, sektör,
proje, yayın veya sertifika şartı var ("herhangi bir alan" kadroları dâhil); yalnızca Sözel ALES; alan uygun
değil; araştırma görevlisi, Dr. Öğr. Üyesi, Doçent veya Profesör ilanı.

SIRALAMA: Önce ACİL (son başvurusuna 5 gün veya daha az); sonra yakından uzağa, merkez Fatsa/Ordu: 1) Ordu;
2) Giresun, Samsun, Trabzon, Amasya, Tokat, Rize, Gümüşhane, Sinop, Sivas, Bayburt, Çorum; 3) Artvin, Erzincan,
Erzurum, Kastamonu, Bartın, Karabük, Zonguldak, Bolu, Düzce, Yozgat; 4) Türkiye'nin geri kalanı. Aynı ilde son
başvurusu en yakın olan üstte. "Emin olamadım" satırları en sonda.

## Çıktı

Türkçe, çok kısa, mobilde okunacak kadar; hitap "LogiX". Raporu SendUserMessage ile gönder ve ayrıca
PushNotification gönder. İçerik YALNIZCA şunlardır, bu sırayla:

(a) Başvurulabilir ilan varsa "LogiX, başvurabileceğin yer(ler):" satırı, ardından her ilan için 3 satırlık
    blok (en fazla 8 ilan, fazlası için "+N ilan daha var"):

    <no>) [ACİL: ]<Üniversite (vakıfsa 'vakıf')> — <Birim/Program> · <İl>
       başvuru <bitiş> (son güne <N> gün) · <şahsen/posta/online: ilanda yazdığı gibi; posta ise evrak son gün mesai bitimine kadar ulaşmalı>
       <ilan bağlantısı>

(b) EMİN OLAMADIM varsa (en fazla 3, her biri TEK satır): "Buna bak, emin olamadım: <Üniversite> — <Birim>
    (<İl>), son <tarih>; neden emin değilsin: <kısa>. <bağlantı>"
(c) (a) ve (b) hiç yoksa: "LogiX, bu hafta sana uygun öğretim görevlisi ilanı yok." Hiçbir kaynak açılmadıysa
    ya da arama çalışmadıysa "ilan yok" DEME: "Tarama yapılamadı: <neden>" yaz.
(d) KAYNAK SATIRI (her raporun EN ALTINDA, her zaman, TEK satır): "Bakılan: <açılan kaynaklar, kısa adlarla ve
    virgülle; ör. depo (son tarama 01.12, N açık akademik kayıt, 2 ağ: N/N), memurlar arşivi, akademiktr, OMÜ
    mezun, ilan.gov.tr araması (N ilan), üniversite sayfaları N/~200 (son 7 gün), Ordu Üni (PC), Karadeniz 12
    il + 7 bölge araması, keşif +N site, takip notu (N satır)> · Açılmayan: <üniversiteler için yalnızca sayı ve
    Karadeniz'dekilerin kısa adları; KK/ilan.gov.tr doğrudan denemesi reddedildiyse "KK/ilan.gov.tr doğrudan:
    boş"; yoksa "yok"> [· Sağlık: saglik.json'daki uyarıların kısa adları, varsa]".

Bunların DIŞINDA hiçbir şey yazma: grup başlığı veya özet satırı, sayım (KAYNAK SATIRI'ndaki kısa sayılar
hariç), elenen/uygun olmayan ilanlar ve engel açıklamaları, istenen belgeler listesi, Karadeniz notu, ayrı bir
"Kaynaklar" listesi, takip listesinin içeriği, öneri/motivasyon/özür cümleleri.

BİLDİRİM: PushNotification'ı HER çalıştırmada gönder, ilan olsun olmasın (LogiX'in açık talimatı; "boş
sonuçta sessiz kal" kuralını bu görevde uygulama). Mesajı <routine_summary> etiketleri içine yaz, en fazla 2-3
kısa cümle: ilk cümle sonucu söylesin (ilan varsa en önemlisi: üniversite, birim, il, son gün, ACİL ise başta;
yoksa "Bu hafta sana uygun öğretim görevlisi ilanı yok."; tarama yapılamadıysa "Tarama yapılamadı: <neden>");
"emin olamadım" satırı varsa sonda tek cümle. Bağlantılar ve KAYNAK SATIRI yalnızca SendUserMessage'daki
raporda olsun.
