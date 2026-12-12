# P-043 — BioBERT: a pre-trained biomedical language representation model for biomedical text mining

- **Kimlik:** Jinhyuk Lee et al.; 2020. DOI: 10.1093/bioinformatics/btz682.
- **Sürüm:** arXiv1901.08746v4(2019-10-18); related Bioinformatics2020 publication. Yayın/preprint/kart eşdeğerliği ve değişmez checkpoint revision'ı otomatik kabul edilmez.
- **Doğrulama:** 9 Aralık 2026; `metadata_verified` yalnız başlık/yazar/kalıcı kimlik ve görülen sürüm bilgisi. Sayısal/deneysel sonuç doğrulaması S3'te; S2 arşivi yok.
- **Birincil metadata kaynakları:** [kayıt 1](https://arxiv.org/abs/1901.08746).
- **Öncelik gerekçesi:** P2; Domain/temsil katkısı araştırmaya değer; görev, kontrollü kanıt ve Colab aktarımı henüz sınırlandırılmadığından P1'e otomatik yükseltilmedi.
- **Köken:** Legacy DR1/2'de mevcut; selector rolü derinleştirildi.
- **İlişki:** RQ-REP; D-005, D-009, D-012. Mevcut C-001/C-002 sayımlarına yeni deneysel destek eklemez.
- **Erişim / izin ön incelemesi:** Resmi metadata kaydında PDF/tam metin erişim yolu var; dosya indirilmedi. Kesin paper/code/model/veri lisansları ve yeniden kullanım koşulları S2'de ayrı kontrol edilecek. Bu S1 ön kontrolü tarihseldir; güncel S2 arşiv/eksik durumu registry içindedir.

## Araştırma sorusu ve aktarım

BioBERT cümle/paragraf önem seçimi için hangi pretraining ve görev kanıtını sağlar?

**Sınır:** Encoder-only; pooling ile kaliteli sentence embedding veya etkili summarizer otomatik oluşmaz.

**Bizim çıkarımımız / sınanmamış hipotez:** Bu kaynak kontrollü karşılaştırma adayını tanımlar; biyomedikal özelleşmenin her durumda üstünlüğü iddia edilmez. Aynı gövde, generator-token bütçesi ve üreticiyle temsil etkisi ileride ayrı deneyde incelenebilir. Model/selector/metric seçilmedi.

## Claim sorusu — ayrıntılı doğrulama bekliyor

| Claim ID | Birincil kaynağa sorulacak soru | Kanıt konumu | Durum |
|---|---|---|---|
| P-043-C01 | BioBERT cümle/paragraf önem seçimi için hangi pretraining ve görev kanıtını sağlar? | S1 metadata/abstract/kart kapsamı; deney/tablo/sayfa not_checked_S3 | pending_S3 |

**S3 bilimsel kayıt:** Gerçek görev ve input→target; veri seti/sürüm/split ve bağımsız örnek sayısı; checkpoint/temsil/token bütçesi; training/FT/LoRA/quantization; HPO/early stopping/seed; metric/ölçek ve karşılaştırılan kontroller ayrı kaydedilecek. Önemli sayıda deney+tablo/bölüm/PDF ve basılı sayfa/şekil konumu zorunlu. Okunmayan alan `not_checked_S3`; ancak kontrol sonrası kaynak bildirmiyorsa `not_reported`. Yazarın bulgusu, sınırlılığı, bizim çıkarımımız ve hipotez ayrı kalacak.


**Devir:** S2 izinli sürüm/arşiv ve lisans; S3 görev/deney/sonuç ve kaynak iddiası kontrolü. Hedef abstract temsil seçimine girmez; supervised selector için etiket türetme yalnız ilgili train fold'unda yapılır, validation seçime ayrılır ve dış test korunur.

## DR kökeni ve yeni katkı izi

Aşağıdakiler ad/kimlik eşleşmesidir; rapordaki sonuçlar doğrulanmış kabul edilmez. Ortak model adı, bu sürümün raporda incelendiğini tek başına göstermez.

- `docs/literature/legacy/Chatgpt Deep Research 1.md:117` — Extractive baselines
- `docs/literature/legacy/Chatgpt Deep Research 2.md:85` — ROUGE ve BERTScore neden yetmez?
- `docs/literature/legacy/Claude Deep Research 1.md:8` — TL;DR
- `docs/literature/legacy/Claude Deep Research 2.md:140` — 3.2 Biyomedikal BERTScore varyantları

## S2 yerel arşiv ve kimlik kontrolü

- **Tam metin:** [Lee-2019-BioBERT-snapshot.pdf](Lee-2019-BioBERT-snapshot.pdf); metadata/hash/yol/izin kaydı registry'dedir.
- **Edinim:** Önceki otomatik arşiv; tekrar indirilmedi, özgün erişim/provenance alanları korundu.
- **Kimlik/sürüm:** Bioinformatics published layout with DOI 10.1093/bioinformatics/btz682; exact arXiv revision not printed. Başlık ve yazarlar ön sayfalardan eşleştirildi; DOI varsa kontrol edildi.
- **İzin sınırı:** CC BY 4.0 notice in PDF. Okuma/yerel referans saklama ile eğitimde yeniden kullanım ayrı; eğitim izni çıkarılmadı.
- **Kapsam:** Dosya okunabilirliği ve kimlik/bütünlük doğrulaması; deneysel sonuç/claim kontrolü S3'te pending kalır.

## Plan 004 öncesi hedefli doğrulama — 11 Aralık 2026

- **Claim:** `P-043-C02` — yalnız aşağıdaki dar bulgu doğrulandı; önceki geniş `pending_S3` soruları ve ilgisiz deneyler kapanmaz (D-014).
- **Birincil kanıt:** [kaynak](https://arxiv.org/pdf/1901.08746); **konum:** §3.2–3.3, PDF s.3; resmi DMIS sürüm açıklaması. Yayın/teknik kart sürümleri birbirinin yerine geçirilmez.
- **Kaynağın bulgusu:** BioBERT, BERT başlangıcını biomedical pretraining ile genişletir; §3.2 orijinal BERT-base WordPiece sözlüğünün korunduğunu belirtir. §3.3 denetlenen görevler NER, RE ve QA. Encoderdan mean pooling ile iyi sentence embedding veya summarization selector oluştuğu bu deneylerle gösterilmiş değildir.
- **Proje çıkarımı / sınanmamış hipotez:** BERT-base-cased ile resmi BioBERT-base-cased-v1.2 (DMIS: v1.1 gibi eğitilmiş, LM head ekli) eşleşmesi, aynı pooling/centroid-MMR ve token bütçesinde bir pilot hipotezidir. Sözlük/config eşleşmesi uygulamada doğrulanır. Devam eğitim süresi/verisi de değiştiğinden saf domain bilgisi nedenselliği iddia edilmez; LM head kullanılmaz.
- **Bağlantı:** Plan 004 taslağı; D-005/D-012/D-014/D-016/D-017, C-003. Projede model/selector indirmesi veya deney yapılmadı.
