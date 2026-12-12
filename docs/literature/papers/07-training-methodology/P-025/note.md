# P-025 — L19 / P1

- **Kimlik:** Dodge et al.; 2020; arXiv preprint. Tam başlık/kanonik bibliyografya [registry](../../../registry.yaml) içindedir. DOI: 10.48550/arXiv.2002.06305. Kimlik: `arXiv:2002.06305`.
- **Doğrulama:** 9 Aralık 2026; `metadata_verified` — yalnız bibliyografik kimlik. Bilimsel bulgu/sayısal claim doğrulaması yapılmadı.
- **Okunacak sürüm:** arXiv:2002.06305v1; 2020-02-15. İlişkili yayın/sürüm içerikleri eşdeğer kabul edilmez.
- **Metadata kanıtı:** [resmi kayıt 1](https://arxiv.org/abs/2002.06305).
- **Erişim/lisans/arşiv — S1 tarihsel ön kontrolü:** O aşamada pending idi; güncel S2 dosyası/hash ve izin sonucu registry ile aşağıdaki kayıttadır. Resmi sayfada PDF bağlantısı olması indirme/yeniden kullanım izni sayılmaz. Paper, kod, model ve veri koşulları S2/S3'te ayrı kontrol edilir.

## Araştırma sorusu ve proje ilişkisi

Initialization, data order ve early stopping kaynaklarının seçime etkisi.

**Projeye aktarım — henüz öneri:** D-005 için tamamlayıcı kaynak: initialization/data-order/early stopping, seed ve arama bütçesinin ilişkisi. BERT sınıflandırma bulguları T5 özetlemenin sonucu sayılmaz.

**Sınırlılık / aktarım sınırı:** BERT/GLUE sınıflandırması T5/Parkinson özetlemesi değildir; üç seed'in yeterliliğini kanıtlamaz.

## Claim eşleştirmesi — sonuç doğrulaması bekliyor

| Claim ID | Denetlenecek bulgu / yöntem iddiası | Kaynak konumu adayı | Durum |
|---|---|---|---|
| P-025-C01 | Initialization, data order ve early stopping kaynaklarının seçime etkisi. | Seed/başlatma/örnek sırası ve early stopping deneyleri; bu konum DR/plan işaretidir, birincil tablo henüz kontrol edilmedi. | pending_S3 |

**DR konu/iddia izi:** Aşağıdakiler yerel raporlardaki konu eşleşmesidir; her satırın bu makaleye birebir atıf yaptığı veya iddiayı doğruladığı varsayılmaz. Yöntem/claim bağlamı S3'te birincil kaynağa bağlanacak.

- D-005 için tamamlayıcı birincil kaynak; belirli bir DR sayısal iddiası bu yayına atfedilmedi.

## Yazım için bilimsel kayıt ve deney koşulları

- **Birincil bulgu ve kanıt:** `not_checked_S3`; sonuç/parafraz, PDF+basılı sayfa/bölüm/tablo/şekil ve gerekirse hesap satırı burada tutulacak. DR sayısı yayımlanan sonuç diye taşınmayacak.
- **Deney koşulları:** `not_checked_S3`; gerçek görev/veri sürümü, split ve bağımsız örnek sayısı, checkpoint, girdi/çıktı token bütçesi, adaptasyon/precision, HPO/early stopping/seed ve metrik ayarları ayrılacak. Kaynak belirtmezse ancak okunduktan sonra `not_reported` denecek.
- **Yazar sınırlılığı / bizim çıkarımımız:** Kaynağın kendi kısıtları ve proje koşullarındaki aktarım sınırı ayrı yazılacak; istatistiksel anlamlılık, örneklem, karşılaştırma kontrolleri ve yeniden üretim durumu korunacak. Pilotla yanıtlanacak soru literatürden zorla kapatılmayacak.

## Resmi uygulama / model / veri bağlantıları

- Metadata sayfasında açık bir paper-specific kod/model/veri bağlantısı saptanmadı; tüm yayında bulunmadığı iddia edilmiyor. Tam metinden bağlantı kontrolü S3'te yeniden yapılacak.

**Sonraki kontrol:** S2 için izinli sürüm ve arşiv; S3 için yukarıdaki bilimsel bulgu, koşul ve claim konumları. S0/S1 teslimi bu aşamaları başlatmaz.

## S0–S1 kaynak–claim–karar bağı

- **Soru/karar:** RQ-TRAIN; D-005, D-006, D-012. Claim tablosundaki sorular pending_S3; bibliyografik kimlik, bilimsel bulgunun onayı değildir.
- **Erişim ön kontrolü:** Existing f07a3cc official metadata sources retained; no local full-text; exact permissions pending S2. Erişim/izin bilinmeyenleri unavailable veya uygun sayılmadı.

## S2 yerel arşiv ve kimlik kontrolü

- **Tam metin:** [Dodge-2020-randomness-early-stopping-arxiv-v1.pdf](Dodge-2020-randomness-early-stopping-arxiv-v1.pdf); metadata/hash/yol/izin kaydı registry'dedir.
- **Edinim:** Önceki otomatik arşiv; tekrar indirilmedi, özgün erişim/provenance alanları korundu.
- **Kimlik/sürüm:** arXiv 2002.06305v1; journal-equivalence unverified. Başlık ve yazarlar ön sayfalardan eşleştirildi; DOI varsa kontrol edildi.
- **İzin sınırı:** No paper-specific reuse license concluded from public availability; keep local only. Okuma/yerel referans saklama ile eğitimde yeniden kullanım ayrı; eğitim izni çıkarılmadı.
- **Kapsam:** Dosya okunabilirliği ve kimlik/bütünlük doğrulaması; deneysel sonuç/claim kontrolü S3'te pending kalır.

## Plan 005 hazırlığı · D-014 · 2026-12-12

Özet. Dört GLUE veri setinde BERT ince ayarında başlatma ve eğitim sırası performans varyansına benzer ölçüde katkı sağlıyor. Ayrı sampler RNG ve eşlenmiş seed kullan. FLAN için katkı büyüklüğü henüz bilinmiyor.
