# Araştırmanın ortak anlatısı

**v1.0 · 16 Aralık 2026 · Etkin** · Sorunun, katkıların ve terimlerin sahibi.

**Kapsam** 005 @ 09ebab5 ve 006 @ e5b57c7 · **İlk sürüm** 007 entegrasyonu.

**Dayanak** Kabul edilen 003 korpusu, T05–18, 006 coverage ve versions, araştırmacının 007 talimatı, anlatı referansı v2.2.

## 1. Önerilen başlık

**Parkinson literatüründe bilimsel bilginin seçimi ve aktarımı: Tek makale özetlerinden çok kaynaklı senteze**

## 2. Ana soru

Biyomedikal bir makalenin gövdesinden özet üretirken ve çok sayıda özgün abstract’tan tematik sentez oluştururken hangi kaynak bilgileri seçiliyor, ne ölçüde korunuyor ve aktarımın doğruluğu nasıl sınanabiliyor?

## 3. Anlatı mantığı

Önce okurun karşılaştığı sorunu kur. Bilimsel bir bulgu grubuyla, karşılaştırıcısıyla ve zamanıyla anlam kazanır. Aynı sözcükleri taşıyan iki cümle farklı sonlanımları anlatabilir. Bir belge uzun olduğunda modele hangi pasajların ulaştığı, birçok belge birlikte okunduğunda hangi kaynakların bir iddiayı desteklediği önem kazanır.

Ortak veri hazırlığından iki paralel soruya geç. A’da temiz PMC gövdesi kaynak, yazar abstract’ı referanstır. B’de özgün PubMed abstract’ları doğrudan kanıttır. A’nın ürettiği özetlerin B’ye aktarıldığını düşündürecek ok kullanma. Bağı bilgi seçimi, bağlam bütçesi ve kaynak kontrolü üzerinden kur. Kapanışta aynı ayrımı yeniden kullanarak metin benzerliğiyle kanıt aktarımının hangi ayrı soruları yanıtladığını göster.

## 4. Soru ve statü haritası

|Soru|Öncelik ve truth kaydı|Okurun çıkaracağı sonuç|
|---|---|---|
|Hangi veriye güvenilebilir?|K1–K3, P1 geliştirme|Lisans, kaynak kimliği, hedef izolasyonu ve bilinen aile ayrımı karşılaştırmayı mümkün kılar.|
|Uyarlamanın bedeli nedir?|A1–A3, A9. Tek birincil fark LoRA eksi tam ince ayar|Bellek ve eğitim tasarrufu ile örtüşme farkı yan yana okunur.|
|Hangi kaynak seçimi yararlı görünüyor?|A4–A5, A8 ikincil, A6–A7 keşifsel|Aynı bütçede bölüm seçimi ile aynı modelde genişletme farklı kontrollerdir.|
|Örtüşme nerede yanıltabilir?|A10–A12 tanı, H1 bekliyor|Uzunluk, tekrar ve sayının bağlamı ayrıca okunur.|
|Bir sentezin kanıtı izlenebiliyor mu?|BP pilot, B2–B5 erişim, ham değerlendirme ve köken, B6 post-hoc, B7 teknik|Kapsamı ve içerik desteğini farklı paydalarla değerlendir. H2 açık.|

## 5. Kapsam dışı

Klinik etkililik, prevalans tahmini, yeni en iyi model, hastalıklar arası genelleme, kıyas veri kümesinde liderlik ve bağımsız uzman doğrulaması iddiaları kullanılmaz. Yasaklı ifadeler ve güvenli karşılıklar SCIENTIFIC_TRUTH sonundadır.

## 6. Katkı ve görsel görevi

T01–06 ile izlenebilir iki veri çerçevesi, makale lisansı ve çalışma ailesi denetimini görünür kıl. A fig1 konumlandırır, fig2 maliyet sonucunu açıklar, fig6 aynı bütçenin veya geniş bağlamın hangi farkla ilişkili olduğunu gösterir. Fig4 ile benzerliğin sınırına dön. B 04 kaynak erişimini, 03 ham desteği, 06 seçim müdahalesini yanıtlar. Her biri başka bir soruya hizmet eder. Zayıf sonuçları kendi karşılaştırmasında göster, bütün hikâyeyi denemelerin kronolojisine dönüştürme.

## 7. Sonuç ve yorum kaynağı

Sayı, payda ve analiz statüsü SCIENTIFIC_TRUTH, orijinal konum PROJECT_EVIDENCE_MAP, dış kanıt LITERATURE_COMPARISON_MATRIX. Soruya göre önce proje gözlemi, sonra literatürle örtüşme veya ayrışma, en sonda ölçülmemiş olası açıklama. Hipotezi sonuç cümlesinde kesinleştirme.

## 8. İç etiketleri okura çevirme

|İç kayıt|İlk kullanım ve devamı|
|---|---|
|PD, PMID, PMCID|Parkinson hastalığı, PubMed yayın kimliği, PMC tam metin kimliği|
|extractive / abstractive|kaynaktan cümle seçimi / yeni metin üretimi|
|E0 / E1|ilk üç bilimsel cümle / belge içi TextRank|
|R-main v2 / R-alt|bölüm paylarıyla pasaj seçimi / eşit bütçede metnin başından kesim|
|G0 / G1 / G2 / G2-alt|göreve özgü eğitimsiz FLAN / tam ince ayar / düşük ranklı uyarlama (LoRA) / baştan kesimle LoRA|
|L0 / L1|Qwen kısa pasaj kümesi / korunan pasajlarla geniş bağlam|
|fold, seed, OOF|kat, rastgelelik tohumu, kat dışı değerlendirme|
|HPO, NLL, EOS|hiperparametre araması, negatif log-olabilirlik, dizi sonu işareti|
|bootstrap, GA|yeniden örnekleme, güven aralığı|
|Stage A, FINDING, RELATION|B içinde kaynak adresi seçimi, tekil bulgu, çalışmalar arası bağ|
|D / E|kilitli ölçütlerle bütünleştirilen aday / sonradan bağlam içinde seçilmiş ek cümleli aday|
|provenance, support|metnin üretim kökeni, önermenin kaynak desteği|
|plan, commit, TD, P kodu|yalnız iç kayıt, akademik metinde yöntem adı veya yazar-yıl|

## 9. Açık konular

H1–H3, kaynak seçimi yanlılığı, eksik araştırma türü, tek değerlendirici riski, son yılın kısalığı, temsilde kayıp, olası ön eğitim maruziyeti ve B’nin sınırlı bütünlüğü. Ders takibi SUBMISSION_REQUIREMENTS içinde.

## 10. Bağlayıcı ayrımlar

Korpus büyüklüğü, tekrar sayısı ve aile sayısını ayır. R-main 512 bir pasaj seçim bütçesidir. L1 bağlam tavanı, FLAN hedef uzunluğu ve BERTScore değerlendirme sınırı farklı tokenizer’lara aittir. Doğrulamada ayar seçimini post-hoc etkinin keşfinden ayır. Tekil bulgu, kaynak bağlantısı, teknik geçiş, önerme desteği ve karşılaştırma kabulü ayrı birimlerdir. Birden çok PMID tek başına sentez göstermez. E’nin editoryal bileşenini ve ham reddi birlikte açıkla.

## 11. Ortak omurga

Bilimsel bulgunun bağlamı → güvenilir kaynak ve izolasyon → kontrollü kısa belge temsili → uyarlama maliyeti ve bağlam etkisi → ölçütün kaçırdığı hatalar → özgün abstract’lara geri dönüş → önerme ve atıf denetimi → neyin korunduğu ve nerede insan okuması gerektiği.
