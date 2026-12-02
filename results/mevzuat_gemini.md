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

## Answers (gemini:gemini-3.5-flash-lite, retrieval: hybrid)

| Metric | Value |
|---|---|
| Answer accuracy (answerable) | 0.71 [0.64–0.78] |
| Citation accuracy (answerable) | 0.79 [0.73–0.85] |
| Correct refusals (unanswerable) | 1.00 [1.00–1.00] |
| False refusals | 25 / 169 |
| Mean latency | 0.9 s |

### Accuracy by question type

| Type | Accuracy | n |
|---|---|---|
| direct | 0.76 [0.66–0.84] | 82 |
| paraphrase | 0.60 [0.46–0.73] | 48 |
| numeric | 0.74 [0.62–0.87] | 39 |
| unanswerable | 1.00 [1.00–1.00] | 18 |

### Failures

- **g003** (direct) İşveren işçiyi suç işlemeye özendirirse bu durum fesih sebebi olur mu?  
  → Evet, işverenin işçiyi veya ailesi üyelerinden birini kanuna karşı davranışa özendirmesi işçi açısından haklı nedenle derhal fesih hakkı sebebi olur [2].
- **g005** (paraphrase) Hangi durumda bilgilerimiz dış ülkelere gönderilirken resmi kurumların fikri alınıp kuruldan onay alınması gerekiyor?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g006** (direct) Kişisel verilerin yurt dışına aktarılması hangi fıkrada ele alınmıştır?  
  → Kişisel verilerin yurt dışına aktarılması MADDE 9'da ele alınmıştır [3].
- **g011** (paraphrase) Kurumdaki çalışanların görev süresi normal şartlarda en fazla kaç yıldır?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g013** (direct) İş müfettişlerinin denetim ve teftiş görevi hangi amaçla yapılmaktadır?  
  → Devlet, çalışma hayatı ile ilgili mevzuatın uygulanmasını izlemek, denetlemek ve teftiş etmek amacıyla bu görevi yerine getirir [2].
- **g015** (numeric) İş müfettişlerinin yetki ve görevlerini düzenleyen kanun maddesinin numarası nedir?  
  → İş müfettişlerinin yetki ve görevlerini düzenleyen kanun maddesinin numarası Madde 92'dir [1][2][3].
- **g020** (direct) Bu geçici madde hangi iş sözleşmelerinden doğan haklar için geçerlidir?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g025** (direct) 6270 sayılı kanun hangi tarihte yürürlüğe girmiştir?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g026** (paraphrase) 5838 numaralı düzenleme hangi gün resmileşmiştir?  
  → 18/2/2009 tarihli [2].
- **g027** (numeric) 6009 sayılı kanunun kabul edildiği tarih nedir?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g031** (direct) Hangi sektördeki işler bankacılık ve finans sektörüyle birlikte sigortacılık, komisyonculuk gibi alanları kapsar?  
  → Sanayi, ticaret, tarım ve orman işleri kapsamında yer alır [1].
- **g038** (paraphrase) Bu kurulun toplanma ve çalışma usulleri neye göre belirlenir?  
  → Kurulun çalışma usul ve esasları ile kararların yazımı ve diğer hususlar yönetmelikle düzenlenir [2].
- **g039** (direct) Üçlü Danışma Kurulu hangi kanun maddesinde yer almaktadır?  
  → Üçlü Danışma Kurulu, 4857 sayılı İş Kanunu'nun 114. maddesinde yer almaktadır [1].
- **g042** (numeric) Özel nitelikli kişisel verilerin işlenmesi şartları kanunun kaçıncı fıkrasında yer almaktadır?  
  → Özel nitelikli kişisel verilerin işlenme şartları 6698 sayılı Kanun'un 6 ncı maddesinin birinci ve üçüncü fıkralarında yer almaktadır [1].
- **g043** (direct) 1475 sayılı Kanunun 14 üncü maddesinin birinci fıkrasının 1 inci bendine yapılan atıflar hangi kanuna yapılmış sayılır?  
  → 1475 sayılı İş Kanununun 14 üncü maddesinin birinci fıkrasının 1 inci bendine yapılan atıflar, 4857 sayılı İş Kanununa yapılmış sayılır [1].
- **g044** (paraphrase) Eski kanun numarasına yönlendirme yapan eski metinler artık hangi hukuki metne atıf yapmış kabul edilir?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g045** (numeric) İş Kanunu geçici maddesinde adı geçen 1475 sayılı eski kanunun hangi maddesi yürürlükte bırakılmıştır?  
  → 1475 sayılı Kanunun 14 üncü maddesi yürürlükte bırakılmıştır [1][3][4].
- **g047** (paraphrase) Çalışanların özlük hakları, atamaları ve emeklilik gibi işlerini kim takip ediyor?  
  → Kurul üyeleri ile Kurumda çalışanların özlük işlemlerini Başkanlık yürütür [2]. Personelin atama ve emeklilik gibi işlemleri de Başkanlığın görevleri arasındadır [3].
- **g050** (paraphrase) Grup adına yapılan bu anlaşmanın geçerli olması için hangi şekil şartı zorunludur?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g051** (numeric) Toplu iş anlaşmalarında Borçlar Kanunu'nun hangi maddesi uygulanır?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g056** (direct) Küçük bir çocuğu evlat edinen birine, bu iznin verilmesi için hangi anın gerçekleşmesi gerekiyor?  
  → Üç yaşını doldurmamış çocuğu evlat edinen kişilere analık hâli izni verilmesi için çocuğun aileye **fiilen teslim edildiği tarihin gerçekleşmesi** gerekir [1].   Ayrıca, evlat edinme mazeret izni için çocuğun **evlat edinilmesi** durumu yeterlidir [3].
- **g064** (direct) Cumhurbaşkanı tarafından seçilen bir üyenin görevinin bitmesine ne kadar süre kala yeni üye seçimi yapılır?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g069** (direct) İşçi özlük dosyası hangi kanun maddesinde düzenlenmiştir?  
  → İşçi özlük dosyası 4857 sayılı İş Kanunu'nun 75. maddesinde düzenlenmiştir [1].
- **g078** (paraphrase) Şirket ya da kurum tarafındaki hata yüzünden vatandaştan para alındıysa bu para sonradan geri veriliyor mu?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g079** (direct) Korumalı işyerlerinde hangi engelliler çalıştırılmaktadır?  
  → Korumalı işyerlerinde, iş gücü piyasasına kazandırılmaları güç olan zihinsel veya ruhsal engelliler çalıştırılmaktadır [1].
- **g080** (paraphrase) Zihinsel ya da ruhsal engelli bireylerin iş hayatına kazandırılması zor olan özel yerlerdeki maaşlarıyla ilgili düzenleme hangi kanuna eklenmiştir?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g083** (direct) Verileri saklarken ne kadar süre tutmamız gerekiyor?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g086** (paraphrase) İşten atılan kişi, işten çıkarılma gerekçesinin farklı olduğunu iddia ederse bunu kanıtlamak zorunda mı?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g100** (paraphrase) Daha önce devlet memuru ya da sigortalı olarak çalışırken kurula atanan birinin, eski iş yerinden ayrılması hemen para alması anlamına gelir mi?  
  → Kamu kurum ve kuruluşlarında 5510 sayılı Kanunun 4 üncü maddesinin birinci fıkrasının (a) bendi kapsamında sigortalı iken Kurul Başkanı ve üyeliklerine atananların, önceki kurum ve kuruluşları ile ilişiklerinin kesilmesi kendilerine kıdem tazminatı veya iş sonu tazminatı ödenmesini gerektirmez [2]. 
- **g107** (numeric) Başkanlık makamı Kişisel Verileri Koruma Kanunu'nun kaçıncı maddesinde düzenlenmiştir?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g111** (direct) Kişisel veriler kanuna aykırı işlendiği için zarara uğranırsa ne talep edilebilir?  
  → Kişisel verilerin kanuna aykırı olarak işlenmesi sebebiyle zarara uğranılması hâlinde zararın giderilmesi talep edilebilir [1][2].
- **g115** (paraphrase) Şirket el değiştirdiğinde çalışanların eski sözleşmelerindeki hakları yeni patronda aynen geçerli mi?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g124** (paraphrase) Bir kişi kendi bilgilerini zaten herkese açık hale getirdiyse, bu kanundaki bazı kurallar yine de geçerli olur mu?  
  → Kişisel verilerin işlenmesinde kanunda ve diğer kanunlarda öngörülen usul ve esaslara uyulması ile genel ilkelere (hukuka ve dürüstlük kurallarına uygun olma, doğru ve güncel olma, belirli amaçlar için işlenme, sınırlı ve ölçülü olma, gerekli süre kadar muhafaza edilme) uyulması zorunludur [2]. Anca
- **g125** (numeric) Veri sorumlusunun aydınlatma yükümlülüğünü düzenleyen kanun maddesinin numarası nedir?  
  → Veri sorumlusunun aydınlatma yükümlülüğünü düzenleyen kanun maddesinin numarası 10'dur [1].
- **g130** (paraphrase) Yüksek kurulun yöneticileri ve çalışanları emeklilik konusunda kimlerle aynı statüde sayılıyor?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g131** (numeric) Kanun ve KHK hükümleri bağlamında geçen 703 sayılı KHK’nin maddesi hangisidir?  
  → Verilen dokümanlarda 703 sayılı KHK'nin geçtiği maddeler **163 üncü maddesi** olarak belirtilmiştir [1][2][3].
- **g134** (numeric) İşçinin kıdem şartının sağlanması için aranan süre kaç aydır?  
  → Otuz veya daha fazla işçi çalıştıran işyerlerinde belirsiz süreli iş sözleşmesini fesheden işveren için aranan asgari kıdem süresi en az altı aydır [2]. (Yer altı işlerinde çalışan işçilerde kıdem şartı aranmaz [2].)
- **g138** (direct) Kurum yıllık faaliyet raporunu hangi makamlara sunar?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g139** (paraphrase) Hazırlanan yıllık raporun sunulması gereken merciler nerelerdir?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g140** (numeric) Kurumun görevlerini düzenleyen madde numarası nedir?  
  → Kurumun görevlerini düzenleyen madde numarası 20'dir [2].
- **g143** (direct) Veri sorumlusunun hukuki yükümlülüğünü yerine getirmesi hangi durumda söz konusu olur?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g144** (paraphrase) Kişilerin kendi elleriyle kamuoyuna duyurduğu bilgiler hangi şartta işlenebilir?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g146** (direct) Hizmet alımına dayanak teşkil edecek sözleşmelere işe alınacak kişileri belirleme yetkisi kimlere bırakılabilir?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g147** (paraphrase) Personel alımı ve iş akdinin feshedilmesiyle ilgili yetki hangi mercilere devredilebilir?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g149** (direct) Kurumun stratejik plan taslağını kim hazırlıyor?  
  → Kurumun stratejik plan taslağını Başkanlık hazırlar [2].
- **g150** (paraphrase) Çalışanların mesleki gelişim ve öğrenim programlarını kim düzenliyor?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g154** (direct) Haftalık normal çalışma süresi hangi süreye ulaştığında ek mesai yapılmış sayılır?  
  → Genel bakımdan haftalık normal çalışma süresi en çok kırkbeş saattir [2]. Haftalık çalışma süresinin sözleşmelerle kırkbeş saatin altında belirlendiği durumlarda, bu ortalama haftalık çalışma süresini aşan ve kırkbeş saate kadar yapılan çalışmalar fazla sürelerle çalışma sayılır [4].
- **g165** (paraphrase) İşçilerin kıdem ve çalışma sürelerinin nasıl hesaplanacağı hangi kurumların fikri alınarak kararlaştırılır?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g168** (paraphrase) Vatandaşlar haklarının çiğnendiğini iddia ettiğinde kim bu konudaki şikayetleri karara bağlıyor?  
  → Kişisel verilerle ilgili haklarının ihlal edildiğini ileri sürenlerin şikâyetlerini Kurul karara bağlar [3].
- **g169** (numeric) Kurulun görev ve yetkilerini düzenleyen madde numarası kaçtır?  
  → Kurulun görev ve yetkilerini düzenleyen madde numarası 22'dir [2].
- **g170** (direct) İcra takiplerinde düşme kararı verilirken harç alınıyor mu?  
  → İcra takiplerinde düşme kararı verilirken harç alınmaz [1][2].
