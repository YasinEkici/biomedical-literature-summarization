# P-014 — Parameter-Efficient Fine-Tuning for Medical Text Summarization: A Comparative Study of Lora, Prompt Tuning, and Full Fine-Tuning

- **Kimlik:** Shernazarov, Svitsov & Shi; 2026; arXiv preprint; related CS & IT 16(06), 1–9. Tam başlık/kanonik bibliyografya [registry](../../registry.yaml) içindedir. DOI: 10.48550/arXiv.2603.21970. Kimlik: `arXiv:2603.21970`.
- **Doğrulama:** 9 Aralık 2026; `metadata_verified` — yalnız bibliyografik kimlik. Bilimsel bulgu/sayısal claim doğrulaması yapılmadı.
- **Okunacak sürüm:** arXiv:2603.21970v1; 2026-03-23. İlişkili yayın/sürüm içerikleri eşdeğer kabul edilmez.
- **Metadata kanıtı:** [resmi kayıt 1](https://arxiv.org/abs/2603.21970); yalnız bibliyografik alanlar kontrol edildi.
- **Erişim/lisans/arşiv:** `pending`; yerel PDF/HTML arşivi ve hash yok. Resmi sayfada PDF bağlantısı olması indirme/yeniden kullanım izni sayılmaz. Paper, kod, model ve veri koşulları S2/S3'te ayrı kontrol edilir.

## Araştırma sorusu ve proje ilişkisi

Aynı FLAN-T5-base üzerinde LoRA/full FT ROUGE kıyası ve ayar adaleti.

**Projeye aktarım — henüz öneri:** DR4'teki doğrudan FLAN-T5/PubMed kıyası. ArXiv ile sayfada belirtilen yayıncı DOI/sürümünü ayır; 512-token truncation, veri miktarı, seed ve iki yöntemin HPO bütçesini denetle.

**Sınırlılık / aktarım sınırı:** DR'de aktarılan skorlar henüz doğrulanmadı; veri, truncation ve HPO bütçeleri farklı olabilir. ArXiv kaydı ilişkili yayıncı DOI'si bildiriyor.

## Claim eşleştirmesi — sonuç doğrulaması bekliyor

| Claim ID | Denetlenecek bulgu / yöntem iddiası | Kaynak konumu adayı | Durum |
|---|---|---|---|
| P-014-C01 | DR4'te FLAN-T5-base LoRA 41,91 / full FT 38,65 ROUGE-1 aktarılıyor; 512-token girdi, veri miktarı ve tuning bütçesiyle birlikte denetlenecek. | DR4: yöntem ve Tablo 1–3; 41,91/38,65 R1 iddiası; bu konum DR/plan işaretidir, birincil tablo henüz kontrol edilmedi. | pending_S3 |

**DR konu/iddia izi:** Aşağıdakiler yerel raporlardaki konu eşleşmesidir; her satırın bu makaleye birebir atıf yaptığı veya iddiayı doğruladığı varsayılmaz. Yöntem/claim bağlamı S3'te birincil kaynağa bağlanacak.

- `docs/literature/current/Chatgpt Deep Research 5.md:36` — Deneysel kanıt tablosu
- `docs/literature/current/Claude Deep Research 4.md:33` — 2. Kanıt tablosu (deney düzeyinde)
- `docs/literature/current/DR4_Birlesik_Rapor.md:14` — 1. İki rapor nerede birleşiyor, nerede ayrılıyor?
- `docs/literature/legacy/Claude Deep Research 1.md:181` — 6.1 Özetlemeye özgü ve biyomedikal kanıt

## Yazım için bilimsel kayıt ve deney koşulları

- **Birincil bulgu ve kanıt:** `not_checked_S3`; sonuç/parafraz, PDF+basılı sayfa/bölüm/tablo/şekil ve gerekirse hesap satırı burada tutulacak. DR sayısı yayımlanan sonuç diye taşınmayacak.
- **Deney koşulları:** `not_checked_S3`; gerçek görev/veri sürümü, split ve bağımsız örnek sayısı, checkpoint, girdi/çıktı token bütçesi, adaptasyon/precision, HPO/early stopping/seed ve metrik ayarları ayrılacak. Kaynak belirtmezse ancak okunduktan sonra `not_reported` denecek.
- **Yazar sınırlılığı / bizim çıkarımımız:** Kaynağın kendi kısıtları ve proje koşullarındaki aktarım sınırı ayrı yazılacak; istatistiksel anlamlılık, örneklem, karşılaştırma kontrolleri ve yeniden üretim durumu korunacak. Pilotla yanıtlanacak soru literatürden zorla kapatılmayacak.

## Resmi uygulama / model / veri bağlantıları

- [ArXiv sayfasından izlenen yazar kodu](https://github.com/eracoding/llm-medical-summarization); içerik/weights indirilmedi, kod çalıştırılmadı.

**Sonraki kontrol:** S2 için izinli sürüm ve arşiv; S3 için yukarıdaki bilimsel bulgu, koşul ve claim konumları. S0/S1 teslimi bu aşamaları başlatmaz.
