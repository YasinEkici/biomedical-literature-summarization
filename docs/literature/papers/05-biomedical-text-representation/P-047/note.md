# P-047 — BioSentVec: creating sentence embeddings for biomedical texts

- **Kimlik:** Qingyu Chen, Yifan Peng, Zhiyong Lu; 2019. DOI: 10.1109/ICHI.2019.8904728.
- **Sürüm:** ICHI2019; arXiv1810.09302v6(2020-01-24). Yayın/preprint/kart eşdeğerliği ve değişmez checkpoint revision'ı otomatik kabul edilmez.
- **Doğrulama:** 9 Aralık 2026; `metadata_verified` yalnız başlık/yazar/kalıcı kimlik ve görülen sürüm bilgisi. Sayısal/deneysel sonuç doğrulaması S3'te; S2 arşivi yok.
- **Birincil metadata kaynakları:** [kayıt 1](https://arxiv.org/abs/1810.09302); [kayıt 2](https://github.com/ncbi-nlp/BioSentVec).
- **Öncelik gerekçesi:** P2; Domain/temsil katkısı araştırmaya değer; görev, kontrollü kanıt ve Colab aktarımı henüz sınırlandırılmadığından P1'e otomatik yükseltilmedi.
- **Köken:** Sentence embedding boşluğu için hedefli yeni kaynak.
- **İlişki:** RQ-REP; D-005, D-009, D-012. Mevcut C-001/C-002 sayımlarına yeni deneysel destek eklemez.
- **Erişim / izin ön incelemesi:** Resmi metadata kaydında PDF/tam metin erişim yolu var; dosya indirilmedi. Kesin paper/code/model/veri lisansları ve yeniden kullanım koşulları S2'de ayrı kontrol edilecek. Registry arşiv durumu `pending`, `archive: null`; pending erişilemez demek değildir.

## Araştırma sorusu ve aktarım

Biyomedikal cümle benzerliği embedding'i önem/çeşitlilik seçimine hangi sınırlı kanıtı sağlar?

**Sınır:** Benzerlik salience veya abstract başarısı değildir; model boyutu/depolama/runtime ve pooling S3, indirme yok.

**Bizim çıkarımımız / sınanmamış hipotez:** Bu kaynak kontrollü karşılaştırma adayını tanımlar; biyomedikal özelleşmenin her durumda üstünlüğü iddia edilmez. Aynı gövde, generator-token bütçesi ve üreticiyle temsil etkisi ileride ayrı deneyde incelenebilir. Model/selector/metric seçilmedi.

## Claim sorusu — ayrıntılı doğrulama bekliyor

| Claim ID | Birincil kaynağa sorulacak soru | Kanıt konumu | Durum |
|---|---|---|---|
| P-047-C01 | Biyomedikal cümle benzerliği embedding'i önem/çeşitlilik seçimine hangi sınırlı kanıtı sağlar? | S1 metadata/abstract/kart kapsamı; deney/tablo/sayfa not_checked_S3 | pending_S3 |

**S3 bilimsel kayıt:** Gerçek görev ve input→target; veri seti/sürüm/split ve bağımsız örnek sayısı; checkpoint/temsil/token bütçesi; training/FT/LoRA/quantization; HPO/early stopping/seed; metric/ölçek ve karşılaştırılan kontroller ayrı kaydedilecek. Önemli sayıda deney+tablo/bölüm/PDF ve basılı sayfa/şekil konumu zorunlu. Okunmayan alan `not_checked_S3`; ancak kontrol sonrası kaynak bildirmiyorsa `not_reported`. Yazarın bulgusu, sınırlılığı, bizim çıkarımımız ve hipotez ayrı kalacak.

**Resmi proje/kart girişi:** [bağlantı](https://github.com/ncbi-nlp/BioSentVec); yalnız metadata/kart incelemesi, kod/weights/tokenizer indirme ve çalıştırma yok.

**Devir:** S2 izinli sürüm/arşiv ve lisans; S3 görev/deney/sonuç ve kaynak iddiası kontrolü. Hedef abstract temsil seçimine girmez; supervised selector için etiket türetme yalnız ilgili train fold'unda yapılır, validation seçime ayrılır ve dış test korunur.

## DR kökeni ve yeni katkı izi

Mevcut current/legacy Markdown raporlarında bu kaynağın ad/kimlik anahtarlarıyla doğrudan eşleşme saptanmadı. Bu sınırlı tarama literatürde yokluk iddiası değildir. Araştırmacının D-012 kapsam boşluğu için hedefli keşif; konu düzeyindeki DR4–DR6 örtüşmesi aktif planın kapsam tablosunda tutulur.

## S2 yerel arşiv ve kimlik kontrolü

- **Tam metin:** [Chen-2020-BioSentVec-snapshot.pdf](Chen-2020-BioSentVec-snapshot.pdf); metadata/hash/yol/izin kaydı registry'dedir.
- **Edinim:** Önceki otomatik arşiv; tekrar indirilmedi, özgün erişim/provenance alanları korundu.
- **Kimlik/sürüm:** Author manuscript obtained via arXiv; exact arXiv revision not printed (PDF creation date is not revision evidence). Başlık ve yazarlar ön sayfalardan eşleştirildi; DOI varsa kontrol edildi.
- **İzin sınırı:** No paper-specific reuse license concluded from public availability; keep local only. Okuma/yerel referans saklama ile eğitimde yeniden kullanım ayrı; eğitim izni çıkarılmadı.
- **Kapsam:** Dosya okunabilirliği ve kimlik/bütünlük doğrulaması; deneysel sonuç/claim kontrolü S3'te pending kalır.
