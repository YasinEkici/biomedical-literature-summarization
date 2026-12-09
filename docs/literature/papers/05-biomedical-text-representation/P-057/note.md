# P-057 — Pre-trained language models with domain knowledge for biomedical extractive summarization

- **Kimlik:** Qianqian Xie, Jennifer Amy Bishop, Prayag Tiwari, Sophia Ananiadou; 2022. DOI: 10.1016/j.knosys.2022.109460.
- **Sürüm:** Knowledge-Based Systems252:109460; online2022-07-19, issue2022-09-27. Yayın/preprint/kart eşdeğerliği ve değişmez checkpoint revision'ı otomatik kabul edilmez.
- **Doğrulama:** 9 Aralık 2026; `metadata_verified` yalnız başlık/yazar/kalıcı kimlik ve görülen sürüm bilgisi. Sayısal/deneysel sonuç doğrulaması S3'te; S2 arşivi yok.
- **Birincil metadata kaynakları:** [kayıt 1](https://research.aalto.fi/en/publications/pre-trained-language-models-with-domain-knowledge-for-biomedical-/); [kayıt 2](https://github.com/nactem/KeBioSum).
- **Öncelik gerekçesi:** P2; Domain/temsil katkısı araştırmaya değer; görev, kontrollü kanıt ve Colab aktarımı henüz sınırlandırılmadığından P1'e otomatik yükseltilmedi.
- **Köken:** Domain-knowledge + structural/context selection için doğrudan yeni primary source; ayrıntılı inceleme P2.
- **İlişki:** RQ-REP; D-005, D-009, D-012. Mevcut C-001/C-002 sayımlarına yeni deneysel destek eklemez.
- **Erişim / izin ön incelemesi:** Kurum kaydı publisher version ve CC BY bildiriyor; arşiv henüz yok. Registry arşiv durumu `pending`, `archive: null`; pending erişilemez demek değildir.

## Araştırma sorusu ve aktarım

KeBioSum/PICO knowledge adapters ile genel/domain encoder kontrollü seçim sorusuna hangi kanıt sağlanıyor?

**Sınır:** PICO klinik/RCT dışındaki temel bilim kayıtlarına zorlanmaz. Adapter/training farkı sadece encoder etkisi diye yorumlanmaz.

**Bizim çıkarımımız / sınanmamış hipotez:** Bu kaynak kontrollü karşılaştırma adayını tanımlar; biyomedikal özelleşmenin her durumda üstünlüğü iddia edilmez. Aynı gövde, generator-token bütçesi ve üreticiyle temsil etkisi ileride ayrı deneyde incelenebilir. Model/selector/metric seçilmedi.

## Claim sorusu — ayrıntılı doğrulama bekliyor

| Claim ID | Birincil kaynağa sorulacak soru | Kanıt konumu | Durum |
|---|---|---|---|
| P-057-C01 | KeBioSum/PICO knowledge adapters ile genel/domain encoder kontrollü seçim sorusuna hangi kanıt sağlanıyor? | S1 metadata/abstract/kart kapsamı; deney/tablo/sayfa not_checked_S3 | pending_S3 |

**S3 bilimsel kayıt:** Gerçek görev ve input→target; veri seti/sürüm/split ve bağımsız örnek sayısı; checkpoint/temsil/token bütçesi; training/FT/LoRA/quantization; HPO/early stopping/seed; metric/ölçek ve karşılaştırılan kontroller ayrı kaydedilecek. Önemli sayıda deney+tablo/bölüm/PDF ve basılı sayfa/şekil konumu zorunlu. Okunmayan alan `not_checked_S3`; ancak kontrol sonrası kaynak bildirmiyorsa `not_reported`. Yazarın bulgusu, sınırlılığı, bizim çıkarımımız ve hipotez ayrı kalacak.

**Resmi proje/kart girişi:** [bağlantı](https://github.com/nactem/KeBioSum); yalnız metadata/kart incelemesi, kod/weights/tokenizer indirme ve çalıştırma yok.

**Devir:** S2 izinli sürüm/arşiv ve lisans; S3 görev/deney/sonuç ve kaynak iddiası kontrolü. Hedef abstract temsil seçimine girmez; supervised selector için etiket türetme yalnız ilgili train fold'unda yapılır, validation seçime ayrılır ve dış test korunur.

## DR kökeni ve yeni katkı izi

Mevcut current/legacy Markdown raporlarında bu kaynağın ad/kimlik anahtarlarıyla doğrudan eşleşme saptanmadı. Bu sınırlı tarama literatürde yokluk iddiası değildir. Araştırmacının D-012 kapsam boşluğu için hedefli keşif; konu düzeyindeki DR4–DR6 örtüşmesi aktif planın kapsam tablosunda tutulur.

## S2 yerel arşiv ve kimlik kontrolü

- **Tam metin:** [Xie-2022-KeBioSum-manual.pdf](Xie-2022-KeBioSum-manual.pdf); metadata/hash/yol/izin kaydı registry'dedir.
- **Edinim:** Araştırmacının manuel eklediği dosya; özgün indirme tarihi/URL bilinmiyor.
- **Kimlik/sürüm:** Institutional cover + published article reprint, Knowledge-Based Systems 252 (2022), DOI on page 2. Başlık ve yazarlar ön sayfalardan eşleştirildi; DOI varsa kontrol edildi.
- **İzin sınırı:** CC BY and research/educational use statement on repository cover. Okuma/yerel referans saklama ile eğitimde yeniden kullanım ayrı; eğitim izni çıkarılmadı.
- **Kapsam:** Dosya okunabilirliği ve kimlik/bütünlük doğrulaması; deneysel sonuç/claim kontrolü S3'te pending kalır.
