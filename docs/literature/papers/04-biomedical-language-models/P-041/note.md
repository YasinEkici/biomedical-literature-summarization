# P-041 — BioMistral: A Collection of Open-Source Pretrained Large Language Models for Medical Domains

- **Kimlik:** Yanis Labrak, Adrien Bazoge, Emmanuel Morin, Pierre-Antoine Gourraud, Mickael Rouvier, Richard Dufour; 2024. DOI: 10.18653/v1/2024.findings-acl.348.
- **Sürüm:** Findings ACL2024 pp5848–5864; related arXiv2402.10373. Yayın/preprint/kart eşdeğerliği ve değişmez checkpoint revision'ı otomatik kabul edilmez.
- **Doğrulama:** 9 Aralık 2026; `metadata_verified` yalnız başlık/yazar/kalıcı kimlik ve görülen sürüm bilgisi. Sayısal/deneysel sonuç doğrulaması S3'te; S2 arşivi yok.
- **Birincil metadata kaynakları:** [kayıt 1](https://aclanthology.org/2024.findings-acl.348/); [kayıt 2](https://huggingface.co/BioMistral/BioMistral-7B).
- **Öncelik gerekçesi:** P2; Domain/temsil katkısı araştırmaya değer; görev, kontrollü kanıt ve Colab aktarımı henüz sınırlandırılmadığından P1'e otomatik yükseltilmedi.
- **Köken:** Yeni domain-model/uzunluk ayrımı; isimden long-context sonucu çıkarılmadı.
- **İlişki:** RQ-MODEL; D-005, D-006, D-012. Mevcut C-001/C-002 sayımlarına yeni deneysel destek eklemez.
- **Erişim / izin ön incelemesi:** BioMistral-7B kartı Apache-2.0; code/model/data şartları ayrı. Registry arşiv durumu `pending`, `archive: null`; pending erişilemez demek değildir.

## Araştırma sorusu ve aktarım

Medikal decoder ve quantization kanıtı, makale özetleme ve aynı-bütçeli kıyas açısından ne sağlar?

**Sınır:** QA kıyası A başarısı değildir. Model card'daki sequence2048 değeri mimari maximum veya uzun makale başarısı diye sunulmaz.

**Bizim çıkarımımız / sınanmamış hipotez:** Bu kaynak kontrollü karşılaştırma adayını tanımlar; biyomedikal özelleşmenin her durumda üstünlüğü iddia edilmez. Aynı gövde, generator-token bütçesi ve üreticiyle temsil etkisi ileride ayrı deneyde incelenebilir. Model/selector/metric seçilmedi.

## Model profili — yalnız resmi kart/metadata ön incelemesi

| Alan | S1 gözlemi / açık konu |
|---|---|
| Mimari / büyüklük | Mistral tabanlı decoder-only, continued pretraining. 7B aile etiketi. |
| İlan edilen ve kullanılan bağlam | Model card'daki further-pretrained sequence length2048; mimari maksimum ve paper'daki deney uzunlukları ayrıca S3. |
| Ön eğitim / adaptasyon | PMC üzerine domain adaptation; overlap/cutoff S3. |
| Doğrudan A kanıtı / genel model kıyası | Tam paper deneyleri not_checked_S3; QA, klinik not, lay ve extractive görevler ayrı tutulacak. |
| Full FT / LoRA / QLoRA | Mimari aileye uygunluk ve yayında gerçekten yapılan adaptasyon ayrılacak; not_checked_S3. |
| Tek GPU Colab | Ölçülmedi; seçilen revision, gerçek input/output, KV cache, optimizer/activation ve quantization ile pilot gerekir. |
| Kontaminasyon | Ön eğitim kaynak/cutoff/PMID listesi ve benchmark overlap not_checked_S3; bilinmeyen sıfır sızıntı değildir. |

## Claim sorusu — ayrıntılı doğrulama bekliyor

| Claim ID | Birincil kaynağa sorulacak soru | Kanıt konumu | Durum |
|---|---|---|---|
| P-041-C01 | Medikal decoder ve quantization kanıtı, makale özetleme ve aynı-bütçeli kıyas açısından ne sağlar? | S1 metadata/abstract/kart kapsamı; deney/tablo/sayfa not_checked_S3 | pending_S3 |

**S3 bilimsel kayıt:** Gerçek görev ve input→target; veri seti/sürüm/split ve bağımsız örnek sayısı; checkpoint/temsil/token bütçesi; training/FT/LoRA/quantization; HPO/early stopping/seed; metric/ölçek ve karşılaştırılan kontroller ayrı kaydedilecek. Önemli sayıda deney+tablo/bölüm/PDF ve basılı sayfa/şekil konumu zorunlu. Okunmayan alan `not_checked_S3`; ancak kontrol sonrası kaynak bildirmiyorsa `not_reported`. Yazarın bulgusu, sınırlılığı, bizim çıkarımımız ve hipotez ayrı kalacak.

**Resmi proje/kart girişi:** [bağlantı](https://huggingface.co/BioMistral/BioMistral-7B); yalnız metadata/kart incelemesi, kod/weights/tokenizer indirme ve çalıştırma yok.

**Devir:** S2 izinli sürüm/arşiv ve lisans; S3 görev/deney/sonuç ve kaynak iddiası kontrolü. Hedef abstract temsil seçimine girmez; supervised selector için etiket türetme yalnız ilgili train fold'unda yapılır, validation seçime ayrılır ve dış test korunur.

## DR kökeni ve yeni katkı izi

Aşağıdakiler ad/kimlik eşleşmesidir; rapordaki sonuçlar doğrulanmış kabul edilmez. Ortak model adı, bu sürümün raporda incelendiğini tek başına göstermez.

- `docs/literature/legacy/Claude Deep Research 1.md:167` — 5.2 Üretici (abstractive) modeller

## S2 yerel arşiv ve kimlik kontrolü

- **Tam metin:** [Labrak-2024-BioMistral-snapshot.pdf](Labrak-2024-BioMistral-snapshot.pdf); metadata/hash/yol/izin kaydı registry'dedir.
- **Edinim:** Önceki otomatik arşiv; tekrar indirilmedi, özgün erişim/provenance alanları korundu.
- **Kimlik/sürüm:** PDF layout/version examined; exact revision unconfirmed. Başlık ve yazarlar ön sayfalardan eşleştirildi; DOI varsa kontrol edildi.
- **İzin sınırı:** No paper-specific reuse license concluded from public availability; keep local only. Okuma/yerel referans saklama ile eğitimde yeniden kullanım ayrı; eğitim izni çıkarılmadı.
- **Kapsam:** Dosya okunabilirliği ve kimlik/bütünlük doğrulaması; deneysel sonuç/claim kontrolü S3'te pending kalır.
