# P-031 — L25 / P2

- **Kimlik:** Qwen team (Yang et al.); 2025; arXiv technical report. Tam başlık/kanonik bibliyografya [registry](../../../registry.yaml) içindedir. DOI: 10.48550/arXiv.2412.15115. Kimlik: `arXiv:2412.15115`.
- **Doğrulama:** 9 Aralık 2026; `metadata_verified` — yalnız bibliyografik kimlik. Bilimsel bulgu/sayısal claim doğrulaması yapılmadı.
- **Okunacak sürüm:** arXiv:2412.15115v2; 2025-01-03; v1 2024-12-19. İlişkili yayın/sürüm içerikleri eşdeğer kabul edilmez.
- **Metadata kanıtı:** [resmi kayıt 1](https://arxiv.org/abs/2412.15115).
- **Erişim/lisans/arşiv — S1 tarihsel ön kontrolü:** O aşamada pending idi; güncel S2 dosyası/hash ve izin sonucu registry ile aşağıdaki kayıttadır. Resmi sayfada PDF bağlantısı olması indirme/yeniden kullanım izni sayılmaz. Paper, kod, model ve veri koşulları S2/S3'te ayrı kontrol edilir.

## Araştırma sorusu ve proje ilişkisi

Base/instruct ayrımı ve raporun açık model ailesiyle eşleşmesi.

**Projeye aktarım — henüz öneri:** DR4 büyük model adayı: rapor/model card, base/instruct, revision, context ve kullanım koşulları. Aday seçimi veya donanım fizibilitesi kararı değildir.

**Sınırlılık / aktarım sınırı:** Context/model lisansı veya genel benchmark, Colab uygulanabilirliği ve Parkinson başarısını doğrulamaz.

## Claim eşleştirmesi — sonuç doğrulaması bekliyor

| Claim ID | Denetlenecek bulgu / yöntem iddiası | Kaynak konumu adayı | Durum |
|---|---|---|---|
| P-031-C01 | Base/instruct ayrımı ve raporun açık model ailesiyle eşleşmesi. | Model card/config ve rapor model kapsamı; bu konum DR/plan işaretidir, birincil tablo henüz kontrol edilmedi. | pending_S3 |

**DR konu/iddia izi:** Aşağıdakiler yerel raporlardaki konu eşleşmesidir; her satırın bu makaleye birebir atıf yaptığı veya iddiayı doğruladığı varsayılmaz. Yöntem/claim bağlamı S3'te birincil kaynağa bağlanacak.

- `docs/literature/current/Chatgpt Deep Research 4.md:13` — Başlıca ampirik bulgular
- `docs/literature/current/Claude Deep Research 4.md:32` — 2. Kanıt tablosu (deney düzeyinde)
- `docs/literature/current/Claude Deep Research 5.md:19` — 1.1 Doğrudan biyomedikal tam metin → abstract deneyine dayanan sonuçlar

## Yazım için bilimsel kayıt ve deney koşulları

- **Birincil bulgu ve kanıt:** `not_checked_S3`; sonuç/parafraz, PDF+basılı sayfa/bölüm/tablo/şekil ve gerekirse hesap satırı burada tutulacak. DR sayısı yayımlanan sonuç diye taşınmayacak.
- **Deney koşulları:** `not_checked_S3`; gerçek görev/veri sürümü, split ve bağımsız örnek sayısı, checkpoint, girdi/çıktı token bütçesi, adaptasyon/precision, HPO/early stopping/seed ve metrik ayarları ayrılacak. Kaynak belirtmezse ancak okunduktan sonra `not_reported` denecek.
- **Yazar sınırlılığı / bizim çıkarımımız:** Kaynağın kendi kısıtları ve proje koşullarındaki aktarım sınırı ayrı yazılacak; istatistiksel anlamlılık, örneklem, karşılaştırma kontrolleri ve yeniden üretim durumu korunacak. Pilotla yanıtlanacak soru literatürden zorla kapatılmayacak.

## Resmi uygulama / model / veri bağlantıları

- [Qwen model card; yalnız metadata](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct); içerik/weights indirilmedi, kod çalıştırılmadı.

**Sonraki kontrol:** S2 için izinli sürüm ve arşiv; S3 için yukarıdaki bilimsel bulgu, koşul ve claim konumları. S0/S1 teslimi bu aşamaları başlatmaz.

## S0–S1 kaynak–claim–karar bağı

- **Soru/karar:** RQ-MODEL; D-005, D-006, D-012. Claim tablosundaki sorular pending_S3; bibliyografik kimlik, bilimsel bulgunun onayı değildir.
- **Erişim ön kontrolü:** Existing f07a3cc official metadata sources retained; no local full-text; exact permissions pending S2. Erişim/izin bilinmeyenleri unavailable veya uygun sayılmadı.

## S2 yerel arşiv ve kimlik kontrolü

- **Tam metin:** [Qwen-Team-2025-Qwen2.5-arxiv-v2.pdf](Qwen-Team-2025-Qwen2.5-arxiv-v2.pdf); metadata/hash/yol/izin kaydı registry'dedir.
- **Edinim:** Önceki otomatik arşiv; tekrar indirilmedi, özgün erişim/provenance alanları korundu.
- **Kimlik/sürüm:** arXiv 2412.15115v2; journal-equivalence unverified. Başlık ve yazarlar ön sayfalardan eşleştirildi; DOI varsa kontrol edildi.
- **İzin sınırı:** No paper-specific reuse license concluded from public availability; keep local only. Okuma/yerel referans saklama ile eğitimde yeniden kullanım ayrı; eğitim izni çıkarılmadı.
- **Kapsam:** Dosya okunabilirliği ve kimlik/bütünlük doğrulaması; deneysel sonuç/claim kontrolü S3'te pending kalır.

## Plan 004 öncesi hedefli doğrulama — 11 Aralık 2026

- **Claim:** `P-031-C02` — yalnız aşağıdaki dar bulgu doğrulandı; önceki geniş `pending_S3` soruları ve ilgisiz deneyler kapanmaz (D-014).
- **Birincil kanıt:** [kaynak](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct); **konum:** resmi Qwen2.5-7B-Instruct kartı: Model Details / Processing Long Texts. Yayın/teknik kart sürümleri birbirinin yerine geçirilmez.
- **Kaynağın bulgusu:** Kart Apache-2.0 lisansını ve uzun bağlam kabiliyetini bildirir; Processing Long Texts bölümü güncel configin 32,768 token olduğunu, bunun ötesinde YaRN gerektiğini açıklar. Kartın azami bağlam beyanı Parkinson abstract üretimi veya tek Colab GPU belleği deneyi değildir.
- **Proje çıkarımı / sınanmamış hipotez:** 7B-Instruct 4-bit tek büyük sistem adayıdır; pilot 4k, uygunsa 8k ile sınırlandırılır ve L0/L1 aynı quantization/revision kullanır. 1.5B-Instruct resmi kartı da Apache-2.0 bildirir; küçük fallback farklı sistem olarak etiketlenir, 7B koşusu tamamlanmış sayılmaz.
- **Bağlantı:** Plan 004 taslağı; D-005/D-012/D-014/D-016/D-017, C-003. Projede model/selector indirmesi veya deney yapılmadı.

## 007 · 16 Aralık 2026 · Sınırlı pasaj doğrulaması

Model ailesi, 18 trilyon ön eğitim tokenı, talimat ve tercih uyarlaması. Açık 7B model için 28 katman ve raporlanan 128K/8K bağlam/üretim kapasitesi. PDF s.1–3 Tablo 1. Mimari özellik, özetleme ölçümü yok. Nominal kapasite.

Uygulama sınırı ve karşılaştırma sınıfı [matrisin P-031 satırında](../../../../reporting/LITERATURE_COMPARISON_MATRIX.md). Bu not yalnız yukarıdaki pasajı doğrular. Diğer açık incelemeler korunur.
