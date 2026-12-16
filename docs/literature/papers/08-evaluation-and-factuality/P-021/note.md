# P-021 — L15 / P1

- **Kimlik:** Max Grusky; 2023; ACL 2023, 1914–1934. Tam başlık/kanonik bibliyografya [registry](../../../registry.yaml) içindedir. DOI: 10.18653/v1/2023.acl-long.107. Kimlik: `2023.acl-long.107`.
- **Doğrulama:** 9 Aralık 2026; `metadata_verified` — yalnız bibliyografik kimlik. İlk aşamada bilimsel doğrulama yapılmadı. S4 güncellemesi aşağıda.
- **Okunacak sürüm:** ACL published version. İlişkili yayın/sürüm içerikleri eşdeğer kabul edilmez.
- **Metadata kanıtı:** [resmi kayıt 1](https://aclanthology.org/2023.acl-long.107/).
- **Erişim/lisans/arşiv — S1 tarihsel ön kontrolü:** O aşamada pending idi; güncel S2 dosyası/hash ve izin sonucu registry ile aşağıdaki kayıttadır. Resmi sayfada PDF bağlantısı olması indirme/yeniden kullanım izni sayılmaz. Paper, kod, model ve veri koşulları S2/S3'te ayrı kontrol edilir.

## Araştırma sorusu ve proje ilişkisi

ROUGE paket/ayar/sürüm farklarının karşılaştırılabilirliğe etkisi.

**Projeye aktarım — henüz öneri:** DR6: ROUGE uygulama/sürüm/ayar farkları, L/Lsum ve karşılaştırılabilirlik; resmi paket ile üçüncü taraf uygulaması ayrılır.

**Sınırlılık / aktarım sınırı:** Bir paketin adı veya yüksek skor, doğru ayar ya da bilimsel kalite garantisi değildir.

## Claim eşleştirmesi — sonuç doğrulaması bekliyor

| Claim ID | Denetlenecek bulgu / yöntem iddiası | Kaynak konumu adayı | Durum |
|---|---|---|---|
| P-021-C01 | ROUGE paket/ayar/sürüm farklarının karşılaştırılabilirliğe etkisi. | Uygulama farkları ve raporlama önerileri; Plan 004 S4 kapsamında aşağıdaki dar bulgu kontrol edildi. | partial_claims_verified |

**DR konu/iddia izi:** Aşağıdakiler yerel raporlardaki konu eşleşmesidir; her satırın bu makaleye birebir atıf yaptığı veya iddiayı doğruladığı varsayılmaz. Yöntem/claim bağlamı S3'te birincil kaynağa bağlanacak.

- `docs/literature/current/Claude Deep Research 6.md:82` — 1.5 ROUGE ve BERTScore: hangi soruyu yanıtlarlar, neyi ayıramazlar?
- `docs/literature/current/DR6_Birlesik_Rapor.md:35` — 3. Uygulayacağımız protokol
- `docs/literature/legacy/Claude Deep Research 2.md:159` — 3.4 Kapsama, sıkıştırma ve çıkarımsallık

## Yazım için bilimsel kayıt ve deney koşulları

- **Birincil bulgu ve kanıt:** `not_checked_S3`; sonuç/parafraz, PDF+basılı sayfa/bölüm/tablo/şekil ve gerekirse hesap satırı burada tutulacak. DR sayısı yayımlanan sonuç diye taşınmayacak.
- **Deney koşulları:** `not_checked_S3`; gerçek görev/veri sürümü, split ve bağımsız örnek sayısı, checkpoint, girdi/çıktı token bütçesi, adaptasyon/precision, HPO/early stopping/seed ve metrik ayarları ayrılacak. Kaynak belirtmezse ancak okunduktan sonra `not_reported` denecek.
- **Yazar sınırlılığı / bizim çıkarımımız:** Kaynağın kendi kısıtları ve proje koşullarındaki aktarım sınırı ayrı yazılacak; istatistiksel anlamlılık, örneklem, karşılaştırma kontrolleri ve yeniden üretim durumu korunacak. Pilotla yanıtlanacak soru literatürden zorla kapatılmayacak.

## Resmi uygulama / model / veri bağlantıları

- Metadata sayfasında açık bir paper-specific kod/model/veri bağlantısı saptanmadı; tüm yayında bulunmadığı iddia edilmiyor. Tam metinden bağlantı kontrolü S3'te yeniden yapılacak.

**Sonraki kontrol:** S2 için izinli sürüm ve arşiv; S3 için yukarıdaki bilimsel bulgu, koşul ve claim konumları. S0/S1 teslimi bu aşamaları başlatmaz.

## S0–S1 kaynak–claim–karar bağı

- **Soru/karar:** RQ-EVAL; D-009, D-012. Kalan kapsam açık; bibliyografik kimlik, bilimsel bulgunun onayı değildir.
- **Erişim ön kontrolü:** Existing f07a3cc official metadata sources retained; no local full-text; exact permissions pending S2. Erişim/izin bilinmeyenleri unavailable veya uygun sayılmadı.

## S2 yerel arşiv ve kimlik kontrolü

- **Tam metin:** [Grusky-2023-Rogue-Scores-snapshot.pdf](Grusky-2023-Rogue-Scores-snapshot.pdf); metadata/hash/yol/izin kaydı registry'dedir.
- **Edinim:** Önceki otomatik arşiv; tekrar indirilmedi, özgün erişim/provenance alanları korundu.
- **Kimlik/sürüm:** PDF layout/version examined; exact revision unconfirmed. Başlık ve yazarlar ön sayfalardan eşleştirildi; DOI varsa kontrol edildi.
- **İzin sınırı:** No paper-specific reuse license concluded from public availability; keep local only. Okuma/yerel referans saklama ile eğitimde yeniden kullanım ayrı; eğitim izni çıkarılmadı.
- **Kapsam:** Dosya okunabilirliği ve kimlik/bütünlük doğrulaması; deneysel sonuç/claim kontrolü S3'te pending kalır.

## Plan 004 S4 · 12 Aralık 2026

Rogue Scores, Tablo 1–2 (PDF 5–6). Aynı çıktıların puanları ROUGE ayarlarına duyarlı. Bazı paketler tekil ve toplu skorlarda ROUGE-1.5.5 ile uyuşmuyor. Bu nedenle paket, stemmer, L türü, alt skorlar ve makro ortalamayı kaydettik. Python uygulamasının Perl ile özdeşliğini varsaymıyoruz. Diğer bilimsel iddialar açık.

## 007 · 16 Aralık 2026 · Sınırlı pasaj doğrulaması

2.834 makale, 831 kod tabanı. Aynı çıktılarda 10 alternatif puanlama yapılandırması, ortak eğitim veya uzunluk yok. §2–3, PDF s.2–6 Tablo 1–2. 755 makalede yanlış yazılım atfı, ayar değişimiyle puan farkları.

Uygulama sınırı ve karşılaştırma sınıfı [matrisin P-021 satırında](../../../../reporting/LITERATURE_COMPARISON_MATRIX.md). Bu not yalnız yukarıdaki pasajı doğrular. Diğer açık incelemeler korunur.
