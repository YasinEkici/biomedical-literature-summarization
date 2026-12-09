# P-023 — Benchmarking large language models for biomedical natural language processing applications and recommendations

- **Kimlik:** Qingyu Chen et al.; 2025; Nature Communications 16, 3280. Tam başlık/kanonik bibliyografya [registry](../../registry.yaml) içindedir. DOI: 10.1038/s41467-025-56989-2. Kimlik: `PMCID:PMC11972378`.
- **Doğrulama:** 9 Aralık 2026; `metadata_verified` — yalnız bibliyografik kimlik. Bilimsel bulgu/sayısal claim doğrulaması yapılmadı.
- **Okunacak sürüm:** Published version; 2025-04-06. İlişkili yayın/sürüm içerikleri eşdeğer kabul edilmez.
- **Metadata kanıtı:** [resmi kayıt 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC11972378/); yalnız bibliyografik alanlar kontrol edildi.
- **Erişim/lisans/arşiv:** `pending`; yerel PDF/HTML arşivi ve hash yok. Resmi sayfada PDF bağlantısı olması indirme/yeniden kullanım izni sayılmaz. Paper, kod, model ve veri koşulları S2/S3'te ayrı kontrol edilir.

## Araştırma sorusu ve proje ilişkisi

Okunabilirlik, tamlık ve doğruluğun aynı değerlendirmede nasıl ayrıldığı.

**Projeye aktarım — henüz öneri:** DR4/6: okunabilirlik/tamlık/doğruluk ayrımı, Tablo 2/4, değerlendirici ve payda; aktarılmış benchmark skoru ile yeniden ölçüm ayrılır.

**Sınırlılık / aktarım sınırı:** S1 yalnız başlık/DOI/tarih/venue kontrolüdür; Tablo 4 okunup doğrulanmış sayılmaz. Sonraki PMC sorgusu browser challenge gösterdi; o hosta erişim durduruldu.

## Claim eşleştirmesi — sonuç doğrulaması bekliyor

| Claim ID | Denetlenecek bulgu / yöntem iddiası | Kaynak konumu adayı | Durum |
|---|---|---|---|
| P-023-C01 | DR4/6'da GPT-4 / BART için okunabilirlik 4,73 / 4,05; tamlık 3,57 / 4,02; doğruluk 4,83 / 4,76 aktarılıyor. 50 makale/hekim, payda ve aktarılan benchmark koşulları denetlenecek. | DR4/6: Tablo 2/4; 50 örnek/hekim koşulları; bu konum DR/plan işaretidir, birincil tablo henüz kontrol edilmedi. | pending_S3 |

**DR konu/iddia izi:** Aşağıdakiler yerel raporlardaki konu eşleşmesidir; her satırın bu makaleye birebir atıf yaptığı veya iddiayı doğruladığı varsayılmaz. Yöntem/claim bağlamı S3'te birincil kaynağa bağlanacak.

- `docs/literature/current/Chatgpt Deep Research 6.md:29` — Biyomedikal tam metin → abstract kanıtı
- `docs/literature/current/Claude Deep Research 4.md:31` — 2. Kanıt tablosu (deney düzeyinde)
- `docs/literature/current/DR4_Birlesik_Rapor.md:15` — 1. İki rapor nerede birleşiyor, nerede ayrılıyor?
- `docs/literature/legacy/Claude Deep Research 3.md:298` — 12. Açıklamalı kaynakça ve resmi kaynak bağlantıları

## Yazım için bilimsel kayıt ve deney koşulları

- **Birincil bulgu ve kanıt:** `not_checked_S3`; sonuç/parafraz, PDF+basılı sayfa/bölüm/tablo/şekil ve gerekirse hesap satırı burada tutulacak. DR sayısı yayımlanan sonuç diye taşınmayacak.
- **Deney koşulları:** `not_checked_S3`; gerçek görev/veri sürümü, split ve bağımsız örnek sayısı, checkpoint, girdi/çıktı token bütçesi, adaptasyon/precision, HPO/early stopping/seed ve metrik ayarları ayrılacak. Kaynak belirtmezse ancak okunduktan sonra `not_reported` denecek.
- **Yazar sınırlılığı / bizim çıkarımımız:** Kaynağın kendi kısıtları ve proje koşullarındaki aktarım sınırı ayrı yazılacak; istatistiksel anlamlılık, örneklem, karşılaştırma kontrolleri ve yeniden üretim durumu korunacak. Pilotla yanıtlanacak soru literatürden zorla kapatılmayacak.

## Resmi uygulama / model / veri bağlantıları

- Metadata sayfasında açık bir paper-specific kod/model/veri bağlantısı saptanmadı; tüm yayında bulunmadığı iddia edilmiyor. Tam metinden bağlantı kontrolü S3'te yeniden yapılacak.

**Sonraki kontrol:** S2 için izinli sürüm ve arşiv; S3 için yukarıdaki bilimsel bulgu, koşul ve claim konumları. S0/S1 teslimi bu aşamaları başlatmaz.
