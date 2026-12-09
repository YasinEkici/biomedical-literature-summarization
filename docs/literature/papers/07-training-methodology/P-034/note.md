# P-034 — L28 / P2

- **Kimlik:** Lutz Prechelt; 1998; Neural Networks: Tricks of the Trade, LNCS 1524, 55–69. Tam başlık/kanonik bibliyografya [registry](../../../registry.yaml) içindedir. DOI: 10.1007/3-540-49430-8_3. Kimlik: `DOI:10.1007/3-540-49430-8_3`.
- **Doğrulama:** 9 Aralık 2026; `metadata_verified` — yalnız bibliyografik kimlik. Bilimsel bulgu/sayısal claim doğrulaması yapılmadı.
- **Okunacak sürüm:** 1998 print chapter; publisher online date 2002; KIT repository copy. İlişkili yayın/sürüm içerikleri eşdeğer kabul edilmez.
- **Metadata kanıtı:** [resmi kayıt 1](https://link.springer.com/chapter/10.1007/3-540-49430-8_3); [resmi kayıt 2](https://publikationen.bibliothek.kit.edu/7498).
- **Erişim/lisans/arşiv — S1 tarihsel ön kontrolü:** O aşamada pending idi; güncel S2 dosyası/hash ve izin sonucu registry ile aşağıdaki kayıttadır. Resmi sayfada PDF bağlantısı olması indirme/yeniden kullanım izni sayılmaz. Paper, kod, model ve veri koşulları S2/S3'te ayrı kontrol edilir.

## Araştırma sorusu ve proje ilişkisi

Validation early stopping ölçütünün zaman/genelleme ödünleşimi.

**Projeye aktarım — henüz öneri:** D-005 early stopping dayanağı; önceki P2 aday korundu ve kapsamlı bibliyografik listeye alındı.

**Sınırlılık / aktarım sınırı:** 1998 print ile 2002 online tarihleri ayrı; KIT 10.5445/IR/7498 kopyası ayrı çalışma değildir. Genel MLP sonucu T5 için optimum patience vermez.

## Claim eşleştirmesi — sonuç doğrulaması bekliyor

| Claim ID | Denetlenecek bulgu / yöntem iddiası | Kaynak konumu adayı | Durum |
|---|---|---|---|
| P-034-C01 | Validation early stopping ölçütünün zaman/genelleme ödünleşimi. | S3: stopping criteria ve deney koşulları; bu konum DR/plan işaretidir, birincil tablo henüz kontrol edilmedi. | pending_S3 |

**DR konu/iddia izi:** Aşağıdakiler yerel raporlardaki konu eşleşmesidir; her satırın bu makaleye birebir atıf yaptığı veya iddiayı doğruladığı varsayılmaz. Yöntem/claim bağlamı S3'te birincil kaynağa bağlanacak.

- `docs/literature/legacy/Chatgpt Deep Research 1.md:151` — Full fine-tuning ve LoRA kanıtı

## Yazım için bilimsel kayıt ve deney koşulları

- **Birincil bulgu ve kanıt:** `not_checked_S3`; sonuç/parafraz, PDF+basılı sayfa/bölüm/tablo/şekil ve gerekirse hesap satırı burada tutulacak. DR sayısı yayımlanan sonuç diye taşınmayacak.
- **Deney koşulları:** `not_checked_S3`; gerçek görev/veri sürümü, split ve bağımsız örnek sayısı, checkpoint, girdi/çıktı token bütçesi, adaptasyon/precision, HPO/early stopping/seed ve metrik ayarları ayrılacak. Kaynak belirtmezse ancak okunduktan sonra `not_reported` denecek.
- **Yazar sınırlılığı / bizim çıkarımımız:** Kaynağın kendi kısıtları ve proje koşullarındaki aktarım sınırı ayrı yazılacak; istatistiksel anlamlılık, örneklem, karşılaştırma kontrolleri ve yeniden üretim durumu korunacak. Pilotla yanıtlanacak soru literatürden zorla kapatılmayacak.

## Resmi uygulama / model / veri bağlantıları

- Metadata sayfasında açık bir paper-specific kod/model/veri bağlantısı saptanmadı; tüm yayında bulunmadığı iddia edilmiyor. Tam metinden bağlantı kontrolü S3'te yeniden yapılacak.

**Sonraki kontrol:** S2 için izinli sürüm ve arşiv; S3 için yukarıdaki bilimsel bulgu, koşul ve claim konumları. S0/S1 teslimi bu aşamaları başlatmaz.

## S0–S1 kaynak–claim–karar bağı

- **Soru/karar:** RQ-TRAIN; D-005, D-006, D-012. Claim tablosundaki sorular pending_S3; bibliyografik kimlik, bilimsel bulgunun onayı değildir.
- **Erişim ön kontrolü:** Existing f07a3cc official metadata sources retained; no local full-text; exact permissions pending S2. Erişim/izin bilinmeyenleri unavailable veya uygun sayılmadı.

## S2 yerel arşiv ve kimlik kontrolü

- **Tam metin:** [Prechelt-1998-early-stopping-manual.pdf](Prechelt-1998-early-stopping-manual.pdf); metadata/hash/yol/izin kaydı registry'dedir.
- **Edinim:** Araştırmacının manuel eklediği dosya; özgün indirme tarihi/URL bilinmiyor.
- **Kimlik/sürüm:** 15-page author-formatted chapter manuscript; precise edition/version unconfirmed. Başlık ve yazarlar ön sayfalardan eşleştirildi; DOI varsa kontrol edildi.
- **İzin sınırı:** No clear license notice located; researcher-provided author-formatted reference copy. Okuma/yerel referans saklama ile eğitimde yeniden kullanım ayrı; eğitim izni çıkarılmadı.
- **Kapsam:** Dosya okunabilirliği ve kimlik/bütünlük doğrulaması; deneysel sonuç/claim kontrolü S3'te pending kalır.
