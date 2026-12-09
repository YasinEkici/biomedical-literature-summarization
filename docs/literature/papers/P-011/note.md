# P-011 — LongT5: Efficient Text-To-Text Transformer for Long Sequences

- **Kimlik:** Guo et al.; 2022; Findings of NAACL 2022, 724–736. Tam başlık/kanonik bibliyografya [registry](../../registry.yaml) içindedir. DOI: 10.18653/v1/2022.findings-naacl.55. Kimlik: `2022.findings-naacl.55`.
- **Doğrulama:** 9 Aralık 2026; `metadata_verified` — yalnız bibliyografik kimlik. Bilimsel bulgu/sayısal claim doğrulaması yapılmadı.
- **Okunacak sürüm:** ACL published version. İlişkili yayın/sürüm içerikleri eşdeğer kabul edilmez.
- **Metadata kanıtı:** [resmi kayıt 1](https://aclanthology.org/2022.findings-naacl.55/); yalnız bibliyografik alanlar kontrol edildi.
- **Erişim/lisans/arşiv:** `pending`; yerel PDF/HTML arşivi ve hash yok. Resmi sayfada PDF bağlantısı olması indirme/yeniden kullanım izni sayılmaz. Paper, kod, model ve veri koşulları S2/S3'te ayrı kontrol edilir.

## Araştırma sorusu ve proje ilişkisi

PubMed bağlam uzunluğu/model ölçeği karşılaştırmaları; tokenizer dağılımı.

**Projeye aktarım — henüz öneri:** DR4/5: bağlam/model boyutu tabloları, tokenizer ve eğitim koşulları; farklı eğitilmiş konfigürasyonlar aynı donmuş modelde inference ablation sayılmaz.

**Sınırlılık / aktarım sınırı:** Farklı eğitilmiş konfigürasyonlar, aynı donmuş modelde yalnız inference bağlamı değişiminin deneyi değildir.

## Claim eşleştirmesi — sonuç doğrulaması bekliyor

| Claim ID | Denetlenecek bulgu / yöntem iddiası | Kaynak konumu adayı | Durum |
|---|---|---|---|
| P-011-C01 | DR4'te LongT5-large PubMed ROUGE-1: 4k/8k/16k için 48,38 / 49,81 / 49,98; model boyutu ve eğitim koşulları ayrı kontrol edilecek. | DR4: Tablo 1 ve Ek A Tablo 8; bu konum DR/plan işaretidir, birincil tablo henüz kontrol edilmedi. | pending_S3 |

**DR konu/iddia izi:** Aşağıdakiler yerel raporlardaki konu eşleşmesidir; her satırın bu makaleye birebir atıf yaptığı veya iddiayı doğruladığı varsayılmaz. Yöntem/claim bağlamı S3'te birincil kaynağa bağlanacak.

- `docs/literature/current/Chatgpt Deep Research 4.md:22` — Kanıt tablosu
- `docs/literature/current/Claude Deep Research 4.md:30` — 2. Kanıt tablosu (deney düzeyinde)
- `docs/literature/current/DR4_Birlesik_Rapor.md:13` — 1. İki rapor nerede birleşiyor, nerede ayrılıyor?
- `docs/literature/legacy/Chatgpt Deep Research 3.md:65` — Hierarchical summarization

## Yazım için bilimsel kayıt ve deney koşulları

- **Birincil bulgu ve kanıt:** `not_checked_S3`; sonuç/parafraz, PDF+basılı sayfa/bölüm/tablo/şekil ve gerekirse hesap satırı burada tutulacak. DR sayısı yayımlanan sonuç diye taşınmayacak.
- **Deney koşulları:** `not_checked_S3`; gerçek görev/veri sürümü, split ve bağımsız örnek sayısı, checkpoint, girdi/çıktı token bütçesi, adaptasyon/precision, HPO/early stopping/seed ve metrik ayarları ayrılacak. Kaynak belirtmezse ancak okunduktan sonra `not_reported` denecek.
- **Yazar sınırlılığı / bizim çıkarımımız:** Kaynağın kendi kısıtları ve proje koşullarındaki aktarım sınırı ayrı yazılacak; istatistiksel anlamlılık, örneklem, karşılaştırma kontrolleri ve yeniden üretim durumu korunacak. Pilotla yanıtlanacak soru literatürden zorla kapatılmayacak.

## Resmi uygulama / model / veri bağlantıları

- [Google Research proje sayfası; yalnız metadata](https://github.com/google-research/longt5); içerik/weights indirilmedi, kod çalıştırılmadı.

**Sonraki kontrol:** S2 için izinli sürüm ve arşiv; S3 için yukarıdaki bilimsel bulgu, koşul ve claim konumları. S0/S1 teslimi bu aşamaları başlatmaz.
