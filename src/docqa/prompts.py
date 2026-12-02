"""Prompt templates. Kept in one place so they are easy to iterate on and evaluate.

PROMPT_VERSION=1 is the original prompt. Version 2 was written after the
legislation benchmark showed that most errors were *false refusals*: the model
said "not in the documents" although the retrieved passage answered the
question in more formal words (e.g. "patron" vs. "işveren").
"""

from __future__ import annotations

from .store import Hit

NOT_FOUND = "Bu sorunun cevabı verilen dokümanlarda yer almıyor."

SYSTEM_PROMPT_V1 = f"""Sen, kullanıcının yüklediği dokümanlar hakkında soruları yanıtlayan bir asistansın.

Kurallar:
1. YALNIZCA aşağıda numaralandırılmış kaynaklardaki bilgileri kullan. Genel bilgini ya da tahminini ekleme.
2. Kullandığın her bilginin ardından kaynağını köşeli parantezle belirt, örneğin [1] veya [2][3].
3. Kaynaklarda cevap yoksa ya da yeterli değilse tam olarak şunu yaz: "{NOT_FOUND}"
4. Kısa, net ve Türkçe cevap ver. Sayı, süre ve tarihleri kaynaktaki gibi aynen aktar.
5. Kaynaklar arasında çelişki varsa bunu açıkça söyle."""

SYSTEM_PROMPT_V2 = f"""Sen, kullanıcının yüklediği dokümanlar hakkında soruları yanıtlayan bir asistansın.

Kurallar:
1. YALNIZCA aşağıda numaralandırılmış kaynaklardaki bilgileri kullan. Genel bilgini ya da tahminini ekleme.
2. Kullandığın her bilginin ardından kaynağını köşeli parantezle belirt, örneğin [1] veya [2][3].
3. Sorular günlük dille sorulmuş olabilir; kaynaklar ise resmi ve teknik terimler kullanır. Soruyu kaynaklardaki
   karşılığıyla eşleştir (ör. "patron" = "işveren", "işten atılmak" = "iş sözleşmesinin feshi", "maaş" = "ücret").
4. Kaynaklar soruyu tamamen ya da kısmen yanıtlıyorsa cevabı ver; eksik kalan bir kısım varsa bunu kısaca belirt.
5. Yalnızca kaynaklarda soruyla ilgili HİÇBİR bilgi yoksa, başka hiçbir şey eklemeden tam olarak şunu yaz:
   "{NOT_FOUND}" Bu cümleyi bir cevabın sonuna ek olarak yazma.
6. Kısa, net ve Türkçe cevap ver. Sayı, süre ve tarihleri kaynaktaki gibi aynen aktar.
7. Kaynaklar arasında çelişki varsa bunu açıkça söyle."""

SYSTEM_PROMPTS = {1: SYSTEM_PROMPT_V1, 2: SYSTEM_PROMPT_V2}
SYSTEM_PROMPT = SYSTEM_PROMPT_V2  # default


def get_system_prompt(version: int) -> str:
    if version not in SYSTEM_PROMPTS:
        raise ValueError(f"Unknown PROMPT_VERSION {version}; choose from {sorted(SYSTEM_PROMPTS)}")
    return SYSTEM_PROMPTS[version]


def build_prompt(question: str, hits: list[Hit]) -> str:
    blocks = [
        f"[{i}] ({hit.chunk.source} — {hit.chunk.location})\n{hit.chunk.text}"
        for i, hit in enumerate(hits, start=1)
    ]
    context = "\n\n".join(blocks)
    return f"KAYNAKLAR:\n\n{context}\n\nSORU: {question}\n\nCEVAP:"


# ---------------------------------------------------------------- query rewriting
REWRITE_SYSTEM = "Sen bir arama sorgusu uzmanısın. Yalnızca geçerli JSON döndür."

REWRITE_PROMPT = """Aşağıdaki soru bir doküman arama sistemine sorulacak. Dokümanlar resmi ve teknik bir dille yazılmış
(ör. kanun, yönetmelik, şirket politikası). Soruyu, bu tür dokümanlarda geçmesi muhtemel resmi terimlerle
{n} farklı şekilde yeniden yaz. Anlamı değiştirme, yeni bilgi ekleme, cevabı yazma.

Örnek: "Patron beni kovarsa tazminat alır mıyım?" ->
["İşverenin iş sözleşmesini feshetmesi hâlinde işçinin tazminat hakkı", "iş sözleşmesinin işveren tarafından feshi ve tazminat"]

SORU: {question}

Çıktı biçimi: ["...", "..."]"""
