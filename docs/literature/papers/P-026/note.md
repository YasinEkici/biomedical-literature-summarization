# P-026 — No Unbiased Estimator of the Variance of K-Fold Cross-Validation

- **Kimlik:** Bengio & Grandvalet; 2004; JMLR 5, 1089–1105. Tam başlık/kanonik bibliyografya [registry](../../registry.yaml) içindedir. DOI: resmi metadata sayfasında saptanmadı; uydurulmadı. Kimlik: `JMLR grandvalet04a`.
- **Doğrulama:** 9 Aralık 2026; `metadata_verified` — yalnız bibliyografik kimlik. Bilimsel bulgu/sayısal claim doğrulaması yapılmadı.
- **Okunacak sürüm:** JMLR published version. İlişkili yayın/sürüm içerikleri eşdeğer kabul edilmez.
- **Metadata kanıtı:** [resmi kayıt 1](https://www.jmlr.org/papers/v5/grandvalet04a.html); yalnız bibliyografik alanlar kontrol edildi.
- **Erişim/lisans/arşiv:** `pending`; yerel PDF/HTML arşivi ve hash yok. Resmi sayfada PDF bağlantısı olması indirme/yeniden kullanım izni sayılmaz. Paper, kod, model ve veri koşulları S2/S3'te ayrı kontrol edilir.

## Araştırma sorusu ve proje ilişkisi

Örtüşen K-fold eğitimlerinin varyans tahminine etkisi.

**Projeye aktarım — henüz öneri:** DR6: örtüşen fold eğitimleri ve belirsizlik. 15 fold/seed hücresini bağımsız 15 veri seti veya üç seed'i üç ayrı makale saymama.

**Sınırlılık / aktarım sınırı:** Fold×seed hücreleri bağımsız veri setleri değildir; makale bootstrap CI'si yeniden eğitim belirsizliğinin tümünü kapsamaz.

## Claim eşleştirmesi — sonuç doğrulaması bekliyor

| Claim ID | Denetlenecek bulgu / yöntem iddiası | Kaynak konumu adayı | Durum |
|---|---|---|---|
| P-026-C01 | Örtüşen K-fold eğitimlerinin varyans tahminine etkisi. | Teorem ve varsayımlar; deneysel varyans analizi; bu konum DR/plan işaretidir, birincil tablo henüz kontrol edilmedi. | pending_S3 |

**DR konu/iddia izi:** Aşağıdakiler yerel raporlardaki konu eşleşmesidir; her satırın bu makaleye birebir atıf yaptığı veya iddiayı doğruladığı varsayılmaz. Yöntem/claim bağlamı S3'te birincil kaynağa bağlanacak.

- `docs/literature/current/Claude Deep Research 6.md:206` — 3. Pilot ve ana deney için adım adım plan [T]
- `docs/literature/current/DR6_Birlesik_Rapor.md:77` — 5. Pilot, ana deney ve sonuç tabloları

## Yazım için bilimsel kayıt ve deney koşulları

- **Birincil bulgu ve kanıt:** `not_checked_S3`; sonuç/parafraz, PDF+basılı sayfa/bölüm/tablo/şekil ve gerekirse hesap satırı burada tutulacak. DR sayısı yayımlanan sonuç diye taşınmayacak.
- **Deney koşulları:** `not_checked_S3`; gerçek görev/veri sürümü, split ve bağımsız örnek sayısı, checkpoint, girdi/çıktı token bütçesi, adaptasyon/precision, HPO/early stopping/seed ve metrik ayarları ayrılacak. Kaynak belirtmezse ancak okunduktan sonra `not_reported` denecek.
- **Yazar sınırlılığı / bizim çıkarımımız:** Kaynağın kendi kısıtları ve proje koşullarındaki aktarım sınırı ayrı yazılacak; istatistiksel anlamlılık, örneklem, karşılaştırma kontrolleri ve yeniden üretim durumu korunacak. Pilotla yanıtlanacak soru literatürden zorla kapatılmayacak.

## Resmi uygulama / model / veri bağlantıları

- Metadata sayfasında açık bir paper-specific kod/model/veri bağlantısı saptanmadı; tüm yayında bulunmadığı iddia edilmiyor. Tam metinden bağlantı kontrolü S3'te yeniden yapılacak.

**Sonraki kontrol:** S2 için izinli sürüm ve arşiv; S3 için yukarıdaki bilimsel bulgu, koşul ve claim konumları. S0/S1 teslimi bu aşamaları başlatmaz.
