# P-062 — Uzunluk duyarlılığı · P2

[Guo & Vosoughi. 2023. Length Does Matter: Summary Length can Bias Summarization Metrics. EMNLP, 15869–15879.](https://aclanthology.org/2023.emnlp-main.984/) DOI 10.18653/v1/2023.emnlp-main.984. [Yerel yayın PDF’i](Guo-2023-Length-Does-Matter.pdf), ACL CC BY 4.0. SHA-256 ve erişim bilgisi [registry](../../../registry.yaml) içinde.

## Doğrulanan bölüm · 12 Aralık 2026

Tablo 1 (PDF 4), CNN/DM, WikiHow ve Web-tldr. Bayes ağı tahminlerinde karıştırılmamış örneklerde üretilen özet uzunluğunun artmasıyla ROUGE-1 farkı üç veri kümesinde de pozitif. Etki metrik ve veri kümesine bağlı.

## Plan 004 S4 · C-005

Uzunluğu, P/R ve kesilmeyi skorlarla birlikte raporluyoruz. Pilot korelasyonu nedensel etki tahmini değildir. Makalenin düzeltmesini bu küçük örnekleme taşımadık. Diğer bulgular doğrulanmadı.

## 007 · 16 Aralık 2026 · Sınırlı pasaj doğrulaması

CNN/DM (11.487 test), WikiHow (6.000 test), Web-tldr × BART, Longformer, T5. Değişken kaynak ve referans uzunluğu denetimi, Bayes ağı. PDF s.2–4 Şekil 3 ve Tablo 1. Çıktı uzunluk yüzdeliği 10 puan yükselince karıştırılmamış CNN/DM için kestirilen R-L farkı +0,39 (0–100).

Uygulama sınırı ve karşılaştırma sınıfı [matrisin P-062 satırında](../../../../reporting/LITERATURE_COMPARISON_MATRIX.md). Bu not yalnız yukarıdaki pasajı doğrular. Diğer açık incelemeler korunur.
