# Bilimsel iddialar ve çıkarım sınırları

**v1.0 · 16 Aralık 2026 · Etkin** · Rapor ve sunumda kullanılabilecek bulguların tek anlatım kaydı.

**Kapsam** 005 @ 09ebab5 ve 006 @ e5b57c7 · **İlk sürüm** 007 entegrasyonu.

**Dayanak** D-006, D-016–022, C-003–008, 005’in kilitli skorları, 006’nın ham çağrıları, E köken tablosu ve denetim kararları. Dosya ve sütun anahtarı PROJECT_EVIDENCE_MAP içinde.

**Okuma kuralı.** Köşeli kodlar iç denetim içindir. “Ölçüm” kayıtlı çıktıyı, “yorum” bu çıktının izin verdiği çıkarımı gösterir. Sayısal kayıtlarda insan etiketi gerekmiyor. İnsana bağlı istisnalar H1–H3’te. R ve S bölüm ile slayt kullanımını gösterir. OOF, her makalenin kendi eğitimine katılmadığı dış katta değerlendirildiğini belirtir.

## Veri ve değerlendirme birimi

|ID ve soru|Bulgu, durum ve dayanak|Yorum, sınır ve yer|
|---|---|---|
|K1 · Hangi yayınlar?|Kabul edilmiş veri, C-003 ve T01–04. 2023-01-01–2026-11-08, İngilizce Parkinson araştırmaları. İki çerçeveden 775 aday, 378 tam metin, 317 kabul. 300 ana (64 özgün sorgu, 236 core OA), 10 bağımsız pilot, 7 rezerv. Ana yıllar 75/71/75/79. CC BY 281, CC0 19.|İki çerçevenin toplamlarını birleştirme. Lisans ve erişim seçimi ile eksik son yıl temsili sınırlar. R veri, S3.|
|K2 · Hedef görüldü mü?|Teknik kontrol, D-016, T05–06 ve splits. Yazar abstract’ı, alternatif özet, anahtar sözcük ve özet kutuları gövdeden ayrıldı. Aynı metnin doğal sözcük örtüşmesi olabilir. 291 tekil grup, bir yedili, bir ikili, toplam 293. Yakın kopya kenarı 0.|Çalışma aileleri her bölmede birlikte tutuldu. Bilinmeyen akrabalık veya model ön eğitiminde maruziyet dışlanamaz. R yöntem, S4.|
|K3 · Kaç bağımsız birim?|Doğrulanmış düzen. Split seed 2026, 5 dış kat, her katta 216 eğitim, 24 doğrulama, 60 test. Tek hastalıkta yıl, uzunluk ve araştırma türü dengesi gözetildi. 300 PMID × (5 tek çıktı + 3 sistem × 3 seed) = 4.200 satır. T06, scores.|Her PMID testte tek kat. Tek çıktıya yapay tekrar yok. Aynı PMID’de seed ortalaması, sonra makale ortalaması. R tasarım, S4.|
|P1 · Pilot ne öğretti?|Geliştirme pilotu C-004–006. 004’te 10 belge, 50 temsil, 213 çıktı, 214 çağrı. 005’te bağımsız pilotta 20 birimin 16’sı 1024, 14’ü 512 bütçesinde kapsandı. Qwen 512 yeni tokenda 5/20 tavanda EOS’suz, 1024’te 0/20.|Uygulanabilirlik ve bütçe kararı. Seçilmiş birimler tek agent tarafından körleme olmadan kodlandı. Ana OOF’a eklenmez. R yöntem, S yedek.|

## A · Tek makalede bilgi seçimi

**A1 · Seçim nasıl yapıldı?** Kayıtlı eğitim ve teknik gözlem, T07–10/19. FLAN-T5-base her finalde ilk kontrol noktasından başlar. AdamW, BF16, etkin batch 8, en çok 15 epoch, patience 3. En iyi checkpoint için token ağırlıklı validation NLL (düşük iyi), öğrenme oranı için validation ROUGE-L. Seed 101 ile 5 kat × 2 yöntem × 3 oran = 30 HPO. 10 kazananın 7’si uçta (4 tam, 3 LoRA). G2-alt, G2’nin oranını aldı. Seed 23/42/7 ile 45 final. Epoch sınırına gelenler G1 7/15, G2 4/15, G2-alt 3/15. On üretim adayı ve ayrı HPO greedy satırı. Beam 2, max_length 384 (383 yeni token) 5/5 katta seçildi. 50/100/150 beam satırlarında tavan %100, sampling 150 satırlarında %97,5–98,75. Validation model/ayar seçimine ayrıldı. Test, sabit ayarlarla bir kez üretildi. Sonraki tanılar önceden belirlenmiş hipotez sayılmaz. R tasarım, S5–6.

**A2 · Referansa yakınlık ne kadar?** Doğrulanmış ana tablo T11. 300 PMID/sistem. ROUGE ve BERTScore F1, 0–1 gösterimi, BERTScore ham ve yeniden ölçeklenmemiş. Parantez ROUGE-L %95 güven aralığı. Kat sonuçları ve SD T12’de. R bulgular, S7–8.

|Sistem ve bilimsel girdi|R-1|R-2|R-L (GA)|R-Lsum|BERTScore|Ortalama kelime|
|---|---:|---:|---|---:|---:|---:|
|E0 Lead-3, temiz kaynak|0,217|0,061|0,130 (0,126–0,135)|0,195|0,812|76|
|E1 belge içi TextRank, üç cümle|0,371|0,125|0,192 (0,186–0,197)|0,328|0,841|120|
|G0 FLAN zero-shot, bölüm seçimi 1024|0,116|0,053|0,084 (0,081–0,088)|0,107|0,833|19|
|G1 FLAN tam ince ayar, aynı temsil|0,384|0,129|0,220 (0,214–0,225)|0,349|0,839|203|
|G2 FLAN LoRA, aynı temsil|0,347|0,112|0,209 (0,204–0,214)|0,310|0,830|201|
|G2-alt LoRA, baştan 1024|0,343|0,103|0,201 (0,197–0,206)|0,307|0,829|207|
|L0 Qwen, 512 bütçeli pasajlar|0,454|0,163|0,223 (0,218–0,228)|0,420|0,852|240|
|L1 Qwen, genişletilmiş bağlam|0,500|0,209|0,263 (0,257–0,269)|0,463|0,863|302|

**A3–A7 · Hangi değişiklik neyle birlikte görüldü?** T13–14, paired bootstrap. Fark soldaki sistem eksi sağdaki. 300 PMID, kat içinde 293 aile kümesinden 10.000 eşleştirilmiş yeniden örnekleme, seed 20261212, yüzdelik %95 GA. Kazanç/eşit/kayıp makale düzeyinde. Aralıklar sabit bölme ve eğitilmiş modellere koşullu. Kat SD’si güven aralığı sağlamaz. İkincil ve keşifsel farklarda çoklu düzeltme yok. Farkları yuvarlanmış sistem ortalamalarından çıkarma.

|ID · statü ve soru|Δ ROUGE-L [GA] · K/E/L|Güvenli yorum ve zorunlu sınır|Yer|
|---|---|---|---|
|A3 · Tek dondurulmuş birincil, G2 − G1|−0,010527 [−0,014095, −0,006830] · 95/0/205|Bu q,v r8 α16 kurulumunda tam ince ayar daha yüksek. LR ızgaraları kola özel, bütçe ve durdurma kuralları ortak. BERTScore farkı −0,009326. Arama ve epoch sınırı geçerli.|R sonuç, S9|
|A4 · İkincil, adaptasyon G1 − G0|+0,135509 [0,129645, 0,141370] · 297/0/3|Uzunluk 19’dan 203 kelimeye çıktı. Post-hoc kısa ön ek eşleştirmesinde −0,009696. İçerik ve uzunluğun nedensel payları ayrılmadı.|R tartışma, S10|
|A5 · İkincil, temsil G2 − G2-alt|+0,007704 [0,002016, 0,013506] · 155/0/145|Eşit bütçede bölüm seçimi lehine küçük fark. R-2 de aynı yönde, R-1, Lsum ve BERTScore aralıkları sıfırı içeriyor. LR aktarımı asimetrik.|R bulgular, S10|
|A6 · Keşifsel, bağlam L1 − L0|+0,040164 [0,034936, 0,045498] · 242/0/58|FLAN sonuçları sonrasında eklenen karşılaştırma. Aynı Qwen2.5-7B-Instruct NF4, beam 4 ve 1024 yeni token. L0 pasajları 300/300 korundu, kaynak sırasıyla ≤4096 tokena genişletildi. Çıktı +62 kelime. Ön ek farkı +0,031507.|R bulgular, S10|
|A7 · Keşifsel, L0 − G1 ve L1 − G1|+0,003382 [−0,001387, 0,007976] · 152/0/148 ve +0,043546 [0,037227, 0,049730] · 249/0/51|L0, R-main 512 satırlarını alır. 300/300’de R-main 1024 pasajlarının alt kümesidir. Mimari, ölçek, tokenizer, adaptasyon, nicemleme, bağlam ve decoding birlikte değişir.|R tartışma, S8|
|A8 · İkincil, E1 − E0|+0,061358 [0,055000, 0,067726] · 260/0/40|Belge içi merkezî cümle seçimi daha yüksek örtüşme verdi. Üçer cümlenin kelime uzunluğu farklı.|R bulgular, S8|

**A9 · Maliyet** (teknik ölçüm, T18a/b, R sonuç, S9). G1/G2 sırasıyla 247.577.856/884.736 eğitilebilir parametre, 15’er final işinde ortalama 9,71/7,17 dk, en yüksek ayrılan 15,72/11,73 GB. Test üretimi yaklaşık 1,5/1,9 sn/çıktı. L0/L1 52,5/82,2 sn/makale, tepe 6,1/8,9 GB. Üretim süreleri koşu kayıtlarından. Plan 005 L4 üç oturum toplamı 26,0446 saat, 71,10179 CU. Eğitilebilir parametre azalması üretim hızına aynı oranda yansımadı. Tam model ağırlıkları OOF sonrası saklanmadı.

**A10 · Uzunluk ve kopyalama** (post-hoc, compression_by_system, T15, R analiz, S11). Ortalama temiz kaynak 6.816, referans 247 kelime. G1/G2/L0/L1 için çıktı/tam metin oranlarının ortalaması 0,034/0,034/0,041/0,051, çıktı/referans 0,89/0,88/1,05/1,31. Tam metne göre parça yoğunluğu 11,4/10,9/11,6/8,9. E0/E1 girdi paydası tam metin. G1/G2/G2-alt için tavana erişim %82,1/88,7/85,6. Tavan ve EOS’suz bitiş birlikte 737/900, 797/900, 769/900. Tekrarlı üçlü oranları 0,384/0,494/0,467. L0 0/300, L1 9/300 EOS’suz, L1’de bu dokuz çıktı girdiye çok yakın kopyalar (C-008). Durum göstergeleri tek başına bilimsel hata etiketi vermez.

**A11 · Ölçüt duyarlılığı** (T16, T13, R metrikler, S7/11). RoBERTa-large katman 17, IDF ve rescale kapalı. 510 içerik tokenı sınırında L1 çiftlerinin 125/300’ünde aday veya referans kırpıldı, yalnız aday aşımı 103/300. Diğer sistemlerde çift oranı yaklaşık %12–13. L1 − L0 BERTScore +0,010717. İki tarafı kesilmemiş seçilmiş 174 PMID’de +0,016503. Bu duyarlılık analizi daha kısa örneklerden gelir.

**A12 · Sayılar taşındı mı?** (otomatik tanı T17, R hata, S11). 1.989 referans sayısının 1.852’si temiz kaynakta. G2/G2-alt girdisinde 822/346, çıktılarda seed ortalamasıyla 284/124,67. G1 352,33. L0/L1 girdisinde 516/1.184, çıktıda 489/744. Kaynakta bulunamayan sayı işareti G1/G2/G2-alt 17/18/11 (her biri 900 çıktı), L0/L1 11/18 (her biri 300). Dizge eşleşmesi, sembol kaybı, birim, yön, kaynak hatası ve bitişik yazım elle ayrılır.

## B · Çoklu kaynak ve atıf

|ID ve soru|Statü ve doğrulanan bulgu|Yorum sınırı ve yer|
|---|---|---|
|BP · Nasıl çıkarıldı?|Geliştirme pilotu. V1/V2/V3 aynı 10 geliştirme belgesinde bağlamıyla 3/26 (yedek dahil), 9/26, 17/26. V3 şema 10/10, yeterli grup 13/29. pilots.|Yapı geçerliliği bilimsel korumayı garantilemedi. B0-v1–v5 ayrı sentez dizisidir. R yöntem, S12.|
|B2 · Model hangi kaynakları gördü?|Teknik erişim, coverage ve E_sources. 300 özgün yazar abstract’ının tamamı işlendi ve Qwen Stage A’ya sunuldu. 105 geçerli seçim, 195 eksik etiket, 0 açık çekilme, 0 mevcut geçersiz etiket. v4 T0 50, T2 44, v5 ana 32, yedek dahil 40 farklı kaynak. T2 ∪ v5 = 44, tüm üretim 50.|v5’in 19/40’ı, son 22’nin 12’si ilk seçimdeydi. Kümeler tek sıra eleme oluşturmaz. A üretimi B’ye girmedi. R yöntem/sonuç, S12–13.|
|B3 · Ham destek ne kadar?|Agent değerlendirmesi. B0-v5 ilk 46 ana görevde 30 teknik geçiş, 9 çekilme, 7 bağımlı açılış. 21 tümü destekli, 15 seçildi. 80 önermede 59 tam, 16 kısmi, 4 desteksiz, 1 çelişen. Üç toplu istatistik çıkarılınca 56/77 (%72,73) tam destek. T2 77/115. counts, agent_audit, support.|%90 birleşik destek ve doğru atıf hedefi kaçtı. Kaynak ve görevler farklı, iki oran arasında etki hesabı yok. İnsan incelemesi açık. R sonuç, S14.|
|B4 · Gerçek karşılaştırma var mı?|Kilitli RELATION 0/8. Altı bağımlı açılış, iki çekilme. Beş null fırsatından D/E’de 4’ü, doğrudan çelişki paydası N/A. relations ve kararlar.|3B ikinci öncül hatalı. 4A yalnız bağlamsal okumada iki görüntüleme ölçümünü ilişkilendirir. Ortak odak, farklı ölçüm. Kapsamlı çelişki çözümü gösterilmedi. R tartışma, S14–15.|
|B5 · Metin kimin üretimi?|Teknik köken. 46 ana + 7 yeniden deneme + 8 yedek, 61/61 EOS. C 15 ana + 0 yeniden deneme + 2 yedek, 382 kelime. D’de C’ye v4’ten 9 tam cümle eklendi. D 26 cümle/589 kelime. E 27/624, 18 v5 + 9 v4. İkisinde 5 bilimsel bölüm, 8/8 otomatik tema, 22 ayrı PMID. versions, provenance.|Başlık ve kaynak etiketleri hariç boşlukla sayım. D 26/26, E 27/27 ham Qwen cümlesi (metin kökeni %100). Plan, sıralama, PMID atama ve birleştirme programatik. Seçim ile bilimsel filtreleme agent destekli. İnsan onayı açık. R sonuç/ek, S15.|
|B6 · E neyi değiştiriyor?|Post-hoc editorial selection sensitivity analysis. D korunarak s4A-RELATION-first tam cümlesi (+35 kelime) iki mevcut öncül sonrasına alındı. PMID 40218191 ve 42377623. E’de 24/24 yayın bağlantılı cümle, üç kapsam/istatistik cümlesi. 22/300 (%7,33) son atıf.|Tek açık karşılaştırma. Atıfları model yazmadı. Üç korpus cümlesinin eki E_sources ve statistics. Kapsam, ortak boşluklar ve geçişler sınırlı. E teslim adayı, H2 açık. R ek, S15.|
|B7 · Maliyet ve eğilim?|Teknik kayıt runtime, themes. v5 L4 greedy NF4, 47.589 giriş/2.066 çıkış tokenı, üretim 147,94 sn, oturum 577,85 sn, tahmini 0,4382 CU, birikimli 7,8422 CU. Epidemiyoloji etiketi 1/75, 2/71, 7/75, 6/79.|Yıl içi otomatik yayın payı. Hastalık prevalansı veya araştırma açığı çıkarımı yok. R tartışma, S yedek.|

## Değerlendirme sahipliği

- **Y1 · Bilimsel yorum.** A’da referans abstract’ına benzerlik ölçülebilir. B’de tek bir altın sentez yok. Bu yüzden önerme desteği, atıf katkısı, kaynak çeşitliliği, karşılaştırma ve çelişki ayrı incelenir. İki görev aynı makaleleri kullanır, bağımsız tekrar sayılmaz.
- **Y2 · Hipotez.** Daha geniş girdinin daha fazla bulguya erişim sağlaması ve uzunluk öğreniminin örtüşmeye katkısı olasıdır. Mekanizma bu verilerle ayrıştırılmadı.
- **H1 · Bekliyor.** 22+12 birincil, 26+12 yedek. Agent taslağı öneridir. Araştırmacı en az 20 gerçek başarısız özeti kaynakla doğrulamalı. Seçimli örnekten prevalans hesaplanmaz. Sonuç ve 1–3 puanlar yalnız insandan.
- **H2 · Bekliyor.** E’de P021, P149, P219, P226, P300, iki talamus öncülü ve “importance” kapsamı öncelikli. D/E seçim kararı ve uzman denetimi kaydı yok.
- **H3 · Araştırmacı tarafından doğrulanmış.** Korpus kabulü D-006 ve hastalık seçimi D-011 kayıtlı. Bu sürümde insan tarafından doğrulanmış performans değerlendirmesi bulunmadı.
- **Y3 · Gerçekleştirilmemiş öneri.** Eşli B1a/B1b, kapsamlı bağımsız uzman anotasyonu ve yeni eğitim sonuç olarak kullanılamaz.

## Claims We Must Not Make

|Yanıltıcı ifade|Güvenli karşılık|
|---|---|
|4.200 bağımsız makale|300 PMID, 293 grup, 4.200 çıktı satırı.|
|Tüm sızıntılar elendi|Yapısal hedefler ve bilinen aileler ayrıldı. Ön eğitim belirsiz.|
|Testte en iyi model seçildi|Seçimler doğrulama verisi ve bağımsız pilotla yapıldı.|
|Qwen her açıdan üstün|L1, bu örnekte raporlanan benzerlik ortalamalarında önde.|
|ROUGE veya BERTScore doğruluk kanıtı|Referansa sözcüksel veya bağlamsal benzerlik.|
|LoRA genelde daha kötü|A3 kapsamındaki düşük maliyet ve ölçülen farkı birlikte ver.|
|Sıfırı içeren GA eşdeğerlik gösterir|Bu tasarım farkın yönünü kesinleştirmiyor.|
|Artışın tümü uzunluktan|Ön ek tanısı uzunluğa duyarlılık gösteriyor.|
|Qwen ile FLAN yalnız boyutta ayrılıyor, L0 = G1 girişi|A7’deki çoklu farklar ve pasaj alt kümesi.|
|L1 tüm makaleyi okudu|L0 pasajları korunarak sınırlı genişletme yapıldı.|
|Eşleşmeyen her sayı uydurma|Otomatik işaret, manuel inceleme gerekir.|
|300 yayın temsil edildi veya tek tek başarıyla değerlendirildi|300 sunum, 105 geçerli seçim, 22 son kaynak.|
|195 bilinçli ret|Beklenen etiketler eksik.|
|%100 köken, %100 doğruluk|Ham tam cümle kökeni doğrulandı. Destek ayrı.|
|E müdahalesiz model üretimi|Model cümleleri, programatik düzen, agent seçimi ve post-hoc ekleme.|
|Kilitli sonuç artık 1/8|0/8 korunur. E’de bir bağlamsal seçim var.|
|Kapsamlı çelişki çözümü veya hiç çelişki yok|Doğrudan karşıt çift doğrulanmadı, kapsam sınırlı.|
|Agent etiketleri uzman puanıdır|İnsan doğrulaması H1–H2’de açık.|
|B1 tamamlandı veya başarısız oldu|Eşli deney ertelendi.|
|792 kelimelik metin model teslimidir|Yalnız E adaydır. D karşılık olarak saklanır.|
|Klinik tavsiye, sistematik derleme, meta-analiz|Seçilmiş OA örnekleminde NLP değerlendirmesi ve tematik sentez.|
