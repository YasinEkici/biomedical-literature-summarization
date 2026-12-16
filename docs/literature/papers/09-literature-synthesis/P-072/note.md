# P-072 — Do Multi-Document Summarization Models Synthesize?

[DeYoung et al. (2024)](https://aclanthology.org/2024.tacl-1.58/) · TACL 12, 1043–1062, published · DOI 10.1162/tacl_a_00687

Yerel PDF `DeYoung-2024-2024.tacl-1.58.pdf` · CC BY 4.0 https://aclanthology.org/faq/copyright/

## Plan 006 · DR9 · D-014

**Kaynak bulgusu.** TACL, özet ve Tablo 6. Film yorumları ve sistematik derlemelerde sıra değişimine aşırı, bileşim değişimine yetersiz duyarlılık gözleniyor. Alt örnekleme sonuçları model ve göreve bağlı.

**Proje çıkarımı.** Sırayı değiştirirken kaynakları sabit tut. Bileşim için ayrı ve gerekçeli bir karşı örnek kontrolü yap.

**Sınanacak hipotez.** Azınlık bulgusu son sırada kaybolabilir.

## 007 · 16 Aralık 2026 · Sınırlı pasaj doğrulaması

Sistematik derleme 1.675/360/397, testte ortalama 6,7 girdi, birleşik 2.544→111 token. Sıra/bileşim müdahaleleri, çeşitli modeller. TACL Tablo 2 ve 6, PDF s.4,9. Alt örnekli sınıflandırmada Flan-T5-base F1 0,482 ve accuracy 0,680. Sıraya ve bileşime duyarlılık ayrışır.

Uygulama sınırı ve karşılaştırma sınıfı [matrisin P-072 satırında](../../../../reporting/LITERATURE_COMPARISON_MATRIX.md). Bu not yalnız yukarıdaki pasajı doğrular. Diğer açık incelemeler korunur.
