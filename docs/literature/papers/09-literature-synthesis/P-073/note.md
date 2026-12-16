# P-073 — Automated Metrics for Medical Multi-Document Summarization Disagree with Human Evaluations

[Wang et al. (2023)](https://aclanthology.org/2023.acl-long.549/) · Published ACL Anthology proceedings · DOI 10.18653/v1/2023.acl-long.549

Yerel PDF `Wang-2023-2023.acl-long.549.pdf` · CC BY 4.0 https://aclanthology.org/faq/copyright/

## Plan 006 · DR9 · D-014

**Kaynak bulgusu.** ACL, s.6 Tablo 4. Tıbbi MDS’de otomatik metriklerle insan boyutlarının çoğu zayıf ilişkili. PIO-overlap için bir boyutta 0,358 istisnası var.

**Proje çıkarımı.** Gold sentezsiz B0’da doğrudan kaynak kontrolü yap. Bu katsayıları Parkinson’a taşıma.

**Sınanacak hipotez.** Yüksek sözcük örtüşmesi desteklenmeyen genellemeyi gizleyebilir.

## 007 · 16 Aralık 2026 · Sınırlı pasaj doğrulaması

MSLR-Cochrane 470 test derlemesi, altı sistemde 100’er değerlendirme, 600 özet. Farklı BART/PRIMERA vb. yapılandırmaları, değişken girdi. §3 ve PDF s.6 Tablo 4. PIO insan boyutuyla ROUGE −0,010, BERTScore 0,022, PIO-overlap 0,358 korelasyon.

Uygulama sınırı ve karşılaştırma sınıfı [matrisin P-073 satırında](../../../../reporting/LITERATURE_COMPARISON_MATRIX.md). Bu not yalnız yukarıdaki pasajı doğrular. Diğer açık incelemeler korunur.
