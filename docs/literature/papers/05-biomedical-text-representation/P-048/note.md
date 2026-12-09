# P-048 — BioWordVec, improving biomedical word embeddings with subword information and MeSH

- **Kimlik:** Yijia Zhang, Qingyu Chen, Zhihao Yang, Hongfei Lin, Zhiyong Lu; 2019. DOI: 10.1038/s41597-019-0055-0.
- **Sürüm:** Scientific Data6:52; 2019-05-10. Yayın/preprint/kart eşdeğerliği ve değişmez checkpoint revision'ı otomatik kabul edilmez.
- **Doğrulama:** 9 Aralık 2026; `metadata_verified` yalnız başlık/yazar/kalıcı kimlik ve görülen sürüm bilgisi. Sayısal/deneysel sonuç doğrulaması S3'te; S2 arşivi yok.
- **Birincil metadata kaynakları:** [kayıt 1](https://www.nature.com/articles/s41597-019-0055-0); [kayıt 2](https://github.com/ncbi-nlp/BioSentVec).
- **Öncelik gerekçesi:** P2; Domain/temsil katkısı araştırmaya değer; görev, kontrollü kanıt ve Colab aktarımı henüz sınırlandırılmadığından P1'e otomatik yükseltilmedi.
- **Köken:** MeSH bilgi temsili için yeni primary source.
- **İlişki:** RQ-REP; D-005, D-009, D-012. Mevcut C-001/C-002 sayımlarına yeni deneysel destek eklemez.
- **Erişim / izin ön incelemesi:** Yayıncı metadata'sında CC BY4.0; model/embedding koşulları ayrıca incelenecek. Bu S1 ön kontrolü tarihseldir; güncel S2 arşiv/eksik durumu registry içindedir.

## Araştırma sorusu ve aktarım

MeSH/subword bilgisi, kaynak gövdesinden çıkarılan kavramlarla kompakt seçimde nasıl değerlendirilebilir?

**Sınır:** Word embedding kaynağı; hazır sentence selector değil. Makale MeSH etiketleri abstract/indeksleyici erişimi yoluyla hedef sızıntısı taşıyabilir.

**Bizim çıkarımımız / sınanmamış hipotez:** Bu kaynak kontrollü karşılaştırma adayını tanımlar; biyomedikal özelleşmenin her durumda üstünlüğü iddia edilmez. Aynı gövde, generator-token bütçesi ve üreticiyle temsil etkisi ileride ayrı deneyde incelenebilir. Model/selector/metric seçilmedi.

## Claim sorusu — ayrıntılı doğrulama bekliyor

| Claim ID | Birincil kaynağa sorulacak soru | Kanıt konumu | Durum |
|---|---|---|---|
| P-048-C01 | MeSH/subword bilgisi, kaynak gövdesinden çıkarılan kavramlarla kompakt seçimde nasıl değerlendirilebilir? | S1 metadata/abstract/kart kapsamı; deney/tablo/sayfa not_checked_S3 | pending_S3 |

**S3 bilimsel kayıt:** Gerçek görev ve input→target; veri seti/sürüm/split ve bağımsız örnek sayısı; checkpoint/temsil/token bütçesi; training/FT/LoRA/quantization; HPO/early stopping/seed; metric/ölçek ve karşılaştırılan kontroller ayrı kaydedilecek. Önemli sayıda deney+tablo/bölüm/PDF ve basılı sayfa/şekil konumu zorunlu. Okunmayan alan `not_checked_S3`; ancak kontrol sonrası kaynak bildirmiyorsa `not_reported`. Yazarın bulgusu, sınırlılığı, bizim çıkarımımız ve hipotez ayrı kalacak.


**Devir:** S2 izinli sürüm/arşiv ve lisans; S3 görev/deney/sonuç ve kaynak iddiası kontrolü. Hedef abstract temsil seçimine girmez; supervised selector için etiket türetme yalnız ilgili train fold'unda yapılır, validation seçime ayrılır ve dış test korunur.

## DR kökeni ve yeni katkı izi

Mevcut current/legacy Markdown raporlarında bu kaynağın ad/kimlik anahtarlarıyla doğrudan eşleşme saptanmadı. Bu sınırlı tarama literatürde yokluk iddiası değildir. Araştırmacının D-012 kapsam boşluğu için hedefli keşif; konu düzeyindeki DR4–DR6 örtüşmesi aktif planın kapsam tablosunda tutulur.

## S2 ek manuel arşiv doğrulaması

Araştırmacının sonradan eklediği PDF başlık, beş yazar, DOI 10.1038/s41597-019-0055-0 ve yayıncı sayfa düzeniyle eşleşti. Dokuz sayfa açıldı/metni çıkarıldı; CC BY 4.0 bildirimi görüldü. Deney/sonuç tabloları denetlenmedi; bilimsel claim pending_S3 kalır ve D-014 uyarınca ilgili gelecek plan hazırlanırken ihtiyaç derinliğinde ele alınır.

[Yerel tam metin](Zhang-2019-BioWordVec-published-manual.pdf). Kaynak manuel edinimdir; gerçek indirme URL'si/tarihi bilinmiyor, registry'de null. Hash korunarak anlamlı adla yeniden yerleştirildi; bibliyografik DOI adresi gerçek indirme URL'si sayılmadı. Eğitimde yeniden kullanım kararı verilmedi.
