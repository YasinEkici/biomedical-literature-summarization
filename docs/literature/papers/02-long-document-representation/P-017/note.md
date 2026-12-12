# P-017 — L11 / P1

- **Kimlik:** Zhang et al.; 2022; ACL 2022, 1592–1604. Tam başlık/kanonik bibliyografya [registry](../../../registry.yaml) içindedir. DOI: 10.18653/v1/2022.acl-long.112. Kimlik: `2022.acl-long.112`.
- **Doğrulama:** 9 Aralık 2026; `metadata_verified` — yalnız bibliyografik kimlik. Bilimsel bulgu/sayısal claim doğrulaması yapılmadı.
- **Okunacak sürüm:** ACL published version; related arXiv:2110.10150. İlişkili yayın/sürüm içerikleri eşdeğer kabul edilmez.
- **Metadata kanıtı:** [resmi kayıt 1](https://aclanthology.org/2022.acl-long.112/).
- **Erişim/lisans/arşiv — S1 tarihsel ön kontrolü:** O aşamada pending idi; güncel S2 dosyası/hash ve izin sonucu registry ile aşağıdaki kayıttadır. Resmi sayfada PDF bağlantısı olması indirme/yeniden kullanım izni sayılmaz. Paper, kod, model ve veri koşulları S2/S3'te ayrı kontrol edilir.

## Araştırma sorusu ve proje ilişkisi

Hiyerarşik özetleme ve parçaya hedef eşleme; tüm hedefi kopyalama ablation'ının görevi.

**Projeye aktarım — henüz öneri:** DR5: chunking/hiyerarşi, hedef eşleme ve ara özet kaybı. AMI gibi komşu görev ablation'ı PubMed sonucu sayılmaz.

**Sınırlılık / aktarım sınırı:** Toplantı/diyalog/gov raporu bulguları biyomedikal sonuç değildir; chunk sayısı bağımsız makale sayısını artırmaz.

## Claim eşleştirmesi — sonuç doğrulaması bekliyor

| Claim ID | Denetlenecek bulgu / yöntem iddiası | Kaynak konumu adayı | Durum |
|---|---|---|---|
| P-017-C01 | Hiyerarşik özetleme ve parçaya hedef eşleme; tüm hedefi kopyalama ablation'ının görevi. | DR5: AMI ablation tablosu ve aşama eğitim akışı; bu konum DR/plan işaretidir, birincil tablo henüz kontrol edilmedi. | pending_S3 |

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

## S0–S1 kaynak–claim–karar bağı

- **Soru/karar:** RQ-REP; D-005, D-009, D-012. Claim tablosundaki sorular pending_S3; bibliyografik kimlik, bilimsel bulgunun onayı değildir.
- **Erişim ön kontrolü:** Existing f07a3cc official metadata sources retained; no local full-text; exact permissions pending S2. Erişim/izin bilinmeyenleri unavailable veya uygun sayılmadı.

## S2 yerel arşiv ve kimlik kontrolü

- **Tam metin:** [Zhang-2022-SummN-snapshot.pdf](Zhang-2022-SummN-snapshot.pdf); metadata/hash/yol/izin kaydı registry'dedir.
- **Edinim:** Önceki otomatik arşiv; tekrar indirilmedi, özgün erişim/provenance alanları korundu.
- **Kimlik/sürüm:** PDF layout/version examined; exact revision unconfirmed. Başlık ve yazarlar ön sayfalardan eşleştirildi; DOI varsa kontrol edildi.
- **İzin sınırı:** No paper-specific reuse license concluded from public availability; keep local only. Okuma/yerel referans saklama ile eğitimde yeniden kullanım ayrı; eğitim izni çıkarılmadı.
- **Kapsam:** Dosya okunabilirliği ve kimlik/bütünlük doğrulaması; deneysel sonuç/claim kontrolü S3'te pending kalır.

## Plan 004 öncesi hedefli doğrulama — 11 Aralık 2026

- **Claim:** `P-017-C02` — yalnız aşağıdaki dar bulgu doğrulandı; önceki geniş `pending_S3` soruları ve ilgisiz deneyler kapanmaz (D-014).
- **Birincil kanıt:** [kaynak](https://aclanthology.org/2022.acl-long.112.pdf); **konum:** §3.1–3.3; §5.5 Tablo 7, PDF s.8 / basılı s.1599. Yayın/teknik kart sürümleri birbirinin yerine geçirilmez.
- **Kaynağın bulgusu:** Çok aşamalı split-then-summarize sistemi ara özetlerden son özeti üretir. AMI ablation: stage 2 çıkarılınca R1=48.21; stage 2 ve target segmentation birlikte çıkarılıp hedef her parçaya kopyalanınca 46.24. İlgili deney toplantı verisindedir; bilimsel PubMed abstract deneyi değildir.
- **Proje çıkarımı / sınanmamış hipotez:** Plan 004 yalnız inference hiyerarşisini maliyet/kanıt kaybıyla keşfeder; SummN eğitim replikasyonu değildir. Bütün author abstract her chunk için eğitim hedefi yapılmaz. Kaynak ve hedef eşleme gerekirse sonraki planda yalnız train fold içinde yapılır.
- **Bağlantı:** Plan 004 taslağı; D-005/D-012/D-014/D-016/D-017, C-003. Projede model/selector indirmesi veya deney yapılmadı.
