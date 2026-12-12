# Plan 004 — Document Representation & Model Feasibility Pilot

**Durum / tarih:** S0–S4 tamamlandı ve plan kapatıldı / 12 Aralık 2026.

**Araştırmacı onayı:** S3 gerçek Colab teslimi kabul edildi. S4 bilimsel değerlendirme yetkili. Kapanış onaylandı. Plan 005 ayrı yetki gerektirir.

**Uygulama dalı:** `plan/004-document-representation-model-feasibility-pilot`, güncel main `0883fde` üzerinden açıldı.

**Guide aşaması:** Veri temsili + P2 pilot; MODEL_TRAINING_PROTOCOL T1/T2 ve sınırlı T4 çalışabilirlik kontrolü. Ana deney T3/T5 ve Plan 005 kapsamındadır.

## Amaç, kapsam ve kapsam dışı

Uzun Parkinson makalelerinin sınırlı bütçeli üreticilere hangi kaynak bilgisiyle verileceğini, domain encoder seçiminin katkısını ve daha uzun bağlamın gerçek maliyetini ölçmek. Teslim, temiz kaynak ve temsil kodunun yanında **gerçek Colab üretim çıktıları, ölçülen süre/VRAM ve eğitim-adımı kanıtını** içerir. Preprocessing veya çalıştırılmamış notebook tek başına tamamlanma değildir.

300 ana, 10 bağımsız pilot ve 7 kabul edilmiş rezerv korunur; **D-006 kapalıdır**. Ham XML, Plan 003 JSONL ve kabul/kimlik ayrımları değişmez. Pilot yöntem geliştirmeye açıktır; ana 300 kayıt üzerinde yalnız hedeften bağımsız kaynak profili ve sabit kurallı dönüşüm yapılabilir. Ana referans abstract'ları, metrikleri veya bunlardan türetilmiş oracle pasajlar yöntem/model/çıktı bütçesi seçmek için kullanılmaz. Rezervler gizli ek geliştirme verisi değildir.

Kapsam: ortak temiz kaynak; tablo/MathML/caption gösterimi; kısa temsil yöntemleri; tokenizer profili; küçük/büyük model inference; native uzun bağlam ve sınırlı hiyerarşi pilotu; kısa full-FT/LoRA teknik smoke. Kapsam dışı: yeni korpus edinimi, parser yeniden tasarımı, ana korpusta eğitim, dış CV fold'ları, tam HPO/early-stopping araması, 5-fold × 3 seed ana eğitim, büyük model fine-tuning/QLoRA ve Görev B sentezi. Ana deneyde validation HPO, early stopping ve seed 23/42/7 zorunluluğu D-005 uyarınca Plan 005'e devredilir.

## Girdiler ve kayıt bağlantıları

- [AGENTS](../../../AGENTS.md), [Workflow](../../AGENT_WORKFLOW.md) §4/§6/§7; [Guide](../../ULTIMATE_PROJECT_GUIDE_v1.1.md), [Training Protocol](../../MODEL_TRAINING_PROTOCOL.md), yerel güncel v4 yönergesi §3–5/7–8.
- [Kararlar](../../DECISIONS.md): D-002/004/005/006/009/011–017; [CLAIMS](../../CLAIMS.md) C-003; [tech debt](../tech-debt.md) TD-005/006.
- [Plan 003](../completed/003-parkinson-corpus-construction-data-quality.md), [korpus manifesti](../../../results/feasibility/plan003_acquisition.json); `data/processed/plan003/{main,pilot}.jsonl`, ham response hash/provenance, exposure ve güçlü aile ilişkileri.
- `src/jats_parser.py`, `src/corpus_quality.py`, mevcut testler ve `notebooks/000_colab_bootstrap.ipynb`; D-002: `pyproject.toml` + tek `uv.lock`.
- Registry'deki ilgili mevcut kaynaklar: P-007–017, P-031/032, P-035–047/049/052/054/055/057–060. DR4–6 birleşik raporları ve ilgili ham bölüm izleri; DR7'nin D-016'ya alınmış ayrımı. Tüm envanter yeniden denetlenmedi.

### Plan öncesi hedefli doğrulama: bulgu, çıkarım ve hipotez

Bu kontrollerin ayrıntı ve kaynak konumları ilgili mevcut `note.md` ve [registry](../../literature/registry.yaml) kayıtlarındadır; bağımsız literatür raporu yoktur. On iki kayıtta dar `P-xxx-C02` bulgusu kaydedildi; eski geniş `pending_S3` soruları topluca kapanmadı.

| Birincil kaynak / kontrol | Kaynağın desteklediği | Bu plana çıkarım / aktarım sınırı |
|---|---|---|
| P-015 Manakul & Gales, Tablo 11 | PubMed BART(1k) eğitim girdisi sabitken test truncation → MCS seçimi R1 45.06 → 46.46; +1.40. | Eşit üretici bütçesinde seçim karşılaştırması anlamlı; ek seçici maliyeti de sayılmalı. Bu sayı bizim beklenen kazancımız değildir. |
| P-011 LongT5, Ek A Tablo 8 | Eğitilmiş LongT5-large PubMed 4k/8k/16k R1 48.38/49.81/49.98. | Uzun bağlam adayı için gerekçe; donmuş checkpointte saf inference-length etkisi veya Colab ölçümü değildir. |
| P-012 LED, §7 ve resmi kart | Encoder-only Longformer'dan ayrı BART başlangıçlı encoder-decoder; makaledeki özetleme arXiv'dedir. | LED yedek uzun model; PubMed üstünlüğü veya 16k GPU fizibilitesi varsayılmaz. |
| P-008 TextRank, §4 | Hedefsiz cümle grafı sıralaması, kaynak sırasında çıktı; haber verisi. | Düşük maliyetli lexical kontrol; biyomedikal kazancı pilot hipotezidir. |
| P-043 BioBERT, §3.2–3.3 | BERT sözlüğünü kullanan biomedical pretraining; NER/RE/QA deneyleri. | Eşleşen genel/domain encoder kontrolü kurulabilir; iyi sentence embedding veya pasaj seçimi başarısı gösterilmiş değildir. |
| P-032 DANCER §III; P-017 SummN §3, Tablo 7 | DANCER bölüm hedeflerini train abstract'ından eşler; SummN kademeli özetler, AMI ablation hedefi her parçaya kopyalamanın farklılığını gösterir. | Hiyerarşi ayrı maliyet koşulu; bütün author abstract her chunka hedef yapılmaz. Pilot eğitim replikasyonu değildir. |
| P-038 SciFive §4–5; P-039 BioBART §5.1–5.2 | SciFive QA/NLU; BioBART diyalog/soru/cevap özetleme. BioBART ön eğitim uzunluğu 512, mimari sınır 1024. | Kompakt domain üretici adayı var; doğrudan uzun makale → abstract üstünlüğü yok. |
| P-010 FLAN §5; P-031 resmi Qwen kartı | Instruction adaptasyonu ve checkpoint rolleri; Qwen kartında 32,768 config ile daha yüksek ilan edilen bağlam ayrımı. | Hazır talimat üreticisiyle base denoising modeli ayrı yorumlanır. 4k/8k GPU deneyi gerçek ölçüm ister. |
| P-037 MedGemma 2 resmi kartı | Klinik kayıt özetleme ve toplam/aktif parametre ayrımı. | Klinik başarı full-text-to-abstract kanıtı değildir; düşük aktif parametre düşük ağırlık belleği demek değildir. |

P-007/P-054 corpus işlemleri ve P-058–060 doğal extractiveness/faithfulness ayrımı önceki dar doğrulamalardan kullanılır; yeni evrensel leakage eşiği çıkarılmaz. P-049 Xia tam metni hâlâ eksik; okunmamış sonuçlar dayanak yapılmaz, eksiklik bu planı durdurmaz. P-044/045/046/047/052/055/057 alternatif domain kaynakları envanterde korunur; hepsinin uygulanması veya yeniden ayrıntılı denetlenmesi gerekmez. Bu taslak BioBERT'in seçici üstünlüğünü kanıtlanmış varsaymaz.

### Gerçek kaynak korpusunun tasarıma etkisi

Plan 003'ün kaynak düzeyindeki özetinde ana makale gövdesi medyanı yaklaşık 5.254 kelime; 43/300 makale 8.000 kelimeyi aşar. Bunlar tokenizer veya temiz model girdisi uzunluğu değildir. 226/300 makalede tablo, 289/300 makalede figür bulunduğu kaydı tablo/caption işlemini gerekli kılar; görüntü yorumlama yetkisi vermez. Kesin token dağılımı S2'de ölçülecek.

Pilot kimlikleri manifestten aynen yüklenir; daha kolay/kısa makalelerle değiştirilmez. Yıl dağılımı 6×2023, 2×2024, 0×2025, 2×2026 olduğundan on makalenin tüm korpusu temsil ettiği varsayılmaz. Ana korpusun iki örnekleme evreninden oluşması, OA/lisans/yıl/yayıncı seçilimi sınırlılığı korunur. D-004 ve ders sorumlusu konu onayı açık kalır; alınmış onay veya gözlenmemiş GPU koşusu yazılmaz.

## Bilimsel ve teknik tasarım

### 1. Tek ortak temiz kaynak, ayrı hedef

Plan 003 `plan003-source-v1` kayıtları **salt okunur girdidir**. Yeni türev kayıt `pmid`, kaynak JSONL/XML hash'i, kaynak node yolu ve paragraf/bileşen kimlikleriyle bağlanır. Gövde, hedef ve model prompt'u ayrı artifact/erişim yollarındadır; seçici API'si author abstract almaz. Orijinal PubMed/JATS abstract ve hizalama kanıtı korunur; referans hedefin kaynağı kayda geçirilir, yeni hedef yazılmaz.

Ortak kaynak kuralları bütün yöntemlere aynı uygulanır:

- Front/alternate/translated abstract, author/lay summary, highlights, graphical abstract ve keywords; sub-article hedefleri; references, acknowledgments, funding ve ikincil back matter girdi dışında. Hedeflerin varlığı hash/konumla izlenir; kaynak veri silinmez.
- `future_input_exclusions.B_source_paths` ve açık üçüncü taraf bileşen yolları zorunlu dışlanır. İlgili node'un kendi içeriği ile çevre bilimsel `tail` metni ayrılır. B temizliği uygulanmadan artifact `model_input_ready` olamaz. C/D lexical örtüşmeleri yüzünden meşru Results cümlesi silinmez; yeni eşik kalibrasyonu ana hedeflerle yapılmaz.
- Bölüm/alt bölüm, başlık, paragraf/liste sırası, bilimsel Unicode, sayılar, birimler, negasyon ve kaynak yolları korunur. Alt bölüm başlıkları ortak sınırlı biçimde gösterilir; bunların token maliyeti sayılır.
- Body içi/dışı aynı tablo tek kaynak kimliğiyle gösterilir. Caption + başlık/hücre/rowspan/colspan + birim/dipnot ilişkileri basit etiketli metne çevrilir. Birleştirilmiş hücreler açık işaretlenir; eksik hücre değeri uydurulmaz. Xref tabloya bağlanır; her xref'te tablo çoğaltılmaz. Karmaşık düzen güvenilir gösterilemiyorsa kayıp/uyarı açıkça yazılır, ileri semantik linearization/OCR yapılmaz.
- Figure caption ayrı metinsel kanıt; image bytes/OCR veya görseldeki sonucun çıkarımı yok. Açık üçüncü taraf istisnası metinsel captionı da kapsıyorsa ilgili bileşen dışlanır; tüm makale için otomatik hak varsayımı yapılmaz.
- MathML/TeX alternatiflerinden tek gösterim seçilir; basit kesir, alt/üst indis, sembol ve birim deterministik korunur. Güvenilmez karmaşık formülün kaynak konumlu gösterimi/uyarısı saklanır; bütün alternatifler art arda yapıştırılmaz, TeX çalıştırılmaz. Araç gerektiriyorsa önce mevcut stdlib yaklaşımı; zorunlu ihtiyaç yoksa yeni dönüşüm framework'ü yok.

Hedefle benzerlikten yeni maske üretilmez. Ana kaynakta güvenli dönüşemeyen ciddi bir durum çıkarsa kayıt ve sorun işaretlenir; D-006'yı veya 300+10 kimliklerini sessizce değiştirme. Yalnız model girdisi hazır durumu ayrı tutulur.

TD-006 için mevcut metadata/QC ve hedeften bağımsız Methods kanıtı yeterliyse `clinical`, `preclinical_basic`, `computational`, `mixed` etiketi ve gerekçesi ek türev metadata'da tamamlanır. Belirsizler `unknown`; bütün makaleleri yeniden tam okumak veya zorla tek sınıfa atamak yok. Etiket kapsamı ve eksik payda raporlanır; pilot yöntem seçimi için ana abstract kullanılmaz.

### 2. Temsil kısa listesi

İlk karşılaştırma **aynı FLAN checkpoint + aynı prompt/decoding + en fazla 512 encoder tokenı** (prompt, başlık/etiket ve özel tokenlar dahil). Bu 512 mimarinin evrensel sınırı değildir. Seçici tüm temiz gövdeyi tarayabilir; bu maliyet ayrıca ölçülür. Uzun tek cümle/tablo sığmadığında önceden belirlenmiş konumlu bölme/taşma kuralı görünürdür; gizli tokenizer truncation yok.

| ID / yöntem | Pilot uygulaması ve gerekçe |
|---|---|
| R0 — Head truncation | Temiz kaynak sırasının başlangıcı, kalan token bütçesine kadar. Her yöntem için aynı temel kaynak; hangi bölüm/kanıtın kesildiği ölçülür. |
| R1 — Section selection | Başlangıç önerisi giriş/amaç %15, yöntem %25, bulgular %40, tartışma/sonuç %20; başlık/boşluk bütçe içinde. Eksik/kısa bölümün kotası deterministik yeniden dağıtılır. Eşleşmeyen bölümler kaybolmaz; `other` havuzuna ve açıklanan fallback'e girer. Bu oranlar proje hipotezidir; yalnız pilotta gerekçeli değişiklik olabilir. |
| R2 — Lexical TextRank | Belge içi sözcük örtüşmesi grafı; eğitimsiz, sabit sıralama ve eşit token bütçesi. Bir cümlenin çok tekrarı yerine çeşitlilik kontrolü; seçilen cümleler kaynak sırasına döner. Çıktı doğrudan extractive baseline olarak da saklanır. |
| R3 — Genel encoder | `google-bert/bert-base-cased`: attention-mask mean pooling, normalize embedding, belge-içi centroid benzerliği + sabit MMR çeşitliliği. Kaliteli sentence embedding olduğu varsayılmaz. |
| R4 — Biyomedikal encoder | `dmis-lab/biobert-base-cased-v1.2`: R3 ile aynı cümleler, pooling, centroid, MMR katsayısı, sıralama ve üretici token bütçesi; yalnız encoder değişir. Config/sözlük/erişim koşulları önce doğrulanır. |
| H — Hiyerarşi | Aynı FLAN ile kaynak sıralı chunk → ara özetler → gerekirse kademeli reduce → tek abstract. Üç pilot makalede sınırlı kol; R0/R1 gibi tek çağrı ile toplam çağrı/token/süre ve kanıt kaybı üzerinden karşılaştırılır. |
| N — Native long context | Aynı uzun-model checkpointinde kompakt kaynak ve daha geniş kaynak; gerçek encoder bütçesi önce 2.048/4.096, uygunsa 8.192. Daha uzun destek sayısı başarı kanıtı sayılmaz. |

R3/R4 cümleleri encoder sınırında aynı segmentasyonla işler; uzun cümlelerde aynı pencere/pooling uygulanır ve gerçek encoder maliyeti yazılır. Genel/domain karşılaştırması yalnız corpus→abstract üretimindeki katkıyı sınar; model kendi başına üretici değildir. BioBERT devam eğitimi miktarı da değiştiğinden saf domain bilgisinin nedensel etkisi iddia edilmez.

PubMedBERT/BiomedBERT, SciBERT ve BioLinkBERT sonraki alternatiflerdir; sözlük/başlangıç/ön eğitim değişimleri ayrıca karıştırıcıdır. BioSentVec/MedCPT/MeSH/UMLS/knowledge-graph sistemleri ilk pilotun zorunlu kolları değildir. Özellikle MeSH/keywords veya test abstract'ından çıkarılan query girdi seçimine sokulmaz. Supervised BioBERTSum/KeBioSum eğitimi 004'e eklenmez; gerekirse Plan 005 hazırlığında train-fold sınırıyla değerlendirilir.

TF-IDF gibi fit gereken istatistikler bütün 300 makalede fit edilmez: R2 belge-içi ve eğitimsizdir. Gelecekte korpus-geneli öğrenme gerekirse yalnız ilgili train fold. Pilot değerlendirme kartı/reference abstract seçiciye veya chunk eşleştirmeye verilmez.

### 3. Model kısa listesi ve rol ayrımı

| Aday / rol | Planlanan pilot | Sınır ve gerekçe |
|---|---|---|
| `google/flan-t5-base` — ana küçük üretici (P-009/010) | R0–R4, başlangıç 512; prefix/section için üç kayıtta 1024 duyarlılık kontrolü; full-FT/LoRA teknik smoke. | Yaklaşık 250M encoder-decoder; instruction başlangıcı. Birincil kontrollü temsil karşılaştırması. |
| `google/long-t5-tglobal-base` — native uzun aday (P-011) | Üç pilotta aynı checkpoint ile kompakt kaynak / 4k; gerekirse 2k fallback, uygun GPUda 8k. En az bir eğitim adımı fizibilitesi ayrıca. | Base denoising başlangıcı, özetlemeye fine-tune edilmiş değildir. Çıktı teknik kapasite kanıtıdır; eğitimsiz kaliteyle LongT5 elenmez. |
| `Qwen/Qwen2.5-7B-Instruct` — tek büyük instruction (P-031) | 4-bit, aynı modelde L0 aynı kısa kaynak pasajları / L1 genişletilmiş 4k, uygunsa 8k; eğitim yok. | Apache-2.0 kartı, görev talimatı kullanılabilir. Tam ağırlık indirme, KV cache ve quantization maliyeti ölçülür; T4'e sığacağı garanti edilmez. 128k/32k azami değerleri pilot hedefi değildir. |
| `allenai/led-base-16384` — alternatif (P-012) | LongT5 ortam/uygulama açısından uygulanamazsa aynı üç kayıtta **yerine**; otomatik ek tam matris yok. | Apache-2.0; BART başlangıçlı encoder-decoder. Global attention maskesi ve gerçek giriş sınırı gerekir; donmuş base kalite kıyası kısıtlıdır. |
| `GanjinZero/biobart-base` — koşullu domain probe (P-039) | Bütçe kalırsa aynı üç pilotta R1/512 ile tek sınırlı probe; ana karşılaştırma ön koşulu değil. | Apache-2.0; küçük encoder-decoder; kaynak makalede doğrudan bilimsel full-text→abstract kanıtı yok. FLAN'dan farkı yalnız domain etkisi değildir. |

SciFive (P-038) kompakt domain alternatifidir; QA/NLU kanıtı ve kesin weight izin/revision kontrolüyle ileride değerlendirilebilir. BioMistral/PMC-LLaMA/MedGemma–1.5–2 envanteri korunur; QA/klinik kayıt başarıları bizim görevimize otomatik aktarılmaz. Clinical-Longformer encoder-only'dir. Bütün domain modellerini koşmak ana hedefi ve bütçeyi dağıtır; varsayılan matrise eklenmezler.

Qwen 7B uygun GPUda çalışmazsa önce 8k→4k kaynak ve batch=1; bu da olmazsa `Qwen/Qwen2.5-1.5B-Instruct` açıkça farklı fallback sistem olarak denenebilir. Bu, 7B fizibilitesinin başarılı sayılması veya büyük model karşılaştırmasının tamamlanması değildir. Gerekirse erişilebilir donanım için tek somut maliyet/çalıştırma önerisi raporlanır; ücretli kaynak kendiliğinden açılmaz. Kesin revision, toplam/trainable parametre ve weight/model lisansı uygulama öncesinde kaydedilir; kart okumak weight indirmek değildir.

### 4. Deney matrisi: hangi farkı ölçüyoruz?

| Soru | Eşleştirilmiş kontrol | Yorum sınırı |
|---|---|---|
| Kısa bütçede temsil | 10 pilot × FLAN × R0–R4, 512; aynı checkpoint, prompt, decoding ve çıktı tavanı. | Maksimum bütçe eşit; fiilî token ve seçici tarama maliyeti de raporlanır. Tam cümle seçimiyle kalan küçük boşluk gizlenmez. |
| Domain encoder katkısı | R3/R4 aynı genel algoritma, kaynak cümle havuzu ve FLAN; encoder değişir. | Retrieval/embedding kalitesi bilinmeyen deneysel hipotez. Generative domain model karşılaştırmasından ayrı tutulur. |
| Bütçe duyarlılığı | Kaynak uzunluğuna göre seçilmiş aynı üç pilotta FLAN R0/R1 512→1024. | Temsil yöntemi ve kaynak miktarı ayrı faktördür; 1024 kazancı seçim kazancı diye yazılmaz. |
| Küçük/büyük sistem | FLAN R1'in **birebir aynı kaynak pasaj metni/sırası** Qwen L0'da. Prompt şablonu aileye uygun, anlamı sabit. | Farklı tokenizerlarda aynı token sayısı dayatılmaz; görünür kanıt eşit, gerçek token sayıları ayrı. Mimari, büyüklük, ön eğitim ve quantization birlikte değişir. |
| Aynı büyük modelde ek kaynak | Qwen L0 vs L1, aynı revision/quantization/prompt/decoding/çıktı sınırı. L1, L0 pasajlarını koruyarak kaynak sırasına göre ek pasajlarla genişler. | L1 bütün body sığmıyorsa açık kapsam/tavanla raporlanır; tam metin gördü denmez. |
| Native uzun model | Aynı LongT5 checkpointte aynı üç pilotun kompakt pasajları vs geniş kaynak. | FLAN karşısında yalnız context etkisi iddia edilmez. Base model ve varsa smoke-adapted model farklı run/config'tir. |
| Hiyerarşi | Üç pilotta aynı FLAN ve son çıktı sınırı: tek sefer R1 / çok aşamalı H; kaynak kapsamı ve toplam compute görünür. | Eşit son prompt uzunluğu eşit toplam maliyet değildir. Kalite–kapsam–maliyet tablosu; uygun eş toplam kaynak/call bütçesi alt karşılaştırması varsa ayrıca. |

Kaynak uzunluğuna göre kısa/orta/uzun üç makale **yalnız mevcut 10 pilot içinden**, hedef metin/skor kullanılmadan seçilir; seçim yöntemi ve kimlikleri config'te kayıtlıdır. R1 başlangıç temsilidir, pilot sonunda R-main/R-alt önerisi getirir; en yüksek pilot ROUGE tek başına seçim ölçütü değildir. Ayrım net değilse R0/R1 kontrollü karşılaştırması korunur. MODEL_TRAINING_PROTOCOL G0/G1/G2/R1/L0/L1 ana matrisi sessizce değiştirilmez; tüm pilot kolları Plan 005'e taşınmak zorunda değildir.

H kolunda her çağrının gerçek input sınırı prompt dahil 512; başlangıç ara çıktı tavanı 64 token, son çıktı diğer FLAN koşullarıyla aynı. Reduce fan-in token ölçümüyle hesaplanır. En fazla 24 yaprak chunk, 4 üretim seviyesi ve makale başına 35, üç makalede toplam 105 çağrı; tam kaynak bu sınıra sığmıyorsa makale için `bounded_incomplete/not_feasible` yazılır, chunk atıp tam-kapsam denmez. Ara özetlerin hata biriktirme ve sayısal bulgu kaybı örnekleri incelenir; test hedefinden chunk/ara hedef üretilmez.

### 5. Colab pilotu ve ölçümler

Tek GPU; aynı anda tek üretici. İlk kısa denemede gerçek GPU/VRAM/CUDA/Python, model/tokenizer revision, precision/quantization, context ve decoding kaydedilir. T4/BF16 veya FlashAttention varsayılmaz. Model yükleme ilk/önbellekli süreleri, disk alanı ve weight-download boyutu ayrı; CPU offload varsa GPUya tam sığdı denmez.

Pilotun varsayılan decoding'i beam=4, `do_sample=False`; seq2seq `max_length=150`, decoder-only karşılaştırmada `max_new_tokens=150`, API farkı ve gerçek çıktı token/kelime sayısı kayıtlı. Korpusun tarihsel abstract medyanı 241 kelimedir; bu bilgi 150 tokenın yeterli olduğunu göstermez. Pilotlarda tavan/EOS ayrı ölçülür, iki pilotta 150 ve 300 koşulu ayrı raporlanır. Ana abstractlar yeni ayar seçimi için okunmaz. Bunlar pilot sabitleri; Plan 005'in v4 `max_length=50/100/150`, beam=2/4/6 ve sampling validation seçimi kaldırılmaz. Tavan/EOS nedeniyle kesilen çıktılar işaretlenir. Aynı iki pilotta 300 tokena kadar ek tanı koşulu ancak aşağıdaki toplam bütçe içinde, ayrı run olarak yapılabilir; 150-token sonuçlarıyla birleştirilmez. Training hedefinin token sınırı generation cap değildir; pilot hedeflerinde kesilme açık ölçülür, eğitim smoke'da kayıtsız hedef kesilmez.

Her run/config için en az:

- Tokenizer ve effective input/output sınırı; prompt/özel-token maliyeti; benzersiz kaynak tokenı/temiz gövde tokenı kapsamı, bölüm/pasaj kapsamı. Hiyerarşide toplam işlenen token ile benzersiz kaynak kapsamı ayrı.
- Temsil oluşturma süresi; encoder/graph tarama maliyeti; model load, GPU-synchronize edilmiş inference süresi, warm-up ayrı ve gerçek tekrar sayısı; peak allocated/reserved GPU memory ve sistem RAM. Median/range, n ve OOM/başarısızlıklar gösterilir.
- Makale/chunk/reduce başına çağrı sayısı, toplam input/output tokenı ve toplam wall time; çıktı metni, durma nedeni, eksik veya tekrar üretim durumu.
- FLAN full-FT ve LoRA için aynı kaynak/hedef uzunluğunda teknik smoke: yalnız pilot içinden güçlü aileleri ayrık iki smoke-train + bir debug-validation kayıt; seed=42, en fazla 10 optimizer step/yöntem. Finite loss/gradient, beklenen trainable parametre ve ağırlık güncellemesi; adapter base freeze, save/load; optimizer/scheduler/RNG durumlu checkpoint resume sonrası en az bir adım. Ana korpus train/val/test ayrılmaz, HPO yapılmaz. Donmuş ve smoke-adapted generation sonuçları farklı run'lardır; bilimsel kalite kıyası değildir.
- LongT5'te 2k/4k için en az bir gerçek optimizer step; uygunsa aynı ayarda 8k teknik probe. OOM durumunda bir sonraki daha düşük tavan, precision ve checkpointing etkisi açık loglanır; sonsuz ayar araması yok. Bu adım ayrı mimarinin teknik maliyetini inceler; kalite adaptasyonunu kanıtlamaz.

**Onaylı başlangıç pilot bütçesi:** En fazla 4 gerçek GPU saati, 200 generation çağrısı (ara özet/warm-up/tekrar dahil), 25 GiB yeni model/encoder ağırlığı indirme ve 40 GiB yerel çalışma diski. Sayılar beklenen maliyet veya harcanacak kota değildir; D-018 ile tavan olarak uygulanır. Öncelik P0: temiz kaynak/izolasyon/tokenizer; P1: FLAN R0–R4 + Qwen L0/L1 + full-FT/LoRA smoke; P2: LongT5 native/gerçek optimizer; P3: bounded hierarchy +1024 duyarlılık + iki makalede 150/300 çıktı tavanı; P4: opsiyonel BioBART. LED yalnız gerekçeli LongT5 fallback. Bütün generation/warm-up/teknik çağrılar ortak 200 tavanındadır; pahalı hiyerarşi P1/P2'den önce çalışmaz. Çekirdek kollar bitmeden tavan dolarsa eksikler ve ek ihtiyaç bildirilir. Teknik sorun varsa tamamlanmış sonuçları koru, erişim reddinde dur; bütçeyi veya ücretli GPU kullanımını kendiliğinden genişletme. Qwen 7B ağırlığının 4-bit yüklenmesi indirme dosyalarının mutlaka 4-bit olacağı anlamına gelmez.

Yerel görev kod/test/config; Colab GPU çalıştırıcı; Drive kaynak/veri ve büyük çıktı deposudur. `000_colab_bootstrap.ipynb` CPU erişim testi olarak korunur; aynı commit/uv/preflight mantığını kullanan **tek ince `004_representation_pilot.ipynb`** bilimsel runner olur. Bilimsel mantık `src/` içinde, notebookta kopya pipeline yok. Araştırmacının Colab'da çalıştırdığı gerçek log/artifact alınmadan S3/slice tamamlandı denmez; bu ortamda GPU erişimi varsayılmaz.

Bağımlılıklar yalnız ihtiyaç kadar, `pyproject.toml` + tek `uv.lock`; yerel ve Colab aynı kilidi kullanır. Muhtemel paketler torch, transformers, sentencepiece, accelerate, peft, rouge-score; GPU 4-bit için destekleniyorsa bitsandbytes. Uygulamada uyumlu sürüm/Python/CUDA kombinasyonu doğrulanıp lock'a girer; şimdi sürüm veya kurulum yapılmaz. Colab kernel'ini körlemesine değiştirmek yerine uv ortamının Python'ıyla runner çalışır. Ayrı requirements/pip listesi, deney framework'ü veya eğitim servisi yok. BERTScore/MiniCheck gibi ek metric model indirmeleri çekirdek fizibilite koşulu değildir; ana değerlendirme için Plan 005 hazırlığına devredilir.

## Değerlendirme ve seçim kuralı

Pilot için ROUGE-1/2/L F1, gerçek çıktı uzunluğu ve truncation/EOS durumu tanısaldır; paket/stemming/split ayarı kaydedilir. ROUGE kaynak yerine **referans abstract'a** karşı; factual destek **kaynak gövdeye** karşı kontrol edilir. ROUGE artışı kaynak sadakati garantisi değildir. Aynı makalelerin eşleştirilmiş farkları ve başarısızlık örnekleri raporlanır; n=10 üzerinden anlamlı üstünlük/genellenebilir model sıralaması çıkarılmaz.

Pilot başına 1–3 önemli kaynak bilgi birimi için XML → ortak temiz kaynak → gerçek tokenized temsil → çıktı zinciri tutulur. Kartlar değerlendirme tarafında kalır. Özellikle kohort/tür, örneklem/etki sayısı, sonuç yönü, belirsizlik ve negasyon; ilgili veri varsa tablo/formül kanıtı izlenir. Kanıt kaynakta yoksa, temizlemede kaybolduysa, seçimde yoksa veya görülüp yanlış üretildiyse ayrı hata türüdür. Bütün kolların bütün çıktıları üzerinde kapsamlı uzman anotasyonu şartı yok; R0/R1 çekirdeği ve diğer kolların seçilmiş başarısız örnekleri önceliklidir. İnsan süresi ölçülür, uydurulmaz; 20 pilot çıktı otomatik 20 başarısız özet sayılmaz (D-009).

Temsil önerisinde güvenli hedef izolasyonu zorunlu; ardından pilotta kanıtı koruma, üretim başarısızlıkları ve gerçek Colab maliyeti birlikte değerlendirilir. Tek keyfi toplam puan yok. Önceden belirlenmiş defaultlar ve pilotta değişen parametrelerin tarihçesi config/run kaydında tutulur. Ana abstraktlara, OOF sonuçlarına veya gelecekteki test fold'una bakarak ayar yapılmaz. Extractiveness ölçüleri kullanılırsa yalnız pilot betimleyicisidir; leakage ground truth değildir (D-016).

## Çıktılar ve bilgi sahipliği

Mevcut düzeni genişlet; dizinleri ihtiyaç olduğunda oluştur:

- Bu dosya amaç/slice/uygulama kanıtının tek sahibi; literatür registry/notları kaynak bulgusunun sahibi. Ayrı pilot raporu/protokol yok.
- `configs/plan004_representation_pilot.json`: kimlik/hash referansları, temizleme/temsil kuralları, model revisions, bütçeler, pilot mini-smoke ve matris. Şimdiden ikinci veri manifestiyle Plan 003 kaydı çoğaltılmaz.
- `src/document_representation.py` ve `src/representation_pilot.py`: ortak serializer/seçim ve küçük CLI/runner; mevcut parser çıktısını tüketir. Ayrı framework yok; gerekirse düşük maliyetli fonksiyonlara bölünür.
- `data/processed/plan004/`: ortak temiz kaynak, **ayrı referans hedefleri**, temsil/pasaj ve source-map kayıtları; ignored. Ana hedefler seçim runner'ına yüklenmez. Çıktı türevlerinde source hash/config hash eksiksiz.
- `runs/plan004/<run_id>/`: predictions, ölçümler, config/env ve sınırlı checkpoint; ignored, Drive'da tek mantıksal konumla saklanır. Sonuçların küçük sayısal/kimlik/hash indeksi Training Protocol'deki `results/registry.csv` içinde; uzun kaynak metinleri Git'e girmez.
- `tests/test_document_representation.py` / `tests/test_representation_pilot.py`; gerekli notebook, pyproject/uv.lock; mevcut CLAIMS/DECISIONS/TD kayıtları yalnız gerçek kanıt/karar gerektirdiğinde güncellenir. Uygulama başlamadan taslak model önerisi kalıcı kesin karar yapılmaz.

Yerelden Drive'a kaynak JSONL ve gerekliyse ilgili XML bir kez hash'le aktarılır; tüm ham cache kopyalanmaz. Colab gereken türevi yerel diske alır; I/O süresi compute'dan ayrılır. Ağırlık cache'i tek konumda, her notebookta yeniden indirme yok. Drive erişimi/transferi gerçekleşmiş varsayılmaz. Ham metin, hedef ve büyük tahmin/weight/checkpoint Git dışında; yalnız küçük güvenli özetler izlenir.

## Slice'lar ve kabul kriterleri

### S0 — Pilot sözleşmesi ve girdilerin doğrulanması

**Amaç / yöntem:** Bu taslağın onayıyla 300/10/7, baseline, bütçe ve deney izolasyonunu tek config'te kur; araştırmacı model/temsil değişikliği istemezse taslaktaki defaultlarla ilerle. Yeni literatür turu yok.

**Değişecek dosyalar / bağımlılık:** Bu plan, yeni config; onay sonrası AGENTS/PROJECT_CONTEXT aktif bağlantıları. Mevcut manifest ve kapanmış kararlar okunur; D-011 Parkinson seçimi kapalıdır; D-004 ve öğretim üyesi konu onayı açık kalır.

**Kabul:** Plan 003 kimlik ayrımı ve iki JSONL hash'i manifestle eşleşir; 10 pilot ID'si sabit, exposure/aile bilgisi taşınır; model-input ve target erişimi ayrı config/API sözleşmesidir. Henüz gerçekleşmemiş test/GPU alanları `not_run`; veri veya dependency indirmeden önce kabul edilen pilot tavanı makine tarafından okunabilirdir.

### S1 — Ortak temiz kaynak ve sadık serialization

**Amaç / yöntem:** Mevcut JATS ağacını modelden bağımsız dönüştür; hedef/B/üçüncü taraf dışlamaları, tablo/MathML/caption ve kaynak sırasını uygula. Önce sentetik + mevcut development exposure, sonra 10 pilotta kaynak karşılaştırması; ana korpusa aynı kuralı uygula. TD-006 etiketlerini mevcut kanıtla pragmatik tamamla, unknownları koru.

**Dosyalar / bağımlılık:** `document_representation.py`, ilgili testler/config ve ignored türevler; S0. Parser ancak somut yeniden üretilebilir hata varsa hedefli düzeltilir.

**Kabul:** Ham ve iki kaynak JSONL hash'i değişmez. Her türev blok özgün yol/hash'e bağlanır; A alanları, zorunlu B yolları ve açık üçüncü taraf yolları temsil havuzunda yoktur. Pilotlarda B bulunmaması başarı testi sayılmaz: gerçek development/sentetik B fixture'ları ve ana iki B kaydında sabit yolun otomatik dışlandığı kontrol edilir; ana abstract okunarak yeni maske bulunmaz. Inline tail/Unicode/sayı/birim/negasyon, body dışı tablo tekilleştirme, merged hücre/dipnot ve MathML alternatifleri testlenir. En az üç pilotta (mevcutsa tablo/formül içerenler dahil) kaynak→temiz blok karşılaştırması; eksik yapı varsa açıkça rapor. 300 ana/10 pilot için dönüşüm ve warning/ready/failed sayıları eksiksiz; bilinmeyenler başarıya çevrilmez. Referans hizalaması orijinal kayda bağlı, runtime selection hedeften bağımsızdır.

### S2 — Token profili ve temsil implementasyonu

**Amaç / yöntem:** Onaylı tokenizer/encoder dosyalarıyla kaynak profili; R0–R4 ve bounded H; kaynak kimlikleriyle deterministic seçim. Ana korpusta kaynak-only uzunluk/section/table profili, pilotta hedef uzunluğu ve tanı kartları.

**Dosyalar / bağımlılık:** Aynı serializer/runner/config, tests, pyproject/uv.lock ve küçük sonuç indeksi; S1. Model download bu slice uygulama onayından sonra; şimdi yapılmadı.

**Kabul:** R0–R4 her pilotta aynı 512 üst sınırında, son tokenization sonrası sessiz kesme yok; kaynak pasajları tekrar çalıştırmada aynı. R3/R4 aynı aday/segmentasyon/algoritma; yalnız encoder farkı görünür. Hedef alanını değiştiren/permutasyon yapan negatif testte seçim/temsil değişmez; yasak yollar geri giremez. Overlong cümle, eksik bölüm, boş/çok uzun tablo ve bütçe testleri; hedeften bağımsız ana profilinde n/payda ve tokenizer revision var. Seçici maliyeti generation maliyetinden ayrı. Hiyerarşi hiçbir chunkı sessiz kaybetmez; aşan kayıt açık not_feasible. Kod ve bağımlılıklar tek lock ile yerel CPU kontrolünden geçer; GPU fizibilitesi henüz iddia edilmez.

### S3 — Gerçek Colab üretimi ve eğitim çalışabilirliği

**Amaç / yöntem:** Tek notebookla önce çekirdek FLAN R0/R1, ardından aynı pilotlarda kalan kısa kollar ve Qwen L0/L1; üç makalede native uzun/hiyerarşi. Teknik full-FT/LoRA ve native optimizer smoke; parametre taraması yok. Bütçe içinde rutin alt koşullarda ayrıca onay bekleme; tavan veya gerçek erişim/altyapı engelinde dur.

**Dosyalar / bağımlılık:** `004_representation_pilot.ipynb`, runner/tests/config, uv.lock ve run kayıtları; S2. Araştırmacının gerçek Colab runtime'ı gereklidir.

**Kabul:** En az 10 pilot×2 FLAN koşulunda 20 gerçek çıktı, aynı 10 pilotta büyük model L0/L1 çıktıları veya büyük model kolunu açık eksik bırakan gerçek blocker; yalnız model yükleme başarı sayılmaz. Tamamlanan kolların her PMID/config'inde output veya açık hata satırı, GPU/runtime/env, gerçek süre/VRAM/token/download/call sayısı ve artifact hash var. FLAN full-FT/LoRA smoke finite loss, beklenen trainable/frozen ağırlık, save/load/resume ve üretimle doğrulanmış. Native modelin gerçek inference ve training-adımı sonuçları; H'de ara çağrı/final ve kapsam hesabı mevcut. CPU/sentetik ölçüm gerçek GPU yerine geçmez. OOM/fallback/partial saklanır; başarısız büyük model koşulu temiz kapanış gibi sunulmaz. Minimum gerçek üretim ve eğitim smoke teslimi yoksa plan tamamlanmış işaretlenmez; kalan kollar için ölçülmüş engel/araştırmacı kararı gerekir.

### S4 — Bulgular ve Plan 005'e deney devri

**Amaç / yöntem:** Eşleştirilmiş pilot sonuçlarını, kanıt kaybını ve Colab maliyetini birleştir; uygulanabilir R-main/R-alt, küçük/büyük model ve native/hiyerarşi rolünü gerekçeli öner. Değişen değişkenleri açık tut, kesin yöntem seçimi araştırmacı incelemesine sunulur.

**Dosyalar / bağımlılık:** Bu planın uygulama kanıtı, mevcut results registry/CLAIMS/DECISIONS/TD ve gerektiğinde Guide/Training Protocol güncel hedefli düzeltmeleri; S3. Yeni kapsamlı yöntem raporu yok.

**Kabul:** Makale bazlı eşleştirilmiş ölçüm + sayısal özet; kaynak→temsil→çıktı hata örnekleri; encoder çiftinin fayda/maliyet/negatif sonucu; uzun/hiyerarşinin toplam maliyeti; bütün gerçekleşmeyen kollar ve nedenleri. Eğitim süresi tahmini ölçülen warm-up/step/checkpoint maliyeti ve group-aware train/validation boyut varsayımıyla aralık olarak verilir; 45 ana eğitim + ayrıca HPO/early stop/seed/inference maliyeti dikkate alınır, 10 step'ten kesin epoch saati üretilmez. D-006 açılmaz, ana hedefler/test sonuçlarıyla seçim yapılmaz. Grouped CV için aile bilgisi, seçici train-fold fit kuralı, final target/generation sınırları, factuality/MiniCheck ve ana HPO planı devirde açık kalır. Plan 005 henüz başlamaz.

### Test yaklaşımı / kontrol komutları

Uygulamada mevcut unittest paketine hedefli yapısal testler eklenir; sahte `str(dict)` kontrolleri yerine yollar/bileşenler/token dizileri ve negatif hedef izolasyonu assertionları. Offline CPU kontrolleri, lisanslı/development fixture kaynak karşılaştırmaları ve gerçek GPU smoke ayrı raporlanır. Parser değişmedikçe her matris satırında tüm eski XML regresyonu tekrar çalıştırılmaz; kod değişikliği sonunda ilgili ve tam test paketi yeterlidir.

Planlanan komutlar: `uv run --locked --group pilot --python 3.12 python -m unittest discover -s tests -v`; `uv run --locked --group pilot --python 3.12 python -m src.document_representation --config configs/plan004_representation_pilot.json --check`; Colab'da `uv run --locked --group pilot --python 3.12 python -m src.representation_pilot --config configs/plan004_representation_pilot.json --stage pilot`. CLI mevcut; ilk iki kontrol yerelde çalıştırıldı, GPU pilot komutu yalnız Colab içindir ve henüz çalıştırılmadı. Git test executable gerektiriyorsa mevcut `BIOMED_TEST_GIT` yöntemi kullanılır, skip gerekçesi gizlenmez.

## Dal ve yetki kuralları

- Use a dedicated branch from updated main for every execution plan.
- Merge completed plans only after researcher approval.
- Follow the branch policy in docs/AGENT_WORKFLOW.md.
- Taslak hazırlığında branch/commit/push yapılmadı. Uygulama onayıyla güncel main → yukarıdaki plan dalı; rutin selective stage/commit/push ve stage incelemesi D-007/Workflow §7 ile. Araştırmacının Git yazarlığı değişmez; AI co-author/collaborator eklenmez. Merge yalnız açık kapanış onayıyla.
- S0–S4 arasında her küçük iş için ayrı onay kapısı yok; kapsam/bütçe/erişim veya bilimsel tasarımın anlamlı değişiminde durumu araştırmacıya sun. Ham veri/target/weight/secret Git'e girmez, yeni NCBI erişimi bu planın kapsamında değildir.

## Riskler ve açık kararlar

- **Pilot bağımsızlığı / n=10:** Küçük, yılları tam kapsamayan geliştirme seti; model üstünlüğü kanıtı değildir. Ana hedefler optimize edilmez. Study-family/exposure bağları gelecekte grouped CV'ye taşınır; burada ana fold yok.
- **D-004 / öğretim üyesi konu onayı:** Açık; D-011 hastalık seçimi kapalıdır. D-006 300+10+7 kapalı; Guide/Training Protocol/Plan 003'ün tarihsel açık-N cümleleri yeni N seçimi talimatı değildir.
- **Zero-shot/adaptasyon karışımı:** Temsil kararı yalnız adaptasyonsuz ROUGE'a dayanmaz; gerekirse aynı kısa adaptasyon kontrolü pilot sınırında önerilir. 10-step smoke kalite öğrenildiğinin kanıtı değildir. Ana full-FT/LoRA üstünlüğü Plan 005'tir.
- **Donanım / erişim:** Colab tipi ve süre tahmini ölçülmedi; 7B 4-bit veya 8k başarısı garanti değil. Şimdi ücretli kaynak veya model hesabı açılmaz. Kesin revision/lisans izin sorunu varsa ilgili model kolu durur, erişim engeli aşılmaz.
- **Hedef ve bilimsel içerik kaybı:** Serializer kayıpları ölçülür; güvenilmez tablo/formül ve B/üçüncü taraf ayrımı görmezden gelinmez. Basit serialization veri dışlama veya parser yeniden tasarım projesine dönüşmez.
- **Etkilerin yorumu:** Eşit token üst sınırı eşit compute/kanıt kapsamı değildir. Domain encoder, farklı model ailesi ve context genişletme etkileri ayrı; doğal extractiveness leakage/factuality ground truth değildir.
- **Kaynak eksiği:** Xia P-049 pending; bu hipotezi doğrulanmış saymadan mevcut kaynaklarla pilot yapılabilir. Tek eksik PDF plan blokeri değildir. Yeni kapsamlı literatür taraması yok.
- **Ana deney açıkları:** Kesin R-main/R-alt ve model revisions, HPO alanı/yöntemi/bütçesi, early stopping, seed paylaşımı ve grouped split kuralları Plan 005 hazırlığında literatür + pilot maliyetiyle onaya sunulur; burada sessizce dondurulmaz.

## Uygulama kanıtı

**Hazırlık:** Main `0883fde`, başlangıç çalışma ağacı temiz. Proje belgeleri, kaynak şeması/manifesti, bootstrap ve ilgili DR/notlar incelendi; 12 mevcut kaynak notunda dar birincil kanıt ve registry bağlantısı güncellendi. Ana referans abstract'ları optimize edilmedi. Uygulama kodu, dependency değişikliği, model/tokenizer indirme, Colab koşusu, branch, commit ve push **yapılmadı**. Bu bölüm uygulama onayından sonra gerçek komut/run/artifact kanıtıyla güncellenir.

## S0–S2 teslim kanıtı — 11 Aralık 2026

**S0:** `fetch origin` ve `main...origin/main = 0/0` sonrası main `0883fde` üzerinden onaylı dal açıldı. D-018 öncelik/bütçeyi, D-011 Parkinson seçimi kapalı / öğretim üyesi onayı açık ayrımını kaydeder. Model/temsil kısa listesi korunur; kesin ana deney kararı verilmedi. Plan öncesi 12 dar birincil kaynak notu bu dalda korunur; yeni literatür araştırması yapılmadı.

**S1:** `src/document_representation.py` mevcut JATS çıktısını kullanır; parser değişmedi. 300 ana ve 10 pilot ortak temiz kaynak hazır; 7 kabul edilmiş rezerv kimliği değişmedi, rezerv geliştirme verisi yapılmadı. Ortak kaynak hazır durumu ile model-spesifik input hazır durumu ayrı alanlardır. **2 B kaynak yolu ve 7 açık üçüncü taraf bileşen yolu** dışlandı. Tüm 310 kaydın mandatory yolları ve source map kontrol edildi. Ham kaynakların **83 benzersiz response hash'i** ile iki dondurulmuş JSONL hash'i eşleşti; yazılmadılar.

Üç gerçek pilotun orijinal XML'iyle karşılaştırma: PMID 37312046, 41811427, 41618357. Toplam 24 düz paragrafta tam metin, 119 mixed-inline paragrafta sıralı özgün text/tail parçaları, 375 yapraksı tablo hücresi ve 14 figure caption kontrol edildi. Bu kapsamlı matematiksel/klinik doğruluk denetimi veya uzman anotasyonu değildir. Sentetik testler nested sections, bilimsel Unicode, fraksiyon/MathML, alternatif gösterim, body dışı tablolar, hücre spans/dipnot, paragraph içi float sırası, B sonrasındaki meşru tail ve target negatif kontrollerini kapsar. Uzun pasajlar token decode ile yeniden yazılmaz; özgün karakter aralıklarından alınır.

**S2:** Resmi model kayıtlarından yedi adayın revision/erişim/lisans bilgisi sabitlendi; BioBERT'in eksik kart lisansı resmi DMIS Apache 2.0 metni/hash'iyle desteklendi. Beş tokenizer/metadata paketi ve yalnız BERT/BioBERT encoder ağırlıkları yerelde edinildi: **889.338.532 bayt** rezerv edilmiş asset indirmesi; cache tekrarında yeni dosya indirme yok. İki encoder aynı sözlük, aday pasajlar, masked mean pooling, centroid/MMR 0.7 ve aynı generator bütçesiyle kullanıldı. 10 pilot × R0–R4 = **50 gerçek CPU temsil girdisi**, tamamı **511–512 token**. Bu üretici abstract çıktısı veya model kalitesi sonucu değildir. Cache ile offline tekrar doğrulandı; kaynak ve implementation hash'leri `data/processed/plan004/preparation.json` içindedir.

Hedefsiz tüm kaynak profili: ana 300 makalede FLAN/LongT5 token medyanı **12.867,5**, Qwen medyanı **11.498**; pilot medyanları **14.410,5 / 12.871,5**. Bunlar tablo/caption gösterimini de içeren ortak temiz kaynak tokenlarıdır; literatürdeki farklı preprocessing sayılarıyla eşdeğer değildir. Yalnız pilot referansları tokenize edildi: FLAN ile **347–770**, medyan **462,5 token**. 150/300 output koşulları gerçek GPU koşusunda ayrı değerlendirilecek; v4 ana uzunluk deneyleri korunur. Ana abstractlar seçim/optimizasyon için kullanılmadı.

Araştırma türü: ana 300 içinde mevcut QC'den 64 etiket korunup Methods ipuçlarıyla 140 **geçici** etiket eklendi; 96 unknown. Dağılım 120 clinical, 71 preclinical_basic, 12 computational, 1 mixed, 96 unknown; bunlar uzman denetimli prevalans değildir. Pilotta 2 eski +5 geçici etiket, 3 unknown; rezervler yeniden incelenmedi. TD-006 açık kalır.

**Sınırlılıklar:** 310 kaynakta 1.379 kaynak konumlu karmaşık MathML gösterim uyarısı, 30 render edilmemiş TeX gösterimi ve 8 makinece okunur hücresi olmayan tablo var. Bunlar article sayısı veya yeni parser karantinası değildir. Ham kaynak değişmez; basit matematik ve metinsel tablo içeriği desteklenir, ileri MathML semantiği/OCR çözülmüş gösterilmez (TD-005). Caption/gösterim desteklenmesi görüntünün okunduğu anlamına gelmez. Eski genel Summary/C/D sinyalleri nedeniyle doğal bilimsel cümleler silinmedi.

**Çalıştırılan kontroller:** Python 3.12.13, torch 2.8.0+cpu, transformers 4.57.6; yerel CUDA yok. `.venv-pilot/Scripts/python -m unittest discover -s tests -v` (BIOMED_TEST_GIT tanımlı) → **95 test geçti, skip yok**. `compileall`, `uv lock --check --offline`, `uv pip check` ve kaynak hash/ID kontrolü geçti. Mevcut bootstrap testleri korunur; yeni notebook AST/fingerprint/boş-output kontrolü geçti. Generation/HTTP erişim reddi, byte/disk/GPU zamanı/cache limitleri kodda testlidir; gerçek GPU üzerinde doğrulandığı iddia edilmez.

**Colab teslimi:** `notebooks/004_representation_pilot.ipynb`, `src/representation_pilot.py`, `src/pilot_resources.py`; mevcut bootstrap üzerinden tek bilimsel notebook. **S3 not_run**, generation **0**, gözlenen GPU saniyesi **0**. Runner P1→P2→P3→P4 sırasındadır; ara/warm-up/teknik çağrılar aynı sayaçta. LED yalnız teknik LongT5 fallback; erişim reddi fallback ile aşılmaz. Her warm-up yeniden başlatmada da sayılır; tahminler task/config/model kimliğiyle tekrar kullanılabilir. Açık GPU intervaliyle kesilen koşuda bilinmeyen süre muhafazakâr bütçe rezervi olarak ayrıca gösterilir, gözlenen GPU süresi diye sunulmaz.

Yerel `data/processed/plan004/plan004-colab-input.zip` yaklaşık **4,73 MiB**; kesin boyut/hash config'te. Drive proje klasöründe `artifacts/plan004/` altına **bu tek ZIP** yüklenir. Notebook'a aynı commit SHA ve Drive proje yolu girilir, GPU runtime'da hücreler sırayla çalıştırılır. Ham XML/Plan 003 dosyaları veya encoder ağırlıklarını ayrıca taşımak gerekmez. Sonuçlar Drive `artifacts/plan004/pilot-delivery/` altında, son hücreden `plan004-delivery.zip` olarak alınır. Bütçe ledger'ı silinmez/sıfırlanmaz; kısmi sonuçlar da korunur. Drive aktarımı ve Colab koşusu bu yerel teslimde gerçekleşmedi. P1/P2 eksik kalırsa gerçek stop nedeni ve eksik görevler raporlanır; yeni bütçe kendiliğinden verilmez.

**Kalan:** Gerçek Colab yükleme/4-bit/GPU bellek ve süre doğrulaması, full-FT/LoRA/native optimizer smoke, üretimler ve 150/300 tanısı S3'tedir; S4 yöntem kararı ve Plan 005 henüz başlamadı. Ana kaynaklar/7 rezerv ve aile/exposure izolasyonu değişmedi. D-004 ve öğretim üyesi konu onayı açık.

## S3 öncesi çalıştırılabilirlik düzeltmeleri — 11 Aralık 2026

Hedefli Colab çalışabilirlik incelemesinde gerçek koşuyu engelleyen sorunlar düzeltildi; bilimsel tasarım, config, temsil algoritmaları, Plan 003 kaynakları ve input ZIP'i (hash aynı) değişmedi.

- **Engel:** Notebook ön kontrolü Plan 000'dan kalma CPU koşulu nedeniyle her GPU runtime'ı reddediyordu; artık GPU zorunlu, CPU reddedilir.
- **Kesinti sonrası devam:** Drive'daki kilit önceki VM'den/ölü süreçten kalmışsa `stale_locks.jsonl`'a arşivlenip devralınır, canlı kilit reddedilir. Kapanmamış GPU aralığı oturumlar arası boş süre yerine son heartbeat'e kadar gözlenen süre + en çok 900 sn gözlenmemiş pay olarak sayılır. Önceki oturumda doğrulanmış bir dosyanın kaybolan geçici diske yeniden indirilmesi yeni model dosyası sayılmaz; ayrı `repeat_asset_bytes` sayacında, aynı tavan ve disk kontrolüyle tutulur. Tamamlanan gruplar model yüklemeden atlanır.
- **Gruplar:** `--groups` / notebook `RUN_GROUPS` ile `flan,smoke,qwen,native,p3,biobart` ayrı çalışır; P3/P4, P1 ve P2 bitmeden çalışmaz. Qwen CUDA OOM'u ölçülmüş büyük model blocker'ı olarak kaydedilir; 1.5B/8k ikamesi yapılmaz. LED fallback devamda sabit kalır.
- **Diğer:** Büyük shard indirmede bağlantı kopmasına bir retry (deneme bütçeden düşer); uv cache–venv hard link'leri disk tavanında bir kez sayılır; checkpoint generation varsayılanları (ör. Qwen `repetition_penalty`) kayda geçer. Runner/resource düzeltmeleri için hazırlık–çalışma hash'leri kaydedilir; `document_representation.py` ve `uv.lock` birebir eşleşmek zorundadır. Her oturumun çıktısı Drive `pilot-delivery/logs/` altına yazılır; `plan004-share.zip` hata durumunda da paylaşılacak dosyadır.

**Kontroller:** `.venv-pilot` (Python 3.12, torch 2.8.0+cpu) ile tam paket **102 test geçti, skip yok**; `compileall` ve `uv lock --check --offline` geçti. Gerçek hazırlanmış veriyle CPU ön kontrolü: Pilot başlatma ve artifact hash'leri geçti; Qwen L0 471–564 / L1 ≤4.096, LongT5 kısa ≤512 / geniş ≤4.096, P3 1024 girdileri sınırda; hiyerarşi yaprakları 21/35/48 olduğundan 24 tavanıyla yalnız en kısa makale H için uygundur, diğer ikisi planın kuralı gereği `not_feasible` kaydı alır. GPU koşusu yapılmadı; **S3 not_run**. Colab notebook'u bu bölümü içeren commit'ten açılır; `424f325` bağlantısı GPU ön kontrolü nedeniyle kullanılmaz. Input ZIP ve hash'i aynıdır.

## S3 ilk gerçek Colab koşusu: P1 FLAN + smoke — 11 Aralık 2026

**Koşu:** Araştırmacının Colab'ı, Tesla T4 15 GiB, sürücü 580.82.07, torch 2.8.0+cu126, Python 3.12.3, kod `8c9dd56`; `RUN_GROUPS=flan,smoke`, üç oturum (ilki form değerindeki tırnaklar nedeniyle runner başlamadan argüman hatası; ikincisi LoRA sırasında dış kesme, `interrupted_resumable`; üçüncüsü başarılı). Teslim Drive `artifacts/plan004/pilot-delivery/`, yerel ignored kopya `runs/plan004/pilot-delivery/`; `run.json` `b09271b6…`, `predictions.jsonl` `232d3a4e…`. Küçük indeks `results/registry.csv`.

**Teknik doğrulama:** Config, preparation, input ZIP ve commit blob hash'leri eşleşti; FLAN revision config ile aynı, Colab'da indirilen ağırlık resmi LFS hash'iyle aynı. 10 pilot × R0–R4 = 50/50 çıktı, mükerrer/eksik/kısmi/boş yok; her girdi hazırlanmış hedef-kör temsilin token dizisi ve pasaj listesiyle birebir, 511–512 token. Seçili pasajlar body (708), floats-group (12) ve bir appendix figure caption'ından (back/app-group; S1 kuralı ana makale figürlerini kapsar, hedef alanı değil); front/abstract/referans yolu yok. 3/50 çıktı 150 token tavanında EOS'suz ve tekrar döngülü (`37229140:R3`, `38732120:R4`, `39337061:R4`), `possible_truncation` ile işaretli; diğer 47 EOS ile bitti, üretim medyanı 35 token (pilot referans medyanı 462). Full-FT: 247.577.856 eğitilebilir parametre, loss 3,97→2,45 sonlu, ağırlık değişti, save/load/resume geçti. LoRA (r=8, q/v): 884.736 = 72 modül × 2×768×8, taban dondurulmuş; ilk loss full-FT ile aynı (B=0 kimlik kontrolü), 3,97→3,20 sonlu, adapter save/reload geçti. Bunlar mühendislik smoke'udur; görev öğrenimi değildir. Ölçülen: üretim 0,41–4,37 sn (medyan 1,00), tepe 1,22 GB; full-FT eğitim tepesi 8,18 GB, checkpoint 2,97 GB; LoRA 2,30 GB, 1,00 GB. Bütçe: 53/200 çağrı, **362,2 sn gözlenen** GPU süresi (kurulum dahil), **0 sn tahmini kesinti payı**, 1,88/26,8 GB indirme, tekrar indirme 0.

**Düzeltme:** Önceki oturumun durma alanı sonraki başarılı oturumun üst düzey `run.json` kaydında kalıyordu; artık her oturum kendi durum/durma kaydını tutar, eski atfedilmemiş durma ayrı alanda korunur. Her model yüklemesi ayrı kaydedilir; indirme/doğrulama ile GPU'ya yükleme süresi ayrılır (ilk FLAN yüklemesinin süresi eski kodda üzerine yazıldı, geri üretilmedi). Notebook değişmedi. 103 test geçti. **S3 tamamlanmadı:** qwen, native, p3 ve biobart grupları bekliyor.

## S3 ikinci Colab koşusu: Qwen + LongT5 — 11 Aralık 2026

**Koşu:** Tesla T4, kod `2f61737`, `RUN_GROUPS=qwen,native`, tek oturum, temiz bitiş. Önceki 53 çıktı satırı bayt düzeyinde korunmuş, smoke kayıtları aynı; config/preparation/kod hash'leri ve 8 LFS indirmesi resmi envanterle eşleşti. `run.json` hash'i registry'de.

**Qwen 7B (NF4, fp16 compute):** İlk yükleme 244,6 sn (15,24 GB indirme+doğrulama 166,3 sn, GPU'ya yükleme 78,3 sn), 5,56 GB. Warm-up ve `37941369:L0` (543 token, R1 ile aynı pasajlar) 29,8–30,9 sn, tepe 6,19 GB; ikisi de 150 token tavanında EOS'suz. İlk L1 (4.096 token, 4 beam) çağrısında **CUDA OOM**: 13,55 GiB ayrılmışken 7,00 GiB istendi (4 beam × 28 head × 4.096² fp32 dikkat matrisi boyutuyla aynı). Bu T4'te ölçülmüş L1 blocker'ıdır; çağrı bütçeden düşüldü (63 çağrı / 62 satır). Eski döngü L0 ve L1'i pilot sırasıyla iç içe denediği için OOM kalan 9 L0'ı da denemeden bitirdi.

**LongT5 (fp32):** Fallback yok. Yükleme 17,5 sn. Kısa girdiler (511–512 token, R1 pasajları) 2,7–3,5 sn, tepe 1,40 GB, EOS ile bitti; geniş girdiler (4.095–4.096 token, R1 pasajlarını koruyor) 5,1–5,6 sn, tepe 2,56 GB, üçü de tavanda. 4.096 token girdi / 461 hedef ile bir gerçek optimizer adımı: loss 3,28, gradyanlar sonlu, 2,8 sn, tepe 5,58 GB (ayrılmış 7,11 GB). 8k probe runner'da yok; planda koşullu ("uygunsa"). Mühendislik ölçümüdür.

**Düzeltme:** Qwen önce bütün L0'ları, sonra L1'leri dener; OOM aşamasıyla (`stage`) ve GPU belleğiyle kaydedilir. Aynı ya da daha küçük GPU'da bloke olmuş L1 yeniden denenmez; eski blocker kaydı L1 olarak okunur. Daha büyük GPU'da L1 denenir ve başarıda blocker kalkar. Bütün L0 + bloke L1 durumunda grup yeniden yüklenmez; P1 blocker'ı silinmeden "blocker kaydıyla tamam" kalır. 105 test geçti.

**Bütçe (gözlenen / tahmini kesinti payı):** 839,6 sn / 0 sn; 63/200 çağrı; yeni indirme 18,12/26,84 GB; tekrar indirme 3,2 MB (yeni VM'de FLAN tokenizer'ı). Tekrar sayacı bir Qwen yeniden indirmesine daha yeter; ikinci bir tekrar tavanı aşar. **S3 tamamlanmadı:** Qwen L0 (9), L1 kararı, P3 ve P4 bekliyor.

## D-018 bütçe değişikliği ve son koşu hazırlığı — 12 Aralık 2026

Araştırmacı onayıyla generation tavanı 300, hiyerarşi yaprak tavanı 48; makale başına 59 ve toplam 127 hiyerarşi çağrısı ölçülmüş yapraklardan türetildi (D-018). Hiyerarşi her makale için gerçek yaprak sayısından kalan en kötü çağrı ihtiyacını ayırır; sınır aşılırsa `not_feasible`/`bounded_incomplete` yazar, tam kaynak tamamlanınca `complete_full_source` kaydeder, chunk atmaz. Gerçek FLAN tokenizer'ı ve en kötü 63 token ara özetle CPU simülasyonunda üç makale de 25/41/55 çağrı, 3 seviyede tam kaynakla tamamlandı; her prompt ≤512 token. Config hash'i `fa5714d0…`; `config_lineage` önceki `b05b224b…` hash'ini yeniden üretir ve run kaydına `config_history` yazılır. Gerçek teslim kopyasında 62 satır geçerli kaldı. 107 test geçti. Notebook metni 300 çağrıya güncellendi. **S3 tamamlanmadı.**

## S3 üçüncü Colab koşusu (L4) ve nihai teknik doğrulama — 12 Aralık 2026

**Koşu:** NVIDIA L4 23 GiB, kod `1429749`, `RUN_GROUPS=qwen,p3,biobart`, tek oturum, `exit_code=0`. Kümülatif teslim: 4 runner oturumu + 1 argüman hatası; `run.json` `370fe473…`, `predictions.jsonl` `49d5e24c…`, `plan004-share.zip` `1f45a6f1…` (Drive `artifacts/plan004/pilot-delivery/`, yerel ignored kopya). Ham dosyalar değiştirilmedi; doğrulama salt okunurdur.

**Bütünlük:** 213 satır, mükerrer/boş/`partial_stop` yok; 214. çağrı T4'teki L1 OOM denemesi. İlk 53 satır ilk koşunun doğrulanmış hash'iyle (`232d3a4e…`) bayt düzeyinde aynı; 54–62. satırlar oturum-3 loguyla birebir ve L4 oturumundan önce; yeni 151 satır L4 oturumu içinde. Smoke/LongT5 kayıtları (loss 2,4512 / 3,1965 / 3,2804, checkpoint/adapter hash'leri) aynı. Config `fa5714d0…` canlı config'le, `config_lineage` önceki `b05b224b…` hash'ini yeniden üretiyor; `config_history` değişikliği 62 satır üzerinde kaydetmiş. Preparation hash'i, `1429749` commit'inin dört implementation blob'u, dört model revision'ı ve 8 LFS indirmesinin resmi envanter hash'i eşleşti (BioBART için yerel envanter yok; dosya hash'leri ledger'da).

**Qwen 7B NF4:** L0 10/10 (1 T4, 9 L4), L1 10/10 (L4); T4 OOM'u L4'te çözüldü, blocker kalktı, 4 beam/model/context değişmedi. L0 girdileri 471–564 token ve 10 pilotun hepsinde R1 pasajlarıyla birebir; L1 4.092–4.096 token, R1 pasajlarının tamamını korur, kaynak sırasıyla 62–110 ek pasaj. Ölçüm: L0 T4 29,8 sn / L4 20,3–20,6 sn (medyan 20,5), tepe 6,07–6,19 GB; L1 L4 27,6–27,7 sn, tepe 8,85 GB (ayrılmış 10,25 GB). Aynı warm-up girdisi T4 ve L4'te aynı metni üretti. 20 çıktının tamamı 150 token tavanında EOS'suz (`possible_truncation`); 18'i "**Abstract**" başlığıyla başlıyor; tekrarlanan trigram oranı ≤0,058. Yükleme: T4 244,6 sn (indirme+doğrulama 166,3), L4 151,9 sn (129,7). Not: T4 OOM ayrıntısı (7,00 GiB istek) `run.json`'dan başarı sonrası kalktı; bu planda ve oturum-3 logunda korunur.

**Hiyerarşi (FLAN, üç pilot):** Üçü de `complete_full_source`, 3 seviye (yaprak → bir reduce → final). Yaprak/reduce/final: 21/2/1 = 24 çağrı (sınır 26), 35/4/1 = 40 (42), 48/5/1 = 54 (59); toplam 118/127. Yerelde aynı FLAN tokenizer'ıyla bütün yaprak, reduce ve final girdileri token düzeyinde yeniden üretildi (input hash eşleşmesi); yaprak pasaj kimlikleri sırasıyla makalenin 210/322/553 pasajının tamamı, tekrar yok, sessiz chunk kaybı yok. En büyük girdi 512 token. Benzersiz kaynak tokenı 9.627/16.135/22.661; işlenen toplam girdi 54.560, çıktı 5.733 token, 120,9 sn (22,2/42,7/55,9), tepe 1,18 GB. Karşılaştırma için R1 tek geçiş 511–512 token ve pasajların %12,9/%9,0/%3,8'i, 0,6–1,35 sn. 115 ara özetin 43'ü 64 token tavanında EOS'suz; `41618357:H:final` 150 tavanında EOS'suz. Ara özet kesilmesi kapsam kaybı değil, S4'te incelenecek içerik kaybı riskidir.

**1024 / 150–300 / BioBART:** 1024 koşulu 6/6, girdiler 1.023–1.024, hepsi EOS ile bitti. R0'da 512 pasajları 1024'ün alt kümesi; R1'de değil, çünkü seçim bütçeyle yeniden yapılıyor (iki faktör birlikte değişir). 300 tavanı iki pilotta (37312046, 41811427; 150'de tavana ulaşan R1 olmadığından üç pilotun ilk ikisi) R1-150 ile aynı girdiyi kullandı ve **aynı metni** üretti (48/24 token, EOS); tavan bu iki pilotta bağlayıcı değildi. BioBART-base 3/3 + warm-up: 462–514 token girdi, 1,25–1,27 sn, 0,68 GB. Çıktılar prompt dahil girdinin kopyasına yakın; satır sonları NBSP dizilerine dönüşmüş. 149 token + checkpoint'in `forced_eos_token_id`'si nedeniyle `ended_with_eos=true` görünür, fiilen 150 tavanında kesiktir; `possible_truncation=false` bu satırlarda yorumlanmamalı. Kod değişmedi.

**Kümülatif bütçe (D-018, 300 çağrı):**

| Kalem | Kullanım | Tavan |
|---|---|---|
| GPU süresi (kurulum dahil) | **1.912,5 sn gözlenen** (T4 839,6 + L4 1.072,9); tahmini kesinti payı **0** | 14.400 sn (%13,3) |
| Generation çağrısı | **214**: P1 76 (1 başarısız OOM dahil), P2 7, P3 127, P4 4. Bunların 6'sı warm-up, 115'i ara özet | 300 |
| Hiyerarşi çağrısı | 118 | 127 |
| Yeni indirme | 18.398.685.872 B | 26.843.545.600 B (%68,5) |
| Tekrar indirme | 16.239.621.584 B (yeni VM'lerde Qwen + FLAN) | 26.843.545.600 B (%60,5) |

Tepe VRAM: T4'te full-FT eğitimi 8,18 GB (ayrılmış 8,81), L4'te Qwen L1 8,85 GB (10,25). Disk: tavan yazma öncesi kontrollerle uygulandı, hiç durdurmadı; tepe disk ve sistem RAM'i runner tarafından ölçülmedi.

**S3 kabul kontrolü:** FLAN R0–R4 50/50; Qwen L0/L1 20/20; full-FT/LoRA smoke (finite loss, trainable/frozen, save/load/resume, üretim) geçti; LongT5 6 inference + 4.096 token optimizer adımı; hiyerarşide ara/final çağrılar ve kapsam hesabı; 1024 duyarlılığı, 150/300 ve BioBART tamam. Her PMID/config'te çıktı, GPU/env, süre/VRAM/token/indirme/çağrı ve artifact hash'i var; OOM geçmişi saklı.

Çalıştırılmayanlar kapanış engeli değildir:
- LongT5 8k probe: planda koşullu ("uygunsa").
- LED / Qwen 1.5B: koşullu fallback; gerek kalmadı.

Ölçülmeyen alanlar da engel değildir; yeniden koşu gerekmez:
- Sistem RAM ve tepe disk.
- İlk FLAN yükleme süresi.

**S3 tamamlandı; S4 bilimsel değerlendirmesine hazır.** Bilimsel karşılaştırma, ROUGE yorumu, factuality ve Plan 005 seçimi S4'tedir. Plan 004 kapanmadı.

## Tarihsel S0–S2 kontrolleri

**Kesinti sonrası S0–S2 yeniden doğrulama / 11 Aralık 2026:** 95 test tekrar geçti; `uv lock --check --offline` ve pilot ortamının dependency kontrolü geçti. Kaynaklardan salt okunur yeniden hesaplanan 300 ana +10 pilot temiz kayıt mevcut artifact'lerle eşleşti; 83 ham response hash'i, 2 B/7 üçüncü taraf dışlaması ve 300/10/7 ayrımı korundu. 50 temsil cached encoder sıralaması ve input/model-revision imzalarıyla yeniden hesaplandı (511–512 token); encoder inference tekrar yapılmadı. 29 asset dosyasının hash'i, 930 token-profile kaydı, sonuç indeksi/provenance ve ZIP CRC/tüm üyelerinin diskle eşitliği doğrulandı. Yeni model/veri indirme, training/GPU koşusu veya veri artifact'inde değişiklik yok; S3 hâlâ not_run. Yalnız bu doğrulama notu eklenmiştir; `424f325` Colab bağlantısı ve config'teki mevcut ZIP hash'i geçerlidir.

**Git teslimi:** S0–S2 kod/config/notebook ve 12 kaynak notu `a3e65b0` ile plan dalında kaydedildi. Commit'teki source/uv.lock blob hash'leri gerçek CPU hazırlık artifact'indeki implementation hash'leriyle eşleşti. Küçük CPU sonuç indeksi `results/registry.csv` içindedir; execution-base `0883fde`, çalışma ağacı o sırada değişikti ve sonradan yakalanan code commit'i ayrıca kayıtlıdır. Bu CPU girdileri GPU/özetleme metrikleri değildir. Aktif dal push edilir; main'e merge yapılmaz. S3 gerçek sonuç beklemeye devam eder.

## S4 — Pilot kanıtı ve deney devri · 12 Aralık 2026

**Kapsam.** S3 teknik teslimi araştırmacı tarafından kabul edildi. S4 analizi `0c61bf2`, S3 kaydı `e0e31bd`. On bağımsız pilot makalede keşifsel, eşleştirilmiş değerlendirme. Aynı PMID tekrarları bağımsız gözlem sayılmadı. 214 deneme içindeki tek T4 OOM için tahmin yok. 213 satırdan 6 warm-up, 2 eğitim debug ve 115 H ara üretimi çıkarılınca **90 nihai metin** kalıyor. Kesilmişler dahil. Ana 300 hedef, rezerv, yeni inference, eğitim ve fold yok.

**Yeniden üretim.** Yerel hazırlık, tokenizer cache ve S3 teslimi korunarak kilitli pilot ortamında `python -m src.pilot_analysis`. S3 config geçmişinde 62. satırdan sonra yalnız D-018 sınır değişimi var. Run/prediction, config ve hazırlık hash'leri, pilot rol/ID, ortak pasajlar, tokenizer erişimi olan modellerin son girdi hash'leri ve 20 XML dayanağı kontrol edildi. BioBART kaynak tarafı runner'ın R1 metninden yeniden kuruldu, tokenizer cache'i olmadığı için token hash'i ve referans token sayımı tekrarlanmadı. R0'da son pasajın erişilmeyen kısmı ofsetle ayrıldı. S3 günlüğü ve kayıtlar salt okunur. 111 test, uv lock ve bağımlılık kontrolü geçti.

[Sonuçlar](../../../results/plan004/) içinde `pred_metrics.csv` PMID × kol, `summary.csv` makro ortalama, medyan, örneklem SD, min ve maks (tek gözlem SD'si boş), `paired.csv` aynı PMID üzerinde ilk kol eksi karşılaştırıcı ve kazanma/beraberlik/kaybetme. `selection.csv` üretimden bağımsız seçimler, `length.csv` eşit kelime önekleri, `hierarchy.csv` ara maliyet ve tam kaynakla örtüşme. `units.csv` ve `claims.csv` gözleme dayalı değerlendirme girdileri, diğerleri kodla yeniden hesaplanır. Boş değer uygulanamaz veya ölçülemedi anlamındadır.

### Örtüşme, uzunluk ve aynı makalede değişim

`rouge-score==0.1.2` ile etiketleri korunmuş yapılandırılmış referansa karşı ham metin. Küçük harf, ASCII [a-z0-9] dışı ayraç, üç karakterden uzun tokenlarda NLTK Porter stemming. Noktalama, eksi işareti, Yunan harfi ve ondalık ayraç anlamı korunmayabilir. R1/R2 n-gram, L tüm özet LCS, cümle birleşimli Lsum yok. P/R/F ayrı hesaplandı. 90 × 3 F1 kayıtla 1e-10 içinde aynı. P-021 Tablo 1–2 gereği başka paketle özdeşlik varsayılmadı. Aşağıdaki oranlar 0–1, kelime boşlukla ayrılan birim, uzunluk oranı makale oranlarının ortalaması.

| Kol | n | R-1 / R-2 / L F1 | L P / R | kelime | çıktı/ref | tavan | L farkı ve G/B/M |
|---|---:|---|---|---:|---:|---:|---|
| FLAN R0 |10|.093/.040/.068|.608/.036|15.5|.060|0|baz|
| R1 |10|.127/.037/.083|.469/.047|26.5|.108|0|R0 +.0153 5/0/5|
| R2 |10|.125/.035/.083|.516/.048|27.1|.112|0|R1 −.0003 6/0/4|
| R3 |10|.101/.024/.072|.456/.041|25.8|.102|1|R1 −.0110 3/0/7|
| R4 |10|.113/.026/.086|.501/.050|32.2|.123|2|R3 +.0135 4/0/6|
| Qwen L0 |10|.251/.081/.151|.298/.102|90.2|.344|10|R1 +.0674 9/0/1|
| Qwen L1 |10|.313/.131/.180|.365/.121|88.9|.340|10|L0 +.0298 6/0/4|
| LongT5 kısa |3|.137/.028/.077|.284/.044|44.0|.151|0|baz|
| LongT5 uzun |3|.148/.043/.105|.299/.064|55.0|.191|3|kısa +.0282 2/0/1|
| FLAN H final |3|.186/.054/.110|.316/.068|54.0|.193|1|R1 +.0363 2/0/1|
| R0 1024 |3|.066/.020/.045|.522/.024|14.0|.047|0|R0 −.0047 0/0/3|
| R1 1024 |3|.093/.031/.062|.523/.033|19.0|.064|0|R1 −.0117 2/0/1|
| R1 300 |2|.119/.043/.076|.524/.042|20.0|.078|0|R1 aynı iki metin|
| BioBART |3|.185/.041/.100|.256/.062|72.7|.252|3|R1 +.0258 3/0/0|

- **Sayım düzeltmesi.** On referansta FLAN medyanı **454,5** (448 ve 461 ortası, 347–770), Qwen 433,5 ve ortak kelime 256,5. Önceki 462/462,5 ifadesi preparation içindeki on sayı ve tekrar sayımla uyuşmuyor. FLAN 50 çıktıda decoder başlangıcı hariç 35, dahil 36. Seq2seq max_length başlangıcı içerir, Qwen max_new_tokens içermez. R1 150/300 her ikisinde EOS ile 48 ve 24 yeni token. Bu deney Qwen veya adapte modelde geniş tavanı sınamadı.
- 90 finalin 30'u tavanda. 27 EOS'suz, üç BioBART zorlanmış EOS ayarıyla sınırda. 28 metinde son noktalama yok (Qwen 18/20), bu yalnız yaklaşık belirti. Yarım sayı ve kelimeler ayrıca gözlendi. Ara aşamada 45/115 tavanda, ikisi tam sınırda EOS, **43 EOS'suz**. Qwen 18 başlığı kaldırılınca L0/L1 L-F1 .1508/.1808. Kesilmeyi geri almaz.
- Kol içi kelime–L Pearson r (n=10) R0–R4 .68/.89/.91/.94/.75, L0/L1 .22/.02. P-062 Tablo 1 uzunluk duyarlılığına gerekçe sağlar. Başlığı kaldırıp ikili kısa çıktının kelime sayısına iki metni de indirince L0−R1 +.0674'ten −.0113'e, R1−R0 +.0153'ten −.0061'e ve L1−L0 +.0298'den +.0372'ye değişti. Sıra ve içerik de değişir. Bu yapay kırpma nedensel düzeltme veya yeni decoding değildir. L0 ve R1 pasajları aynı olsa da mimari, tokenizer, prompt, ön eğitim, instruction tuning, NF4 ve decoding farklı. L1 aynı Qwen'de R1 üstüne kaynak başından ekler, kapsam ve konum birlikte değişir. R1 1024'te kotalar yeniden seçilir, 512'nin üst kümesi garanti değil.

### Kanıt nerede kayboluyor?

Üretim metinlerini açmadan önce pilot referansları ve gövde üzerinden bir yöntem/örneklem ve bir sonuç seçildi. Önceki teknik özet biliniyordu, kör uzman çalışması yapılmadı. `units.csv` sıfır tabanlı temiz blok → source_node_path → PMCID/ham XML bağlantısını kullanır. 20/20 için kaynak ve temiz metin desteği görüldü. XML hash, makale ID ve blok sözcük örtüşmesi otomatik destek kontrolüdür, anlamsal değerlendirme agent yorumudur. Dahil edilen anlam tanınabilir olmalı. Yalnız ilgili kelime, farklı bir çalışma, yönsüz ilişki veya eksik koşul yeterli sayılmadı. Örneğin 37547135'te yüksek DII ile PD birlikteliği yönü yeterli, nedensellik veya düzeltilmiş etki iddiası aranmadı. Bu örnekler tüm önemli bulguları kapsamaz.

`m/r` girdi yöntem/sonuç desteği, büyük harf aynı bilginin doğru aktarımı, tire ikisi de yok. Bir birimin aktarımı metnin kalanını doğrulamaz. `retention.csv` girdide bulunan / kaynakta doğrulanan, doğru taşınan / girdide bulunan (sıfır paydada boş), doğru taşınan / kaynakta doğrulanan değerlerini verir. Bunlar yerel kontrol sayımlarıdır.

| Kol | Girdide yöntem + sonuç | Doğru aktarım / görülen | Uçtan uca | İlk çeyrekteki pasaj payı | I/M/R/D kelime % |
|---|---:|---:|---:|---:|---|
| R0 |1+0|0/1|0/20|100%|100/0/0/0|
| R1 |9+2|5/11|5/20|48%|13/27/39/21|
| R2 |6+4|4/10|4/20|32%|13/9/45/25|
| R3 |8+4|4/12|4/20|30%|5/30/42/16|
| R4 |6+4|3/10|3/20|33%|15/26/35/21|
| L0 |9+2|6/11|6/20|R1|R1|
| L1 |10+6|3/16|3/20|—|—|

- R0–R4 ortalama kaynak token payı %3,66–3,67. Pasaj payı sırasıyla %4,0/10,3/2,9/3,4/3,4. R1 daha fazla kısa parça ve başlık alıyor. Bölümler mevcut heuristikle, kalan pay diğer. R2'nin sayısal sonuç ipuçları ortalama 5,5, R1'in 2,4. R2'de tekrarlı üçlü payı %11,9, R1'de %2,9. Sayılar ve örneklem kalıpları tablo işaretlerini veya atıfları da yakalayabilir. R3/R4 pasaj Jaccard ortalaması .151 (0–.278). Seçimler ayrışıyor. R4'ün F1 avantajı dört makalede, R3'ün koruduğu bilgi daha çok. İkisi de seçilen sonuçları doğru aktarmadı. Domain üstünlüğü açık hipotez. 39337061:R3 app-group/sec[2]/fig[5] eğitim doğruluğu/kayıp açıklaması izinli ana makale caption'ı, hedef değil. F1 değerini taşımıyor, otomatik dışlama önerilmedi.
- 37312046 OR 4,11 R1'de seçilmedi. R2/R3/L1'de seçildi ama aktarılmadı. R1 buna rağmen 13 nadir varyant, iki olası patojenik ve 11 belirsiz sınıflamasını doğru verdi. 37373475:R1 farelerde motor iyileşmeyi aktardı. 37547135:R2 T2 ile T3 karşılaştırmasını karıştırarak anlamlı farkı düşürdü. 36677744:L0 ROT kimliğini yanlış genişletti. 37373475:R4 önceki TBI çalışmasını öne çıkarıp uyarım türünü değiştirdi.
- LongT5 kısa/uzun girdide 3/6 ve 4/6, doğru taşınan 3 ve 1. Uzun örnekte tablo biçim kodları da kopyalandı. H yaprak girdileri 6/6, yaprak çıktıları 2/6, son modele verilen ara özetler ve final 1/6. 41618357'de myriocin adının geçmesi retinal etkinin taşındığı anlamına gelmiyor. R0/R1 1024'te 2/6 ve 3/6 korunup 0 ve 1 aktarıldı. R1 300'de 2/4 korunup 0 aktarıldı. BioBART 3/6 girdiden 1 aktardı (GBA1 yazımı bölündü). Bu dar seçimlerin dışında kalan doğru iddialar da var.

### İddia doğruluğu ve kopyalama

P-061 Tablo 3'ün küçük anlam birimlerinden ve P-063 §2.2'nin popülasyon, karşılaştırma ve sonuç ayrımından yararlanıldı. Klinik olmayan çalışmaya PICO zorlanmadı. `claims.csv` ilk üç önceden seçilmiş uzunluk örneğini (37312046, 41811427, 41618357) R1/L0/L1/H ile eşleştirir. Son üç satır başka PMID'lerden seçilmiş hata örnekleridir, ortak paydaya girmez. Aynı iddia tekrarları bir kez. S destek, C çelişki, U yetersiz veya belirtilmemiş, N tamamlanmamış/değerlendirilemez. Referansta yokluk hata sayılmaz.

| Dayanak | S | C | U | N |
|---|---:|---:|---:|---:|
| Gerçek son girdi |45|0|3|4|
| Temiz gövde |40|5|3|4|
| Referans |16|1|31|4|

52 seçili birim 12 metinden gelir. Gövdede R1 6/7, L0 15/17, L1 13/16, H 6/12 destekli. Kolların iddia türü ve yoğunluğu farklı. Bu oranlar insan değerlendirmesi veya popülasyon hata oranı değildir. H'deki beş çelişki iki makalede yoğunlaştı. 41811427 yaprak 14'te logaritmik dönüşüm var, reduce 1 ve finalde yok. Aynı makalede kontrol eşikleri ve hasta çapraz tablosu karıştı. 41618357 yaprak 3'te klonlama vektörleri birleştirildi, yaprak 10'da iki antikorun konak türü değişti. Son adım hatalı girdiye sadık kalabiliyor. 41618357:R1 kısmi işlev kaybı koşulunu, L1 ise şiddetli seyir için alt türü düşürdü. Bunlar U olarak kaldı. İncelenen grupta diğer sayı, yön, negasyon, nedensellik veya hayvandan insana aktarım hatalarının yokluğu kanıtlanmadı.

P-059 §4.1 ve P-060 doğrultusunda prompt çıkarılmış girdiyle en uzun bitişik eşleşmeler, Unicode kelime tokenları (casefold), örtüşen n-gramlarda tekrar payı 1−benzersiz/toplam, yenilik kaynakta bulunmayan oluşum payı. Özgün tokenizer replikasyonu değil. Çıktıdaki komut yankısı korundu. Coverage/density ortalamaları R1 .980/14.78, L0 .853/6.40, L1 .939/5.74, native kısa 1/48.33, uzun .978/48.47, BioBART .916/41.65 (3/3 komut yankısı). H final ara metinlere karşı .994/50.07, gövdeye karşı .978/5.09. BioBART'ın yüksek kopyalaması, FLAN'ın kısa metinde yüksek precision'ı ve H'nin tekrarları bilimsel tamlık göstermiyor. R3/R4 üç tavan örneğinde üçlü tekrar %59–81. Bu kayıtlar puanlarda tutuldu.

### Maliyet ve araştırmacıya öneri

Tek makale ortalamaları. FLAN R0–R4 sırasıyla CPU seçim .014/.233/.213/16.136/16.351 sn, T4 üretim .85/1.18/1.27/1.16/1.56 sn. Bileşen toplamı yaklaşık .86/1.41/1.49/17.29/17.91 sn, farklı ortamlar ve ortak ön hazırlık hariç. Tekrarlı koşuda seçim cache edilebilir. T4 LongT5 3.10→5.43 sn. L4 H toplam 40.29 sn/makale (118 çağrı, 120.86 sn toplam, 113.88 ara), BioBART 1.26 sn. L4 Qwen 20.47/27.68 sn, T4 L0 tek 29.75 sn ve L1 OOM. L1 genişletmenin ayrı CPU süresi ölçülmedi. T4/L4 yükleme ve VRAM S3 tablosu ve run.model_loads içinde. S3'teki 1.912,5 sn tüm oturumların toplamı. Yükleme, doğrulama ve kesintiler adım süresi değildir.

- P-015 aynı BART eğitimi altında seçim etkisini incelemek için emsal. P-011 uzun bağlam kazanımları adapte edilmiş koşullardan. P-017 ve P-032 aşama/bölüm hedeflerini öğrenen sistemler, burada H donmuş ve eğitimsiz. DR4–7 kanıt yerine kullanılmadı. Hipotezler: adaptasyonla sonuç aktarımı artabilir, temsil farkı değişebilir ve ek bağlam ancak çıktı alanı yeterliyse kullanılabilir.
- **Ortak zorunlu çekirdek.** E0 Lead-3, G0 donmuş FLAN, G1 full ve G2 LoRA aynı bölüm kotalı R1 ile, protokolün alternatif temsil kolu R-alt = R0 + G2. R-alt'ı G2 ile aynı ayar, adım bütçesi, durdurma kuralı ve decoding ile sıfırdan eğit. İlk hipotez bölüm kotası ile baştan kesmenin farkı. R1 temel seçim çünkü kaynak çeşitliliği, iyi yöntem kapsamı ve düşük maliyet birlikte var. R3'te daha yüksek gözlenen kapsamı dışlamaz. L0 aynı R1 pasajları ve L1 geniş Qwen 7B NF4 sabit, L4. Ortak decoding kuralı ve çıktı duyarlılığı önceden kayıtlı olsun. T4'e sessiz daraltma yok.
- **Dengeli tercih.** 45 ana eğitim korunur. R2'yi ek extractive baseline ve seçici tanısı olarak, R3/R4'ü aynı adaylarla hedef-kör kapsam karşılaştırması olarak tut. Sonuç bilgisi ve iddia denetimine bütçe ayır. Bu kapsam R3/R4'ün adapte modelde etkisini çözmez.
- **Genişletilmiş.** Önce tek ek hipotez seç. LongT5 adapte kısa/uzun çifti veya R3/R4 eşlenmiş LoRA çifti (+30 eğitim). BioBART için önce görev adaptasyonu ve kopyalama kontrolü. H ancak yön/koşul/sayı kaybına karşı aşama denetimiyle. 8k, LED ve Qwen 1.5B koşulmadı. Kesin model kararı yok.
- **İzolasyon.** D-006 sabit. Aynı study-family gruplarıyla sabit 5 dış fold, eğitim seed'leri 23/42/7. Tek hastalıkta etiket sabit, grup bütünlüğü öncelikli. Her fold orijinal checkpoint, öğrenilen seçici yalnız iç train, aynı validasyon, eşit full/LoRA HPO bütçesi. Validation early stopping, en iyi checkpoint ve decoding seçimi. Fold kararlarını başka fold'a taşımadan tek test. Ana hedeflerle bu pilotu optimize etme. Tam hedef uzunluklarını her train'de incele, seçilen kapsam yüzdeliğini, EOS ve bellek sınırını kaydet. Sessiz kesme yok. 512 ana aday, 1024 ancak maliyet ve yeni seçimle. Validation max_length 50/100/150, sonra beam 2/4/6 ve sampling sıcaklık .3/.7/1.0 protokole göre. Ayrı geniş tavanı train dağılımı ve validation kesilmesine göre önceden tanımla. Qwen için aynı kaynak/decoding ile iki bağlamda ayrıca max_new_tokens duyarlılığı önerilir. OOF'ta seçim yapılmaz.
- **Değerlendirme.** Validation L-F1, eşitlikte R-1 ve süre. Ana raporda v4 ROUGE-1/2/L ve BERTScore (pencere/kesilme, sürüm ve checkpoint bildir), fold ortalama/SD, seed değişimi ve aile düzeyinde eşleştirilmiş bootstrap GA. Seed tekrarlarını bağımsız kabul etme. En az 20 gerçek başarısız özetin hata analizi ayrıca yapılacak. P-022 Tablo 3 LongDocFACTScore için gerekçe, P-033 Tablo 2 MiniCheck için aday kanıtı. En fazla biri, kanıt getirme hatası ve yerel küçük kontrol kümesiyle kalibre edilirse yardımcı. İkisi de bu pilotta çalıştırılmadı.
- **Bütçe senaryosu, süre taahhüdü yok.** 300 → yaklaşık 60 dış test, 24 validation, 216 train (gruplar değiştirir). 45 koşu × 2–4 gerçekleşen epoch × 216 = 19.440–38.880 örnek geçişi. G1 ve G2 için fold başına ikişer ek kısa aday, tek sabit arama seed'i ve 1–2 epoch varsayımı +4.320–8.640. Batch 1 varsayımında toplam 23.760–47.520 adım. T4'te 10 adımlık paket 41,22/28,22 sn, yalnız save 13,33/5,41 sn. Reload, debug üretim ve ısınma ayrıştırılamıyor. Duyarlılık için 1–3 sn/adım varsayımıyla **6,6–39,6 saat** (yalnız eğitim), tek kayıt/koşu için 25 full + 40 LoRA yaklaşık 549 sn save. Native tek adımdan epoch çıkarılmadı. Validation'da 8 benzersiz decoding × 24 × 45 en çok 8.640, OOF 2.700, ayrıca checkpoint izlemesi, G0, HPO ve ek tavan kontrolleri. İlk 11.340 üretim 1–4 sn varsayımıyla 3,2–12,6 saat. Erken durdurmada her epoch 24 validation üretimi seçilirse 110–220 epoch için +2.640–5.280 üretim (yeniden kullanım öncesi). Qwen L4 300 × iki kol sabit 150 tavanında yaklaşık 4 saat, daha geniş çıktı dahil değil. 4 saatlik pilot tavanı gelecek eğitimi yetkilendirmez. Önce gerçek train/validation süresi ve kesintiden dönüş ölçülmeli.

## Kapanış

**12 Aralık 2026 · Etiket kontrolü.** Birim için özne, koşul ve yön seçilmiş parçalardan anlaşılabilmeli. Tam cümle şartı yok. 38732120 L1'de striatal vGAT değişimi anlamsız ve erken GABA terminallerinin korunduğu açık. R4'te 25. gün karşılaştırmasında DAT ve vGluT1 azalırken veziküler GABA taşıma belirtecinin istisna olduğu, son sözcük kesilse de anlaşılabiliyor (daha düşük güven). İkisi de mr. 37229140 R1 ve aynı L0 pasajlarında sözcük/sözde sözcük okuma gecikmeleri, artikülasyon ve ses kaydı birlikte sesli okuma görevini destekliyor (m). Tek başına okumadan söz eden R1 çıktısı yeterli değil. Diğer L1/R4 girdilerinde ek düzeltme yapılmadı. Örneğin 37229140 R4'te STG→STN yönü ve konuşma öncesi zamanlama aynı etkiye açıkça bağlanmıyor. Yöntem/sonuç ayrımı retention.csv'de. Çıktı sayımları değişmedi.

**R1 bağlamı.** 36677744:L0'da gövde blok 4'teki rotenone açılımı yok, üretim ROT ile MPTP'yi karıştırıyor. 41811427:L0'da blok 1'deki tremor öncülü atlanıp “It is characterized” ile başlanınca özellik hastalığa genelleniyor. Eksik bağlam zemin hazırlayabilir, kontrollü karşılaştırma olmadan neden ayrıştırılamaz. 307 kayıtlı pasajda yalnız bölüm numarası 62 (105 token), en çok üç kelimelik heading 132 (292), kaynakta doğrulanan kısa atıf ve çapraz başvuru kırıntısı 7 (50). Birleşim 150 pasaj, gerçek FLAN ofsetleriyle 360/5117 token (%7,04, paydada prompt ve EOS dahil). Kategoriler örtüşür. Bilimsel başlıklar da sayıldığı için bu oran geri kazanılabilir bütçe değildir.

**Duyarlılık.** On eşleştirilmiş PMID'de R4−R3 ROUGE-L F1 ×100 ortalama +1,349, medyan −0,688. En büyük iki artış 39337061 (+10,275) ve 38732120 (+7,806), ikisi de tavanlı R4 tekrarları (%76 ve %59). Bunlar ve R3 tavanlı 37229140 çıkarıldığında n=7 ortalama +0,175. Bu yalnız post-hoc duyarlılık, çıktı üzerinden seçim yanlılığı taşır. Ana sonuç on çifttir. BioBERT üstünlüğü veya başarısızlığı kanıtlanmadı. Qwen 20/20 tavanda. L1 37312046 arka plandan çalışma amacına geçerken, 37373475 deneysel model tanımında kesildi. L1'de 3/16 aktarım kesilmeden etkilenmiş olabilir. Geniş bağlam zararı veya tek neden çıkarılamaz.

**İddialar.** Araştırmacının bildirdiği Claude Code ikinci kontrolü 52 birim ve beş H çelişkisini kapsıyor. Uzman veya tam kör anotasyon değil. claims.csv sıfır tabanlı 18 ve 46'da tremor özelliğinin PD'ye ve nöronopatik alt tipin ağır seyrinin tüm Gaucher olgularına genellenmesi desteksiz, açık karşıt önerme yok (U korunur). Bir tabanlı 18 ve 46 olan algoritma ve GlcCer ifadeleri de yeniden kontrol edildi, gövdede destekli. H sonuçları yalnız bu donmuş FLAN, prompt, 64 token ara tavanı ve mevcut üç seviyeli birleştirmeyi bağlar.

**Devir, uygulama yetkisi yok.** Pilot R1 sürümünü koru. R-main ve R-alt temsil adlarını deney kodlarından ayır. Ana deney öncesi numara/atıf kırıntılarını temizleyip anlamlı başlıkları koruyan sürümde kısaltma ve zamir öncüllerini denetle, gerekirse aynı bütçede sınırlı komşu ekle. Referans bölüm etiketleri için ortak hedef ve puanlama politikası belirle. Training target uzunluğu generation tavanından bağımsız, yalnız her fold'un train dağılımından belirlensin. Aynı Qwen ve kaynak politikasıyla geniş max_new_tokens kontrolüne öncelik ver. Checkpoint repetition_penalty=1.05 açık config ve provenance'a taşınmalı. V4 uzunluk ve beam deneyleri korunur. Temperature yalnız do_sample=True ve beam=1, sabit sampling seed ile. Yukarıdaki grup ayrımı iç validation için de geçerli. 45 eğitim ve ek HPO senaryosu ölçüm değil. Tek adım süreleri, dağılım, padding, erken durma, validation, uzun üretim ve yeniden yükleme gerçek ortamda ayrı ölçülmeden toplam saat çıkarılmamalı. Eğitim seed'leri 23/42/7 ve en az 20 başarısız özet incelemesi korunur.

111 test ve tekrar üretim kontrolü geçti. Plan 004 araştırmacı onayıyla kapandı. Plan 005 başlamadı. D-004 ve öğretim üyesi konu onayı açık.
