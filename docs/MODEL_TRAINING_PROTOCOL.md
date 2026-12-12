# Model Training Protocol — NLP with Deep Learning

**Sürüm:** 0.2 · 7 Aralık 2026 · **DURUM: Taslak / deney öncesi**

**Güncelleme:** 8 Aralık 2026 · DECISIONS D-005/D-006; ana deney kapsamı ve korpus hedefi. D-008/D-009; tarih/lisans çerçevesi ve değerlendirme öncelikleri.

**Repo hedefi:** `docs/MODEL_TRAINING_PROTOCOL.md`

**Kapsam:** Görev A'nın pilotu, fine-tuning, LoRA, baseline ve büyük model inference koşularının uygulanması; Colab'da güvenli yürütme, kesintiden devam ve sonuç teslimi.

Bu belge agent'a *eğitimi nasıl yürüteceğini* söyler. Bilimsel kapsam için Ultimate Project Guide v1.1 ve güncel ders yönergesi; veri için DATA.md; veri bölme, metrik ve seçim kuralları için EVALUATION_PROTOCOL.md; onaylı kararlar için DECISIONS.md kullanılır. Genel AGENT_WORKFLOW çalışma disiplinini tanımlar. Bu belge bunların yerine geçmez. Repo kurulduğunda dosyaların gerçek yolları AGENTS.md'de kaydedilir. Buradaki öneriler bir deneyin çalıştırıldığı veya bir modelin başarı kazandığı anlamına gelmez.

## 1. Hedef ve kapsam sınırı

- Araştırmacı Görev A/B için Parkinson hastalığını seçti (D-011). Ders sorumlusu konu onayı takiptedir; D-006, Plan 003 S6 kabulüyle 300 ana + 10 bağımsız pilot + 7 kabul edilmiş rezerv olarak kapandı. Plan 002 tamamlandı; S0–S2 kabul edildi, geniş S3/S4 bilimsel incelemeleri gerçekleştirilmeden ilgili gelecek planların hazırlığına devredildi (D-014). Plan 003 S6 dahil tamamlandı ve araştırmacı tarafından kabul edildi; kaynak korpus hazır, model girdileri hazır değil. Araştırma türü etiketleri ve temsil hazırlıkları sonraki plana devredildi; yeni plan başlamadı. Korpus/parser/temsil/runtime işleri ayrıca onay gerektirir. Arşiv kopyası veya açık erişim, model eğitiminde yeniden kullanım izni değildir.
- Genel ve biyomedikal temsil karşılaştırması ileride incelenebilecek araştırma sorusudur: aynı gövde, aynı üretici-token bütçesi, aynı abstract üreticisi, split/training/decoding/metric koşulları; selector eğitimi ve maliyeti ayrıca izlenir. Test/validation referansından selector etiketi türetilmez; etiket yalnız ilgili train'de, ayar seçimi yalnız validation'dadır. Domain modelinin ilan edilen bağlamı, o uzunlukta başarılı özetleme/FT veya Colab fizibilitesi kanıtı değildir. Bu madde yeni koşu veya model seçimi değildir.
- Tek hastalık; 200 uygun PMC gövdesi–yazar abstract'ı çifti zorunlu alt sınırdır, kesin N değildir. D-006 artık kapalıdır: 300 ana, bağımsız 10 pilot ve 7 kabul edilmiş rezerv. Sayı için düşük kaliteli veya konu dışı makale eklenmez. Kaynak kabulü model girdisi/temsil veya Colab maliyeti doğrulaması değildir; bunlar sonraki planlarda ele alınır.
- Görev A: İngilizce temiz bilimsel makale gövdesi → İngilizce yazar abstract'ına benzer üretim. Yazar abstract'ı hedef etikettir; üretici/seçici girdisi, prompt örneği veya retrieval sorgusu yapılmaz. Üretici eğitim hedefi olarak kullanılması normaldir; supervised selector etiketi türetmek gerekirse yalnız ilgili train fold'unun referansları kullanılabilir (D-012), validation/test referansları seçiciye verilmez.
- Küçük model: FLAN-T5-base aday checkpoint. Büyük model: 7–8B instruction model adayı, Colab pilotu ile fizibilite; gerektiğinde belgelenmiş 3B geri dönüş.
- Görev B, orijinal abstract'lardan izlenebilir PMID sentezidir. A'nın sonuçları B'nin kanıtı değildir; B0/B1 akışında başlangıçta ek model eğitimi planlanmaz. Bu belge B'ye yeni fine-tuning yükümlülüğü getirmez.
- Validation tabanlı hyperparameter optimization, early stopping ve randomness kontrolü **ana deney kapsamındadır** (D-005). Başlangıç hedefi **5 dış grup fold'u × 3 training seed (23, 42, 7)**. Arama alanları, eğitim bütçesi ve optimizasyon yöntemi pilot sonrasında belirlenir. Optuna gibi ayrı araç zorunlu değildir.
- DAPT/TAPT, yeni pretraining ve yeni mimari başlangıç kapsamı değildir; ayrı kararla değerlendirilir. Bu sınır HPO/early stopping/multi-seed gerekliliklerini opsiyonel hale getirmez. Plan 000 yalnız altyapı/dokümantasyondur; optimizasyon ve eğitim yürütülmez.

## 2. Sistem matrisi: ne gerçekten eğitiliyor?

| Sistem | Girdi | Model işlemi | Ana deney görevi |
|---|---|---|---|
| E0 | Temiz gövde (girdi kapsamı planla sabitlenir) | Lead-3 veya fold-train TF-IDF; neural fine-tuning yok | Her test PMID için baseline |
| G0 | Ana temsil (R-main) | Adaptasyonsuz FLAN-T5-base | Inference |
| G1 | R-main | Full fine-tuning, her fold/seed orijinal checkpoint'ten | 5 fold × 3 seed = 15 ana eğitim + test üretimi |
| G2 | R-main | LoRA, her fold/seed aynı başlangıç checkpoint'i | 5 fold × 3 seed = 15 ana eğitim + test üretimi |
| R1 | Alternatif temsil, aynı bütçe | G1 veya G2 ile eşleşen adaptasyon | 5 fold × 3 seed = 15 ana eğitim + test üretimi |
| L0 | R-main ile birebir aynı kaynak pasajları | Seçilen büyük instruction model; ek fine-tuning yok | Inference |
| L1 | Daha geniş bağlam / sığıyorsa tüm temiz gövde | L0 ile aynı checkpoint ve ayarlar | Inference |

**Plan 005 eşlemesi (D-019):** Bu tablodaki R1 sistemi Plan 005'te G2-alt'tır (R-alt + G2 LoRA reçetesi). Plan 004'teki R1 ise tarihsel bir temsil adıdır. Temsil adları R-main v2 ve R-alt'tır.

E0 seçim yöntemi ve eriştiği gövde kapsamı, R1'in eşleştiği adaptasyon ve temsil bütçeleri önceden kayda alınır. R1'in hangi sistemi eşlediği test sonuçlarına göre seçilemez. R1 baştan alternatif temsil üzerinde eğitilir; yalnız test girdisini değiştirmek farklı deneydir.

D-005 başlangıcı için asgari **45 ana neural eğitim koşusu**: G1/G2/R1 × 5 fold × 3 training seed. HPO aday eğitimleri, pilotlar, başarısız/yeniden başlayan koşular ve baseline/inference bunun dışında ayrıca bütçelenir. G1/G2/R1'in her biri her seed'de N adet OOF test tahmini üretir; bu üç sistem toplam 9N tahmin gerektirir. E0/G0/L0/L1 için training seed tekrarı uydurulmaz; aynı config'e ait deterministik çıktı tekrar kullanılabilir. G0'nun decoding'i fold/seed-bazlı G1 seçiminden etkilenirse farklı config için yeniden inference gerekir; gerçek çıktı sayısı N ve nihai üretim ayarlarından hesaplanır. Bunlar süre/performans tahmini veya gerçekleşmiş sonuç değildir.

## 3. Eğitimden önce kapılar (P0–P3)

| Kapı | Kabul kriteri |
|---|---|
| T0 — Veri fizibilitesi | Plan 003 S6 ve D-006 kapalı: kalite/lisans kontrolleriyle 300 ana + 10 bağımsız pilot + 7 kabul edilmiş rezerv. Kaynak veriler hazır; temsil/tokenizer/model girdisi ve Colab maliyeti sonraki onaylı planlarda doğrulanır. |
| T1 — Veri temsili | Ham JATS XML, temiz body, referans abstract ve pasajlar ayrı; hedef sızıntısı ve tablo/ünite testleri; kaynak token uzunlukları kaydedilmiş. |
| T2 — Pilot | 10 ayrı makalede baştan kırpma vs bölüm kotalı temsil; sabit G0 checkpoint/decoding; kanıt zinciri, süre, VRAM. Gerekirse kısa eşit ayarlı adaptasyon kontrolü. |
| T3 — Fold ve protokol | Sabit 5 dış grup fold'u ve iç train/validation; training seed'leri 23/42/7; manifest hash'leri; temsil, validation HPO/early stopping ve karşılaştırma/seçim kuralları mevcut plan/config'te kayıtlı. |
| T4 — Colab smoke | Küçük, ayrı debug veriyle G1/G2 eğitimini ve L0/L1 inference'ı çalıştır; checkpoint save/load ve kesintiden devamı doğrula; GPU ve maliyeti ölç. |
| T5 — Main-ready | Nihai N; kesin model revision'ları, arama alanı/yöntemi, aday/eğitim bütçesi, early-stopping ayarları, seed paylaşım kuralı ve veri/split hash'leri onaylı; gerekli kontroller geçmiş. 45 ana eğitimin yanı sıra HPO/pilot/inference maliyeti ölçülerek bütçelenmiş. |

T4'te test fold'larından örnek kullanılmaz; bağımsız pilot/debug örnekleri veya yalnız ilgili train örnekleri kullanılır. Smoke testte en az bir optimizer güncellemesi, finite loss, üretim, adapter kaydet/yükle, checkpoint resume ve beklenen trainable parameter sayısı denetlenir. Bir smoke test, modelin bilimsel başarısının göstergesi değildir.

Pilot temsil kararı, zero-shot ROUGE'a tek başına dayanmaz. Ana bilgi kapsamını, kritik kaybı ve maliyeti incele. Global seçim yalnız ana korpustan bağımsız geliştirme verisine dayanabilir; fold validation'larından topluca karar alıp başka fold'un testini dolaylı kullanma. Kesin karar verilemiyorsa ana temsil önceden tanımla ve R1 ile karşılaştır. Pilot/test oracle pasajları final seçiciye verilmez. Nihai N, temsil pilotu ve ölçülen eğitim maliyetiyle ana deneylerden önce belirlenir; test skorlarıyla değiştirilmez.

## 4. Veri ve split sözleşmesi

Veri erişiminde kalıcı [NCBI toplama güvenliği politikası](ULTIMATE_PROJECT_GUIDE_v1.1.md) §3.1 / D-010 uygulanır; ortak hız/durdurma bütçesi, küçük smoke, cache/batch ve özel iletişim bilgisi kuralları burada yeniden çoğaltılmaz.

Pipeline:

1. Ham PMID–PMCID/DOI, lisans, yayın türü, study_group_id ve sorgu manifestini doğrula.
2. Body'yi kaynak sırası, bölüm ve pasaj kimlikleriyle temizle. Abstract, highlights, author summary ve diğer hedef tekrarlarını girdi dışı tut. Hedef abstract ayrı alan/dosya.
3. Dondurulmuş split'i yükle; çalışma ailesi ve yakın kopya grubu train/validation/test arasında ayrık olmalı.
4. Temsil seçiciyi fit etmek gerekiyorsa yalnız fold train'de fit et. Validation/test yalnız dönüşüm görür.
5. R-main/R-alt seçilmiş pasajları ve gerçek token sayılarını kaydet. Pilot küçük model bütçesi 512 (prompt/özel token dahil). Final bütçe pilot kararıdır. Sessiz input veya target truncation yok; gerektiğinde açık kural ve log.
6. Seq2seq eğitimde encoder girdisi temsil edilmiş body, decoder hedefi yazar abstract'ıdır. Eğitim loss'unda padding hedef token'larını yok say; test generation'da hedef modele verilmez. Hedef token uzunluk dağılımı önceden denetlenir; training target limiti ile generation cap ayrı tutulur.

N=200 alt sınır örneğinde her fold yaklaşık 40 test, kalan 160 iç train/validation; yaklaşık 136–144 train ve 16–24 validation. N=250 için yaklaşık 50 test/200 iç; N=300 için 60 test/240 iç; N=500 için 100 test/400 iç. İç validation %80'lik bölümün %10–15'idir; grup kısıtları sayıları değiştirir. Dış fold'lar ve iç train/validation split'leri training seed boyunca sabittir; ayrı split seed/hash kaydedilir. Dış test her PMID için tek fold'dur; OOF'de her (sistem, training seed veya inference config) için her PMID bir kez bulunur. Farklı seed'lerde aynı PMID bulunması beklenir; bunlar bağımsız makale veya tek çıktı gibi birleştirilmez. Fold train kümelerinin örtüşmesi normaldir; seçim fold dışına taşınmaz.

## 5. Model ayarları: plan, konfigürasyon ve pilot

Aşağıdaki alanlar her koşu için makine tarafından okunabilir config'e yazılır. Şablon çalıştırılabilir kesin bir config değildir; `TBD` alanları ilgili aşamanın çalıştırılmasından önce kapatılır; ana koşu için T5 kapısında onaylanır. Agent belirsiz alanları varsayılanlarla gizlice doldurmaz.

| Alan | Başlangıç politikası |
|---|---|
| model/tokenizer ID + revision | FLAN-T5-base veya seçilen L0/L1 checkpoint, sabit revision |
| training_seed / split_seed / split_id / data_version | Training seed 23/42/7; split seed ayrı; aynı dış/iç split'ler üç seed'de korunur |
| generation_seed / hpo_seed / bootstrap_seed | Kullanılan rastlantısallık kaynakları ayrı; eğitim seed'iyle karıştırılmaz |
| input representation / max input length | R-main/R-alt, pilotta 512; büyük model L1 bütçesi ayrı |
| target token cap | Hedef uzunluk analiziyle belirlenir, varsa kırpılan hedef sayısı raporlanır |
| optimizer, LR, weight decay, warmup, scheduler | Validation HPO zorunlu; Full FT/LoRA için karşılaştırılabilir arama bütçesi; kesin alan/yöntem/bütçe pilot sonrası |
| micro batch, accumulation, effective batch | GPU smoke testine göre; G1/G2/R1 karşılaştırılabilir efektif batch ve eğitim bütçesi. Cihaz sayısı ve kullanılan formülü kaydet. |
| epochs/max_steps, eval/checkpoint frequency, patience, min_delta | Early stopping zorunlu; metriği/yönü ve kesin ayarlar pilot sonrası, ana deney öncesi belirlenir |
| dtype, quantization | G1/G2'de mümkün olduğunca ortak. L0/L1 aynı quantization/dtype. Farklılıkları confound olarak açıkla. |
| LoRA rank, alpha, dropout, target_modules | Pilot/config ile kesinleşir; gerçek modüllerin hedeflendiğini doğrula |
| checkpoint metric + maximize/minimize | Validation; varsayılan öneri ROUGE-L F1, eşitlik kuralı önceden sabit |
| decoding | §7 ve EVALUATION_PROTOCOL.md |
| generation prompt / template version | Aynı içerik ve sistem içi aynı prompt; farklı mimariye uygun format |
| run/device/paths | Notebook ve provenance tarafından doğrulanır |

G1 ve G2 aynı ön eğitim checkpoint'inden başlar ancak öğrenme oranı gibi optimizasyon ayarları yönteme uygun farklı olabilir; iki yöntem için arama bütçesi eşit tutulur ve farklar kaydedilir. R1 için eşleşen modelin eğitim ayarları, seed, train/validation, girdi bütçesi ve ana decoding korunur. Hiperparametre seçimi yalnız ilgili iç validation'dan yapılır. Farklı fold'larda bağımsız fit ve seçim olağandır; aynı fold'da önceki sistemin eğitilmiş ağırlığına yanlışlıkla devam etmek yasaktır.

Pilot sonrasında arama alanı/yöntemi, aday/step/süre bütçesi ve seed'ler arasında HPO/decoding ayarlarını paylaşma kuralı ilgili planda belirlenir. Manuel, grid veya random search kullanılabilir; ayrı Optuna altyapısı zorunlu değildir. Adayların ayarları, validation sonuçları, süreleri ve seçim gerekçesi saklanır. Aynı fold içindeki birden fazla seed validation'ı kullanılacaksa kural önceden yazılır; başka fold'a taşan global seçim ve testle seçim yoktur. Eğitim bütçesi aşılırsa seed/HPO gerekliliği sessizce çıkarılmaz; araştırmacıyla yeniden karara bağlanır.

Randomness kontrolü: Python/NumPy/PyTorch CPU-CUDA RNG, ağırlık/adapter başlatma, dropout ve data-loader worker/shuffle seed'leri ilgili training seed'e göre kaydedilir. Generation/HPO/bootstrap seed'leri ayrıdır. Deterministik ayarlar ve varsa maliyeti; desteklenmeyen nondeterministic işlemler, donanım/precision farkı ve RNG resume durumu provenance'a yazılır. Seed sabitlemek tam nümerik eşdeğerlik garantisi değildir.

## 6. Bir fold/training-seed koşusunun yürütülmesi

1. Çalışma başında kod commit, data/split/config hash'leri, model revision ve ortam doğrulanır; resume değilse temiz model yüklenir.
2. Train/validation veri loader'ları hazırlanır. Örnek sayıları, token dağılımı ve truncation raporu kontrol edilir.
3. G1: modelin planlanan tüm ağırlıkları eğitilebilir; G2: LoRA hedef modülleri ve eğitilebilir parametreler açıkça kontrol edilir, temel ağırlıklar plan dışı güncellenmez.
4. Optimizer/scheduler, seed, precision ve step/epoch sınırları config'ten açılır. Eğitim loss'u, validation loss'u, seçilen özetleme metriği, LR, step, süre ve peak VRAM loglanır.
5. İlgili train/validation'da onaylı HPO yöntemini ve bütçesini uygula; aday ve validation seçim kayıtlarını sakla. Her eğitimde validation early stopping uygula; izlenen metrik, patience/min_delta, değerlendirme adımları, gerçekleşen durma nedeni/step ve en iyi checkpoint kimliği kaydedilir. Son epoch otomatik olarak en iyi kabul edilmez.
6. Validation decoding taramasını yap. G1'den seçilen ilgili fold/seed ana decoding G0/G1/G2/R1 için ortak; seed'ler arasında paylaşım pilot sonrası belirlenen kuralla yapılır. L0/L1 için aynı, önceden sabitlenmiş ve gerekiyorsa fold-validation'da seçilmiş decoding.
7. Tüm ana fold/seed kararları ve selection manifestleri tamamlanıp kaydedilmeden dış test skorları incelenmez. Pilot sırasında ayrı dondurma belgeleri oluşturmak gerekmez; mevcut plan/config ve karar kaydı yeterlidir. Test inference, seçilen checkpoint/config ile üretilir. Test referansları ayrı metrik aşamasına açılır. Sonuca göre testte yeni ayar veya seed seçme.
8. Tahmin, metrik, log, validation seçim tablosu, checkpoint ve provenance kaydedilir. Beklenen test PMID listesiyle eşleştirme ve hash doğrulaması başarıyla bitince fold tamamlandı işaretlenir.
9. Her training seed'in beş fold'u tamamlanınca o seed'in OOF'sini birleştir; üç seed'in tümünü ve eşleştirilmiş sistem farklarını raporla. Hata/eksik koşu durum raporuna girer; en iyi fold/seed tek başına seçilmez.

## 7. Generation ayarları

V1.1 protokolü esas alınır: her fold validation'da önce `max_length` 50/100/150 (beam=4), sonra seçilen uzunlukta beam 2/4/6, sonra aynı uzunlukta sampling temperature 0.3/0.7/1.0 (beam=1, diğer sampling parametreleri/seed sabit). Beam koşularında `do_sample=False`; sampling koşularında `do_sample=True`. Validation ROUGE-L F1, eşitlikte ROUGE-1 F1 sonra süre. Bütün adaylar saklanır; testle seçim yok. Eğitim checkpoint seçimi sırasında kullanılan generation ayarları da önceden sabit ve belgelenmiş olur.

L0, küçük sistemlerin gerçek kaynak pasaj metinlerini aynı sırada alır; tokenizer farkını ayrı logla. L1 aynı büyük checkpoint, prompt ve çıktı bütçesi ile genişletilmiş gövdeyi alır. L0 pasajları korunarak genişletilir. Bağlam modeli aşarsa önceden belirlenen kural uygulanır; maliyet ve kapsanan/kaybedilen pasajlar kaydedilir. Bu iki koşuda yeni eğitim yoktur. Decoder-only modelde prompt dışındaki üretilen tokenlar değerlendirilir; seq2seq ile token limitlerinin anlamı karıştırılmaz. Çok farklı model aileleri kıyaslandığında saf parametre sayısına nedensellik atfedilmez.

## 8. Colab çalıştırma ve kesintiden devam

### 8.1 Sorumluluk ayrımı

- **GitHub:** kod, config, notebook, test, dependency manifest/lock, plan, karar ve paylaşılabilir küçük registry; ham/lisans kısıtlı metin, checkpoint, gizli bilgi yok.
- **Colab:** çalıştırıcı; notebook yalnız ortam hazırlığı, commit checkout, veri erişimi, komutların çağrılması ve rapor gösterimi yapar. Eğitim/parse/metric mantığı test edilebilir Python modüllerindedir. Önceden onaylanmış plan dışında otomatik deney başlatmaz.
- **Drive:** lisans koşuluna uygun veriler, manifestler, checkpoint'ler ve büyük çıktılar. Runtime geçicidir. Repository, Drive'daki artifact'leri mantıksal yolları/hash/versiyon ile referanslar.

D-002 ile bağımlılık yaklaşımı kesinleşmiştir: yerel ve Colab ortamı uv, pyproject.toml ve tek uv.lock kullanır; elle yönetilen requirements veya ikinci lock oluşturulmaz. Plan 000'ın mevcut bootstrap'ı korunur; bilimsel/GPU paketleri ilgili onaylı aşamada eklenir. Python, PyTorch/GPU kombinasyonu ve diğer kütüphane sürümleri smoke testte kaydedilir. Burada Colab planı veya GPU tipi garanti edilmez.

### 8.2 Run dizini (öneri)

```text
Drive project root/
  data/<data_version>/
  splits/<split_id>/
  runs/<run_id>/<system>/seed_<training_seed>/fold_<k>/
    config.yaml
    provenance.json
    train_log.jsonl
    checkpoints/
    validation_predictions.jsonl
    validation_search.csv
    selection.json
    test_predictions.jsonl
    metrics.json
    manifest.json
    COMPLETE
```

Training seed'i olmayan kontrollerde `seed_<training_seed>` yerine açık bir inference/config kimliği kullanılır; eğitim tekrarı izlenimi verilmez. Aday eğitimlerin checkpoint/log'ları trial kimliğiyle ayrılır. Her fold/seed/trial ayrı artifact kimliği taşır; overwrite edilmez.

Runtime yerel çalışma alanında hesap yap; düzenli aralıklarla Drive'a kalıcı kopya aktar. Tam ve doğrulanmış snapshot yazmadan önceki iyi checkpoint'i silme. `COMPLETE` yalnız çıktılar ve manifest doğrulandığında yazılır; yarım koşu tamamlanmış sayılmaz. Farklı config/seed/split veya anlamlı kod değişikliği yeni run kimliği gerektirir.

Resume kontrolü: aynı commit, config, veri/split hash ve checkpoint kimliği; full FT model + optimizer/scheduler + eğitim step + RNG durumu; LoRA adapter + doğru base revision + optimizer/scheduler + eğitim step + RNG durumu. Düzenli kayda rağmen tam nümerik eşdeğerlik garanti edilmez; donanım/precision farkı ve yeniden başlatma durumu kaydedilir. Uygun tam durum yoksa ilgili fold yeniden başlar. Inference per-PMID doğrulanmış ara kayıtlarla kaldığı yerden devam eder; yinelenen PMID veya farklı config çıktıları birleştirilmez.

OOM/kesinti halinde agent önce aşamayı ve sebebi raporlar. Pilot OOM'da micro batch/accumulation, precision gibi alternatifler kontrol edilir; ana koşuda değişiklik gerekirse etkisi önceden onaylanarak ilgili eşleşen sistemlere ve config'lere uygulanır. Bütçe/girdi değişimini sessizce yapmak veya yarım koşuyu başarısız örneklerden arındırarak başarı gibi raporlamak yasaktır.

## 9. Sonuç aktarımı ve doğrulama

Her koşu için minimum provenance: run_id, system_id, fold_id, training_seed (kontrollerde null), split_seed, generation/hpo/bootstrap seed'leri, trial/config kimliği, stage (pilot/validation/test), status, parent config, model revision, tokenizer, data/split hash, representation ID, git commit, environment/determinism ayarları, GPU, gerçek token bütçeleri, eğitim/inference süresi, peak VRAM, trainable/total parameters, HPO seçim kaydı, early-stopping geçmişi/durma nedeni, selected checkpoint + decoding. Tahminlerde PMID, training seed veya inference config, source passage IDs, output text, input/output token counts, error status; referans erişimi lisansa göre ayrı tutulur.

Git'te küçük `results/registry.csv` tek indeks olsun; büyük artifact'ler Drive'da. Önerilen satır granülerliği: run_id + system + fold/OOF + stage + seed + metric adı + metric value + n + status + manifest/hash + commit. Ham ölçümler precision korunarak kaydedilir; rapor yuvarlaması sonradan yapılır. Partial/failed/debug/exploratory ve canonical durumları karıştırılmaz. Bir koşunun yerini alan yeni koşu eski satırı silmez.

OOF doğrulaması:
- Her (sistem, training seed veya inference config) için PMID kümesi sabit test birliğiyle aynı; bu anahtar içinde duplicate/eksik PMID yok. Üç training seed'in tamamı doğrulanır; eksik seed/fold sonuçtan sessizce çıkarılmaz.
- Kaynak girdi sızıntısı, eşleşen sistemlerin gerçek pasajları, token bütçesi ve fold izolasyonu kontrol edildi.
- ROUGE/BERTScore/diğer metrikler tahminlerden yeniden hesaplandı; sonuç tablosu manifestle eşleşti.
- Seed başına fold/OOF skorları; üç seed OOF skorlarının mean±SD'si; eşleştirilmiş sistem farkları ve group bootstrap CI. Fold ve seed değişkenliği ayrı; en iyi seed seçilmez. Aynı makalenin sistem/seed çıktıları bootstrap'ta birlikte kalır; 15 fold/seed hücresi veya 3N tahmin bağımsız veri gibi sayılmaz. CI tüm yeniden eğitim belirsizliğini ölçmez; üç seed sınırlılığı açıklanır.
- Olgusallık/tamlık, seçilmiş başarısız örnekler ve zorunlu manuel kontroller Ultimate Guide §5 ve D-009'a göre ele alınır; ayrıntılar ilgili değerlendirme aşamasında belirlenir. Kapsamlı çok değerlendiricili kör insan değerlendirmesi zorunlu değildir. Ders yönergesinin en az 20 gerçek hatalı/başarısız özetin hata analizi şartı korunur; hedefli örneklemden hata prevalansı çıkarılmaz. Testte hata çıkması, ana protokolü değiştirmek için kullanılmaz.

Agent kullanıcıdan yalnız küçük loglar, manifest, registry, gerektiğinde doğrulanmasına izinli ve sınırlı tahmin örnekleri isteyebilir. Drive erişimi varsayılmaz. GPU koşusunu gerçekten gözlemlemeden "eğitim tamamlandı" demez; kod, smoke test ve bilimsel sonuç durumları farklıdır.

## 10. Agent'a P3/P4 öncesi görev talimatı

> AGENTS.md, aktif plan, MODEL_TRAINING_PROTOCOL, EVALUATION_PROTOCOL, DATA ve ilgili kararları oku. Önce mevcut repo ile protokol uyumunu ve eksik config alanlarını raporla. Henüz ana eğitimi başlatma. Önceden tanımlanmış küçük smoke koşusunu ve Colab runner'ı hazırla; test referanslarına erişme. Dataset/split/model/config hash'leri, optimizer state save/resume ve OOF tahmin sözleşmesi için testleri ekle. Smoke çıktısı ve ölçülen süre/VRAM üzerinden ana koşu bütçesini hesapla. Ana deney manifesti ve selection kuralları onaylandıktan sonra yalnız ilgili fold/koşuyu yürüt; kısmi durum ve hataları açıkça raporla.

## 11. Ana deney öncesi açık kararlar

- Hastalık, data_version, koşullu lisansların tekil kullanım onayı ve nihai N: Plan 001 tarih/lisans çerçevesi D-008'de kesinleşti. 200 zorunlu alt sınırdır; D-006 Plan 003 kapanışında 300 ana + 10 bağımsız pilot + 7 kabul edilmiş rezerv ile kapandı. Korpus sayısı açık karar değildir; koşullu lisanslar ve ölçülmemiş Colab maliyeti ayrı konulardır.
- Final küçük model/büyük model/tokenizer revision; 7–8B fizibilitesi ve fallback.
- R-main, R-alt, E0, R1 adaptasyonu ve final input/target limitleri.
- Full FT/LoRA optimizer, HPO alanı/yöntemi ve aday/eğitim bütçesi, rank/alpha/dropout/target modules, batch, steps/epochs, early-stopping metriği/patience/min_delta/eval sıklığı; pilot sonrasında kesinleştirilir. Optuna zorunlu değildir.
- EVALUATION_PROTOCOL sürümü, split ID/split seed, HPO/decoding ayarlarının training seed'ler arasında paylaşımı ve D-009'a uygun zorunlu manuel incelemelerin kapsam/bütçesi. Training seed listesi kesin: 23, 42, 7; 5 fold ile ana kapsamdır.
- Drive path, run registry şeması ve bilimsel notebook runner sürümü; bağımlılık yaklaşımı D-002 ile kesinleşmiştir.

Bu maddeler test sonuçları görülmeden uygun pilot/validation aşamasında kapatılır; mevcut plan/config ve karar kayıtları yeterlidir, ek protokol dondurma belgeleri gerekmez. Ürün/kütüphane sürümleri uygulama gününde resmi dokümantasyon ve smoke test ile kontrol edilir. D-005/D-006 güncellemesi Ultimate Guide ile aynı ana kapsamı operasyonel olarak tanımlar; bu belgede deney yapılmış sayılmaz. Plan 000'da optimizasyon veya eğitim yoktur. Git işlemleri ve yazarlık için kanonik AGENT_WORKFLOW §7 (D-007) geçerlidir.
