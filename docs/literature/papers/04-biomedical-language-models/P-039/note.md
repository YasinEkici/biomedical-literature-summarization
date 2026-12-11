# P-039 — BioBART: Pretraining and Evaluation of A Biomedical Generative Language Model

- **Kimlik:** Hongyi Yuan, Zheng Yuan, Ruyi Gan, Jiaxing Zhang, Yutao Xie, Sheng Yu; 2022. DOI: 10.18653/v1/2022.bionlp-1.9.
- **Sürüm:** BioNLP 2022 published, pp97–109; related arXiv:2204.03905. Yayın/preprint/kart eşdeğerliği ve değişmez checkpoint revision'ı otomatik kabul edilmez.
- **Doğrulama:** 9 Aralık 2026; `metadata_verified` yalnız başlık/yazar/kalıcı kimlik ve görülen sürüm bilgisi. Sayısal/deneysel sonuç doğrulaması S3'te; S2 arşivi yok.
- **Birincil metadata kaynakları:** [kayıt 1](https://aclanthology.org/2022.bionlp-1.9/); [kayıt 2](https://huggingface.co/GanjinZero/biobart-base); [kayıt 3](https://github.com/GanjinZero/BioBART).
- **Öncelik gerekçesi:** P2; Domain/temsil katkısı araştırmaya değer; görev, kontrollü kanıt ve Colab aktarımı henüz sınırlandırılmadığından P1'e otomatik yükseltilmedi.
- **Köken:** Legacy DR1'de mevcut; genel/Bio aynı-generator kontrollü temsil bağlantısı genişletildi.
- **İlişki:** RQ-MODEL; D-005, D-006, D-012. Mevcut C-001/C-002 sayımlarına yeni deneysel destek eklemez.
- **Erişim / izin ön incelemesi:** Seçili biobart-base kartında Apache-2.0; paper/code/veri lisansı ayrı ve tüm varyantlara aktarılmaz. Bu S1 ön kontrolü tarihseldir; güncel S2 arşiv/eksik durumu registry içindedir.

## Araştırma sorusu ve aktarım

BART ile BioBART kıyasındaki özetleme görevi bizim makale→abstract görevimizle aynı mı?

**Sınır:** Summarization etiketi tek başına tam makale→abstract veya uzun bağlam kanıtı değildir; görev ve input/target S3.

**Bizim çıkarımımız / sınanmamış hipotez:** Bu kaynak kontrollü karşılaştırma adayını tanımlar; biyomedikal özelleşmenin her durumda üstünlüğü iddia edilmez. Aynı gövde, generator-token bütçesi ve üreticiyle temsil etkisi ileride ayrı deneyde incelenebilir. Model/selector/metric seçilmedi.

## Model profili — yalnız resmi kart/metadata ön incelemesi

| Alan | S1 gözlemi / açık konu |
|---|---|
| Mimari / büyüklük | BART encoder–decoder; PubMed abstract domain adaptation. base/large; karttaki yuvarlak boyut kesin parametre ölçümü sayılmaz. |
| İlan edilen ve kullanılan bağlam | Girdi sınırı ve fiili kullanılan uzunluk S3; uzun-context model diye etiketlenmedi. |
| Ön eğitim / adaptasyon | Yayın metadata'sı PubMed abstracts üzerinde continued pretraining bildiriyor. |
| Doğrudan A kanıtı / genel model kıyası | Tam paper deneyleri not_checked_S3; QA, klinik not, lay ve extractive görevler ayrı tutulacak. |
| Full FT / LoRA / QLoRA | Mimari aileye uygunluk ve yayında gerçekten yapılan adaptasyon ayrılacak; not_checked_S3. |
| Tek GPU Colab | Ölçülmedi; seçilen revision, gerçek input/output, KV cache, optimizer/activation ve quantization ile pilot gerekir. |
| Kontaminasyon | Ön eğitim kaynak/cutoff/PMID listesi ve benchmark overlap not_checked_S3; bilinmeyen sıfır sızıntı değildir. |

## Claim sorusu — ayrıntılı doğrulama bekliyor

| Claim ID | Birincil kaynağa sorulacak soru | Kanıt konumu | Durum |
|---|---|---|---|
| P-039-C01 | BART ile BioBART kıyasındaki özetleme görevi bizim makale→abstract görevimizle aynı mı? | S1 metadata/abstract/kart kapsamı; deney/tablo/sayfa not_checked_S3 | pending_S3 |

**S3 bilimsel kayıt:** Gerçek görev ve input→target; veri seti/sürüm/split ve bağımsız örnek sayısı; checkpoint/temsil/token bütçesi; training/FT/LoRA/quantization; HPO/early stopping/seed; metric/ölçek ve karşılaştırılan kontroller ayrı kaydedilecek. Önemli sayıda deney+tablo/bölüm/PDF ve basılı sayfa/şekil konumu zorunlu. Okunmayan alan `not_checked_S3`; ancak kontrol sonrası kaynak bildirmiyorsa `not_reported`. Yazarın bulgusu, sınırlılığı, bizim çıkarımımız ve hipotez ayrı kalacak.

**Resmi proje/kart girişi:** [bağlantı](https://github.com/GanjinZero/BioBART); yalnız metadata/kart incelemesi, kod/weights/tokenizer indirme ve çalıştırma yok.

**Devir:** S2 izinli sürüm/arşiv ve lisans; S3 görev/deney/sonuç ve kaynak iddiası kontrolü. Hedef abstract temsil seçimine girmez; supervised selector için etiket türetme yalnız ilgili train fold'unda yapılır, validation seçime ayrılır ve dış test korunur.

## DR kökeni ve yeni katkı izi

Aşağıdakiler ad/kimlik eşleşmesidir; rapordaki sonuçlar doğrulanmış kabul edilmez. Ortak model adı, bu sürümün raporda incelendiğini tek başına göstermez.

- `docs/literature/legacy/Chatgpt Deep Research 1.md:13` — Yönetici özeti ve görev tanımının kesinleştirilmesi
- `docs/literature/legacy/Claude Deep Research 1.md:8` — TL;DR

## S2 yerel arşiv ve kimlik kontrolü

- **Tam metin:** [Yuan-2022-BioBART-snapshot.pdf](Yuan-2022-BioBART-snapshot.pdf); metadata/hash/yol/izin kaydı registry'dedir.
- **Edinim:** Önceki otomatik arşiv; tekrar indirilmedi, özgün erişim/provenance alanları korundu.
- **Kimlik/sürüm:** PDF layout/version examined; exact revision unconfirmed. Başlık ve yazarlar ön sayfalardan eşleştirildi; DOI varsa kontrol edildi.
- **İzin sınırı:** No paper-specific reuse license concluded from public availability; keep local only. Okuma/yerel referans saklama ile eğitimde yeniden kullanım ayrı; eğitim izni çıkarılmadı.
- **Kapsam:** Dosya okunabilirliği ve kimlik/bütünlük doğrulaması; deneysel sonuç/claim kontrolü S3'te pending kalır.

## Plan 004 öncesi hedefli doğrulama — 11 Aralık 2026

- **Claim:** `P-039-C02` — yalnız aşağıdaki dar bulgu doğrulandı; önceki geniş `pending_S3` soruları ve ilgisiz deneyler kapanmaz (D-014).
- **Birincil kanıt:** [kaynak](https://aclanthology.org/2022.bionlp-1.9.pdf); **konum:** §5.1, §5.2.2, Tablo 1/3; PDF s.4–6 / basılı s.100–102. Yayın/teknik kart sürümleri birbirinin yerine geçirilmez.
- **Kaynağın bulgusu:** BioBART, BARTı PubMed abstractları üzerinde devam ön eğitimine alır; §5.1 mimari giriş sınırı 1024 iken ön eğitim metinlerinin 512 tokenda kesildiğini açıklar. Summarization görevleri hasta-doktor diyalogu, sağlık sorusu veya cevap özetleri içerir; Tablo 3 bütün veri setlerinde domain model kazancı göstermez.
- **Proje çıkarımı / sınanmamış hipotez:** GanjinZero/biobart-base (resmi kart Apache-2.0) kompakt alan modeli için tek koşullu probe adayıdır. Bu, uzun makaleden abstract üretimi için doğrudan üstünlük veya native long-context kanıtı değildir. FLAN ile fark yalnız biomedical pretraining etkisi olarak adlandırılamaz.
- **Bağlantı:** Plan 004 taslağı; D-005/D-012/D-014/D-016/D-017, C-003. Projede model/selector indirmesi veya deney yapılmadı.
