# P-007 — L01 / P1

- **Kimlik:** Cohan et al.; 2018; NAACL-HLT 2018, Short Papers, 615–621. Tam başlık/kanonik bibliyografya [registry](../../../registry.yaml) içindedir. DOI: 10.18653/v1/N18-2097. Kimlik: `N18-2097`.
- **Doğrulama:** 9 Aralık 2026; `metadata_verified` — yalnız bibliyografik kimlik. Bilimsel bulgu/sayısal claim doğrulaması yapılmadı.
- **Okunacak sürüm:** ACL conference version. İlişkili yayın/sürüm içerikleri eşdeğer kabul edilmez.
- **Metadata kanıtı:** [resmi kayıt 1](https://aclanthology.org/N18-2097/).
- **Erişim/lisans/arşiv — S1 tarihsel ön kontrolü:** O aşamada pending idi; güncel S2 dosyası/hash ve izin sonucu registry ile aşağıdaki kayıttadır. Resmi sayfada PDF bağlantısı olması indirme/yeniden kullanım izni sayılmaz. Paper, kod, model ve veri koşulları S2/S3'te ayrı kontrol edilir.

## Araştırma sorusu ve proje ilişkisi

Bölüm yapısının PubMed baseline karşılaştırmasındaki etkisi; kaynak/hedef ve benchmark kökeni.

**Projeye aktarım — henüz öneri:** DR4 / legacy DR1: tam makale→abstract ve PubMed benchmark kökeni; bölüm yapısı, veri/ön işleme ve checkpoint çakışması. Hazır benchmark bizim korpusumuz değildir.

**Sınırlılık / aktarım sınırı:** Hazır PubMed benchmark başarısı, yeni Parkinson korpusunda etki büyüklüğü veya ön eğitim çakışmasızlığı göstermez.

## Claim eşleştirmesi — sonuç doğrulaması bekliyor

| Claim ID | Denetlenecek bulgu / yöntem iddiası | Kaynak konumu adayı | Durum |
|---|---|---|---|
| P-007-C01 | Bölüm yapısının PubMed baseline karşılaştırmasındaki etkisi; kaynak/hedef ve benchmark kökeni. | DR4 Tablo 3 atfı; veri kurma ve split bölümleri; bu konum DR/plan işaretidir, birincil tablo henüz kontrol edilmedi. | pending_S3 |

**DR konu/iddia izi:** Aşağıdakiler yerel raporlardaki konu eşleşmesidir; her satırın bu makaleye birebir atıf yaptığı veya iddiayı doğruladığı varsayılmaz. Yöntem/claim bağlamı S3'te birincil kaynağa bağlanacak.

- `docs/literature/current/Chatgpt Deep Research 4.md:21` — Kanıt tablosu
- `docs/literature/current/Chatgpt Deep Research 5.md:27` — Deneysel kanıt tablosu
- `docs/literature/current/Claude Deep Research 4.md:26` — 2. Kanıt tablosu (deney düzeyinde)
- `docs/literature/legacy/Chatgpt Deep Research 1.md:19` — Yönetici özeti ve görev tanımının kesinleştirilmesi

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

- **Tam metin:** [Cohan-2018-discourse-aware-summarization-snapshot.pdf](Cohan-2018-discourse-aware-summarization-snapshot.pdf); metadata/hash/yol/izin kaydı registry'dedir.
- **Edinim:** Önceki otomatik arşiv; tekrar indirilmedi, özgün erişim/provenance alanları korundu.
- **Kimlik/sürüm:** PDF layout/version examined; exact revision unconfirmed. Başlık ve yazarlar ön sayfalardan eşleştirildi; DOI varsa kontrol edildi.
- **İzin sınırı:** No paper-specific reuse license concluded from public availability; keep local only. Okuma/yerel referans saklama ile eğitimde yeniden kullanım ayrı; eğitim izni çıkarılmadı.
- **Kapsam:** Dosya okunabilirliği ve kimlik/bütünlük doğrulaması; deneysel sonuç/claim kontrolü S3'te pending kalır.

## Plan 003 hazırlığı — sınırlandırılmış kaynak kontrolü

- **Doğrulanan kaynak yöntemi:** Cohan ve arkadaşları, §5, basılı s. 618 (PDF s. 4): PubMed ve arXiv bilimsel makalelerini kaynak, abstract'larını hedef olarak kullanır; aşırı kısa/uzun veya abstractsız/yapısız belgeleri eler. Bölüm başlıkları korunurken şekil/tablo çıkarılır, matematik ve atıflar normalize edilir. Bu, veri hazırlama yöntemidir; model üstünlüğü claim'i burada denetlenmedi.
- **Projeye çıkarım:** Aynı belge/hedef eşleşmesi ve yapı izlenebilir olmalı; fakat tabloları ve sayıları çıkaran benchmark ön işlemesi Parkinson arşivine otomatik aktarılmamalı. Kaynak korpusu ve seçim koşulları farklıdır.
- **Durum:** Bu dar veri-kurulum claim'i kaynakta doğrulandı; P-007-C01'in model karşılaştırması kısmı ve diğer iddialar pending kalır, bütün makale doğrulanmadı.

**DR7 karşılaştırması:** [BIGPATENT](https://aclanthology.org/P19-1212.pdf) Tablo 1, basılı s.2205 / PDF s.2, Cohan PubMed benchmark'ı için ortalama extractive fragment density 5,8 raporlar. Bu değer Parkinson örneklemi veya leakage oranı değildir. Cohan §5'te `summary` sonuç bölümü adı olarak geçer; bu nedenle tek başına başlık otomatik hedef etiketi sayılmaz.

## 007 · 16 Aralık 2026 · Sınırlı pasaj doğrulaması

PubMed yaklaşık 133 bin, ortalama 3.016→203 kelime. Hiyerarşik LSTM, bölüm dikkati ve kopyalama, 4×500→210 token, Adagrad yaklaşık 10 epoch. Basılı s.618–619 Tablo 1 ve 3. PubMed R-1/2/L 38,93/15,37/35,21. LexRank R-L 34,59.

Uygulama sınırı ve karşılaştırma sınıfı [matrisin P-007 satırında](../../../../reporting/LITERATURE_COMPARISON_MATRIX.md). Bu not yalnız yukarıdaki pasajı doğrular. Diğer açık incelemeler korunur.
