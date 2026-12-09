# P-042 — PMC-LLaMA: toward building open-source language models for medicine

- **Kimlik:** Chaoyi Wu, Weixiong Lin, Xiaoman Zhang, Ya Zhang, Weidi Xie, Yanfeng Wang; 2024. DOI: 10.1093/jamia/ocae045.
- **Sürüm:** JAMIA31(9):1833–1843; related arXiv2304.14454v3 (2023-08-25). Yayın/preprint/kart eşdeğerliği ve değişmez checkpoint revision'ı otomatik kabul edilmez.
- **Doğrulama:** 9 Aralık 2026; `metadata_verified` yalnız başlık/yazar/kalıcı kimlik ve görülen sürüm bilgisi. Sayısal/deneysel sonuç doğrulaması S3'te; S2 arşivi yok.
- **Birincil metadata kaynakları:** [kayıt 1](https://academic.oup.com/jamia/article-abstract/31/9/1833/7645318); [kayıt 2](https://arxiv.org/abs/2304.14454); [kayıt 3](https://github.com/chaoyi-wu/PMC-LLaMA).
- **Öncelik gerekçesi:** P2; Domain/temsil katkısı araştırmaya değer; görev, kontrollü kanıt ve Colab aktarımı henüz sınırlandırılmadığından P1'e otomatik yükseltilmedi.
- **Köken:** DR4 Chen kıyasındaki PMC-LLaMA zaten var; ağırlık/sürüm/bağlam/contamination matrisi yeni.
- **İlişki:** RQ-MODEL; D-005, D-006, D-012. Mevcut C-001/C-002 sayımlarına yeni deneysel destek eklemez.
- **Erişim / izin ön incelemesi:** Resmi proje bağlantısı görüldü; inherited LLaMA ve checkpoint koşulları S2, open-source etiketi yeterli değil. Registry arşiv durumu `pending`, `archive: null`; pending erişilemez demek değildir.

## Araştırma sorusu ve aktarım

PMC ön eğitimi, model sürümleri ve Chen'deki karşılaştırma A için hangi kanıtı veriyor?

**Sınır:** 7B/13B farklı sürümler birleştirilmez; QA sonucu doğrudan abstract kanıtı değil. PMC metinleri ön eğitim overlap riski oluşturabilir, kesin kontaminasyon gösterilmiş değil.

**Bizim çıkarımımız / sınanmamış hipotez:** Bu kaynak kontrollü karşılaştırma adayını tanımlar; biyomedikal özelleşmenin her durumda üstünlüğü iddia edilmez. Aynı gövde, generator-token bütçesi ve üreticiyle temsil etkisi ileride ayrı deneyde incelenebilir. Model/selector/metric seçilmedi.

## Model profili — yalnız resmi kart/metadata ön incelemesi

| Alan | S1 gözlemi / açık konu |
|---|---|
| Mimari / büyüklük | LLaMA decoder-only; tıbbi knowledge injection ve instruction tuning. Project7B ve paper13B sürümleri ayrı takip. |
| İlan edilen ve kullanılan bağlam | Sürüme özgü configured/used input not_checked_S3; uzun bağlam varsayılmadı. |
| Ön eğitim / adaptasyon | Biyomedikal makale/kitap ve instruction; cutoff/PMID çakışması S3. |
| Doğrudan A kanıtı / genel model kıyası | Tam paper deneyleri not_checked_S3; QA, klinik not, lay ve extractive görevler ayrı tutulacak. |
| Full FT / LoRA / QLoRA | Mimari aileye uygunluk ve yayında gerçekten yapılan adaptasyon ayrılacak; not_checked_S3. |
| Tek GPU Colab | Ölçülmedi; seçilen revision, gerçek input/output, KV cache, optimizer/activation ve quantization ile pilot gerekir. |
| Kontaminasyon | Ön eğitim kaynak/cutoff/PMID listesi ve benchmark overlap not_checked_S3; bilinmeyen sıfır sızıntı değildir. |

## Claim sorusu — ayrıntılı doğrulama bekliyor

| Claim ID | Birincil kaynağa sorulacak soru | Kanıt konumu | Durum |
|---|---|---|---|
| P-042-C01 | PMC ön eğitimi, model sürümleri ve Chen'deki karşılaştırma A için hangi kanıtı veriyor? | S1 metadata/abstract/kart kapsamı; deney/tablo/sayfa not_checked_S3 | pending_S3 |

**S3 bilimsel kayıt:** Gerçek görev ve input→target; veri seti/sürüm/split ve bağımsız örnek sayısı; checkpoint/temsil/token bütçesi; training/FT/LoRA/quantization; HPO/early stopping/seed; metric/ölçek ve karşılaştırılan kontroller ayrı kaydedilecek. Önemli sayıda deney+tablo/bölüm/PDF ve basılı sayfa/şekil konumu zorunlu. Okunmayan alan `not_checked_S3`; ancak kontrol sonrası kaynak bildirmiyorsa `not_reported`. Yazarın bulgusu, sınırlılığı, bizim çıkarımımız ve hipotez ayrı kalacak.

**Resmi proje/kart girişi:** [bağlantı](https://github.com/chaoyi-wu/PMC-LLaMA); yalnız metadata/kart incelemesi, kod/weights/tokenizer indirme ve çalıştırma yok.

**Devir:** S2 izinli sürüm/arşiv ve lisans; S3 görev/deney/sonuç ve kaynak iddiası kontrolü. Hedef abstract temsil seçimine girmez; supervised selector için etiket türetme yalnız ilgili train fold'unda yapılır, validation seçime ayrılır ve dış test korunur.

## DR kökeni ve yeni katkı izi

Aşağıdakiler ad/kimlik eşleşmesidir; rapordaki sonuçlar doğrulanmış kabul edilmez. Ortak model adı, bu sürümün raporda incelendiğini tek başına göstermez.

- `docs/literature/current/Claude Deep Research 4.md:31` — 2. Kanıt tablosu (deney düzeyinde)

## S2 yerel arşiv ve kimlik kontrolü

- **Tam metin:** [Wu-2023-PMC-LLaMA-arxiv-v3.pdf](Wu-2023-PMC-LLaMA-arxiv-v3.pdf); metadata/hash/yol/izin kaydı registry'dedir.
- **Edinim:** Önceki otomatik arşiv; tekrar indirilmedi, özgün erişim/provenance alanları korundu.
- **Kimlik/sürüm:** arXiv 2304.14454v3; journal-equivalence unverified. Başlık ve yazarlar ön sayfalardan eşleştirildi; DOI varsa kontrol edildi.
- **İzin sınırı:** No paper-specific reuse license concluded from public availability; keep local only. Okuma/yerel referans saklama ile eğitimde yeniden kullanım ayrı; eğitim izni çıkarılmadı.
- **Kapsam:** Dosya okunabilirliği ve kimlik/bütünlük doğrulaması; deneysel sonuç/claim kontrolü S3'te pending kalır.
