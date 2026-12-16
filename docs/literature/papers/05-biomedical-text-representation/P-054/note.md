# P-054 — SumPubMed: Summarization Dataset of PubMed Scientific Articles

- **Kimlik:** Vivek Gupta, Prerna Bharti, Pegah Nokhiz, Harish Karnick; 2021. DOI: 10.18653/v1/2021.acl-srw.30.
- **Sürüm:** ACL-IJCNLP SRW2021 pp292–303. Yayın/preprint/kart eşdeğerliği ve değişmez checkpoint revision'ı otomatik kabul edilmez.
- **Doğrulama:** 9 Aralık 2026; `metadata_verified` yalnız başlık/yazar/kalıcı kimlik ve görülen sürüm bilgisi. Sayısal/deneysel sonuç doğrulaması S3'te; S2 arşivi yok.
- **Birincil metadata kaynakları:** [kayıt 1](https://aclanthology.org/2021.acl-srw.30/).
- **Öncelik gerekçesi:** P2; Domain/temsil katkısı araştırmaya değer; görev, kontrollü kanıt ve Colab aktarımı henüz sınırlandırılmadığından P1'e otomatik yükseltilmedi.
- **Köken:** DR4'te mevcut; Xia veri tanımını ayırmak için bibliyografik envantere alındı.
- **İlişki:** RQ-REP; D-005, D-009, D-012. Mevcut C-001/C-002 sayımlarına yeni deneysel destek eklemez.
- **Erişim / izin ön incelemesi:** Resmi metadata kaydında PDF/tam metin erişim yolu var; dosya indirilmedi. Kesin paper/code/model/veri lisansları ve yeniden kullanım koşulları S2'de ayrı kontrol edilecek. Bu S1 ön kontrolü tarihseldir; güncel S2 arşiv/eksik durumu registry içindedir.

## Araştırma sorusu ve aktarım

Xia'nın single-document SumPubMed kaynağı Cohan PubMed'den hangi veri/bölüm/target farklarıyla ayrılıyor?

**Sınır:** Dataset veya ağırlık indirilmeyecek; benchmark adı ve annotation tanımı S3'te okunacak, Parkinson korpusunun yerine geçmez.

**Bizim çıkarımımız / sınanmamış hipotez:** Bu kaynak kontrollü karşılaştırma adayını tanımlar; biyomedikal özelleşmenin her durumda üstünlüğü iddia edilmez. Aynı gövde, generator-token bütçesi ve üreticiyle temsil etkisi ileride ayrı deneyde incelenebilir. Model/selector/metric seçilmedi.

## Claim sorusu — ayrıntılı doğrulama bekliyor

| Claim ID | Birincil kaynağa sorulacak soru | Kanıt konumu | Durum |
|---|---|---|---|
| P-054-C01 | Xia'nın single-document SumPubMed kaynağı Cohan PubMed'den hangi veri/bölüm/target farklarıyla ayrılıyor? | S1 metadata/abstract/kart kapsamı; deney/tablo/sayfa not_checked_S3 | pending_S3 |

**S3 bilimsel kayıt:** Gerçek görev ve input→target; veri seti/sürüm/split ve bağımsız örnek sayısı; checkpoint/temsil/token bütçesi; training/FT/LoRA/quantization; HPO/early stopping/seed; metric/ölçek ve karşılaştırılan kontroller ayrı kaydedilecek. Önemli sayıda deney+tablo/bölüm/PDF ve basılı sayfa/şekil konumu zorunlu. Okunmayan alan `not_checked_S3`; ancak kontrol sonrası kaynak bildirmiyorsa `not_reported`. Yazarın bulgusu, sınırlılığı, bizim çıkarımımız ve hipotez ayrı kalacak.


**Devir:** S2 izinli sürüm/arşiv ve lisans; S3 görev/deney/sonuç ve kaynak iddiası kontrolü. Hedef abstract temsil seçimine girmez; supervised selector için etiket türetme yalnız ilgili train fold'unda yapılır, validation seçime ayrılır ve dış test korunur.

## DR kökeni ve yeni katkı izi

Aşağıdakiler ad/kimlik eşleşmesidir; rapordaki sonuçlar doğrulanmış kabul edilmez. Ortak model adı, bu sürümün raporda incelendiğini tek başına göstermez.

- `docs/literature/current/Chatgpt Deep Research 4.md:15` — Başlıca ampirik bulgular
- `docs/literature/current/Chatgpt Deep Research 5.md:7` — Başlıca ampirik bulgular
- `docs/literature/current/DR4_Birlesik_Rapor.md:52` — Sınırlı girdide hangi cümlelerin seçildiğine bakmak için dayanak var.

## S2 yerel arşiv ve kimlik kontrolü

- **Tam metin:** [Gupta-2021-SumPubMed-snapshot.pdf](Gupta-2021-SumPubMed-snapshot.pdf); metadata/hash/yol/izin kaydı registry'dedir.
- **Edinim:** Önceki otomatik arşiv; tekrar indirilmedi, özgün erişim/provenance alanları korundu.
- **Kimlik/sürüm:** PDF layout/version examined; exact revision unconfirmed. Başlık ve yazarlar ön sayfalardan eşleştirildi; DOI varsa kontrol edildi.
- **İzin sınırı:** No paper-specific reuse license concluded from public availability; keep local only. Okuma/yerel referans saklama ile eğitimde yeniden kullanım ayrı; eğitim izni çıkarılmadı.
- **Kapsam:** Dosya okunabilirliği ve kimlik/bütünlük doğrulaması; deneysel sonuç/claim kontrolü S3'te pending kalır.

## Plan 003 hazırlığı — sınırlandırılmış kaynak kontrolü

- **Doğrulanan kaynak yöntemi:** Gupta ve arkadaşları, §2, basılı s. 293 (PDF s. 2): SumPubMed BMC makalelerinde front abstract'ı hedef, body'yi kaynak alır. Ön işleme sayıları ve atıfları yer tutucularla değiştirir; tablo, şekil ve açıklamalarını çıkarır. Noun-phrase varyantı kaynak/hedef ortak isim öbeklerinden yararlanır.
- **Projeye çıkarım:** Bu işlemler bilimsel sayıları/kanıtı kaybettirebilir ve hedefe dayalı varyant test girdisine taşınırsa sızıntı oluşturabilir; ham JATS, tablo kanıtı ve hedef ayrı korunmalı. SumPubMed kendi Parkinson korpusumuz değildir.
- **Durum:** Yalnız bu veri kurulum açıklaması doğrulandı; kaynakların tüm deney sonuçları ve P-054-C01'in tam benchmark karşılaştırması pending kalır.

**DR7 ilişkisi:** §2'deki noun-phrase ortak hedef/kaynak işleme, hedefe bağlı temsil oluşturmanın değerlendirme sızıntısı riski bakımından incelenir. Bu, makalenin tüm sürümlerinin veya sonuçlarının geçersiz olduğu iddiası değildir; Plan 003 ham içeriği ve hedefi ayrı korur.

## 007 · 16 Aralık 2026 · Sınırlı pasaj doğrulaması

Başlangıç 33.772 BMC belgesi. Ham 4.227→277, isim öbeği sürümü 1.578→223 kelime. Seq2seq ve coverage, farklı decoding adımları. PDF s.2–3 ve basılı s.297 Tablo 1, 6. İsim öbeği sürümünde coverage ile R-L F1 200 adımda 35,84, 250’de 36,73.

Uygulama sınırı ve karşılaştırma sınıfı [matrisin P-054 satırında](../../../../reporting/LITERATURE_COMPARISON_MATRIX.md). Bu not yalnız yukarıdaki pasajı doğrular. Diğer açık incelemeler korunur.
