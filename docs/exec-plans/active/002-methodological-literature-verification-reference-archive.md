# Plan 002 — Methodological Literature Verification and Reference Archive

**Durum / tarih:** Onaylı aktif plan; S0–S1 teknik teslimi tamamlandı, araştırmacı incelemesinde. S2–S5 başlamadı / 9 Aralık 2026.

**Araştırmacı onayı:** Plan, LongT5/Longformer-LED/Summⁿ/DANCER'ın P1'e yükseltilmesi; en az bir uygun factuality alternatifinin P2 ayrıntılı incelemesi ve makale yazımına elverişli notlarla onaylandı. Bu tur **yalnız S0 ve S1 birlikte** yetkili. S2–S3 için ayrıca araştırmacı değerlendirmesi beklenecek; tam metin indirme/arşiv, sayısal bulgu denetimi ve sonraki slice'lar başlatılmayacak. Model/tokenizer/Parkinson korpusu indirme, eğitim ve main merge yok.

**Uygulama dalı:** `plan/002-methodological-literature-verification`; fetch ve güvenli pull ile doğrulanan main `c2b99bf` üzerinden açıldı. Plan active konumuna taşındı; onay öncesi kökteki taslak kaldırılarak tek plan dosyası korundu.

**Guide aşaması:** P0 fizibilitesi sonrası, korpus/temsil/değerlendirme kararlarını destekleyen yöntemsel literatür doğrulaması. Plan numarası 002, Guide P2 pilot aşaması değildir.

## Amaç, kapsam ve kapsam dışı

DR4–DR6 öncelikli olmak üzere önceki araştırmalardaki güncel projeyle uyumlu NLP yöntemlerinin birincil kaynaklarını belirle; bibliyografik kimlik/sürüm ve kararları etkileyen iddialarını doğrula; izinli PDF/tam metinlerini uygulama sırasında mevcut literatür düzenine kazandır. Çıktı, ilgili kaynağa ve deney koşullarına geri dönülebilen bir referans arşivi ile gerekçeli yöntem seçenekleridir. Bu çalışma sistematik derleme veya bütün NLP literatürünü kapsama iddiası taşımaz. Ders teslimi öncelikli, yayın hazırlığı ikincildir.

S0 onaylı çalışma kümesi aşağıdaki **28 yöntem kaynağıdır: 22 P1 ve 6 P2**. Başlangıçtaki 25 adaya araştırmacının P1 DANCER talebi, P2 MiniCheck alternatifi ve korunması istenen early-stopping dayanağı Prechelt eklendi. Sayı kota değildir: gerekli kaynak eklenir, mükerrer/sürüm eşleşmeleri birleştirilir; yalnız bibliyografyayı büyüten kaynaklar elenir. P1 doğrudan ana tasarım/değerlendirme dayanağı; P2 güçlü alternatif veya karar açıklaması; P3 ileri araştırma/yazım desteğidir. Bu öncelikler Guide P-aşamalarından ve `P-001` biçimindeki kalıcı paper ID'lerinden farklıdır. Kaynak incelemek, o yöntemi uygulama veya yeni deney ekleme kararı değildir.

**Kapsam dışı:** Parkinson eğitim/abstract korpusunun toplanması, Plan 001 sorgularının yeniden çalıştırılması, yeni hastalık seçimi, veri şeması/parser pipeline'ının uygulanması, pilot makale seçimi, model/tokenizer/veri seti ağırlık veya paketlerinin indirilmesi, inference, HPO araması, eğitim, GPU deneyi ve nihai N kararı. Resmi kod/checkpoint/veri setlerinin bağlantı ve lisans bilgisi kaydedilebilir; içerikleri indirilmez ve kodları çalıştırılmaz. Korpus/parser çalışmaları sonraki ayrı planın konusudur (önerilen Plan 003); Plan 001 S4 devir tablosu korunur.

D-011 Parkinson seçimi ve ders sorumlusu onayı takibi; D-004 Görev B model koşulu; D-006 minimum 200, tercih 250–300, koşullu 400–500 ve ana N dışında bağımsız 10 pilot açık çerçeveleri değişmez. D-005'in validation HPO, early stopping ve 5 dış grup fold'u × training seed 23/42/7 gereklilikleri korunur; G1/G2/R1 için 45 ana eğitim ve ilave HPO/pilot/inference bütçesi vardır. Kesin ayar/bütçe bu literatür planında zorla sabitlenmez. D-009'un hedefli manuel kontrolleri ve en az 20 gerçek başarısız özet analizi korunur; kapsamlı kör/çok değerlendiricili çalışma zorunlu hale getirilmez.

## Girdiler ve kayıt bağlantıları

- [AGENTS](../../../AGENTS.md), [Workflow](../../AGENT_WORKFLOW.md), [PROJECT_CONTEXT](../../PROJECT_CONTEXT.md), [Ultimate Guide](../../ULTIMATE_PROJECT_GUIDE_v1.1.md), [Training Protocol](../../MODEL_TRAINING_PROTOCOL.md), [execution plan şablonu](../TEMPLATE.md).
- [Tamamlanan Plan 000](../completed/000-project-initialization.md) ve [Plan 001](../completed/001-disease-selection-feasibility.md): altyapı/erişim kanıtı, kabul edilmiş fizibilite, sınırlılıklar, S4 veri devri ve S5 kapanışı. Plan 000'daki boş registry ifadesi tarihsel; güncel registry altı biyomedikal denetim kaydı içerir.
- [DECISIONS](../../DECISIONS.md) D-001–D-011; [CLAIMS](../../CLAIMS.md) C-001/C-002; [Tech Debt](../tech-debt.md) TD-001; [registry](../../literature/registry.yaml) ve mevcut `papers/P-001`–`P-006/note.md` notları. Bu kayıtlar silinmez veya yöntem makaleleriyle karıştırılmaz.
- Yerel `docs/NLP_Donem_Projesi_Biyomedikal_Metin_Ozetleme_duzeltilmis_v4.docx`: özellikle yöntemler/validation, değerlendirme, B sentezi, hata analizi ve teslim koşulları. Güncel araştırmacı kararları eski kapsam ifadelerinin yerine geçer; eski görev/veri sayısı varsayımları taşınmaz.
- `docs/literature/current/`: `Chatgpt Deep Research 4/5/6.md` ve `Claude Deep Research 4/5/6.md` — araştırmacının bu planlama turunda eklediği altı ayrı çıktı; `DR4/5/6_Birlesik_Rapor.md` ve `DR4_DR5_DR6_Proje_Rehberi.docx`. İki aracın raporları ile birleşik düzeltmeler ayrı provenance olarak korunur.
- `docs/literature/legacy/`: her iki aracın DR1–DR3 raporları. Taşınacaklar: generative/extractive yöntemler, adil adaptasyon karşılaştırması, metrik sınırları, özgün abstract üzerinden PMID kanıtı ve kaynak izlenebilirliği. Emekli görev/hedef tasarımları, eski eğitim verisi aritmetiği ve doğrulanmamış donanım/süre tahminleri taşınmaz.

DR metinlerinin ilgili yöntem, deney tablosu, sınırlılık ve kaynak bölümleri planlamada incelendi. Bunlar **kaynak adayı ve doğrulanacak iddia sağlar**; raporda "doğrulandı" yazması yeni paper note'un doğrulaması sayılmaz. Guide'ın V/R/L geçmiş etiketleri de mevcut registry'nin `verification_status` alanına otomatik çevrilmez.

## Öncelikli literatür listesi

Bu tablo **S0 kapsam snapshot'ıdır**; güncel bibliyografik kimlik/sürüm/öncelik/doğrulama durumunun tek sahibi [registry](../../literature/registry.yaml), claim eşleştirmelerinin tek sahibi paper note'lardır. Kalıcı P-007–P-034 kimlikleri S1'de tekilleştirilerek atandı. Paper ID ile P1/P2 öncelikleri ve Guide P-aşamaları farklıdır. Yeni 28 kayıt `metadata_verified`; PDF arşivi ve bilimsel/sayısal claim doğrulaması yoktur. NLP kaynaklarına Parkinson korpusunun tarih filtresi uygulanmaz.

| Paper / öncelik | S0 çalışma kaynağı | Claim / karar kapsamı |
|---|---|---|
| P-007 / P1 | [A Discourse-Aware Attention Model for Abstractive Summarization of Long Documents](../../literature/papers/P-007/note.md) | DR4 / legacy DR1: tam makale→abstract ve PubMed benchmark kökeni; bölüm yapısı, veri/ön işleme ve checkpoint çakışması. Hazır benchmark bizim korpusumuz değildir. |
| P-008 / P1 | [TextRank: Bringing Order into Text](../../literature/papers/P-008/note.md) | Legacy DR1 / v4: extractive baseline dayanağı. Lead-3, fold-train TF-IDF ve TextRank seçeneklerini ayır; hepsini deney kapsamına ekleme. |
| P-009 / P1 | [Exploring the Limits of Transfer Learning with a Unified Text-to-Text Transformer](../../literature/papers/P-009/note.md) | Legacy DR1 / model rehberi: T5 başlangıç checkpoint'i, hedefli fine-tuning ve text-to-text kurulum. Genel ön eğitim ile görev adaptasyonunu ayır. |
| P-010 / P1 | [Scaling Instruction-Finetuned Language Models](../../literature/papers/P-010/note.md) | DR4/5: FLAN-T5 adayının dayanağı; instruction tuning ile bizim fold içi adaptasyonumuz farklıdır. Checkpoint/model card eşleşmesi gerekir. |
| P-011 / P1 | [LongT5: Efficient Text-To-Text Transformer for Long Sequences](../../literature/papers/P-011/note.md) | DR4/5: bağlam/model boyutu tabloları, tokenizer ve eğitim koşulları; farklı eğitilmiş konfigürasyonlar aynı donmuş modelde inference ablation sayılmaz. |
| P-012 / P1 | [Longformer: The Long-Document Transformer](../../literature/papers/P-012/note.md) | DR4 / v4: LED alternatifi ve encoder–decoder uzantısının sürümü; encoder Longformer tek başına üretici gibi sunulmaz. |
| P-013 / P1 | [LoRA: Low-Rank Adaptation of Large Language Models](../../literature/papers/P-013/note.md) | DR4 / legacy DR1: adaptasyon mekanizması ve parametre/bellek karşılaştırması; biyomedikal düşük-veri üstünlüğü garantisi değildir. |
| P-014 / P1 | [Parameter-Efficient Fine-Tuning for Medical Text Summarization: A Comparative Study of Lora, Prompt Tuning, and Full Fine-Tuning](../../literature/papers/P-014/note.md) | DR4'teki doğrudan FLAN-T5/PubMed kıyası. ArXiv ile sayfada belirtilen yayıncı DOI/sürümünü ayır; 512-token truncation, veri miktarı, seed ve iki yöntemin HPO bütçesini denetle. |
| P-015 / P1 | [Long-Span Summarization via Local Attention and Content Selection](../../literature/papers/P-015/note.md) | DR5: Ek Tablo 11'de eğitim sabitken test seçimi karşılaştırması; üretici pencere bütçesi ile seçicinin toplam maliyeti farklıdır. |
| P-016 / P2 | [On Extractive and Abstractive Neural Document Summarization with Transformer Language Models](../../literature/papers/P-016/note.md) | DR4/5: extract-then-abstract; öğrenilmiş seçici ve oracle etiketleri. Test referansına erişim ile train içi etiket türetme ayrılır. |
| P-017 / P1 | [Summ^N: A Multi-Stage Summarization Framework for Long Input Dialogues and Documents](../../literature/papers/P-017/note.md) | DR5: chunking/hiyerarşi, hedef eşleme ve ara özet kaybı. AMI gibi komşu görev ablation'ı PubMed sonucu sayılmaz. |
| P-018 / P2 | [PEGASUS: Pre-training with Extracted Gap-sentences for Abstractive Summarization](../../literature/papers/P-018/note.md) | DR4: az örnekli özetleme sonuçlarının eğitim verisi/checkpoint/metric koşulları. Parkinson için başarı eğrisi veya yeterli N çıkarılmaz. |
| P-019 / P1 | [ROUGE: A Package for Automatic Evaluation of Summaries](../../literature/papers/P-019/note.md) | V4 / DR6: ROUGE-1/2/L, precision/recall/F1 ve referanslı kullanım; kaynak sadakatiyle eşitlenmez. |
| P-020 / P1 | [BERTScore: Evaluating Text Generation with BERT](../../literature/papers/P-020/note.md) | Legacy DR2 / DR6: referans benzerliği, checkpoint, IDF/rescaling ve uzun metin sınırları; tıbbi doğruluk ölçüsü olduğu varsayılmaz. |
| P-021 / P1 | [Rogue Scores](../../literature/papers/P-021/note.md) | DR6: ROUGE uygulama/sürüm/ayar farkları, L/Lsum ve karşılaştırılabilirlik; resmi paket ile üçüncü taraf uygulaması ayrılır. |
| P-022 / P1 | [LongDocFACTScore: Evaluating the Factuality of Long Document Abstractive Summarisation](../../literature/papers/P-022/note.md) | DR5/6: LongSciVerify, kaynak pasajı getirme ve puanlama; korelasyon, insanın kanıta erişimi ve kaynak/referans karşılaştırması ayrılır. |
| P-023 / P1 | [Benchmarking large language models for biomedical natural language processing applications and recommendations](../../literature/papers/P-023/note.md) | DR4/6: okunabilirlik/tamlık/doğruluk ayrımı, Tablo 2/4, değerlendirici ve payda; aktarılmış benchmark skoru ile yeniden ölçüm ayrılır. |
| P-024 / P1 | [Random Search for Hyper-Parameter Optimization](../../literature/papers/P-024/note.md) | D-005 için tamamlayıcı birincil kaynak: validation araması ve bütçe mantığı; random search veya Optuna zorunluluğu çıkarılmaz. |
| P-025 / P1 | [Fine-Tuning Pretrained Language Models: Weight Initializations, Data Orders, and Early Stopping](../../literature/papers/P-025/note.md) | D-005 için tamamlayıcı kaynak: initialization/data-order/early stopping, seed ve arama bütçesinin ilişkisi. BERT sınıflandırma bulguları T5 özetlemenin sonucu sayılmaz. |
| P-026 / P1 | [No Unbiased Estimator of the Variance of K-Fold Cross-Validation](../../literature/papers/P-026/note.md) | DR6: örtüşen fold eğitimleri ve belirsizlik. 15 fold/seed hücresini bağımsız 15 veri seti veya üç seed'i üç ayrı makale saymama. |
| P-027 / P1 | [On Over-fitting in Model Selection and Subsequent Selection Bias in Performance Evaluation](../../literature/papers/P-027/note.md) | D-005 için tamamlayıcı kaynak: seçim yanlılığı, train/validation/test ayrımı ve küçük validation riski; otomatik olarak pahalı yeni nested-CV tasarımı eklemez. |
| P-028 / P1 | [MS²: Multi-Document Summarization of Medical Studies](../../literature/papers/P-028/note.md) | Legacy DR3 / Guide B: çalışma bulgularını birleştirme ve kanıt temsili. Referans derleme hedefi bizim anlatısal PMID sentezimizle aynı görev değildir. |
| P-029 / P1 | [Enabling Large Language Models to Generate Text with Citations](../../literature/papers/P-029/note.md) | Legacy DR2/3 / Guide: ALCE atıf desteği ve kapsamı. Atıf varlığı, PMID geçerliliği ve bilimsel destek farklı kontrollerdir. |
| P-030 / P2 | [Synthesizing scientific literature with retrieval-augmented language models](../../literature/papers/P-030/note.md) | Legacy DR3 / Guide: bilimsel retrieval ve atıflı sentez; açık arama ile sabit 200+ abstract'ın temsili farklıdır. Yayın/preprint başlık-sürüm ilişkisi S1'de kontrol edilir; büyük retrieval altyapısı taşınmaz. |
| P-031 / P2 | [Qwen2.5 Technical Report](../../literature/papers/P-031/note.md) | DR4 büyük model adayı: rapor/model card, base/instruct, revision, context ve kullanım koşulları. Aday seçimi veya donanım fizibilitesi kararı değildir. |
| P-032 / P1 | [A Divide-and-Conquer Approach to the Summarization of Long Documents](../../literature/papers/P-032/note.md) | Araştırmacı P1'e yükseltti: bölüm tabanlı uzun metin temsili, hedef eşleme ve aile izolasyonu. |
| P-033 / P2 | [MiniCheck: Efficient Fact-Checking of LLMs on Grounding Documents](../../literature/papers/P-033/note.md) | Araştırmacının istediği P2 ayrıntılı factuality alternatifi; S3'te yöntem/koşul/sınırlılık incelenecek, araç çalıştırılmayacak. |
| P-034 / P2 | [Early Stopping - But When?](../../literature/papers/P-034/note.md) | D-005 early stopping dayanağı; önceki P2 aday korundu ve kapsamlı bibliyografik listeye alındı. |

### P2: İhtiyaca göre dahil edilecek güçlü alternatifler

Bu kaynaklar keyfi sayı sınırıyla dışlanmaz. S0'da doğrudan kullanılan bir claim veya çözülemeyen yöntem sorusuna bağlanırsa çalışma kümesine alınır; alınmama nedeni bir satırla bu planda tutulur. Sırf yeni bir model/metrik eklemek için okunmaz.

- DANCER P1 çalışma kümesine alındı. SUSIE ve DR5'in kotalı ön işleme kaynağı, yalnız S3'te bölüm-kotası/target eşleme iddiasına gerçekten gerekirse koşullu P2 olarak kalır.
- Dettmers et al. — [QLoRA](https://arxiv.org/abs/2305.14314): quantized fine-tuning gerekirse. 4-bit inference, LoRA ve QLoRA aynı yöntem değildir; G1/G2 kıyasına farklı precision eklemenin etkisi görünür tutulur.
- Prechelt P-034 olarak P2 çalışma kümesine alındı; D-005'in erken durdurma dayanağı korunur. Belirli patience veya epoch değeri bu kaynaktan doğrudan kopyalanmaz.
- Krishna et al. — [LongEval](https://aclanthology.org/2023.eacl-main.121/); Joseph et al. — [FactPICO](https://aclanthology.org/2024.acl-long.459/): iddia düzeyinde hata etiketleri ve sınırlı manuel kontroller. DR6'daki belirli uyum/örnekleme sayıları kullanılacaksa ilgili kaynak doğrulaması zorunlu; D-009 kapsamında kapsamlı insan çalışması eklenmez.
- DR4/6'nın Nursal–Mitchell ve Hwang kaynakları: tercih oranı/payda veya raporlama tamlığı iddiası son rehber/raporda kullanılacaksa özgün kaynak kontrol edilir. Başka başlıklı bir Chen makalesiyle yer değiştirilmez.
- BART/BioBART/SciFive ve Llama 3.1 ailesinin birincil yayın/teknik raporları: mevcut FLAN-T5/Qwen adayına karşı somut seçim gerekçesi varsa. Model kartları resmi checkpoint/lisans kanıtıdır; paper deneyinin yerine geçmez. P-031'deki Qwen adayı seçilmezse seçilen büyük modelin birincil kaynağı çalışma kümesine alınır.
- Whitehouse et al. çok dilli low-resource LoRA çalışması: genel LoRA ile biyomedikal doğrudan kıyas arasında düşük-veri kanıtı eksik kalırsa kimliği/venue'sü doğrulanarak eklenir. DR'deki kaynak etiketine güvenilerek sayı taşınmaz.

### P3: Tamamlayıcı araştırma/yazım kaynakları

- Wadden et al. — [Fact or Fiction: Verifying Scientific Claims / SciFact](https://aclanthology.org/2020.emnlp-main.609/): bilimsel claim–rationale şeması; Parkinson sentezi için hazır doğrulayıcı kabul edilmez.
- Min et al. — [FActScore](https://arxiv.org/abs/2305.14251): atomik claim ve kanıt desteği; biyografi değerlendirmesinden biyomedikale doğrudan genellenmez.
- Legacy DR3'teki PRIMERA/PaperQA2: ancak P1/P2'nin çözmediği somut bir soru için ek inceleme adayı. MiniCheck P-033 olarak P2'dir; AlignScore/QAFactEval koşullu P2 alternatifleridir. İlk ders tesliminde ek sistem/otomatik hakem uygulama taahhüdü yoktur; P3'ün tamamını indirmek/ayrıntılı okumak kapanış şartı değildir.

## Doğrulama ve arşivleme yöntemi

1. **Kimlik ve sürüm:** Başlık, yazarlar, yıl, yayın türü/venue, DOI ve varsa arXiv ID/sürümü resmi yayıncı/ACL/JMLR/OpenReview/arXiv kaydıyla karşılaştırılır. Erken sürüm ile yayımlanan sürüm tek çalışmanın ilişkili sürümleridir; yanlışlıkla iki bağımsız kanıt sayılmaz. Atıf verilen sürüm ile okunan/indirilen sürüm açıkça eşleştirilir; düzeltme/geri çekilme durumu erişilebilen resmi kayıttan kontrol edilir. Teknik rapor/preprint hakemli yayın diye etiketlenmez.
2. **İzinli erişim:** Resmi açık PDF/HTML veya yazarın/kurumun izinli kopyası tercih edilir. Görülebilir bağlantı, sınırsız yeniden kullanım/yayımlama izni sayılmaz; paper, kod, model ve veri lisansları ayrı kaydedilir. Birincil metadata bulunup tam metne erişilemiyorsa durum açık kalır; ikincil özetle claim doğrulanmaz. Engelde durulur; proxy, IP değiştirme veya kısıt aşma yoktur.
3. **Yerel arşiv:** `data/references/methodology/<paper_id>/<version>.<pdf|html>` mantıksal yolu kullanılır; `/data/` zaten Git dışıdır. İndirilen dosyada format/içerik kontrolü yapılır (PDF yerine hata HTML'i kabul edilmez), SHA-256, gerçek UTC erişim zamanı, kaynak URL, sürüm ve izin dayanağı kaydedilir. Önceden aynı sürüm/hash varsa tekrar indirilmez; yeni sürüm eski dosyanın üzerine yazılmaz. Drive'a erişim varsayılmaz; izinli konuma kopyalanırsa aynı hash ile doğrulanır. Ham yanıt/DR/PDF Git'e eklenmez.
4. **Paper note (yazıma elverişli kanıt kaydı):** Araştırma sorusu ve görev; veri seti/kökeni ve split; model/checkpoint/tokenizer; kaynak/çıktı bütçesi; full FT/LoRA/quantization; HPO, seed ve early stopping; metrik/ölçek; karşılaştırılan koşullar; ilgili önemli sonuç ve sınırlılıklar yazılır. Bildirilmeyen alan `not_reported`, incelenmeyen alan `not_checked` kalır; varsayımla doldurulmaz. Özgün bilimsel bulgu, deney koşulları, yazarın sınırlılığı, bizim projeye aktarımımız ve pilotta test edilecek hipotez ayrı alt alanlardır. Makale yazımında yeniden kullanılacak önemli sonuç, kanıt konumu ve koşullarıyla birlikte kaydedilir; metadata notu bu sonuç alanlarını doldurmuş sayılmaz.
5. **Claim denetimi:** Her karar etkileyen DR iddiası için aynı notta küçük satır: `claim_id`, DR dosyası+bölümü/tablosu, iddianın kısa özeti, okunan sürüm, PDF sayfası + basılı sayfa veya bölüm/tablo/şekil, gerçek koşullar/payda/ölçek, sonuç (`supported / qualified / contradicted / unverifiable`), projeye aktarım sınırı. Gerekirse kısa alıntı; uzun telifli pasaj kopyalama yok. Notlar arası aynı kaynak tekrarlanmaz; plan çapraz bağlantı verir.
6. **Uygulama kaynakları:** Makale/yazar sayfasından resmi implementasyon, checkpoint/model card ve veri seti sayfaları doğrulanır; URL ve gerekiyorsa commit/revision kaydedilir. Bulunamazsa `not_found`, resmi aidiyet belirsizse `unverified` denir. Fork, resmi implementasyon gibi gösterilmez. Repo lisansı makale/veri/model lisansına aktarılmaz; hiçbir kod veya model çalıştırılmaz.

### Öncelikle denetlenecek iddialar ve ayrışmalar

| DR'deki sorun / iddia grubu | Birincil kontrol ve beklenen kayıt |
|---|---|
| DR4: doğrudan full FT–LoRA kıyası bulunamadığı söylenen rapor ile bulunan çalışma; LoRA kazancının yorumu | P-014'in kimliği, yayın sürümü, aynı checkpoint/input, gerçek veri miktarı, seed ve iki adaptasyonun tuning bütçesi. LoRA temel makalesi P-013 ile göreve özgü iddia ayrılır. |
| DR4: LongT5 boyut/bağlam farkları ve az-veri PEGASUS sayıları | P-011/P-018'nin ilgili tablo satırları, eğitim örneği, tokenizer, model ve metric koşulları. Bizim N veya Colab süremiz için interpolasyon yapılmaz. |
| DR5: Manakul +1,43 / +1,40 ve yalnız test seçiminin değişip değişmediği | P-015 Ek Tablo 11'de tam iki satırın kimliği; eğitim ve test girdileri ayrı kaydedilir. Birleşik raporun düzeltmesi de yeniden birincil kaynaktan kontrol edilir. |
| DR5: bölüm kotası için yayımlanmış örnek ile optimum/üstünlük iddiası; her chunk'a tüm hedef | P-016/P-017/P-032 ve gerektiğinde SUSIE/kotalı ön işleme kaynağı. Yöntem tarifi ile kontrollü ablation ayrılır; training hedefi, oracle erişimi ve toplam çağrı/token maliyeti kaydedilir. |
| DR6: Chen kimliği/Tablo 4; insan tercihiyle doğruluk veya tamlığın eşitlenmesi | P-023 ve kullanılıyorsa Nursal–Mitchell/Hwang: değerlendirici, aday sayısı, örnek/payda, endpoint ve aktarılmış/yeniden ölçülmüş skor ayrımı. |
| DR6: LongEval/LongSciVerify/LongDocFACTScore, veri setine ait uyum sayıları ve korelasyonun yorumu | P-022 ve ilgili LongEval kaynağı: protokol/veri seti/metrik, kaynak erişimi, summary/sentence düzeyi, τ ile doğruluk yüzdesi, kaynak gövde ile yazar abstract'ı karşılaştırması ayrılır. |
| DR/rehber protokol önerileri: küçük validation, seed ve fold belirsizliği | P-024–P-027: yayınların gerçekten desteklediği sınırlı ilkeler çıkarılır. 5×3/23-42-7 araştırmacı tasarımıdır; literatürün optimum seed sayısı sonucu olarak sunulmaz. |
| Legacy DR3: atıf varlığı, kanıt desteği ve korpus kapsamı | P-028–P-030: kullanılan görev/kanıt birimi/metric; açık uçlu top-k QA sonucu bütün abstract'ların temsilî sentezine dönüştürülmez. Sayısal iddia ancak tam sürüm/konum denetlenirse taşınır. |

## Çıktılar ve bilgi sahipliği

| Bilgi | Tek sahibi / değişiklik |
|---|---|
| Önceliklendirme gerekçesi, kapsam, slice kanıtı, yöntem seçenekleri ve devir | Bu plan; ayrı literatür raporu veya yeni araştırma rehberi yok. S1 registry'ye aktarımından sonra güncel paper durumu burada tekrar tutulmaz. |
| Bibliyografya, öncelik, konu etiketleri, doğrulama ve arşiv erişimi | Mevcut `docs/literature/registry.yaml`. Mevcut alanlar korunur; gerekiyorsa yalnız `priority`, `topics`, `access_status` ve nullable `archive` alanı eklenir. `archive`: mantıksal yol/hash/URL/sürüm/erişim zamanı/izin bilgisi. İkinci arşiv CSV/JSON indeksi yok. |
| Kaynak bulgusu, DR claim denetimi, kod/model/veri bağlantıları ve projeye aktarım | `docs/literature/papers/<paper_id>/note.md`; mevcut düzen genişletilir, ayrı claim dosyaları açılmaz. |
| Proje düzeyinde onaylı değişiklik veya iddia | Mevcut DECISIONS / CLAIMS; her literatür cümlesi için yeni D/C kaydı yok. `claim_verified` yalnız notta belirtilen iddiaları kapsar, bütün yayını doğrulanmış yapmaz. |
| Somut teknik engel | Mevcut tech-debt; her erişilemeyen PDF borç değildir, registry erişim durumunda tutulur. TD-001 kapanmış sayılmaz. |
| İndirilen dosya ve ham erişim kanıtı | Git dışındaki yerel arşiv/cache; uygun büyük artifact varsa izinli Drive. Kişisel yol veya iletişim bilgisi paylaşılabilir kayda girmez. |

Registry'nin `lead / metadata_verified / claim_verified` durumları korunur. Erişim durumu ayrı `pending / archived / unavailable / restricted` olarak tutulabilir; metadata doğrulaması PDF veya claim doğrulaması değildir. S1'de mevcut P-001–P-006 dahil tekrar/kimlik kontrolü yapılır; yeni meaningful not yalnız gerçek kaynak bilgisi/denetim sorusu varsa açılır, boş şablon klasörleri üretilmez.

## Dal ve yetki kuralları

- Use a dedicated branch from updated main for every execution plan.
- Merge completed plans only after researcher approval.
- Follow the branch policy in docs/AGENT_WORKFLOW.md.
- Aktif planın yalnız S0–S1 uygulaması yetkilidir; S2–S3 öncesinde araştırmacı incelemesinde durulur. Main üzerinde aktif plan uygulanmaz; güncel main tabanı/dal/active taşıması S0 kanıtındadır. Rutin stage/commit/push D-007 ve Workflow §7 kapsamında; her commit öncesi stage incelemesi, İngilizce mesaj, mevcut yazar kimliği, AI imzası/collaborator/erişim değişikliği yasağı korunur. Main merge için onay yoktur.
- Servise özgü güncel resmi erişim kuralları uygulamadan önce kontrol edilir. NCBI kullanılırsa D-010'un mevcut ortak limit/durdurma/cache/smoke kontrolleri devralınır; eski S2/S3 erişim yetkisi yeni bulk iş izni değildir. Diğer servislerde de sınırlı sıralı erişim, cache, 429/5xx backoff ve tekrar eden red/limit uyarısında durma gerekir; site başına kuralı NCBI sınırıyla eşitleme. Arşiv önce tek dosyalık smoke ile kontrol edilir.
- Yeni indirme framework'ü, notebook, GPU ortamı veya bağımlılık varsayılmaz. Küçük yardımcı kod gerçekten gerekirse bu plan içinde en dar kapsamda ve uv + pyproject.toml + tek uv.lock ile yapılır; yalnız kod değişirse anlamlı fixture testleri eklenir. Model/metric paketleri kurulmaz.

## Slice'lar ve kabul kriterleri

### S0 — Kapsam, kaynak envanteri ve öncelik haritası

- **Amaç/yöntem:** Onaylı kapsamı güncel main'den plan dalına al; altı güncel ayrı rapor, üç birleşik rapor, birleşik DOCX ve altı legacy raporun yöntem/claim adaylarını eşleştir. P1 önce; P2'yi karara katkısıyla, P3'ü yalnız somut ihtiyaçla sınırla.
- **Dosyalar/çıktı:** Bu plan active konumuna taşınır; gerekli AGENTS/README/PROJECT_CONTEXT bağlantıları. Plan içindeki kısa kaynak→karar ve takip listesi; registry alan gereksinimi belirlenir. Ham raporlar değişmez.
- **Bağımlılık:** Araştırmacının uygulama onayı.
- **Kabul/kontrol:** Güncel main tabanı ve dal doğru; sekiz yöntem alanı bir kaynağa veya açık boşluğa eşli; her core adayın P1/P2 gerekçesi ve DR/karar kökeni var. Kullanılacak sayısal iddialar kaynak/rapor konumuyla listelenmiş; P2/P3 kapsamı gerekçeli. Hastalık/N ve D-004/D-005/D-006/D-009/D-011 sınırları korunmuş. S0'da PDF veya model indirilmez.

### S1 — Bibliyografik kimlik ve sürüm doğrulaması

- **Amaç/yöntem:** Öncelikle P1, ardından seçilen P2 için resmi kimlik kayıtlarını kontrol et; DOI/arXiv/yayın sürümlerini tekilleştir. Makaleyi yanlış eşleştiren DR atfını görünür düzelt.
- **Dosyalar/çıktı:** Registry ve ilgili paper note; yalnız gerçek kapsam/öncelik değişirse bu plan.
- **Bağımlılık:** S0 aday/claim haritası.
- **Kabul/kontrol:** Çalışma kümesinin %100'ünde kimlik/venue/sürüm durumu, öncelik, kalıcı ID ve not bağlantısı mevcut veya belirsizlik açık. Mükerrer sürümler iki kanıt sayılmamış; P-001–P-006 korunmuş. Resmi uygulama/model/veri sayfaları kontrol edilmiş veya bulunamama/belirsizlik kayıtlı. `metadata_verified` bir sayısal sonucun doğrulaması diye sunulmamış.

### S2 — İzinli tam metin edinme ve yerel arşiv

- **Amaç/yöntem:** Önce tek izinli dosyada format/hash/yol/cache smoke; ardından çalışma kümesindeki erişilebilir P1/P2 kaynakları kontrollü indir. PDF bulunmazsa izinli tam HTML sürümü kullanılabilir; erişim engelinde dur ve kaydet.
- **Dosyalar/çıktı:** Git dışı `data/references/methodology/`; registry arşiv/erişim alanları; gerekli erişim notu. Yardımcı kod yalnız ihtiyaç kanıtlanırsa.
- **Bağımlılık:** S1 kimliği, resmi servis kuralları ve dosya bazlı erişim/izin kontrolü.
- **Kabul/kontrol:** Her işleme alınan kaynakta ya gerçek dosya + hash/URL/sürüm/tarih/izin dayanağı ya açık erişim sonucu var. İndirildi denilen dosyaların %100'ü format/hash kontrolünü geçiyor; tekrar indirme/eski dosyanın üzerine yazma yok. Ham içerikler Git ignore kontrolünü geçiyor; credential/iletişim bilgisi yok. Sınırlı retry sonucu başarısızlık başarı diye yazılmamış.

### S3 — Yöntem ve DR claim'lerini birincil kaynaktan denetleme

- **Amaç/yöntem:** P1'in karar etkileyen bölümlerini, sonra seçilmiş P2'yi oku. MiniCheck/AlignScore/QAFactEval içinden **en az bir uygun alternatifin P2 ayrıntılı incelemesi zorunludur**; S0'da MiniCheck (P-033) seçildi. Input window/aggregation, veri alanı, factuality hata türleri, model/metric bağımlılıkları ve lisansları incelenir; uygun çıkmazsa gerekçeli başka P2 alternatife geçilir. Birden fazla metriği uygulama zorunluluğu yoktur. Araştırma sorusu, gerçek görev/veri/split/model/bütçe/metrik ve kısıtları not et; önemli DR iddialarını yukarıdaki kayıt yöntemiyle kontrol et.
- **Dosyalar/çıktı:** Paper note'lar; registry doğrulama durumları; yalnız projeye ait claim etkileniyorsa CLAIMS. Kanıtlı kaynak düzeltmesi gerekiyorsa Guide/Training Protocol'de hedefli düzeltme ve plan kanıtı; yeni bilimsel kapsam kararı otomatik uygulanmaz.
- **Bağımlılık:** Kimlik doğrulaması ve erişilebilir tam metin; erişilemeyende claim `unverifiable` kalır.
- **Kabul/kontrol:** Kararı etkileyen P1 claim'lerinin %100'ü durum/kanıt konumuyla hesap verilmiş; P2'de kullandığımız claim'ler de aynı standardı karşılıyor. Her kullanılan sayıda tablo/sayfa/bölüm, doğru karşılaştırılan koşullar, ölçüt/ölçek/payda ve sürüm mevcut. Raporlanan bulgu ile proje çıkarımı ayrı; not-reported koşullar uydurulmamış. Birkaç spot check bütün makale doğrulandı anlamına gelmiyor. Çözülemeyen gerekli iddialar açık bilimsel engel olarak raporlanır.

### S4 — Kanıta dayalı yöntem seçenekleri ve sonraki planlara devir

- **Amaç/yöntem:** Bu planda kısa karar matrisi: temsil, modeller, full FT–LoRA adaleti, HPO/early stopping/seed, metrikler ve B sentezi için destek, sınır, uygulanabilir seçenek ve pilotta ölçülecek soruyu birlikte göster.
- **Dosyalar/çıktı:** Bu planın sentez/devir bölümü; gerekiyorsa mevcut Guide/Training Protocol'de kanıtlı düzeltme ve mevcut D/C/TD kayıtları. Ayrı rapor/protokol dondurma belgesi yok.
- **Bağımlılık:** S3 ve açık erişim/doğrulama sınırları.
- **Kabul/kontrol:** Altı karar alanının her biri en az bir paper ID + kanıt konumu veya gerekçeli açık boşluğa bağlı. R-main/R-alt, küçük/büyük model ve ek metrikler için öneri ile kesin karar ayrılmış. 45+ koşu yükü, quantization/selector/çağrı maliyeti ve eşit kanıt/bütçe karşılaştırması görünür. Parkinson korpus devir koşulları, bağımsız pilot ve exposure/aile koruması kaybolmamış; deney/veri toplamaya başlanmamış.

### S5 — Arşiv, kayıt tutarlılığı ve kapanış

- **Amaç/yöntem:** P1 erişim/doğrulama sonuçları, dahil edilen P2 ve gerekçeli P3 ertelemeleriyle araştırmacıya teslim; kabul edilirse tamamlanan planı arşivle ve onaylı Git kapanışını yap.
- **Dosyalar/çıktı:** Registry/notlar, bu plan, gerekli giriş bağlantıları; D/C/TD yalnız ihtiyaç oldukça.
- **Bağımlılık:** S4 incelemesi ve araştırmacı kapanış onayı; main merge ayrıca açık yetki ister.
- **Kabul/kontrol:** Tüm P1'in sonucu kayıtlı; kullanılan bilimsel/numerik iddialar birincil kanıtlı, çözülemeyenler açık. Arşivlendi denilen dosyaların hash/format/ignore durumları, DOI/ID tekilliği, not/yerel bağlantılar, D/C/TD tutarlılığı ve stage gizlilik denetimi geçmiş. Gerekli erişilemeyen kaynak varsa karar etkisi ve sonraki eylem araştırmacıya sunulmuş; tam doğrulama bitmiş gibi kapatılmaz. İndirilen kaynak ve doğrulanan claim sayıları ayrı raporlanır. P3'ün tamamı kapanış şartı değildir; sonraki plan kendiliğinden başlamaz.

## Proje kararlarına katkı ve pilotta açık kalacaklar

| Karar alanı | Literatürden beklenen devir | Pilot / araştırmacı kararına açık kalan |
|---|---|---|
| Temsil | P-007/P-011/P-012/P-015–P-017/P-032: lead, section selection, chunking/hiyerarşinin eğitim/test akışı ve kontrol koşulları. | Bölüm kotaları, 512 başlangıç bütçesinin yeterliliği, R-main/R-alt, gerçek token/kapsama/maliyet. |
| Küçük/büyük modeller | P-009–P-012/P-031: checkpoint başlangıcı, görev uyumu, lisans, model card ve alternatifler; aynı kanıtla L0 ve geniş kanıtla L1 ayrımı. | Kesin küçük/büyük checkpoint, 7–8B veya belgelenmiş 3B dönüş, bağlam/precision/Colab fizibilitesi. |
| Full FT–LoRA | P-013/P-014/P-018: aynı checkpoint/split/temsil, yönteme uygun ayarlar ve karşılaştırılabilir HPO bütçesi; farklı quantization'ın karıştırıcı etkisi. | LR/rank/hedef modül/epoch aralıkları; gerçek süre/VRAM/öğrenme ve kalite. |
| HPO/early stopping/seed | P-024–P-027/P-034: seçim yanlılığı, ayrı validation, seed kaynakları ve fold/seed belirsizliği; D-005 zorunlu tasarım korunur. | Arama yöntemi/alanı, trial/step/süre bütçesi, patience/min_delta, seed'ler arasında ayar paylaşımı; Optuna zorunlu değil. |
| Değerlendirme | P-019–P-023/P-033: ana ROUGE-1/2/L F1, destekleyici BERTScore, uzunluk/maliyet ve ayrı factuality/kapsama tanıları; referans ile kaynak karşılaştırması ayrılır. | Otomatik factuality aracının kendi örneklerimizde duyarlılığı ve retrieval hatası; nihai yardımcı ölçüm/manuel alt küme. D-009 ve en az 20 gerçek başarısız özet korunur. |
| Görev B | P-028–P-030: özgün abstract'tan tema/kanıt kartı, kaynak kimliği→PMID, iddia desteği ve tüm korpus/azınlık/null bulgu kapsamı. | B0/B1 tercihi, bütçe/üretici ve tema yapısı; D-004 öğretim üyesiyle çözülür. Geniş vektör veritabanı veya 45 milyon makalelik retrieval sistemi gerekliliği çıkarılmaz. |

Literatürün tek hastalık, küçük veri ve Colab koşullarını birebir desteklemediği durum, gizlenecek kusur değil devredilecek belirsizliktir. Kesin temsil/model/metric kazancı veya bir eğitim saati tahmini üretilmez. Yeni kapsam/bütçe kararı gerektiğinde araştırmacıya kanıtlı seçenek sunulur; rehber sessizce yeniden tasarlanmaz.

## Riskler ve açık kararlar

- DR'lerin birbirini veya aynı birincil yayını tekrar etmesi bağımsız kanıt değildir. Birleşik rapordaki düzeltme bile özgün sürüm/tabloda yeniden denetlenir. Kurgusal örnekler gerçek gözlem diye taşınmaz.
- Önceki kaynaklarda yalnız "ön baskı" diye geçen bir yayının resmi kaydında yayıncı DOI'si bulunabilir; bu tek başına yayın sürümünün aynı sonuçları içerdiğini veya kaliteyi doğrulamaz. P-014 bu sürüm kontrolünün öncelikli örneğidir.
- OpenScholar'ın Nature sayfası planlama aracında açılamadı; yayın yokluğu veya genel erişim yasağı çıkarılmadı. S1/S2'de resmi kayıt/izinli sürüm kontrol edilir; erişilemeyen iddia doğrulanmış sayılmaz ve engel aşılmaz.
- PDF bulunamaması, DRM/lisans veya resmi kodun yokluğu erişim durumudur; otomatik alternatif kopya avı/bulk scraping yapılmaz. Okunamayan kaynak için ikincil iddiayı olumlu sonuca dönüştürme.
- Mevcut altı biyomedikal not, yöntem literatürünün doğrulanmış olduğu anlamına gelmez. Guide V/R/L etiketleri ile registry status'ları ayrı; yeni kontrol yalnız belirtilen claim'leri kapsar.
- D-004, D-006, D-011 konu onayı ve pilot sonrası D-005 ayrıntıları açık kalır. TD-001 Colab form sorunu bu literatür planının blokeri değildir; bilimsel runner kabulü öncesinde takip edilir. Plan 001 S3 exposure kayıtları korunur.
- P2/P3'ün büyümesi ders teslimini geciktirebilir: her ek kaynağa somut karar/claim ihtiyacı gerekir; aynı soruya gereksiz alternatif katalogları, model/metrik benchmark'ları veya kapsamlı insan değerlendirmesi organizasyonu eklenmez.

## Uygulama kanıtı

### Planlama checkpoint'i — onay öncesi tarihsel kayıt

Bu checkpoint'te henüz S0–S5 yürütülmemişti. Taslak hazırlığında mevcut main `c2b99bf` temizdi; politika, rehberler, v4, tamamlanan planlar, kayıtlar ve yerel DR'lerin ilgili bölümleri incelendi. Araştırmacının sonradan eklediği altı DR4–DR6 ayrı dosyası da incelemeye dahil edildi; başlangıçtaki bulunamama giderildi. Seçili resmi yayın sayfalarına yalnız aday kimliği/bağlantısı için bakıldı; PDF/ham yanıt dosyası kaydedilmedi, arşiv/not/registry kaydı açılmadı ve bilimsel claim doğrulama slice'ı başlatılmadı.

Taslak dışında mevcut proje belgeleri/config/kod/sonuç/registry değişmez. Bu tur dal oluşturma, stage, commit/push/merge, NCBI sorgusu, makale/model/tokenizer indirme veya deney yoktur. Yerel taslak bağlantı/içerik ve dosya koruma kontrolleri teslim öncesi yapılır; bunlar literatür doğrulamasının kabul kanıtı değildir.

**Taslak denetimi:** `uv --cache-dir .cache/uv run --locked --offline python -X utf8 -` ile salt okunur kontrol **PASS**: 25 benzersiz çekirdek satır (18 P1, 7 P2), ayrı P2/P3 ek listesi, altı slice, 12 yerel bağlantı ve zorunlu karar/dal/erişim alanları doğrulandı. Başlangıçtaki **43 tracked dosya** ve araştırmacının yeni ekledikleri dahil **17 ignore edilmiş ham girdi** SHA-256 karşılaştırmasında değişmedi. Özel iletişim değeri taslakta bulunmadı; değer yazdırılmadı. Yalnız bu yeni taslak dosyası izlenmiyor; HEAD `c2b99bf`, dal main ve staging boş. Yeni dosya için `git diff --no-index --check -- NUL <taslak_yolu>` whitespace kontrolü geçti. Kod değişmediği için birim test/Colab koşusu çalıştırılmadı.

### S0 — Kaynak envanteri ve kapsam / 9 Aralık 2026

**Yetki / Git başlangıcı:** Araştırmacı plan eklemeleriyle S0 ve S1'i birlikte onayladı. Başlangıç main `c2b99bf`, tracked çalışma ağacı temiz; yalnız araştırmacıya sunulan kök taslak izlenmiyordu. `fetch origin` ve `pull --ff-only origin main` → güncel; `switch -c plan/002-methodological-literature-verification` başarılı. Taslak active konumuna taşındı; eski taslak yolu korunacak ham girdi değildir, aynı planın tek kopyası artık buradadır. Uygulama main üzerinde yapılmadı.

**Envanter:** V4, altı ayrı güncel DR4–DR6 çıktısı, üç birleşik rapor, birleşik DOCX ve altı legacy rapor olmak üzere **17 ham yerel kaynak** mevcut ve Git dışında. Önceki planlama turundaki eksik çıktı durumu giderildi. İnceleme yöntem/iddia/karşılaştırma/versiyon ve kaynak bölümlerine odaklandı; her yan atıf doğrulanmış sayılmadı. Başlangıç hash'leri aşağıdadır; ham dosya içeriği yayımlanmaz.

| Yerel girdi | SHA-256 |
|---|---|
| `NLP_Donem_Projesi_Biyomedikal_Metin_Ozetleme_duzeltilmis_v4.docx` | `198c4e72844b44fa03dcc3d369a8697488c0dd9136d5e046d8768aad01eb528b` |
| `literature/current/Chatgpt Deep Research 4.md` | `9c6a607da4e94023d4cf00fef02b0f02fc59692f66a1603cc8b7335d0509e9bd` |
| `literature/current/Chatgpt Deep Research 5.md` | `6a895aa339c8813e5084347b835d68e7077ebedd4bb5daac5ccc8375125fb3f0` |
| `literature/current/Chatgpt Deep Research 6.md` | `2308d2137bb9b842d4d82b3d8bfce07f33c46be54052715cf84396bb2353fa2d` |
| `literature/current/Claude Deep Research 4.md` | `f5fb7f03bf1b7a9b81344ae698ce10816aa07cc6ef39e5372f67e1a3d4b2c739` |
| `literature/current/Claude Deep Research 5.md` | `462ad11df95683d30d50eda99806914334bc2f231dfc5dfe4f735d8db4cbed3c` |
| `literature/current/Claude Deep Research 6.md` | `551c3e91247ad67014333a1ff4e50660b0ba64e5f81eb69b40854445194017ad` |
| `literature/current/DR4_Birlesik_Rapor.md` | `3d0b3636250d8773e6af023311da71d3dabac053890708825b4a0ffe0722c00d` |
| `literature/current/DR4_DR5_DR6_Proje_Rehberi.docx` | `d4d216fbeead797f0e592cd20582d3064be10b3fea0469783fd467127aa36685` |
| `literature/current/DR5_Birlesik_Rapor.md` | `7b6f1929acd313c65345ca2e417078f707783ef0aeeeaff862003f85169857a7` |
| `literature/current/DR6_Birlesik_Rapor.md` | `058496004880df3b69e8b18a33496c0aaba360e3e9145594c7a8d150469a6af4` |
| `literature/legacy/Chatgpt Deep Research 1.md` | `2d1408d8dee75f9158c1e931928be4a7d786fe3f1d9188c0a0dac23a9c0e3e96` |
| `literature/legacy/Chatgpt Deep Research 2.md` | `baedb865c74455f9ec3f173d309a6287c574e1971794fcca3a0831c6edb30662` |
| `literature/legacy/Chatgpt Deep Research 3.md` | `9abce172250f8c38799e9cb4f5a453e5c3c9c985b5deabb73dbb9279ec2ef7c2` |
| `literature/legacy/Claude Deep Research 1.md` | `29a10462bb16c3a5cf1595866eb23166d0902f9907999d49de62c3b01c7b7aa6` |
| `literature/legacy/Claude Deep Research 2.md` | `b77ae1fcfe1790ede5d4a9aed607aeae77bccaa2ef2af583549c8d91ff007d74` |
| `literature/legacy/Claude Deep Research 3.md` | `194674c8e29191ca54d376251190b9af76a820e4e088af5f13a2c7e5638288f4` |

**Yöntem → kaynak eşleştirmesi:** A/full-text ve baseline P-007/P-008; üreticiler P-009–P-012/P-031; uzun metin seçimi/hiyerarşi P-011/P-012/P-015–P-018/P-032; full FT/LoRA P-013/P-014; küçük veri P-018/P-025; HPO/early stopping/randomness/CV/seçim yanlılığı P-024–P-027/P-034; referans metrikleri ve factuality P-019–P-023/P-033; B sentezi/retrieval/atıf P-028–P-030. Böylece sekiz talep alanı kaynak veya açık aktarım sorusuyla eşlendi.

**Öncelik ve daraltma:** LongT5, LED, Summⁿ ve DANCER P1'dir. HPO/randomness/CV kaynakları korunur; Prechelt early stopping P2'ye somut dayanak olarak eklendi. MiniCheck tek zorunlu ayrıntılı P2 factuality inceleme adayıdır. AlignScore ve QAFactEval'in resmi başlık/venue sayfaları gözden geçirildi; şimdilik bu ikisi için ek not/arşiv veya uygulama taahhüdü yok. QLoRA koşullu kalır: yalnız 4-bit inference kullanımı QLoRA fine-tuning demek değildir. SUSIE, LongEval, FactPICO, Nursal–Mitchell/Hwang ve alternatif üreticiler, gerçekten kullanılacak bir claim veya seçim gerekçesi gerektirirse S3 çalışma kümesine eklenir. P3 başlangıçta ertelendi; araştırma sorusuna katkı yoksa eklenmeyecek.

### S1 — Bibliyografik kimlik, sürümler ve claim haritası / 9 Aralık 2026

**Teslim:** Registry'ye **P-007–P-034 arasında 28 yeni kayıt** ve mevcut düzene uygun 28 anlamlı paper note eklendi. Mevcut altı biyomedikal kayıt/not aynen korundu. Yeni çalışma kümesi **22 P1 + 6 P2**, bütün yeni kayıtların bilimsel doğrulama durumu **metadata_verified**; erişim `pending`, arşiv `null`. DOI bulunmayan resmi kayıtta null kullanıldı; özellikle LongDocFACTScore için ACL ID'sinden DOI türetilmedi. S0 tablosu onay kapsam snapshot'ı, registry tek güncel indeks, notlar claim eşleştirmesinin tek sahibidir.

**Resmi metadata dayanağı:** ACL Anthology'nin citation/DOI/venue alanları, JMLR ve PMLR yayın sayfaları, arXiv sürüm kayıtları ve uygun kayıtlar için resmi PubMed/PMC/KIT/Springer bibliyografik alanları kullanıldı. Her notta gerçek kontrol URL'leri, tarih, seçilen sürüm, kimlik ve ilgili DR/protokol izi var. Bazı kod/model/data bağlantıları doğrudan yayın sayfasından izlendi; diğerlerinde yalnız metadata sayfasında bulunamama kaydedildi, bütün yayında yokluk iddia edilmedi. Model card ve proje sayfaları yalnız metadata için okundu; paket/kod/weights/veri seti indirilmedi veya çalıştırılmadı.

**Önemli sürüm/kimlik sonuçları:**
- Longformer `2004.05150v2` LED'i ekliyor; encoder ile encoder–decoder ayrımı korundu.
- Summⁿ için ACL 2022 `2022.acl-long.112`, PEGASUS için PMLR/ICML yayın sürümü seçildi; ilgili preprint'ler ikinci bağımsız kaynak sayılmadı.
- Chen, doğru 2025 Nature Communications başlığı ve `10.1038/s41467-025-56989-2` ile eşlendi; bu kimlik kontrolü Tablo 4 skorlarının doğrulaması değildir.
- OpenScholar'ın yayımlanan başlığı `Synthesizing scientific literature with retrieval-augmented language models`, yıl 2026 ve DOI `10.1038/s41586-025-10072-4` resmi PubMed kaydıyla eşlendi. Farklı başlıklı 2024 arXiv sürümü aynı kaynak ailesine bağlandı; sonuçlarının eşdeğerliği varsayılmadı.
- Shernazarov arXiv v1, CS & IT yayın bilgisi ve ilişkili `10.5121/csit.2026.160601` DOI'sini bildiriyor. “Yalnız preprint” etiketi otomatik kopyalanmadı; yayıncı sürümünün içerik karşılaştırması S3'e açık.
- Prechelt 1998 basım yılı, Springer'ın 2002 çevrimiçi tarihi ve KIT repository DOI'si ayrı kaydedildi; yeni/ayrı çalışma gibi sayılmadı.
- DANCER arXiv v3 kimliği doğrulandı; IEEE DOI landing'i araçta erişilemedi. LoRA ve BERTScore arXiv kimlik/sürümleri doğrulandı, OpenReview yayın kaydıyla tam sürüm eşleştirmesi erişim engeli nedeniyle açık. Bu ilişkiler nitelikli kaydedildi; bütün yayın sürümleri karşılaştırıldı iddiası yok.

**Claim haritası:** Her notta `P-xxx-C01` hedefi, DR/protokol izi, beklenen birincil kaynak konumu ve `pending_S3` durumu var; toplam **28 başlangıç claim/denetim sorusu grubu**. Özellikle LoRA kıyasının ayar adaleti, LongT5 bağlam satırları, Manakul test seçimi satır farkı, Summⁿ hedef eşleme, PEGASUS küçük-veri, Chen kalite boyutları ve LongDocFACTScore veri/metric/korelasyon ayrımı birincil metin doğrulamasına bağlandı. Sayısal alt iddialar S3'te gerekirse ayrı satırlara bölünecek; gruba soru yazılması bir sonucu doğrulamaz. S1 bilimsel kanıtı `supported` seviyesine yükseltmedi; C-001/C-002 değişmedi ve literatür iddiaları için gereksiz yeni C/D kaydı açılmadı.

**Erişim ve sınır:** OpenReview sayfaları browser verification; daha sonra PMC metadata sayfası da browser challenge gösterdi. Bu hostlarda yeniden deneme yapılmadı, challenge/proxy/IP değiştirme yolu kullanılmadı. IEEE DOI sayfası erişilemedi. Önceden başarılı resmi kimlik alanları ile erişilemeyen yayın/sürüm ilişkileri ayrı notlandı; erişim başarısızlığı veri yokluğu ya da sıfır sayılmadı. NCBI API/EFetch/korpus pipeline'ı veya özel iletişim adresi kullanılmadı. S2 arşiv, lisans uygunluğu ve S3 bilimsel sonuç doğrulaması başlamadı.

**Kalanlar:** D-004, D-006, D-005 pilot sonrası ayrıntılar ve D-011 ders sorumlusu konu onayı açık; TD-001 ve mevcut registry notlarının sınırlılıkları korunuyor. Yeni model/temsil/metric uygulama kararı alınmadı. Kontrol sonucu ve seçili stage/commit/push kanıtı teslimde doğrulanır.

**S0–S1 kabul kontrolü:** `uv --cache-dir .cache/uv run --locked --offline python -X utf8 -` ile salt okunur denetim **PASS**: registry'de 34 benzersiz paper ID (6 eski + 28 yeni), yeni kayıtlarda 22 P1/6 P2, benzersiz DOI/kimlikler, sürüm/kaynak URL alanları, 28 `metadata_verified` durumu ve 28 `pending_S3` claim grubu doğrulandı. Yeni notlarda literal `not_checked_S3` ile henüz incelenmeyen alanlar ayrıldı; DR dosya/satır izleri mevcut dosyalarla eşleştirildi. **146 yerel Markdown bağlantısı**, kod bloğu dengesi, AGENTS <80 satır ve tek active plan geçti. Eski altı registry kaydı/notu, kod/config/sonuç/uv ve D/C/TD dahil değişmesi gerekmeyen **36 tracked dosya** ile **17 ham kullanıcı girdisinin** SHA-256 değerleri aynı; ham girdiler ignore durumunda. Paylaşılabilir dosyalar özel iletişim değeriyle değer yazdırılmadan tarandı; bulunmadı. Git yazar kimliği hash'i aynı ve main `c2b99bf` değişmedi. `git -c core.excludesFile= diff --check` geçti. Kod değişmediği için birim test/Colab/API koşusu çalıştırılmadı. Seçili stage gizlilik/içerik kontrolü ve plan dalı commit/push referansları teslimde ayrıca doğrulanır.

**Kayıt kararı:** Yeni bilimsel sonuç veya deneysel üstünlük iddiası yok; CLAIMS ve DECISIONS değiştirilmedi. Gerekçeli plan öncelikleri/izin bu planda, erişim sınırlılıkları ilgili notlarda; her erişilemeyen yayın için teknik borç üretilmedi. TD-001 açık kaldı. Registry ve paper note dışında ikinci literatür indeksi veya ayrı kapsamlı rapor oluşturulmadı.

## Kapanış / mevcut durma noktası

Bu plan henüz kapanmadı. S0–S1 teslimi araştırmacı incelemesine sunulur; **S2–S3 ayrıca değerlendirilene kadar durulur**. S4/S5 başlamadı; main merge onayı yok ve yapılmayacak. Rutin commit/push yalnız aktif plan dalınadır. Sonraki korpus planı başlatılmaz.
