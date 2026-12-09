# P-009 — Exploring the Limits of Transfer Learning with a Unified Text-to-Text Transformer

- **Kimlik:** Raffel et al.; 2020; JMLR 21(140), 1–67. Tam başlık/kanonik bibliyografya [registry](../../registry.yaml) içindedir. DOI: resmi metadata sayfasında saptanmadı; uydurulmadı. Kimlik: `JMLR 20-074`.
- **Doğrulama:** 9 Aralık 2026; `metadata_verified` — yalnız bibliyografik kimlik. Bilimsel bulgu/sayısal claim doğrulaması yapılmadı.
- **Okunacak sürüm:** JMLR published version. İlişkili yayın/sürüm içerikleri eşdeğer kabul edilmez.
- **Metadata kanıtı:** [resmi kayıt 1](https://www.jmlr.org/papers/v21/20-074.html); yalnız bibliyografik alanlar kontrol edildi.
- **Erişim/lisans/arşiv:** `pending`; yerel PDF/HTML arşivi ve hash yok. Resmi sayfada PDF bağlantısı olması indirme/yeniden kullanım izni sayılmaz. Paper, kod, model ve veri koşulları S2/S3'te ayrı kontrol edilir.

## Araştırma sorusu ve proje ilişkisi

Genel text-to-text ön eğitim ile görev fine-tuning karşılaştırmasının ayrımı.

**Projeye aktarım — henüz öneri:** Legacy DR1 / model rehberi: T5 başlangıç checkpoint'i, hedefli fine-tuning ve text-to-text kurulum. Genel ön eğitim ile görev adaptasyonunu ayır.

**Sınırlılık / aktarım sınırı:** Genel T5 sonuçları belirli düşük-veri özetleme checkpoint'inin başarısı değildir.

## Claim eşleştirmesi — sonuç doğrulaması bekliyor

| Claim ID | Denetlenecek bulgu / yöntem iddiası | Kaynak konumu adayı | Durum |
|---|---|---|---|
| P-009-C01 | Genel text-to-text ön eğitim ile görev fine-tuning karşılaştırmasının ayrımı. | Model/ön eğitim ve transfer deneyleri; checkpoint başlangıcı; bu konum DR/plan işaretidir, birincil tablo henüz kontrol edilmedi. | pending_S3 |

**DR konu/iddia izi:** Aşağıdakiler yerel raporlardaki konu eşleşmesidir; her satırın bu makaleye birebir atıf yaptığı veya iddiayı doğruladığı varsayılmaz. Yöntem/claim bağlamı S3'te birincil kaynağa bağlanacak.

- `docs/literature/current/Chatgpt Deep Research 4.md:22` — Kanıt tablosu
- `docs/literature/current/Claude Deep Research 4.md:30` — 2. Kanıt tablosu (deney düzeyinde)
- `docs/literature/current/DR4_Birlesik_Rapor.md:13` — 1. İki rapor nerede birleşiyor, nerede ayrılıyor?
- `docs/literature/legacy/Chatgpt Deep Research 1.md:128` — Abstractive modeller

## Yazım için bilimsel kayıt ve deney koşulları

- **Birincil bulgu ve kanıt:** `not_checked_S3`; sonuç/parafraz, PDF+basılı sayfa/bölüm/tablo/şekil ve gerekirse hesap satırı burada tutulacak. DR sayısı yayımlanan sonuç diye taşınmayacak.
- **Deney koşulları:** `not_checked_S3`; gerçek görev/veri sürümü, split ve bağımsız örnek sayısı, checkpoint, girdi/çıktı token bütçesi, adaptasyon/precision, HPO/early stopping/seed ve metrik ayarları ayrılacak. Kaynak belirtmezse ancak okunduktan sonra `not_reported` denecek.
- **Yazar sınırlılığı / bizim çıkarımımız:** Kaynağın kendi kısıtları ve proje koşullarındaki aktarım sınırı ayrı yazılacak; istatistiksel anlamlılık, örneklem, karşılaştırma kontrolleri ve yeniden üretim durumu korunacak. Pilotla yanıtlanacak soru literatürden zorla kapatılmayacak.

## Resmi uygulama / model / veri bağlantıları

- [Yayın sayfasından izlenen resmi kod](https://github.com/google-research/text-to-text-transfer-transformer); içerik/weights indirilmedi, kod çalıştırılmadı.

**Sonraki kontrol:** S2 için izinli sürüm ve arşiv; S3 için yukarıdaki bilimsel bulgu, koşul ve claim konumları. S0/S1 teslimi bu aşamaları başlatmaz.
