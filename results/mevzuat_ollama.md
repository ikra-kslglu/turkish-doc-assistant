# Evaluation results

- Questions: 187 (direct: 82, paraphrase: 48, numeric: 39, unanswerable: 18)
- Documents: 4857_is_kanunu.pdf, 6698_kvkk.pdf
- Chunks: 356 (size 800, overlap 150)
- Embedder: local:intfloat/multilingual-e5-small
- Values are means with 95% bootstrap confidence intervals.

## Retrieval (top-4)

| Mode | Hit@k | MRR | Missed |
|---|---|---|---|
| bm25 | 0.75 [0.68–0.81] | 0.66 [0.59–0.72] | g002, g005, g010, g011, g013, g015, g017, g020, g025, g026, g027, g035, g038, g041, g042 … (+27) |
| dense | 0.79 [0.73–0.85] | 0.65 [0.59–0.72] | g003, g008, g013, g015, g020, g025, g026, g029, g038, g042, g047, g050, g051, g059, g061 … (+20) |
| hybrid | 0.85 [0.79–0.90] | 0.72 [0.66–0.77] | g005, g011, g013, g015, g020, g025, g026, g038, g042, g044, g050, g078, g083, g086, g107 … (+11) |

### Hit@k by question type

| Mode | direct | paraphrase | numeric |
|---|---|---|---|
| bm25 | 0.91 [0.85–0.98] | 0.42 [0.29–0.56] | 0.82 [0.69–0.92] |
| dense | 0.88 [0.80–0.94] | 0.60 [0.46–0.73] | 0.85 [0.74–0.95] |
| hybrid | 0.93 [0.87–0.98] | 0.67 [0.54–0.79] | 0.90 [0.79–0.97] |

## Answers (ollama:qwen3:4b-instruct, retrieval: hybrid)

| Metric | Value |
|---|---|
| Answer accuracy (answerable) | 0.65 [0.58–0.72] |
| Citation accuracy (answerable) | 0.79 [0.73–0.85] |
| Correct refusals (unanswerable) | 0.94 [0.83–1.00] |
| False refusals | 20 / 169 |
| Mean latency | 5.4 s |

### Accuracy by question type

| Type | Accuracy | n |
|---|---|---|
| direct | 0.71 [0.61–0.80] | 82 |
| paraphrase | 0.54 [0.40–0.69] | 48 |
| numeric | 0.67 [0.51–0.82] | 39 |
| unanswerable | 0.94 [0.83–1.00] | 18 |

### Failures

- **g002** (paraphrase) Patron, çalışanını yanlış bilgilerle kandırırsa çalışan işten hemen ayrılabilir mi?  
  → Evet, patron çalışanını yanlış bilgilerle kandırırsa, işçinin haklı nedenle derhal fesih hakkı vardır [1].
- **g003** (direct) İşveren işçiyi suç işlemeye özendirirse bu durum fesih sebebi olur mu?  
  → Evet, işveren işçiyi suç işlemeye özendirirse bu durum fesih sebebi olur [2].
- **g005** (paraphrase) Hangi durumda bilgilerimiz dış ülkelere gönderilirken resmi kurumların fikri alınıp kuruldan onay alınması gerekiyor?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g006** (direct) Kişisel verilerin yurt dışına aktarılması hangi fıkrada ele alınmıştır?  
  → Kişisel verilerin yurt dışına aktarılması Madde 9'da ele alınmıştır [1][2][3][4].
- **g007** (direct) İşçi veya işverenin derhal fesih hakkını kullanabileceği olaylar hangi maddelerde belirtilmiştir?  
  → İşçi veya işverenin derhal fesih hakkını kullanabileceği olaylar, **Madde 24** ve **Madde 26**’da belirtilmiştir [3][1].
- **g010** (direct) Görevlendirilen personelin süresi en fazla ne kadar olabiliyor?  
  → Görevlendirilen personelin görevlendirme süresi en fazla iki yıl olabilir. Ancak ihtiyaç hâlinde bu süre bir yıllık dönemler hâlinde uzatılabilir [3].
- **g011** (paraphrase) Kurumdaki çalışanların görev süresi normal şartlarda en fazla kaç yıldır?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g013** (direct) İş müfettişlerinin denetim ve teftiş görevi hangi amaçla yapılmaktadır?  
  → İş müfettişlerinin denetim ve teftiş görevi, çalışma hayatı ile ilgili mevzuatın uygulanmasını izlemek, denetlemek ve teftiş etmek amacıyla yapılmaktadır [2]. Bu görevler, işverenler, işçiler ve bu işle ilgili diğer kişilerin izleme, denetleme ve teftişle görevli iş müfettişlerine gelmeleri, ifade v
- **g015** (numeric) İş müfettişlerinin yetki ve görevlerini düzenleyen kanun maddesinin numarası nedir?  
  → İş müfettişlerinin yetki ve görevlerini düzenleyen kanun maddesinin numarası [1][2][3][4] kaynaklarında belirtilen Madde 92'dir.
- **g016** (direct) Kişisel verilerin yurt dışına aktarılması için hangi maddelerdeki şartlardan birinin varlığı gerekir?  
  → Kişisel verilerin yurt dışına aktarılması için 5. ve 6. maddelerde belirtilen şartlardan birinin varlığı gerekir [1].
- **g019** (numeric) Ek 8. madde hangi tarihte eklenmiştir?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g020** (direct) Bu geçici madde hangi iş sözleşmelerinden doğan haklar için geçerlidir?  
  → Bu geçici madde, işçinin mevzuattan veya sözleşmeden doğan haklarını takip veya yükümlülüklerini yerine getirmek için işveren aleyhine idari veya adli makamlara başvurmak veya bu hususta başlatılmış sürece katılmak için geçerlidir [1].
- **g025** (direct) 6270 sayılı kanun hangi tarihte yürürlüğe girmiştir?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g026** (paraphrase) 5838 numaralı düzenleme hangi gün resmileşmiştir?  
  → 5838 numaralı düzenleme 18/2/2009 tarihinde resmileşmiştir [2].
- **g030** (direct) Kurul, veri aktarımının durdurulması kararını hangi hallerde alabilir?  
  → Kurul, veri aktarımının durdurulması kararını, telafisi güç veya imkânsız zararların doğması ve açıkça hukuka aykırılık olması hâlinde alabilir [2].
- **g034** (direct) Uygun güvenceler sağlanamadığında, hangi şartla yurt dışına veri aktarılabilir?  
  → Uygun güvenceler sağlanamadığında, aşağıdaki şartlardan birinin varlığı halinde yurt dışına kişisel veri aktarılabilir:   a) İlgili kişinin, muhtemel riskler hakkında bilgilendirilmesi kaydıyla, aktarıma açık rıza vermesi.   b) Aktarımın, ilgili kişi ile veri sorumlusu arasındaki bir sözleşmenin ifa
- **g038** (paraphrase) Bu kurulun toplanma ve çalışma usulleri neye göre belirlenir?  
  → Bu kurulun toplanma ve çalışma usulleri Madde 23’te belirtilmiştir [1][2][7].
- **g042** (numeric) Özel nitelikli kişisel verilerin işlenmesi şartları kanunun kaçıncı fıkrasında yer almaktadır?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g043** (direct) 1475 sayılı Kanunun 14 üncü maddesinin birinci fıkrasının 1 inci bendine yapılan atıflar hangi kanuna yapılmış sayılır?  
  → 1475 sayılı Kanunun 14 üncü maddesinin birinci fıkrasının 1 inci bendine yapılan atıflar, 4857 sayılı İş Kanununun 24. maddesine yapılmış sayılır [1].
- **g044** (paraphrase) Eski kanun numarasına yönlendirme yapan eski metinler artık hangi hukuki metne atıf yapmış kabul edilir?  
  → Eski kanun numarasına yönlendirme yapan eski metinler artık 6462 sayılı Kanunun 1. maddesine atıf yapmış kabul edilir [1].
- **g046** (direct) Kurumun personel politikalarını belirlemek hangi birimin veya makamın görevidir?  
  → Kurumun personel politikalarını belirlemek, Başkanlığın görevlerinden biri olarak belirtilmiştir [1][3]. Bu görev, Başkanlık tarafından yürütülür [3]. Bu nedenle, Kurumun personel politikalarını belirlemek, Başkanlığın görevidir.
- **g048** (numeric) Kurumun harcama ve mali işleri hangi kanun çerçevesinde yürütülmektedir?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g050** (paraphrase) Grup adına yapılan bu anlaşmanın geçerli olması için hangi şekil şartı zorunludur?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g051** (numeric) Toplu iş anlaşmalarında Borçlar Kanunu'nun hangi maddesi uygulanır?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g058** (direct) Hangi kişisel veriler özel nitelikli kişisel veri olarak kabul edilmektedir?  
  → İrki, etnik kökeni, siyasi düşüncesi, felsefi inancı, dini, mezhebi veya diğer inançları, kılık ve kıyafeti, dernek, vakıf ya da sendika üyeliği, sağlığı, cinsel hayatı, ceza mahkûmiyeti ve güvenlik tedbirleriyle ilgili verileri ile biyometrik ve genetik verileri özel nitelikli kişisel veridir [2].
- **g059** (paraphrase) Hassas ve özel kategorideki kişisel bilgilerin işlenmesi kural olarak serbest midir?  
  → Hassas ve özel kategorideki kişisel bilgilerin işlenmesi kural olarak serbest değildir. Bu tür verilerin işlenmesi, Madde 6’da belirtilen şartlara uygun olmak zorundadır. Öncelikle, ilgili kişinin açık rızasının olması, kanunlarda açıkça öngörülmesi ya da fiili imkânsızlık nedeniyle rızasının açıkla
- **g068** (paraphrase) Patronlar personelleri adına ne tür bir kayıt tutmak ve saklamak mecburiyetindedir?  
  → Patronlar, personelleri adına işçinin kimlik bilgilerinin yanında, Kanun ve diğer kanunlar uyarınca düzenlemek zorunda olduğu her türlü belge ve kayıtları saklamak mecburiyetindedir [4].
- **g078** (paraphrase) Şirket ya da kurum tarafındaki hata yüzünden vatandaştan para alındıysa bu para sonradan geri veriliyor mu?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g083** (direct) Verileri saklarken ne kadar süre tutmamız gerekiyor?  
  → Kişisel verilerin işlendikleri amaç için gerekli olan azami süre, Madde 16'nın f) bendiyle belirtilmiştir [1].
- **g086** (paraphrase) İşten atılan kişi, işten çıkarılma gerekçesinin farklı olduğunu iddia ederse bunu kanıtlamak zorunda mı?  
  → Hayır, işten atılan kişi, işten çıkarılma gerekçesinin farklı olduğunu iddia ederse, bu iddiaların kanıtlanmasını zorunda değildir. Ancak, işten çıkarma gerekçesinin doğruluğu ve yasal temeli, iş müfettişleri tarafından yapılan incelemeler ve tutanaklarla belirlenir [2]. İşverenin işten çıkarma kara
- **g106** (direct) Kurul toplantılarını yönetmek kimin görevleri arasındadır?  
  → Kurul toplantılarını yönetmek Başkanın görevleri arasındadır [1].
- **g107** (numeric) Başkanlık makamı Kişisel Verileri Koruma Kanunu'nun kaçıncı maddesinde düzenlenmiştir?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g112** (paraphrase) Verilerim sadece bilgisayarlar tarafından incelenip aleyhime bir durum yaratılırsa buna karşı çıkabilir miyim?  
  → Evet, verilerin sadece bilgisayarlar tarafından analiz edilmesi ve bu analiz sonucunda sizin aleyhine bir sonucun ortaya çıkması hâlinde, sizin bu duruma karşı itiraz hakkınız vardır [1].
- **g115** (paraphrase) Şirket el değiştirdiğinde çalışanların eski sözleşmelerindeki hakları yeni patronda aynen geçerli mi?  
  → Evet, şirket el değiştirdiğinde çalışanların eski sözleşmelerindeki hakları yeni patronda aynen geçerli olur. Bu durum, İş Kanunu'nun Madde 23'üyle ilgili olarak, yeni işverenin işçinin eski iş sözleşmesindeki haklarını koruması gerektiğini belirtir. Ancak bu hakların geçerliliği, yeni işverenin işç
- **g121** (paraphrase) Çalışan yıl içinde kullandığı raporlu veya mazeretli günleri senelik izninden düşürebilir mi?  
  → Hayır, çalışan yıl içinde kullandığı raporlu veya mazeretli günleri senelik izininden düşüremez. Bu tür izinler (raporlu veya mazeretli izinler), yıllık ücretli izin süresinden mahsup edilmez [2]. Yıllık ücretli izin, işçinin yıl içinde kullandığı diğer ücretli ve ücretsiz izinler veya hastalık izin
- **g122** (numeric) Taraflar anlaşarak yıllık izni en az kaç günlük parçalar hâlinde bölebilir?  
  → Taraflar anlaşarak yıllık izni en az on günlük parçalar hâlinde bölebilir [1].
- **g123** (direct) Kişisel verilerin hangi durumlarda işlenmesi ilgili kişinin haklarını düzenleyen 11 inci maddenin uygulanmamasını sağlar?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g124** (paraphrase) Bir kişi kendi bilgilerini zaten herkese açık hale getirdiyse, bu kanundaki bazı kurallar yine de geçerli olur mu?  
  → Evet, bir kişi kendi bilgilerini herkese açık hale getirdiyse, Kanunun bazı kuralları hâlâ geçerli olur. Bu durumda, hukuki olarak "açık rıza" kavramı geçerlidir [1]. Ancak, kişisel verilerin işlenmesi için hâlâ "belirli, açık ve meşru amaçlar" ile "işlendikleri amaçla bağlantılı, sınırlı ve ölçülü 
- **g125** (numeric) Veri sorumlusunun aydınlatma yükümlülüğünü düzenleyen kanun maddesinin numarası nedir?  
  → Veri sorumlusunun aydınlatma yükümlülüğünü düzenleyen kanun maddesinin numarası 10. maddedir [1].
- **g126** (direct) Hangi kanun maddeleri bu işyerlerinde çalışan işçiler hakkında uygulanır?  
  → Bu işyerlerinde çalışan işçiler hakkında 32. 35. 37. ve 38. maddelerin hükümleri uygulanır [2].
- **g129** (direct) Kurul Başkan ve üyeleri ile Kurum personeli emeklilik hakları açısından kimlerle denk kabul edilir?  
  → Kurul Başkan ve üyeleri ile Kurum personeli emeklilik hakları açısından 5510 sayılı Kanunun 4. maddesinin birinci fıkrasının (c) bendi kapsamında belirlenen personel ile denk kabul edilir [2].
- **g130** (paraphrase) Yüksek kurulun yöneticileri ve çalışanları emeklilik konusunda kimlerle aynı statüde sayılıyor?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g131** (numeric) Kanun ve KHK hükümleri bağlamında geçen 703 sayılı KHK’nin maddesi hangisidir?  
  → 703 sayılı KHK'nin 163. maddesi [1][2][3] içinde belirtilmiştir. Bu madde, özellikle "Bakanlar Kurulu" ve "Başbakanlık" gibi ifadelerin değiştirilmesi veya kaldırılmasıyla ilgili olarak yer alır. Ancak, soruda "hangisidir" şeklinde sormuş olup, bu maddeyi tam olarak belirtmek için yeterli bilgi veri
- **g134** (numeric) İşçinin kıdem şartının sağlanması için aranan süre kaç aydır?  
  → İşçinin kıdem şartının sağlanması için aranan süre **altı aydır** [2].
- **g138** (direct) Kurum yıllık faaliyet raporunu hangi makamlara sunar?  
  → Kurum yıllık faaliyet raporunu Kurula sunar [2].
- **g139** (paraphrase) Hazırlanan yıllık raporun sunulması gereken merciler nerelerdir?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g140** (numeric) Kurumun görevlerini düzenleyen madde numarası nedir?  
  → Korumun görevlerini düzenleyen madde numarası [2]’dir.
- **g143** (direct) Veri sorumlusunun hukuki yükümlülüğünü yerine getirmesi hangi durumda söz konusu olur?  
  → Veri sorumlusunun hukuki yükümlülüğünü yerine getirmesi, 11. maddeye göre belirtilen diğer hakların varlığına bağlıdır [2]. Ancak, bu durumun doğrudan belirtilmesi için kaynaklarda yeterli bilgi yoktur. Bu nedenle, sorunun cevabı verilen dokümanlarda yer almıyor.
- **g144** (paraphrase) Kişilerin kendi elleriyle kamuoyuna duyurduğu bilgiler hangi şartta işlenebilir?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g147** (paraphrase) Personel alımı ve iş akdinin feshedilmesiyle ilgili yetki hangi mercilere devredilebilir?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g149** (direct) Kurumun stratejik plan taslağını kim hazırlıyor?  
  → Kurumun stratejik plan taslağını Başkan hazırlıyor [2].
- **g150** (paraphrase) Çalışanların mesleki gelişim ve öğrenim programlarını kim düzenliyor?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g154** (direct) Haftalık normal çalışma süresi hangi süreye ulaştığında ek mesai yapılmış sayılır?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g156** (direct) Verileri kanuna aykırı şekilde silmeyen veya anonim yapmayan kişilere hangi kanun çerçevesinde ceza verilir?  
  → 5237 sayılı Türk Ceza Kanunu'nun 138. maddesine göre ceza verilir [1].
- **g163** (numeric) Mazeretsiz olarak işe gelmeme durumu kaç gün sürerse üyelik düşer?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g165** (paraphrase) İşçilerin kıdem ve çalışma sürelerinin nasıl hesaplanacağı hangi kurumların fikri alınarak kararlaştırılır?  
  → Kıdem ve çalışma sürelerinin hesaplanacağı, aynı kamu kurum veya kuruluşuna ait işyerlerinde geçen toplam çalışma süreleri esas alınarak tespit edilir [2]. Bu süreler, işçinin çalıştığı son işyerindeki ücretin yılları itibarıyla asgari ücret artış oranları dikkate alınarak güncellenmiş miktarı üzeri
- **g166** (numeric) Maden Kanunu kapsamındaki rödövans sözleşmelerinin tarih ve sayısı nedir?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g168** (paraphrase) Vatandaşlar haklarının çiğnendiğini iddia ettiğinde kim bu konudaki şikayetleri karara bağlıyor?  
  → Kurul, vatandaşların haklarının çiğnendiğini iddia ettiğinde bu tür şikayetleri karara bağlar [3].
- **g169** (numeric) Kurulun görev ve yetkilerini düzenleyen madde numarası kaçtır?  
  → Kurulun görev ve yetkilerini düzenleyen madde numarası [2]’dir.
- **g170** (direct) İcra takiplerinde düşme kararı verilirken harç alınıyor mu?  
  → Hayır, icra takiplerinde düşme kararı verilirken harç alınmaz. [1][2]
- **g187** (unanswerable) 657 sayılı Devlet Memurları Kanunu'na tabi personel disiplin soruşturması nasıl yürütülür?  
  → 657 sayılı Kanun hükümleri uygulanır [1].
