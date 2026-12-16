# P-011 — L05 / P1

- **Kimlik:** Guo et al.; 2022; Findings of NAACL 2022, 724–736. Tam başlık/kanonik bibliyografya [registry](../../../registry.yaml) içindedir. DOI: 10.18653/v1/2022.findings-naacl.55. Kimlik: `2022.findings-naacl.55`.
- **Doğrulama:** 9 Aralık 2026; `metadata_verified` — yalnız bibliyografik kimlik. Bilimsel bulgu/sayısal claim doğrulaması yapılmadı.
- **Okunacak sürüm:** ACL published version. İlişkili yayın/sürüm içerikleri eşdeğer kabul edilmez.
- **Metadata kanıtı:** [resmi kayıt 1](https://aclanthology.org/2022.findings-naacl.55/).
- **Erişim/lisans/arşiv — S1 tarihsel ön kontrolü:** O aşamada pending idi; güncel S2 dosyası/hash ve izin sonucu registry ile aşağıdaki kayıttadır. Resmi sayfada PDF bağlantısı olması indirme/yeniden kullanım izni sayılmaz. Paper, kod, model ve veri koşulları S2/S3'te ayrı kontrol edilir.

## Araştırma sorusu ve proje ilişkisi

PubMed bağlam uzunluğu/model ölçeği karşılaştırmaları; tokenizer dağılımı.

**Projeye aktarım — henüz öneri:** DR4/5: bağlam/model boyutu tabloları, tokenizer ve eğitim koşulları; farklı eğitilmiş konfigürasyonlar aynı donmuş modelde inference ablation sayılmaz.

**Sınırlılık / aktarım sınırı:** Farklı eğitilmiş konfigürasyonlar, aynı donmuş modelde yalnız inference bağlamı değişiminin deneyi değildir.

## Claim eşleştirmesi — sonuç doğrulaması bekliyor

| Claim ID | Denetlenecek bulgu / yöntem iddiası | Kaynak konumu adayı | Durum |
|---|---|---|---|
| P-011-C01 | PubMed bağlam uzunluğu/model ölçeği karşılaştırmaları; tokenizer dağılımı. | DR4: Tablo 1 ve Ek A Tablo 8; bu konum DR/plan işaretidir, birincil tablo henüz kontrol edilmedi. | pending_S3 |

**DR konu/iddia izi:** Aşağıdakiler yerel raporlardaki konu eşleşmesidir; her satırın bu makaleye birebir atıf yaptığı veya iddiayı doğruladığı varsayılmaz. Yöntem/claim bağlamı S3'te birincil kaynağa bağlanacak.

- `docs/literature/current/Chatgpt Deep Research 4.md:22` — Kanıt tablosu
- `docs/literature/current/Chatgpt Deep Research 5.md:31` — Deneysel kanıt tablosu
- `docs/literature/current/Claude Deep Research 4.md:30` — 2. Kanıt tablosu (deney düzeyinde)
- `docs/literature/legacy/Chatgpt Deep Research 3.md:65` — Hierarchical summarization

## Yazım için bilimsel kayıt ve deney koşulları

- **Birincil bulgu ve kanıt:** `not_checked_S3`; sonuç/parafraz, PDF+basılı sayfa/bölüm/tablo/şekil ve gerekirse hesap satırı burada tutulacak. DR sayısı yayımlanan sonuç diye taşınmayacak.
- **Deney koşulları:** `not_checked_S3`; gerçek görev/veri sürümü, split ve bağımsız örnek sayısı, checkpoint, girdi/çıktı token bütçesi, adaptasyon/precision, HPO/early stopping/seed ve metrik ayarları ayrılacak. Kaynak belirtmezse ancak okunduktan sonra `not_reported` denecek.
- **Yazar sınırlılığı / bizim çıkarımımız:** Kaynağın kendi kısıtları ve proje koşullarındaki aktarım sınırı ayrı yazılacak; istatistiksel anlamlılık, örneklem, karşılaştırma kontrolleri ve yeniden üretim durumu korunacak. Pilotla yanıtlanacak soru literatürden zorla kapatılmayacak.

## Resmi uygulama / model / veri bağlantıları

- [Google Research proje sayfası; yalnız metadata](https://github.com/google-research/longt5); içerik/weights indirilmedi, kod çalıştırılmadı.

**Sonraki kontrol:** S2 için izinli sürüm ve arşiv; S3 için yukarıdaki bilimsel bulgu, koşul ve claim konumları. S0/S1 teslimi bu aşamaları başlatmaz.

## S0–S1 kaynak–claim–karar bağı

- **Soru/karar:** RQ-REP; D-005, D-009, D-012. Claim tablosundaki sorular pending_S3; bibliyografik kimlik, bilimsel bulgunun onayı değildir.
- **Erişim ön kontrolü:** Existing f07a3cc official metadata sources retained; no local full-text; exact permissions pending S2. Erişim/izin bilinmeyenleri unavailable veya uygun sayılmadı.

## S2 yerel arşiv ve kimlik kontrolü

- **Tam metin:** [Guo-2022-LongT5-snapshot.pdf](Guo-2022-LongT5-snapshot.pdf); metadata/hash/yol/izin kaydı registry'dedir.
- **Edinim:** Önceki otomatik arşiv; tekrar indirilmedi, özgün erişim/provenance alanları korundu.
- **Kimlik/sürüm:** PDF layout/version examined; exact revision unconfirmed. Başlık ve yazarlar ön sayfalardan eşleştirildi; DOI varsa kontrol edildi.
- **İzin sınırı:** No paper-specific reuse license concluded from public availability; keep local only. Okuma/yerel referans saklama ile eğitimde yeniden kullanım ayrı; eğitim izni çıkarılmadı.
- **Kapsam:** Dosya okunabilirliği ve kimlik/bütünlük doğrulaması; deneysel sonuç/claim kontrolü S3'te pending kalır.

## Plan 004 öncesi hedefli doğrulama — 11 Aralık 2026

- **Claim:** `P-011-C02` — yalnız aşağıdaki dar bulgu doğrulandı; önceki geniş `pending_S3` soruları ve ilgisiz deneyler kapanmaz (D-014).
- **Birincil kanıt:** [kaynak](https://aclanthology.org/2022.findings-naacl.55.pdf); **konum:** Ek A Tablo 8, PDF s.13 / basılı s.736. Yayın/teknik kart sürümleri birbirinin yerine geçirilmez.
- **Kaynağın bulgusu:** PubMed LongT5-large 4k/8k/16k satırlarının ROUGE-1 değerleri 48.38/49.81/49.98, ROUGE-L değerleri 44.93/46.26/46.46. Base-4k R1=47.77, RL=44.38. Bunlar göreve eğitilmiş konfigürasyonlardır; sabit donmuş checkpoint üzerinde yalnız inference uzunluğu değiştirilmiş bir deney değildir.
- **Proje çıkarımı / sınanmamış hipotez:** Bağlam ve kapasite etkisini tek açıklamaya indirgemeden, aynı LongT5 checkpoint içinde kısa/uzun giriş mühendislik pilotu önerilir. Resmi google/long-t5-tglobal-base kartı supervised fine-tuning amaçlı denoising başlangıcıdır; ham zero-shot çıktı kalitesi mimarinin yetersizliği diye yorumlanamaz. 16k desteği Colab kapasite garantisi değildir.
- **Bağlantı:** Plan 004 taslağı; D-005/D-012/D-014/D-016/D-017, C-003. Projede model/selector indirmesi veya deney yapılmadı.

## 007 · 16 Aralık 2026 · Sınırlı pasaj doğrulaması

PubMed 119.924/6.633/6.658. TGlobal attention, ön eğitim ve göreve uyarlama. 4k/8k/16k→512 token. PDF s.4–5 Tablo 1–2, s.13 Tablo 8. Large R-L 44,93/46,26/46,46. XL 16k 46,67.

Uygulama sınırı ve karşılaştırma sınıfı [matrisin P-011 satırında](../../../../reporting/LITERATURE_COMPARISON_MATRIX.md). Bu not yalnız yukarıdaki pasajı doğrular. Diğer açık incelemeler korunur.
