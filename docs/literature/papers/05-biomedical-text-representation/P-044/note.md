# P-044 — Domain-Specific Language Model Pretraining for Biomedical Natural Language Processing

- **Kimlik:** Yu Gu et al.; 2021. DOI: 10.1145/3458754.
- **Sürüm:** arXiv2007.15779v6(2021-09-16); related ACM publication. Yayın/preprint/kart eşdeğerliği ve değişmez checkpoint revision'ı otomatik kabul edilmez.
- **Doğrulama:** 9 Aralık 2026; `metadata_verified` yalnız başlık/yazar/kalıcı kimlik ve görülen sürüm bilgisi. Sayısal/deneysel sonuç doğrulaması S3'te; S2 arşivi yok.
- **Birincil metadata kaynakları:** [kayıt 1](https://arxiv.org/abs/2007.15779); [kayıt 2](https://huggingface.co/microsoft/BiomedNLP-BiomedBERT-base-uncased-abstract-fulltext).
- **Öncelik gerekçesi:** P2; Domain/temsil katkısı araştırmaya değer; görev, kontrollü kanıt ve Colab aktarımı henüz sınırlandırılmadığından P1'e otomatik yükseltilmedi.
- **Köken:** Legacy DR1/2'de mevcut; ad tekilleştirmesi/selector sorusu yeni.
- **İlişki:** RQ-REP; D-005, D-009, D-012. Mevcut C-001/C-002 sayımlarına yeni deneysel destek eklemez.
- **Erişim / izin ön incelemesi:** Seçili model card MIT; paper ve veri koşulları ayrı. Registry arşiv durumu `pending`, `archive: null`; pending erişilemez demek değildir.

## Araştırma sorusu ve aktarım

PubMedBERT/BiomedBERT'in domain ön eğitimi ve vocab etkisi kompakt selector için nasıl sınanmalı?

**Sınır:** PubMedBERT→BiomedBERT ad değişimi aynı aile; abstracts-only ve abstracts+fulltext varyantı ayrı. QA/BLURB sonucu summary seçimine doğrudan taşınmaz.

**Bizim çıkarımımız / sınanmamış hipotez:** Bu kaynak kontrollü karşılaştırma adayını tanımlar; biyomedikal özelleşmenin her durumda üstünlüğü iddia edilmez. Aynı gövde, generator-token bütçesi ve üreticiyle temsil etkisi ileride ayrı deneyde incelenebilir. Model/selector/metric seçilmedi.

## Claim sorusu — ayrıntılı doğrulama bekliyor

| Claim ID | Birincil kaynağa sorulacak soru | Kanıt konumu | Durum |
|---|---|---|---|
| P-044-C01 | PubMedBERT/BiomedBERT'in domain ön eğitimi ve vocab etkisi kompakt selector için nasıl sınanmalı? | S1 metadata/abstract/kart kapsamı; deney/tablo/sayfa not_checked_S3 | pending_S3 |

**S3 bilimsel kayıt:** Gerçek görev ve input→target; veri seti/sürüm/split ve bağımsız örnek sayısı; checkpoint/temsil/token bütçesi; training/FT/LoRA/quantization; HPO/early stopping/seed; metric/ölçek ve karşılaştırılan kontroller ayrı kaydedilecek. Önemli sayıda deney+tablo/bölüm/PDF ve basılı sayfa/şekil konumu zorunlu. Okunmayan alan `not_checked_S3`; ancak kontrol sonrası kaynak bildirmiyorsa `not_reported`. Yazarın bulgusu, sınırlılığı, bizim çıkarımımız ve hipotez ayrı kalacak.


**Devir:** S2 izinli sürüm/arşiv ve lisans; S3 görev/deney/sonuç ve kaynak iddiası kontrolü. Hedef abstract temsil seçimine girmez; supervised selector için etiket türetme yalnız ilgili train fold'unda yapılır, validation seçime ayrılır ve dış test korunur.

## DR kökeni ve yeni katkı izi

Aşağıdakiler ad/kimlik eşleşmesidir; rapordaki sonuçlar doğrulanmış kabul edilmez. Ortak model adı, bu sürümün raporda incelendiğini tek başına göstermez.

- `docs/literature/legacy/Chatgpt Deep Research 1.md:117` — Extractive baselines
- `docs/literature/legacy/Chatgpt Deep Research 2.md:85` — ROUGE ve BERTScore neden yetmez?
- `docs/literature/legacy/Claude Deep Research 1.md:8` — TL;DR
- `docs/literature/legacy/Claude Deep Research 2.md:140` — 3.2 Biyomedikal BERTScore varyantları

## S2 yerel arşiv ve kimlik kontrolü

- **Tam metin:** [Gu-2021-PubMedBERT-arxiv-v6.pdf](Gu-2021-PubMedBERT-arxiv-v6.pdf); metadata/hash/yol/izin kaydı registry'dedir.
- **Edinim:** Önceki otomatik arşiv; tekrar indirilmedi, özgün erişim/provenance alanları korundu.
- **Kimlik/sürüm:** arXiv 2007.15779v6; journal-equivalence unverified. Başlık ve yazarlar ön sayfalardan eşleştirildi; DOI varsa kontrol edildi.
- **İzin sınırı:** No paper-specific reuse license concluded from public availability; keep local only. Okuma/yerel referans saklama ile eğitimde yeniden kullanım ayrı; eğitim izni çıkarılmadı.
- **Kapsam:** Dosya okunabilirliği ve kimlik/bütünlük doğrulaması; deneysel sonuç/claim kontrolü S3'te pending kalır.
