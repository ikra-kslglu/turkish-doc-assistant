# Evaluation results

- Questions: 159 (direct: 74, paraphrase: 45, numeric: 22, unanswerable: 18)
- Documents: 4857_is_kanunu.pdf, 6698_kvkk.pdf
- Chunks: 356 (size 800, overlap 150)
- Embedder: local:intfloat/multilingual-e5-small
- Prompt version: 2 · query rewriting: on (original query weight ×2)
- Values are means with 95% bootstrap confidence intervals.

## Retrieval (top-4)

| Mode | Hit@k | MRR | Missed |
|---|---|---|---|
| bm25 | 0.84 [0.78–0.91] | 0.74 [0.67–0.80] | g005, g011, g013, g020, g030, g035, g038, g041, g050, g071, g078, g095, g108, g124, g130 … (+7) |
| dense | 0.80 [0.74–0.87] | 0.66 [0.59–0.72] | g003, g008, g020, g028, g029, g030, g032, g036, g038, g050, g061, g063, g066, g068, g078 … (+13) |
| hybrid | 0.85 [0.79–0.91] | 0.73 [0.67–0.79] | g003, g013, g020, g028, g030, g038, g041, g050, g078, g082, g083, g115, g124, g126, g134 … (+6) |

### Hit@k by question type

| Mode | direct | paraphrase | numeric |
|---|---|---|---|
| bm25 | 0.95 [0.89–0.99] | 0.62 [0.49–0.76] | 0.95 [0.86–1.00] |
| dense | 0.84 [0.76–0.92] | 0.67 [0.53–0.80] | 0.95 [0.86–1.00] |
| hybrid | 0.86 [0.78–0.93] | 0.78 [0.64–0.89] | 0.95 [0.86–1.00] |

## Answers (gemini:gemini-3.5-flash-lite, retrieval: hybrid)

| Metric | Value |
|---|---|
| Answer accuracy, strict keywords (answerable) | 0.76 [0.69–0.83] |
| Answer accuracy, LLM judge `gemini:gemini-3.5-flash-lite` (answerable) | 0.89 [0.83–0.94] |
| Citation accuracy (answerable) | 0.85 [0.79–0.91] |
| Correct refusals (unanswerable) | 0.94 [0.83–1.00] |
| False refusals | 12 / 141 |
| Mean latency | 2.5 s |

### Accuracy by question type

| Type | Strict | LLM judge | n |
|---|---|---|---|
| direct | 0.73 [0.62–0.82] | 0.89 [0.81–0.96] | 74 |
| paraphrase | 0.71 [0.58–0.84] | 0.84 [0.73–0.96] | 45 |
| numeric | 0.95 [0.86–1.00] | 0.95 [0.86–1.00] | 22 |
| unanswerable | 0.94 [0.83–1.00] | 0.94 [0.83–1.00] | 18 |

### Failures

- **g003** (direct) İşveren işçiyi suç işlemeye özendirirse bu durum fesih sebebi olur mu?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g013** (direct) İş müfettişlerinin denetim ve teftiş görevi hangi amaçla yapılmaktadır?  
  → Devlet, çalışma hayatı ile ilgili mevzuatın uygulanmasını izlemek, denetlemek ve teftiş etmek amacıyla bu görevi yerine getirir [2].
- **g020** (direct) Bu geçici madde hangi iş sözleşmelerinden doğan haklar için geçerlidir?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g028** (direct) Kurul hangi durumlarda veri işlenmesinin durdurulmasına karar verebilir?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g030** (direct) Kurul, veri aktarımının durdurulması kararını hangi hallerde alabilir?  
  → Kurul, değerlendirme sonucunda veya gerekli gördüğü diğer hallerde yeterlilik kararını değiştirebilir, askıya alabilir veya kaldırabilir [1][3].
- **g038** (paraphrase) Bu kurulun toplanma ve çalışma usulleri neye göre belirlenir?  
  → Kurulun çalışma usul ve esasları ile kararların yazımı ve diğer hususlar yönetmelikle düzenlenir [2].
- **g041** (paraphrase) Hassas nitelikteki bilgilerin işlenebilmesi için Kurul'un koyduğu kurallara göre neyin sağlanması gerekiyor?  
  → Hassas (özel nitelikli) kişisel verilerin işlenebilmesi için Kurul'un, aranan yeterli önlemleri belirlemesi gerekmektedir [1][4].
- **g050** (paraphrase) Grup adına yapılan bu anlaşmanın geçerli olması için hangi şekil şartı zorunludur?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g078** (paraphrase) Şirket ya da kurum tarafındaki hata yüzünden vatandaştan para alındıysa bu para sonradan geri veriliyor mu?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g082** (direct) Kişisel veriler hangi usul ve esaslara uygun olarak işlenebilir?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g083** (direct) Verileri saklarken ne kadar süre tutmamız gerekiyor?  
  → Kişisel verilerin işlendikleri amaç için gerekli olan azami süre Veri Sorumluları Siciline kaydedilir [2].
- **g115** (paraphrase) Şirket el değiştirdiğinde çalışanların eski sözleşmelerindeki hakları yeni patronda aynen geçerli mi?  
  → Şirket (işyeri) devri durumunda, devreden veya devralan işveren iş sözleşmesini sırf işyerinin veya bir bölümünün devrinden dolayı feshedemez ve bu devir işçi yönünden fesih için haklı sebep oluşturmaz [1]. Ancak, devreden veya devralan işverenin ekonomik, teknolojik sebeplerin yahut iş organizasyon
- **g124** (paraphrase) Bir kişi kendi bilgilerini zaten herkese açık hale getirdiyse, bu kanundaki bazı kurallar yine de geçerli olur mu?  
  → Kişisel verilerin ilgili kişinin kendisi tarafından alenileştirilmiş olması (herkese açık hale getirilmesi), verilerin açık rıza olmaksızın işlenebilmesi şartlarından biridir [1]. Ancak genel ilkeler kapsamında, kişisel verilerin kanunlarda öngörülen usul ve esaslara uygun olarak, hukuka ve dürüstlü
- **g126** (direct) Hangi kanun maddeleri bu işyerlerinde çalışan işçiler hakkında uygulanır?  
  → Bu Kanunun kapsamına giren işyerleri ve bu işyerlerinde çalışan işçiler, 4 üncü maddedeki istisnalar dışında kalan bütün işyerleri için 3 üncü maddedeki bildirim gününe bakılmaksızın bu Kanun hükümleri ile bağlı olurlar [1].
- **g134** (numeric) İşçinin kıdem şartının sağlanması için aranan süre kaç aydır?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g138** (direct) Kurum yıllık faaliyet raporunu hangi makamlara sunar?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g139** (paraphrase) Hazırlanan yıllık raporun sunulması gereken merciler nerelerdir?  
  → Kurumun yıllık faaliyetleri hakkında veya ihtiyaç duyulan konularda hazırlanan rapor taslakları Başkanlık tarafından Kurula sunulur [3]. Kurul ise bu rapor taslaklarını onaylar ve yayımlar [1].
- **g147** (paraphrase) Personel alımı ve iş akdinin feshedilmesiyle ilgili yetki hangi mercilere devredilebilir?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g150** (paraphrase) Çalışanların mesleki gelişim ve öğrenim programlarını kim düzenliyor?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g159** (direct) İş sözleşmesi ne kadar süreden önce biterse bilgiler en geç o tarihte yazılı verilmelidir?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g165** (paraphrase) İşçilerin kıdem ve çalışma sürelerinin nasıl hesaplanacağı hangi kurumların fikri alınarak kararlaştırılır?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g187** (unanswerable) 657 sayılı Devlet Memurları Kanunu'na tabi personel disiplin soruşturması nasıl yürütülür?  
  → Kurul üyeleri hakkında yapılacak disiplin soruşturması ve kovuşturmasında 657 sayılı Kanun hükümleri uygulanır [1].
