# P-028 — L22 / P1

- **Kimlik:** DeYoung, Beltagy, van Zuylen, Kuehl & Wang; 2021; EMNLP 2021, 7494–7513. Tam başlık/kanonik bibliyografya [registry](../../../registry.yaml) içindedir. DOI: 10.18653/v1/2021.emnlp-main.594. Kimlik: `2021.emnlp-main.594`.
- **Doğrulama:** 9 Aralık 2026; `metadata_verified` — yalnız bibliyografik kimlik. Bilimsel bulgu/sayısal claim doğrulaması yapılmadı.
- **Okunacak sürüm:** ACL published version. İlişkili yayın/sürüm içerikleri eşdeğer kabul edilmez.
- **Metadata kanıtı:** [resmi kayıt 1](https://aclanthology.org/2021.emnlp-main.594/).
- **Erişim/lisans/arşiv — S1 tarihsel ön kontrolü:** O aşamada pending idi; güncel S2 dosyası/hash ve izin sonucu registry ile aşağıdaki kayıttadır. Resmi sayfada PDF bağlantısı olması indirme/yeniden kullanım izni sayılmaz. Paper, kod, model ve veri koşulları S2/S3'te ayrı kontrol edilir.

## Araştırma sorusu ve proje ilişkisi

Birden çok tıbbi çalışmanın hedefi ve bulgu yönü temsili.

**Projeye aktarım — henüz öneri:** Legacy DR3 / Guide B: çalışma bulgularını birleştirme ve kanıt temsili. Referans derleme hedefi bizim anlatısal PMID sentezimizle aynı görev değildir.

**Sınırlılık / aktarım sınırı:** Derleme hedefli benchmark, sabit Parkinson korpusunun anlatısal sentezi veya meta-analizi değildir.

## Claim eşleştirmesi — sonuç doğrulaması bekliyor

| Claim ID | Denetlenecek bulgu / yöntem iddiası | Kaynak konumu adayı | Durum |
|---|---|---|---|
| P-028-C01 | Birden çok tıbbi çalışmanın hedefi ve bulgu yönü temsili. | Veri/hedef kurma, task ve evidence inference değerlendirmesi; bu konum DR/plan işaretidir, birincil tablo henüz kontrol edilmedi. | pending_S3 |

**DR konu/iddia izi:** Aşağıdakiler yerel raporlardaki konu eşleşmesidir; her satırın bu makaleye birebir atıf yaptığı veya iddiayı doğruladığı varsayılmaz. Yöntem/claim bağlamı S3'te birincil kaynağa bağlanacak.

- `docs/literature/current/Claude Deep Research 4.md:42` — 3. "PubMed" kelimesi neyi ifade ediyor? Kaynak denetimi
- `docs/literature/legacy/Chatgpt Deep Research 1.md:25` — Yönetici özeti ve görev tanımının kesinleştirilmesi

## Yazım için bilimsel kayıt ve deney koşulları

- **Birincil bulgu ve kanıt:** `not_checked_S3`; sonuç/parafraz, PDF+basılı sayfa/bölüm/tablo/şekil ve gerekirse hesap satırı burada tutulacak. DR sayısı yayımlanan sonuç diye taşınmayacak.
- **Deney koşulları:** `not_checked_S3`; gerçek görev/veri sürümü, split ve bağımsız örnek sayısı, checkpoint, girdi/çıktı token bütçesi, adaptasyon/precision, HPO/early stopping/seed ve metrik ayarları ayrılacak. Kaynak belirtmezse ancak okunduktan sonra `not_reported` denecek.
- **Yazar sınırlılığı / bizim çıkarımımız:** Kaynağın kendi kısıtları ve proje koşullarındaki aktarım sınırı ayrı yazılacak; istatistiksel anlamlılık, örneklem, karşılaştırma kontrolleri ve yeniden üretim durumu korunacak. Pilotla yanıtlanacak soru literatürden zorla kapatılmayacak.

## Resmi uygulama / model / veri bağlantıları

- [Ai2 kod/veri projesi; yalnız metadata](https://github.com/allenai/ms2); içerik/weights indirilmedi, kod çalıştırılmadı.

**Sonraki kontrol:** S2 için izinli sürüm ve arşiv; S3 için yukarıdaki bilimsel bulgu, koşul ve claim konumları. S0/S1 teslimi bu aşamaları başlatmaz.

## S0–S1 kaynak–claim–karar bağı

- **Soru/karar:** RQ-B; D-001, D-004, D-009, D-012. Claim tablosundaki sorular pending_S3; bibliyografik kimlik, bilimsel bulgunun onayı değildir.
- **Erişim ön kontrolü:** Existing f07a3cc official metadata sources retained; no local full-text; exact permissions pending S2. Erişim/izin bilinmeyenleri unavailable veya uygun sayılmadı.

## S2 yerel arşiv ve kimlik kontrolü

- **Tam metin:** [DeYoung-2021-MS2-snapshot.pdf](DeYoung-2021-MS2-snapshot.pdf); metadata/hash/yol/izin kaydı registry'dedir.
- **Edinim:** Önceki otomatik arşiv; tekrar indirilmedi, özgün erişim/provenance alanları korundu.
- **Kimlik/sürüm:** PDF layout/version examined; exact revision unconfirmed. Başlık ve yazarlar ön sayfalardan eşleştirildi; DOI varsa kontrol edildi.
- **İzin sınırı:** No paper-specific reuse license concluded from public availability; keep local only. Okuma/yerel referans saklama ile eğitimde yeniden kullanım ayrı; eğitim izni çıkarılmadı.
- **Kapsam:** Dosya okunabilirliği ve kimlik/bütünlük doğrulaması; deneysel sonuç/claim kontrolü S3'te pending kalır.

## 007 · 16 Aralık 2026 · Sınırlı pasaj doğrulaması

Yaklaşık 20 bin derleme, 470 bin girdi, derleme başına medyan 17 çalışma ve 2 hedef cümle. BART/LED denetimli sentez. PDF s.5–6 Tablo 3–5. Metinden metne BART/LED R-L 20,80/20,32 ve ΔEI 0,459/0,449.

Uygulama sınırı ve karşılaştırma sınıfı [matrisin P-028 satırında](../../../../reporting/LITERATURE_COMPARISON_MATRIX.md). Bu not yalnız yukarıdaki pasajı doğrular. Diğer açık incelemeler korunur.
