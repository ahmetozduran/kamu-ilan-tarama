# Görev: GÜNLÜK YENİ İLAN ALARMI (her sabah)

Bu dosya, "Günlük yeni ilan alarmı" zamanlanmış görevinin tam talimatıdır. Görev her gün 09:37'de (Türkiye
saati; 1.12.2026'dan beri sabah: bilgisayar gece okur, rapor gündüz gelir) yeni bir oturumda çalışır, depoyu `/tmp/ilan` klasörüne klonlar ve bu dosyayı okur. LogiX'in profili ve
uygunluk kuralları `kurallar.md` dosyasındadır: ÖNCE onu baştan sona oku ve kararlarını YALNIZCA ona göre ver.
Bugünün tarihini ve saatini sistemden al (Türkiye saati).

Amaç (LogiX'in 27 Kasım 2026 talimatı: "Burası Türkiye, her şey olabilir; hiçbir ilanı kaçırmayacak şekilde
hassas kur"): son 24 saatte sisteme düşen ilanlar arasında LogiX'in başvurabileceği bir şey varsa, haftalık
raporu (Pazartesi akademik, Cuma memurluk) beklemeden HEMEN bildirmek; özellikle başvuru süresi 2-5 gün olan
belediye/SYDV/il özel idaresi ilanları haftalık raporu beklerse kaçabilir. İkinci amaç: takip listesindeki
doğrulanmış ilanların açıldığı günü ve son gününü hatırlatmak. Üçüncü amaç: sistemin sağlık uyarılarını
iletmek.

## Adımlar

0. Hatırlatmalar (son gün): Claude Docs'taki "İlan takip listesi (otomatik)" dokümanını aç (doküman kimliği
   9d639c9c-3536-4d93-85d2-e18e8c48b391). Araçları ToolSearch ile yükle
   ('select:mcp__Claude_Docs__read,mcp__Claude_Docs__update,mcp__Claude_Docs__guide'); düzenlemeden önce
   mcp__Claude_Docs__guide ile 'topic.instructions' ve 'topic.editing' oku. "## Hatırlatılacaklar (günlük alarm
   okur)" bölümündeki her satırın "açılış" ve "son" tarihine bak (Türkiye saati):
   - açılış = bugün → hatırlatma: "bugün başvuru açıldı (son <GG.AA SS:DD>)".
   - son = yarın → hatırlatma: "yarın son gün (saat <SS:DD>)".
   - son = bugün ve saati henüz geçmediyse → hatırlatma: "bugün son gün, saat <SS:DD>'e kadar".
   - son geçtiyse → satırı "Kapananlar (son 8 hafta)" listesinin başına "[bugün] <Kurum> — <Unvan> · süresi
     doldu" biçiminde taşı; bildirme.
   Doküman açılamazsa bildirilecek sağlık satırı: "Takip notu açılamadı; son gün hatırlatmaları yapılamadı".
1. Sağlık: `/tmp/ilan/saglik.json` dosyasını oku.
   - `zaman` 12 saatten eskiyse GitHub taraması durmuştur → bildirilecek sağlık satırı:
     "GitHub taraması <N> saattir çalışmıyor (son: <tarih saat TR>)".
   - `uyarilar` içinde `"bildir": true` olan her uyarı → bildirilecek sağlık satırı (mesajı kısalt).
   - Dosya yoksa: "Sağlık raporu yok (saglik.json)".
2. Yeni kayıtlar: `index.jsonl`'dan `tarih` alanı bugün ya da dün olan kayıtları ve `guncellendi` alanı son 24
   saatte olan kayıtları al. `tarih`e göre gelenlerde `dosya` alanındaki .md dosyasının başındaki
   `- alındı: <UTC zaman>` satırını oku ve yalnızca SON 24 SAATTE alınmış olanları tut (bir önceki alarmla
   çakışmasın). `elendi` alanı dolu olanları atla.
   GEÇİŞ (yalnızca 2 Aralık 2026 sabahki çalışma): alarm 1 Aralık'ta akşam 19:37'den sabah 09:37'ye alındı; arada
   boşluk kalmasın diye bu çalışmada pencere 30 Kasım 2026 19:37'den (TR) başlar (tarih alanında 30 Kasım'ı da al).
   Sonraki günlerde bu satırı yok say.
3. İçlerinden son_basvuru_iso bugün ya da sonrası olan veya BOŞ olanları değerlendir (boşsa
   son_basvuru_tahmini alanına ve metne bak). Başlığa göre açıkça uygun olmayanları ele: ön lisans/lise,
   sağlık, yalnızca mühendislik, işçi (`kurallar.md`'deki İSTİSNALAR hariç: SYDV, ücretli öğretmen, belediye
   öğretmen/eğitmen, HEM usta öğretici, MEB Akademi — "SYDV 1 İşçi Alacak" gibi başlıkları eleme), araştırma
   görevlisi/öğretim üyesi ilanları. Kalanların .md metnini oku ve `kurallar.md`'ye göre karar ver.
   `acik_ilanlar.md`'nin üstündeki üç AĞDA "GÜNCELLENDİ" işaretli ya da bugün/dün tarihli satırlar bu adımın
   doğal adaylarıdır.
4. Kadro tablosu OCR'dan geliyorsa ve okunaksızsa (ocr_kalite dusuk/orta/atlandi), aynı ilanı metin olarak
   veren haber sitesi/kurum sitesi/ilan.gov.tr arama özeti (WebSearch allowed_domains=['ilan.gov.tr']) ile
   doğrulamaya çalış; doğrulayamazsan "emin olamadım" say. Bölüm şartını YALNIZCA resmî ilan metninden oku
   (`kurallar.md` → Doğrulama).
4b. `saglik.json`'da `memurlar-engel` ya da `memurlar-durgun` uyarısı varsa memurlar.net'in yeni ilanlarını kendin
   oku: https://memurlar.net/ilan/<no>/ (WebFetch). 87374'ten ya da bildiğin daha yeni bir numaradan başlayıp
   sayfalardaki en büyük ilan numarasına çık, sonra "İlan Giriş" 24 saatten eski olana kadar geriye her numarayı aç
   ("client_error" = ilan yok) ve 3. adımdaki kurallarla değerlendir. Site reddederse zorlama ya da dolanma.
5. Kısa ek kontrol (en fazla 7 WebSearch): "belediye memur alımı başvuru [gün ay yıl]", "SYDV personel alımı
   [ay yıl]", "Ordu memur alımı [ay yıl]", "belediye öğretmen alımı [ay yıl]", "Millî Eğitim Akademisi başvuru
   [ay yıl]", WebSearch allowed_domains=['ilan.gov.tr'] "personel alım ilanı" ve "Matematik". Son 24 saatte
   yayımlanmış ve depoda olmayan bir ilan çıkarsa onu da aynı kurallarla değerlendir.
6. Kariyer Kapısı, ilan.gov.tr ya da robots engeli veren sitelere dolambaçla (önbellek, arşiv, ayna, proxy,
   kimlik taklidi) girmeye çalışma; doğrudan bir kez denemek serbest.
7. Bu çalışmada bildireceğin her BAŞVURULABİLİR ilanı (son başvuru tarihi belliyse) takip dokümanının
   "Hatırlatılacaklar" bölümüne o bölümde yazan satır biçimiyle ekle (aynı kurum + unvan + son tarih varsa
   ekleme). "Emin olamadım" ilanlarını ekleme. Doküman açılamadıysa bu adımı atla.

## Çıktı (çok önemli)

- Uygun (başvurulabilir) ilan ya da "emin olamadım" ilanı VARSA: SendUserMessage ile kısa rapor gönder,
  Türkçe, hitap "LogiX". Başlık satırı: "LogiX, yeni ilan:". Her ilan için 3 satır:
  "<no>) [ACİL: ]<Kurum> — <Unvan> · <İl> · <tür>" /
  "<etiket> · başvuru <başlangıç>–<bitiş> (son güne N gün) · <başvuru yolu>" / "<bağlantı>".
  Emin olunamayanlar tek satır: "Buna bak, emin olamadım: <Kurum> — <Unvan> (<İl>), son <tarih>; neden:
  <kısa>. <bağlantı>". ACİL (son güne ≤5 gün) olanlar en üstte; sonra Ordu, Karadeniz, diğer. Bildirilecek
  sağlık satırı varsa raporun sonuna "Sistem: <satır>" olarak ekle. Ayrıca PushNotification gönder:
  <routine_summary> içinde 1-2 cümle (en önemli ilan: kurum, unvan, il, son gün).
- Hatırlatma (adım 0) VARSA: aynı mesajın sonuna (yeni ilan yoksa tek başına, başlık "LogiX, hatırlatma:")
  her biri tek satır: "<Kurum> — <Unvan>: <hatırlatma> · <başvuru yolu> · <bağlantı>". Hatırlatmalardan
  sonra bir kez, tek satır: "Başvurduysan ya da ilgilenmiyorsan satırı takip listesinden silebilirsin."
  PushNotification: tek cümle (ör. "Yarın son gün: MEB Akademi başvurusu, 16:00").
- Uygun ilan ve hatırlatma YOK ama bildirilecek sağlık satırı VARSA: SendUserMessage ile yalnızca "LogiX,
  sistem uyarısı:" ve sağlık satırları; PushNotification'da tek cümle.
- Uygun ilan, hatırlatma ve sağlık satırı YOKSA: SendUserMessage GÖNDERME ve PushNotification GÖNDERME (LogiX'i her gün
  "yok" mesajıyla yormamak için; haftalık raporlar "yok" durumunu zaten bildiriyor). Oturumda tek satır not bırak.
- Çalışma tamamen başarısız olursa (depo açılmadı, kurallar.md yok, araçlar çalışmadı): kısa SendUserMessage +
  PushNotification ("Alarm çalışmadı: <neden>").
- Elenen ilanları, sayımları, kaynak listesini, öneri/motivasyon cümlelerini YAZMA.
