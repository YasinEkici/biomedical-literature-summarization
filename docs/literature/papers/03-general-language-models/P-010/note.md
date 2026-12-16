# P-010 — L04 / P1

- **Kimlik:** Chung et al.; 2024; JMLR 25(70), 1–53. Tam başlık/kanonik bibliyografya [registry](../../../registry.yaml) içindedir. DOI: resmi metadata sayfasında saptanmadı; uydurulmadı. Kimlik: `JMLR 23-0870`.
- **Doğrulama:** 9 Aralık 2026; `metadata_verified` — yalnız bibliyografik kimlik. Bilimsel bulgu/sayısal claim doğrulaması yapılmadı.
- **Okunacak sürüm:** JMLR published version. İlişkili yayın/sürüm içerikleri eşdeğer kabul edilmez.
- **Metadata kanıtı:** [resmi kayıt 1](https://www.jmlr.org/papers/v25/23-0870.html).
- **Erişim/lisans/arşiv — S1 tarihsel ön kontrolü:** O aşamada pending idi; güncel S2 dosyası/hash ve izin sonucu registry ile aşağıdaki kayıttadır. Resmi sayfada PDF bağlantısı olması indirme/yeniden kullanım izni sayılmaz. Paper, kod, model ve veri koşulları S2/S3'te ayrı kontrol edilir.

## Araştırma sorusu ve proje ilişkisi

Instruction tuning'in kapsamı; FLAN-T5 başlangıç modeliyle bizim adaptasyonumuzun ayrımı.

**Projeye aktarım — henüz öneri:** DR4/5: FLAN-T5 adayının dayanağı; instruction tuning ile bizim fold içi adaptasyonumuz farklıdır. Checkpoint/model card eşleşmesi gerekir.

**Sınırlılık / aktarım sınırı:** Instruction eğitimi, bizim grup fold'larında gözetimli adaptasyonun yerine geçmez.

## Claim eşleştirmesi — sonuç doğrulaması bekliyor

| Claim ID | Denetlenecek bulgu / yöntem iddiası | Kaynak konumu adayı | Durum |
|---|---|---|---|
| P-010-C01 | Instruction tuning'in kapsamı; FLAN-T5 başlangıç modeliyle bizim adaptasyonumuzun ayrımı. | FLAN-T5 model/ölçek ve veri koşulları; model card ilişkisi; bu konum DR/plan işaretidir, birincil tablo henüz kontrol edilmedi. | pending_S3 |

**DR konu/iddia izi:** Aşağıdakiler yerel raporlardaki konu eşleşmesidir; her satırın bu makaleye birebir atıf yaptığı veya iddiayı doğruladığı varsayılmaz. Yöntem/claim bağlamı S3'te birincil kaynağa bağlanacak.

- `docs/literature/current/Chatgpt Deep Research 4.md:25` — Kanıt tablosu
- `docs/literature/current/Chatgpt Deep Research 5.md:36` — Deneysel kanıt tablosu
- `docs/literature/current/Chatgpt Deep Research 6.md:167` — On makalelik pilot
- `docs/literature/legacy/Chatgpt Deep Research 1.md:35` — Supervised fine-tuning neden paired target ister?

## Yazım için bilimsel kayıt ve deney koşulları

- **Birincil bulgu ve kanıt:** `not_checked_S3`; sonuç/parafraz, PDF+basılı sayfa/bölüm/tablo/şekil ve gerekirse hesap satırı burada tutulacak. DR sayısı yayımlanan sonuç diye taşınmayacak.
- **Deney koşulları:** `not_checked_S3`; gerçek görev/veri sürümü, split ve bağımsız örnek sayısı, checkpoint, girdi/çıktı token bütçesi, adaptasyon/precision, HPO/early stopping/seed ve metrik ayarları ayrılacak. Kaynak belirtmezse ancak okunduktan sonra `not_reported` denecek.
- **Yazar sınırlılığı / bizim çıkarımımız:** Kaynağın kendi kısıtları ve proje koşullarındaki aktarım sınırı ayrı yazılacak; istatistiksel anlamlılık, örneklem, karşılaştırma kontrolleri ve yeniden üretim durumu korunacak. Pilotla yanıtlanacak soru literatürden zorla kapatılmayacak.

## Resmi uygulama / model / veri bağlantıları

- [Google model card; yalnız metadata](https://huggingface.co/google/flan-t5-base); içerik/weights indirilmedi, kod çalıştırılmadı.

**Sonraki kontrol:** S2 için izinli sürüm ve arşiv; S3 için yukarıdaki bilimsel bulgu, koşul ve claim konumları. S0/S1 teslimi bu aşamaları başlatmaz.

## S0–S1 kaynak–claim–karar bağı

- **Soru/karar:** RQ-MODEL; D-005, D-006, D-012. Claim tablosundaki sorular pending_S3; bibliyografik kimlik, bilimsel bulgunun onayı değildir.
- **Erişim ön kontrolü:** Existing f07a3cc official metadata sources retained; no local full-text; exact permissions pending S2. Erişim/izin bilinmeyenleri unavailable veya uygun sayılmadı.

## S2 yerel arşiv ve kimlik kontrolü

- **Tam metin:** [Chung-2024-FLAN-T5-snapshot.pdf](Chung-2024-FLAN-T5-snapshot.pdf); metadata/hash/yol/izin kaydı registry'dedir.
- **Edinim:** Önceki otomatik arşiv; tekrar indirilmedi, özgün erişim/provenance alanları korundu.
- **Kimlik/sürüm:** PDF layout/version examined; exact revision unconfirmed. Başlık ve yazarlar ön sayfalardan eşleştirildi; DOI varsa kontrol edildi.
- **İzin sınırı:** No paper-specific reuse license concluded from public availability; keep local only. Okuma/yerel referans saklama ile eğitimde yeniden kullanım ayrı; eğitim izni çıkarılmadı.
- **Kapsam:** Dosya okunabilirliği ve kimlik/bütünlük doğrulaması; deneysel sonuç/claim kontrolü S3'te pending kalır.

## Plan 004 öncesi hedefli doğrulama — 11 Aralık 2026

- **Claim:** `P-010-C02` — yalnız aşağıdaki dar bulgu doğrulandı; önceki geniş `pending_S3` soruları ve ilgisiz deneyler kapanmaz (D-014).
- **Birincil kanıt:** [kaynak](https://arxiv.org/html/2210.11416v5); **konum:** arXiv v5 §5, Tablo 5; resmi FLAN-T5-base model kartı. Yayın/teknik kart sürümleri birbirinin yerine geçirilmez.
- **Kaynağın bulgusu:** FLAN çalışması instruction fine-tuning uygulanan encoder-decoder T5 ailesini de inceler. §5/Tablo 5 görevleri MMLU, BBH, TyDiQA ve MGSM gibi benchmarklardır; Parkinson full-text-to-abstract deneyi değildir. Bu dar kontrol arşivlenmiş JMLR sürümünü bütünüyle denetlemek anlamına gelmez.
- **Proje çıkarımı / sınanmamış hipotez:** google/flan-t5-base kısa bağlamlı instruction başlangıcı olarak önerilir; resmi kart Apache-2.0 bildirir. Zero-shot pilot, bizim verimizde fine-tuning sonrası kaliteyi veya temsil sıralamasını ispatlamaz.
- **Bağlantı:** Plan 004 taslağı; D-005/D-012/D-014/D-016/D-017, C-003. Projede model/selector indirmesi veya deney yapılmadı.

## 007 · 16 Aralık 2026 · Sınırlı pasaj doğrulaması

1.836 görev, 146 kategori, talimat uyarlaması. T5-base encoder–decoder yaklaşık 250M. Tek özet uzunluğu yok. JMLR s.4, Tablo 2 s.6 ve Tablo 5 s.14. Ayrı test görevlerinde normalize ortalama T5-base −5,1, FLAN 6,5.

Uygulama sınırı ve karşılaştırma sınıfı [matrisin P-010 satırında](../../../../reporting/LITERATURE_COMPARISON_MATRIX.md). Bu not yalnız yukarıdaki pasajı doğrular. Diğer açık incelemeler korunur.
