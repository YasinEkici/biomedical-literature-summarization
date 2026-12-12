# P-033 — L27 / P2

- **Kimlik:** Liyan Tang, Philippe Laban & Greg Durrett; 2024; EMNLP 2024, 8818–8847. Tam başlık/kanonik bibliyografya [registry](../../../registry.yaml) içindedir. DOI: 10.18653/v1/2024.emnlp-main.499. Kimlik: `2024.emnlp-main.499`.
- **Doğrulama:** 9 Aralık 2026; `metadata_verified` — yalnız bibliyografik kimlik. İlk aşamada bilimsel doğrulama yapılmadı. S4 güncellemesi aşağıda.
- **Okunacak sürüm:** ACL published version. İlişkili yayın/sürüm içerikleri eşdeğer kabul edilmez.
- **Metadata kanıtı:** [resmi kayıt 1](https://aclanthology.org/2024.emnlp-main.499/).
- **Erişim/lisans/arşiv — S1 tarihsel ön kontrolü:** O aşamada pending idi; güncel S2 dosyası/hash ve izin sonucu registry ile aşağıdaki kayıttadır. Resmi sayfada PDF bağlantısı olması indirme/yeniden kullanım izni sayılmaz. Paper, kod, model ve veri koşulları S2/S3'te ayrı kontrol edilir.

## Araştırma sorusu ve proje ilişkisi

Kaynak-grounded claim denetiminin uzun bilimsel gövdeye uygulanabilirliği ve karışan kanıt riski.

**Projeye aktarım — henüz öneri:** Araştırmacının istediği P2 ayrıntılı factuality alternatifi; S3'te yöntem/koşul/sınırlılık incelenecek, araç çalıştırılmayacak.

**Sınırlılık / aktarım sınırı:** Tek P2 ayrıntılı factuality alternatifi olarak seçildi; birden fazla araç uygulaması zorunlu değil. Genel grounding sonuçları uzun biyomedikal gövdede hazır doğruluk garantisi değildir.

## Claim eşleştirmesi — sonuç doğrulaması bekliyor

| Claim ID | Denetlenecek bulgu / yöntem iddiası | Kaynak konumu adayı | Durum |
|---|---|---|---|
| P-033-C01 | Kaynak-grounded claim denetiminin uzun bilimsel gövdeye uygulanabilirliği ve karışan kanıt riski. | S3: yöntem, LLM-AggreFact deneyleri, model/input sınırlılıkları ve lisansları; Plan 004 S4 kapsamında aşağıdaki dar bulgu kontrol edildi. | partial_claims_verified |

**DR konu/iddia izi:** Aşağıdakiler yerel raporlardaki konu eşleşmesidir; her satırın bu makaleye birebir atıf yaptığı veya iddiayı doğruladığı varsayılmaz. Yöntem/claim bağlamı S3'te birincil kaynağa bağlanacak.

- `docs/literature/current/Claude Deep Research 6.md:19` — Proje için seçilen ölçüm seti
- `docs/literature/legacy/Chatgpt Deep Research 2.md:68` — Metric comparison

## Yazım için bilimsel kayıt ve deney koşulları

- **Birincil bulgu ve kanıt:** `not_checked_S3`; sonuç/parafraz, PDF+basılı sayfa/bölüm/tablo/şekil ve gerekirse hesap satırı burada tutulacak. DR sayısı yayımlanan sonuç diye taşınmayacak.
- **Deney koşulları:** `not_checked_S3`; gerçek görev/veri sürümü, split ve bağımsız örnek sayısı, checkpoint, girdi/çıktı token bütçesi, adaptasyon/precision, HPO/early stopping/seed ve metrik ayarları ayrılacak. Kaynak belirtmezse ancak okunduktan sonra `not_reported` denecek.
- **Yazar sınırlılığı / bizim çıkarımımız:** Kaynağın kendi kısıtları ve proje koşullarındaki aktarım sınırı ayrı yazılacak; istatistiksel anlamlılık, örneklem, karşılaştırma kontrolleri ve yeniden üretim durumu korunacak. Pilotla yanıtlanacak soru literatürden zorla kapatılmayacak.

## Resmi uygulama / model / veri bağlantıları

- [Yazar proje sayfası; yalnız metadata](https://github.com/Liyan06/MiniCheck); içerik/weights indirilmedi, kod çalıştırılmadı.

**P2 seçimi:** MiniCheck claim–grounding dokümanı ilişkisini ele aldığı ve yazar kod/model kaynakları sunduğu için ayrıntılı literatür incelemesine alındı. [AlignScore](https://aclanthology.org/2023.acl-long.634/) ve [QAFactEval](https://aclanthology.org/2022.naacl-main.187/) resmi kimlik sayfaları karşılaştırma için kontrol edildi; bu ikisi şimdilik koşullu alternatif. Uzun gövdede pencere/aggregation, claim bölme, threshold, sayısal/negasyon/atıf hataları, bağımsız kanıt erişimi ve paper/code/model lisansları S3 ayrıntılı kontrolünün parçası. Bu aşamada ne performans üstünlüğü ne uygulanacak metric kararı var; birden çok araç uygulaması zorunlu değil.

**Sonraki kontrol:** S2 için izinli sürüm ve arşiv; S3 için yukarıdaki bilimsel bulgu, koşul ve claim konumları. S0/S1 teslimi bu aşamaları başlatmaz.

## S0–S1 kaynak–claim–karar bağı

- **Soru/karar:** RQ-EVAL; D-009, D-012. Kalan kapsam açık; bibliyografik kimlik, bilimsel bulgunun onayı değildir.
- **Erişim ön kontrolü:** Existing f07a3cc official metadata sources retained; no local full-text; exact permissions pending S2. Erişim/izin bilinmeyenleri unavailable veya uygun sayılmadı.
- **Ayrıntılı P2 inceleme:** MiniCheck literatür alternatifi; AlignScore/QAFactEval koşullu. Pencere/aggregation, claim segmentasyonu, negasyon/sayı/atıf hataları, retrieval ve lisans S3’te; birden çok metric uygulama yükü yok.

## S2 yerel arşiv ve kimlik kontrolü

- **Tam metin:** [Tang-2024-MiniCheck-snapshot.pdf](Tang-2024-MiniCheck-snapshot.pdf); metadata/hash/yol/izin kaydı registry'dedir.
- **Edinim:** Önceki otomatik arşiv; tekrar indirilmedi, özgün erişim/provenance alanları korundu.
- **Kimlik/sürüm:** PDF layout/version examined; exact revision unconfirmed. Başlık ve yazarlar ön sayfalardan eşleştirildi; DOI varsa kontrol edildi.
- **İzin sınırı:** No paper-specific reuse license concluded from public availability; keep local only. Okuma/yerel referans saklama ile eğitimde yeniden kullanım ayrı; eğitim izni çıkarılmadı.
- **Kapsam:** Dosya okunabilirliği ve kimlik/bütünlük doğrulaması; deneysel sonuç/claim kontrolü S3'te pending kalır.

## Plan 004 S4 · 12 Aralık 2026

MiniCheck, Tablo 2 (PDF 7). LLM-AGGREFACT testinde veri setine özgü eşik ayarlamadan MiniCheck-FT5 için ortalama balanced accuracy 74,7. Parkinson JATS metinlerinin tamamı veya klinik karar doğruluğu için kanıt sunmaz. Kaynak pasajını bulan katmanı ayrıca denetlemek koşuluyla yardımcı iddia kontrol adayı. Diğer bilimsel iddialar açık.
