# P-053 — Understanding LLMs’ summarization capabilities: an analysis of biomedical abstract and lay summary generation

- **Kimlik:** Batuhan Nursal, Cassie S. Mitchell; 2026. DOI: 10.18653/v1/2026.findings-acl.554.
- **Sürüm:** Findings ACL2026; abstract and lay conditions must stay separate. Yayın/preprint/kart eşdeğerliği ve değişmez checkpoint revision'ı otomatik kabul edilmez.
- **Doğrulama:** 9 Aralık 2026; `metadata_verified` yalnız başlık/yazar/kalıcı kimlik ve görülen sürüm bilgisi. Sayısal/deneysel sonuç doğrulaması S3'te; S2 arşivi yok.
- **Birincil metadata kaynakları:** [kayıt 1](https://aclanthology.org/2026.findings-acl.554/).
- **Öncelik gerekçesi:** P2; Domain/temsil katkısı araştırmaya değer; görev, kontrollü kanıt ve Colab aktarımı henüz sınırlandırılmadığından P1'e otomatik yükseltilmedi.
- **Köken:** DR4'te zaten var; MedGemma/general-model karşılaştırma boşluğuna bağlandı.
- **İlişki:** RQ-MODEL; D-005, D-006, D-012. Mevcut C-001/C-002 sayımlarına yeni deneysel destek eklemez.
- **Erişim / izin ön incelemesi:** Resmi metadata kaydında PDF/tam metin erişim yolu var; dosya indirilmedi. Kesin paper/code/model/veri lisansları ve yeniden kullanım koşulları S2'de ayrı kontrol edilecek. Registry arşiv durumu `pending`, `archive: null`; pending erişilemez demek değildir.

## Araştırma sorusu ve aktarım

Genel ve medikal modellerin bilimsel abstract görevindeki kıyası hangi kontrollere sahip?

**Sınır:** DR4'teki domain-specialization yorumu S3'te karşılaştırma koşullarıyla doğrulanacak; tercih doğruluk değildir.

**Bizim çıkarımımız / sınanmamış hipotez:** Bu kaynak kontrollü karşılaştırma adayını tanımlar; biyomedikal özelleşmenin her durumda üstünlüğü iddia edilmez. Aynı gövde, generator-token bütçesi ve üreticiyle temsil etkisi ileride ayrı deneyde incelenebilir. Model/selector/metric seçilmedi.

## Claim sorusu — ayrıntılı doğrulama bekliyor

| Claim ID | Birincil kaynağa sorulacak soru | Kanıt konumu | Durum |
|---|---|---|---|
| P-053-C01 | Genel ve medikal modellerin bilimsel abstract görevindeki kıyası hangi kontrollere sahip? | S1 metadata/abstract/kart kapsamı; deney/tablo/sayfa not_checked_S3 | pending_S3 |

**S3 bilimsel kayıt:** Gerçek görev ve input→target; veri seti/sürüm/split ve bağımsız örnek sayısı; checkpoint/temsil/token bütçesi; training/FT/LoRA/quantization; HPO/early stopping/seed; metric/ölçek ve karşılaştırılan kontroller ayrı kaydedilecek. Önemli sayıda deney+tablo/bölüm/PDF ve basılı sayfa/şekil konumu zorunlu. Okunmayan alan `not_checked_S3`; ancak kontrol sonrası kaynak bildirmiyorsa `not_reported`. Yazarın bulgusu, sınırlılığı, bizim çıkarımımız ve hipotez ayrı kalacak.


**Devir:** S2 izinli sürüm/arşiv ve lisans; S3 görev/deney/sonuç ve kaynak iddiası kontrolü. Hedef abstract temsil seçimine girmez; supervised selector için etiket türetme yalnız ilgili train fold'unda yapılır, validation seçime ayrılır ve dış test korunur.

## DR kökeni ve yeni katkı izi

Aşağıdakiler ad/kimlik eşleşmesidir; rapordaki sonuçlar doğrulanmış kabul edilmez. Ortak model adı, bu sürümün raporda incelendiğini tek başına göstermez.

- `docs/literature/current/Chatgpt Deep Research 4.md:13` — Başlıca ampirik bulgular
- `docs/literature/current/Chatgpt Deep Research 6.md:21` — Biyomedikal tam metin → abstract kanıtı
- `docs/literature/current/Claude Deep Research 4.md:15` — 1. Başlıca ampirik bulgular
- `docs/literature/current/Claude Deep Research 6.md:8` — DR6 — Tam Metinden Üretilen Bilimsel Abstract Nasıl Değerlendirilmeli? Literatür, Kanıt Zinciri Denetimi ve Uygulama Protokolü

## S2 yerel arşiv ve kimlik kontrolü

- **Tam metin:** [Nursal-Mitchell-2026-summarization-snapshot.pdf](Nursal-Mitchell-2026-summarization-snapshot.pdf); metadata/hash/yol/izin kaydı registry'dedir.
- **Edinim:** Önceki otomatik arşiv; tekrar indirilmedi, özgün erişim/provenance alanları korundu.
- **Kimlik/sürüm:** PDF layout/version examined; exact revision unconfirmed. Başlık ve yazarlar ön sayfalardan eşleştirildi; DOI varsa kontrol edildi.
- **İzin sınırı:** No paper-specific reuse license concluded from public availability; keep local only. Okuma/yerel referans saklama ile eğitimde yeniden kullanım ayrı; eğitim izni çıkarılmadı.
- **Kapsam:** Dosya okunabilirliği ve kimlik/bütünlük doğrulaması; deneysel sonuç/claim kontrolü S3'te pending kalır.
