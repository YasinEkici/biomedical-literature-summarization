# P-037 — MedGemma 2 model card

- **Kimlik:** Google; 2026. DOI: not_applicable (resmi model card).
- **Sürüm:** Live official model card observed 2026-12-09; immutable revision not pinned. Yayın/preprint/kart eşdeğerliği ve değişmez checkpoint revision'ı otomatik kabul edilmez.
- **Doğrulama:** 9 Aralık 2026; `metadata_verified` yalnız başlık/yazar/kalıcı kimlik ve görülen sürüm bilgisi. Sayısal/deneysel sonuç doğrulaması S3'te; S2 arşivi yok.
- **Birincil metadata kaynakları:** [kayıt 1](https://developers.google.com/health-ai-developer-foundations/medgemma/model-card).
- **Öncelik gerekçesi:** P2; Domain/temsil katkısı araştırmaya değer; görev, kontrollü kanıt ve Colab aktarımı henüz sınırlandırılmadığından P1'e otomatik yükseltilmedi.
- **Köken:** DR sonrasındaki resmi sürüm keşfi; model card ayrı provenance.
- **İlişki:** RQ-MODEL; D-005, D-006, D-012. Mevcut C-001/C-002 sayımlarına yeni deneysel destek eklemez.
- **Erişim / izin ön incelemesi:** Resmi HAI-DEF terms bağlantısı mevcut; checkpoint erişimi/koşulları kabul edilmedi. Bu S1 ön kontrolü tarihseldir; güncel S2 arşiv/eksik durumu registry içindedir.

## Araştırma sorusu ve aktarım

Etkin/aktif parametre ile toplam parametre, mimari bağlam ile doğrulanmış kullanım nasıl ayrılır?

**Sınır:** Birincil teknik doküman; makale veya peer-reviewed deney diye sınıflandırılmaz. Sayfa özeti eski aile bilgisi taşıyor; sürüme özgü ana gövde esas, çelişki S3'e açık.

**Bizim çıkarımımız / sınanmamış hipotez:** Bu kaynak kontrollü karşılaştırma adayını tanımlar; biyomedikal özelleşmenin her durumda üstünlüğü iddia edilmez. Aynı gövde, generator-token bütçesi ve üreticiyle temsil etkisi ileride ayrı deneyde incelenebilir. Model/selector/metric seçilmedi.

## Model profili — yalnız resmi kart/metadata ön incelemesi

| Alan | S1 gözlemi / açık konu |
|---|---|
| Mimari / büyüklük | Gemma 4 decoder-only: E4B dense ve A4B MoE; önceki Gemma 3 raporuyla birleştirilmez. Kart: E4B ~8B toplam /4.5B effective; MoE25.2B toplam/3.8B active. Aktif parametre toplam bellek değildir. |
| İlan edilen ve kullanılan bağlam | Kart: E4B128K, MoE256K mimari destek; iki boyutta128K validated ifadesi var. Bu yazar beyanı, bizim özetleme/FT ölçümümüz değil. |
| Ön eğitim / adaptasyon | Medikal post-training; veri/cutoff ve overlap bilinmeyenleri S3. |
| Doğrudan A kanıtı / genel model kıyası | Tam paper deneyleri not_checked_S3; QA, klinik not, lay ve extractive görevler ayrı tutulacak. |
| Full FT / LoRA / QLoRA | Mimari aileye uygunluk ve yayında gerçekten yapılan adaptasyon ayrılacak; not_checked_S3. |
| Tek GPU Colab | Ölçülmedi; seçilen revision, gerçek input/output, KV cache, optimizer/activation ve quantization ile pilot gerekir. |
| Kontaminasyon | Ön eğitim kaynak/cutoff/PMID listesi ve benchmark overlap not_checked_S3; bilinmeyen sıfır sızıntı değildir. |

## Claim sorusu — ayrıntılı doğrulama bekliyor

| Claim ID | Birincil kaynağa sorulacak soru | Kanıt konumu | Durum |
|---|---|---|---|
| P-037-C01 | Etkin/aktif parametre ile toplam parametre, mimari bağlam ile doğrulanmış kullanım nasıl ayrılır? | S1 metadata/abstract/kart kapsamı; deney/tablo/sayfa not_checked_S3 | pending_S3 |

**S3 bilimsel kayıt:** Gerçek görev ve input→target; veri seti/sürüm/split ve bağımsız örnek sayısı; checkpoint/temsil/token bütçesi; training/FT/LoRA/quantization; HPO/early stopping/seed; metric/ölçek ve karşılaştırılan kontroller ayrı kaydedilecek. Önemli sayıda deney+tablo/bölüm/PDF ve basılı sayfa/şekil konumu zorunlu. Okunmayan alan `not_checked_S3`; ancak kontrol sonrası kaynak bildirmiyorsa `not_reported`. Yazarın bulgusu, sınırlılığı, bizim çıkarımımız ve hipotez ayrı kalacak.

**Resmi proje/kart girişi:** [bağlantı](https://developers.google.com/health-ai-developer-foundations/medgemma/model-card); yalnız metadata/kart incelemesi, kod/weights/tokenizer indirme ve çalıştırma yok.

**Devir:** S2 izinli sürüm/arşiv ve lisans; S3 görev/deney/sonuç ve kaynak iddiası kontrolü. Hedef abstract temsil seçimine girmez; supervised selector için etiket türetme yalnız ilgili train fold'unda yapılır, validation seçime ayrılır ve dış test korunur.

## DR kökeni ve yeni katkı izi

Mevcut current/legacy Markdown raporlarında bu kaynağın ad/kimlik anahtarlarıyla doğrudan eşleşme saptanmadı. Bu sınırlı tarama literatürde yokluk iddiası değildir. Araştırmacının D-012 kapsam boşluğu için hedefli keşif; konu düzeyindeki DR4–DR6 örtüşmesi aktif planın kapsam tablosunda tutulur.

## S2 yerel arşiv ve kimlik kontrolü

- **Tam metin:** [Google-2026-MedGemma-2-model-card-snapshot.html](Google-2026-MedGemma-2-model-card-snapshot.html); metadata/hash/yol/izin kaydı registry'dedir.
- **Edinim:** Önceki otomatik arşiv; tekrar indirilmedi, özgün erişim/provenance alanları korundu.
- **Kimlik/sürüm:** Official MedGemma 2 model card HTML snapshot; immutable source revision unavailable. Başlık ve yazarlar ön sayfalardan eşleştirildi; DOI varsa kontrol edildi.
- **İzin sınırı:** No paper-specific reuse license concluded from public availability; keep local only. Okuma/yerel referans saklama ile eğitimde yeniden kullanım ayrı; eğitim izni çıkarılmadı.
- **Kapsam:** Dosya okunabilirliği ve kimlik/bütünlük doğrulaması; deneysel sonuç/claim kontrolü S3'te pending kalır.

## Plan 004 öncesi hedefli doğrulama — 11 Aralık 2026

- **Claim:** `P-037-C02` — yalnız aşağıdaki dar bulgu doğrulandı; önceki geniş `pending_S3` soruları ve ilgisiz deneyler kapanmaz (D-014).
- **Birincil kanıt:** [kaynak](https://developers.google.com/health-ai-developer-foundations/medgemma/model-card); **konum:** resmi kart Model information / Medical record evaluations. Yayın/teknik kart sürümleri birbirinin yerine geçirilmez.
- **Kaynağın bulgusu:** MedGemma 2 kartı E4B için yaklaşık 8B toplam/4.5B effective, MoE için 25.2B toplam/3.8B active parametre ayırır. Medical record evaluations klinik kayıt/epikriz özetleme içerir; bu görev bilimsel tam makaleden author abstract üretimiyle aynı değildir.
- **Proje çıkarımı / sınanmamış hipotez:** Aktif parametreyi GPUda taşınan toplam ağırlıkla karıştırma. MedGemma/1.5/2 envanteri korunur; erişim koşulları, görev aktarımı ve ek indirme maliyeti nedeniyle varsayılan pilot matrisine eklenmez. İlan edilen uzun bağlam ve klinik başarı bizim görevimizin kanıtı değildir; diğer deneyler incelenmedi.
- **Bağlantı:** Plan 004 taslağı; D-005/D-012/D-014/D-016/D-017, C-003. Projede model/selector indirmesi veya deney yapılmadı.
