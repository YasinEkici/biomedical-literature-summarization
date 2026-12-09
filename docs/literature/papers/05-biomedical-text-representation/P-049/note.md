# P-049 — Large Language Models Evaluation for PubMed Extractive Summarisation

- **Kimlik:** Tian Cheng Xia, Flavio Bertini, Danilo Montesi; 2025 institutional / 2026 issue. DOI: 10.1145/3766905.
- **Sürüm:** Institutional2025 record; publisher7(1) article4,1–23,14-Jan-2026; exact online history pending. Yayın/preprint/kart eşdeğerliği ve değişmez checkpoint revision'ı otomatik kabul edilmez.
- **Doğrulama:** 9 Aralık 2026; `metadata_verified` yalnız başlık/yazar/kalıcı kimlik ve görülen sürüm bilgisi. Sayısal/deneysel sonuç doğrulaması S3'te; S2 arşivi yok.
- **Birincil metadata kaynakları:** [kayıt 1](https://doi.org/10.1145/3766905); [kayıt 2](https://air.unipr.it/handle/11381/3038673); [kayıt 3](https://cris.unibo.it/handle/11585/1036178).
- **Öncelik gerekçesi:** P1; Doğrudan genel/biyomedikal extractive karşılaştırması, temel temsil sorusuna yakındır.
- **Köken:** Araştırmacının DOI ile istediği yeni kaynak; geniş general/domain extractive kıyası doğrudan temsil sorusuna bağlı.
- **İlişki:** RQ-REP; D-005, D-009, D-012. Mevcut C-001/C-002 sayımlarına yeni deneysel destek eklemez.
- **Erişim / izin ön incelemesi:** DOI/ACM landing araçta açılamadı; kurumsal metadata erişilebilir, UNIPR dosya yok. İzinli başka resmi kopyanın durumu S2; bypass yok. Bu S1 ön kontrolü tarihseldir; güncel S2 arşiv/eksik durumu registry içindedir.

## Araştırma sorusu ve aktarım

SumPubMed ve multi-document veri görevleri, genel/biyomedikal encoder kıyasları ve sabit generator için aktarım ne kadar doğrudan?

**Sınır:** Extractive output, end-to-end abstract üretimi değildir; sayı/başarı tabloları S3. Kurumsal yıl ve cilt tarihi farklı, gizlenmedi.

**Bizim çıkarımımız / sınanmamış hipotez:** Bu kaynak kontrollü karşılaştırma adayını tanımlar; biyomedikal özelleşmenin her durumda üstünlüğü iddia edilmez. Aynı gövde, generator-token bütçesi ve üreticiyle temsil etkisi ileride ayrı deneyde incelenebilir. Model/selector/metric seçilmedi.

## Claim sorusu — ayrıntılı doğrulama bekliyor

| Claim ID | Birincil kaynağa sorulacak soru | Kanıt konumu | Durum |
|---|---|---|---|
| P-049-C01 | SumPubMed ve multi-document veri görevleri, genel/biyomedikal encoder kıyasları ve sabit generator için aktarım ne kadar doğrudan? | S1 metadata/abstract/kart kapsamı; deney/tablo/sayfa not_checked_S3 | pending_S3 |

**S3 bilimsel kayıt:** Gerçek görev ve input→target; veri seti/sürüm/split ve bağımsız örnek sayısı; checkpoint/temsil/token bütçesi; training/FT/LoRA/quantization; HPO/early stopping/seed; metric/ölçek ve karşılaştırılan kontroller ayrı kaydedilecek. Önemli sayıda deney+tablo/bölüm/PDF ve basılı sayfa/şekil konumu zorunlu. Okunmayan alan `not_checked_S3`; ancak kontrol sonrası kaynak bildirmiyorsa `not_reported`. Yazarın bulgusu, sınırlılığı, bizim çıkarımımız ve hipotez ayrı kalacak.


**Devir:** S2 izinli sürüm/arşiv ve lisans; S3 görev/deney/sonuç ve kaynak iddiası kontrolü. Hedef abstract temsil seçimine girmez; supervised selector için etiket türetme yalnız ilgili train fold'unda yapılır, validation seçime ayrılır ve dış test korunur.

## DR kökeni ve yeni katkı izi

Mevcut current/legacy Markdown raporlarında bu kaynağın ad/kimlik anahtarlarıyla doğrudan eşleşme saptanmadı. Bu sınırlı tarama literatürde yokluk iddiası değildir. Araştırmacının D-012 kapsam boşluğu için hedefli keşif; konu düzeyindeki DR4–DR6 örtüşmesi aktif planın kapsam tablosunda tutulur.

## S2 yerel dosya durumu

Araştırmacının belirttiği konumlarda bu kaynak için manuel tam metin bulunmadı. Registry unavailable yalnız yerel dosya yokluğunu belirtir. İndirme tekrarlanmadı; dosya temininde kimlik/sürüm/hash/izin kontrolü gerekir. S3 bilimsel claim denetimi pending kalır.

**Kapanış hazırlığı / D-014:** Yerel kontrol tekrarlandı; PDF hâlâ yok. Geniş Plan 002 S3/S4 incelemeleri ilgili gelecek plan hazırlığına devredildi. P-049-C01 açık kalır; genel/domain seçici karşılaştırması için gerektiğinde dosya temini ve ilgili birincil deney tablolarının denetimi gerekir. Kaynağın eksikliği mevcut korpus/parser gereksinimlerini engellemez; bilimsel kıyas bulgusu doğrulanmış sayılmaz.
