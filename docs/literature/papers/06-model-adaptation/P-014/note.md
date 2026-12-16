# P-014 — L08 / P1

- **Kimlik:** Shernazarov, Svitsov & Shi; 2026; arXiv preprint; related CS & IT 16(06), 1–9. Tam başlık/kanonik bibliyografya [registry](../../../registry.yaml) içindedir. DOI: 10.48550/arXiv.2603.21970. Kimlik: `arXiv:2603.21970`.
- **Doğrulama:** 9 Aralık 2026; `metadata_verified` — yalnız bibliyografik kimlik. Bilimsel bulgu/sayısal claim doğrulaması yapılmadı.
- **Okunacak sürüm:** arXiv:2603.21970v1; 2026-03-23. İlişkili yayın/sürüm içerikleri eşdeğer kabul edilmez.
- **Metadata kanıtı:** [resmi kayıt 1](https://arxiv.org/abs/2603.21970).
- **Erişim/lisans/arşiv — S1 tarihsel ön kontrolü:** O aşamada pending idi; güncel S2 dosyası/hash ve izin sonucu registry ile aşağıdaki kayıttadır. Resmi sayfada PDF bağlantısı olması indirme/yeniden kullanım izni sayılmaz. Paper, kod, model ve veri koşulları S2/S3'te ayrı kontrol edilir.

## Araştırma sorusu ve proje ilişkisi

Aynı FLAN-T5-base üzerinde LoRA/full FT ROUGE kıyası ve ayar adaleti.

**Projeye aktarım — henüz öneri:** DR4'teki doğrudan FLAN-T5/PubMed kıyası. ArXiv ile sayfada belirtilen yayıncı DOI/sürümünü ayır; 512-token truncation, veri miktarı, seed ve iki yöntemin HPO bütçesini denetle.

**Sınırlılık / aktarım sınırı:** DR'de aktarılan skorlar henüz doğrulanmadı; veri, truncation ve HPO bütçeleri farklı olabilir. ArXiv kaydı ilişkili yayıncı DOI'si bildiriyor.

## Claim eşleştirmesi — sonuç doğrulaması bekliyor

| Claim ID | Denetlenecek bulgu / yöntem iddiası | Kaynak konumu adayı | Durum |
|---|---|---|---|
| P-014-C01 | Aynı FLAN-T5-base üzerinde LoRA/full FT ROUGE kıyası ve ayar adaleti. | DR4: yöntem ve Tablo 1–3; 41,91/38,65 R1 iddiası; bu konum DR/plan işaretidir, birincil tablo henüz kontrol edilmedi. | pending_S3 |

**DR konu/iddia izi:** Aşağıdakiler yerel raporlardaki konu eşleşmesidir; her satırın bu makaleye birebir atıf yaptığı veya iddiayı doğruladığı varsayılmaz. Yöntem/claim bağlamı S3'te birincil kaynağa bağlanacak.

- `docs/literature/current/Chatgpt Deep Research 5.md:36` — Deneysel kanıt tablosu
- `docs/literature/current/Claude Deep Research 4.md:33` — 2. Kanıt tablosu (deney düzeyinde)
- `docs/literature/current/Claude Deep Research 5.md:226` — Sources
- `docs/literature/legacy/Claude Deep Research 1.md:181` — 6.1 Özetlemeye özgü ve biyomedikal kanıt

## Yazım için bilimsel kayıt ve deney koşulları

- **Birincil bulgu ve kanıt:** `not_checked_S3`; sonuç/parafraz, PDF+basılı sayfa/bölüm/tablo/şekil ve gerekirse hesap satırı burada tutulacak. DR sayısı yayımlanan sonuç diye taşınmayacak.
- **Deney koşulları:** `not_checked_S3`; gerçek görev/veri sürümü, split ve bağımsız örnek sayısı, checkpoint, girdi/çıktı token bütçesi, adaptasyon/precision, HPO/early stopping/seed ve metrik ayarları ayrılacak. Kaynak belirtmezse ancak okunduktan sonra `not_reported` denecek.
- **Yazar sınırlılığı / bizim çıkarımımız:** Kaynağın kendi kısıtları ve proje koşullarındaki aktarım sınırı ayrı yazılacak; istatistiksel anlamlılık, örneklem, karşılaştırma kontrolleri ve yeniden üretim durumu korunacak. Pilotla yanıtlanacak soru literatürden zorla kapatılmayacak.

## Resmi uygulama / model / veri bağlantıları

- [ArXiv sayfasından izlenen yazar kodu](https://github.com/eracoding/llm-medical-summarization); içerik/weights indirilmedi, kod çalıştırılmadı.

**Sonraki kontrol:** S2 için izinli sürüm ve arşiv; S3 için yukarıdaki bilimsel bulgu, koşul ve claim konumları. S0/S1 teslimi bu aşamaları başlatmaz.

## S0–S1 kaynak–claim–karar bağı

- **Soru/karar:** RQ-MODEL; D-005, D-006, D-012. Claim tablosundaki sorular pending_S3; bibliyografik kimlik, bilimsel bulgunun onayı değildir.
- **Erişim ön kontrolü:** Existing f07a3cc official metadata sources retained; no local full-text; exact permissions pending S2. Erişim/izin bilinmeyenleri unavailable veya uygun sayılmadı.

## S2 yerel arşiv ve kimlik kontrolü

- **Tam metin:** [Shernazarov-2026-medical-PEFT-snapshot.pdf](Shernazarov-2026-medical-PEFT-snapshot.pdf); metadata/hash/yol/izin kaydı registry'dedir.
- **Edinim:** Önceki otomatik arşiv; tekrar indirilmedi, özgün erişim/provenance alanları korundu.
- **Kimlik/sürüm:** Publisher-formatted CS & IT 2026 article with DOI 10.5121/csit.2026.160601, served through arXiv; exact arXiv revision not printed. Başlık ve yazarlar ön sayfalardan eşleştirildi; DOI varsa kontrol edildi.
- **İzin sınırı:** CC BY notice in PDF. Okuma/yerel referans saklama ile eğitimde yeniden kullanım ayrı; eğitim izni çıkarılmadı.
- **Kapsam:** Dosya okunabilirliği ve kimlik/bütünlük doğrulaması; deneysel sonuç/claim kontrolü S3'te pending kalır.

## Plan 005 hazırlığı · D-014 · 2026-12-12

§3.1 ve Tablolar 1–2, s.3–5. PubMed 119.924 eğitim örneği, giriş 512, çıkış 150, üç seed. FLAN-T5-base q/v LoRA r16 α32 ROUGE-L F1 24,52±0,15, Full FT 22,24±0,19. LoRA LR 3e-4 grid ile, Full FT 5e-5 standart seçim. Eşit arama bütçesi kullanacağız. Az veride üstünlük açık bir hipotez. Diğer deneyler kapsam dışında.

## 007 · 16 Aralık 2026 · Sınırlı pasaj doğrulaması

PubMed 119.924/6.633/6.658. Sağdan kırpma 512→150 token, FLAN-T5-base tam ince ayar ve q,v LoRA r16 α32, 3 seed, en çok 10 epoch, LR 5e−5/3e−4. PDF §3 ve Tablo 1–2 s.3–5. R-L F1 yüzde ölçeğinde LoRA 24,52±0,15, tam 22,24±0,19. DeBERTa ile BERTScore. Arşivdeki arXiv kopyası, içinde 10.5121/csit.2026.160601 kaydı.

Uygulama sınırı ve karşılaştırma sınıfı [matrisin P-014 satırında](../../../../reporting/LITERATURE_COMPARISON_MATRIX.md). Bu not yalnız yukarıdaki pasajı doğrular. Diğer açık incelemeler korunur.
