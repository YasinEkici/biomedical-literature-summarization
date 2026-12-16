# P-065 — Whitehouse et al. (2024). Low-Rank Adaptation for Multilingual Summarization: An Empirical Study. Findings NAACL

[Kaynak](https://aclanthology.org/2024.findings-naacl.77/) · ACL Anthology proceedings · Yerel arşiv `Whitehouse-2024-LoRA.pdf`

## DR8 / Plan 005 · 2026-12-12

**Kaynak bulgusu.** Şekil 1 ve s.1206, PaLM 2-XXS, XLSum ve XWikis. Dil başına 16/64/256 örnekte üç örnekleme seed’i kullanılıyor. Düşük veride LoRA lehine ROUGE-L eğilimi, 256’dan 1024’e çıkıldığında Full FT kazanımı bildiriliyor.

**Proje çıkarımı.** Dil başı örnek sayısı toplam eğitim büyüklüğümüzle eşlenemez. Decoder-only sonuçları FLAN için sıralama sağlamaz.

**Hipotez.** Az parametre güncellemek fold içi aşırı uyumu azaltabilir.

D-014 kapsamında yalnız bu kısım incelendi. Erişim ve izin kapsamı registry kaydındadır.

## 007 · 16 Aralık 2026 · Sınırlı pasaj doğrulaması

XLSum 44 dil 1,12M/114K/114K, 2048→128 token. XWikis 5 dil 1,43M/40K/35K, 2048→256. PaLM 2-XXS, yüksek veri rejimi, farklı ranklar. PDF s.3–4 Tablo 1–2. SentencePiece R-L, tam/r16 sırasıyla 31,11/29,77 ve 34,08/33,80. XLSum NLI 42,93/48,48.

Uygulama sınırı ve karşılaştırma sınıfı [matrisin P-065 satırında](../../../../reporting/LITERATURE_COMPARISON_MATRIX.md). Bu not yalnız yukarıdaki pasajı doğrular. Diğer açık incelemeler korunur.
