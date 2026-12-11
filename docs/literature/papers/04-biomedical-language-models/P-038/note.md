# P-038 — SciFive: a text-to-text transformer model for biomedical literature

- **Kimlik:** Long N. Phan, James T. Anibal et al.; 2021. DOI: 10.48550/arXiv.2106.03598.
- **Sürüm:** arXiv:2106.03598v1 (2021-05-28). Yayın/preprint/kart eşdeğerliği ve değişmez checkpoint revision'ı otomatik kabul edilmez.
- **Doğrulama:** 9 Aralık 2026; `metadata_verified` yalnız başlık/yazar/kalıcı kimlik ve görülen sürüm bilgisi. Sayısal/deneysel sonuç doğrulaması S3'te; S2 arşivi yok.
- **Birincil metadata kaynakları:** [kayıt 1](https://arxiv.org/abs/2106.03598); [kayıt 2](https://huggingface.co/razent/SciFive-base-Pubmed_PMC).
- **Öncelik gerekçesi:** P2; Domain/temsil katkısı araştırmaya değer; görev, kontrollü kanıt ve Colab aktarımı henüz sınırlandırılmadığından P1'e otomatik yükseltilmedi.
- **Köken:** Legacy DR1'de mevcut; kompakt full-text temsiline aktarım sorusu yeni.
- **İlişki:** RQ-MODEL; D-005, D-006, D-012. Mevcut C-001/C-002 sayımlarına yeni deneysel destek eklemez.
- **Erişim / izin ön incelemesi:** Model card erişilebilir; açık lisans etiketi saptanmadı, izin verildi sayılmaz. Bu S1 ön kontrolü tarihseldir; güncel S2 arşiv/eksik durumu registry içindedir.

## Araştırma sorusu ve aktarım

Biyomedikal T5, kompakt gövde temsilinden abstract üretmek için nasıl bir adaydır?

**Sınır:** Metadata abstract'ında QA/NER/RE/NLI var; doğrudan full-text→abstract deneyinin varlığı veya yokluğu tüm paper okunmadan kesinleştirilmez.

**Bizim çıkarımımız / sınanmamış hipotez:** Bu kaynak kontrollü karşılaştırma adayını tanımlar; biyomedikal özelleşmenin her durumda üstünlüğü iddia edilmez. Aynı gövde, generator-token bütçesi ve üreticiyle temsil etkisi ileride ayrı deneyde incelenebilir. Model/selector/metric seçilmedi.

## Model profili — yalnız resmi kart/metadata ön incelemesi

| Alan | S1 gözlemi / açık konu |
|---|---|
| Mimari / büyüklük | T5 encoder–decoder; encoder-only değildir. base/large ailesi; kesin parametre/revision not_checked_S3. |
| İlan edilen ve kullanılan bağlam | Uzun bağlam desteği varsayılmadı; ilan edilen/deneysel input sınırı S3. |
| Ön eğitim / adaptasyon | PubMed/PMC varyantları; model card ile eşleştirilecek. |
| Doğrudan A kanıtı / genel model kıyası | Tam paper deneyleri not_checked_S3; QA, klinik not, lay ve extractive görevler ayrı tutulacak. |
| Full FT / LoRA / QLoRA | Mimari aileye uygunluk ve yayında gerçekten yapılan adaptasyon ayrılacak; not_checked_S3. |
| Tek GPU Colab | Ölçülmedi; seçilen revision, gerçek input/output, KV cache, optimizer/activation ve quantization ile pilot gerekir. |
| Kontaminasyon | Ön eğitim kaynak/cutoff/PMID listesi ve benchmark overlap not_checked_S3; bilinmeyen sıfır sızıntı değildir. |

## Claim sorusu — ayrıntılı doğrulama bekliyor

| Claim ID | Birincil kaynağa sorulacak soru | Kanıt konumu | Durum |
|---|---|---|---|
| P-038-C01 | Biyomedikal T5, kompakt gövde temsilinden abstract üretmek için nasıl bir adaydır? | S1 metadata/abstract/kart kapsamı; deney/tablo/sayfa not_checked_S3 | pending_S3 |

**S3 bilimsel kayıt:** Gerçek görev ve input→target; veri seti/sürüm/split ve bağımsız örnek sayısı; checkpoint/temsil/token bütçesi; training/FT/LoRA/quantization; HPO/early stopping/seed; metric/ölçek ve karşılaştırılan kontroller ayrı kaydedilecek. Önemli sayıda deney+tablo/bölüm/PDF ve basılı sayfa/şekil konumu zorunlu. Okunmayan alan `not_checked_S3`; ancak kontrol sonrası kaynak bildirmiyorsa `not_reported`. Yazarın bulgusu, sınırlılığı, bizim çıkarımımız ve hipotez ayrı kalacak.

**Resmi proje/kart girişi:** [bağlantı](https://github.com/razent/SciFive); yalnız metadata/kart incelemesi, kod/weights/tokenizer indirme ve çalıştırma yok.

**Devir:** S2 izinli sürüm/arşiv ve lisans; S3 görev/deney/sonuç ve kaynak iddiası kontrolü. Hedef abstract temsil seçimine girmez; supervised selector için etiket türetme yalnız ilgili train fold'unda yapılır, validation seçime ayrılır ve dış test korunur.

## DR kökeni ve yeni katkı izi

Aşağıdakiler ad/kimlik eşleşmesidir; rapordaki sonuçlar doğrulanmış kabul edilmez. Ortak model adı, bu sürümün raporda incelendiğini tek başına göstermez.

- `docs/literature/legacy/Chatgpt Deep Research 1.md:130` — Abstractive modeller
- `docs/literature/legacy/Claude Deep Research 1.md:8` — TL;DR

## S2 yerel arşiv ve kimlik kontrolü

- **Tam metin:** [Phan-2021-SciFive-arxiv-v1.pdf](Phan-2021-SciFive-arxiv-v1.pdf); metadata/hash/yol/izin kaydı registry'dedir.
- **Edinim:** Önceki otomatik arşiv; tekrar indirilmedi, özgün erişim/provenance alanları korundu.
- **Kimlik/sürüm:** arXiv 2106.03598v1; journal-equivalence unverified. Başlık ve yazarlar ön sayfalardan eşleştirildi; DOI varsa kontrol edildi.
- **İzin sınırı:** No paper-specific reuse license concluded from public availability; keep local only. Okuma/yerel referans saklama ile eğitimde yeniden kullanım ayrı; eğitim izni çıkarılmadı.
- **Kapsam:** Dosya okunabilirliği ve kimlik/bütünlük doğrulaması; deneysel sonuç/claim kontrolü S3'te pending kalır.

## Plan 004 öncesi hedefli doğrulama — 11 Aralık 2026

- **Claim:** `P-038-C02` — yalnız aşağıdaki dar bulgu doğrulandı; önceki geniş `pending_S3` soruları ve ilgisiz deneyler kapanmaz (D-014).
- **Birincil kanıt:** [kaynak](https://arxiv.org/pdf/2106.03598); **konum:** arXiv v1 §4–5, özellikle Tablo 2, PDF s.4. Yayın/teknik kart sürümleri birbirinin yerine geçirilmez.
- **Kaynağın bulgusu:** SciFive T5 tabanlı biyomedikal üretici mimaridir. İncelenen görevler NER, relation extraction, classification, inference ve BioASQ factoid QA içerir; Tablo 2 input uzunlukları 256/512 gibi görev ayarlarıdır. Çalışmada doğrudan bilimsel tam gövdeden author abstract üretimi sonucu doğrulanmadı.
- **Proje çıkarımı / sınanmamış hipotez:** Kompakt biyomedikal üretici alternatifi olarak kalır; QA sonucu full-text summarization üstünlüğü değildir. Weight revision/izin ve gerçek uzunluk uygulamada ayrıca kontrol edilir. Plan 004 bütün domain modellerini koşmak zorunda değildir.
- **Bağlantı:** Plan 004 taslağı; D-005/D-012/D-014/D-016/D-017, C-003. Projede model/selector indirmesi veya deney yapılmadı.
