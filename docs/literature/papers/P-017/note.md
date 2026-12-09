# P-017 — Summ^N: A Multi-Stage Summarization Framework for Long Input Dialogues and Documents

- **Kimlik:** Zhang et al.; 2022; ACL 2022, 1592–1604. Tam başlık/kanonik bibliyografya [registry](../../registry.yaml) içindedir. DOI: 10.18653/v1/2022.acl-long.112. Kimlik: `2022.acl-long.112`.
- **Doğrulama:** 9 Aralık 2026; `metadata_verified` — yalnız bibliyografik kimlik. Bilimsel bulgu/sayısal claim doğrulaması yapılmadı.
- **Okunacak sürüm:** ACL published version; related arXiv:2110.10150. İlişkili yayın/sürüm içerikleri eşdeğer kabul edilmez.
- **Metadata kanıtı:** [resmi kayıt 1](https://aclanthology.org/2022.acl-long.112/); yalnız bibliyografik alanlar kontrol edildi.
- **Erişim/lisans/arşiv:** `pending`; yerel PDF/HTML arşivi ve hash yok. Resmi sayfada PDF bağlantısı olması indirme/yeniden kullanım izni sayılmaz. Paper, kod, model ve veri koşulları S2/S3'te ayrı kontrol edilir.

## Araştırma sorusu ve proje ilişkisi

Hiyerarşik özetleme ve parçaya hedef eşleme; tüm hedefi kopyalama ablation'ının görevi.

**Projeye aktarım — henüz öneri:** DR5: chunking/hiyerarşi, hedef eşleme ve ara özet kaybı. AMI gibi komşu görev ablation'ı PubMed sonucu sayılmaz.

**Sınırlılık / aktarım sınırı:** Toplantı/diyalog/gov raporu bulguları biyomedikal sonuç değildir; chunk sayısı bağımsız makale sayısını artırmaz.

## Claim eşleştirmesi — sonuç doğrulaması bekliyor

| Claim ID | Denetlenecek bulgu / yöntem iddiası | Kaynak konumu adayı | Durum |
|---|---|---|---|
| P-017-C01 | DR5'te AMI ablation'ında hedef eşleme 48,21 / tüm hedefi parçalara kopyalama 46,24 ROUGE-1 aktarılıyor; bunun PubMed sonucu olmadığı denetlenecek. | DR5: AMI ablation tablosu ve aşama eğitim akışı; bu konum DR/plan işaretidir, birincil tablo henüz kontrol edilmedi. | pending_S3 |

**DR konu/iddia izi:** Aşağıdakiler yerel raporlardaki konu eşleşmesidir; her satırın bu makaleye birebir atıf yaptığı veya iddiayı doğruladığı varsayılmaz. Yöntem/claim bağlamı S3'te birincil kaynağa bağlanacak.

- `docs/literature/current/Claude Deep Research 5.md:48` — 2. Deneysel kanıt tablosu
- `docs/literature/current/DR5_Birlesik_Rapor.md:36` — 2. Özgün deneylerin kontrolü

## Yazım için bilimsel kayıt ve deney koşulları

- **Birincil bulgu ve kanıt:** `not_checked_S3`; sonuç/parafraz, PDF+basılı sayfa/bölüm/tablo/şekil ve gerekirse hesap satırı burada tutulacak. DR sayısı yayımlanan sonuç diye taşınmayacak.
- **Deney koşulları:** `not_checked_S3`; gerçek görev/veri sürümü, split ve bağımsız örnek sayısı, checkpoint, girdi/çıktı token bütçesi, adaptasyon/precision, HPO/early stopping/seed ve metrik ayarları ayrılacak. Kaynak belirtmezse ancak okunduktan sonra `not_reported` denecek.
- **Yazar sınırlılığı / bizim çıkarımımız:** Kaynağın kendi kısıtları ve proje koşullarındaki aktarım sınırı ayrı yazılacak; istatistiksel anlamlılık, örneklem, karşılaştırma kontrolleri ve yeniden üretim durumu korunacak. Pilotla yanıtlanacak soru literatürden zorla kapatılmayacak.

## Resmi uygulama / model / veri bağlantıları

- [Makale abstract'ında yayımlanan kod/veri bağlantısı](https://github.com/psunlpgroup/Summ-N); içerik/weights indirilmedi, kod çalıştırılmadı.

**Sonraki kontrol:** S2 için izinli sürüm ve arşiv; S3 için yukarıdaki bilimsel bulgu, koşul ve claim konumları. S0/S1 teslimi bu aşamaları başlatmaz.
