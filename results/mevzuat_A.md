# Evaluation results

- Questions: 159 (direct: 74, paraphrase: 45, numeric: 22, unanswerable: 18)
- Documents: 4857_is_kanunu.pdf, 6698_kvkk.pdf
- Chunks: 356 (size 800, overlap 150)
- Embedder: local:intfloat/multilingual-e5-small
- Prompt version: 1 · query rewriting: off
- Values are means with 95% bootstrap confidence intervals.

## Retrieval (top-4)

| Mode | Hit@k | MRR | Missed |
|---|---|---|---|
| bm25 | 0.77 [0.69–0.83] | 0.66 [0.58–0.73] | g002, g005, g010, g011, g013, g017, g020, g035, g038, g041, g050, g058, g059, g068, g071 … (+18) |
| dense | 0.79 [0.73–0.86] | 0.65 [0.58–0.72] | g003, g008, g013, g020, g029, g038, g047, g050, g059, g061, g063, g066, g068, g074, g078 … (+14) |
| hybrid | 0.86 [0.79–0.91] | 0.72 [0.66–0.79] | g005, g011, g013, g020, g038, g050, g078, g083, g086, g115, g124, g130, g134, g138, g139 … (+5) |

### Hit@k by question type

| Mode | direct | paraphrase | numeric |
|---|---|---|---|
| bm25 | 0.92 [0.85–0.97] | 0.42 [0.29–0.58] | 0.95 [0.86–1.00] |
| dense | 0.88 [0.80–0.95] | 0.60 [0.44–0.76] | 0.91 [0.77–1.00] |
| hybrid | 0.93 [0.86–0.99] | 0.69 [0.56–0.82] | 0.95 [0.86–1.00] |

## Answers (gemini:gemini-3.5-flash-lite, retrieval: hybrid)

| Metric | Value |
|---|---|
| Answer accuracy, strict keywords (answerable) | 0.79 [0.72–0.85] |
| Answer accuracy, LLM judge `gemini:gemini-3.5-flash-lite` (answerable) | 0.87 [0.81–0.92] |
| Citation accuracy (answerable) | 0.84 [0.78–0.90] |
| Correct refusals (unanswerable) | 1.00 [1.00–1.00] |
| False refusals | 19 / 141 |
| Mean latency | 1.4 s |

### Accuracy by question type

| Type | Strict | LLM judge | n |
|---|---|---|---|
| direct | 0.82 [0.73–0.91] | 0.92 [0.85–0.97] | 74 |
| paraphrase | 0.64 [0.51–0.78] | 0.71 [0.58–0.84] | 45 |
| numeric | 0.95 [0.86–1.00] | 1.00 [1.00–1.00] | 22 |
| unanswerable | 1.00 [1.00–1.00] | 1.00 [1.00–1.00] | 18 |

### Failures

- **g005** (paraphrase) Hangi durumda bilgilerimiz dış ülkelere gönderilirken resmi kurumların fikri alınıp kuruldan onay alınması gerekiyor?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g011** (paraphrase) Kurumdaki çalışanların görev süresi normal şartlarda en fazla kaç yıldır?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g013** (direct) İş müfettişlerinin denetim ve teftiş görevi hangi amaçla yapılmaktadır?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g020** (direct) Bu geçici madde hangi iş sözleşmelerinden doğan haklar için geçerlidir?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g038** (paraphrase) Bu kurulun toplanma ve çalışma usulleri neye göre belirlenir?  
  → Kurulun çalışma usul ve esasları ile kararların yazımı ve diğer hususlar yönetmelikle düzenlenir [2].
- **g050** (paraphrase) Grup adına yapılan bu anlaşmanın geçerli olması için hangi şekil şartı zorunludur?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g064** (direct) Cumhurbaşkanı tarafından seçilen bir üyenin görevinin bitmesine ne kadar süre kala yeni üye seçimi yapılır?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g078** (paraphrase) Şirket ya da kurum tarafındaki hata yüzünden vatandaştan para alındıysa bu para sonradan geri veriliyor mu?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g083** (direct) Verileri saklarken ne kadar süre tutmamız gerekiyor?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g086** (paraphrase) İşten atılan kişi, işten çıkarılma gerekçesinin farklı olduğunu iddia ederse bunu kanıtlamak zorunda mı?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g115** (paraphrase) Şirket el değiştirdiğinde çalışanların eski sözleşmelerindeki hakları yeni patronda aynen geçerli mi?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g124** (paraphrase) Bir kişi kendi bilgilerini zaten herkese açık hale getirdiyse, bu kanundaki bazı kurallar yine de geçerli olur mu?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g130** (paraphrase) Yüksek kurulun yöneticileri ve çalışanları emeklilik konusunda kimlerle aynı statüde sayılıyor?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g134** (numeric) İşçinin kıdem şartının sağlanması için aranan süre kaç aydır?  
  → İşçinin kıdem şartının sağlanması için aranan süre en az altı aydır [2].
- **g138** (direct) Kurum yıllık faaliyet raporunu hangi makamlara sunar?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g139** (paraphrase) Hazırlanan yıllık raporun sunulması gereken merciler nerelerdir?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g144** (paraphrase) Kişilerin kendi elleriyle kamuoyuna duyurduğu bilgiler hangi şartta işlenebilir?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g146** (direct) Hizmet alımına dayanak teşkil edecek sözleşmelere işe alınacak kişileri belirleme yetkisi kimlere bırakılabilir?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g147** (paraphrase) Personel alımı ve iş akdinin feshedilmesiyle ilgili yetki hangi mercilere devredilebilir?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g150** (paraphrase) Çalışanların mesleki gelişim ve öğrenim programlarını kim düzenliyor?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
- **g154** (direct) Haftalık normal çalışma süresi hangi süreye ulaştığında ek mesai yapılmış sayılır?  
  → Genel bakımdan haftalık normal çalışma süresi en çok kırkbeş saattir [2]. Haftalık çalışma süresinin sözleşmelerle kırkbeş saatin altında belirlendiği durumlarda, ortalama haftalık çalışma süresini aşan ve kırkbeş saate kadar yapılan çalışmalar fazla sürelerle çalışmalardır [4].
- **g165** (paraphrase) İşçilerin kıdem ve çalışma sürelerinin nasıl hesaplanacağı hangi kurumların fikri alınarak kararlaştırılır?  
  → Bu sorunun cevabı verilen dokümanlarda yer almıyor.
