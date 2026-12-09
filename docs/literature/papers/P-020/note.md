# P-020 — BERTScore: Evaluating Text Generation with BERT

- **Kimlik:** Zhang, Kishore, Wu, Weinberger & Artzi; 2020; arXiv preprint; comments: ICLR 2020. Tam başlık/kanonik bibliyografya [registry](../../registry.yaml) içindedir. DOI: 10.48550/arXiv.1904.09675. Kimlik: `arXiv:1904.09675`.
- **Doğrulama:** 9 Aralık 2026; `metadata_verified` — yalnız bibliyografik kimlik. Bilimsel bulgu/sayısal claim doğrulaması yapılmadı.
- **Okunacak sürüm:** arXiv:1904.09675v3; 2020-02-24. İlişkili yayın/sürüm içerikleri eşdeğer kabul edilmez.
- **Metadata kanıtı:** [resmi kayıt 1](https://arxiv.org/abs/1904.09675); [resmi kayıt 2](https://openreview.net/forum?id=SkeHuCVFDr). OpenReview bağlantıları varsa sayfa tarayıcı doğrulamasında durdu; o yayının arXiv kimliği ayrı doğrulandı.
- **Erişim/lisans/arşiv:** `pending`; yerel PDF/HTML arşivi ve hash yok. Resmi sayfada PDF bağlantısı olması indirme/yeniden kullanım izni sayılmaz. Paper, kod, model ve veri koşulları S2/S3'te ayrı kontrol edilir.

## Araştırma sorusu ve proje ilişkisi

Embedding benzerliği, IDF/rescaling ve model katmanı/uzunluk ayarlarının kapsamı.

**Projeye aktarım — henüz öneri:** Legacy DR2 / DR6: referans benzerliği, checkpoint, IDF/rescaling ve uzun metin sınırları; tıbbi doğruluk ölçüsü olduğu varsayılmaz.

**Sınırlılık / aktarım sınırı:** BERTScore tıbbi doğruluk metriği değildir; OpenReview tarayıcı doğrulaması nedeniyle yayın tam metni karşılaştırılmadı.

## Claim eşleştirmesi — sonuç doğrulaması bekliyor

| Claim ID | Denetlenecek bulgu / yöntem iddiası | Kaynak konumu adayı | Durum |
|---|---|---|---|
| P-020-C01 | Embedding benzerliği, IDF/rescaling ve model katmanı/uzunluk ayarlarının kapsamı. | Metric tanımı, checkpoint/ayarları ve insan korelasyonu koşulları; bu konum DR/plan işaretidir, birincil tablo henüz kontrol edilmedi. | pending_S3 |

**DR konu/iddia izi:** Aşağıdakiler yerel raporlardaki konu eşleşmesidir; her satırın bu makaleye birebir atıf yaptığı veya iddiayı doğruladığı varsayılmaz. Yöntem/claim bağlamı S3'te birincil kaynağa bağlanacak.

- `docs/literature/current/Chatgpt Deep Research 4.md:24` — Kanıt tablosu
- `docs/literature/current/Claude Deep Research 4.md:32` — 2. Kanıt tablosu (deney düzeyinde)
- `docs/literature/current/DR4_Birlesik_Rapor.md:48` — Büyük model daha akıcı yazabilir ve aynı anda daha fazla ana bilgi atlayabilir.
- `docs/literature/legacy/Chatgpt Deep Research 1.md:188` — Output-length fairness

## Yazım için bilimsel kayıt ve deney koşulları

- **Birincil bulgu ve kanıt:** `not_checked_S3`; sonuç/parafraz, PDF+basılı sayfa/bölüm/tablo/şekil ve gerekirse hesap satırı burada tutulacak. DR sayısı yayımlanan sonuç diye taşınmayacak.
- **Deney koşulları:** `not_checked_S3`; gerçek görev/veri sürümü, split ve bağımsız örnek sayısı, checkpoint, girdi/çıktı token bütçesi, adaptasyon/precision, HPO/early stopping/seed ve metrik ayarları ayrılacak. Kaynak belirtmezse ancak okunduktan sonra `not_reported` denecek.
- **Yazar sınırlılığı / bizim çıkarımımız:** Kaynağın kendi kısıtları ve proje koşullarındaki aktarım sınırı ayrı yazılacak; istatistiksel anlamlılık, örneklem, karşılaştırma kontrolleri ve yeniden üretim durumu korunacak. Pilotla yanıtlanacak soru literatürden zorla kapatılmayacak.

## Resmi uygulama / model / veri bağlantıları

- [ArXiv kod bağlantısının kanonik adresi; metadata kontrolü](https://github.com/Tiiiger/bert_score); içerik/weights indirilmedi, kod çalıştırılmadı.

**Sonraki kontrol:** S2 için izinli sürüm ve arşiv; S3 için yukarıdaki bilimsel bulgu, koşul ve claim konumları. S0/S1 teslimi bu aşamaları başlatmaz.
