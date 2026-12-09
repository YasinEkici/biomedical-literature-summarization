# P-050 — A semantic graph-based approach to biomedical summarisation

- **Kimlik:** Laura Plaza, Alberto Díaz, Pablo Gervás; 2011. DOI: 10.1016/j.artmed.2011.06.005.
- **Sürüm:** Artificial Intelligence in Medicine53(1):1–14. Yayın/preprint/kart eşdeğerliği ve değişmez checkpoint revision'ı otomatik kabul edilmez.
- **Doğrulama:** 9 Aralık 2026; `metadata_verified` yalnız başlık/yazar/kalıcı kimlik ve görülen sürüm bilgisi. Sayısal/deneysel sonuç doğrulaması S3'te; S2 arşivi yok.
- **Birincil metadata kaynakları:** [kayıt 1](https://www.sciencedirect.com/science/article/abs/pii/S0933365711000753).
- **Öncelik gerekçesi:** P2; Domain/temsil katkısı araştırmaya değer; görev, kontrollü kanıt ve Colab aktarımı henüz sınırlandırılmadığından P1'e otomatik yükseltilmedi.
- **Köken:** UMLS/knowledge graph kompakt temsil boşluğunu tamamlayan yeni kaynak.
- **İlişki:** RQ-REP; D-005, D-009, D-012. Mevcut C-001/C-002 sayımlarına yeni deneysel destek eklemez.
- **Erişim / izin ön incelemesi:** Yayıncı arama metadata'sı açık; landing araçta açılamadı, tam metin/lisans pending_S2. Registry arşiv durumu `pending`, `archive: null`; pending erişilemez demek değildir.

## Araştırma sorusu ve aktarım

UMLS kavram/ilişki grafı bilimsel kaynak cümlelerini nasıl seçiyor?

**Sınır:** Semantik graph seçimi, aynı generator/token-bütçesi end-to-end katkısını kendi başına göstermez. UMLS lisansı/kapsamı ve entity hataları ayrıca.

**Bizim çıkarımımız / sınanmamış hipotez:** Bu kaynak kontrollü karşılaştırma adayını tanımlar; biyomedikal özelleşmenin her durumda üstünlüğü iddia edilmez. Aynı gövde, generator-token bütçesi ve üreticiyle temsil etkisi ileride ayrı deneyde incelenebilir. Model/selector/metric seçilmedi.

## Claim sorusu — ayrıntılı doğrulama bekliyor

| Claim ID | Birincil kaynağa sorulacak soru | Kanıt konumu | Durum |
|---|---|---|---|
| P-050-C01 | UMLS kavram/ilişki grafı bilimsel kaynak cümlelerini nasıl seçiyor? | S1 metadata/abstract/kart kapsamı; deney/tablo/sayfa not_checked_S3 | pending_S3 |

**S3 bilimsel kayıt:** Gerçek görev ve input→target; veri seti/sürüm/split ve bağımsız örnek sayısı; checkpoint/temsil/token bütçesi; training/FT/LoRA/quantization; HPO/early stopping/seed; metric/ölçek ve karşılaştırılan kontroller ayrı kaydedilecek. Önemli sayıda deney+tablo/bölüm/PDF ve basılı sayfa/şekil konumu zorunlu. Okunmayan alan `not_checked_S3`; ancak kontrol sonrası kaynak bildirmiyorsa `not_reported`. Yazarın bulgusu, sınırlılığı, bizim çıkarımımız ve hipotez ayrı kalacak.


**Devir:** S2 izinli sürüm/arşiv ve lisans; S3 görev/deney/sonuç ve kaynak iddiası kontrolü. Hedef abstract temsil seçimine girmez; supervised selector için etiket türetme yalnız ilgili train fold'unda yapılır, validation seçime ayrılır ve dış test korunur.

## DR kökeni ve yeni katkı izi

Mevcut current/legacy Markdown raporlarında bu kaynağın ad/kimlik anahtarlarıyla doğrudan eşleşme saptanmadı. Bu sınırlı tarama literatürde yokluk iddiası değildir. Araştırmacının D-012 kapsam boşluğu için hedefli keşif; konu düzeyindeki DR4–DR6 örtüşmesi aktif planın kapsam tablosunda tutulur.

## S2 yerel arşiv ve kimlik kontrolü

- **Tam metin:** [Plaza-2011-semantic-graph-manual.pdf](Plaza-2011-semantic-graph-manual.pdf); metadata/hash/yol/izin kaydı registry'dedir.
- **Edinim:** Araştırmacının manuel eklediği dosya; özgün indirme tarihi/URL bilinmiyor.
- **Kimlik/sürüm:** Artificial Intelligence in Medicine published layout, volume 53 (2011), DOI on page 1. Başlık ve yazarlar ön sayfalardan eşleştirildi; DOI varsa kontrol edildi.
- **İzin sınırı:** All rights reserved; researcher-provided reference copy, further reuse permission unknown. Okuma/yerel referans saklama ile eğitimde yeniden kullanım ayrı; eğitim izni çıkarılmadı.
- **Kapsam:** Dosya okunabilirliği ve kimlik/bütünlük doğrulaması; deneysel sonuç/claim kontrolü S3'te pending kalır.
