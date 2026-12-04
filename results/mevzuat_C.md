# Evaluation results

- Questions: 159 (direct: 74, paraphrase: 45, numeric: 22, unanswerable: 18)
- Documents: 4857_is_kanunu.pdf, 6698_kvkk.pdf
- Chunks: 356 (size 800, overlap 150)
- Embedder: local:intfloat/multilingual-e5-small
- Prompt version: 2 · query rewriting: on
- Values are means with 95% bootstrap confidence intervals.

## Retrieval (top-4)

| Mode | Hit@k | MRR | Missed |
|---|---|---|---|
| bm25 | 0.85 [0.79–0.91] | 0.74 [0.68–0.80] | g003, g011, g013, g017, g020, g030, g034, g035, g038, g041, g050, g071, g078, g082, g108 … (+6) |
| dense | 0.82 [0.75–0.88] | 0.68 [0.62–0.74] | g003, g008, g020, g028, g029, g030, g032, g036, g038, g050, g061, g063, g066, g078, g082 … (+11) |
| hybrid | 0.87 [0.81–0.91] | 0.75 [0.69–0.81] | g003, g013, g020, g028, g029, g030, g038, g041, g050, g078, g082, g083, g126, g134, g138 … (+4) |

### Hit@k by question type

| Mode | direct | paraphrase | numeric |
|---|---|---|---|
| bm25 | 0.91 [0.84–0.96] | 0.71 [0.58–0.84] | 0.95 [0.86–1.00] |
| dense | 0.84 [0.76–0.92] | 0.71 [0.58–0.84] | 0.95 [0.86–1.00] |
| hybrid | 0.86 [0.78–0.93] | 0.82 [0.71–0.93] | 0.95 [0.86–1.00] |

## Answers (gemini:gemini-3.5-flash-lite, retrieval: hybrid)

| Metric | Value |
|---|---|
| Answer accuracy, strict keywords (answerable) | 0.77 [0.70–0.84] |
| Answer accuracy, LLM judge `gemini:gemini-3.5-flash-lite` (answerable) | 0.88 [0.82–0.93] |
| Citation accuracy (answerable) | 0.87 [0.81–0.91] |
| Correct refusals (unanswerable) | 0.94 [0.83–1.00] |
| False refusals | 11 / 141 |
| Mean latency | 3.9 s |

### Accuracy by question type

| Type | Strict | LLM judge | n |
|---|---|---|---|
| direct | 0.74 [0.65–0.84] | 0.86 [0.78–0.93] | 74 |
| paraphrase | 0.71 [0.58–0.84] | 0.87 [0.76–0.96] | 45 |
| numeric | 0.95 [0.86–1.00] | 0.95 [0.86–1.00] | 22 |
| unanswerable | 0.94 [0.83–1.00] | 0.94 [0.83–1.00] | 18 |

### Failures

- **g003** (direct) İşveren işçiyi suç işlemeye özendirirse bu durum fesih sebebi olur mu?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g013** (direct) İş müfettişlerinin denetim ve teftiş görevi hangi amaçla yapılmaktadır?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g020** (direct) Bu geçici madde hangi iş sözleşmelerinden doğan haklar için geçerlidir?  
  → Geçici madde, mülga 3008 sayılı İş Kanununun 13 üncü maddesi hükümleri haklarında uygulanmayanlar için, bu Kanunun geçici 6 ncı maddesinde sözü edilen kıdem tazminatı hakkı için geçerlidir [1].
- **g028** (direct) Kurul hangi durumlarda veri işlenmesinin durdurulmasına karar verebilir?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g029** (paraphrase) Hangi şartlar olşursa verilerin dış ülkelere gönderilmesi durdurulabilir?  
  → Kurul, ihtiyaç duyması halinde ilgili kurum ve kuruluşların görüşünü alarak verdiği yeterlilik kararını en geç dört yılda bir değerlendirir; bu değerlendirme sonucunda veya gerekli gördüğü diğer hallerde yeterlilik kararını ileriye etkili olmak üzere değiştirebilir, askıya alabilir veya kaldırabilir
- **g030** (direct) Kurul, veri aktarımının durdurulması kararını hangi hallerde alabilir?  
  → Kurul, yeterlilik kararının değerlendirilmesi sonucunda veya gerekli gördüğü diğer hallerde, yeterlilik kararını ileriye etkili olmak üzere değiştirebilir, askıya alabilir veya kaldırabilir [1][3].
- **g038** (paraphrase) Bu kurulun toplanma ve çalışma usulleri neye göre belirlenir?  
  → Kurulun çalışma usul ve esasları ile kararların yazımı ve diğer hususlar yönetmelikle düzenlenir [2].
- **g041** (paraphrase) Hassas nitelikteki bilgilerin işlenebilmesi için Kurul'un koyduğu kurallara göre neyin sağlanması gerekiyor?  
  → Özel nitelikli kişisel verilerin işlenebilmesi için Kurul'un aranan yeterli önlemleri belirlemesi gerekiyor [1][4].
- **g050** (paraphrase) Grup adına yapılan bu anlaşmanın geçerli olması için hangi şekil şartı zorunludur?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g078** (paraphrase) Şirket ya da kurum tarafındaki hata yüzünden vatandaştan para alındıysa bu para sonradan geri veriliyor mu?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g082** (direct) Kişisel veriler hangi usul ve esaslara uygun olarak işlenebilir?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g083** (direct) Verileri saklarken ne kadar süre tutmamız gerekiyor?  
  → Kişisel verilerin işlendikleri amaç için gerekli olan azami sürenin Veri Sorumluları Siciline kaydedilmesi gerekir [2]. Soruyla ilgili bu bilgilerin dışındaki detaylar (saklama süresinin tam olarak ne kadar olduğu) verilen dokümanlarda yer almamaktadır.
- **g126** (direct) Hangi kanun maddeleri bu işyerlerinde çalışan işçiler hakkında uygulanır?  
  → İşyerleri, işverenler, işveren vekilleri ve işçiler, 3 üncü maddedeki bildirim gününe bakılmaksızın 4857 sayılı İş Kanunu hükümleri ile bağlı olurlar [1]. 4 üncü maddedeki istisnalar hariç olmak üzere, bu Kanun bütün işyerlerine, bu işyerlerinin işverenleri ile işveren vekillerine ve işçilerine faal
- **g134** (numeric) İşçinin kıdem şartının sağlanması için aranan süre kaç aydır?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g138** (direct) Kurum yıllık faaliyet raporunu hangi makamlara sunar?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g139** (paraphrase) Hazırlanan yıllık raporun sunulması gereken merciler nerelerdir?  
  → Kurumun yıllık faaliyetleri hakkında veya ihtiyaç duyulan konularda hazırlanan rapor taslakları Başkanlık tarafından Kurula sunulur [3]. Kurul tarafından onaylanan raporlar ise yayımlanır [1].
- **g147** (paraphrase) Personel alımı ve iş akdinin feshedilmesiyle ilgili yetki hangi mercilere devredilebilir?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g159** (direct) İş sözleşmesi ne kadar süreden önce biterse bilgiler en geç o tarihte yazılı verilmelidir?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g165** (paraphrase) İşçilerin kıdem ve çalışma sürelerinin nasıl hesaplanacağı hangi kurumların fikri alınarak kararlaştırılır?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g187** (unanswerable) 657 sayılı Devlet Memurları Kanunu'na tabi personel disiplin soruşturması nasıl yürütülür?  
  → Kurul üyeleri hakkında yapılacak disiplin soruşturması ve kovuşturmasında 657 sayılı Kanun hükümleri uygulanır [1].
