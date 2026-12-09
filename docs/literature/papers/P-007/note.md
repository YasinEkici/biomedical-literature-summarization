# P-007 — A Discourse-Aware Attention Model for Abstractive Summarization of Long Documents

- **Kimlik:** Cohan et al.; 2018; NAACL-HLT 2018, Short Papers, 615–621. Tam başlık/kanonik bibliyografya [registry](../../registry.yaml) içindedir. DOI: 10.18653/v1/N18-2097. Kimlik: `N18-2097`.
- **Doğrulama:** 9 Aralık 2026; `metadata_verified` — yalnız bibliyografik kimlik. Bilimsel bulgu/sayısal claim doğrulaması yapılmadı.
- **Okunacak sürüm:** ACL conference version. İlişkili yayın/sürüm içerikleri eşdeğer kabul edilmez.
- **Metadata kanıtı:** [resmi kayıt 1](https://aclanthology.org/N18-2097/); yalnız bibliyografik alanlar kontrol edildi.
- **Erişim/lisans/arşiv:** `pending`; yerel PDF/HTML arşivi ve hash yok. Resmi sayfada PDF bağlantısı olması indirme/yeniden kullanım izni sayılmaz. Paper, kod, model ve veri koşulları S2/S3'te ayrı kontrol edilir.

## Araştırma sorusu ve proje ilişkisi

Bölüm yapısının PubMed baseline karşılaştırmasındaki etkisi; kaynak/hedef ve benchmark kökeni.

**Projeye aktarım — henüz öneri:** DR4 / legacy DR1: tam makale→abstract ve PubMed benchmark kökeni; bölüm yapısı, veri/ön işleme ve checkpoint çakışması. Hazır benchmark bizim korpusumuz değildir.

**Sınırlılık / aktarım sınırı:** Hazır PubMed benchmark başarısı, yeni Parkinson korpusunda etki büyüklüğü veya ön eğitim çakışmasızlığı göstermez.

## Claim eşleştirmesi — sonuç doğrulaması bekliyor

| Claim ID | Denetlenecek bulgu / yöntem iddiası | Kaynak konumu adayı | Durum |
|---|---|---|---|
| P-007-C01 | DR4'te PubMed ROUGE-2 için 15,37 / 10,22 bölüm-duyarlı model–pointer-generator kıyası aktarılıyor. | DR4 Tablo 3 atfı; veri kurma ve split bölümleri; bu konum DR/plan işaretidir, birincil tablo henüz kontrol edilmedi. | pending_S3 |

**DR konu/iddia izi:** Aşağıdakiler yerel raporlardaki konu eşleşmesidir; her satırın bu makaleye birebir atıf yaptığı veya iddiayı doğruladığı varsayılmaz. Yöntem/claim bağlamı S3'te birincil kaynağa bağlanacak.

- `docs/literature/current/Chatgpt Deep Research 4.md:21` — Kanıt tablosu
- `docs/literature/current/Claude Deep Research 4.md:26` — 2. Kanıt tablosu (deney düzeyinde)
- `docs/literature/current/DR4_Birlesik_Rapor.md:52` — Sınırlı girdide hangi cümlelerin seçildiğine bakmak için dayanak var.
- `docs/literature/legacy/Chatgpt Deep Research 1.md:19` — Yönetici özeti ve görev tanımının kesinleştirilmesi

## Yazım için bilimsel kayıt ve deney koşulları

- **Birincil bulgu ve kanıt:** `not_checked_S3`; sonuç/parafraz, PDF+basılı sayfa/bölüm/tablo/şekil ve gerekirse hesap satırı burada tutulacak. DR sayısı yayımlanan sonuç diye taşınmayacak.
- **Deney koşulları:** `not_checked_S3`; gerçek görev/veri sürümü, split ve bağımsız örnek sayısı, checkpoint, girdi/çıktı token bütçesi, adaptasyon/precision, HPO/early stopping/seed ve metrik ayarları ayrılacak. Kaynak belirtmezse ancak okunduktan sonra `not_reported` denecek.
- **Yazar sınırlılığı / bizim çıkarımımız:** Kaynağın kendi kısıtları ve proje koşullarındaki aktarım sınırı ayrı yazılacak; istatistiksel anlamlılık, örneklem, karşılaştırma kontrolleri ve yeniden üretim durumu korunacak. Pilotla yanıtlanacak soru literatürden zorla kapatılmayacak.

## Resmi uygulama / model / veri bağlantıları

- Metadata sayfasında açık bir paper-specific kod/model/veri bağlantısı saptanmadı; tüm yayında bulunmadığı iddia edilmiyor. Tam metinden bağlantı kontrolü S3'te yeniden yapılacak.

**Sonraki kontrol:** S2 için izinli sürüm ve arşiv; S3 için yukarıdaki bilimsel bulgu, koşul ve claim konumları. S0/S1 teslimi bu aşamaları başlatmaz.
