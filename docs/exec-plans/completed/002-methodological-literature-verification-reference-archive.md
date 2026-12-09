# Plan 002 — Methodological Literature Verification and Reference Archive

**Durum / tarih:** Tamamlandı; araştırmacı kapanışı ve main merge/push onayladı / 9 Aralık 2026. S0–S2 kabul edildi; geniş S3/S4 bilimsel incelemeleri yapılmadan ilgili gelecek planlara devredildi (D-014).

**Araştırmacı onayı:** S2 kabul edildi; ihtiyaç odaklı plan öncesi literatür doğrulaması D-014 ile onaylı. Bu teslimde yalnız P-048/P-049 yerel arşiv kontrolü, korpus/parser için kritik claim triyajı, kalıcı çalışma kuralı ve kapsam/kapanış hazırlığı var. Geniş S3/S4 gelecek planların hazırlığına devredildi. Yeni plan, model/temsil/eğitim kararı, indirme, deney veya main merge yok.

**Uygulama dalı:** `plan/002-methodological-literature-verification`; güncel main `c2b99bf` tabanlı dal zaten mevcut, başlangıç HEAD/origin plan `f07a3cc`. Bu tur `fetch origin` ile uzak main ve merge-base doğrulandı; dal yeniden oluşturulmadı. Mevcut 34 yerel belge/not değişikliği korunarak kapsam güncellendi. Plan active konumunda tek dosyadır.

**Guide aşaması:** P0 fizibilitesi sonrası, korpus/temsil/değerlendirme kararlarını destekleyen yöntemsel literatür doğrulaması. Plan numarası 002, Guide P2 pilot aşaması değildir.

## Amaç, kapsam ve kapsam dışı

DR4–DR6 öncelikli olmak üzere önceki araştırmalardaki güncel projeyle uyumlu NLP yöntemlerinin birincil kaynaklarını belirle; bibliyografik kimlik/sürüm ve kararları etkileyen iddialarını doğrula; izinli PDF/tam metinlerini uygulama sırasında mevcut literatür düzenine kazandır. Çıktı, ilgili kaynağa ve deney koşullarına geri dönülebilen bir referans arşivi ile gerekçeli yöntem seçenekleridir. Bu çalışma sistematik derleme veya bütün NLP literatürünü kapsama iddiası taşımaz. Ders teslimi öncelikli, yayın hazırlığı ikincildir.

İlk taslaktaki 25 aday korunarak S1 envanteri 51 yöntemsel kayda genişletildi: 23 P1 ve 28 P2; bunlardan biri birincil teknik model card kaydıdır. Mevcut altı biyomedikal denetim kaydı ayrı tutulur. Sayı kota değildir; gerekçe ve güncel önceliğin tek sahibi registry'dir. P3 yalnız koşullu backlog. Kaynak incelemek o yöntemi veya yeni deneyi uygulama kararı değildir. S0–S2 kabul edildi. D-014 ile ayrıntılı bilimsel inceleme ilgili geliştirme planından önce karar ihtiyacı derinliğinde yapılır; tüm envanteri önceden ayrıntılı okuma kapanış koşulu değildir.

**Kapsam dışı:** Parkinson eğitim/abstract korpusunun toplanması, Plan 001 sorgularının yeniden çalıştırılması, yeni hastalık seçimi, veri şeması/parser pipeline'ının uygulanması, pilot makale seçimi, model/tokenizer/veri seti ağırlık veya paketlerinin indirilmesi, inference, HPO araması, eğitim, GPU deneyi ve nihai N kararı. Resmi kod/checkpoint/veri setlerinin bağlantı ve lisans bilgisi kaydedilebilir; içerikleri indirilmez ve kodları çalıştırılmaz. Korpus/parser çalışmaları sonraki ayrı planın konusudur (önerilen Plan 003); Plan 001 S4 devir tablosu korunur.

D-011 Parkinson seçimi ve ders sorumlusu onayı takibi; D-004 Görev B model koşulu; D-006 minimum 200, tercih 250–300, koşullu 400–500 ve ana N dışında bağımsız 10 pilot açık çerçeveleri değişmez. D-005'in validation HPO, early stopping ve 5 dış grup fold'u × training seed 23/42/7 gereklilikleri korunur; G1/G2/R1 için 45 ana eğitim ve ilave HPO/pilot/inference bütçesi vardır. Kesin ayar/bütçe bu literatür planında zorla sabitlenmez. D-009'un hedefli manuel kontrolleri ve en az 20 gerçek başarısız özet analizi korunur; kapsamlı kör/çok değerlendiricili çalışma zorunlu hale getirilmez.

## Girdiler ve kayıt bağlantıları

- [AGENTS](../../../AGENTS.md), [Workflow](../../AGENT_WORKFLOW.md), [PROJECT_CONTEXT](../../PROJECT_CONTEXT.md), [Ultimate Guide](../../ULTIMATE_PROJECT_GUIDE_v1.1.md), [Training Protocol](../../MODEL_TRAINING_PROTOCOL.md), [execution plan şablonu](../TEMPLATE.md).
- [Tamamlanan Plan 000](../completed/000-project-initialization.md) ve [Plan 001](../completed/001-disease-selection-feasibility.md): altyapı/erişim kanıtı, kabul edilmiş fizibilite, sınırlılıklar, S4 veri devri ve S5 kapanışı. Plan 000'daki boş registry ifadesi tarihsel; Plan 001'den kalan altı biyomedikal denetim kaydı güncel registry'de 51 yöntemsel kayıttan ayrı korunur.
- [DECISIONS](../../DECISIONS.md) D-001–D-012; [CLAIMS](../../CLAIMS.md) C-001/C-002; [Tech Debt](../tech-debt.md) TD-001; [registry](../../literature/registry.yaml) ve mevcut `papers/10-corpus-and-quality-audit/P-001`–`P-006/note.md` notları. Bu kayıtlar silinmez veya yöntem makaleleriyle karıştırılmaz.
- Yerel `docs/NLP_Donem_Projesi_Biyomedikal_Metin_Ozetleme_duzeltilmis_v4.docx`: özellikle yöntemler/validation, değerlendirme, B sentezi, hata analizi ve teslim koşulları. Güncel araştırmacı kararları eski kapsam ifadelerinin yerine geçer; eski görev/veri sayısı varsayımları taşınmaz.
- `docs/literature/current/`: `Chatgpt Deep Research 4/5/6.md` ve `Claude Deep Research 4/5/6.md` — araştırmacının bu planlama turunda eklediği altı ayrı çıktı; `DR4/5/6_Birlesik_Rapor.md` ve `DR4_DR5_DR6_Proje_Rehberi.docx`. İki aracın raporları ile birleşik düzeltmeler ayrı provenance olarak korunur.
- `docs/literature/legacy/`: her iki aracın DR1–DR3 raporları. Taşınacaklar: generative/extractive yöntemler, adil adaptasyon karşılaştırması, metrik sınırları, özgün abstract üzerinden PMID kanıtı ve kaynak izlenebilirliği. Emekli görev/hedef tasarımları, eski eğitim verisi aritmetiği ve doğrulanmamış donanım/süre tahminleri taşınmaz.

DR metinlerinin ilgili yöntem, deney tablosu, sınırlılık ve kaynak bölümleri planlamada incelendi. Bunlar **kaynak adayı ve doğrulanacak iddia sağlar**; raporda "doğrulandı" yazması yeni paper note'un doğrulaması sayılmaz. Guide'ın V/R/L geçmiş etiketleri de mevcut registry'nin `verification_status` alanına otomatik çevrilmez.

## Güncellenmiş araştırma kapsamı ve S1 kaynak envanteri

Kanonik bibliyografya, kesin S1 önceliği ve metadata kanıt URL'leri [registry](../../literature/registry.yaml) içindedir; bu plan ikinci makale indeksi tutmaz. P-007–P-057 arasında 51 yöntemsel kayıt var (23 P1, 28 P2); P-001–P-006 önceki kapsamlarıyla korunur. Tüm yeni yöntem kayıtları yalnız `metadata_verified`; kaynak claim'leri `pending_S3`, arşiv `pending/null`. Kaynak notlarındaki `P-xxx-C01` soruları proje CLAIMS'indeki C-001/C-002 ile aynı şey değildir.

| Araştırma sorusu / kayıt grubu | S1 kapsamı ve yeni katkı |
|---|---|
| RQ-REP: genel uzun metin | LongT5 P-011, Longformer/LED P-012, Summⁿ P-017 ve DANCER P-032 **P1**. İlk taslaktaki üç P2 yükseltildi, DANCER koşullu listeden P1 envantere alındı. Pilault P-016 ve PEGASUS P-018 P2 kaldı; yöntemin güçlü olması kendi verimizde kazanacağı anlamına gelmez. |
| RQ-MODEL: domain üreticileri | P-035–P-042: MedGemma report/sürümleri, resmi MedGemma 2 model card, SciFive, BioBART, Clinical-Longformer, BioMistral ve PMC-LLaMA; tümü gerekçeli **P2**, encoder/generator ayrımı zorunlu. P-053 Nursal–Mitchell genel/domain karşılaştırma kaynağı P2; DR4'te zaten bulunduğu için bulgu yeni keşif diye sunulmaz. |
| RQ-REP: domain compact seçim | P-043–P-052, P-054–P-057: encoder, embedding, MeSH/UMLS/graph, entity, yapı ve hibrit kaynakları. **Xia P-049 P1**; doğrudan genel/domain extractive kıyası temel temsil sorusuna yakın. Diğer yeni kaynaklar görev/kontrol/maliyet aktarımı belirsiz olduğundan P2. |
| RQ-EVAL: factuality | P-022 LongDocFACTScore P1; **P-033 MiniCheck P2 ayrıntılı inceleme**. AlignScore ve QAFactEval'in resmi kimlikleri kontrol edildi; koşullu alternatifler, ayrı uygulama yükü yok. P-019–P-023 referans benzerliği/kaynak sadakati ayrımını korur. |
| RQ-TRAIN | P-024–P-027 HPO, randomness/early stopping, CV varyansı ve seçim yanlılığı P1; P-034 Prechelt P2. Kaynaklar korundu. Kesin search/patience/seed paylaşımı pilot sonrasında; D-005 gereklilikleri opsiyonel olmaz. |
| RQ-B | P-028 MS² ve P-029 ALCE P1; P-030 OpenScholar, P-055 MedCPT ve P-056 BioMDSum P2. Retrieval/atıf/kapsama ve MDS farklı rollerdir; yalnız top-k belge kullanmak korpus kapsamını kanıtlamaz. |

**Çıkarılan kaynak yok:** İlk 25 aday silinmedi; DANCER/MiniCheck/Prechelt önceki ek adaylardan kayıtlı envantere geçti. Yeni genişletme 23 kayıt ekledi. BiomedBERT/PubMedBERT iki bağımsız makale sayılmadı (P-044); Clinical modelinin iki arXiv başlığı ile JAMIA sürümü tek ilişkili yayın ailesinde (P-040), içerik eşitliği henüz doğrulanmadı. P3 SciFact/FActScore/PRIMERA/PaperQA2 gibi tamamlayıcı adaylar ancak somut ihtiyaçla ele alınır; yeni registry/not üretimi veya tam inceleme taahhüdü yok.

### Uzun bağlamlı domain modelleri: görev sınırı ve S2/S3 çıkarım alanları

Her anlamlı model için notta mimari/parametre (toplam, aktif ve ek bileşen ayrımı), ilan edilen maksimum bağlam, gerçek pretraining/FT/inference girdi uzunluğu, domain corpus/adaptasyon/cutoff, doğrudan full-text→abstract deneyleri, genel model karşılaştırması, full FT/LoRA/QLoRA, ağırlık erişimi/lisans ve contamination ayrı incelenecek. Bu alanların S1'de yalnız resmi metadata/karttan görülenleri yazıldı; görülmeyen `not_checked_S3`, hiçbir Colab koşusu ölçülmüş sayılmaz.

| Aday / not | S1 sınıflandırması ve kontrol sınırı |
|---|---|
| MedGemma / P-035 | Gemma 3 decoder-only; 4B/27B aileleri. DR4'te adı zaten var. Report'un arXiv v4'ü ve ilişkili Nature Medicine DOI'si ayrı sürüm; deney içeriği eşitliği S3. |
| MedGemma 1.5 / P-036 | Resmi 4B multimodal kartı uzun context bildiriyor; EHR/görüntü/QA kapsamı scientific abstract deneyi değildir. |
| MedGemma 2 / P-037 | 9 Aralık'ta resmi güncel kart: Gemma 4 E4B/A4B; aktif/effective/toplam parametre ayrımı gerekiyor. Bu bir model card, hakemli makale değil. Kart ana metni ile eski aileyi anlatan sayfa özeti çelişiyor; çelişki kaydedildi. Context desteği ile özetleme/FT kanıtı ayrı. |
| SciFive / P-038 | T5 encoder–decoder, PubMed/PMC varyantları. Metadata'da QA/NER/RE/NLI; long-context veya full-article abstract başarısı varsayılmaz. |
| BioBART / P-039 | BART encoder–decoder; PubMed abstract domain adaptation. Hangi summarization input/target'ı kullanıldığı S3; kompakt gövde temsili olası kullanım, kanıtlanmış üstünlük değil. |
| Clinical-Longformer / P-040 | Klinik sparse-attention **encoder-only**, üretici değil; gerekçeli selector/temsil adayı. Klinik not ve bilimsel gövde ayrılır. |
| BioMistral / P-041 | Decoder-only 7B; resmi kartın sequence-length tablosu ile mimari maksimum/gerçek özetleme deneyi aynı bilgi değil. QA kanıtı doğrudan A'ya taşınmaz. |
| PMC-LLaMA / P-042 | LLaMA decoder; 7B/13B sürümleri ayrı. PMC corpus adı uzun bağlam kanıtı değildir; ön eğitim/summarization benchmark overlap ve lisanslar S3/S2'ye açık. |

Model araştırması bu altı başlangıç ailesiyle sınırlanmadı: sürümler, karşılaştırmalı P-053 ve yeni temsil/hibrid kaynakları eklendi. Klinik LED veya başka yeni üreticiler yalnız açık kalan doğrudan kanıt/uygulanabilirlik sorusunu çözerse eklenir; geniş model kataloğuna dönüşmez. İki satırlık metadata'dan "doğrudan deney yoktur" diye bütün literatür için yokluk iddiası kurulmaz.

### Biyomedikal kompakt temsil aileleri

| Aile / notlar | S3'te incelenecek yöntemsel katkı ve sınır |
|---|---|
| BioBERT P-043, BiomedBERT/PubMedBERT P-044, SciBERT P-045, BioLinkBERT P-046 | Cümle/paragraf encoding, pooling, önem ve çeşitlilik seçimi; encoder-only. QA/NER/citation pretraining, doğrudan sentence salience veya abstract üretimi kanıtı değildir. |
| BioSentVec P-047, MedCPT P-055 | Bilimsel/klinik similarity, retrieval/reranking. Benzerlik/önem/çeşitlilik ayrılır; query-free salience için değişiklik gerekir. Hedef abstract retrieval query yapılamaz. |
| BioWordVec P-048, Plaza P-050 | MeSH/subword ve UMLS kavram/ilişki/semantic graph; UMLS erişim ve entity linking maliyeti ayrı. Makaleye atanmış MeSH/keywords abstract bilgisi taşıyabilir; varsayılan selector girdisi yapılmaz. Genel ontology ile makale hedefinden türetilen özellik ayrılır. |
| Xia P-049, BioBERTSum P-052, KeBioSum P-057 | Genel/domain extractive kıyasları; sentence-position, PICO/knowledge-adapter ve yapı bilgisi. Bilimsel/klinik/temel araştırmaya uyum ve supervised train-label sınırları incelenecek. |
| Entity-driven P-051, BioMDSum P-056 | Entity-aware encoder–decoder ve extractive→abstractive zincirleri. Aynı generator tutulmadan elde edilen iyileşme sadece temsil etkisi sayılmaz; multi-document görev A'ya eşitlenmez. |
| SumPubMed P-054 | Xia'nın single-document kaynağını Cohan PubMed ile karıştırmamak; gerçek input/target/abstract çıkarma/bölüm yapısı ve olası ön eğitim çakışması. Veri seti indirilmeyecek. |

**Xia / P-049 özel devir:** DOI 10.1145/3766905, başlık ve üç yazar resmi yayıncı arama kaydı ve kurumsal kayıtla doğrulandı. Kurum yılı 2025, yayıncı cilt kaydı 2026; kesin online/issue history açık. Public abstract single ve multi-document extractive deneyleri bildiriyor; SumPubMed, Cochrane, MS² adlarının ve model/konfigürasyon karşılaştırmalarının ayrıntısı S3'te doğrulanacak. Encoder–decoder mimarisinin deneyde encoder olarak kullanılması onu o deneyde abstractive generator yapmaz. Resmi DOI/ACM sayfası araçta açılamadı; kurumsal metadata erişilebilir. Erişim engeli aşılmadı; PDF/ön baskı eşdeğerliği ve lisans S2, tüm sayısal bulgular S3.

### Görev ayrımı ve kontrollü temsil hipotezi

Altı görev notlarda ayrı tutulur: (1) bilimsel tam gövde→yazar abstract'ı, (2) abstract→kısa özet, (3) klinik doküman/hasta notu özeti, (4) biyomedikal QA, (5) extractive summarization ve (6) multi-document literature synthesis. NER/RE/NLI ve representation pretraining ayrıca destekleyici görevlerdir. Bir görevdeki skor diğerinin performansı olarak aktarılmaz.

**H-REP-01 — sınanmamış araştırma sorusu:** Aynı makale gövdesi ve temizleme, aynı abstract üreticisi/tokenizer revision'ı, aynı toplam üretici input bütçesi (prompt/başlık/özel token dahil), aynı fold/seed/FT-LoRA/decoding/çıktı/metric koşulları altında, genel ve biyomedikal temsil seçicilerini değiştirmek hangi farkı yaratır? Amaç salience, diversity, kritik bilgi/kanıt korunumu ve son abstract etkisini ayırmaktır. Aynı selector algoritmasında genel/domain encoder değişimi ile MeSH/graph gibi farklı algoritmalar ayrı kontrastlardır; her fark yalnız domain bilgisine atfedilmez. Selector'ın toplam tarama/token/çağrı süresi ve ek eğitimi hesaplanır. Bu soru kaynak incelemesidir; yeni deney matrisi veya kesin yöntem kararı değildir.

Hedef abstract inference seçicisine verilmez. Supervised selector için target-derived etiket yalnız ilgili train fold'unda türetilir; validation referansı yalnız değerlendirme/ayar seçimine, dış test referansı final değerlendirmeye ayrılır. Diğer fold'un train'inde görülen örneğin sonucuyla global selector seçilmez. Pretrained encoder/generator veri örtüşmesi, çalışma ailesi ve Plan 001 S3 development exposure koruması ayrı kontrollerdir.

### DR örtüşmesi ve yeni çalışma

- **Zaten kapsanan:** DR4/5 uzun bağlam, truncation, bölüm seçimi, chunking ve hiyerarşi; DR6 reference/factuality/coverage; legacy DR1 generative domain modelleri, DR2 domain encoder/metrik adayları, DR3 retrieval/atıf. Aynı arama yeniden yürütülmedi; mevcut P-007–P-034 kimlik kayıtları korundu.
- **Derinleştirilen:** SciFive/BioBART/PMC-LLaMA ve DR4 MedGemma/Nursal izleri; artık görev/mimari/bağlam/parametre/izin/corpus/contamination matrisiyle sınırlanıyor. Bunlar yeni model keşfi olarak sunulmaz.
- **Yeni hedefli keşif:** Güncel MedGemma report/kart sürümleri; Clinical encoder sınırı; Xia genel/domain extractive kıyası; BioSentVec/MedCPT, MeSH/UMLS/semantic graph, BioBERTSum/KeBioSum, entity ve hybrid kaynakları. Her notta DR konum izi veya yeni talimat kökeni bulunur. KeBioSum PICO bilgisini bütün temel bilim kayıtlarına zorla dayatmak için gerekçe değildir.
- **Kanıt boşluğu:** Sabit üretici + tam eşit token bütçesi + eşit adaptasyon/evaluation ile sadece domain representation etkisini ayıran doğrudan biyomedikal A deneyi S1'de henüz doğrulanmadı. Bu, böyle yayın bulunmadığı veya literatür boşluğunun kesinleştiği iddiası değildir; L09/P-015'in eşit üretici penceresi, Xia'nın encoder kıyasları ve KeBioSum'un knowledge injection'ı S3'te birlikte sınanacak.
- **P2 factuality kararı:** MiniCheck detailed review kapsamına alınır; skor, doğruluk/üstünlük veya nihai metric seçimi yapılmadı. AlignScore/QAFactEval ancak ihtiyaç halinde ek ayrıntı; üç aracın uygulanması şartı yok.

## Doğrulama ve arşivleme yöntemi

1. **Kimlik ve sürüm:** Başlık, yazarlar, yıl, yayın türü/venue, DOI ve varsa arXiv ID/sürümü resmi yayıncı/ACL/JMLR/OpenReview/arXiv kaydıyla karşılaştırılır. Erken sürüm ile yayımlanan sürüm tek çalışmanın ilişkili sürümleridir; yanlışlıkla iki bağımsız kanıt sayılmaz. Atıf verilen sürüm ile okunan/indirilen sürüm açıkça eşleştirilir; düzeltme/geri çekilme durumu erişilebilen resmi kayıttan kontrol edilir. Teknik rapor/preprint hakemli yayın diye etiketlenmez.
2. **İzinli erişim:** Resmi açık PDF/HTML veya yazarın/kurumun izinli kopyası tercih edilir. Görülebilir bağlantı, sınırsız yeniden kullanım/yayımlama izni sayılmaz; paper, kod, model ve veri lisansları ayrı kaydedilir. Birincil metadata bulunup tam metne erişilemiyorsa durum açık kalır; ikincil özetle claim doğrulanmaz. Engelde durulur; proxy, IP değiştirme veya kısıt aşma yoktur.
3. **Yerel arşiv:** `docs/literature/papers/<category>/<paper_id>/<author-year-short-title-version>.<pdf|html>` mantıksal yolu kullanılır; Tam metin ve ham ekler hedefli ignore kurallarıyla Git dışıdır; note.md ve registry izlenir. İndirilen dosyada format/içerik kontrolü yapılır (PDF yerine hata HTML'i kabul edilmez), SHA-256, gerçek UTC erişim zamanı, kaynak URL, sürüm ve izin dayanağı kaydedilir. Önceden aynı sürüm/hash varsa tekrar indirilmez; yeni sürüm eski dosyanın üzerine yazılmaz. Drive'a erişim varsayılmaz; izinli konuma kopyalanırsa aynı hash ile doğrulanır. Ham yanıt/DR/PDF Git'e eklenmez.
4. **Paper note:** Araştırma sorusu ve görev; veri seti/kökeni ve split; model/checkpoint/tokenizer; kaynak/çıktı bütçesi; full FT/LoRA/quantization; HPO, seed ve early stopping; metrik/ölçek; karşılaştırılan koşullar; ilgili önemli sonuç ve sınırlılıklar yazılır. Bildirilmeyen alan `not_reported`, incelenmeyen alan `not_checked` kalır; varsayımla doldurulmaz. Özgün bulgu, bizim projeye önerimiz ve pilotta test edilecek hipotez ayrı alt alanlardır.
5. **Claim denetimi:** Her karar etkileyen DR iddiası için aynı notta küçük satır: `claim_id`, DR dosyası+bölümü/tablosu, iddianın kısa özeti, okunan sürüm, PDF sayfası + basılı sayfa veya bölüm/tablo/şekil, gerçek koşullar/payda/ölçek, sonuç (`supported / qualified / contradicted / unverifiable`), projeye aktarım sınırı. Gerekirse kısa alıntı; uzun telifli pasaj kopyalama yok. Notlar arası aynı kaynak tekrarlanmaz; plan çapraz bağlantı verir.
6. **Uygulama kaynakları:** Makale/yazar sayfasından resmi implementasyon, checkpoint/model card ve veri seti sayfaları doğrulanır; URL ve gerekiyorsa commit/revision kaydedilir. Bulunamazsa `not_found`, resmi aidiyet belirsizse `unverified` denir. Fork, resmi implementasyon gibi gösterilmez. Repo lisansı makale/veri/model lisansına aktarılmaz; hiçbir kod veya model çalıştırılmaz.

### Gelecek planlarda gerektiğinde denetlenecek iddialar ve ayrışmalar

| DR'deki sorun / iddia grubu | Birincil kontrol ve beklenen kayıt |
|---|---|
| DR4: doğrudan full FT–LoRA kıyası bulunamadığı söylenen rapor ile bulunan çalışma; LoRA kazancının yorumu | P-014'in kimliği, yayın sürümü, aynı checkpoint/input, gerçek veri miktarı, seed ve iki adaptasyonun tuning bütçesi. LoRA temel makalesi P-013 ile göreve özgü iddia ayrılır. |
| DR4: LongT5 boyut/bağlam farkları ve az-veri PEGASUS sayıları | P-011/P-018'nin ilgili tablo satırları, eğitim örneği, tokenizer, model ve metric koşulları. Bizim N veya Colab süremiz için interpolasyon yapılmaz. |
| DR5: Manakul +1,43 / +1,40 ve yalnız test seçiminin değişip değişmediği | P-015 Ek Tablo 11'de tam iki satırın kimliği; eğitim ve test girdileri ayrı kaydedilir. Birleşik raporun düzeltmesi de yeniden birincil kaynaktan kontrol edilir. |
| DR5: bölüm kotası için yayımlanmış örnek ile optimum/üstünlük iddiası; her chunk'a tüm hedef | P-016/P-017 ve gerektiğinde DANCER/SUSIE/kotalı ön işleme kaynağı. Yöntem tarifi ile kontrollü ablation ayrılır; training hedefi, oracle erişimi ve toplam çağrı/token maliyeti kaydedilir. |
| DR6: Chen kimliği/Tablo 4; insan tercihiyle doğruluk veya tamlığın eşitlenmesi | P-023 ve kullanılıyorsa Nursal–Mitchell/Hwang: değerlendirici, aday sayısı, örnek/payda, endpoint ve aktarılmış/yeniden ölçülmüş skor ayrımı. |
| DR6: LongEval/LongSciVerify/LongDocFACTScore, veri setine ait uyum sayıları ve korelasyonun yorumu | P-022 ve ilgili LongEval kaynağı: protokol/veri seti/metrik, kaynak erişimi, summary/sentence düzeyi, τ ile doğruluk yüzdesi, kaynak gövde ile yazar abstract'ı karşılaştırması ayrılır. |
| DR/rehber protokol önerileri: küçük validation, seed ve fold belirsizliği | P-024–P-027: yayınların gerçekten desteklediği sınırlı ilkeler çıkarılır. 5×3/23-42-7 araştırmacı tasarımıdır; literatürün optimum seed sayısı sonucu olarak sunulmaz. |
| Legacy DR3: atıf varlığı, kanıt desteği ve korpus kapsamı | P-028–P-030: kullanılan görev/kanıt birimi/metric; açık uçlu top-k QA sonucu bütün abstract'ların temsilî sentezine dönüştürülmez. Sayısal iddia ancak tam sürüm/konum denetlenirse taşınır. |

## Çıktılar ve bilgi sahipliği

| Bilgi | Tek sahibi / değişiklik |
|---|---|
| Araştırma kapsamı/öncelik ilkeleri, slice kanıtı, yöntem seçenekleri ve devir | Bu plan; ayrı literatür raporu veya yeni araştırma rehberi yok. Güncel kaynak durumu registry'de, kaynağa özgü ayrıntılı gerekçe paper note'tadır. Buradaki sayılar S1 checkpoint özetidir. |
| Bibliyografya, öncelik, konu etiketleri, doğrulama ve arşiv erişimi | Mevcut `docs/literature/registry.yaml`. Mevcut alanlar korunur; kimlik/sürüm/metadata URL'leri, `priority`, `topics`, `research_questions`, `decision_links`, `access_precheck`, `scientific_audit_status`, `access_status` ve nullable `archive` S1 durumunu açıklar. `archive`: mantıksal yol/hash/URL/sürüm/erişim zamanı/izin bilgisi. İkinci arşiv CSV/JSON indeksi yok. |
| Kaynak bulgusu, DR claim denetimi, kod/model/veri bağlantıları ve projeye aktarım | `docs/literature/papers/<paper_id>/note.md`; mevcut düzen genişletilir, ayrı claim dosyaları açılmaz. |
| Proje düzeyinde onaylı değişiklik veya iddia | Mevcut DECISIONS / CLAIMS; her literatür cümlesi için yeni D/C kaydı yok. `claim_verified` yalnız notta belirtilen iddiaları kapsar, bütün yayını doğrulanmış yapmaz. |
| Somut teknik engel | Mevcut tech-debt; her erişilemeyen PDF borç değildir, registry erişim durumunda tutulur. TD-001 kapanmış sayılmaz. |
| İndirilen dosya ve ham erişim kanıtı | Git dışındaki yerel arşiv/cache; uygun büyük artifact varsa izinli Drive. Kişisel yol veya iletişim bilgisi paylaşılabilir kayda girmez. |

Registry'nin `lead / metadata_verified / claim_verified` durumları korunur. Erişim durumu ayrı `pending / archived / unavailable / restricted` olarak tutulabilir; metadata doğrulaması PDF veya claim doğrulaması değildir. S1'de mevcut P-001–P-006 dahil tekrar/kimlik kontrolü yapılır; yeni meaningful not yalnız gerçek kaynak bilgisi/denetim sorusu varsa açılır, boş şablon klasörleri üretilmez.

## Dal ve yetki kuralları

- Use a dedicated branch from updated main for every execution plan.
- Merge completed plans only after researcher approval.
- Follow the branch policy in docs/AGENT_WORKFLOW.md.
- Onaylı S0–S1 mevcut plan dalında uygulanır; güncel main tabanı fetch ile doğrulandı. Main üzerinde aktif plan uygulaması yapılmaz. Rutin stage/commit/push D-007 ve Workflow §7 kapsamında; her commit öncesi stage incelemesi, İngilizce mesaj, mevcut yazar kimliği, AI imzası/collaborator/erişim değişikliği yasağı korunur. Merge ayrıca açık onay ister.
- Servise özgü güncel resmi erişim kuralları uygulamadan önce kontrol edilir. NCBI kullanılırsa D-010'un mevcut ortak limit/durdurma/cache/smoke kontrolleri devralınır; eski S2/S3 erişim yetkisi yeni bulk iş izni değildir. Diğer servislerde de sınırlı sıralı erişim, cache, 429/5xx backoff ve tekrar eden red/limit uyarısında durma gerekir; site başına kuralı NCBI sınırıyla eşitleme. Arşiv önce tek dosyalık smoke ile kontrol edilir.
- Yeni indirme framework'ü, notebook, GPU ortamı veya bağımlılık varsayılmaz. Küçük yardımcı kod gerçekten gerekirse bu plan içinde en dar kapsamda ve uv + pyproject.toml + tek uv.lock ile yapılır; yalnız kod değişirse anlamlı fixture testleri eklenir. Model/metric paketleri kurulmaz.

## Slice'lar ve kabul kriterleri

### S0 — Kapsam, kaynak envanteri ve öncelik haritası

- **Amaç/yöntem:** Güncel main tabanını doğrula; mevcut plan dalındaki onaylı kapsamı güncelle; altı güncel ayrı rapor, üç birleşik rapor, birleşik DOCX ve altı legacy raporun yöntem/claim adaylarını eşleştir. P1 önce; P2'yi karara katkısıyla, P3'ü yalnız somut ihtiyaçla sınırla.
- **Dosyalar/çıktı:** Bu plan active konumuna taşınır; gerekli AGENTS/README/PROJECT_CONTEXT bağlantıları. Plan içindeki kısa kaynak→karar ve takip listesi; registry alan gereksinimi belirlenir. Ham raporlar değişmez.
- **Bağımlılık:** Araştırmacının uygulama onayı.
- **Kabul/kontrol:** Güncel main tabanı ve dal doğru; sekiz yöntem alanı bir kaynağa veya açık boşluğa eşli; her core adayın P1/P2 gerekçesi ve DR/karar kökeni var. Kullanılacak sayısal iddialar kaynak/rapor konumuyla listelenmiş; P2/P3 kapsamı gerekçeli. D-012'nin domain model/kompakt temsil alanları, altı görev ayrımı ve H-REP-01 kontrol sorusu kapsanmış; dört uzun metin kaynağı P1, MiniCheck ayrıntılı P2. Hastalık/N ve D-004/D-005/D-006/D-009/D-011 sınırları korunmuş. S0'da PDF veya model indirilmez.

### S1 — Bibliyografik kimlik ve sürüm doğrulaması

- **Amaç/yöntem:** Öncelikle P1, ardından seçilen P2 için resmi kimlik kayıtlarını kontrol et; DOI/arXiv/yayın sürümlerini tekilleştir. Makaleyi yanlış eşleştiren DR atfını görünür düzelt.
- **Dosyalar/çıktı:** Registry ve ilgili paper note; yalnız gerçek kapsam/öncelik değişirse bu plan.
- **Bağımlılık:** S0 aday/claim haritası.
- **Kabul/kontrol:** Çalışma kümesinin %100'ünde kimlik/venue/sürüm durumu, öncelik, kalıcı ID ve not bağlantısı mevcut veya belirsizlik açık. Mükerrer sürümler iki kanıt sayılmamış; P-001–P-006 korunmuş. Resmi uygulama/model/veri sayfaları kontrol edilmiş veya bulunamama/belirsizlik kayıtlı. `metadata_verified` bir sayısal sonucun doğrulaması diye sunulmamış. 51 yöntem kaydı (23 P1 / 28 P2), bir teknik model card ayrımı, kaynak–soru–karar bağları ve DR kökeni/yenilik sınırı hesap verilmiş. Erişim/lisans ön kontrolü ile arşiv durumu ayrı; bilinmeyen izin uygun sayılmamış.

### S2 — İzinli tam metin edinme ve yerel arşiv

- **Amaç/yöntem:** Önce tek izinli dosyada format/hash/yol/cache smoke; ardından çalışma kümesindeki erişilebilir P1/P2 kaynakları kontrollü indir. PDF bulunmazsa izinli tam HTML sürümü kullanılabilir; erişim engelinde dur ve kaydet.
- **Dosyalar/çıktı:** Git dışı tam metinler `docs/literature/papers/<category>/<paper_id>/` içinde; registry arşiv/erişim alanları; gerekli erişim notu. Yardımcı kod yalnız ihtiyaç kanıtlanırsa.
- **Bağımlılık:** S1 kimliği, resmi servis kuralları ve dosya bazlı erişim/izin kontrolü.
- **Kabul/kontrol:** Her işleme alınan kaynakta ya gerçek dosya + hash/URL/sürüm/tarih/izin dayanağı ya açık erişim sonucu var. İndirildi denilen dosyaların %100'ü format/hash kontrolünü geçiyor; tekrar indirme/eski dosyanın üzerine yazma yok. Ham içerikler Git ignore kontrolünü geçiyor; credential/iletişim bilgisi yok. Sınırlı retry sonucu başarısızlık başarı diye yazılmamış.

### S3 — Geniş bilimsel claim denetimi: ertelendi, tamamlanmadı

- **Yeni kapsam:** D-014 ile önceki bütün-P1 ve seçili-P2 ayrıntılı denetim yükü ilgili geliştirme planlarının hazırlığına devredildi. Kaynak öncelikleri korunur; pending_S3 bilimsel olarak açık incelemeyi belirtir, geçilmiş slice değildir.
- **Bu teslimde amaç/yöntem:** Yalnız Plan 003 korpus/parser veya geri dönüşü maliyetli bir karar için kritik yeni claim gerekip gerekmediğini mevcut kararlar, Plan 001 S4 devri, C-001/C-002 ve P-001–P-006 ile karşılaştır. Gerek varsa yalnız ilgili birincil kanıtı denetle, mevcut not/registry'ye kaydet.
- **Çıktı/dosyalar:** Bu planın aşağıdaki triyaj/devir kaydı; gerçekten yeni kanıt varsa ilgili not/registry. Yeni rapor veya kanıt yokken claim_verified yok.
- **Kabul:** Her kritik yakın karar mevcut kanıta veya açık inceleme ihtiyacına bağlı; maliyet/kalite/model üstünlüğü varsayımı yok. Ertelenmişler ve eksik P-049 görünür. Bu triyajın tamamlanması geniş S3'ün tamamlanması değildir.

### S4 — Ayrıntılı yöntem değerlendirmesi: ertelendi, tamamlanmadı

- **Yeni kapsam/yöntem:** Model, temsil, adaptasyon, HPO/evaluator/B sentezi değerlendirmeleri aşağıdaki kısa eşleştirmeyle ilgili gelecek planların hazırlığına devredilir. Literatür önceden doğrulanmadan uygulama kararı yapılmaz; pilotla çözülecek konular zorla kapatılmaz.
- **Çıktı/dosyalar:** Yalnız bu plandaki devir matrisi; kanonik kural Workflow §4, kısa hatırlatmalar AGENTS/TEMPLATE ve D-014.
- **Kabul:** Her inceleme grubunun somut gelecek karar alanı, ilgili kaynakları ve açık bilimsel sorusu var. Aynı envanter/claim başka raporda çoğaltılmaz; ayrıntılı değerlendirme yapılmış sayılmaz.

### S5 — Kapanış hazırlığı; araştırmacı kabulü bekleniyor

- **Amaç/yöntem:** Kabul edilmiş S0–S2'yi, yerel ek manuel doğrulamayı ve daralan kapsamı tutarlı teslim et; ertelenmiş bilimsel denetimi açık bırak.
- **Çıktı/dosyalar:** Mevcut plan, kaynak eklenmişse registry/not, kalıcı Workflow/AGENTS/TEMPLATE ve gerekli durum bağlantıları/DECISIONS. CLAIMS/Tech Debt yalnız yeni gerçek bulgu/engel varsa değişir.
- **Kabul:** 57 kimlik/not ve 23 P1/28 P2 korunmuş; mevcut arşiv hash/provenance aynı, yeni manuel kaynak doğru kimlikli/ignore edilmiş. Bekleyen incelemeler ve P-049 açık; P-048 bibliyografik kontrolü bilimsel bulgu diye sunulmamış. Korpus/parser devri kaybolmamış, yerel bağlantılar/gizlilik/stage kontrolleri geçmiş.
- **Durma:** Plan active konumunda kapanış değerlendirmesi bekler. Completed taşıması, main merge ve Plan 003 başlatma yapılmaz. Yeni kapanış onayından sonra ilgili işlemler uygulanır.

## Proje kararlarına katkı ve pilotta açık kalacaklar

| Karar alanı | Literatürden beklenen devir | Pilot / araştırmacı kararına açık kalan |
|---|---|---|
| Temsil | P-007/P-011/P-012/P-015–P-017 ve P-032/P-043–P-052/P-054–P-057: lead, section selection, chunking/hiyerarşinin eğitim/test akışı ve kontrol koşulları. | Bölüm kotaları, 512 başlangıç bütçesinin yeterliliği, R-main/R-alt, gerçek token/kapsama/maliyet. |
| Küçük/büyük modeller | P-009–P-012/P-031/P-035–P-042/P-053: checkpoint başlangıcı, görev uyumu, lisans, model card ve alternatifler; aynı kanıtla L0 ve geniş kanıtla L1 ayrımı. | Kesin küçük/büyük checkpoint, 7–8B veya belgelenmiş 3B dönüş, bağlam/precision/Colab fizibilitesi. |
| Full FT–LoRA | P-013/P-014/P-018: aynı checkpoint/split/temsil, yönteme uygun ayarlar ve karşılaştırılabilir HPO bütçesi; farklı quantization'ın karıştırıcı etkisi. | LR/rank/hedef modül/epoch aralıkları; gerçek süre/VRAM/öğrenme ve kalite. |
| HPO/early stopping/seed | P-024–P-027/P-034: seçim yanlılığı, ayrı validation, seed kaynakları ve fold/seed belirsizliği; D-005 zorunlu tasarım korunur. | Arama yöntemi/alanı, trial/step/süre bütçesi, patience/min_delta, seed'ler arasında ayar paylaşımı; Optuna zorunlu değil. |
| Değerlendirme | P-019–P-023/P-033: ana ROUGE-1/2/L F1, destekleyici BERTScore, uzunluk/maliyet ve ayrı factuality/kapsama tanıları; referans ile kaynak karşılaştırması ayrılır. | Otomatik factuality aracının kendi örneklerimizde duyarlılığı ve retrieval hatası; nihai yardımcı ölçüm/manuel alt küme. D-009 ve en az 20 gerçek başarısız özet korunur. |
| Görev B | P-028–P-030/P-055/P-056: özgün abstract'tan tema/kanıt kartı, kaynak kimliği→PMID, iddia desteği ve tüm korpus/azınlık/null bulgu kapsamı. | B0/B1 tercihi, bütçe/üretici ve tema yapısı; D-004 öğretim üyesiyle çözülür. Geniş vektör veritabanı veya 45 milyon makalelik retrieval sistemi gerekliliği çıkarılmaz. |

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

### Taslak aşamasının tarihsel kaydı

Bu paragraf onay öncesi taslağı anlatır; güncel S0–S1 teslim kaydı aşağıdadır. Taslakta S0–S5 yürütülmemişti. Taslak hazırlığında mevcut main `c2b99bf` temizdi; politika, rehberler, v4, tamamlanan planlar, kayıtlar ve yerel DR'lerin ilgili bölümleri incelendi. Araştırmacının sonradan eklediği altı DR4–DR6 ayrı dosyası da incelemeye dahil edildi; başlangıçtaki bulunamama giderildi. Seçili resmi yayın sayfalarına yalnız aday kimliği/bağlantısı için bakıldı; PDF/ham yanıt dosyası kaydedilmedi, arşiv/not/registry kaydı açılmadı ve bilimsel claim doğrulama slice'ı başlatılmadı.

Taslak dışında mevcut proje belgeleri/config/kod/sonuç/registry değişmez. Bu tur dal oluşturma, stage, commit/push/merge, NCBI sorgusu, makale/model/tokenizer indirme veya deney yoktur. Yerel taslak bağlantı/içerik ve dosya koruma kontrolleri teslim öncesi yapılır; bunlar literatür doğrulamasının kabul kanıtı değildir.

**Taslak denetimi:** `uv --cache-dir .cache/uv run --locked --offline python -X utf8 -` ile salt okunur kontrol **PASS**: 25 benzersiz çekirdek satır (18 P1, 7 P2), ayrı P2/P3 ek listesi, altı slice, 12 yerel bağlantı ve zorunlu karar/dal/erişim alanları doğrulandı. Başlangıçtaki **43 tracked dosya** ve araştırmacının yeni ekledikleri dahil **17 ignore edilmiş ham girdi** SHA-256 karşılaştırmasında değişmedi. Özel iletişim değeri taslakta bulunmadı; değer yazdırılmadı. Yalnız bu yeni taslak dosyası izlenmiyor; HEAD `c2b99bf`, dal main ve staging boş. Yeni dosya için `git diff --no-index --check -- NUL <taslak_yolu>` whitespace kontrolü geçti. Kod değişmediği için birim test/Colab koşusu çalıştırılmadı.

### S0–S1 — Genişletilmiş kapsam teslimi / 9 Aralık 2026

**Başlangıç ve Git:** Mevcut dal `plan/002-methodological-literature-verification`, HEAD/origin-plan `f07a3cc`; main/origin-main ve merge-base `c2b99bf`. Fetch yapıldı; main ilerlemediği için var olan plan dalı korundu. Başlangıçtaki 34 yerel belge/not düzenlemesi silinmedi/resetlenmedi; ilgili içerik gözden geçirilerek bu teslimle bütünleştirildi. Bu tur yeniden dal açılmadı veya main'e geçilmedi.

**S0 çıktısı:** D-012 onaylı kapsam ve altı görev ayrımı; RQ-REP/MODEL/TRAIN/EVAL/B kaynak eşleştirmeleri, H-REP-01 kontrol sorusu ve DR örtüşme/yenilik ayrımı bu planda. AGENTS/README/PROJECT_CONTEXT, Workflow ve bilimsel/runtime rehberleri aynı aktif plan ve aşama sınırına yönlendirildi. CLAUDE, AGENTS üzerinden politikayı devralmaya devam eder.

**S1 çıktısı:** Registry'de 51 yöntemsel kayıt: 23 P1 / 28 P2; toplam 57 kayıt, önceki altı biyomedikal not aynen korunur. Mevcut 28 yöntem kimliği tekrar keşfedilmedi; 23 hedefli kayıt eklendi (22 yayın/rapor ve bir resmi teknik model card). Her kaynakta kalıcı kimlik/sürüm, metadata kanıt URL'si, not, öncelik, kaynak sorusu ve decision bağlantısı var. Bilimsel sonuçlar pending_S3, 51 kaydın arşivi null/pending; bunlar erişim engeli veya lisans uygunluğu kanıtı değildir. Eski notlardaki karakterler arasına yanlış eklenmiş slash'lar ve active taşıması sonrası kırık göreli plan bağlantıları düzeltildi.

**Kimlik/erişim açıkları:** Xia kurum/publisher yıl ayrımı, Clinical modelinin iki arXiv başlığı/JAMIA ilişkisi ve diğer preprint/yayıncı içerik eşdeğerlikleri açık kaydedildi. BiomedBERT/PubMedBERT tekilleştirildi; hiçbir sürüm eşdeğerliğiyle ikinci bağımsız kanıt sayılmadı. ACM/Elsevier/OUP/kurum landing'lerinin bir kısmı araçta açılamadı; public arama metadata'sı ve erişilebilen resmi arXiv/ACL/kurum kayıtlarıyla kimlik ayrıldı. Kimliği bulmak tam metin erişimi veya claim denetimi değildir; engel aşılmadı. HAI-DEF model koşulları, seçili BioMistral/BioBART Apache-2.0 ve BiomedBERT MIT kart etiketleri ön kontrol olarak görüldü; paper/code/model/data izinleri birbirine aktarılmadı, gated terms kabul edilmedi.

**Claim/decision durumu:** Her notta `P-xxx-C01` denetim sorusu ve pending_S3 konumu var; D-012 kapsam, D-005 kontrollü eğitim/seed, D-009 değerlendirme, D-004 B koşulu ve D-006 bütçe/N ilişkileri registry/notlarla bağlandı. C-001/C-002 bibliyografik kayıtlarla yeniden doğrulanmış sayılmaz ve değişmedi. D-004/D-006/D-011 konu onayı ve D-005 pilot sonrası ayrıntılar açık; TD-001 değişmedi. Yeni bilimsel sonuç claim'i veya gereksiz TD açılmadı.

**S2/S3'e devir:** Önce P1 ve araştırmacının seçeceği P2 tranchesi için izinli tam metin/sürüm/hash/rights; sonra kaynak bazında gerçek görev, dataset (özellikle Xia), model/revision/parametre/bağlam, corpus/cutoff, full FT/LoRA/QLoRA, küçük-veri/seed/HPO, Colab donanım/maliyet varsayımları, contamination ve doğrudan eşit-bütçe kanıtları. MiniCheck ayrıntılı P2 incelemesi korunur. Girdi kaybı, üretim hatası ve evaluator retrieval hatası ayrı; S1 metadata/abstract/kart ön gözlemleri S3'te sayfa/tablo ile denetlenmeden sonuç tablosuna taşınmaz.

**Çalıştırılmayanlar:** S2/S3, tam metin/PDF yerel arşivi, model/tokenizer/dataset/Parkinson korpusu indirme, inference/training/HPO ve GPU koşusu yapılmadı. Web kullanımı metadata/kayıt/abstract ve model-card ön incelemesiyle sınırlı; makale gövdesi/deney tablosu ayrıntılı denetlenmedi. NCBI API istemcisi çalıştırılmadı, özel iletişim adresi dış çıktıya girmedi.

**Yerel kabul kontrolü:** `uv --cache-dir .cache/uv run --locked --offline python -X utf8 .cache/plan002-s01-check.py` — **PASS**. Mevcut uv ortamında, yeni bağımlılık kurmadan: 57 benzersiz registry kimliği/DOI tekilliği, 51 yöntem notunun metadata/claim/karar ve arşiv sınırları, 23 P1/28 P2 ve dört zorunlu P1 + MiniCheck P2 doğrulandı. 59 Markdown dosyasındaki 81 yerel bağlantı ve code fence'ler geçti. Başlangıca göre 35 korunacak tracked dosya ve 17 ignore edilmiş ham girdinin SHA-256 değerleri değişmedi; kod/config/sonuç/notebook/bağımlılık/önceki planlar ile ilk altı paper note korundu. Özel iletişim değeri/secret örüntüleri ve Git yazar kimliği değer yazdırılmadan kontrol edildi. `git diff --check` geçti. Denetim script'i yalnız ignore edilmiş yerel scratch'tır; yeni proje altyapısı veya ikinci literatür indeksi değildir. Uygulama kodu değişmediğinden birim test/Colab koşusu yapılmadı. Commit öncesi seçili stage kümesi ayrıca incelenir; yalnız bu plan dalına push yapılır.

## Bu teslimin kabulü ve durma noktası

S0–S1 onaylandı; S2 ilerlemesi aşağıdadır. S3 bilimsel claim denetimi ve sonraki slice'lar başlamaz. Plan aktif konumunda açık, main'e merge yoktur.

### S2 — kısmi arşiv kontrol noktası

P-007 açık ACL PDF'iyle smoke: PDF başlık/EOF, SHA-256, Git ignore ve cache kontrolü geçti. Ardından resmi ACL, arXiv, JMLR ve PMLR kaynaklarından 42 PDF ve resmi MedGemma 2 model kartı HTML'i kaydedildi: 21 P1 ve 22 P2, toplam 59.515.826 bayt. Registry her dosyanın kaynak URL'sini, tür/sürüm durumunu, UTC erişim zamanını, hash'ini, yerel yolunu ve izin dayanağı/henüz doğrulanmayan kullanım koşulunu içerir. arXiv dosyalarında yayın sürümüyle eşdeğerlik ve açıkça sürüm numarası içermeyen URL'lerin kesin revision'ı doğrulanmadı. Lisans/yeniden dağıtım hakları makale bazında netleştirilmeye devam edilecek.

P-023, P-034, P-048, P-049, P-050, P-052, P-056 ve P-057 için bu geçişte tam metin arşivlenmedi; erişilemez veya sıfır varsayılmadılar. P-057 için kurum sayfası açık CC BY yayın PDF'i gösterir; resmi PDF isteği HTTP 403 döndürdü, erişim engeli aşılmadı. Bu sekiz kaynağın erişim/izin kontrolü ve tüm kayıtların doğru sürüm denetimi tamamlanmadan S2 tamamlanmış sayılmaz. 43 kaydın mevcut dosya hash/uzunluk ve PDF magic/EOF kontrolleri ile Git ignore doğrulaması geçti. S3 başlamadı.


### S2 — konu bazlı arşiv teslimi / 9 Aralık 2026

Araştırmacının son talimatıyla her kaynak tek ana kullanım kategorisine taşındı: `docs/literature/papers/<category>/<paper_id>/note.md` ve bitişiğinde ignore edilmiş tam metin. P-xxx ve P1/P2 aynen korundu; category öncelik değildir. Tek indeks registry; çapraz konular topics/RQ/decision alanlarında kalır. Yeni kaynak/kapsam veya indirme yok. Önceki altı biyomedikal notun yalnız göreli registry bağlantıları düzeltildi; bilimsel içerikleri korundu.

43 mevcut arşiv + 6 manuel PDF = **49 dosya (48 PDF, 1 teknik model kartı HTML)**. P1 **22/23**, P2 **27/28**. 43 önceki hash registry ile, tüm kaynaklar hedef hash ile karşılaştırıldı; eski dosyalar yalnız yeni dosya doğrulandıktan sonra kaldırıldı. Manuel P-023/P-034/P-050/P-052/P-056/P-057 başlık/yazar/varsa DOI ile doğrulandı. P-034 eski font metin çıkarımı bozuk olduğundan ilk sayfası render edilerek de kontrol edildi; bu 15 sayfalık author-formatted chapter, kesin baskı sürümü değildir. Manuel edinim tarihi ve gerçek indirme URL'si bilinmiyorsa null; bibliyografik URL ayrı, otomatik edinim gibi raporlanmadı.

**Eksikler:** P-048 BioWordVec (P2) ve P-049 Xia (P1) yerel taramada bulunmadı; tekrar otomatik indirme yapılmadı. Registry unavailable yalnız bu yerel dosya yokluğu sonucudur, dünya çapında erişilemez demek değildir. Xia eksikliği genel/domain extractive kıyasının görev/veri/model/sonuç tablolarını doğrulamayı engeller; domain selector üstünlüğü veya eşit-bütçe deney desteği bu kaynakla henüz ileri sürülemez. Diğer P1 kaynaklarının okunmasına engel değildir; Xia ayrıntılı S3 incelemesi dosya teminine bağlıdır.

**Sürüm/izin sınırları:** PDF ön sayfaları, yazarlar ve basılı kimlikler incelendi; bütün PDF'ler açıldı ve metin çıkarıldı. ArXiv baskı etiketleri registry verified_version/arxiv_revision alanında; P-014/P-043/P-047/P-055 kesin arXiv revision'ı dosyada saptanmadı. P-014 publisher layout/DOI, P-043 journal layout/DOI içeriyor; barındırma yeri ile baskı sürümü ayrı. P-030 OpenScholar v1(2024), Nature2026 sürümüyle eşdeğer kabul edilmedi; P-040 Clinical-Longformer v3(2022) erken başlıklı preprint, JAMIA sürümünün yerine sessizce geçirilmedi. P-037 immutable revision'ı bulunmayan HTML snapshot. P-023 CC BY4.0, P-056 CC BY-NC-ND4.0, P-057 CC BY/research-use cover; P-050/P-052 all-rights-reserved, P-034 lisans belirsiz. Kullanıcının sağladığı yerel kopyaların edinim/yeni kullanım hakları varsayılmadı. Tüm kaynaklarda yerel referans okuma ve eğitimde yeniden kullanım ayrı; bu plan hiçbir eğitim lisansı onaylamaz.

**S3 devri:** 23 P1 ve MiniCheck ayrıntılı öncelikli; Xia dosyası eksik. P2 kaynakları karar katkısıyla farklı derinlikte incelenecek. Gerçek görev/veri/split, context ve token bütçeleri, eşit kontrol koşulları, claim/table/page ve model/temsil/evaluator aktarımı hâlâ pending_S3. D-004/D-006 ve diğer açık kararlar kapanmadı. S3 veya model/tokenizer/korpus/deney çalışması yok; main merge yok.

**Boyut/konum:** 67,760,880 bayt; gerçek yerel kök `D:/Python Projects/biomedical-literature-summarization/docs/literature/papers/`. Kategoriler/kaynak sayıları registry category alanından türetilir; ayrı indeks yok.

**Son yerel doğrulama:** `python -X utf8 .cache/s2_verify.py` PASS: 57 not/ID/ana kategori, 23 P1/28 P2 öncelik ve claim durumları; 43 önceki arşivin hash/özgün metadata alanları; 49 dosya hash/uzunluk/format/PDF okunabilirliği/ignore; 83 note-local bağlantı ve proje belge bağlantıları. İlk altı notta yalnız göreli bağlantı düzeltmeleri; kod/config/results/notebook/pyproject/uv.lock hash değerleri değişmedi. Yerel kurulu PDF aracı PyMuPDF salt bibliyografik/bütünlük incelemesinde kullanıldı; proje bağımlılığı değişmedi. Gizli iletişim değeri yazdırılmadan kontrol edildi. `git diff --check` PASS. Kontrol scriptleri yalnız ignore edilmiş scratch; yeni arşiv sistemi değildir. Main aynı; commit öncesi stage ayrıca incelenir.


## D-014 kapsam değişikliği ve kapanış hazırlığı

**Tamamlanan ve kabul edilen:** S0 kapsam/harita, S1 kimlik/öncelik/tekilleştirme, S2 izin/edinim sınırlarıyla yerel arşiv ve konu düzeni. Bunlar ayrıntılı bilimsel claim doğrulaması değildir. Tarihsel slice kayıtları yukarıda korunur; güncel kapsamı bu bölüm ve D-014 belirler. Geniş S3 ve S4 ertelendi; S5 yalnız kapanış hazırlığıdır. Plan active kalır, henüz completed/merge yoktur.

**Ek yerel arşiv:** P-048 BioWordVec sonradan sağlanan 9 sayfalık PDF'ten başlık, beş yazar, DOI ve yayıncı düzeniyle eşleştirildi; CC BY4.0 bildirimi görüldü. Dosya adı anlamlandırıldı, hash kopya öncesi/sonrası eşleşti, özgün bilinmeyen edinim URL/tarihi null kaldı. P-049 klasörü ve eski arşiv konumu kontrol edildi; yerel PDF bulunmadı, otomatik erişim tekrarlanmadı. Güncel arşiv **50 dosya: 49 PDF + 1 model kartı HTML; P1 22/23, P2 28/28**, toplam **69.190.106 bayt**. Önceki 49 dosya ve tüm 57 not/ID, kategori, 23 P1/28 P2 korunur. P-048 yalnız metadata_verified; bilimsel sorusu açık. P-049 eksikliği ilerideki domain extractive incelemesine bağlı, korpus/parser için bloker değildir.

### Yakın karar / kritik claim triyajı

Plan 001 S4 kanonik korpus/parser devri, D-001/D-005/D-006/D-008/D-010/D-011 ve C-001/C-002/P-001–P-006 gözden geçirildi. Metadata potansiyeli kesin uygun çift/N değildir; JATS ayrıştırma başarısı scientific eligibility değildir. Bu mevcut nitelikli kanıtlar yeniden bilimsel olarak doğrulanmış sayılmadı ve durumları değiştirilmedi. Sayım veya corpus hazırlama yeniden yapılmadı.

Bir sonraki korpus/parser planı model/selector/metric üstünlüğünü, kesin context veya ölçülmemiş Colab maliyetini varsaymadan hazırlanabilir. Korpus gövdesini/bölüm ve tablo kanıtını kayıpsız saklamak, hedef alanlarını ayırmak ve aile/exposure izolasyonunu korumak mevcut yönerge/karar ve kabul edilmiş veri gözlemlerine dayanan tasarım gereksinimleridir. Bu teslimde yeni geri dönüşü maliyetli bilimsel yöntem kararı alınmadığından yeni birincil deney tablosu/claim doğrulaması gerektiren kritik açık saptanmadı. Bu, bütün literatürün doğrulandığı veya Plan 003'ün hazırlık doğrulamasından muaf olduğu anlamına gelmez. Plan 003 hazırlanırken özel parser/eligibility tercihi ek kanıt gerektirirse D-014 o aşamada uygulanacaktır.

### Ertelenen incelemelerin tek devir eşleştirmesi

| Gelecek planın hazırlık girdisi / karar | Mevcut kaynak grubu | Açık inceleme ve sınır |
|---|---|---|
| Korpus/parser (önerilen Plan 003) | Plan 001 S4, P-001–P-006; ihtiyaç olursa P-007/P-054 ve mevcut resmi kaynak bağlantıları | Metadata/lisans/eligibility, kaynak-hedef ayrımı ve corpus kökeni. Hazır PubMed benchmark kendi Parkinson korpusumuz değildir; yeni gereksinim doğarsa yalnız ilgili pasaj incelenir. |
| Temsil/pilot ve model adayları | P-007–P-012, P-015–P-018, P-031–P-032, P-035–P-048, P-050–P-055, P-057; eksik P-049 | Gerçek görev/input/token bütçesi, bölüm/chunk/hedef eşleme, domain selector kıyası, eşit generator/bütçe ve contamination. Xia dosyası gerekli olduğunda temin edilip incelenir; eksik kaynaktan üstünlük çıkarılmaz. |
| Eğitim/runtime/adaptasyon | P-009–P-014, P-024–P-027, P-031, P-034–P-042 | Full FT–LoRA/QLoRA kontrolleri; HPO/early stopping/seed/CV/model-selection bias; gerçek veri/bütçe/VRAM. D-005 ana kapsam korunur, kesin ayarlar/pilot gereksinimleri açık. |
| Değerlendirme/factuality | P-019–P-023, P-033, P-053 | ROUGE/BERTScore ölçüm koşulları, kaynak sadakati ve metric geçerliliği. MiniCheck öncelikli alternatif; bütün factuality araçlarını uygulama zorunluluğu yok. |
| Görev B sentezi/kanıtlandırma | P-028–P-030, P-055–P-056 | Abstract kanıtı, retrieval/korpus kapsamı, citation attribution ve görev aktarımı. D-004 açık; QA/MDS başarısı kendiliğinden hedef sentezi doğrulamaz. |

Bu gruplar yeni plan numarası/deney matrisi veya yeni indeks değildir; kaynaklar aynı registry/notlarda kalır. Öncelikler hangi kaynaklara önce bakılacağını belirtir, aynı derinlikte bütün makaleyi okuma yükü getirmez. Yeni kaynak yalnız somut geliştirme kararının mevcut kanıtla desteklenememesi halinde eklenir. Notlardaki pending_S3 etiketi gelecek plan öncesi bekleyen bilimsel incelemeyi belirtir; hiçbir yöntem kaydı claim_verified yapılmadı. C-001/C-002 ve TD-001 aynı; D-004/D-006/D-011 ve pilot sonrası ayrıntılar açık.

### Plan 003'e korpus/parser devri

Tek ayrıntılı gereksinim sahibi [Plan 001 S4 devir tablosu](../completed/001-disease-selection-feasibility.md#sonraki-korpusparser-planına-devir) olarak kalır; tablo burada çoğaltılmaz. Kısa hazırlık kontrolü: zorunlu metadata + sorgu/indirme/hash/parser provenance; makaleye özgü lisans/üçüncü taraf istisnaları; özgün araştırma ve Parkinson merkeziliği; body dışı tablo/xref/birim/dipnot ve bölüm konumları; abstract/author-summary/keywords ve kısmi hedef sızıntısı; PMID/PMCID/DOI, yakın kopya ve study-family; tüm 30 development-exposure kaydı/ailelerinin ana OOF korpusundan dışlanması; ana N dışında 10 bağımsız uygun pilot. Minimum 200, tercih 250–300, koşullu 400–500; N ancak kalite/lisans ve sonraki ölçülen pilot maliyetiyle kararlaştırılır. Mevcut parser/API cache ve ortak limit/smoke/durdurma kuralları yeniden kullanılır. Tam korpus/nihai şema/Plan 003 bu teslimde başlamadı.

**Kalıcı kural:** Workflow §4 kanonik; AGENTS ve execution TEMPLATE kısa hatırlatmalar içerir. D-014 onaylı kapsam değişikliğini kaydeder. Bilimsel kanıt plan yazımının girdisidir; uygulama sonrasına bırakılan formalite değildir. Ayrı protokol, rapor veya literatür indeksi oluşturulmadı.

**Kapanış hazırlığı doğrulaması:** `python -X utf8 .cache/plan002_close_check.py` → PASS. 57 registry kimliği/ana kategori ve 23 P1/28 P2; tüm bilimsel claim durumları aynı. 50 arşiv dosyası/69.190.106 bayt, eski 49 dosyanın hash'leri/provenance'ı ve manuel P-048 hedef hash/format/ignore/kimlik kontrolü geçti; P-049 eksik. 12 yetkili dosyanın 55 yerel bağlantısı, code fence ve whitespace kontrolleri geçti; AGENTS 80 satırın altında. Başlangıç snapshot'ına göre CLAIMS, Tech Debt, diğer paper note'lar, kod/veri/config/notebook/uv/önceki planlar ve ham DR girdileri değişmedi. Özel iletişim değeri yazdırılmadan kontrol edildi. API/ağ, deney veya birim test koşusu yapılmadı; değişiklik bilimsel runner kodunu etkilemiyor. Mevcut plan dalı/main tabanı doğrulandı; Plan 003 ve completed taşıması yok. Rutin seçili stage incelemesi, İngilizce commit ve plan dalına push teslimde raporlanır.


## Kapanış — araştırmacı kabulü / 9 Aralık 2026

Araştırmacı son teslimi ve D-014 kapsamını kabul ederek Plan 002 kapanışını, completed taşımasını, kapanış commit'ini, güncel main ile güvenli birleştirmeyi ve main push'ı açıkça onayladı. Yukarıdaki inceleme/active/merge bekleme ifadeleri tarihsel checkpoint'lerdir; güncel durum bu kapanıştır. Plan 003 başlatılmadı, Parkinson korpusu indirilmedi.

| Çalışma | Kapanış durumu |
|---|---|
| S0–S1 | Kapsam, hedefli keşif, bibliyografik kimlik/sürüm/öncelik ve kaynak–soru–karar bağları kabul edildi. 51 yöntemsel kayıt (23 P1/28 P2) ve altı önceki biyomedikal kayıt korunur. |
| S2 | Konu bazlı arşiv ve manuel kontroller kabul edildi; 50 dosya, 49 PDF + 1 HTML, 69.190.106 bayt. P-048 sonradan manuel doğrulandı. Bilinmeyen sürüm/edinim/izin alanları uydurulmadı; Git dışı dosyalar korunur. |
| Geniş S3/S4 | Gerçekleştirilmedi ve bilimsel doğrulama olarak kapatılmadı. İlgili geliştirme planlarının hazırlığına yukarıdaki D-014 devir matrisiyle aktarıldı. Claim durumları açık; yalnız kaynak kimliği/arşiv kontrolü bilimsel sonuç kanıtı değildir. |
| S5 | Kapsam değişikliği, kalıcı kural, devir ve kayıt kontrolleri kabul edildi; plan completed konumuna taşındı, giriş belgeleri güncellendi. Git sonucu kapanış raporunda verilir. |

**Devredilenler/açıklar:** P-049 Xia yerel PDF'i eksik; biyomedikal temsil planının hazırlığında gerektiğinde temin ve ilgili claim kontrolü yapılacak, Plan 002 kapanış blokeri değil. D-013 arşiv düzeni ve D-014 plan öncesi hedefli doğrulama kalıcıdır. Model/temsil/eğitim/evaluator kararları ve D-004, D-006, D-011 ders sorumlusu onayı, D-005 pilot sonrası ayrıntıları açık kalır. C-001/C-002 nitelikli, TD-001 açık; bunlara yeni başarı atfedilmedi.

**Korpus/parser:** Plan 001 S4 devir tablosu ve artifact'leri değişmeden korundu. Metadata/provenance, lisans/istisnalar, scientific eligibility, body dışı tablolar, hedef alanları, study-family, development exposure/ana OOF dışlama ve ayrı 10 pilot koşulları sonraki korpus/parser planının girdisidir. Ayrıntılı gereksinim tablosu yeniden üretilmedi; Plan 003 bu kapanışla başlamaz.

**Kapanış kontrolleri:** Mevcut registry/57 not ve 50 arşiv hash/ignore/yol/öncelik/claim durumları; eski plan/CLAIMS/DECISIONS/Tech Debt tutarlılığı; giriş bağlantıları ve kullanıcı ham girdileri snapshot ile karşılaştırılır. Kod/config/sonuç/notebook/bağımlılık değişmediği için birim test/Colab/API/deney koşusu yapılmaz. Seçili stage gizlilik/whitespace incelemesi ve Git yazar kimliği kontrolü sonrası yalnız yetkili commit/merge/push uygulanır. Zorlayıcı push/reset, geçmiş yeniden yazma ve collaborator/erişim değişikliği yoktur.
