# P-008 — L02 / P1

- **Kimlik:** Mihalcea & Tarau; 2004; EMNLP 2004, 404–411. Tam başlık/kanonik bibliyografya [registry](../../../registry.yaml) içindedir. DOI: resmi metadata sayfasında saptanmadı; uydurulmadı. Kimlik: `W04-3252`.
- **Doğrulama:** 9 Aralık 2026; `metadata_verified` — yalnız bibliyografik kimlik. Bilimsel bulgu/sayısal claim doğrulaması yapılmadı.
- **Okunacak sürüm:** ACL conference version. İlişkili yayın/sürüm içerikleri eşdeğer kabul edilmez.
- **Metadata kanıtı:** [resmi kayıt 1](https://aclanthology.org/W04-3252/).
- **Erişim/lisans/arşiv — S1 tarihsel ön kontrolü:** O aşamada pending idi; güncel S2 dosyası/hash ve izin sonucu registry ile aşağıdaki kayıttadır. Resmi sayfada PDF bağlantısı olması indirme/yeniden kullanım izni sayılmaz. Paper, kod, model ve veri koşulları S2/S3'te ayrı kontrol edilir.

## Araştırma sorusu ve proje ilişkisi

Cümle grafı ve sıralama kuralının extractive baseline olarak tanımı.

**Projeye aktarım — henüz öneri:** Legacy DR1 / v4: extractive baseline dayanağı. Lead-3, fold-train TF-IDF ve TextRank seçeneklerini ayır; hepsini deney kapsamına ekleme.

**Sınırlılık / aktarım sınırı:** Kaynak cümlesini kopyalamak doğru bilimsel kapsamı veya doğru atfı tek başına korumaz.

## Claim eşleştirmesi — sonuç doğrulaması bekliyor

| Claim ID | Denetlenecek bulgu / yöntem iddiası | Kaynak konumu adayı | Durum |
|---|---|---|---|
| P-008-C01 | Cümle grafı ve sıralama kuralının extractive baseline olarak tanımı. | Yöntem ve deney bölümleri; seçilecek baseline ile kapsam eşleştirmesi; bu konum DR/plan işaretidir, birincil tablo henüz kontrol edilmedi. | pending_S3 |

**DR konu/iddia izi:** Aşağıdakiler yerel raporlardaki konu eşleşmesidir; her satırın bu makaleye birebir atıf yaptığı veya iddiayı doğruladığı varsayılmaz. Yöntem/claim bağlamı S3'te birincil kaynağa bağlanacak.

- `docs/literature/current/Chatgpt Deep Research 4.md:23` — Kanıt tablosu
- `docs/literature/current/Claude Deep Research 4.md:113` — 8. Öneriler: Colab pilotu ve ana deney
- `docs/literature/legacy/Chatgpt Deep Research 1.md:115` — Extractive baselines

## Yazım için bilimsel kayıt ve deney koşulları

- **Birincil bulgu ve kanıt:** `not_checked_S3`; sonuç/parafraz, PDF+basılı sayfa/bölüm/tablo/şekil ve gerekirse hesap satırı burada tutulacak. DR sayısı yayımlanan sonuç diye taşınmayacak.
- **Deney koşulları:** `not_checked_S3`; gerçek görev/veri sürümü, split ve bağımsız örnek sayısı, checkpoint, girdi/çıktı token bütçesi, adaptasyon/precision, HPO/early stopping/seed ve metrik ayarları ayrılacak. Kaynak belirtmezse ancak okunduktan sonra `not_reported` denecek.
- **Yazar sınırlılığı / bizim çıkarımımız:** Kaynağın kendi kısıtları ve proje koşullarındaki aktarım sınırı ayrı yazılacak; istatistiksel anlamlılık, örneklem, karşılaştırma kontrolleri ve yeniden üretim durumu korunacak. Pilotla yanıtlanacak soru literatürden zorla kapatılmayacak.

## Resmi uygulama / model / veri bağlantıları

- Metadata sayfasında açık bir paper-specific kod/model/veri bağlantısı saptanmadı; tüm yayında bulunmadığı iddia edilmiyor. Tam metinden bağlantı kontrolü S3'te yeniden yapılacak.

**Sonraki kontrol:** S2 için izinli sürüm ve arşiv; S3 için yukarıdaki bilimsel bulgu, koşul ve claim konumları. S0/S1 teslimi bu aşamaları başlatmaz.

## S0–S1 kaynak–claim–karar bağı

- **Soru/karar:** RQ-REP; D-005, D-009, D-012. Claim tablosundaki sorular pending_S3; bibliyografik kimlik, bilimsel bulgunun onayı değildir.
- **Erişim ön kontrolü:** Existing f07a3cc official metadata sources retained; no local full-text; exact permissions pending S2. Erişim/izin bilinmeyenleri unavailable veya uygun sayılmadı.

## S2 yerel arşiv ve kimlik kontrolü

- **Tam metin:** [Mihalcea-Tarau-2004-TextRank-snapshot.pdf](Mihalcea-Tarau-2004-TextRank-snapshot.pdf); metadata/hash/yol/izin kaydı registry'dedir.
- **Edinim:** Önceki otomatik arşiv; tekrar indirilmedi, özgün erişim/provenance alanları korundu.
- **Kimlik/sürüm:** PDF layout/version examined; exact revision unconfirmed. Başlık ve yazarlar ön sayfalardan eşleştirildi; DOI varsa kontrol edildi.
- **İzin sınırı:** No paper-specific reuse license concluded from public availability; keep local only. Okuma/yerel referans saklama ile eğitimde yeniden kullanım ayrı; eğitim izni çıkarılmadı.
- **Kapsam:** Dosya okunabilirliği ve kimlik/bütünlük doğrulaması; deneysel sonuç/claim kontrolü S3'te pending kalır.

## Plan 004 öncesi hedefli doğrulama — 11 Aralık 2026

- **Claim:** `P-008-C02` — yalnız aşağıdaki dar bulgu doğrulandı; önceki geniş `pending_S3` soruları ve ilgisiz deneyler kapanmaz (D-014).
- **Birincil kanıt:** [kaynak](https://aclanthology.org/W04-3252.pdf); **konum:** §4.1–4.2, PDF s.6–7. Yayın/teknik kart sürümleri birbirinin yerine geçirilmez.
- **Kaynağın bulgusu:** TextRank cümleleri düğüm, sözcük ortaklığını benzerlik kenarı yapar; graf sıralamasından seçilen cümleleri kaynak sırasına geri koyar. Buradaki summarization deneyi haber verisindedir; biyomedikal tam metin–abstract sonucu değildir.
- **Proje çıkarımı / sınanmamış hipotez:** R2 için hedefsiz, belge-içi lexical TextRank uygun düşük maliyetli kontrol adayıdır. TF-IDF cosine kullanılırsa özgün kenar formülünden farklı bir varyant olduğu açıklanır. Parkinson başarısı veya optimal kota doğrulanmış değildir.
- **Bağlantı:** Plan 004 taslağı; D-005/D-012/D-014/D-016/D-017, C-003. Projede model/selector indirmesi veya deney yapılmadı.

## 007 · 16 Aralık 2026 · Sınırlı pasaj doğrulaması

DUC 2002, 567 haber, iki insan referansı. Belge içi cümle grafı, eğitim yok, 100 kelime. Tablo 2, PDF s.7. ROUGE Ngram(1,1) basic TextRank 0,4708, başlangıç 0,4599. Stemming ile 0,4904/0,4779.

Uygulama sınırı ve karşılaştırma sınıfı [matrisin P-008 satırında](../../../../reporting/LITERATURE_COMPARISON_MATRIX.md). Bu not yalnız yukarıdaki pasajı doğrular. Diğer açık incelemeler korunur.
