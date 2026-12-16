# Plan 005 — Task A Model Training, Hyperparameter Optimization and Experimental Evaluation

**Durum / tarih:** Deneyler tamamlandı, S6 insan kontrolü açık / 16 Aralık 2026, İstanbul. S0–S4 tamamlandı; S5 OOF değerlendirmesi, Qwen pilotu ve Qwen ana koşusu (300 çift, 1024) kayıtlı (C-007, C-008, D-021, D-022). S6 teslim hazırlığı (sıkıştırma, rapor tabloları/şekilleri, devir belgesi, teslim paketi, agent ön incelemesi) kayıtlı; araştırmacının manuel hata doğrulaması açık. Plan kapanmadı.

**Devir.** [Plan 007](007-final-integration-reporting.md) aktif. Deney kayıtları korunur. Plan 005 kapanışı ve main birleştirmesi yapılmadı.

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

### S4–S5 ana kuyruk ve Qwen pilotu · 13 Aralık 2026 (Claude Code)

**Koşu.** Araştırmacı, L4, commit `a70be52`, `MODE=queue,qwen_pilot`, `RUN_ID=plan005-main`. 01.03–15.40 UTC (14,6 sa), 39,97 CU (2,73 CU/sa, kurulum dahil), çıkış 0. Config hash `0d78cebf…` commit'teki dosyayla aynı. Split ve altı veri hash'i yerel paketle aynı. Ham teslim Git dışında `runs/plan005-main/plan005-share/`.

**Bütünlük (yerel denetim).**
- 75/75 eğitim tamam: 30 HPO (seed 101) ve 45 final (G1/G2/G2-alt × 23/42/7). Eksik, mükerrer veya başarısız iş yok. Ana kuyrukta resume yok (yalnız iki profil işinde).
- Her final işinin fold, kol, LR, seed, temsil (`rmain1024`/`ralt1024`), split ve FLAN revision alanları fold seçimiyle eşleşiyor. Eğitilebilir parametre full 247.577.856, LoRA 884.736.
- 264 tahmin dosyasının hepsinin COMPLETE işareti var; SHA, satır sayısı ve PMID tekilliği tutuyor. Test dosyaları yalnız final ve G0 işlerinde (50). Her test dosyası tam olarak kendi fold'unun 60 test PMID'ini, her validation dosyası 24 validation PMID'ini içeriyor.
- OOF: 300 PMID'in her biri her sistem-seed'de bir kez, yalnız kendi fold'unun testinden. Train/validation/test kesişimi yok; aile grupları bölünmemiş.
- Her fold'da son seçim dosyası ve sağlık kapısı ilk test tahmininden önce yazıldı (zaman damgasıyla doğrulandı). LR, early stopping ve decoding yalnız validation verisinden. Girdiler 1024 tokenı aşmıyor; hedefler kırpılmadı.
- Kuyruk NaN/Inf, OOM veya hash hatası olsaydı dururdu; durmadı. Beş sağlık kapısı geçti.

**Eğitim ve HPO** ([training_jobs.csv](../../../results/plan005/training_jobs.csv)).
- Seçilen LR: full 3e-5 (f1, f3, f5), 3e-4 (f2), 1e-4 (f4). LoRA 1e-3 (f1, f2, f5), 3e-4 (f3, f4). Full'da 3/5 alt uç, LoRA'da 3/5 üst uç. Kural gereği aralık geriye dönük değişmedi; sınırlılık olarak raporlanır.
- Aynı fold'da LR adaylarının en iyi validation NLL farkı çoğunlukla 0,01'in altında; greedy-512 ROUGE-L farkı 24 makalede 0,003–0,045. Seçim gürültülü.
- 15 epoch sınırı: finallerde G1 5/15, G2 1/15, G2-alt 1/15 iş son epoch'ta hâlâ iyileşiyordu. Full 3e-5 işlerinin bir kısmı az uyumlu kalmış olabilir.
- Validation NLL, eğitilmemiş FLAN'a göre ~0,2 nat/token düştü (örn. f1 2,213 → 2,011). Overfitting işareti: yüksek LR'de (full 3e-4) NLL 2.–3. epoch'tan sonra yükseliyor, patience durduruyor.
- Seed'ler arası en iyi NLL farkı fold başına 0,001–0,025.
- Süre ve bellek: final başına ortalama G1 9,7 dk, G2 7,2 dk, G2-alt 7,7 dk. Update G1 1,60 sn, LoRA 1,30 sn. Tepe bellek G1 15,7 GB, LoRA 11,7 GB.

**Decoding (yalnız validation,** [decoding_validation.csv](../../../results/plan005/decoding_validation.csv)).
- Beş fold'un hepsinde seçilen ayar `D-beam2-len384` (A kazananı 150, B kazananı beam 2).
- max_length 50/100/150 ve beam 2/4/6 koşullarında çıktıların %100'ü tavanda kesildi.
- Sampling gerçekten açık: her belgeye ayrı seed (24/24), temperature 0,3/0,7/1,0. Yüksek sıcaklık tekrarı azaltıp ROUGE'u düşürüyor.
- Geniş tavanlarda tekrar artıyor: tekrarlı trigram oranı 384'te %42–46, 640'ta %55–62. 640'ta da EOS yalnız %22–41.

**Test OOF (300 PMID, seed ortalaması;** [oof_system_summary.csv](../../../results/plan005/oof_system_summary.csv), [oof_paired_bootstrap.csv](../../../results/plan005/oof_paired_bootstrap.csv)).

| Sistem | R-1 F1 | R-2 F1 | R-L F1 | R-Lsum F1 | BERTScore F1 | Kelime | Tavan | Tekrarlı trigram |
|---|---|---|---|---|---|---|---|---|
| E0 Lead-3 | 0,217 | 0,061 | 0,130 | 0,195 | 0,812 | 76 | – | 0,01 |
| E1 TextRank | 0,371 | 0,125 | 0,192 | 0,328 | 0,841 | 120 | – | 0,04 |
| G0 adaptasyonsuz | 0,116 | 0,053 | 0,084 | 0,107 | 0,833 | 19 | %0,3 | 0,01 |
| G1 Full FT | 0,384 | 0,129 | 0,220 | 0,349 | 0,839 | 203 | %82 | 0,38 |
| G2 LoRA | 0,347 | 0,112 | 0,209 | 0,310 | 0,830 | 201 | %89 | 0,49 |
| G2-alt LoRA, truncation | 0,343 | 0,103 | 0,201 | 0,307 | 0,829 | 207 | %86 | 0,47 |

Referans ortalaması 247 kelime, medyan 418,5 FLAN tokenı; referansların %64'ü 383 yeni token tavanından uzun.

Eşleştirilmiş aile kümeli bootstrap (10.000, %95), ROUGE-L F1 farkı:

| Karşılaştırma | Fark [GA] | Kazanılan PMID | Prefix eşleştirmeli fark |
|---|---|---|---|
| G1 − G0 | +0,136 [0,130, 0,141] | 297/300 | −0,010 [−0,013, −0,006] |
| G2 − G0 | +0,125 [0,119, 0,131] | – | −0,009 [−0,012, −0,005] |
| G2 − G1 (birincil) | −0,011 [−0,014, −0,007] | 95/300 | −0,009 [−0,013, −0,006] |
| G2 − G2-alt | +0,008 [0,002, 0,014] | 155/300 | +0,008 [0,003, 0,014] |
| G1 − E1 | +0,028 [0,022, 0,033] | 224/300 | +0,011 [0,005, 0,016] |
| G2 − E1 | +0,017 [0,012, 0,023] | 199/300 | +0,007 [0,002, 0,012] |

- G2 − G1 seed×fold hücrelerinin 13/15'inde negatif. G2 − G2-alt 15 hücrenin 13'ünde pozitif, birinde sıfır, birinde negatif. Fold SD'leri 0,007–0,009, seed aralığı ±0,003.
- R-1 ve R-Lsum'da G2, E1'in altında (−0,024 ve −0,017); G1 üstünde. G2 − G2-alt farkı R-2'de anlamlı, R-1 ve R-Lsum'da aralık sıfırı içeriyor.
- Etiketsiz ROUGE-L farkları etiketli ile aynı yönde ve büyüklükte (örn. G2 − G1 −0,010).
- Uzunluk: G0'a karşı kazanç uzunluk ve recall kaynaklı (G0 P 0,59 / R 0,05 / 19 kelime; G1 P 0,25 / R 0,21). Prefix eşleştirmede G1 − G0 ve G2 − G0 negatife dönüyor: ilk 19 kelimede adaptasyonsuz model daha iyi. G2 − G1, G2 − G2-alt ve G1/G2 − E1 farkları uzunluk eşleştirmesinden sonra aynı yönde kalıyor. Makale içi ROUGE-L farkı ile kelime farkı arasındaki Spearman 0,11–0,14.
- BERTScore F1 (roberta-large, katman 17, IDF ve rescale kapalı): G1 − G0 +0,007 [0,004, 0,009], G2 − G0 −0,002 [−0,005, 0,000], G2 − G1 −0,009 [−0,011, −0,008], G2 − G2-alt +0,001 [−0,002, 0,003], G1 − E1 −0,001 [−0,004, 0,001], G2 − E1 −0,011. 37/300 referans 510 içerik tokenını aşıyor ve kırpılıyor; çıktı tarafında en çok 20 token kayıp. Kırpılmış skorlar standart uygulamadır, etiketlidir (`bs_truncated`).

**Kanıt zinciri (otomatik sayı işareti, seed 23).** 300 referanstaki 1.989 sayısal ifadenin 1.852'si tam metinde var. Bunların 822'si R-main 1024 girdisinde, 346'sı R-alt girdisinde. Doğru aktarılan: G1 341, G2 251, G2-alt 119, G0 37, E1 199. Kaynakta olmayan sayı üreten çıktı: G1 8, G2 10, G2-alt 4. Bu sayaç bir işarettir; bağlam, birim ve yön doğruluğunu ölçmez.

**Qwen pilotu (10 bağımsız pilot,** [qwen_pilot.csv](../../../results/plan005/qwen_pilot.csv)).

| Kol / tavan | EOS | EOS'suz tavan | Ort. token | sn/makale | Tepe GB | R-L F1 |
|---|---|---|---|---|---|---|
| L0 / 512 | 9 | 1 | 396 | 54,3 | 6,1 | 0,202 |
| L0 / 1024 | 10 | 0 | 408 | 56,5 | 6,1 | 0,201 |
| L1 / 512 | 6 | 4 | 441 | 72,1 | 8,9 | 0,259 |
| L1 / 1024 | 10 | 0 | 463 | 77,4 | 8,9 | 0,260 |
| L0 / 150 (Plan 004, tarihsel) | 0 | 10 | 150 | 21,4 | 6,2 | 0,151 |
| L1 / 150 (Plan 004, tarihsel) | 0 | 10 | 150 | 27,7 | 8,8 | 0,180 |

- Kural (config `qwen.selection_rule`): 512'de EOS'suz tavan var, 1024 bunu sıfırlıyor → iki kola ortak 1024.
- Kapsam: 300 çift ölçülen sürelerle 11,2 sa, %25 payla 14,0 sa ve ~38 CU. Salı 12.00'ye ve CU tavanına sığdığı için `all_300` (D-021).
- Plan 004'teki 150 tavanı 20/20 kesiliyordu; 1024'te 0/20. Plan 004 L0 girdisi eski R1 pasajlarıydı, eşleşme birebir değil.
- Referans sayılarının L0 girdisinde 21/72'si, L1'de 55/72'si var; çıktıya geçen 19 ve 32. Pilot ROUGE seçimde kullanılmadı.

**Maliyet.** Ledger toplamı 40,38 CU (profil 0,41 + bu oturum 39,97), önceki 3 CU tahminiyle ~43,4 / 190.
- Eğitim duvar saati 10,07 sa (S3'ün 10 epoch tahmini 9,7 sa; ortalama 12 epoch koştu). FLAN üretimi 3,70 sa (S3 en kötü tahmini 7,0 sa). FLAN kuyruğu 13,9 sa; S3 tahmini 17,2 sa (10 epoch) ve 21,4 sa (15 epoch).
- Qwen pilotu 0,72 sa üretim, indirme ve yüklemeyle ~45 dk.
- Full FT en iyi ağırlıkları OOF sonrası silindi (config `retain_full_ft_weights_after_oof=false`). Drive'da LoRA ağırlıkları kaldı, Çöp Kutusu'nda ~30 GB+ full FT dosyası bekliyor (TD-009).

**Değerlendirme kodu.** `src/task_a_eval.py`: önbellekli BERTScore, kaynak→girdi→çıktı sayı zinciri, tekrar ve prefix eşleştirme tanıları (post-hoc, sistem değil), validation decoding tablosu, eğitim tablosu, G2 seed 23 OOF manifesti ve tabakalı hata inceleme örneklemi. Metin içeren inceleme paketi Git dışında `runs/plan005-main/eval/failure_review.html`. Testler: 145 geçti.
- Yeniden üretim (CPU, BERTScore önbelleği `runs/plan005-main/eval/bertscore.jsonl`; yoksa `--bertscore-path` ile ~30 dk): `uv run --group pilot python -m src.task_a_eval --data-dir data/processed/plan005 --durable-dir runs/plan005-main/plan005-share --output runs/plan005-main/eval --results results/plan005 --clean-dir data/processed/plan004 --plan004-predictions runs/plan004/pilot-delivery/predictions.jsonl`

### S5 Qwen ana koşusu ve nihai karşılaştırma · 14 Aralık 2026 (Claude Code)

**Koşu.** Araştırmacı, L4, commit `e1ed5b4`, `MODE=qwen_main`, `RUN_ID=plan005-main`. 13 Aralık 21.30 – 14 Aralık 08.45 UTC (11,24 sa), 30,72 CU, çıkış 0. Config hash `33b74e63…` commit'teki dosyayla aynı; split ve altı veri hash'i yerel paketle aynı. Ham teslim Git dışında `runs/plan005-main/plan005-share-qwen/`; önceki `plan005-share/` karşılaştırma için korunuyor.

**Bütünlük.**
- Önceki 675 dosya (75 eğitim, FLAN ve G0 tahminleri, decoding, Qwen pilotu, loglar) bayt bayt aynı. Değişen yalnız `budget.json` ve `run.json` (yeni oturum eklendi) ile `profile/capacity.json`. Sonuncusu 6. hücrenin kalan süreyle yeniden çalıştırılmasıdır; planlama dosyasıdır, sonuçlara girmez. S3 anındaki hali eski klasörde.
- L0 ve L1: her kolda 300 tekil PMID, fold test kümeleriyle birebir; işaret SHA ve satır sayısı tutuyor. Boş, mükerrer, bozuk veya yarım satır yok. Girdi token sayıları paketle, decoding ayarı (beam 4, rp 1,05, sampling yok, 1024) config ile aynı.
- Tarayıcı bağlantısının kopması koşuyu etkilemedi: tek süreç, ledger'da kesinti veya gözlenmeyen süre kaydı yok. Makale bazlı üretim sürelerinin toplamı 11,228 sa, oturum duvar saati 11,239 sa.
- Yeniden değerlendirmede önceki 3.600 FLAN/çıkarımsal skor satırı, 6 sistem satırı, 111 bootstrap satırı, `failure_review.csv/.html` ve G2 seed 23 manifesti değişmedi.

**Girdi denetimi.** L0, R-main 512 satırlarının birebir aynısı (300/300). R-main 512 pasajları, FLAN finallerinin gördüğü R-main 1024 pasajlarının alt kümesi (300/300); L0, FLAN girdisindeki pasajların ortalama %50'sini içeriyor (12,7'ye karşı 25,1). L1 L0 pasajlarının hepsini koruyor (300/300) ve kaynak sırasıyla ortalama 98 pasaja, 4.087 tokena genişliyor.

**Nihai OOF tablosu** (300 PMID; FLAN üç seed ortalaması, Qwen tek deterministik üretim; [oof_system_summary.csv](../../../results/plan005/oof_system_summary.csv), fold bazında [oof_fold_means.csv](../../../results/plan005/oof_fold_means.csv)).

| Sistem | R-1 | R-2 | R-L | R-Lsum | BERTScore F1 | Kelime | EOS'suz tavan | Tekrarlı trigram |
|---|---|---|---|---|---|---|---|---|
| E0 Lead-3 | 0,217 | 0,061 | 0,130 | 0,195 | 0,812 | 76 | – | 0,01 |
| E1 TextRank | 0,371 | 0,125 | 0,192 | 0,328 | 0,841 | 120 | – | 0,04 |
| G0 FLAN zero-shot | 0,116 | 0,053 | 0,084 | 0,107 | 0,833 | 19 | %0,3 | 0,01 |
| G1 Full FT | 0,384 | 0,129 | 0,220 | 0,349 | 0,839 | 203 | %82 | 0,38 |
| G2 LoRA | 0,347 | 0,112 | 0,209 | 0,310 | 0,830 | 201 | %89 | 0,49 |
| G2-alt LoRA, truncation | 0,343 | 0,103 | 0,201 | 0,307 | 0,829 | 207 | %86 | 0,47 |
| Qwen L0 (512 R-main) | 0,454 | 0,163 | 0,223 | 0,420 | 0,852 | 240 | %0 | 0,04 |
| Qwen L1 (4096 bağlam) | 0,500 | 0,209 | 0,263 | 0,463 | 0,863 | 302 | %3 | 0,05 |

ROUGE-L P/R: L0 0,230/0,227, L1 0,249/0,298, G1 0,247/0,207. Fold SD (R-L) 0,006–0,011; Qwen'in üstünlüğü beş fold'un hepsinde aynı yönde.

**Eşleştirilmiş karşılaştırmalar** (aile kümeli bootstrap, 10.000, %95; Qwen her PMID'de FLAN seed ortalamasıyla eşleşir; prefix tanısında tek üretim her FLAN seed'iyle ayrı eşleşir; [oof_paired_bootstrap.csv](../../../results/plan005/oof_paired_bootstrap.csv)).

| Fark | R-L ort. [GA] | Medyan | K/B/K | R-1 | BERTScore | Prefix R-L |
|---|---|---|---|---|---|---|
| L1 − L0 | +0,040 [0,035, 0,045] | +0,036 | 242/0/58 | +0,046 | +0,011 | +0,032 |
| L0 − G0 | +0,139 [0,133, 0,145] | +0,135 | 299/0/1 | +0,338 | +0,020 | −0,011 |
| L0 − G1 | +0,003 [−0,001, 0,008] | +0,001 | 152/0/148 | +0,070 | +0,013 | −0,004 (GA sıfırı içeriyor) |
| L0 − G2 | +0,014 [0,009, 0,018] | +0,012 | 195/0/105 | +0,107 | +0,022 | +0,006 |
| L1 − G1 | +0,044 [0,037, 0,050] | +0,038 | 249/0/51 | +0,116 | +0,024 | +0,026 |
| L1 − G2 | +0,054 [0,048, 0,060] | +0,050 | 266/0/34 | +0,153 | +0,033 | +0,036 |
| L1 − E1 | +0,071 [0,065, 0,078] | +0,071 | 272/0/28 | +0,129 | +0,022 | +0,020 |

- Etiketsiz ROUGE-L farkları etiketli ile aynı (örn. L1 − L0 +0,040, L0 − G1 +0,004). Qwen çıktılarının bir kısmı `**Abstract**` başlığı veya bölüm etiketiyle başlıyor; L0 çıktılarının 34'ü girdideki `[[n]]` atıf işaretlerini kopyalıyor, L1'de yok.
- Prefix tanısı G0'a karşı yalnız G0'ın ~19 kelimelik açılışını karşılaştırır: zero-shot Qwen L0 da orada geride (−0,011), G1 − G0 (−0,010) ile aynı. Bu tanı fine-tuning kazancının uzunluktan ibaret olduğunu göstermez; C-007'deki ilgili ifade düzeltildi.
- L1 − L0 tek etmenli karşılaştırmaya en yakın olanıdır (aynı model, decoding ve tavan; girdi genişliyor, L0 pasajları korunuyor). Çıktı da 62 kelime uzuyor; uzunluk eşleştirmesinden sonra fark +0,032 kalıyor. L0 − G1 ve L1 − G1/G2 ise model kapasitesi (7B/248M), eğitim (talimatlı zero-shot / 216 makalede denetimli), çıktı bütçesi (1024 / 383) ve kaynak kapsamını (512 / 1024 / 4096 token) birlikte değiştirir; tek bir etmene bağlanamaz.

**Durma, tekrar, kopyalama.** L0 300/300 EOS ile bitti (medyan 383, en çok 594 token). L1 291/300 EOS; 9 çıktı EOS'suz 1024'te kesildi (pilotta 0/10). Bu 9 çıktının hepsi girdiden neredeyse kelimesi kelimesine kopya (girdi kapsamı 0,95–1,00, density 4,6–46). Tekrarlı trigram Qwen'de 0,04–0,05, fine-tuned FLAN'da 0,38–0,49. Ortalama density L0 19,5, L1 8,9, G1 12,0 (kendi girdilerine göre).

**BERTScore kırpması.** 510 içerik tokenını aşan aday veya referans: L1 makalelerinin %42'si (makale başına ortalama 50 aday tokenı kayıp), diğer sistemlerde %12–13 (çoğu referans tarafı). Duyarlılık (yalnız iki tarafı da kırpılmamış makaleler, seçilmiş ve daha kısa alt küme): L1 − L0 +0,017 [0,014, 0,019] (n=174), L1 − G1 +0,030 (n=175), L0 − G1 +0,013 (n=262). Kırpma L1 farkını büyütmüyor.

**Sayı zinciri (otomatik işaret).** Makale başına referans sayısı 6,6; tam metinde 6,2. Girdide: L0 1,7, R-main 1024 2,7, L1 3,9. Çıktıya geçen: L0 1,6, G1 1,2, G2 0,9, L1 2,5. Kaynakta bulunmayan sayı içeren çıktı: L0 11 (%3,7), L1 18 (%6,0), FLAN %1–2. Bu vakaların bir kısmı biçim farkı veya birleşik dizge (örn. "300,000", "1.2.3.6"); L1'deki AUC/GA değerleri tablolarda olabilir ya da uydurulmuş olabilir. Kaynakta aynı sayının bulunması bağlam, birim ve yön doğruluğunu göstermez; karar manuel incelemeye aittir.

**Tamamlayıcı hata örneklemi** ([failure_review_qwen.csv](../../../results/plan005/failure_review_qwen.csv), metinler Git dışında `runs/plan005-main/eval/failure_review_qwen.html`). L1 5, L0 5, G1 2 birincil ve 12 yedek; birincil 22 PMID dışlandı, seed 20261214 (D-022). Tabakalar: kaynakta olmayan sayı, tekrar/tavan, sistem içi en yüksek ROUGE-L çeyreği, en düşük çeyrek ve diğer. G1'den yalnız yüksek ROUGE tabakası alınır. Etiket sütunları boş.

**Maliyet (ölçülen, L4).**

| Kalem | Süre | CU | Not |
|---|---|---|---|
| Qwen L0 üretimi | 4,38 sa (52,5 sn/makale) | – | Tepe 6,1 GB; pilot tahmini 56,5 sn |
| Qwen L1 üretimi | 6,85 sa (82,2 sn/makale) | – | Tepe 8,9 GB; pilot tahmini 77,4 sn |
| Qwen ana oturumu | 11,25 sa | 30,72 | D-021 tahmini 11,2 sa ham, ~31 CU |
| FLAN G1 (HPO + final eğitim + test üretimi) | 1,94 + 2,43 + 0,38 sa | – | Üretim 1,5 sn/çıktı |
| FLAN G2 (HPO + final + test) | 2,00 + 1,79 + 0,47 sa | – | Üretim 1,9 sn/çıktı |
| FLAN G2-alt (final + test; LR G2 HPO'sundan) | 1,92 + 0,47 sa | – | |
| Validation üretimi (HPO ve decoding) | 2,06 sa | – | |
| Plan 005 ledger toplamı | 26,04 sa | 71,10 | Profil 0,41 + kuyruk 39,97 + Qwen 30,72; önceki ~3 CU ile ~74,1 / 190 |

Kalite/maliyet: Qwen L1 eğitim gerektirmiyor ama çıktı başına ~54 kat yavaş (82 / 1,5 sn). G1'in tüm eğitim ve üretimi ~4,8 sa; L1'in tek kolu 6,9 sa. Karşılaştırma bu donanım ve bu ayarlara özgüdür.

- Yeniden üretim (BERTScore önbellekli): yukarıdaki komutta `--durable-dir runs/plan005-main/plan005-share-qwen`. Testler: 146 geçti.

### S6 teslim hazırlığı · 16 Aralık 2026 (Claude Code)

Bağımsız denetimdeki eksikler giderildi. Yeni GPU koşusu, eğitim, HPO, inference veya decoding yapılmadı. Kilitli `scores.jsonl` (sha `bf355bcf…`) ve `results/plan005/*.csv` dosyaları her komutta hash ile korundu. Orijinal ROUGE, BERTScore, bootstrap ve seçimler değişmedi.

- **Sıkıştırma (R18).** `src/task_a_posthoc.py` → `results/plan005/oof_compression.csv` (4.200 satır) ve `report_tables/compression_by_{system,fold,seed}.csv`.
  - Paydalar: hedeflerden ayrılmış temiz tam metin, prompt/system talimatı hariç bilimsel model girdisi, referans.
  - Fragment coverage/density tam metne göre (Grusky greedy tanımı; suffix automaton ile, `overlap()` ile birebir).
  - Kilitli `ratio_to_source`, `coverage` ve `density` sütunları modelin kendi girdisine göre: E0/E1'de payda sistemin kendi çıktısı, G2-alt'ta prompt dahil, Qwen'de system talimatı dahil. Bu sütunlar korunuyor, E0/E1 için bilimsel sonuç değil.
  - Çıktı/tam metin oranı: E0 .013, E1 .020, G0 .003, G1 .034, G2 .034, G2-alt .035, L0 .041, L1 .051.
- **Rapor tabloları ve şekiller.** `src/task_a_report.py` → `results/plan005/report_tables/` T01–T19 ve `figures/fig1–fig6` (SVG + 300 dpi PNG). Devir belgesi: `report_tables/task_a_report_handoff.md` (bulgular, sınırlılıklar, araç beyanı taslağı, tıbbi uyarı). Sayı zincirinde E0/E1'in girdisi tam metin olarak düzeltildi.
- **Hata incelemesi.** `src/task_a_review.py`; araştırmacı ekranı Git dışında `runs/plan005-main/eval/review/task_a_failure_review.html`.
  - Örneklemler değişmedi (22 + 12 birincil, yedekler; fingerprint `ffa32d04…`).
  - 34 birincil örnek için agent ön incelemesi yapıldı (`runs/plan005-main/eval/review/agent_draft.json`; alıntısız etiketler `results/plan005/review/agent_draft_labels.csv`). Agent önerisi 29 başarısız, 3 kararsız, 2 değil; **araştırmacı doğrulaması yok, sonuç değildir.**
  - Ekranın export/import akışı Edge headless'ta uçtan uca doğrulandı: 72 kayıt, agent alanı sızıntısı yok, yabancı fingerprint reddediliyor.
- **Başarısızlık kriterleri** (`p005-failure-criteria-v1`, sha `795bddaf…`, insan değerlendirmesinden önce sabitlendi; tam metin `src/task_a_review.py` `CRITERIA`):
  - Araştırmacının tam metne dönerek doğruladığı en az bir critical veya major hata varsa özet başarısızdır. Minor hata tek başına yetmez.
  - Yazar abstract'ında olmayan ama tam metinde desteklenen bilgi hata sayılmaz.
  - Tavana ulaşmak tek başına başarısızlık değildir; gerçek kesilme, ağır tekrar veya bilimsel içerik kaybı gerekir.
  - Kopyalama, yanlış veya abstract dışı ifade taşımadıkça hata değildir.
  - Bir özet, kaç hatası olursa olsun bir kez sayılır.
  - Önce birincil örnekler incelenir; yedekler sabit sırayla, 20 farklı başarısız özet doğrulanana kadar açılır.
  - 1–3 puanlar (faithfulness, key findings coverage, readability) yalnız insan tarafından doldurulur.
  - Tablolar `python -m src.task_a_review summarize` ile üretilir.
- **Teslim paketi.** `src/task_a_package.py` → Git dışında `runs/plan005-main/delivery/task_a_package(.zip)`.
  - İçerik: sorgular, sayımlar ve tarihler; kimlik/lisans/atıf manifesti; yalnız CC BY/CC0 temiz veri (e-postalar temizlendi); config ve fold manifesti; 14 OOF tahmin dosyası; örnek çıktılar; sonuç tabloları; commit'teki kod; çalıştırma talimatı; MANIFEST ve SHA256SUMS.
  - Ham XML, ağırlıklar, cache, credential, iletişim adresi ve Plan 006 dahil değil. Hassas içerik taraması zorunlu.
- **Testler.** `uv run --group pilot python -m unittest discover -s tests`: 164 geçti (146 + 18 yeni).
- **Açık.** Araştırmacının ≥20 başarısız özeti doğrulaması ve 1–3 puanları. Ders sorumlusunun konu onayı (D-011) ve D-004 bu dalda değiştirilmedi; onay kanıtı oluşturulmadı. Nihai ortak rapor ve sunum. Plan 005 kapanışı ve merge.

### Pending Shared Registry Updates

16 Aralık 2026 · [Plan 007 eşleştirmesi](007-final-integration-reporting.md) ile ortak kayıtlara aktarıldı. Alttaki kimlikler tarihsel olarak korunur. Araştırmacı doğrulaması açık.

| Geçici ID | Hedef | İçerik |
|---|---|---|
| P005-C01 | CLAIMS (C-007/C-008 ek) | Tam metne göre sıkıştırma oranları ve tam metne göre extractiveness. Kilitli `ratio_to_source/coverage/density` E0/E1 için kendine referanslı; bilimsel sonuç olarak kullanılmaz. Sayı zincirinde E0/E1 girdisi tam metin. Değerler: `report_tables/compression_by_system.csv`, T17. |
| P005-C02 | CLAIMS | Hata analizi bulguları yalnız araştırmacı doğrulamasından sonra ("agent-assisted, researcher-verified"). Agent ön inceleme sayıları iddia değildir. |
| P005-D01 | DECISIONS | Başarısızlık kriterleri `p005-failure-criteria-v1`; agent taslağı ile araştırmacı alanlarının ayrılığı; yedeklerin sabit sırayla kullanımı; 1–3 puanların yalnız insan tarafından verilmesi. |
| P005-TD01 | TECH_DEBT | `task_a_eval.model_input()`: extractive kollarda sistemin kendi çıktısını, G2-alt'ta prompt'u, Qwen'de system talimatını girdi sayıyor. Post-hoc düzeltme `task_a_posthoc` içinde; kilitli sütunlar korunuyor. |
| P005-TD02 | TECH_DEBT | Sayı desteği regex'i, temiz metinde harfe bitişik sayıları (ör. "a17.7%") kaçırıyor ve yanlış "kaynakta yok" işareti üretiyor. Kaynakta bir boşluk eksikliği de var. |
| P005-TD03 | TECH_DEBT | Agent ön incelemesinde görülen kaynak metin hatası (ör. "28 (66%)"): model kaynağı doğru kopyalıyor; hata analizinde model hatası sayılmamalı. |
| P005-R01 | results/registry.csv | Yeni artifact'ler: `oof_compression.csv`, `report_tables/` (T01–T19, compression_*, figures, handoff), `review/agent_draft_labels.csv`; Git dışında teslim paketi ve inceleme ekranı. |
| — | D-011, D-004 | Değiştirilmedi. Konu onayı kanıtı yok; Plan 006'daki D-004 yanıtı entegrasyonda uzlaştırılacak. |

## Kapanış

Uygulama sonrası gerçekleşen kapsamı, eksikleri, CU/saat ve artifact kimliklerini burada kaydet. Araştırmacı kabulüyle completed konumuna taşı, giriş bağlantılarını güncelle. Merge ayrı açık onay gerektirir.

