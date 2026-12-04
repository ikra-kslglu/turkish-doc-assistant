# Evaluation results

- Questions: 159 (direct: 74, paraphrase: 45, numeric: 22, unanswerable: 18)
- Documents: 4857_is_kanunu.pdf, 6698_kvkk.pdf
- Chunks: 356 (size 800, overlap 150)
- Embedder: local:intfloat/multilingual-e5-small
- Prompt version: 2 · query rewriting: on (adaptive: only below 0.6 stem coverage)
- Values are means with 95% bootstrap confidence intervals.

## Retrieval (top-4)

| Mode | Hit@k | MRR | Missed |
|---|---|---|---|
| bm25 | 0.86 [0.79–0.91] | 0.73 [0.67–0.79] | g003, g010, g011, g013, g017, g020, g035, g038, g041, g050, g058, g071, g078, g108, g124 … (+5) |
| dense | 0.82 [0.76–0.89] | 0.69 [0.63–0.75] | g003, g008, g013, g020, g029, g032, g036, g038, g050, g061, g063, g066, g078, g082, g083 … (+10) |
| hybrid | 0.89 [0.84–0.94] | 0.77 [0.71–0.82] | g003, g013, g020, g029, g038, g041, g050, g078, g083, g134, g138, g139, g147, g150, g165 |

### Hit@k by question type

| Mode | direct | paraphrase | numeric |
|---|---|---|---|
| bm25 | 0.92 [0.85–0.97] | 0.71 [0.58–0.84] | 0.95 [0.86–1.00] |
| dense | 0.85 [0.77–0.93] | 0.71 [0.58–0.84] | 0.95 [0.86–1.00] |
| hybrid | 0.93 [0.86–0.99] | 0.80 [0.69–0.91] | 0.95 [0.86–1.00] |

## Answers (gemini:gemini-3.5-flash-lite, retrieval: hybrid)

| Metric | Value |
|---|---|
| Answer accuracy, strict keywords (answerable) | 0.82 [0.75–0.88] |
| Answer accuracy, LLM judge `gemini:gemini-3.5-flash-lite` (answerable) | 0.91 [0.87–0.96] |
| Citation accuracy (answerable) | 0.89 [0.84–0.94] |
| Correct refusals (unanswerable) | 0.94 [0.83–1.00] |
| False refusals | 9 / 141 |
| Mean latency | 3.3 s |

### Accuracy by question type

| Type | Strict | LLM judge | n |
|---|---|---|---|
| direct | 0.84 [0.76–0.92] | 0.95 [0.89–0.99] | 74 |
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
- **g029** (paraphrase) Hangi şartlar olşursa verilerin dış ülkelere gönderilmesi durdurulabilir?  
  → Kurul, yeterlilik kararının değerlendirilmesi sonucunda veya gerekli gördüğü diğer hallerde, yeterlilik kararını ileriye etkili olmak üzere değiştirebilir, askıya alabilir veya kaldırabilir [1][4].
- **g031** (direct) Hangi sektördeki işler bankacılık ve finans sektörüyle birlikte sigortacılık, komisyonculuk gibi alanları kapsar?  
  → Sanayi, ticaret, tarım ve orman işleri kapsamında yer alır [1].
- **g038** (paraphrase) Bu kurulun toplanma ve çalışma usulleri neye göre belirlenir?  
  → Kurulun çalışma usul ve esasları ile kararların yazımı ve diğer hususlar yönetmelikle düzenlenir [2]. Kurulun toplantı günlerini ve gündemini ise Başkan belirler [1].
- **g041** (paraphrase) Hassas nitelikteki bilgilerin işlenebilmesi için Kurul'un koyduğu kurallara göre neyin sağlanması gerekiyor?  
  → Hassas (özel nitelikli) kişisel verilerin işlenebilmesi için Kurul'un aranan yeterli önlemleri belirlemesi gerekmektedir [1][4].
- **g050** (paraphrase) Grup adına yapılan bu anlaşmanın geçerli olması için hangi şekil şartı zorunludur?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g078** (paraphrase) Şirket ya da kurum tarafındaki hata yüzünden vatandaştan para alındıysa bu para sonradan geri veriliyor mu?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g083** (direct) Verileri saklarken ne kadar süre tutmamız gerekiyor?  
  → Veri sorumluları, kişisel verilerin işlendikleri amaç için gerekli olan azami süreyi Veri Sorumluları Siciline kaydetmek zorundadır [1].
- **g134** (numeric) İşçinin kıdem şartının sağlanması için aranan süre kaç aydır?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g138** (direct) Kurum yıllık faaliyet raporunu hangi makamlara sunar?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g139** (paraphrase) Hazırlanan yıllık raporun sunulması gereken merciler nerelerdir?  
  → Kurulun yıllık faaliyetleri hakkında hazırlanan rapor taslakları Kurula sunulur [3].
- **g147** (paraphrase) Personel alımı ve iş akdinin feshedilmesiyle ilgili yetki hangi mercilere devredilebilir?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g150** (paraphrase) Çalışanların mesleki gelişim ve öğrenim programlarını kim düzenliyor?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g165** (paraphrase) İşçilerin kıdem ve çalışma sürelerinin nasıl hesaplanacağı hangi kurumların fikri alınarak kararlaştırılır?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g187** (unanswerable) 657 sayılı Devlet Memurları Kanunu'na tabi personel disiplin soruşturması nasıl yürütülür?  
  → Kurul üyeleri hakkında yapılacak disiplin soruşturması ve kovuşturmasında 657 sayılı Kanun hükümleri uygulanır [1].
