# P-013 — L07 / P1

- **Kimlik:** Hu et al.; 2021; arXiv preprint; related ICLR 2022 record. Tam başlık/kanonik bibliyografya [registry](../../../registry.yaml) içindedir. DOI: 10.48550/arXiv.2106.09685. Kimlik: `arXiv:2106.09685`.
- **Doğrulama:** 9 Aralık 2026; `metadata_verified` — yalnız bibliyografik kimlik. Bilimsel bulgu/sayısal claim doğrulaması yapılmadı.
- **Okunacak sürüm:** arXiv:2106.09685v2; 2021-10-16. İlişkili yayın/sürüm içerikleri eşdeğer kabul edilmez.
- **Metadata kanıtı:** [resmi kayıt 1](https://arxiv.org/abs/2106.09685); [resmi kayıt 2](https://openreview.net/forum?id=nZeVKeeFYf9).
- **Erişim/lisans/arşiv — S1 tarihsel ön kontrolü:** O aşamada pending idi; güncel S2 dosyası/hash ve izin sonucu registry ile aşağıdaki kayıttadır. Resmi sayfada PDF bağlantısı olması indirme/yeniden kullanım izni sayılmaz. Paper, kod, model ve veri koşulları S2/S3'te ayrı kontrol edilir.

## Araştırma sorusu ve proje ilişkisi

Low-rank adaptasyonun full FT karşısındaki parametre, bellek ve kalite koşulları.

**Projeye aktarım — henüz öneri:** DR4 / legacy DR1: adaptasyon mekanizması ve parametre/bellek karşılaştırması; biyomedikal düşük-veri üstünlüğü garantisi değildir.

**Sınırlılık / aktarım sınırı:** Genel görevlerde LoRA sonucu biyomedikal küçük-veri üstünlüğü değildir; ICLR kaydının tam sürüm karşılaştırması erişim engeli nedeniyle bekliyor.

## Claim eşleştirmesi — sonuç doğrulaması bekliyor

| Claim ID | Denetlenecek bulgu / yöntem iddiası | Kaynak konumu adayı | Durum |
|---|---|---|---|
| P-013-C01 | Low-rank adaptasyonun full FT karşısındaki parametre, bellek ve kalite koşulları. | Adaptasyon yöntemi ve karşılaştırma tabloları; bu konum DR/plan işaretidir, birincil tablo henüz kontrol edilmedi. | pending_S3 |

**DR konu/iddia izi:** Aşağıdakiler yerel raporlardaki konu eşleşmesidir; her satırın bu makaleye birebir atıf yaptığı veya iddiayı doğruladığı varsayılmaz. Yöntem/claim bağlamı S3'te birincil kaynağa bağlanacak.

- `docs/literature/current/Chatgpt Deep Research 4.md:25` — Kanıt tablosu
- `docs/literature/current/Chatgpt Deep Research 5.md:99` — Hesap bütçesi ve düşük veri koşuluna aktarım
- `docs/literature/current/Chatgpt Deep Research 6.md:211` — Son protokol, iş yükü ve açık belirsizlikler
- `docs/literature/legacy/Chatgpt Deep Research 1.md:127` — Abstractive modeller

## Yazım için bilimsel kayıt ve deney koşulları

- **Birincil bulgu ve kanıt:** `not_checked_S3`; sonuç/parafraz, PDF+basılı sayfa/bölüm/tablo/şekil ve gerekirse hesap satırı burada tutulacak. DR sayısı yayımlanan sonuç diye taşınmayacak.
- **Deney koşulları:** `not_checked_S3`; gerçek görev/veri sürümü, split ve bağımsız örnek sayısı, checkpoint, girdi/çıktı token bütçesi, adaptasyon/precision, HPO/early stopping/seed ve metrik ayarları ayrılacak. Kaynak belirtmezse ancak okunduktan sonra `not_reported` denecek.
- **Yazar sınırlılığı / bizim çıkarımımız:** Kaynağın kendi kısıtları ve proje koşullarındaki aktarım sınırı ayrı yazılacak; istatistiksel anlamlılık, örneklem, karşılaştırma kontrolleri ve yeniden üretim durumu korunacak. Pilotla yanıtlanacak soru literatürden zorla kapatılmayacak.

## Resmi uygulama / model / veri bağlantıları

- Metadata sayfasında açık bir paper-specific kod/model/veri bağlantısı saptanmadı; tüm yayında bulunmadığı iddia edilmiyor. Tam metinden bağlantı kontrolü S3'te yeniden yapılacak.

**Sonraki kontrol:** S2 için izinli sürüm ve arşiv; S3 için yukarıdaki bilimsel bulgu, koşul ve claim konumları. S0/S1 teslimi bu aşamaları başlatmaz.

## S0–S1 kaynak–claim–karar bağı

- **Soru/karar:** RQ-MODEL; D-005, D-006, D-012. Claim tablosundaki sorular pending_S3; bibliyografik kimlik, bilimsel bulgunun onayı değildir.
- **Erişim ön kontrolü:** Existing f07a3cc official metadata sources retained; no local full-text; exact permissions pending S2. Erişim/izin bilinmeyenleri unavailable veya uygun sayılmadı.

## S2 yerel arşiv ve kimlik kontrolü

- **Tam metin:** [Hu-2021-LoRA-arxiv-v2.pdf](Hu-2021-LoRA-arxiv-v2.pdf); metadata/hash/yol/izin kaydı registry'dedir.
- **Edinim:** Önceki otomatik arşiv; tekrar indirilmedi, özgün erişim/provenance alanları korundu.
- **Kimlik/sürüm:** arXiv 2106.09685v2; journal-equivalence unverified. Başlık ve yazarlar ön sayfalardan eşleştirildi; DOI varsa kontrol edildi.
- **İzin sınırı:** No paper-specific reuse license concluded from public availability; keep local only. Okuma/yerel referans saklama ile eğitimde yeniden kullanım ayrı; eğitim izni çıkarılmadı.
- **Kapsam:** Dosya okunabilirliği ve kimlik/bütünlük doğrulaması; deneysel sonuç/claim kontrolü S3'te pending kalır.

## 007 · 16 Aralık 2026 · Sınırlı pasaj doğrulaması

Sabit ağırlıklara düşük ranklı güncelleme. E2E veri→metin yaklaşık 42.000/4.600/4.600, GPT-2 M/L, yapılandırılmış girdi. Ortak uzunluk sabitlenmedi. PDF s.7 Tablo 3 ve s.18 E2E. GPT-2 L tam 774,03M, LoRA 0,77M eğitilebilir parametre. BLEU 68,5/70,4.

Uygulama sınırı ve karşılaştırma sınıfı [matrisin P-013 satırında](../../../../reporting/LITERATURE_COMPARISON_MATRIX.md). Bu not yalnız yukarıdaki pasajı doğrular. Diğer açık incelemeler korunur.
