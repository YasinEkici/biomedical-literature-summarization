# P-012 — L06 / P1

- **Kimlik:** Beltagy, Peters & Cohan; 2020; arXiv preprint. Tam başlık/kanonik bibliyografya [registry](../../../registry.yaml) içindedir. DOI: 10.48550/arXiv.2004.05150. Kimlik: `arXiv:2004.05150`.
- **Doğrulama:** 9 Aralık 2026; `metadata_verified` — yalnız bibliyografik kimlik. Bilimsel bulgu/sayısal claim doğrulaması yapılmadı.
- **Okunacak sürüm:** arXiv:2004.05150v2; 2020-12-02. İlişkili yayın/sürüm içerikleri eşdeğer kabul edilmez.
- **Metadata kanıtı:** [resmi kayıt 1](https://arxiv.org/abs/2004.05150).
- **Erişim/lisans/arşiv — S1 tarihsel ön kontrolü:** O aşamada pending idi; güncel S2 dosyası/hash ve izin sonucu registry ile aşağıdaki kayıttadır. Resmi sayfada PDF bağlantısı olması indirme/yeniden kullanım izni sayılmaz. Paper, kod, model ve veri koşulları S2/S3'te ayrı kontrol edilir.

## Araştırma sorusu ve proje ilişkisi

Encoder Longformer ile üretici LED'in sürüm ve deney ayrımı.

**Projeye aktarım — henüz öneri:** DR4 / v4: LED alternatifi ve encoder–decoder uzantısının sürümü; encoder Longformer tek başına üretici gibi sunulmaz.

**Sınırlılık / aktarım sınırı:** LED V2'de eklenmiştir; encoder Longformer doğrudan bir özet üreticisi sayılmaz.

## Claim eşleştirmesi — sonuç doğrulaması bekliyor

| Claim ID | Denetlenecek bulgu / yöntem iddiası | Kaynak konumu adayı | Durum |
|---|---|---|---|
| P-012-C01 | Encoder Longformer ile üretici LED'in sürüm ve deney ayrımı. | V2 LED yöntemi ve arXiv summarization deneyleri; bu konum DR/plan işaretidir, birincil tablo henüz kontrol edilmedi. | pending_S3 |

**DR konu/iddia izi:** Aşağıdakiler yerel raporlardaki konu eşleşmesidir; her satırın bu makaleye birebir atıf yaptığı veya iddiayı doğruladığı varsayılmaz. Yöntem/claim bağlamı S3'te birincil kaynağa bağlanacak.

- `docs/literature/current/Chatgpt Deep Research 4.md:52` — Küçük task-adapted model ile büyük inference-only model
- `docs/literature/current/Chatgpt Deep Research 5.md:36` — Deneysel kanıt tablosu
- `docs/literature/current/Chatgpt Deep Research 6.md:11` — Proje için seçilecek değerlendirme paketi
- `docs/literature/legacy/Chatgpt Deep Research 1.md:69` — Referans üretme seçeneklerinin karşılaştırması

## Yazım için bilimsel kayıt ve deney koşulları

- **Birincil bulgu ve kanıt:** `not_checked_S3`; sonuç/parafraz, PDF+basılı sayfa/bölüm/tablo/şekil ve gerekirse hesap satırı burada tutulacak. DR sayısı yayımlanan sonuç diye taşınmayacak.
- **Deney koşulları:** `not_checked_S3`; gerçek görev/veri sürümü, split ve bağımsız örnek sayısı, checkpoint, girdi/çıktı token bütçesi, adaptasyon/precision, HPO/early stopping/seed ve metrik ayarları ayrılacak. Kaynak belirtmezse ancak okunduktan sonra `not_reported` denecek.
- **Yazar sınırlılığı / bizim çıkarımımız:** Kaynağın kendi kısıtları ve proje koşullarındaki aktarım sınırı ayrı yazılacak; istatistiksel anlamlılık, örneklem, karşılaştırma kontrolleri ve yeniden üretim durumu korunacak. Pilotla yanıtlanacak soru literatürden zorla kapatılmayacak.

## Resmi uygulama / model / veri bağlantıları

- [Ai2 model card; yalnız metadata](https://huggingface.co/allenai/led-base-16384); içerik/weights indirilmedi, kod çalıştırılmadı.

**Sonraki kontrol:** S2 için izinli sürüm ve arşiv; S3 için yukarıdaki bilimsel bulgu, koşul ve claim konumları. S0/S1 teslimi bu aşamaları başlatmaz.

## S0–S1 kaynak–claim–karar bağı

- **Soru/karar:** RQ-REP; D-005, D-009, D-012. Claim tablosundaki sorular pending_S3; bibliyografik kimlik, bilimsel bulgunun onayı değildir.
- **Erişim ön kontrolü:** Existing f07a3cc official metadata sources retained; no local full-text; exact permissions pending S2. Erişim/izin bilinmeyenleri unavailable veya uygun sayılmadı.

## S2 yerel arşiv ve kimlik kontrolü

- **Tam metin:** [Beltagy-2020-Longformer-arxiv-v2.pdf](Beltagy-2020-Longformer-arxiv-v2.pdf); metadata/hash/yol/izin kaydı registry'dedir.
- **Edinim:** Önceki otomatik arşiv; tekrar indirilmedi, özgün erişim/provenance alanları korundu.
- **Kimlik/sürüm:** arXiv 2004.05150v2; journal-equivalence unverified. Başlık ve yazarlar ön sayfalardan eşleştirildi; DOI varsa kontrol edildi.
- **İzin sınırı:** No paper-specific reuse license concluded from public availability; keep local only. Okuma/yerel referans saklama ile eğitimde yeniden kullanım ayrı; eğitim izni çıkarılmadı.
- **Kapsam:** Dosya okunabilirliği ve kimlik/bütünlük doğrulaması; deneysel sonuç/claim kontrolü S3'te pending kalır.

## Plan 004 öncesi hedefli doğrulama — 11 Aralık 2026

- **Claim:** `P-012-C02` — yalnız aşağıdaki dar bulgu doğrulandı; önceki geniş `pending_S3` soruları ve ilgisiz deneyler kapanmaz (D-014).
- **Birincil kanıt:** [kaynak](https://arxiv.org/pdf/2004.05150v2); **konum:** arXiv v2 §7, PDF s.9–10; resmi LED kartı/config. Yayın/teknik kart sürümleri birbirinin yerine geçirilmez.
- **Kaynağın bulgusu:** LED, Longformer encoder-only modelinden ayrı encoder-decoder uzantısıdır; BART başlangıcını kullanır ve makaledeki summarization deneyi arXiv korpusundadır. §7 encoder için yerel ve ilk <s> üzerinde global attention tanımlar; PubMed üstünlüğü bu deneyden çıkarılamaz.
- **Proje çıkarımı / sınanmamış hipotez:** allenai/led-base-16384 Apache-2.0 alternatifidir; resmi kart pozisyon embeddinglerinin BART-base üzerinden genişletildiğini belirtir. Plan 004 varsayılanında LongT5 ile birlikte zorunlu ikinci uzun model değildir; alternatif olarak tutulur. Ön eğitim checkpointi özetlemeye hazır instruction modeli sayılmaz.
- **Bağlantı:** Plan 004 taslağı; D-005/D-012/D-014/D-016/D-017, C-003. Projede model/selector indirmesi veya deney yapılmadı.
