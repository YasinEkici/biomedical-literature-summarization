# P-056 — BioMDSum: An Effective Hybrid Biomedical Multi-Document Summarization Method Based on PageRank and Longformer Encoder-Decoder

- **Kimlik:** Azzedine Aftiss, Salima Lamsiyah, Said Ouatik El Alaoui, Christoph Schommer; 2024. DOI: 10.1109/ACCESS.2024.3514915.
- **Sürüm:** IEEE Access12:188013–188031; repository author postprint. Yayın/preprint/kart eşdeğerliği ve değişmez checkpoint revision'ı otomatik kabul edilmez.
- **Doğrulama:** 9 Aralık 2026; `metadata_verified` yalnız başlık/yazar/kalıcı kimlik ve görülen sürüm bilgisi. Sayısal/deneysel sonuç doğrulaması S3'te; S2 arşivi yok.
- **Birincil metadata kaynakları:** [kayıt 1](https://orbilu.uni.lu/handle/10993/63568).
- **Öncelik gerekçesi:** P2; Domain/temsil katkısı araştırmaya değer; görev, kontrollü kanıt ve Colab aktarımı henüz sınırlandırılmadığından P1'e otomatik yükseltilmedi.
- **Köken:** Hibrit temsil zinciri için yeni, görev B ile ilişki.
- **İlişki:** RQ-REP, RQ-B; D-004, D-005, D-009, D-012. Mevcut C-001/C-002 sayımlarına yeni deneysel destek eklemez.
- **Erişim / izin ön incelemesi:** Resmi kurum kaydı author-postprint linki bildiriyor; sayfa araçta açılamadı, kurum kullanım koşulları S2. Registry arşiv durumu `pending`, `archive: null`; pending erişilemez demek değildir.

## Araştırma sorusu ve aktarım

Embedding/clustering/PageRank ardından LED zinciri hangi multi-document görevi çözüyor?

**Sınır:** Hibrit/MDS kanıtı, tek-makale A ya da aynı-generator saf temsil etkisi değildir; toplam çağrı ve eğitim bütçesi S3.

**Bizim çıkarımımız / sınanmamış hipotez:** Bu kaynak kontrollü karşılaştırma adayını tanımlar; biyomedikal özelleşmenin her durumda üstünlüğü iddia edilmez. Aynı gövde, generator-token bütçesi ve üreticiyle temsil etkisi ileride ayrı deneyde incelenebilir. Model/selector/metric seçilmedi.

## Claim sorusu — ayrıntılı doğrulama bekliyor

| Claim ID | Birincil kaynağa sorulacak soru | Kanıt konumu | Durum |
|---|---|---|---|
| P-056-C01 | Embedding/clustering/PageRank ardından LED zinciri hangi multi-document görevi çözüyor? | S1 metadata/abstract/kart kapsamı; deney/tablo/sayfa not_checked_S3 | pending_S3 |

**S3 bilimsel kayıt:** Gerçek görev ve input→target; veri seti/sürüm/split ve bağımsız örnek sayısı; checkpoint/temsil/token bütçesi; training/FT/LoRA/quantization; HPO/early stopping/seed; metric/ölçek ve karşılaştırılan kontroller ayrı kaydedilecek. Önemli sayıda deney+tablo/bölüm/PDF ve basılı sayfa/şekil konumu zorunlu. Okunmayan alan `not_checked_S3`; ancak kontrol sonrası kaynak bildirmiyorsa `not_reported`. Yazarın bulgusu, sınırlılığı, bizim çıkarımımız ve hipotez ayrı kalacak.


**Devir:** S2 izinli sürüm/arşiv ve lisans; S3 görev/deney/sonuç ve kaynak iddiası kontrolü. Hedef abstract temsil seçimine girmez; supervised selector için etiket türetme yalnız ilgili train fold'unda yapılır, validation seçime ayrılır ve dış test korunur.

## DR kökeni ve yeni katkı izi

Mevcut current/legacy Markdown raporlarında bu kaynağın ad/kimlik anahtarlarıyla doğrudan eşleşme saptanmadı. Bu sınırlı tarama literatürde yokluk iddiası değildir. Araştırmacının D-012 kapsam boşluğu için hedefli keşif; konu düzeyindeki DR4–DR6 örtüşmesi aktif planın kapsam tablosunda tutulur.

## S2 yerel arşiv ve kimlik kontrolü

- **Tam metin:** [Aftiss-2024-BioMDSum-manual.pdf](Aftiss-2024-BioMDSum-manual.pdf); metadata/hash/yol/izin kaydı registry'dedir.
- **Edinim:** Araştırmacının manuel eklediği dosya; özgün indirme tarihi/URL bilinmiyor.
- **Kimlik/sürüm:** IEEE Access published version, volume 12 (2024), DOI on page 1. Başlık ve yazarlar ön sayfalardan eşleştirildi; DOI varsa kontrol edildi.
- **İzin sınırı:** CC BY-NC-ND 4.0 notice in PDF. Okuma/yerel referans saklama ile eğitimde yeniden kullanım ayrı; eğitim izni çıkarılmadı.
- **Kapsam:** Dosya okunabilirliği ve kimlik/bütünlük doğrulaması; deneysel sonuç/claim kontrolü S3'te pending kalır.
