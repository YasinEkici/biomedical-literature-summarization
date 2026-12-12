# Plan 005 — Task A Model Training, Hyperparameter Optimization and Experimental Evaluation

**Durum / tarih:** Aktif / 13 Aralık 2026, İstanbul. S0–S3 profiler tamamlandı; reçete kilitlendi (D-020). S4 ana kuyruğu ve Qwen pilotu araştırmacının L4 oturumunu bekliyor.

**Araştırmacı onayı:** 12 Aralık 2026 akşamı taslak genel olarak onaylandı. Bilimsel ve teknik uygulama sorumluluğu Claude Code'a devredildi. S0–S2 ayrıca onay beklemeden yetkili. Colab'ı yalnız araştırmacı çalıştırır. Profiler bitmeden ana kuyruk başlamaz. Main merge ve plan kapanışı ayrı onay ister. Görev B bu planda başlamaz.

**Uygulama dalı:** `plan/005-task-a-training-evaluation` (güncel main `a5dad16` üzerinden açıldı)

**Guide aşaması:** P3–P5, Görev A

## Amaç, kapsam ve kapsam dışı

300 Parkinson makalesinin temiz gövdesinden orijinal yazar abstract’ı üret. Birincil karşılaştırma her PMID’de seed ortalaması üzerinden G2−G1 ROUGE-L F1 farkı. Ortak temsil altında iki adaptasyon ve eşit büyüklükte ayrı LR aramaları karşılaştırılır. İkinci soru G2−G2-alt ile aynı LoRA reçetesinde bölüm seçiminin katkısıdır. Üçüncü soru daha geniş bağlamda L1−L0 ile bilgi aktarımının değişmesidir. Yöntem/sonuç kapsamı, kaynak desteği ve maliyet ayrı eksenlerdir. Sonuç yönü önceden kabul edilmez.

**Teslim önceliği.** 16 Aralık Çarşamba akşamına kadar A, B, hata analizi, rapor ve sunum birlikte yetişmeli. 75 koşu bilimsel hedef, takvim sıkıştığında ilk tercihim 65. 40 koşu yalnız önceden yetkilendirilmiş acil yol. Pazar profiler kararı öncesi hiçbir süre garantisi yok. Ana korpusu, parser’ı veya Plan 004’ü değiştirme. DAPT/TAPT, hedef revizyonu/filtreleme, loss truncation, yeni yardımcı eğitimler, LongT5, BioBART, hiyerarşik, R3/R4 ve FFN-LoRA eğitimleri kapsam dışı. Görev B ayrı yürütülür.

## Girdiler ve kayıt bağlantıları

- Yerel v4 ders yönergesi, [Guide](../ULTIMATE_PROJECT_GUIDE_v1.1.md) §§4–5, [eğitim protokolü](../MODEL_TRAINING_PROTOCOL.md), [kararlar](../DECISIONS.md) D-004–007, 009, 011, 013–018, [C-005](../CLAIMS.md), [TD-008](tech-debt.md).
- [Plan 003](completed/003-parkinson-corpus-construction-data-quality.md) salt okunur manifest, kaynak ve aile hash’leri. [Plan 004](completed/004-document-representation-model-feasibility-pilot.md), [sonuç kaydı](../../results/registry.csv), [bilgi birimleri](../../results/plan004/retention.csv), yerel `runs/plan004/pilot-delivery/`. Önceki denemeler ve bütçeler tarihsel kalır.
- [Tek literatür kaydı](../literature/registry.yaml) ve bağlı notlar. DR4–7’den yalnız tek GPU, seçim, metrik ve doğal örtüşme sınırları taşınır. DR8 girdileri Git dışında. Chatgpt Web Research 8.md SHA-256 `80f74c3993ef0c3fc5acc18f2ecdb7224af6459bce2d05e576e964fe065969e6`, Claude Deep Research 8.md `f321d38e083dcd434639818e5daf8854c116d7c9249cd1f6e2ba6812434dcf5b`.

### D-014 bilimsel dayanak ve DR8 değerlendirmesi

| Kanıt ve sınırı | Tasarıma etkisi |
|---|---|
| P-018 geniş sürüm Ek E.1 PubMed 100/1.000 örnek RL F1 21,12/24,05. P-064 s.5 yayımlanan tablonun erişilebilir kesitlerinde 100 örnekle BART 21,85, LED 22,22, LongT5 18,36, ATHENA 22,63. | Küçük N’de deney makul. Veri, model, temsiller ve puanlama farklı. Bu değerler başarı eşiği olamaz. |
| P-065 Şekil 1 PaLM 2-XXS, çok dil, veri miktarı dil başına. P-014 Tablo 1–2 FLAN-base LoRA 24,52, Full FT 22,24. 119.924 eğitim örneği, 512/150, LoRA LR araması ve standart Full FT LR. P-066 Tablo 3 paralel adapter yerleşimini inceliyor. | LoRA üstünlüğü veya optimal rank gösterilmiş sayılmaz. Claude’un r16/α32 ve q,k,v,o + FFN önerisi kapasiteyi ve maliyeti birlikte değiştirir. P-013 ve pilotla izlenebilir q/v r8’i koru. |
| P-067 klinik seyir hedefleri, P-068 haberlerde varlık hataları, P-070 özetinde yüksek loss varsayımının sınırı, P-071 bilimsel kalibrasyon. | Tam gövdede bulunan bir sonuç seçilen girdide kaybolabilir. Tam hedefle bu uyumsuzluğun desteksiz üretimi artırması hipotezdir. Hedefi sansürleme. Kaynak ve seçili pasaj desteğini ayrı incele. |
| P-027 seçim varyansı, P-069 simülasyon özeti, P-025 seed değişkenliği ve P-026 fold bağımlılığı. | İç holdout ile dış test ayrılır. Bu tasarım tam iç çapraz doğrulama değildir. 24 validation kaydındaki kazananın skorunu genelleme tahmini olarak sunma. Fold SD betimseldir. |

ChatGPT’nin sıralı decoding bloklarını ve 512/1024 kontrolünü al. Claude’un düşük veri kanıtına temkinini koru. Sabit 512, daha yüksek LR, 20 epoch veya geniş adaptasyonun zorunlu olduğu çıkarımını kabul etme. Üç LR tek boyutlu sınırlı taramadır, optimum garantisi yok. [Biderman](https://arxiv.org/abs/2405.09673) adaptasyon ve unutma, [Kang–Hashimoto](https://aclanthology.org/2020.acl-main.66/) loss elemesi, [Mosbach](https://arxiv.org/abs/2006.04884) BERT kararlılığı için ikincil tarama. Bu görev için doğrudan reçete vermedikleri için yeni deney veya arşiv kaydı açılmadı. P-064/069/070 yerel PDF olmadan sınırlı doğrulandı. Diğer beş yeni kaynağın PDF’i yerelde. Ayrıntılar ilgili notlarda.

## Çıktılar ve bilgi sahipliği

Onay sonrası tek config, mevcut src ve tests altında temsil/split, eğitim ve analiz kodu, tek araştırmacı notebook’u. Plan 004’ün `document_representation.py`, `representation_pilot.py`, `pilot_resources.py`, `pilot_analysis.py` ve bootstrap akışını yeniden kullan. Pilot limitlerini veya smoke eğitim döngüsünü ana reçete olarak kopyalama. uv, pyproject.toml ve tek uv.lock. BERTScore bağımlılığını ancak uygulamada çöz.

Drive’da `runs/plan005/<run_id>/` altında durum, config, seçim, log, checkpoint, kaynak yolları ve tahminler. Git’te yalnız paylaşılabilir küçük hash/kimlik ve toplu metrik tabloları `results/plan005/`, deney dizini [registry](../../results/registry.csv). C-005 pilot olarak kalır. Gerçek bulgular CLAIMS’e, onaylı değişiklikler DECISIONS’a, açık sorunlar tech-debt’e gider. Ham metin, DR, tahminler, ağırlıklar ve secret Git dışında.

## Dal ve yetki kuralları

- Use a dedicated branch from updated main for every execution plan.
- Merge completed plans only after researcher approval.
- Follow the branch policy in docs/AGENT_WORKFLOW.md.
- [Workflow §7](../AGENT_WORKFLOW.md) ve D-007 geçerli. Yazar kimliği ve izinler değişmez. Stage incelemesi, seçici commit ve plan dalına push uygulama onayından sonradır.

## Slice'lar ve kabul kriterleri

Aşağıdaki dosyalar, komutlar ve sayılar önerilen uygulamaya aittir. S0–S6 tek onayla ilerleyebilir. Colab’ı yalnız araştırmacı çalıştırır.

### S0 — Kapsam ve config

Bağımlılık Plan 004 kapanışı ve taslak onayı. `configs/plan005_task_a.json`, protokol ve gerekli karar satırlarında eski alternatif deney kodu R1’i G2-alt olarak eşle. R1 tarihsel yöntem, R-main ve R-alt temsil adlarıdır. Model/tokenizer revision, prompt, hassasiyet, seed, limit, eşitlik kuralları ve bütçe profilleri config hash’ine girer. D-018’in 200 çağrı ve dört GPU saati burada geçmez.

| Kod | Girdi ve sistem | Eğitim / ana tahmin hedefi |
|---|---|---|
| E0 | Temiz gövdeden ilk üç bilimsel cümle, başlık hariç | 0 / 300 |
| E1 | Aynı cümle havuzunda makale içi lexical TextRank ilk üç, kaynak sırası, eşitlikte erken konum | 0 / 300 |
| G0 | FLAN-T5-base, R-main, adaptasyonsuz | 0 / 300 |
| G1 | Aynı FLAN ve R-main, Full FT | 15 / 900 |
| G2 | Aynı FLAN ve R-main, LoRA | 15 / 900 |
| G2-alt | Aynı FLAN ve LoRA, R-alt başlangıç truncation, G2 fold LR ve decoding | 15 / 900, C’de yok |
| L0 / L1 | Qwen2.5-7B-Instruct NF4, sırasıyla R-main pasajları / bunları içeren geniş kaynak | 0 / hedef 300 çift |

Extractive kollar tüm gövdeyi görür, kaynak ve çıktı kelime sayısını raporla. C’de G0−G1 aynı kaynak, checkpoint kökeni ve decoding ile fine-tuning ablation’ı. Bu, protokoldeki 45 finalin 30’a inmesi ve temsil eğitimi karşılaştırmasının kaybıdır. S0’da bu istisna ve varsayılan checkpoint metriğinin loss’a değişmesi açıkça karara bağlanır. Kontrol `uv run python -m json.tool configs/plan005_task_a.json` ve matris sayım testi. Bir scope için benzersiz trial/OOF anahtarları öngörülen adetle eşleşmeli.

### S1 — Temsil ve bölmeler

S0 sonrası mevcut temsil modülü, config ve testleri genişlet. Plan 003’ün 300/10/7 kimlik ve hash’lerini, development exposure ve aile ayrımını doğrula. Referans, B tipi yollar ve açık üçüncü taraf bileşenleri seçiciye giremez. C/D benzerliği bilimsel içeriği silmez. Aynı temiz tablo/MathML gösterimi ve kaynak konumları korunur.

1. TD-008 için R-main v2. Salt numara ve bağımsız atıf/xref parçalarını ayıkla, birim, eksi, güven aralığı ve anlamlı başlıkları koru. Başlığı yalnız bağlı içerikle say. Pilot R1’de birleşim 150/307 pasaj ve 360/5117 token (%7,04), hepsi atık sayılamaz. Results varsa ilk tam sonuç cümlesine yer ayır, ardından sabit bölüm kotaları ve kaynak sırası. Zamir veya tanımsız kısaltmada aynı bölümden en çok bir önceki cümleyi ya da açık tanımı, bütçede daha düşük öncelikli parçanın yerine dene. ROT ve tremor örneklerini denetle. Komşu bulunamazsa işaretle. Oracle abstract kullanma.
2. Aynı 10 pilot ve sabit 20 birimde eski 512, v2 512, v2 1024. R1 başlangıcı 9/10 yöntem, 2/10 sonuç, 5/20 doğru aktarım. R0 girdide 1, R2 10, R3 12, R4 10, L0 11, L1 16 birim. 512 yaklaşık %3,7 token kapsıyor. Girdi erişimi ve üretim ayrı. Her birim için destek yolu, eklenen/kaybolan pasaj, yöntem ve sonuç ayrı. 1024 önce 512 pasajlarını kilitler, kalan yeri doldurur. Prompt, ayraç ve özel tokenlar dahil son diziyi yeniden say. R-alt aynı bütçe ve promptla başlangıçtan alınır.
3. 1024, v2 512’ye göre ≥2 net ek birim, daha fazla sonuç, eski ve yeni 512’deki kritik sonuçlarda sıfır kayıp ve S3 bellek/süre geçişiyle seçilir. Bu yerel bir karar kuralı. Aksi halde v2 512, eskiye göre kaybolan kritik sonuç varsa önce pilotta düzelt. 2048 takvim dışında. R3/R4’ün 12/20 ve 10/20 gözlemi ikincil, üstünlük iddiası yok.
4. Seed 2026 ile sabit 5 dış grup fold’u. Her dış eğitim bölümünde seed 2026+fold ile %10 iç validation. Yaklaşık 216/24/60. Dondurulmuş güçlü aile ve yakın kopya grupları bölünmez, aile yoksa tekil PMID. Mevcut kimlik ve başlık/abstract yakın kopya QC kayıtlarını doğrula, çakışmayı çözmeden split’i kilitleme. Tek hastalık sabittir. Boyut, yıl ve hedeften bağımsız gövde uzunluk dilimlerini yumuşak dengele. Güvenilir çalışma türlerini kontrol et, unknown kalabilir. Modelden bağımsız tek split hash. Öğrenilen IDF vb. yalnız o fold train’de.
5. Her train fold’unda hedef p50/p90/p95/p99/max, pilot medyanı 454,5 FLAN tokenı yalnız bağlamdır. Başlıkları yayımlanan sırada bir kez tut, yeni başlık üretme, aynı normalizasyonu tüm referanslarda uygula. Tam hedef + tek EOS, sağ padding label −100, dinamik batch. Train maksimumu bellek testi içindir. Daha uzun validation/test referanslarını kırpma. Sığmayan hedefte dur ve açık revizyon iste.

**Kabul.** `uv run --group pilot python -m unittest discover -s tests`, aynı hash ile tekrar, sıfır hedef yolu, bütçe aşımı ve aile kesişimi, 300 tekil dış test üyeliği, 10/7 hariç. Pilot karşılaştırma tablosu, split ve hedef profili. Ana referanslardan global temsil seçimi yok.


### S2 — Eğitim kuyruğu, resume ve tek Colab notebook’u

S0 config ve S1 veri sözleşmesiyle `src/` altında dar bir runner, `notebooks/005_task_a.ipynb`, ilgili testler ve gerekiyorsa uv kilidi. Plan 004 bootstrap ile doğrulanmış commit, salt okunur veri paketi ve kilitli ortamı runtime’a al. Yalnız gerekli dosyaları kopyala. Araştırmacı Drive bağlar, gerçek GPU ve CU/saat bilgisini girer, profiler veya devam modunu başlatır. Aynı notebook mevcut durumu okur.

- Run kimliği commit, veri/split, temsil ve model revision, config hash, fold, eğitim/HPO seed, trial, aşama ve gerekirse decoding kimliğini içerir. Tek yazıcı, sıra bağımlılıkları ve eğitim, validation, LR seçimi, decoding, OOF için ayrı durumlar. Tamamlanmış ve hash’i doğru iş atlanır. Eksik kayıt COMPLETE olamaz.
- Her epoch sonunda ve kesinti eşiğinde güvenli optimizer sınırında yerel geçici snapshot yaz. Model veya adapter + base hash, optimizer, scheduler, scaler varsa durumu, epoch/update, örnek sırası ve imleci, Python/NumPy/Torch/CUDA RNG, en iyi loss ve patience sayacı. Drive’a sürümlü yükle, geri okuyup boyut ve SHA doğrula, en son küçük tamamlama işaretini yaz. Drive rename atomikliği varsayma. Eski iyi sürümü doğrulanmadan bırakma. Yarım yazımı yoksay, son geçerli durumdan devam et. OOF kaydı PMID bazında idempotent.
- Aktif iş için son tam state ve en iyi ağırlığı tut. Kaybeden HPO için seçim kanıtını sakla. Yalnız kendi geçici kopyalarını doğrulanmış aktarım ve saklama politikasına göre temizle. Finalde optimizer çoğaltma. Fold içinde seçimleri kilitle, ortak decoding’i belirle, OOF üret, arşivle. Test skorlarını bütün fold’lar kilitlenene kadar açma. Drive alanı yetersizse saklanacak final ağırlıkları için önceden kapasite kararı al.
- OOM, NaN/Inf, hash uyuşmazlığı, eşzamanlı yazıcı veya disk yetersizliğinde ilgili kuyruğu güvenle durdur. Otomatik precision, context veya batch değişimi yok. Yeni reçete yeni kimlik ve eşit karşılaştırma gerektirir. Zaman/CU bekçisini minibatch grupları, kayıt ve üretim blokları arasında kontrol et. Son aktarım payını ayır. Tamamlanınca doğrulanmış küçük JSON/CSV ve log paketini yaz, GPU işini sonlandır ve desteklenen runtime bağlantı kesmesini kullan. [Colab FAQ](https://research.google.com/colaboratory/faq.html) uyarınca Pro+ koşullu 24 saate kadar çalışabilir, garanti yok. Keep-alive veya limit aşma yok.

**Kabul.** S1 test komutu ve notebook JSON/boş çıktı kontrolü. Kesinti, yarım dosya, bozuk hash, eksik RNG, çift başlatma, disk dolması, bütçe, HPO kazananı yeniden kullanım ve ikinci başlatmada sıfır tekrar testleri. Küçük deterministik CPU fixture’da kesintili ve kesintisiz sıra/step/parametre eşitliği. Gerçek GPU dönüşü S3’te.

### S3 — Araştırmacı profiler’ı ve kapasite kararı

S1–S2 geçince araştırmacı aynı notebook’ta önce L4 ile başlayacak. 10 bağımsız pilotta iki adaptasyon ve uygulanabilir iki kaynak boyu. Isınmayı ayır. En uzun pilot hedefi ve train profiline göre en kötü uzunluğu taşıyan sentetik şekille microbatch 2 ve gerekirse 1 dene. Hiçbir pilot ağırlığını ana eğitime taşıma. Her yöntem için en az iki tam update, bir pilot epoch, validation loss, kısa ve geniş üretim, gerçek Drive save/reload ve bir resume update. FP32 referans ve destekleniyorsa BF16 autocast ile sonlu loss, gradient ve ağırlık kontrolü. T4’te BF16 varsayma. Tek eşleşmiş reçeteyi kilitle.

**Kabul ve kayıt.** Notebook profiler özetini ve `budget.json` değerlerini doğrula. GPU, CU/saat ve gözlenen bakiye farkı, yükleme, ileri/geri microbatch, accumulation dahil update, epoch, validation loss, beam/sampling ve token/sn, kısa/uzun üretim, peak allocated/reserved, disk/Drive boşluğu, checkpoint bayt, yazma/okuma, yeniden başlama ve enerji yerine geçen CU ayrı. CUDA senkronizasyonu ve gerçek işlenen örnek/token sayıları. Pilot epoch’u 216 makalelik süre sayma. İlk gerçek epoch’ta tahmini güncelle. Log, hash ve resume kanıtı olmadan uzun kuyruk açılmaz.

#### Zaman ve tüketim kuralı

T4 teknik pilotta Full FT / LoRA tepe 8,18 / 2,30 GB, checkpoint 2,97 / 1,00 GB, 10 adım paketi 41,22 / 28,22 sn. Bunlara debug ve I/O karışıyor. Uzun hedefli eğitim süreleri bilinmiyor. Yeni çalışmanın sayaçları ayrı, proje toplamında önceden harcanan bilinen CU da düşülür. 600 CU kişisel hesap bakiyesi. Proje hedefi 150–250, mutlak sınır 350. Öneri 250 içinde B için 35, değerlendirme için 15, yeniden çalışma için 10 CU koru. Böylece A eğitim ve üretimi için önceki tüketim öncesi en çok 190 CU. 250 üzeri otomatik geçiş yok. Kullanılmayan payı tüketme.

| Kapsam | Benzersiz Full / LoRA | Final + HPO − ortak | 5 epoch’ta update / microbatch 2 | FLAN üretimi¹ | Örnek saat / L4 CU² |
|---|---|---|---|---|---|
| A | 30 / 45 | 45 + 30 − 0 = 75 | 10.125 / 40.500 | 5.880 | 14,41 / 28,83 |
| B | 25 / 40 | 45 + 30 − 10 = 65 | 8.775 / 35.100 | 5.880 | 12,93 / 25,85 |
| C | 20 / 20 | 30 + 20 − 10 = 40 | 5.400 / 21.600 | 4.740 | 8,58 / 17,16 |

¹ Yaklaşık 24 validation, HPO için 30 veya 20 × 24, kazanan 10 checkpoint’te 9 ek kural × 24, OOF + G0 için 3.000 veya 2.100. C için 480 + 2.160 + 2.100. Qwen ve metrikler hariç.

² Yalnız hesap örneği. Her eğitimde 30 sn yükleme, 5 epoch, epoch başına 27 update × 3 sn + 10 sn validation loss + 10 sn kayıt, ortalama 2 sn/üretim varsayıldı. 216/8=27 update, microbatch 2’de 108 ileri/geri, microbatch 1’de 216. 15 epoch’ta eğitim update sayısı üç katına çıkar. Gerçekte her yöntem ve uzunluk için ayrı ölç. Süre = yükleme + epoch × (ceil(train/8) × tam update + validation loss + kayıt) + konfigürasyon başına üretim + Drive/resume + profiler + Qwen + skorlar. Ölçülen epoch’a bileşenlerini ikinci kez ekleme. CU = tüm bağlı oturum saatleri × ilgili gerçek tarife, boşta kalma dahil.

Beş epoch örneğini karar kuralıyla karıştırma. Aynı varsayımlarda **10 epoch ve %25 pay** ile A/B/C sırasıyla 31,17 / 27,56 / 17,74 saat, L4’te 62,33 / 55,11 / 35,47 CU tutar. Bunlar yalnız tablodaki FLAN yüküdür. Üretim ortalaması 2 yerine 6 sn olursa A ve B’de pay öncesi 6,53 saat daha gerekir. Gerçek profil bu varsayımların yerini alır.

- T4/L4/A100 40/80 için geçici saatlik 1,2/2/7/9. L4’te 10 saatlik örnek iş 20 CU. A100 iki kat hızla 5 saat ve 35/45 CU, aynı hızda 70/90 CU. CU başabaş hızlanması 3,5×/4,5×. T4 yarı hızda 20 saat ve 24 CU. A100 yalnız L4 zaman veya bellek sınırına takılırsa aynı kısa şekillerde ölçülür. Kaydedilen saat teslimi kurtarıyorsa daha yüksek CU gerekçelendirilebilir.
- **Kapsam seçimi testten önce.** İlk HPO’dan önce S3 hızlarıyla 5, 10 ve 15 epoch senaryolarını çıkar. 10 epoch ve %25 kesinti payıyla salı 12.00’ye kadar kullanılabilir A saatlerine (B’nin ayrılmış zamanını düş) ve CU sınırına sığan en geniş A→B→C kapsamını seç. 15 epoch riskini ve bir sonraki işin güvenli bitişini ayrıca göster. Önce zorunlu eğitim ve değerlendirmeyi koru, sonra Qwen ana çiftlerini artır. 40 da sığmazsa eksik yükü bildir. Her epoch kalan işi gerçek süreyle güncelle, gerektiğinde opsiyonel üretimi azalt. Başlanmış HPO seed’ini dönüştürme, eksik kolları tamamlandı sayma.


### S4 — Fold içinde HPO ve final eğitimler

S3 kapsamı ve kilitli split ile aynı runner, config ve Drive trial kayıtları. Split seed’i eğitimden bağımsız. Her fold’un bütün kollarında aynı örnek sırası için ayrı sampler RNG kullan. Her bağımsız trial orijinal FLAN-T5-base revision’ından başlar.

| Ayar | Öneri |
|---|---|
| Full FT LR | 3e-5, 1e-4, 3e-4. C’de son iki (D-019: en çok 405 update’te 1e-5 eksik uyum riski taşıyor) |
| LoRA LR | 1e-4, 3e-4, 1e-3. C’de son iki |
| Ortak | AdamW, decay 0,01 (bias/norm hariç), ilk planlı update’lerin %10’unda doğrusal warmup, ardından sabit LR, clip norm 1,0, smoothing 0, backbone dropout varsayılan |
| Batch | 2×4 veya 1×8, efektif 8. Maskesiz hedef tokenları üzerinden accumulation boyunca normalize et, son eksik grubu düşürme |
| LoRA | r=8, α=16, dropout 0,05, bias none, yalnız q/v. Encoder self, decoder self ve cross attention ayrı ayrı 12×2. 72 modül × 2 × 768 × 8 = 884.736 eğitilebilir, diğerleri donmuş. Full FT 247.577.856 kontrolü |
| Durdurma | En çok 15 epoch. Her epoch sonunda toplam maskesiz validation NLL / hedef token sayısı minimumu. min_delta 0, eşitlikte önceki, 3 ardışık iyileşmesiz epoch’ta dur |

1. A’da HPO seed 101. B/C’de baştan 23. Fold ve adaptasyon başına eşit LR sayısı. En iyi loss checkpoint’ini geri yükle. Loss ile epoch seçimi uzun üretimi her epoch tekrarlamayı önler. Üretim kalitesiyle ayrışmayı logla.
2. Her adayın en iyi validation-NLL checkpoint’inden greedy (beam 1, sampling kapalı) ve max_new_tokens=512 ile üretilen validation makro ROUGE-L F1’ini en çoklayan LR (D-019). Pilotta 150 tavanı kesilmeye yol açtığı için kısa tavan kullanılmaz. Eşitlikte ROUGE-1 F1, ardından düşük LR. Geniş decoding analizi ayrı, LR’yi yeniden açma. Eksik trial’ı sıfır puanlama.
3. Her yöntem 23, 42, 7 ile aynı fold train ve validation üzerinde kendi early stopping’iyle çalışır. Train+validation refit yok. A’da tümü yeni. B/C’de kazanan 23’ün veri, başlatma, precision, optimizer, schedule, epoch sınırı, durdurma, seed ve checkpoint hash’i birebir eşleşirse tek modele iki rol ver. LR seçimi 23’e bağlı olduğundan diğer iki seed’in ortalamasını da duyarlılık olarak göster. Ayrı eğitim gibi tekrar sayma.
4. G2-alt katılırsa G2’nin LR ve kurallarını alır, bağımsız başlar, kendi loss’u ile durur. Bu sabit reçete karşılaştırmasıdır. Fold’lar arasında LR/epoch aktarılmaz.

**Kabul.** Runner’ın salt okunur sayım denetimi ve test komutu. Fold başına her trial için LR, geçmiş, en iyi epoch, durma nedeni, checkpoint hash, seed ve seçim izi eksiksiz. 10 LR kararı ve 45 veya 30 final kimliği. Test erişimi seçimden önce engellenir.

### S5 — Decoding, OOF ve ölçüm

S4 her fold’da tamamlanınca aynı notebook ve değerlendirme kodu. İki HPO kazananının aynı validation PMID’lerindeki ortalama ROUGE-L F1’iyle fold’a ortak decoding seç. Bu eşleştirme G1/G2 farkına farklı decoding eklenmesini önler. G0 ve G2-alt aynı kuralı alır. Her aşamada eşitlikte ROUGE-1 F1, ardından daha kısa süre ve sabit config sırası. Teste geçmeden kilitle.

- A bloğu beam 4, max_length 50/100/150. B bloğu kazanan uzunlukta beam 2/4/6. C bloğu aynı uzunlukta beam 1, do_sample açık, temperature 0,3/0,7/1,0, top_p 1 ve top_k 0, sabit 31415 + PMID ile örnek başına yeniden başlatılan RNG. Tek sampling çekiminin oynaklığı için G2 kazananında önceden sabit ilk 8 validation PMID’i ve iki ek sampling seed’iyle (27182, 16180) tanısal tekrar yapılır; bu tekrar seçime girmez. A/B deterministik.
- D bloğu B’nin beam’iyle max_length 384 ve 640. Toplam 3+2+3+2=10 farklı ayar, HPO’daki bir tanesi hazır. Checkpoint, PMID, prompt, decoding ve seed aynıysa cache kullan. Ana ayar bu on aday içinde validation kazananı. Geniş tavan kazanmasa da skor ve kesilme farkını göster. FLAN max_length decoder başlangıcını içerir, encoder girişini içermez. Qwen max_new_tokens yalnız yeni kısmı sınırlar. İki parametreyi aynı çağrıda verme.
- Qwen için önce bağımsız 10 pilot × L0/L1 × 512/1024 yeni token = 40 çıktı. L0 sıralı R-main metinleriyle birebir. L1 aynı metinleri koruyarak prompt dahil 4096 girdi tokenına kadar genişler. Template, tokenizer, revision, NF4 compute dtype, beam 4, sampling kapalı, repetition_penalty 1,05, EOS ve etkili generation config kaydedilir. Girdi + çıktı mimari sınırı geçemez. Eski 150 koşulunu yalnız birebir eşleşmede eşleştir. Aksi durumda tarihsel 20/20 tavan gözlemidir. 512’de EOS’suz tavan varsa ve 1024 bunu azaltıp bütçeye sığıyorsa iki kola ortak 1024, aksi halde 512 ve açık risk raporu. Bu pilot teknik sınır seçimidir, ana test puanına bakılmaz.
- L4 eski 150 tavanında L0/L1 20,47/27,68 sn ile 300 çift yaklaşık 4 saat. Tokenla doğrusal ölçeklenirse 512/1024’te 13,7/27,4 saat, 40 pilot üretimi yaklaşık 1,37 saat. Bu stres hesabı erken EOS ve sabit maliyeti modellemez. T4 L1 OOM geçmişi var. Gerçek pilotta çift sürelerini ölç. Kalan saat ve CU’ya %25 payla sığan en geniş 300 → 50 → yalnız pilot. Önceden kilitli 50 PMID için her dış fold’dan 10, yıl ve gövde uzunluk dilimlerine orantılı, sabit seed ve sonuçtan bağımsız seçim. G0/G1/G2 ile yalnız aynı PMID’lerde karşılaştır. Pilot ve OOF havuzlarını karıştırma. Qwen farkı parametre sayısına indirgenemez.
- Ana tahminler her PMID × sistem × seed için bir kez. Deterministiklerde tek inference kimliği. Teste tekrar ayar seçme yok. Plan 004 ROUGE tokenizer/normalizasyon ve stemming ayarlarını sabitle, ROUGE-1/2/L P/R/F1 (Lsum ayrı), BERTScore P/R/F1 için İngilizce roberta-large, revision, katman, paket hash, IDF ve baseline rescaling kapalı. [BERTScore sınırı](https://github.com/Tiiiger/bert_score) için her iki metni kendi tokenizer’ıyla özel tokenlar dahil kesmeden say. 512’lik modelde tipik 510 içerik sınırını gerçekten doğrula. Aşanları ve kayıp token payını iki tarafta da bildir. Standart uygulamanın kırpılmış skorunu açık etiketle, sınır içindeki eşleştirilmiş alt kümeyi ve n’yi ayrıca göster. Tam uzunluk ROUGE korunur.
- Kelime/token uzunluğu, EOS/forced EOS, tavan, tekrarlı trigram, gerçek girdiye göre NEWSROOM coverage/density (prompt hariç), süre, trainable parametreler, peak VRAM ve CU. Kopyalama, ROUGE ve BERTScore kaynak sadakati göstermez. En fazla LongDocFACTScore düşünülebilir. Bu takvimde yeni yardımcı model önermiyorum.

**Kabul.** Aynı test komutu, split ile OOF anti-join ve duplicate sayısı sıfır, her fold’da tüm zorunlu decoding değerleri, geçerli seçim kaydı, BERTScore sınır sayımı ve hatalı üretim günlüğü. Ana FLAN üretimi G0 dahil 3.000 veya 2.100. Eksik çıktıyı sessizce düşürme.

### S6 — Analiz ve teslim

S5 sonrası `results/plan005/`, results registry, mevcut plan ve gerekli C/D/TD satırları. Her PMID’de üç seed’i ortala. Seed bazında OOF ortalama ve dağılım, beş fold ortalaması ve örnek SD, ayrıca makale ağırlıklı genel ortalama. Aynı aileleri birlikte ve eşleştirilmiş sistemleri aynı çekilişte örnekleyen 10.000 tekrarlı percentile bootstrap (%95, seed 20261212). Tekil aileleri de dahil et. Hem skor hem fark için PMID ağırlıklı tahmini her çekilişte yeniden hesapla. Üç seed 900 bağımsız gözlem oluşturmaz. Aralık mevcut split/eğitimlere koşulludur, tekrar eğitim veya örtüşen train kümelerinin tüm belirsizliğini kapsamaz.

- Önceden kilitli aile ve uzunluk çeşitliliği taşıyan 20 PMID’de yöntem/sonuç desteğini kaynak → seçilmiş girdi → çıktı zincirinde eşleştir. Birimleri çıktıyı görmeden referans ve gövdeden doğrula. Kaynakta destekli olanlardan seçilenler, seçilenlerden doğru aktarılanlar ve uçtan uca doğru oranı ayrı, boş payda N/A. Ana referanslara bu amaçla yalnız seçim kilidinden sonra bak. İlişki nedensellik değildir.
- Üretilen önemli iddiaları girdi ve tam metinde ayrı ayrı destekli, çelişkili, kanıtsız ve değerlendirilemez olarak incele. Sayı, grup, yön, zaman, negasyon, atıf ve belirsizliği kontrol et. Doğru/paraphrase/tek hata çiftlerinde metrik sıralaması ve eşitlikleri göster. Araştırmacı en az 20 gerçek başarısız özeti PMID ve kanıt yoluyla manuel inceler. İlk 20 yeterli hata vermiyorsa havuzu genişlet. Hedefli seçimden prevalans çıkarma, agent etiketini uzman görüşü sayma.
- **Kabul.** `uv run --group pilot python -m unittest discover -s tests`, saklanan çıktılardan metriklerin yeniden üretimi, manifest/hash ve Git ignore kontrolü. Rapor tablosunda kapsam, gerçek n, seçimler, sapmalar, ablation, hata örnekleri ve süreler eşleşmeli. Sonuç paketinde metin yerine izinli kimlikler, ölçümler ve referans hash’leri.

## Riskler ve açık kararlar

| İstanbul | Kritik sıra ve iş bölümü |
|---|---|
| 12 Aralık Cumartesi akşamı | Onay sonrası Codex config, temsil ve runner. Claude Code bağımsız split, D-016, hedef masking, resume ve kuyruk sayım testleri. Aynı dosyada eşzamanlı yazma yok. |
| 13 Pazar | Önce S1–S2 ve araştırmacıyla gerçek L4 profiler, resume ve kapasite seçimi. Pazar bitmeden denetimli ilk fold ve devam kuyruğu hedefle. Gecikme varsa kalan saati yeniden hesapla. Araştırmacı gerçek tarife, Drive kapasitesi ve gece dönüşünü kontrol eder. |
| 14 Pazartesi | Kuyruk ve akşam yeniden bağlanma. Codex sonuç toplama ve bütçe kontrolü. Claude Code ayrı yetkiyle B ve rapor malzemesi. B için en az bir bağımsız çalışma penceresi ayır. |
| 15 Salı | Öğlen A üretimleri için iç hedef. Metrikler, manuel başarısız örnekler, B kanıt kontrolü ve rapor. Akşam eksik zorunlu işi isteğe bağlı karşılaştırmadan önce tamamla. |
| 16 Çarşamba | Yeni deney açma. Sunum, tekrar üretim kontrolü, dosya ve teslim tamponu. |

**B izolasyonu.** Ayrı onaydan sonra güncel main’den ayrı dal ve worktree uygundur. Ignore edilen veriler kendiliğinden taşınmaz. Salt okunur manifest + PMID, orijinal abstract, yayın metadata’sı ve kaynak URL’si için doğrulanmış yerel kök kullan. Ayrı Drive çıktı dizini, ortak CU muhasebesi ve çakışmayan GPU zamanı. B’nin ≥200 kaynaklı 500–1.000 kelimelik PMID destekli sentezi için A tahminlerini bilimsel kanıt yapma. B içeriği ve hata gözlemleri A seçimlerini geri beslemez. Ortak registry/karar/lock dosyalarına tek sorumlu yazar. D-004 zorunlu model kullanımına dönüşürse gerekli A checkpoint teslimini ayrıca kararlaştır. Öğretim üyesi konu onayı açık.

**Araştırmacı için dört karar.** (1) S3’te A→B→C kuralı ve C istisnası, (2) 250 CU çalışma tavanı içinde 60 CU rezerv ve salı öğlen hedefi, (3) Qwen 300/50/pilot sırası, (4) B için ayrı çalışma yetkisi ve D-004 takibi. Başka rutin onay kapısı yok.

## Uygulama kanıtı

Hazırlık tabanı main `a5dad16`, Plan 004 kapanışı `9527838`. DR8 hash, pilot devir ve hedefli literatür kontrolü yapıldı. Codex taslağı ve literatür değişiklikleri `670000b` ile değiştirilmeden kaydedildi.

### S0–S2 · 13 Aralık 2026 (Claude Code)

**Bilimsel karar kaydı:** D-019. Pilot gözlemi C-006'da. TD-007 ve TD-008 güncellendi. Protokolde R1 → G2-alt eşlemesi yapıldı.

**Kod.**
- Tek config: `configs/plan005_task_a.json`.
- `src/task_a_data.py`: R-main v2, R-alt, hedefler, fold'lar, E0/E1, Qwen girdileri ve paket.
- `src/task_a_train.py`: eğitim, resume, HPO, decoding, OOF, G0, Qwen ve profiler.
- `src/task_a_eval.py`: OOF denetimi, ROUGE P/R/F, BERTScore kesilme sayımı, kümeli bootstrap ve başarısız özet sırası.
- `src/task_a_budget.py`: kapasite hesabı.
- `notebooks/005_task_a.ipynb` ve `tests/test_task_a.py`.
- Bağımlılık: `bert-score` tek `uv.lock` içine eklendi; mevcut paket sürümleri değişmedi. BERTScore modeli roberta-large `722cf37b…`, layer 17, IDF ve rescale kapalı.

**Veri ve temsil.**
- 300 ana + 10 pilot kaynak hash'i Plan 003/004 kayıtlarıyla doğrulandı; 7 rezerv kesişmiyor.
- Ana referanslar seçicide kullanılmadı.
- Paket iki bağımsız hazırlıkta birebir aynı hash'leri üretti: `plan005-colab-input.zip` `fbea8679…`, 4.569.716 bayt.
- R-main v2 ortalama token sayısı 512'de 509, 1024'te 1.022. R-alt'ın 300'ünün tamamı açık baştan kesim.
- Results payı %45,3. Ortalama sözlük girdisi 2,6. Ayrıntı `results/plan005/representation_summary.csv` içinde.
- Qwen L0 en çok 632, L1 en çok 4.096 token.
- 20 birimde eski R1 11, v2-512 14, v2-1024 16 (`results/plan005/pilot_units.csv`). Önceden yazılan 1024 kuralı bilimsel olarak sağlandı; kesin seçim S3 ölçümüne bağlı.

**Bölmeler.**
- Split `41f9d7ea…`. Beş fold'un her biri 216/24/60; 300 PMID tam bir kez test.
- Aile kesişimi sıfır. 293 grup, çok üyeli gruplar 7 ve 2. Yakın kopya kenarı yok (en yüksek başlık Jaccard 0,565).
- Fold yıl, uzunluk ve çalışma sınıfı dağılımları `results/plan005/splits_summary.csv` içinde.
- Train hedef üst sınırı 927–995 token. Train maksimumundan uzun 2 değerlendirme hedefi kırpılmadan tutulur. Ana hedef medyanı 418,5.

**Testler.**
- Komut: `UV_PROJECT_ENVIRONMENT=.venv-pilot uv run --locked --group pilot python -m unittest discover -s tests`. 138 test geçti (yeni 27).
- Kapsananlar:
  - Kırıntı, başlık ve kısaltma kuralları; 1024 ⊇ 512; R-alt kesimi; tek EOS ve etiket politikası.
  - Grup ayrıklığı ve belirlenim; yakın kopya gruplama.
  - Birikimli loss gradyanının tam batch token ortalamasına eşitliği.
  - Kesintili ve kesintisiz full FT ile LoRA'da aynı NLL geçmişi ve birebir aynı en iyi ağırlık.
  - Tamamlanan işin tekrar kurulmaması; yarım ve hash'i bozuk snapshot'ın yoksayılması; disk dolunca güvenli durma; farklı spec'in reddi.
  - Kesinti ücretlendirmesi, CU ve saat tavanı; çift başlatma kilidi; yarım satırdan sonra yalnız eksik PMID'lerin üretilmesi; sampling seed tekrarı ve stop alanları.
  - Küçük modelle uçtan uca fold (HPO → LR → 10 decoding adayı → 9 final → G0) ve ikinci başlatmada sıfır eğitim/üretim. B kapsamında seed-23 HPO kazananının yeniden kullanımı. Full FT final ağırlığının OOF sonrası silinmesi, adapter'ların korunması.
  - Kapasite aritmetiği; bootstrap belirlenimi; OOF tekrar/sızıntı denetimi; test skoru kilidi; notebook JSON ve parmak izi.
  - Notebook'un kapasite ve paylaşım hücreleri sahte run diziniyle yerelde çalıştırıldı.
- Bu testler bilimsel sonuç veya gerçek GPU başarısı değildir.

**S3 hazırlığı.**
- Notebook `MODE=profile,qwen_pilot` önerilir.
- Profiler şunları ölçer:
  - En uzun train hedefi (995) ile sentetik en kötü şekil; 512/1024 × full/LoRA × BF16/FP32; microbatch 2, gerekirse 1 ve gradient checkpointing.
  - Fold-1 train örnekleriyle gerçek update süresi ve pilotta validation NLL süresi.
  - EOS bastırılmış en kötü üretim süreleri: greedy 512, beam 4/6 × 150/640, sampling.
  - Gerçek Drive kayıt, read-back hash ve resume.
- Ağırlıklar atılır; seçim yapılmaz.
- Qwen pilotu 40 çıktı üretir. Ardından kapasite hücresi A/B/C × 5/10/15 epoch × 512/1024 × Qwen 300/50/0 tablosunu ve bir öneri çıkarır.
- Kesin reçete (precision, microbatch, girdi boyu, kapsam, Qwen tavanı ve kapsamı) profil Claude Code ile incelendikten sonra config'te `locked_recipe` olarak commit edilir. Kuyruk ancak o commit'le açılır.

**Henüz yapılmayanlar.** Gerçek GPU koşusu, run ID'li sonuç, `results/registry.csv` satırı, BERTScore hesaplaması ve ana eğitim yok. Sayısal maliyetler hâlâ senaryodur.

### S3 · 13 Aralık 2026 (Claude Code)

**Koşu.** Araştırmacı, L4 (22,5 GiB), commit `b68d83b`, `MODE=profile`. 22.16–22.24 UTC sürdü, 0,41 CU (2,73 CU/sa), çıkış 0. Ham çıktılar Git dışında `runs/plan005/` altında, özet `results/plan005/s3_profile_summary.csv` içinde.
- İlk oturum (`8d81eb5`) GPU işi başlamadan durdu. Sebep: Windows CRLF / Colab LF hash farkı, `b68d83b` ile düzeltildi. Bu oturum ledger'a girmedi; maliyetini araştırmacının ihtiyatlı 3 CU önceki-harcama tahmini kapsar.
- Girdi ve split hash'leri koşuda doğrulandı. Split `41f9d7ea…`; altı artifact hash'i yerel paketle aynı.

**Ölçümler.**
- En kötü şekil (girdi + 995 tokenlı hedef): 8 vakanın hepsi microbatch 2'de checkpointing olmadan sığdı.
  - En yüksek ayrılan bellek 1024 full BF16'da 13,6 GiB.
  - En kötü update süresi 512 full için BF16'da 1,40 sn, FP32'de 2,04 sn; 1024 full için 2,25 ve 3,09 sn.
- Fold-1 train örnekleriyle gerçek update süresi (4 update):

  | Girdi | Full | LoRA |
  |---|---|---|
  | 512 | 0,83 sn | 0,72 sn |
  | 1024 | 1,62 sn | 1,31 sn |

  - Bunlardan epoch süreleri (27 update + validation NLL): 512'de 23 / 20 sn, 1024'te 46 / 37 sn (full / LoRA).
  - Validation NLL belge başına 0,035 sn (512) ve 0,077 sn (1024).
- EOS bastırılmış en kötü üretim süresi (1024, belge başına):

  | Ayar | Süre |
  |---|---|
  | greedy 512 | 1,86 sn |
  | beam 4 / 6, len 150 | 0,81 / 0,90 sn |
  | beam 4 / 6, len 640 | 3,45 / 4,01 sn |
  | sampling len 150 (belge başına seed, batch 1) | 4,18 sn |

- Drive kayıtları:
  - Full FT durumu 2,97 GB, yazma + read-back ~34 sn.
  - En iyi full ağırlık 0,99 GB, ~13 sn.
  - LoRA durumu 10,8 MB, 0,2 sn.
- Kesintili resume iki yöntemde de doğrulandı: 1 resume, beklenen 4 update. GPU'da kesintisiz koşuyla bit eşitliği ölçülmedi; bu yalnız CPU testinde gösterildi.
- Profiler kusuru: gerçek-update satırlarının bellek tepesi aynı girdi boyunda full ve LoRA arasında sıfırlanmadı; değerler o boydaki iki yöntemin en büyüğüdür. Kod düzeltildi.

**Eksik.** Qwen pilotu koşmadı, çünkü ikinci oturum yalnız `profile` idi. Qwen süresi, EOS ve kesilme ölçümü yok; Qwen kapsamı açık.

**Kapasite (ölçülen L4 süreleri, en kötü üretim, Qwen hariç, 2,73 CU/sa).**

| Kapsam / girdi | 5 epoch | 10 epoch | 15 epoch |
|---|---|---|---|
| A / 1024 | 12,9 sa | 17,2 sa | 21,4 sa |
| B / 1024 | 12,2 sa | 15,8 sa | 19,5 sa |
| C / 1024 | 9,0 sa | 11,3 sa | 13,6 sa |
| A / 512 | 10,0 sa | 12,2 sa | 14,5 sa |

- %25 payla A/1024 en kötü durumda (15 epoch, erken durma yok) 26,8 sa ve 73 CU. Kalan tavan ~186 CU.
- Toplam update A'da 10.125 / 20.250 / 30.375 (5 / 10 / 15 epoch).

**Kilit (D-020).** BF16, microbatch 2, checkpointing kapalı, 1024, kapsam A. Qwen tavanı ve kapsamı pilottan sonra kilitlenecek. Eklenen teknik önlemler:
- Fold başına teknik sağlık kapısı.
- Canlı ikinci oturumun reddi. Bu önlem, S0–S2 kaydındaki "çift başlatma kilidi" ifadesinin gerçek kuyrukta karşılığı olmayan eksiğini kapatır; o test yalnız Plan 004 kilit fonksiyonunu sınıyordu.
- Yalnız aralıklı snapshot (TD-009).
- Qwen'siz kapasite satırlarının ayrı tutulması.
- Testler: 141 geçti (yeni 3: sağlık kapısı, canlı oturum reddi, ölçülmemiş Qwen).

## Kapanış

Uygulama sonrası gerçekleşen kapsamı, eksikleri, CU/saat ve artifact kimliklerini burada kaydet. Araştırmacı kabulüyle completed konumuna taşı, giriş bağlantılarını güncelle. Merge ayrı açık onay gerektirir.

