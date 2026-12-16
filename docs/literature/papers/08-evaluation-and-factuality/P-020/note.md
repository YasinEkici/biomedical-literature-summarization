# P-020 — L14 / P1

- **Kimlik:** Zhang, Kishore, Wu, Weinberger & Artzi; 2020; arXiv preprint; comments: ICLR 2020. Tam başlık/kanonik bibliyografya [registry](../../../registry.yaml) içindedir. DOI: 10.48550/arXiv.1904.09675. Kimlik: `arXiv:1904.09675`.
- **Doğrulama:** 9 Aralık 2026; `metadata_verified` — yalnız bibliyografik kimlik. Bilimsel bulgu/sayısal claim doğrulaması yapılmadı.
- **Okunacak sürüm:** arXiv:1904.09675v3; 2020-02-24. İlişkili yayın/sürüm içerikleri eşdeğer kabul edilmez.
- **Metadata kanıtı:** [resmi kayıt 1](https://arxiv.org/abs/1904.09675); [resmi kayıt 2](https://openreview.net/forum?id=SkeHuCVFDr).
- **Erişim/lisans/arşiv — S1 tarihsel ön kontrolü:** O aşamada pending idi; güncel S2 dosyası/hash ve izin sonucu registry ile aşağıdaki kayıttadır. Resmi sayfada PDF bağlantısı olması indirme/yeniden kullanım izni sayılmaz. Paper, kod, model ve veri koşulları S2/S3'te ayrı kontrol edilir.

## Araştırma sorusu ve proje ilişkisi

Embedding benzerliği, IDF/rescaling ve model katmanı/uzunluk ayarlarının kapsamı.

**Projeye aktarım — henüz öneri:** Legacy DR2 / DR6: referans benzerliği, checkpoint, IDF/rescaling ve uzun metin sınırları; tıbbi doğruluk ölçüsü olduğu varsayılmaz.

**Sınırlılık / aktarım sınırı:** BERTScore tıbbi doğruluk metriği değildir; OpenReview tarayıcı doğrulaması nedeniyle yayın tam metni karşılaştırılmadı.

## Claim eşleştirmesi — sonuç doğrulaması bekliyor

| Claim ID | Denetlenecek bulgu / yöntem iddiası | Kaynak konumu adayı | Durum |
|---|---|---|---|
| P-020-C01 | Embedding benzerliği, IDF/rescaling ve model katmanı/uzunluk ayarlarının kapsamı. | Metric tanımı, checkpoint/ayarları ve insan korelasyonu koşulları; bu konum DR/plan işaretidir, birincil tablo henüz kontrol edilmedi. | pending_S3 |

**DR konu/iddia izi:** Aşağıdakiler yerel raporlardaki konu eşleşmesidir; her satırın bu makaleye birebir atıf yaptığı veya iddiayı doğruladığı varsayılmaz. Yöntem/claim bağlamı S3'te birincil kaynağa bağlanacak.

- `docs/literature/current/Chatgpt Deep Research 4.md:24` — Kanıt tablosu
- `docs/literature/current/Chatgpt Deep Research 6.md:10` — Proje için seçilecek değerlendirme paketi
- `docs/literature/current/Claude Deep Research 4.md:32` — 2. Kanıt tablosu (deney düzeyinde)
- `docs/literature/legacy/Chatgpt Deep Research 1.md:188` — Output-length fairness

## Yazım için bilimsel kayıt ve deney koşulları

- **Birincil bulgu ve kanıt:** `not_checked_S3`; sonuç/parafraz, PDF+basılı sayfa/bölüm/tablo/şekil ve gerekirse hesap satırı burada tutulacak. DR sayısı yayımlanan sonuç diye taşınmayacak.
- **Deney koşulları:** `not_checked_S3`; gerçek görev/veri sürümü, split ve bağımsız örnek sayısı, checkpoint, girdi/çıktı token bütçesi, adaptasyon/precision, HPO/early stopping/seed ve metrik ayarları ayrılacak. Kaynak belirtmezse ancak okunduktan sonra `not_reported` denecek.
- **Yazar sınırlılığı / bizim çıkarımımız:** Kaynağın kendi kısıtları ve proje koşullarındaki aktarım sınırı ayrı yazılacak; istatistiksel anlamlılık, örneklem, karşılaştırma kontrolleri ve yeniden üretim durumu korunacak. Pilotla yanıtlanacak soru literatürden zorla kapatılmayacak.

## Resmi uygulama / model / veri bağlantıları

- [ArXiv kod bağlantısının kanonik adresi; metadata kontrolü](https://github.com/Tiiiger/bert_score); içerik/weights indirilmedi, kod çalıştırılmadı.

**Sonraki kontrol:** S2 için izinli sürüm ve arşiv; S3 için yukarıdaki bilimsel bulgu, koşul ve claim konumları. S0/S1 teslimi bu aşamaları başlatmaz.

## S0–S1 kaynak–claim–karar bağı

- **Soru/karar:** RQ-EVAL; D-009, D-012. Claim tablosundaki sorular pending_S3; bibliyografik kimlik, bilimsel bulgunun onayı değildir.
- **Erişim ön kontrolü:** Existing f07a3cc official metadata sources retained; no local full-text; exact permissions pending S2. Erişim/izin bilinmeyenleri unavailable veya uygun sayılmadı.

## S2 yerel arşiv ve kimlik kontrolü

- **Tam metin:** [Zhang-2020-BERTScore-arxiv-v3.pdf](Zhang-2020-BERTScore-arxiv-v3.pdf); metadata/hash/yol/izin kaydı registry'dedir.
- **Edinim:** Önceki otomatik arşiv; tekrar indirilmedi, özgün erişim/provenance alanları korundu.
- **Kimlik/sürüm:** arXiv 1904.09675v3; journal-equivalence unverified. Başlık ve yazarlar ön sayfalardan eşleştirildi; DOI varsa kontrol edildi.
- **İzin sınırı:** No paper-specific reuse license concluded from public availability; keep local only. Okuma/yerel referans saklama ile eğitimde yeniden kullanım ayrı; eğitim izni çıkarılmadı.
- **Kapsam:** Dosya okunabilirliği ve kimlik/bütünlük doğrulaması; deneysel sonuç/claim kontrolü S3'te pending kalır.

## Plan 005 hazırlığı · D-014 · 2026-12-12

Özet ve yöntem. Aday ve referans tokenları bağlamsal benzerlikle eşlenir. Kaynak desteği ölçülmez. [Uygulama sınırı](https://github.com/Tiiiger/bert_score#limitations) nedeniyle iki tarafta kesilme denetimi gerekir. Uzun çiftlerde puan etkisi ölçülmeden bilinmez. Diğer deneyler kapsam dışında.

## 007 · 16 Aralık 2026 · Sınırlı pasaj doğrulaması

WMT18’de 149 çeviri sistemi, 14 dil yönü. Bağlamsal token eşleştirme. Değişken cümle uzunluğu, hazır encoder. PDF s.5–6 Tablo 1. Çekçe→İngilizce sistem düzeyinde mutlak Pearson, IDF’siz F-BERT 0,990. Dil ve yöne göre değişir.

Uygulama sınırı ve karşılaştırma sınıfı [matrisin P-020 satırında](../../../../reporting/LITERATURE_COMPARISON_MATRIX.md). Bu not yalnız yukarıdaki pasajı doğrular. Diğer açık incelemeler korunur.
