# P-022 — L16 / P1

- **Kimlik:** Bishop, Ananiadou & Xie; 2024; LREC-COLING 2024, 10777–10789. Tam başlık/kanonik bibliyografya [registry](../../../registry.yaml) içindedir. DOI: resmi metadata sayfasında saptanmadı; uydurulmadı. Kimlik: `2024.lrec-main.941`.
- **Doğrulama:** 9 Aralık 2026; `metadata_verified` — yalnız bibliyografik kimlik. İlk aşamada bilimsel doğrulama yapılmadı. S4 güncellemesi aşağıda.
- **Okunacak sürüm:** ACL/ELRA-ICCL published version. İlişkili yayın/sürüm içerikleri eşdeğer kabul edilmez.
- **Metadata kanıtı:** [resmi kayıt 1](https://aclanthology.org/2024.lrec-main.941/).
- **Erişim/lisans/arşiv — S1 tarihsel ön kontrolü:** O aşamada pending idi; güncel S2 dosyası/hash ve izin sonucu registry ile aşağıdaki kayıttadır. Resmi sayfada PDF bağlantısı olması indirme/yeniden kullanım izni sayılmaz. Paper, kod, model ve veri koşulları S2/S3'te ayrı kontrol edilir.

## Araştırma sorusu ve proje ilişkisi

Korelasyon, veri seti, insanın kaynak erişimi ve gövde/referans değerlendirmesinin ayrımı.

**Projeye aktarım — henüz öneri:** DR5/6: LongSciVerify, kaynak pasajı getirme ve puanlama; korelasyon, insanın kanıta erişimi ve kaynak/referans karşılaştırması ayrılır.

**Sınırlılık / aktarım sınırı:** ACL kaydında DOI alanı boş; otomatik DOI türetilmedi. τ doğruluk yüzdesi değildir; retrieval hatası ayrıca denetlenmelidir.

## Claim eşleştirmesi — sonuç doğrulaması bekliyor

| Claim ID | Denetlenecek bulgu / yöntem iddiası | Kaynak konumu adayı | Durum |
|---|---|---|---|
| P-022-C01 | Korelasyon, veri seti, insanın kaynak erişimi ve gövde/referans değerlendirmesinin ayrımı. | DR6: §5.1 ve Tablo 2–4; Plan 004 S4 kapsamında aşağıdaki dar bulgu kontrol edildi. | partial_claims_verified |

**DR konu/iddia izi:** Aşağıdakiler yerel raporlardaki konu eşleşmesidir; her satırın bu makaleye birebir atıf yaptığı veya iddiayı doğruladığı varsayılmaz. Yöntem/claim bağlamı S3'te birincil kaynağa bağlanacak.

- `docs/literature/current/Chatgpt Deep Research 6.md:12` — Proje için seçilecek değerlendirme paketi
- `docs/literature/current/Claude Deep Research 6.md:18` — Proje için seçilen ölçüm seti
- `docs/literature/current/DR5_Birlesik_Rapor.md:73` — 5. DR6 kararı

## Yazım için bilimsel kayıt ve deney koşulları

- **Birincil bulgu ve kanıt:** `not_checked_S3`; sonuç/parafraz, PDF+basılı sayfa/bölüm/tablo/şekil ve gerekirse hesap satırı burada tutulacak. DR sayısı yayımlanan sonuç diye taşınmayacak.
- **Deney koşulları:** `not_checked_S3`; gerçek görev/veri sürümü, split ve bağımsız örnek sayısı, checkpoint, girdi/çıktı token bütçesi, adaptasyon/precision, HPO/early stopping/seed ve metrik ayarları ayrılacak. Kaynak belirtmezse ancak okunduktan sonra `not_reported` denecek.
- **Yazar sınırlılığı / bizim çıkarımımız:** Kaynağın kendi kısıtları ve proje koşullarındaki aktarım sınırı ayrı yazılacak; istatistiksel anlamlılık, örneklem, karşılaştırma kontrolleri ve yeniden üretim durumu korunacak. Pilotla yanıtlanacak soru literatürden zorla kapatılmayacak.

## Resmi uygulama / model / veri bağlantıları

- [Makale abstract'ında yayımlanan kod/veri bağlantısı](https://github.com/jbshp/LongDocFACTScore); içerik/weights indirilmedi, kod çalıştırılmadı.

**Sonraki kontrol:** S2 için izinli sürüm ve arşiv; S3 için yukarıdaki bilimsel bulgu, koşul ve claim konumları. S0/S1 teslimi bu aşamaları başlatmaz.

## S0–S1 kaynak–claim–karar bağı

- **Soru/karar:** RQ-EVAL; D-009, D-012. Kalan kapsam açık; bibliyografik kimlik, bilimsel bulgunun onayı değildir.
- **Erişim ön kontrolü:** Existing f07a3cc official metadata sources retained; no local full-text; exact permissions pending S2. Erişim/izin bilinmeyenleri unavailable veya uygun sayılmadı.

## S2 yerel arşiv ve kimlik kontrolü

- **Tam metin:** [Bishop-2024-LongDocFACTScore-snapshot.pdf](Bishop-2024-LongDocFACTScore-snapshot.pdf); metadata/hash/yol/izin kaydı registry'dedir.
- **Edinim:** Önceki otomatik arşiv; tekrar indirilmedi, özgün erişim/provenance alanları korundu.
- **Kimlik/sürüm:** PDF layout/version examined; exact revision unconfirmed. Başlık ve yazarlar ön sayfalardan eşleştirildi; DOI varsa kontrol edildi.
- **İzin sınırı:** CC BY-NC 4.0 notice on first page. Okuma/yerel referans saklama ile eğitimde yeniden kullanım ayrı; eğitim izni çıkarılmadı.
- **Kapsam:** Dosya okunabilirliği ve kimlik/bütünlük doğrulaması; deneysel sonuç/claim kontrolü S3'te pending kalır.

## Plan 004 S4 · 12 Aralık 2026

LongSciVerify, Tablo 3 (PDF 6). PubMed bölümünde insan olgusal tutarlılık puanlarıyla Kendall τ, LongDocFACTScore için 0,61, ROUGE-L için 0,23 ve BERTScore için 0,24. LongEval ile aynı değerlendirme kümesi değil. Bizde uzun metin kanıtı bulma ve doğrulamayı ayrı sınamadan bu ilişkiler aktarılmaz. Diğer bilimsel iddialar açık.
