# P-036 — MedGemma 1.5 Technical Report

- **Kimlik:** Andrew Sellergren et al.; 2026. DOI: 10.48550/arXiv.2604.05081.
- **Sürüm:** arXiv:2604.05081v2 (2026-05-01); v1 2026-04-06. Yayın/preprint/kart eşdeğerliği ve değişmez checkpoint revision'ı otomatik kabul edilmez.
- **Doğrulama:** 9 Aralık 2026; `metadata_verified` yalnız başlık/yazar/kalıcı kimlik ve görülen sürüm bilgisi. Sayısal/deneysel sonuç doğrulaması S3'te; S2 arşivi yok.
- **Birincil metadata kaynakları:** [kayıt 1](https://arxiv.org/abs/2604.05081); [kayıt 2](https://developers.google.com/health-ai-developer-foundations/medgemma/model-card-v1.5).
- **Öncelik gerekçesi:** P2; Domain/temsil katkısı araştırmaya değer; görev, kontrollü kanıt ve Colab aktarımı henüz sınırlandırılmadığından P1'e otomatik yükseltilmedi.
- **Köken:** Güncel resmi sürüm keşfi; DR'deki aile adından ayrı primary report.
- **İlişki:** RQ-MODEL; D-005, D-006, D-012. Mevcut C-001/C-002 sayımlarına yeni deneysel destek eklemez.
- **Erişim / izin ön incelemesi:** Model HAI-DEF terms; paper lisans ayrıntısı S2. Registry arşiv durumu `pending`, `archive: null`; pending erişilemez demek değildir.

## Araştırma sorusu ve aktarım

Uzun EHR/doküman yeteneği bilimsel abstract üretimine hangi şartlarda aktarılabilir?

**Sınır:** 128K ilanı o uzunlukta özetleme veya Colab fine-tuning doğrulaması değildir.

**Bizim çıkarımımız / sınanmamış hipotez:** Bu kaynak kontrollü karşılaştırma adayını tanımlar; biyomedikal özelleşmenin her durumda üstünlüğü iddia edilmez. Aynı gövde, generator-token bütçesi ve üreticiyle temsil etkisi ileride ayrı deneyde incelenebilir. Model/selector/metric seçilmedi.

## Model profili — yalnız resmi kart/metadata ön incelemesi

| Alan | S1 gözlemi / açık konu |
|---|---|
| Mimari / büyüklük | Gemma 3 decoder-only, multimodal instruction-tuned. 4B varyantı (resmi model card). |
| İlan edilen ve kullanılan bağlam | Model card en az 128K desteği bildiriyor; bilimsel özetlemede kullanılan uzunluk not_checked_S3. |
| Ön eğitim / adaptasyon | Tıbbi text/QA/EHR ve görüntü post-training; kapalı/lisanslı kaynak kapsamı S3. |
| Doğrudan A kanıtı / genel model kıyası | Tam paper deneyleri not_checked_S3; QA, klinik not, lay ve extractive görevler ayrı tutulacak. |
| Full FT / LoRA / QLoRA | Mimari aileye uygunluk ve yayında gerçekten yapılan adaptasyon ayrılacak; not_checked_S3. |
| Tek GPU Colab | Ölçülmedi; seçilen revision, gerçek input/output, KV cache, optimizer/activation ve quantization ile pilot gerekir. |
| Kontaminasyon | Ön eğitim kaynak/cutoff/PMID listesi ve benchmark overlap not_checked_S3; bilinmeyen sıfır sızıntı değildir. |

## Claim sorusu — ayrıntılı doğrulama bekliyor

| Claim ID | Birincil kaynağa sorulacak soru | Kanıt konumu | Durum |
|---|---|---|---|
| P-036-C01 | Uzun EHR/doküman yeteneği bilimsel abstract üretimine hangi şartlarda aktarılabilir? | S1 metadata/abstract/kart kapsamı; deney/tablo/sayfa not_checked_S3 | pending_S3 |

**S3 bilimsel kayıt:** Gerçek görev ve input→target; veri seti/sürüm/split ve bağımsız örnek sayısı; checkpoint/temsil/token bütçesi; training/FT/LoRA/quantization; HPO/early stopping/seed; metric/ölçek ve karşılaştırılan kontroller ayrı kaydedilecek. Önemli sayıda deney+tablo/bölüm/PDF ve basılı sayfa/şekil konumu zorunlu. Okunmayan alan `not_checked_S3`; ancak kontrol sonrası kaynak bildirmiyorsa `not_reported`. Yazarın bulgusu, sınırlılığı, bizim çıkarımımız ve hipotez ayrı kalacak.

**Resmi proje/kart girişi:** [bağlantı](https://developers.google.com/health-ai-developer-foundations/medgemma/model-card-v1.5); yalnız metadata/kart incelemesi, kod/weights/tokenizer indirme ve çalıştırma yok.

**Devir:** S2 izinli sürüm/arşiv ve lisans; S3 görev/deney/sonuç ve kaynak iddiası kontrolü. Hedef abstract temsil seçimine girmez; supervised selector için etiket türetme yalnız ilgili train fold'unda yapılır, validation seçime ayrılır ve dış test korunur.

## DR kökeni ve yeni katkı izi

Mevcut current/legacy Markdown raporlarında bu kaynağın ad/kimlik anahtarlarıyla doğrudan eşleşme saptanmadı. Bu sınırlı tarama literatürde yokluk iddiası değildir. Araştırmacının D-012 kapsam boşluğu için hedefli keşif; konu düzeyindeki DR4–DR6 örtüşmesi aktif planın kapsam tablosunda tutulur.

## S2 yerel arşiv ve kimlik kontrolü

- **Tam metin:** [Sellergren-2026-MedGemma-1.5-arxiv-v2.pdf](Sellergren-2026-MedGemma-1.5-arxiv-v2.pdf); metadata/hash/yol/izin kaydı registry'dedir.
- **Edinim:** Önceki otomatik arşiv; tekrar indirilmedi, özgün erişim/provenance alanları korundu.
- **Kimlik/sürüm:** arXiv 2604.05081v2; journal-equivalence unverified. Başlık ve yazarlar ön sayfalardan eşleştirildi; DOI varsa kontrol edildi.
- **İzin sınırı:** No paper-specific reuse license concluded from public availability; keep local only. Okuma/yerel referans saklama ile eğitimde yeniden kullanım ayrı; eğitim izni çıkarılmadı.
- **Kapsam:** Dosya okunabilirliği ve kimlik/bütünlük doğrulaması; deneysel sonuç/claim kontrolü S3'te pending kalır.
