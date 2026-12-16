# Claude için sunum kılavuzu

**v1.0 · 16 Aralık 2026 · Etkin** · Sunum hazırlığının içerik, süre ve öğretim planı. Slayt veya konuşma metni içermez.

**Kapsam** 005 @ 09ebab5 ve 006 @ e5b57c7 · **İlk sürüm** 007 entegrasyonu.

**Dayanak** Son duyuru, v4 §§4–9, T/V şekilleri ve tabloları, E ile ham ve seçili sürüm karşılaştırması.

**16 ana slayt · 16 dakika 30 saniye · ardından 5–6 dakika soru.** Süre sütununda slayt payı ve kümülatif bitiş bulunur. Her slaytta tek mesaj, kısa bilimsel etiket ve hemen yanında yazar-yıl atfı. Kodu başlık yapma. İlk gösterimde kısaltmaları çöz. Kaynak grafikteki sayıların okunabilirliğini gerçek ekran boyutunda kontrol et. Gerekirse grafiği yedeğe alıp doğrulanmış birkaç hücreyi tabloda kullan. E’yi yeniden yazma.

|No|Süre · bitiş|Tek mesaj|Görsel ve konuşmacı notunun görevi|İç dayanak|
|---|---|---|---|---|
|1|35 sn · 0:35|Bilimsel bilginin aktarımı|Başlık ve tek soru. Bir sonucun grubu veya zamanı düşerse okurun neyi kaybedeceğini söyle.|Anlatı §1–2|
|2|45 sn · 1:20|İki ayrı bilgi seçimi görevi|Yan yana iki yol öner. Gövde → özet, referans yazar abstract’ı. Özgün abstract’lar → sentez. Arada model çıktısı oku yok.|Y1|
|3|55 sn · 2:15|Korpus erişim ve lisans denetiminden geçti|T01b, T03a, T04. İki örnekleme çerçevesi, 300 ana + 10 pilot + 7 rezerv. İngilizce, 2023–8 Kasım 2026, OA yanlılığı.|K1|
|4|60 sn · 3:15|Her makale bir kez test edildi|T06, 216/24/60. Bilinen 293 aile birlikte. Hedef kısımları çıkar. Seed ortalamasını açıkla. 4.200 satırın hesabını göster.|K2–3|
|5|75 sn · 4:30|Cümle seçimi ve metin üretimi ayrı işler|T05/07. Lead-3 baştan, belge içi TextRank merkezî üç cümleyi seçer. FLAN encoder–decoder, Qwen decoder-only Instruct NF4. Bölüm payları ve baştan kesim.|A2, P-008/010/031|
|6|60 sn · 5:30|Ayarlar doğrulama kümesinden geldi|T08–10. Tam ince ayar tüm ağırlıkları, LoRA q,v üzerinde küçük güncellemeleri öğrenir. 30 HPO, 45 final. NLL durdurma, ROUGE-L seçim, 5/5 beam 2.|A1, P-013|
|7|75 sn · 6:45|Referans benzerliği nasıl okunur?|R-1 tek sözcük, R-2 bitişik çift, L sırayı koruyan alt dizi. F1 kapsam ve isabetin harmonik ortalaması. Lsum ayrı. BERTScore bağlamsal token karşılığı. Aile bootstrap aralığı.|A2/A11, P-019/020|
|8|55 sn · 7:40|Sekiz sistemin referans örtüşmesi ayrışıyor|fig1. E1 0,192, G1 0,220, L0 0,223, L1 0,263 R-L. L0−G1 aralığı sıfırı içeriyor. Girdi ve model birlikte değişir.|A2/A7–8|
|9|90 sn · 9:10|Birincil karşılaştırma kalite ve maliyet gerilimini gösteriyor|fig2. G2−G1 −0,011 [−0,014, −0,007], 95/300. 247,6M→0,885M, 9,7→7,2 dk. P-014’te ters yön, 119.924 eğitim, r16 ve 512→150. Ortak başarı sıralaması kurma.|A3/A9, P-014/065|
|10|75 sn · 10:25|Aynı bütçede seçim ve genişletme farklı sorular|fig6. G2−G2-alt +0,008, LR aktarımı. L1−L0 keşifsel +0,040 [0,035, 0,045], 242/300. Kısa pasajlar korunur. LongT5 yönüyle ilişki. G1−G0 ve uzunluğu ayır.|A4–6, P-007/011|
|11|65 sn · 11:30|Örtüşme bilimsel hata kontrolünün yerini tutmaz|fig4. Tekrar, EOS, L1’de %41,7 çift kırpılması, sayı işareti. Yalnız insan onaylı örneği kullan. H1 açıksa tamamlanmadığını söyle.|A10–12, P-062/063|
|12|70 sn · 12:40|B’de kanıt özgün abstract’lara geri dönüyor|01_architecture. Altın sentez yok. Özgün metin, otomatik tema, Qwen kaynak adresi, ayrı bulgu ve ilişki üretimi, tam cümle seçimi. Hiyerarşi ve ara özet ayrımı.|BP, B2, P-028/076|
|13|55 sn · 13:35|Kaynak erişimi ve temsil ayrışıyor|04_coverage. 300 sunum, 105 seçim, 195 eksik, 50/44/40 kaynak kümesi ve 22 son PMID. Kümeler iç içe değil. Eksikliği ret sayma.|B2, P-072|
|14|65 sn · 14:40|Ham önerme desteği ile teknik geçiş farklı|03_support. İlk 46 ana görev, 56/77 tam destek. Kısmi ve çelişen ayrı. 0/8 ilişki. Agent incelemesi. Wang vd. ile metrik sınırı.|B3–4, P-073|
|15|75 sn · 15:55|E tek bir sonradan seçim içeriyor|06_versions. D 589, E 624 kelime. İki talamus öncülü, farklı ölçümler, 22 PMID. 27/27 Qwen cümlesi, programatik atıf, agent filtresi. Çelişki çözümü sınırlı.|B5–6, P-074|
|16|35 sn · 16:30|Sonuç iki ayrı doğrulama ihtiyacına dönüyor|Ortak soruya dön. Kaynak seçimi, maliyet ve iddia izini birer ifadeyle bağla. OA, tek hastalık ve insan incelemesi sınırı. Klinik öneri verme.|Y1–3, H1–3|

## Sorulara hazırlık

|Muhtemel soru|Yanıt çerçevesi|
|---|---|
|Neden Parkinson, neden tek konu?|V4 §3 ve rubrik, sözlü kapsam, lisanslı tam metin erişimi ve farklı araştırma temaları. Konu onayına ilişkin kayıt sınırını koru.|
|Test abstract’ı modele girdi mi?|K2. Yapısal ayırma ve aile kontrolünü anlat. Referansı yalnız test puanlamasında kullan.|
|Neden 300 ve 4.200 farklı?|K3. Aynı makalenin sistem ve seed düzeyinde tekrarları. Bootstrap örnekleme kümesi aile.|
|LoRA daha ucuzsa neden her zaman seçilmiyor?|A3 ve A9. Eğitim tasarrufu, çıkarım süresi ve doğrulama ızgarası. P-014’ün farklı rejimini ver.|
|Neden 384? Neden 1024?|A1’deki validation decoding, FLAN girdi bütçesi ve Qwen pilotundaki yeni token tavanı ayrı kararlardır.|
|L0 ve G1’i doğrudan karşılaştırabilir miyiz?|Sistemler aynı PMID üzerinde puanlandı. Pasaj kümesi ve model koşulları farklı. Etken izolasyonu yok.|
|Daha yüksek R-L daha doğru sonuç mu?|Yazarın sözcük dizisine yakınlık. Sayı, grup ve zaman bağını asıl metinde denetle.|
|B’de neden ROUGE yok? 200 koşulu sağlandı mı?|Altın metin yok. 300 sunulan, 105 seçilen ve 22 atıf farklı. Girdi koşulu sağlandı. Bütünlük kısmi.|
|Sentezi kim yazdı? 0/8 iken nasıl karşılaştırma var?|B5–6. Tam Qwen cümleleri, programatik düzen ve agent seçimi. E’deki tek bağlamsal ek sabit reddi değiştirmedi.|
|Çelişki çözüldü mü? İnsan kontrolü var mı?|Null sonuç, farklı ölçüm ve karşıt yönü ayır. Doğrudan çift paydası N/A. H1–2 durumunu güncel kayıttan söyle.|

**Yedekler** — Tam sorgu ve lisans, T12–13 kat ve GA, fig5 eğitim eğrileri, T10 arama, fig3 sayı işaretleri, 02_pilots, 05_themes, D/E öncülleri ve kaynakça. Bunlar ana süreye dahil edilmez. Prova 17 dakikayı aşarsa ayrıntılı model ızgarasını ve ek kıyasları yedeğe taşı. Birincil fark, literatür, ham destek ve müdahale beyanını koru.
