# Ultimate Project Guide — NLP with Deep Learning

**Sürüm 1.1 · 7 Aralık 2026 · Araştırma ve uygulama protokolü (deney öncesi)**

**Güncelleme · 8 Aralık 2026:** DECISIONS D-005/D-006 ile ana deney ve korpus hedefi, D-008/D-009 ile tarih/lisans ve değerlendirme kapsamı güncellendi; aynı belge içinde tutulur. Bu güncelleme deney yürütüldüğü anlamına gelmez.

## 1. Karar özeti ve kapsam

Bu belge güncel v4 yönergesi, DR4–6 birleşik raporları ve Legacy DR1–3'ün iki araştırma kolunu birleştirir. Yönerge üstündür; literatür önerileri deney sonucu değildir. Görev A: İngilizce özgün araştırma makalesinin PMC gövdesinden İngilizce yazar abstract'ı üretmek. Görev B: aynı hastalık hakkında en az 200 özgün PubMed abstract'ından PMID bağlantılı, 500–1.000 kelimelik literatür sentezi. B, A'nın üretilmiş özetlerine bağımlı değildir. Araştırma soruları: sabit küçük üreticide kanıt seçimi ve adaptasyon ana bilimsel bilgilerin aktarımını nasıl etkiler? Aynı kaynak pasajları verildiğinde küçük ve daha büyük üretici sistemleri nasıl karşılaştırılır, büyük üreticide bağlamı genişletmek ne kazandırır ve bunun maliyeti nedir?

**Kesinleşmiş kapsam (D-001/D-006/D-011):** Araştırmacının seçtiği ortak hastalık Parkinson'dır; ders sorumlusu konu onayı D-011'de açık takip maddesidir. 200 uygun A çifti zorunlu alt sınırdır, kesin veri seti büyüklüğü değildir. Tercih edilen ana korpus 250–300, yeterli kalite varsa 300'dür. Fizibilitede 200/250/300 ve zorlama olmadan 500 uygun çifte erişim potansiyeli incelendi; 400 de alternatif karşılaştırma noktasıdır, yeni kota değildir. Nihai N; veri kalitesi, lisans, temsil pilotu ve ölçülen Colab eğitim maliyetiyle ana deneylerden önce belirlenir. Sayı için kalite veya konu uygunluğu gevşetilmez. Ana korpustan bağımsız 10 pilot makale hedeflenir. Plan 001 ortak tarih aralığı ve çekirdek/koşullu lisans yaklaşımı D-008'de kararlaştırılmıştır; yürürlükteki ayarlar config'tedir.

**Ana deney kapsamı (D-005):** Validation tabanlı hyperparameter optimization, early stopping ve randomness kontrolü ana tasarımın parçasıdır. Başlangıç hedefi 5-fold × 3 training seed (23, 42, 7). Arama alanları, eğitim bütçesi ve optimizasyon yöntemi pilot sonrasında belirlenir; Optuna zorunlu değildir. Plan 000'da optimizasyon veya eğitim yapılmaz.

## 2. Legacy kararlarının göçü

| Eski araştırma | Güncel karar | Gerekçe |
|---|---|---|
| DR1: abstract → highlights / kısa teknik özet | Emekli | Yazar abstract'ı artık doğal hedef; sentetik gold veya conclusion proxy gerekmez. |
| DR1: Cohan PubMed benchmark transfer-only | Yeniden sınıflandır: doğrudan görev emsali | Tam makale → abstract artık aynı görev ailesi; tarih, hastalık, ön işleme ve veri ölçeği farklı. |
| DR1: DAPT/TAPT | İsteğe bağlı, ana deney dışı | Dil uyumu supervised özetlemeye eşdeğer değil; küçük veriyle ek maliyet. |
| DR1: LoRA/full FT, baseline, leakage | Koru ve DR4 ile güncelle | Aynı checkpoint ve fold; eski 240 eğitim örneği hesabı geçersiz. |
| DR2: ROUGE/BERTScore, olgusallık ve tamlık ayrımı | Koru, DR6 ile genişlet | Kaynak artık uzun gövde; metrik pencere ve retrieval hatası ayrıca ölçülür. |
| DR2: AlignScore/MiniCheck/SummaC | İkincil aday | Kısa kaynak deneyinden uzun belgeye doğrudan genellenmez; DR6 LongDocFACTScore tanısı öncelikli. |
| DR2: Baumgärtel highlights benchmark | Yöntemsel emsal | Körleme, kopyalama yanlılığı ve hakem ayrımı yararlı; hedef türü farklı. |
| DR3: PMID temelli sentez | Koru | Görev B'nin girdisi ve hedefi değişmedi. |
| DR3: kanıt kartı, tematik gruplama, çelişki ve yayın türü | Ana B tasarımına taşı | Her iddianın izlenebilirliği; iki raporun mimari A/B adları aynı içeriği ifade etmiyor. |

Eski PLABA, BioLaySumm, SciTLDR ve MixSub ana eğitim seti değildir. MS² Görev B için yöntem emsalidir, hastalık korpusunun yerine geçmez. Dış özetleme checkpoint'leri kullanılırsa PubMed benchmark eğitim çakışması ve pretraining contamination riski açıkça raporlanır; bilinmeyen ön eğitim verisi için sıfır sızıntı iddiası kurulmaz.

## 3. Veri toplama ve kalite kapısı

- Hastalık adaylarında MeSH, eş anlamlılar, Title/Abstract sorgusu, yayın tarihi, İngilizce ve abstract varlığı; ham hit sayısı değil uygun lisanslı, işlenebilir özgün araştırma sayısı belirleyici. Aday havuzu farklı biyomedikal araştırma alanlarını mümkün olduğunca temsil eder; tek hastalık ailesiyle sınırlandırılmaz. Klinik, gözlemsel ve temel araştırma çeşitliliği ile B tematik kapsamını kontrol et. Alan bilgisi ve insan değerlendirmesi uygulanabilirliği ikincil kriterdir (D-009).
- Plan 001 fizibilitesi her aday için 200/250/300 ve zorlama olmadan 500 uygun A çiftine erişim potansiyelini, dışlama/lisans/parse riskleri ve bağımsız 10 pilotun bulunabilirliğiyle karşılaştırır. İlk büyüklük önerisi geçicidir; nihai N temsil pilotu ve 5-fold × 3-seed eğitim maliyeti ölçüldükten sonra belirlenir. Tercih 250–300, kalite yeterliyse 300; sayı için düşük kaliteli veya konu dışı makale ekleme.
- Hedeflere ek olarak sonraki QC dışlamalarına dayanacak veri rezervini değerlendir; metadata havuzu fazlalığını doğrulanmış uygun rezerv sayma. API sayısı, metadata incelemesi, içerikle doğrulanan kayıt ve bilinmeyenler ayrılır; örneklem uygunluk oranı bütün korpusun kesin oranı değildir. Küçük tam metin örneklemi kolay işlenenlerle sınırlandırılmaz; yıl/araştırma türü/yapı çeşitliliği ve seçim/ikame yöntemi kaydedilir. Fizibilite kanıtı ve korpus/parser devir koşullarının tek sahibi [tamamlanan Plan 001](exec-plans/completed/001-disease-selection-feasibility.md) ve config'tir.
- ESearch → PMID manifesti → EFetch PubMed XML → PMCID eşleme → izinli PMC XML erişimi. NCBI resmi OA sayfası [1] lisansın makale bazında değiştiğini ve izinli otomatik erişim kanallarını belirtir. HTML scraping yapma; Cloud, OAI-PMH, E-utilities veya BioC kullan. API anahtarını ortam değişkeninde tut; tool/email, rate limit, retry/backoff, batch ve cache kaydet.
- Her kayıt: PMID, PMCID, DOI, başlık, yazarlar, dergi, tarih, publication type, dil, URL, abstract, lisans URI/metni, ham XML hash, sorgu, indirme zamanı, eligibility, dışlama nedeni, study_group_id.
- Retraction, correction, editorial ve yakın kopyaları kontrol et. A için özgün araştırma tercih et; B'de derleme/meta-analiz varsa ayrı tür olarak etiketle. PMID/DOI/normalize başlık/abstract benzerliği ve çalışma ailesi üzerinden grupla; aynı grubun parçaları aynı fold'da kalır.
- JATS body ve iç içe sec yapısını koru; abstract, author summary, highlights, keywords, referans listesi ve hedef tekrarlarını girdi dışı tut. Introduction/Methods/Results/Discussion/Conclusion ve eşleşmeyen bölümler için deterministik harita oluştur. Tablo başlığı, satır/sütun başlıkları, hücre, birim, dipnot ve caption bağlantısını sakla. Figürden okunamayan kanıtı işaretle; sayı uydurma. Ham kaynak ve temiz gövdeyi ayrı tut.
- QC: benzersiz PMID, eşleşen PMCID, boş gövde/hedef, lisans, hedef sızıntısı, bölüm dağılımı, token uzunluğu yüzdelikleri, tablo kaybı, yakın kopya grupları. 200 uygun çift yoksa ana deney başlamaz. OA seçilim yanlılığı raporlanır.

### 3.1 NCBI API erişimi ve toplama güvenliği

Bu bölüm NCBI erişim politikasının tek sahibidir (D-010). Resmi [E-utilities kullanım kuralları](https://eutilities.github.io/site/API_Key/usageandkey/) ve [PMC geliştirici kuralları](https://pmc.ncbi.nlm.nih.gov/tools/developers/) 8 Aralık 2026'da kontrol edildi; yeni büyük toplama öncesinde tekrar doğrulanır. NCBI anahtarsız IP başına en fazla 3 istek/saniye, anahtarla varsayılan 10 istek/saniye bildirir; proje toplam **2 istek/saniye** sınırını anahtarla da artırmaz. Büyük işler için önerilen hafta sonu veya hafta içi 21:00–05:00 ABD Eastern penceresi sonraki toplama bütçesinde değerlendirilir; Plan 001 kontrollü metadata fizibilitesidir.

- Bütün proje istemcileri aynı ortak hız bütçesi ve durdurma kaydını kullanır. `src/ncbi_policy.py` aynı checkout'taki thread/süreçleri OS dosya kilidiyle eşgüdümler; ayrı runtime/checkout/IP kullanan bağımsız işler eşzamanlı başlatılmaz. Başka uygulamaların veya paylaşımlı IP kullanıcılarının trafiği bu yerel kodla kontrol edilmiş sayılmaz.
- Önce küçük ESearch + tek kayıt EFetch/parse smoke testi; ardından yalnız onaylı planın kayıt/batch sınırları. Cache, batch, sorgu/UTC zaman/hash/PMID provenance'ı kullanılır; gereksiz tekrar indirme yapılmaz. S2'de yalnız PubMed metadata EFetch'ine ve izinli PubMed/PMC indeks sorgularına izin verilir; tam metin indirilmez.
- Onaylanan S3'te yalnız önceden kilitlenen üç adayın onar makalesi için PMC XML EFetch kullanılır. İlk makale smoke testine dahildir; başarısız denemeler dahil kümülatif kimlik listesi değiştirilemez, yeni makaleyle ikame yapılmaz. İndirme sonrası ayrıştırma düzeltmeleri ağsız cache denetimiyle yapılır.
- 429 ve 5xx için en fazla üç tekrar, exponential backoff ve Retry-After uygulanır. İkinci 429 veya erişim reddinde (401/403 için ilk yanıtta) tüm proje istemcileri durur; araştırmacıya bildirilir. HTTP 200 içinde rate-limit/engelleme hata bildirimi de durdurulur. Durdurma kaydı otomatik silinmez; sebep incelenmeden yeniden denenmez. Kısmi/belirsiz veri sıfıra çevrilmez.
- IP değiştirme, proxy, kimlik döndürme veya limit aşma yöntemi kullanılmaz. HTTP istemcisi ortam proxy'lerini devralmaz. Erişim engelinde NCBI'nin resmi destek/kayıt süreci izlenir; agent araştırmacının talimatı olmadan NCBI'ye e-posta göndermez.
- Tool ve geçerli araştırmacı/geliştirici iletişim adresi istek gövdesinde iletilir; API anahtarı isteğe bağlıdır. Adres yalnız yerel izinli ayar/ortamda tutulur; Git, log, sonuç veya rapora yazılmaz. Paylaşılabilir provenance iletişim/anahtar alanlarını reddeder, hata URL/body'si basılmaz; yanıt iletişim bilgisini yansıtırsa cache öncesi redakte edilir. Payload hash'i saklanan redakte edilmiş baytlara aittir. E-posta API anahtarı veya parola değildir; bildirilmesi NCBI tool kaydının tamamlandığı anlamına gelmez.

## 4. Görev A — model ve temsil

### 4.1 Pilot

Ana N kayıt dışında, yakın kopya ve çalışma ailesi bakımından ana veriyle örtüşmeyen 10 makale; kısa/orta/uzun ve farklı bölüm yapıları, tablo kanıtı içeren örnekler. Flan-T5-base başlangıç checkpoint'i, sabit prompt, decoding ve çıktı sınırı. A: baştan kırpma. B: giriş/yöntem/bulgular/tartışma-sonuç için başlangıçta eşit kota; artan bütçeyi deterministik yeniden dağıt, kaynak sırasını koru, bilinmeyen bölümleri kaybetme. Talimat, başlık etiketleri ve özel tokenlar dahil üst sınır 512; gerçek token sayısı ve pasaj kimlikleri kaydedilir. 512 mimarinin mutlak sınırı değil pilot kararıdır. C: değerlendiricinin seçtiği kanıt pasajlarıyla yalnız tanısal oracle; test seçicisine referans verilmez.

10 × 2 = 20 çıktı, 20 başarısız özet anlamına gelmez. Ana kanıt B'de daha çok görünür ve çıktıya doğru geçerse B aday; kritik hata ve yöntem kaybını da incele. XML'de var temiz metinde yoksa parser; temiz metinde var girdide yoksa seçim; girdide var çıktı bozuksa üretim/adaptasyon; otomatik hakem yanlış pasaj getiriyorsa değerlendirme sorunu. Birden fazla hata aynı anda olabilir. Pilot süresi ve peak VRAM ölçülür. Başarısız iki seçici pencerenin yetersizliğini kanıtlamaz.

**Pilot karar kapısı:** Bu ilk aşama sabit, adaptasyonsuz checkpoint ile temsilin tanısıdır; düşük sıfır-atış kalitesi tek başına temsilin elenmesini gerekçelendirmez. Kanıt kapsamı, kritik bilgi kaybı ve maliyet birlikte değerlendirilir. Gerekirse iki temsil için eşit eğitim ayarlarıyla kısa bir fine-tuning/LoRA kontrolü yapılır; ayrı train/validation kullanılır. Ana korpustan bağımsız geliştirme verisi varsa bu kontrol global temsil kararına yardımcı olabilir. Yoksa pilot kararı geçici tutulur; kısa eğitim kontrolü her fold'un kendi train/validation verisinde yapılabilir, sonuçlar başka fold'un test örneklerine ilişkin global seçim için birleştirilmez. Ana karşılaştırma R1 ile yapılır. Dış test verisinin referansı, ana temsil seçimine veya hiperparametre kararlarına girmez. 10 örnek güçlü bir genelleme kanıtı değildir.

### 4.2 Ana deney matrisi

| ID | Sistem | Amaç |
|---|---|---|
| E0 | Lead-3 veya fold-train TF-IDF cümle seçimi | Extractive baseline |
| G0 | Flan-T5-base, adaptasyonsuz | Aynı checkpoint başlangıcı |
| G1 | Flan-T5-base, full FT | Göreve uyarlama etkisi |
| G2 | Flan-T5-base, LoRA | Parametre verimliliği |
| R1 | G1 veya G2 ile alternatif temsil, aynı bütçe | Ablation; temsil etkisi |
| L0 | 7–8B instruction model, aynı kaynak pasajları | Ana deney: kontrollü sistem karşılaştırması |
| L1 | L0 ile aynı checkpoint, geniş gövde | Ana deney: büyük modelde ek bağlam etkisi |

G0/G1/G2 aynı seçilmiş temsil ve fold'lar. R1 için eşleşen adaptasyon (G1 veya G2) pilotta, ana testten önce sabitlenir; test skoruna göre seçilmez. R1 aynı başlangıç checkpoint'inden alternatif temsille eğitilir ve değerlendirilir; train/validation örnekleri, seed, girdi bütçesi, eğitim ayarları ve decoding eşleşen sistemle aynı tutulur. Yalnız inference aşamasında temsil değiştirmek ayrı bir araştırma sorusudur. İki farklı abstractive konfigürasyon koşulu G0/G1/G2 ile sağlanır.

**L0/L1 ana deney kapsamındadır.** Büyük model adayları Qwen2.5-7B-Instruct veya Llama-3.1-8B-Instruct; erişim, lisans ve Colab pilotunda ölçülen VRAM uygunsa seçilir. Bunlar sürdürülemezse 3B sınıfına düşülür ve gerekçe/maliyet kaydedilir. Varsayılan olarak L0/L1 için ek fine-tuning yapılmaz; aynı dış fold'ların tüm test kayıtlarında, toplam 200+ PMID için birer OOF (out-of-fold) çıktı üretilir. Her fold'da L0 ile küçük sistemlere birebir aynı kaynak pasaj metni, sırası ve kimlikleri verilir (talimatın anlamı aynı, modelin giriş şablonu farklı olabilir). Tokenizer farklılığından ötürü token sayıları eşit olmak zorunda değildir; her model için ayrı loglanır ve sessiz truncation yapılmaz. L1'de aynı checkpoint, quantization, prompt talimatı, decoding ve çıktı sınırı korunur, yalnız kaynak bağlamı değişir: sığıyorsa temiz gövdenin tamamı, sığmıyorsa önceden belirlenmiş daha geniş bütçe ile deterministik temsil (L0 pasajları korunarak genişletilir); gerçek bağlam, pasaj kimlikleri ve varsa kapsam kaybı kaydedilir. G0–L0 karşılaştırması aynı içerikte iki adaptasyonsuz sistemin, G1/G2–L0 ise uyarlanmış küçük modellerin daha büyük instruction modele karşı performansını gösterir. L1–L0 eşleştirmesi aynı büyük modelde bağlam genişlemesinin etkisini ölçer. Mimari, ön eğitim ve instruction tuning farkları nedeniyle bu deneylerden saf parametre sayısı etkisi çıkarılmaz.

LongT5-base alternatif uzun girdi adayıdır; mimari değişimi bağlam etkisiyle karıştırılmaz. BioBERT/PubMedBERT tek başına üretici değildir. Chunking gerekirse DANCER benzeri eğitimde bölüm hedefi eşleme veya map-reduce; her parçaya tüm abstract'ı hedef kopyalama ana yöntem değildir. Ara özetler ve toplam çağrı/token maliyeti saklanır.

**D-012 literatür genişletmesi:** Plan 002 S0–S1'de domain-adapted üreticiler ve biyomedikal kompakt temsil kaynakları incelenir; LongT5/Longformer-LED/Summⁿ/DANCER P1, MiniCheck ayrıntılı P2 literatür alternatifidir. Bu inceleme mevcut ana deney matrisine model/metric/koşu eklemez. Medikal QA, klinik not, abstract sıkıştırma, extractive ve çok belgeli sentez ile bilimsel full-text→abstract ayrı görevlerdir. Clinical-Longformer ve BioBERT/BiomedBERT/SciBERT/BioLinkBERT encoder'ları doğrudan üretici değildir; generator'a verilecek pasajların seçimine aday olabilir. İlan edilen context, gerçek deney input'u ve bizim pilot ölçümümüz ayrı tutulur; Colab maliyeti ve kontaminasyon bilinmeyenleri korunur.

Domain temsil hipotezi ileride aynı gövde, aynı üretici-token bütçesi, aynı abstract üreticisi ve split/training/decoding/metric koşullarıyla değerlendirilebilir; selector'ın ek eğitimi/çağrı maliyeti ayrıca raporlanır. Hedef abstract'tan etiket türetme yalnız ilgili train fold'unda olabilir; validation seçime ayrılır, validation/test referansından selector etiketi veya test girdisi oluşturulmaz. MeSH sözlüğü/UMLS genel kaynakları ile makaleye atanmış MeSH/keywords ayrılır: abstract'tan etkilenebilen makale etiketleri varsayılan input özelliği yapılmaz. Kesin yöntem/model ve deney bütçesi seçilmedi; kaynak bulgusu ile projemize ilişkin hipotez ayrı kaydedilir.

### 4.3 Eğitim ve istatistik

Beş dış fold, grup bazlı ve mümkünse çalışma türü gibi önceden belirlenen etiketlerle stratified. Tek hastalıkta hastalık etiketine göre stratification anlamsızdır; seçilen değişken ve küçük sınıf birleştirmesi belgelenir. 200 kayıtta yaklaşık 40 test, 160 train/validation; 16–24 validation ve 136–144 train. Grup kısıtları nedeniyle sayılar değişebilir. Her fold orijinal checkpoint'ten başlar; TF-IDF, öğrenilmiş seçici ve diğer fit işlemleri yalnız train. Hiperparametre, early stopping, decoding ve checkpoint yalnız validation. Test bir kez, seçimler kilitlendikten sonra. Seed, model revision, tokenizer, paket, donanım, dtype, batch/accumulation, LR, epoch, LoRA rank/alpha/dropout/target modules, trainable/total parameters, süre, peak allocated/reserved VRAM ve OOM kaydı. Full FT ve LoRA için karşılaştırılabilir arama bütçesi; quantization farklıysa confound olarak raporla. Colab GPU, kullanılabilir VRAM, süre/bütçe ve çalışma kesintisi riski pilotta ölçülür; donanım erişimi veya bitiş süresi garanti kabul edilmez.

**Multi-seed ve optimizasyon:** Aynı dış fold'lar ve iç train/validation ayrımı üzerinde G1/G2/R1 için training seed'leri 23, 42, 7 kullanılır; her fold/seed orijinal checkpoint'ten başlar. Split seed ayrı kaydedilir; training seed değiştirmek veri bölmesini değiştirmez. Python/NumPy/PyTorch RNG, dropout ve data-loader rastlantısallığı kontrol edilir; generation, HPO ve bootstrap seed'leri ayrı tanımlanır. Donanım/işlem kaynaklı nondeterminism ve deterministik ayarların maliyeti raporlanır; seed kaydı tam sayısal eşdeğerlik garantisi değildir.

Validation tabanlı hiperparametre optimizasyonu ve early stopping zorunludur. Kesin arama alanı, aday/step/süre bütçesi, arama yöntemi, early-stopping metriği/patience ve değerlendirme sıklığı pilot sonrasında ana deney öncesinde mevcut plan/config'te belirlenir. Manuel, grid veya random search yeterli olabilir; Optuna zorunlu değildir. G1/G2 için karşılaştırılabilir arama bütçesi; R1 için eşleşen sistemin fold/seed ayarları korunur. Seed'ler arasında HPO/decoding ayarlarının nasıl paylaşılacağı pilot sonrası belirlenir; hiçbir seçim başka fold'un validation/test bilgisiyle globalleştirilmez. Tüm fold/seed seçimleri tamamlanmadan dış test skorları incelenmez.

Asgari ana eğitim iş yükü G1/G2/R1 için 3 sistem × 5 fold × 3 seed = **45 koşu**; HPO aday eğitimleri, pilot ve inference bunun dışındadır. E0/G0/L0/L1 için yeni bir training seed tekrarı varsayılmaz; aynı config'e ait deterministik tahmin tekrar kullanılabilir. Fold/seed-bazlı G1 decoding seçimi G0 girdisinin üretim ayarını değiştirirse ayrı inference/config kimliği kaydedilir. Her sistemin gerekli çıktı sayısı nihai N ve gerçek inference ayarlarıyla hesaplanır.

200 sayıları yalnız alt sınır örneğidir. N=250 için yaklaşık 50 test / 200 iç train+validation; N=300 için 60 test / 240 iç train+validation; N=500 için 100 test / 400 iç train+validation. İç validation bu %80'lik bölümün %10–15'idir; çalışma grupları sayıları değiştirebilir. Nihai N test sonuçlarına göre seçilmez.

**Decoding protokolü (v4 yönergesiyle uyumlu):** Her dış fold'un validation bölümünde, test öncesinde aşağıdaki aşamalı arama yapılır; tüm kombinasyonların çarpımı zorunlu değildir.

| Aşama | Adaylar ve sabitler |
|---|---|
| Çıktı uzunluğu | Seq2seq için yönergedeki `max_length` = 50 / 100 / 150; başlangıçta `num_beams=4`, `do_sample=False`. Kullanılan API'deki uzunluk anlamını ve gerçek çıktı token sayılarını kaydet; `max_new_tokens` ile sessizce eşitleme. |
| Beam search | Seçilen uzunlukta `num_beams` = 2 / 4 / 6, `do_sample=False`; temperature taraması yok. |
| Sampling | Seçilen uzunlukta `do_sample=True`, `num_beams=1`, temperature = 0.3 / 0.7 / 1.0; seed ve diğer sampling ayarları sabit. |
| Seçim | Validation ROUGE-L F1 en yüksek konfigürasyon; eşitlikte ROUGE-1 F1, sonra daha düşük süre. Beam ve sampling adayları aynı validation kayıtlarında karşılaştırılır. Bütün aday skorları ve parametreler saklanır. |

Ana kontrollü karşılaştırmada G1'in ilgili fold/seed validation aramasıyla seçilen decoding, o karşılaştırmadaki G0/G1/G2 ve R1 için ortak uygulanır; seed'ler arasında paylaşım kuralı pilot sonrasında belirlenir. Ayrı sistem bazlı decoding araması gerekirse ikincil analiz olarak önceden tanımlanır. L0/L1 için ortak ve önceden sabit decoding, çıktı bütçesi ve prompt kullanılır; ayar seçimi gerekirse yalnız ilgili fold'un validation verisi kullanılır. Büyük modelin tokenizer'ına uygun çıktı sınırı ve küçük modelle karşılaştırılabilir hedef uzunluğu belgelenir. Test referansları seçimde kullanılmaz.

Fold skorları, mean±SD ve bootstrap %95 CI; eşleştirilmiş OOF farklarını PMID veya yakın kopya grubu düzeyinde yeniden örnekle. Aynı makale ve sistem çiftleri birlikte kalır. Fold eğitimleri örtüşür; CI yeniden eğitim/seed belirsizliğinin tamamını kapsamaz. Ana kontrastlar G1−G0, G2−G1, R1−eşleşen sistem, L0−G0 ve L1−L0; L0−G1/G2 ek sistem karşılaştırmalarıdır. Skorlar yanında süre, peak VRAM ve gerçek giriş/çıkış uzunlukları raporlanır. Ek analizler ayrı; karşılaştırmaların çoklu olduğu belirtilir. Test sonucu kötü diye protokol değiştirme.

OOF ve fold skorları her training seed için ayrı verilir; ayrıca üç seed'in OOF skorlarının mean±SD'si ve eşleştirilmiş sistem farkları raporlanır. En iyi seed seçilmez; 15 fold/seed hücresi bağımsız 15 veri seti gibi yorumlanmaz. Bootstrap'ta aynı makale/grubun sistem ve seed çıktıları birlikte tutulur; aynı PMID'nin üç seed çıktısı üç bağımsız makale değildir. Makale bootstrap CI'si ile seed değişkenliği ayrı belirsizliklerdir; üç seed'in sınırı belirtilir.

## 5. Görev A — değerlendirme

Tüm dış test çıktılarında yazar abstract'ına karşı ROUGE-1/2/L F1 ve BERTScore F1. Lsum ayrı adlandırılır; ölçek, stemming, tokenizer, BERTScore checkpoint/hash, IDF/rescaling, kırpma ve sürümler kaydedilir. Üretilen kelime/gövde kelime ve üretilen kelime/referans kelime oranı; gerçek input token ayrıca. Referans benzerliği olgusallık değildir. Extractive fragment coverage/density isteğe bağlı kopyalama tanısıdır; kalite sıralaması değildir.

### 5.1 Kanıt zinciri ve çift yönlü ölçüm

Her seçilmiş PMID için 1–3 önemli bilgi birimi (ana sonuç, temel yöntem, sonuç yorumu), yazar abstract'ı ve özgün gövde yardımıyla belirlenir. Gövdede doğrulanamayan referans iddiası ayrı işaretlenir; otomatik olarak model hatası sayılmaz. Her birim için özgün XML/tablo → temiz gövde → gerçek tokenize edilmiş girdi → çıktı bağlantısı.

| Ölçüm | Pay / payda |
|---|---|
| Girdi kapsamı | Girdide tam destekli ana birim / gövdede doğrulanmış ana birim |
| Koşullu aktarım | Girdide destekli ve çıktıda doğru birim / girdide destekli birim |
| Uçtan uca tamlık | Çıktıda doğru ana birim / gövdede doğrulanmış ana birim |
| Çıktı desteği | Gövdede tam destekli çıktı iddiası / denetlenen doğrulanabilir çıktı iddiası |

Sıfır payda NA; ham sayılar ve değerlendirilebilir örnek sayısı. Makale başına macro ortalama ana; micro ek. Girdide görünmeden gövdeye uygun çıkan bilgi koşullu aktarım sayılmaz. Çıktı iddiası: destekli, kısmi, çelişkili, arandı-bulunamadı, değerlendirilemedi. Ana birim: tam/kısmi/yok/çelişkili. Belirsiz vakaları ayrı raporla; yokluk çelişki değildir.

### 5.2 Zorunlu manuel inceleme ve kontrollü hata testi

D-009 uyarınca öncelik otomatik metrikler, kontrollü model karşılaştırmaları, factuality analizi ve seçilmiş başarısız örneklerin incelenmesidir. Ders yönergesinin zorunlu manuel kontrolleri korunur: en az 20 gerçek hatalı/başarısız özet üzerinde kritik bilgi atlama, yanlış ilişki, sayı/yön/grup/zaman, nedensellik, çalışma atfı, çelişki ve belirsizlik hataları kaynakla denetlenir. Hedefli başarısız örneklerden genel hata prevalansı çıkarılmaz; 10 pilot makalede 20 çıktı üretilmesi bu şartın sağlandığı anlamına gelmez. §5.1 kanıt zinciri ve §6 PMID/iddia desteği kontrolleri korunur; uygulanacak manuel alt küme ve sınırlar değerlendirme aşamasında kaydedilir.

Kapsamlı, çok değerlendiricili ve kör insan değerlendirmesi zorunlu değildir; ihtiyaç veya akademik yayına dönüşüm halinde ayrı kapsam/bütçe kararıyla ele alınabilir. Yapılırsa ortak örnekler, sistem kimliğinin gizlenmesi, rastgele çıktı sırası ve bağımsız puanlama planlanır; değerlendirici uzmanlığı, uyum, süre ve sınırlılıklar gerçek gözlemlerle raporlanır. Bu seçeneğe değerlendirici bulmak hastalık fizibilitesinin zorunlu kapısı değildir.

Kontrollü test: doğru iddia, anlamı koruyan paraphrase, tek hata varyantı. Sayı/yön/grup/zaman/negasyon/atıf değişiklikleri; doğru>bozuk çift sayısı, eşitlik, paraphrase farkı. LongDocFACTScore [3] ilk uzun belge adayı; getirilen pasajlar elle kontrol edilir. Legacy AlignScore/MiniCheck ancak aynı tanıdan geçerse eklenir. LLM judge zorunlu değil; kullanılırsa model ailesi/self-preference, sıra ve uzunluk yanlılığı kontrolü, insan alt kümesiyle kalibrasyon. Tek birleşik kalite skoru oluşturma.

## 6. Görev B — PMID bağlantılı sentez (Legacy DR3'ün ana katkısı)

Amaç sistematik derleme veya meta-analiz iddiası değil, dondurulmuş korpusun izlenebilir anlatısal sentezi. A'nın çıktıları gezinme için kullanılabilir; bilimsel kanıt orijinal abstract'tır. En az 200 kayıt işlenir, her kaydın atıf alması gerekmez. En az üç tema ve 500–1.000 kelime. Çıktı dili hocayla teyit edilir.

### 6.1 Aşamalı mimari

B0: orijinal abstract + metadata → tematik gruplama → bölüm bazlı grounded generation → deterministik PMID eşleme → iddia kontrolü. Bu ChatGPT DR3'ün minimal A'sıdır. B1: buna her abstract için kanıt kartı ekle (Claude DR3'ün minimal A'sına yakın); önerilen ana sistem, önce küçük pilotta doğrulanır. B2: otomatik NLI/LLM destek kontrolü ve tek düzeltme turu, yalnız ihtiyaç varsa. OpenScholar [4] retrieval ve atıflı sentez için emsal; 45 milyon makalelik altyapısı bu ders projesine taşınmaz. ALCE [5] atıf kalitesinin ayrı ölçülmesini destekler; MS² [6] çoklu tıbbi kanıt birleştirme emsalidir.

Kanıt kartı JSONL: source_id, PMID, title, year, publication_type, study_design, population_or_system, intervention_or_exposure, comparator, outcome, finding, numeric_result, direction, uncertainty, limitations, evidence_spans, themes. Bilgi yoksa null; PICO her temel bilim makalesine zorlanmaz. Alıntı gerçekten orijinal abstract'ta mı kodla kontrol et; eşleşme anlamsal destek garantisi değildir. Her kayıt en az bir tema veya gerekçeli out-of-scope etiketi alır. Temalar hastalık seçildikten sonra belirlenir (ör. mekanizma, tanı, tedavi). Tema bazında tüm kartları tarayıp önemli azınlık ve null sonuçları koru. Nihai üretici ilgili orijinal abstract pasajlarına erişir; yalnız ara özetlere dayanmaz.

### 6.2 Atıf güvenliği

Model yalnız izinli S001 benzeri iç kimlikleri üretir; kod bunları PMID'ye çevirir, bilinmeyen ID'yi reddeder. Nihai metinde örnek biçim: (PMID: 12345678) — bu yalnız biçim örneğidir, gerçek kaynak değildir. Her önemli iddia için claim_id, claim_text, source_ids, PMID listesi, evidence span, support label, reviewer ve revision sakla. Gerçek PMID olması yeterli değil: doğru makale, doğru pasaj, iddianın tam desteği, bağlam ve tüm önemli iddiaların kapsanması ayrı denetlenir. Birden çok kaynak gerekiyorsa birlikte göster; kaynak dışı iddiayı düzelt veya çıkar. Otomatik kontrol sonrasında insan doğrulaması; 500–1.000 kelimelik nihai metinde mümkünse bütün önemli iddialar.

### 6.3 Çelişki, trend ve boşluklar

Benzer popülasyon/müdahale/sonlanım ve zaman noktası olan sonuçları karşılaştır. Farklı doz, tasarım, ölçüm veya popülasyon bağlamsal fark olabilir; otomatik çelişki değildir. Anlamlı fark bulunmaması eşdeğerlik değildir. İlişki nedensellik değildir. Derleme ve özgün çalışmayı bağımsız iki kanıt gibi sayma; örtüşen kohortları işaretle. Yayın yılı ve çalışma dönemi ayrı; yıl bazlı kayıt sayısı yalnız bu korpusun betimsel eğilimidir. Araştırma boşluğu için 'bu korpusta az temsil edildi' gibi sınırlı dil; bütün literatürde hiç çalışma yok iddiası kurma. Etki büyüklüklerini birleştirerek meta-analiz yapma.

### 6.4 B değerlendirme ve pilot

Önce aynı 20–30 abstract ve eşit çıktı bütçesiyle B0/B1 pilotu: kart şeması, geçerli JSON, kaynak alıntısı eşleşmesi, tema kapsamı, 15–20 iddia kontrolü ve maliyet. Bu pilot büyüklüğü yeni öneridir, yönerge şartı değildir. B1, kanıt izlenebilirliği ve kapsam bakımından yeterince yarar sağlarsa ana sistem; aksi durumda doğrulanmış B0 ile devam edilir ve gerekçe kaydedilir. Seçilen sistem 200+ özgün kaydın tamamını işler; derleme/meta-analiz eklenirse ayrı tür olarak gösterilir ve özgün kayıt sayısı yerine sayılmaz. Ek eğitim başlangıçta gerekmez.

| Ölçüm | Tanım |
|---|---|
| PMID geçerliliği | Korpus whitelist'inde çözümlenen kaynak atfı / tüm kaynak atıfları |
| Atıf desteği (citation precision) | Tam destekli iddia–atıf çiftleri / denetlenen iddia–atıf çiftleri |
| İddia kaynak kapsamı | Yeterli kaynakla desteklenen önemli iddialar / tüm önemli iddialar; çok kaynaklı iddialarda birleşik destek ayrıca |
| Korpus işleme kapsamı | Başarıyla işlenen benzersiz kayıt / hedef korpusun benzersiz kayıt sayısı |
| Tema kapsamı | Her tema için atanmış, işlenmiş ve nihai sentezde atıf verilen benzersiz PMID sayısı; çoklu temalar ayrı raporlanır |
| Farklı yönlü/azınlık/null bulgu temsili | Sentezden önce işaretlenen önemli bulgu birimleri içinde doğru yansıtılanların sayısı / ilgili yön kategorisindeki toplam birim; kategori ve tema bazında |
| Çelişki koruma oranı | Karşıt sonuçların ikisi de bağlamıyla doğru yansıtılan önceden işaretlenmiş karşılaştırılabilir bulgu çifti / incelenen önceden işaretlenmiş karşılaştırılabilir, çelişkili bulgu çiftleri |

Tüm oranlarda ham pay/payda ve sıfır paydada NA. Tematik denetim ve çelişki çiftleri çıktı görülmeden orijinal kaynaklardan belirlenir; farklı popülasyon, yöntem veya sonlanım yapay çelişki sayılmaz. Bütün çiftlerin taranması mümkün değilse önceden belirlenmiş denetim alt kümesi ve büyüklüğü raporlanır. Baskın olumlu bulguların yanı sıra olumsuz, azınlık ve anlamlı fark bulunmayan sonuçlar korunur. Her tema için atıf almayan kayıtların/kartların listesi ve gerekçesi (tekrar, kapsam dışı, çıktı uzunluğu vb.) denetim tablosunda saklanır. Atıf sayısı tek başına kanıt kapsamı değildir; her kayıt için atıf kotası koyulmaz ve gerekçeli kapsam kayıpları şeffafça gösterilir. FactPICO [7] klinik PICO ve sonuç hatası etiketlerine emsal, tüm araştırma türlerine doğrudan benchmark değil. B için gold sentez yoksa ROUGE ana kalite ölçütü değildir.

## 7. Uygulama yol haritası ve teslim kapıları

| Aşama | Çıktı / geçiş şartı |
|---|---|
| P0 | Konu onayı, sorgu ve lisans fizibilitesi; 200/250/300/500 uygun çift potansiyeli, tercih 250–300 (kalite varsa 300), bağımsız 10 pilot |
| P1 | Pilot ve ana korpus için ham XML, manifest, parser testleri; önce 10 bağımsız pilot kaydın temizlenmesi, ardından 200+ uygun çift ve QC/dışlama raporu |
| P2 | 10 makale A/B pilot, kanıt zinciri, süre/VRAM; gerekiyorsa eşit ayarlı kısa adaptasyon kontrolü ve geçici temsil kararı |
| P3 | Nihai N ve ölçülen maliyet; sabit grup fold'ları, üç training seed, HPO/early-stopping bütçesi ve seçim kuralları; test izolasyonu; Colab eğitim/inference/resume smoke test |
| P4 | G1/G2/R1 için 5 fold × 3 seed; validation HPO, early stopping ve decoding; E0/G0/L0/L1 kontrolleri, seed-bazlı OOF ve maliyet |
| P5 | Otomatik metrikler, factuality/kontrollü hata testi, zorunlu manuel inceleme ve en az 20 gerçek başarısız özet, eşleştirilmiş istatistik; kapsamlı kör çalışma yalnız D-009'a göre koşullu |
| P6 | B0/B1 pilot, seçilen sistemle 200+ özgün kayıt (B1 ise kanıt kartları), PMID sentezi, tema/kapsam ve çelişki denetimi |
| P7 | 20–25 sayfa rapor, 10 dk sunum/demo, kod ve yeniden çalıştırma talimatı |

Repository düzeni ve kayıt sahipliği için [PROJECT_CONTEXT](PROJECT_CONTEXT.md) ve AGENT_WORKFLOW kullanılır; Plan 000'da oluşturulan altyapı yeniden üretilmez. Bağımlılıklar D-002 uyarınca uv + pyproject.toml + tek uv.lock ile yönetilir. Lisans kısıtlı ham metinleri ve API anahtarlarını git'e koyma. Her aşamada config/hash/commit, komut, log ve QC çıktısı; karar günlüğü önceki sürümü korur. Agent'a tek aşama ve kabul kriteri ver; sonraki aşamaya otomatik geçmesin. Testler: XML hedef sızıntısı, tablo birimi, grup izolasyonu, token üst sınırı, deterministik seçim, PMID whitelist, null alanlar, metric ölçeği.

### 7.1 GitHub–Colab–Drive çalışma protokolü

Ana hesaplama altyapısı Google Colab'dır. RTX 5080 proje yürütme planının parçası değildir; yerel ortam veya agent kod yazımı, küçük CPU testleri ve sonuç incelemesi için kullanılabilir. Colab GPU kapasitesi ve çalışma süreleri smoke test ile belirlenir.

| Katman | Saklanacak / yapılacak işler |
|---|---|
| GitHub (tercihen private repo) | Kaynak kod, notebook, config, bağımlılık kilidi, testler, karar günlüğü, paylaşılmasına izin verilen küçük manifest ve anonim deney özetleri. Ham veri, büyük model ağırlığı, checkpoint, lisans kısıtlı içerik veya token/anahtar commit edilmez. |
| Google Drive | İzinli ham XML, temiz veri, tüm manifest ve fold dosyaları; pilot çıktıları, model checkpoint'leri, adapter'lar, OOF tahminleri, evidence log, değerlendirmeler ve çalışma kayıtları. Veri sürümü ve hash ile takip edilir. |
| Colab runtime | Repo'nun belirli commit'i, bağımlılık kurulumu, aktif model/veri cache'i, eğitim/inference ve metrik hesaplama. Geçici çalışma alanı kalıcı depo kabul edilmez. |

**Günlük akış:**

1. Agent bir aşamanın kodunu, notebook'unu ve smoke testini hazırlar; rutin plan dalı commit/push işlemlerini AGENT_WORKFLOW §7 (D-007) altında yürütür. Main'e merge açık araştırmacı onayını bekler.
2. Kullanıcı Colab'da GitHub notebook'unu açar, kod revizyonunu belirli bir commit'e sabitler, Drive'ı bağlar ve gerekli bağımlılıkları kurar. Kimlik bilgileri notebook'a düz metin yazılmaz.
3. Notebook CPU/GPU, GPU modeli, VRAM, paket sürümleri, seed, git commit, config/hash, veri sürümü ve split hash'i kaydeder. Aktif veri ve ağırlıklar gerekirse runtime'ın yerel diskine kopyalanır; sonuçlar ve checkpoint'ler belirlenen aralıklarla ve her fold bitiminde Drive'a aktarılır.
4. Her eğitim ayrı `runs/<run_id>/<system>/seed_<training_seed>/fold_<k>/` altında tutulur; HPO adayları trial kimliğiyle ayrılır. Training seed'i olmayan kontrollerde inference/config kimliği kullanılır. Config ve manifest, checkpoint, validation arama sonuçları, metrikler, tahminler ve loglar sürümle eşleşir; önceki koşular üzerine yazılmaz.
5. Her fold için tamamlanma işareti yalnız tahminlerin beklenen benzersiz test PMID'leriyle birebir eşleşmesi, gerekli dosyaların yazılması ve manifest doğrulanmasından sonra oluşturulur. Kesilen full FT çalışması model, optimizer, scheduler ve RNG dahil uygun eğitim durumu checkpoint'inden; LoRA çalışması adapter ve eğitim durumu ile doğru temel model revizyonundan sürdürülür. Kaydedilen durum yetersizse fold baştan çalıştırılır, kesinti loglanır. Inference ve metrik aşamalarında PMID bazlı ara kayıtlar sayesinde doğrulanmış çıktılar yeniden üretilmez; çift kayıt yasaktır. Resume ancak aynı veri, kod ve config ile yapılır.
6. Kullanıcı, agent sonraki aşamaya geçmeden logları ve küçük metrik/QC özetlerini paylaşır (repo veya dosya üzerinden). Agent'ın Colab veya Drive'a otomatik erişimi varsayılmaz; GPU çalıştırma adımı kullanıcı kontrolündedir. `.gitignore` veri, checkpoint, cache ve gizli bilgileri kapsar.

## 8. Kaynak denetimi ve literatür kullanım sınırları

Durum kodları: V = v1.0 hazırlanırken resmi/yayıncı sayfası yeniden kontrol edildi; R = önceki birleşik raporda özgün tabloya kadar kontrol edildiği belirtilen, burada yeniden tam tablo denetimi yapılmayan kaynak; L = legacy aday, yeniden bağımsız doğrulama bekliyor. V tüm sayısal ayrıntıların yeniden hesaplandığı anlamına gelmez.

| Kaynak | Durum | Kullanım |
|---|---|---|
| [1] NCBI PMC OA subset — https://pmc.ncbi.nlm.nih.gov/tools/openftlist/ | V | Lisans ve erişim yöntemi |
| [2] Guo et al. LongT5 — https://aclanthology.org/2022.findings-naacl.55/ | V + R | Uzun bağlam; DR4 Tablo 8: large 4k/8k/16k R1 48.38/49.81/49.98, ayrı eğitilmiş koşullar |
| [3] Bishop et al. LongDocFACTScore — https://aclanthology.org/2024.lrec-main.941/ | V + R | Uzun kaynak olgusallığı; DR6 Tablo 3–4 τ .61/.29, farklı insan kanıt erişimi; doğruluk yüzdesi değil. §5.1 kaynak-temelli karşılaştırmalar, bu projenin yazar abstract'ına karşı referans benzerliği değerlendirmesiyle aynı değildir |
| [4] Asai et al. OpenScholar — https://doi.org/10.1038/s41586-025-10072-4 | V | Nature 2026, PMID 41639446; retrieval ve citation-backed sentez |
| [5] Gao et al. ALCE — https://aclanthology.org/2023.emnlp-main.398/ | V | Citation quality, genel alan |
| [6] DeYoung et al. MS² — https://aclanthology.org/2021.emnlp-main.594/ | V | Çoklu tıbbi çalışma sentezi |
| [7] Joseph et al. FactPICO — https://aclanthology.org/2024.acl-long.459/ | V | 345 RCT plain-language summary; görev farklı |
| [8] Manakul & Gales — https://aclanthology.org/2021.acl-long.470.pdf | R | DR5 Ek Tablo 11: aynı eğitimde 45.06→46.46 R1; seçici tüm gövdeyi tarar |
| [9] Shernazarov et al. — https://arxiv.org/abs/2603.21970 | R | Ön baskı; DR4 LoRA 41.91/full FT 38.65 R1; 120k örnek, 512 token, farklı tuning bütçesi |
| [10] Chen et al. — https://pmc.ncbi.nlm.nih.gov/articles/PMC11972378/ | R | DR4/6 Tablo 4: GPT-4/BART okunabilirlik 4.73/4.05, tamlık 3.57/4.02; 50 makale |
| [11] Krishna et al. LongEval — https://aclanthology.org/2023.eacl-main.121/ | R | İnce birimle insan değerlendirmesi |
| [12] Cohan et al. — https://aclanthology.org/N18-2097/ | R | Uzun bilimsel makale özetleme |
| [13] Pilault et al. — https://aclanthology.org/2020.emnlp-main.748/ | R | Extract-then-abstract |
| [14] Nursal & Mitchell — https://aclanthology.org/2026.findings-acl.554/ | R | Dört model + bir yazar adayından herhangi modelin ilk olma oranı %85; bire bir üstünlük değil |
| [15] Baumgärtel et al. — https://doi.org/10.1016/j.isci.2026.117438 | L | Legacy highlights benchmark; sayı ve lisans ayrıntıları yeniden teyit edilmeden nihai rapora taşınmaz |
| [16] SciFact, AlignScore, MiniCheck, SummaC, QAFactEval | L | Legacy tanısal adaylar; uygulama zorunlu değil |

DR4–6 birleşik raporlarındaki ek kaynaklar (PEGASUS, DANCER, SUSIE, Summ^N, Hwang, Rogue Scores, Bengio–Grandvalet) ayrıntılı deney tabloları için korunur. Bunların skorları yeni proje sonucu değildir. V1.0 sırasında yapılan yeni doğrulama seçili yedi temel kaynakla sınırlıdır; tüm legacy bibliyografyası ve önceki sayısal tablolar bağımsız yeniden denetlenmiş değildir. Nihai akademik rapora alınacak her R/L iddiası özgün yayın üzerinden tekrar kontrol edilmelidir.

## 9. Açık kararlar ve riskler

Açık kararlar/takipler: D-011 ders sorumlusu konu onayı, nihai N, koşullu lisansların tekil kullanım onayı, Colab GPU kapasitesi ve bütçesi, B dili, gerekiyorsa model hizmetlerine dış API izni, zorunlu manuel incelemelerin ayrıntıları, checkpoint/decoding, R1 adaptasyonu ve D-004 B model kullanım koşulu. Araştırmacı Parkinson'ı seçti; Plan 001 kapandı. Tarih/lisans çerçevesi D-008 ile kararlaştırıldı; D-009 kapsamlı insan değerlendirmesini koşullu seçenek olarak ayırır. D-005 ile HPO/early stopping ve 5-fold × 3 seed ana kapsamdır; kesin arama alanı/yöntemi, eğitim bütçesi ve seed'ler arasında ayar paylaşımı pilot sonrasında belirlenir. D-006 ile 200 alt sınır, tercih 250–300/kalite varsa 300 ve bağımsız 10 pilot hedefi geçerlidir; kalite sayı için gevşetilmez. L0/L1 ana kapsamda kalır. Plan 002 — Methodological Literature Verification and Reference Archive tamamlandı; S0–S2 kabul edildi, geniş S3/S4 incelemeleri gerçekleştirilmeden ilgili geliştirme planı öncesine devredildi (D-014). Aktif Plan 003: S0–S3 kabul edildi; S4 onaylı 100 adaylık edinim checkpoint’i tamamlandı; S5 nihai kabulü yapılmadı. S5 yerel pilot QC teslimi incelemede; S5 bütünü ve S6 tamamlanmadı. Gerçek fizibilite kanıtı tamamlanan Plan 001'dedir; bu belge model deneyinin yürütüldüğünü göstermez.

## 10. Girdi belgeleri ve sürüm geçmişi

NLP_Donem_Projesi_Biyomedikal_Metin_Ozetleme_duzeltilmis_v4(2).docx; DR4_DR5_DR6_Proje_Rehberi(1).docx; DR4/5/6_Birlesik_Rapor(1).md; Chatgpt Deep Research 1/2/3(1).md ve Claude Deep Research 1/2/3(1).md. Eski raporlar tarihsel arşiv olarak saklanır. Bu belge güncel çalışma rehberi önerisidir; yönergeyi değiştirmez.


| Sürüm | Tarih | Değişiklik |
|---|---|---|
| 1.0 | 6 Aralık 2026 | Yönerge ve DR1–6 sentezi; deney öncesi ilk bütünleşik rehber. |
| 1.1 | 7 Aralık 2026 | L0/L1 ana deney kapsamına alındı; kontrollü sistem/bağlam karşılaştırmaları ve validation tabanlı decoding tanımlandı; pilot temsil kararının sınırları ve R1 kontrolü netleştirildi; Görev B kapsam/çelişki metrikleri ölçülebilir hale getirildi; GitHub–Colab–Drive ve kesintiden sürdürme protokolü eklendi; yol haritası ve açık kararlar güncellendi. |
| 1.1 güncellemesi | 8 Aralık 2026 | D-005/D-006: validation HPO, early stopping ve 5-fold × 3 seed ana kapsam; 200 alt sınır, tercih 250–300/kalite varsa 300 ve bağımsız 10 pilot. Yeni deney veya literatür taraması yok. |
| 1.1 Plan 001 uyumu | 8 Aralık 2026 | D-008/D-009: tarih/lisans çerçevesi, değerlendirme öncelikleri ve zorunlu manuel inceleme ayrımı; aday çeşitliliği, veri rezervi ve örnekleme sınırları. Veri veya eğitim sonucu yok. |

V1.1, v1.0'ın kaynak denetimi ve Legacy DR1–3 / DR4–6 sentezini korur. Bu revizyonda yeni literatür taraması veya deney yapılmamıştır; önerilen uygulama protokolü geliştirilmiştir.
