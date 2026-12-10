# Plan 003 — Parkinson Corpus Construction and Data Quality

**Durum / tarih:** S0–S2 kabul edildi; S3 parser teslimi araştırmacı incelemesinde, S4–S6 başlamadı / 10 Aralık 2026.
**Araştırmacı onayı:** S0–S2 kabulü ve S3 parser açıkça onaylandı; S4–S6 bekliyor.
**Önerilen uygulama dalı:** `plan/003-parkinson-corpus-construction-data-quality`, onay sonrasında güncel main'den.
**Guide aşaması:** P0 sonrası korpus/QC; temsil pilotu ayrı.

## Amaç, kapsam ve kapsam dışı

Görev A için Parkinson merkezli, lisansı ve bilimsel uygunluğu doğrulanmış PMC OA tam metin–author abstract çiftleri; B için özgün PubMed abstract'ları ve izlenebilir kimlikler oluştur. En az 200 uygun benzersiz A çifti ve B abstract'ı zorunlu; 300 operasyonel aday hedefi, 250–300 tercih ve 400–500 kalite/maliyete bağlı deterministik rezerv alternatifidir. Ayrı 10 uygun pilot hedefi ana N'ye eklenmez. Nihai N D-006 uyarınca temsil pilotu ve ölçülmüş Colab maliyetinden sonra araştırmacıya aittir. D-004 ve D-011 konu onayı açık kalır.

S3 yalnız yerel mevcut XML üzerinde model bağımsız parser ve testleri yetkilendirir. S4–S6, yeni ağ/indirme, temsil/truncation/chunking, model/tokenizer indirme, eğitim, inference, HPO veya B sentezi yetkili değildir. Tamamlanan [Plan 001 S4 devir tablosu](../completed/001-disease-selection-feasibility.md#sonraki-korpusparser-planına-devir) ayrıntılı gereksinimlerin sahibidir; Plan 002/D-014 plan öncesi kanıt kuralı geçerlidir.

## Girdiler ve kayıt bağlantıları

v4 §3.1/3.3/4/5/7/8; [DECISIONS](../../DECISIONS.md) D-001/004/005/006/008/010/011/014; [CLAIMS](../../CLAIMS.md) C-001/C-002; [Tech Debt](../tech-debt.md) TD-001; [Plan 002](../completed/002-methodological-literature-verification-reference-archive.md); `configs/disease_feasibility.json`, `results/feasibility/`, `src/ncbi_policy.py`, `src/feasibility.py`, `src/structural_audit.py` ve mevcut testler.

**Plan öncesi kaynak kontrolü:** [P-007](../../literature/papers/01-summarization-foundations/P-007/note.md) §5 s.618 ve [P-054](../../literature/papers/05-biomedical-text-representation/P-054/note.md) §2 s.293 doğrudan PDF'ten incelendi. Cohan bölüm-temelli corpus'ta tablo/şekilleri çıkarır; SumPubMed sayı/atıf yer tutucuları ve tablo/şekil çıkarımı kullanır, noun-phrase varyantında hedef ile kesişim kullanır. Bunlar mevcut benchmark kurulumlarıdır; bilimsel kanıtı ve hedef izolasyonunu korumak için burada aynen uygulanmaz. Model başarısı ve iki çalışmanın tüm claim'leri doğrulanmadı. Kaynak bulgusu ve proje çıkarımı ilgili notlarda kayıtlıdır.

**Erişim değişikliği:** [PMC'nin resmi duyurusu](https://ncbiinsights.ncbi.nlm.nih.gov/2026/02/12/pmc-article-dataset-distribution-services/) eski OA Web Service'in 2026'da kaldırılacağını bildiriyor; mevcut `oa` bağımlılığının çalıştığı varsayılmaz. [PMC izinli otomatik servisleri](https://pmc.ncbi.nlm.nih.gov/tools/textmining/) ve [OAI-PMH JATS/izin koşulları](https://pmc.ncbi.nlm.nih.gov/tools/oai/) uygulama öncesi doğrulanır. Seçilen servis yoksa veri üretimi durur; HTML scraping veya erişim engeli aşma yok.

## Bilimsel ve teknik tasarım

### Seçim ve örnekleme

D-008'in 2023-01-01–2026-11-08 PubMed yayın tarihleri ve Plan 001 Parkinson MeSH/TIAB sorgusu başlangıç adayıdır; tarih genişletme veya başka sorgu değişimi araştırmacı kararına sunulur. S1 query/provenance/sayımlarını yeni tarama sonucu diye sunma. Tam aday listesini ve query translation/warning'leri sakla. Uygunluk filtreleri tüm adaylara aynı uygulanır; OA/lisans/araştırma uygunluğu ayrı aşamalardır.

Öneri: seed ve önceden kaydedilmiş kurallarla yıl tabakalı örnekleme; PubMed metadata ile kabaca çalışma türü ve konu temsili için kapsama hedefi, belirsiz sınıflar `unknown`. Yalnız uzun/kısa veya kolay erişilen XML'leri seçme. Tabakalı seçim mevcut yayın dağılımını değiştirebilir; aday ve seçilen dağılımları, ağırlıklar/eksik tabakaları raporla; popülasyon prevalansı iddia etme. Rastgele basit örneklem karşılaştırma seçeneği, küçük sınıfların zorla doldurulmaması koşuluyla araştırmacıya sunulur. Her dışlama ve yedek seçim sırası/seed kaydedilir; kalite sayıyı tamamlamak için gevşetilmez.

### Şema ve depolama önerisi

Tek sürümlü mantıksal kayıt: `ids` (PMID, PMCID, DOI nullable, URL); `bibliography` (başlık, sıralı yazarlar, dergi, yayın tarihi ve türleri, dil, MeSH); `abstract` (orijinal PubMed/JATS metni ve structured label'lar, kaynak ve farklılık); `fulltext` (XML hash, JATS sürüm/tarih, sıralı bölümler/bloklar, tablo/şekil referansları); `rights` (OA kanıtı, makale lisansı/URI/sürüm, istisna ve karar); `quality` (eligibility, problemli yayın, hata/uyarı ve karar gerekçeleri); `relationships` (duplicate/study-family, exposure, pilot/ana rol); `provenance` (tam sorgu/çeviri, sonuç listesi/count, tarih, kaynak endpoint, response hash, parser/config sürümü). Eksik değer null + neden; DOI yokluğu tek başına eleme değildir. S3/S4'te örneklerle test edilip nihai şema plan uygulamasında gözden geçirilir.

Git dışı `data/raw/<version>/` değişmez yanıt/XML; `data/processed/<version>/` yapılandırılmış kayıtlar ve özel QC; Git'e yalnız lisans/gizlilik kontrolünden geçen küçük kimlik/hash/sayı manifestleri, kod/config/test/belgeler. Colab Drive'ı yetkili salt okunur sürüm kaynağı olarak bağlar; çalışma çıktıları sürümlü tek hedefe yazılır, kopya yalnız ihtiyaç ve hash doğrulamasıyla. Yol/hash/veri sürümü loglanır; hiçbir gizli iletişim bilgisi veya ham telifli metin Git'e girmez.

### XML, haklar ve sızıntı

Ham JATS byte'ları ve hash değişmez. Model/tokenizer bağımsız parser bölüm/alt bölüm ağacı, kaynak node yolu/ID, sıralı paragraf/liste/başlık, inline bilimsel metin, matematik ve atıf/xref'leri korur; bilinmeyen node'ları sessizce düşürmez. `table-wrap`, body dışı float ve xref ilişkileri tekilleştirilir; caption, sütun/satır, hücre, birim/dipnot ve kaynak konumu tutulur. Şekil caption'ı ayrı kanıt türü; görsel verinin kendisi metne çevrilmiş sayılmaz. Third-party istisnaları tablo/şekil bazında karantinaya alınır.

Front abstract'lar, author summary, highlights ve keywords hedef/girdi dışı ayrı alanlarda; references, acknowledgments, funding ve ikincil back matter saklanır fakat body girdisi varsayılanına eklenmez. Body içinde gizli abstract/tekrar başlıkları ve birebir/kısmi hedef tekrarları uyarı veya inceleme oluşturur; benzer diye meşru Results cümlesi otomatik silinmez. Model girdisi bu planda üretilmez. PubMed/JATS abstract farkı ve seçilen referans kökeni kaydedilir.

### Eligibility, aile ve kalite

Otomatik: PMID/PMCID/DOI eşleşmesi, dil/tarih, metadata eksikleri, erişim/OA ve makale lisansı URI'si, XML/abstract/bölüm varlığı, exact duplicate, yayın tipi ve retraction/correction/concern işaretleri, hedef alan/sızıntısı adayları. Makale türü etiketi, başlık eşleşmesi veya çekirdek lisans tek başına nihai uygunluk değildir. Retraction gibi açık olumsuz statüler dışlama; düzeltme/concern ve mevcut olmayan durum inceleme/kontrol bekliyor; kontrol yokluğu güvenli demek değildir. Yayın durumunu resmi PubMed/PMC metadata'sıyla sorgulama ve snapshot zamanını kaydetme planlanır.

Hedefli insan incelemesi: PD merkeziliği, sekonder parkinsonizm/MSA, karma kohort ve PD alt grubu, klinik/preklinik, özgün araştırma/protokol/review sınırı, vaka raporu politikası, belirsiz lisans ve üçüncü taraf, şüpheli aile ve sızıntısı. İlgili veri kaydı başına neden/kaynak/evaluatör/zaman, belirsiz veya çözümsüzse karantina; tüm korpusu tam metin manuel okumaya bağlama. A ve B eligibility bağımsız kaydedilir; uygun A çiftleri B başlangıç korpusudur. B-only desteği şemada kalır, ayrıca toplamak bu aşamada zorunlu değildir.

PMID/PMCID/DOI, normalize başlık/abstract ve yayın ilişkilerinden exact/near duplicate adayları; çalışma/kohort/trial ID ve manuel teyitle family grupları; belirsiz aileler test izolasyonu doğrulanana kadar karantina. `results/feasibility/s3_sample.json` içindeki **30 exposure ve ilişkili aileler ana OOF korpusunun tamamından** dışlanır; yalnız bir fold'dan dışlama yeterli değildir. Pilot ve ana korpus ID/yakın kopya/aile düzeyinde ayrılır. Pilot adayları mevcut exposure'ı içerebilir fakat on uygunluğu, bağımsızlığı ve lisansı ayrıca doğrulanır; 30 exposure otomatik pilot sayılmaz.

## Dal ve yetki kuralları

- Use a dedicated branch from updated main for every execution plan.
- Merge completed plans only after researcher approval.
- Follow the branch policy in docs/AGENT_WORKFLOW.md.
- Yalnız onaylı slice'lar; stage incelemesi ve rutin commit/push yetkisi D-007 kapsamında. Taslakta branch/commit/push yapılmaz.

## Slice'lar ve kabul kriterleri

| Slice | Amaç / yöntem, bağımlılık | Dosyalar / ölçülebilir kabul |
|---|---|---|
| S0 | Kapsam, güncel servis ve örnekleme kararları; araştırmacı onayı | Bu plan + config: tarih/sorgu, hedef ve lisans katmanı; bütçe, vaka raporu/retraction ve B-only politikaları açık veya koşullu. Sınırsız toplama yok. |
| S1 | Mevcut NCBI client/cache ve parser kodunu inceleyip minimum fixture temelli genişletme; S0 | `src/`, `tests/`, config: shared budget, batch/cache, circuit breaker, kimlik ve gerçekçi metadata fixture testleri; 429/5xx, eksik kayıt ve özel bilgi sızıntısı testleri. Mevcut kod reuse edilir, yeni bağımlılık yalnız gerekçeyle uv lock içinde. |
| S2 | İzinli küçük smoke, cache/servis doğrulama; S1 | Git dışı cache + küçük manifest: tek kontrollü batch'te ID eşleşmesi, OA/lisans, JATS/hash, zaman, tekrar çalıştırmada cache hit; 403/tekrarlayan limitte dur ve bildir. Smoke ID'leri development exposure olarak kaydet, ana OOF'tan dışla. Başarısızsa ölçekleme yok. |
| S3 | Model bağımsız JATS parser ve kalite fixture'ları; S1/S2 | `src/`, `tests/`: hiyerarşi/sıra, table-wrap dış body, çoklu xref, nested sections, mixed inline, figure caption ve üçüncü taraf, structured/alternate abstract, keywords, references, malformed/missing, duplicate table ve kısmi sızıntı fixture'ları. Her kaynak fixture karşısında beklenen yapı ve konumlar doğrulanır; ham XML byte/hash değişmez. |
| S4 | Önceden sabit aday sırası ve bounded batch ile aday metadata/lisans edinimi; S0–S2 | Git dışı cache, küçük güvenli manifestler: sorgu/çeviri/warning/count ve eksiksiz çekilen PMID listesi; yanıt hash/sürüm ve hata/eksik/retraction durumu; tekrar çalıştırmada indirme tekrarı yok. Bilinmeyen sıfır sayılmaz. Beklenmeyen servis politikası/engelde dur. |
| S5 | Eligibility/QC ve family/exposure kararı; S3/S4 | Git dışı yapılandırılmış veri + gerekçeli audit: A/B ayrı uygunluk, lisans/istisna, duplicate/family/30+smoke exposure, bekleyenler ve dışlamalar; otomatik/manuel karar ayrımı, deterministik seçim; sayısal akış muhasebesi ve örnek kaynak karşılaştırması. |
| S6 | Ayrı pilot ve ana aday sürümü, teslim; S5 | 10 uygun aile-bağımsız pilot hedefi; ana ve pilot arasında ID/near-duplicate/family sıfır kesişim; ana OOF'da exposure sıfır. En az 200 A ve B doğrulanır veya eksik açık blocker olarak raporlanır. 250/300 ve koşullu 400/500 rezerv/senaryoları; nihai N sabitlenmez. Her dosyanın sürüm/hash/provenance ve izin durumu, sayım/yeniden başlatma kontrolleri ve araştırmacı incelemesi. |

S2 ve S4 gerçek ağ erişimi yalnız bu plan ve ilgili slice onayından sonra; kapsamlı toplama/bütçe aşımı için durup sonuç bildir. Geliştirilen testler bilgi kaybı, sızıntı, sistematik eksik veya erişim güvenliği gibi davranışları sınar; bilimsel eligibility otomatik testlerle doğrulanmış sayılmaz.

## API, maliyet ve açık kararlar

NCBI resmi [kullanım kuralları](https://www.ncbi.nlm.nih.gov/home/about/policies/) ve PMC servis bazlı kurallar her uygulama öncesi tekrar kontrol edilir. Proje D-010 ortak süreçler arası en fazla 2 istek/sn ile genel 3/sn sınırından daha sıkıdır; toplu işler için NCBI'nin zamanlama kuralı (>100 istek için hafta sonu veya ABD Doğu saati 21–05) değerlendirilir. Batch, local cache, sınırlı retry/exponential backoff ve tekrar eden 429/erişim reddinde ortak stop; IP/proxy değiştirme yok. İletişim bilgisi yalnız çalışma ortamında, log/URL/manifest/rapora yazılmadan; API key yalnız yetkili secret. Bağımsız Drive/Colab süreçlerinin ortak bütçeyi paylaşıp paylaşmadığı doğrulanmadan eşzamanlı iş başlatılmaz; servis bazlı farklı kurallar ayrıca uygulanır.

API sayısı = gerçek query + ceil(metadata N/batch) + PMC hak/ID/JATS batch'leri + retry; net kapasite servisler/sunum boyutları ile smoke'ta ölçülür, eksik API sonucu tahminle doldurulmaz. Depolama ve insan inceleme süresi gerçek batch'ten sonra raporlanır; GPU/Colab eğitim süresi bu planda tahmin edilmez.

Araştırmacı incelemesi için: (1) D-008 tarih aralığı korunması veya gerekçeli revizyon; (2) rastgele yıl tabakalı örnekleme + kapsama mı, basit rastgele mi; (3) olgu raporu/mixed-cohort sınırı; (4) B-only kayıtları kullanımı ve ikincil lisanslar için onay; (5) QA/retraction belirsizlikleri ve manuel inceleme iş yükü; (6) bounded aday/batch/disk bütçesi; (7) öğretim üyesi konu onayı ve D-004 takibi. Bunlar taslakla kapanmaz.

## Çıktılar ve bilgi sahipliği

Parser/client ve anlamlı testler `src/`/`tests/`; ayarlar `configs/`; Git dışı raw/processed + provenance; küçük paylaşılabilir hash/sayı manifestleri `results/`; karar/claim/borç mevcut kayıtlarda. Plan 001 S4 devir koşulları tek sahibinde kalır. Sonraki temsil pilotuna lisanslı kaynak-konumlu gövde, ayrı hedef, 10 pilot ve ana adaylar, QC/family/exposure raporu ve ölçülmemiş maliyet belirsizliği devredilir; test fold'ları veya model seçimi burada yapılmaz.

## Riskler ve açık kararlar

Servis değişikliği; OA açık lisansının eğitim/üçüncü taraf koşullarını otomatik karşılamaması; yetersiz geçerli çift veya taraflı örneklem; eksik bölüm/tablolar; correction/retraction bilgisi geç gelmesi; study-family çözümündeki belirsizlik; açıklanmamış kaynak yeniden kullanım hakları. D-004/D-006/D-011, koşullu lisans ve TD-001 açık tutulur. D-005'in 5 fold × 3 seed ve validation HPO/early stopping gereği korunur; korpus boyutu test sonucu veya varsayılan Colab donanımıyla belirlenmez.

## Uygulama kanıtı

Taslak hazırlığında mevcut kod/plan/v4 ve P-007/P-054 ilgili kaynak bölümleri okundu; notlarda sınırlı bibliyografik yöntem claim'leri kaydedildi. Yeni PMC/PubMed korpusu indirilmedi, kod/model/eğitim çalıştırılmadı. Kullanıcı incelemesi ve uygulama onayı beklenir.

## Kapanış

Her slice gerçek çıktıları ve hata/eksiklerle kaydedilir. Korpus alt sınırı, bağımsız pilot ve izlenebilir QC sağlanamazsa tamamlandı denmez; araştırmacıya seçenekler/engel raporlanır. Tamamlanan plan taşıması ve main merge yalnız araştırmacı onayıyla.


## Araştırmacının onaylı S0 kapsam düzeltmeleri

Tarih 2023-01-01–2026-11-08 ve Parkinson sorgusu korunur. Operasyonel hedef 300 uygun ana + aile düzeyinde bağımsız 10 uygun pilot; nihai N D-006/pilot/maliyet sonrasına açıktır. Yıl tabakalı seed-kontrollü seçim oransal ve izlenebilir; yılları eşitleme veya konu/tasarım için katı kota yok. 400–500 için deterministik aday rezervi tutulabilir, rezervin tamamını indirmek zorunlu değil.

A/B çekirdek korpusu özgün ampirik araştırma: klinik denemeler, gözlemsel, genetik/moleküler/görüntüleme, yeni birincil veri analizli hesaplamalı ve PD'ye özgü preklinik çalışmalar dahil. Review türleri, meta-analysis, vaka raporu, protokol, editorial/opinion, retracted ve özgün ampirik bulgusu olmayanlar dışlanır. Case series yalnız sistematik özgün veri/bulgu varsa koşullu değerlendirilir. `Journal Article` tek başına kanıt değildir. Bu dışlamalar metodolojik literatür arşivine uygulanmaz.

Karma kohort kategorik dışlanmaz: PD merkezli PD–sağlıklı kontrol, PD evre/tedavi, PD komorbidite ve PD preklinik doğrudan; PD–MSA/PSP/Alzheimer veya diğer hastalıklı karşılaştırma PD merkezi amaç ve yorumlanabilir PD/karşılaştırmalı sonuçsa koşullu uygundur. PD yalnız kovaryat/yüzeysel anma veya PD bulgusu ayrıştırılamıyorsa dışlanır. Hastalık adının geçmesi tek başına dışlama değildir. `cohort_scope` parkinson_centered/comparative/parkinson_secondary/uncertain/not_applicable ve gerekli diğer hastalıklar basitçe tutulur; kota veya yeni ontoloji yok. A özgün bütün gövde–abstract ilişkisini korur; PD cümlelerinden yeni hedef oluşturulmaz. B sentez planında grup/PMID ayrımı zorunludur. Karşılaştırmalı grup bazlı değerlendirme yeterli veri varsa aynı tahminlerden keşifsel seçenektir. Kapsam değişikliği yalnız development/kalite/iş yüküyle; test/OOF performansına göre değil.

Tüm adaylara otomatik kontroller, tüm kayıtlara title/abstract düzeyinde bilimsel tarama, şüphelilere hedefli Methods/Results, otomatik uygunlardan kontrollü rastgele kalite kontrolü; sistematik hata çıkarsa kapsam gerekçeyle artar. Agent ve araştırmacı değerlendirmesi ayrı loglanır; şüpheli kayıtlar karantinada ve topluca araştırmacıya sunulur. Oran/süre ancak gerçekleşirse ölçülür.

S2 başlamadan önce kesin üst sınır: toplam **6 ağ isteği** (retry dahil), **1 benzersiz makale**, **en fazla 1 retry/istek**, toplam **10 MiB** indirme; mevcut cache ve önceki exposure önceliklidir. Bütçe tükendiğinde veya erişim reddinde dur; gizli iletişim bilgisi dışarı sızdırılmaz. PMC OAI-PMH GetRecord `metadataPrefix=pmc` güncel resmi adaydır; lisans/format/endpoint smoke sonuçları gerçek gözleme bağlıdır. PMC servisi eşzamanlı istek istemez; 2/sn proje limiti üst sınırdır, süreçler arası ortak ve sıralı uygulanır.

**Kısıtlı literatür kontrolü:** MS² çok belgeli tıbbi çalışma sentezi, FactPICO RCT abstract→plain-language factuality görevidir; bunlar 200–500 PD makalesinde karma kohort performansını ölçmez. PMC11915115 (PMID 40094699, DOI 10.1001/jamaneurol.2025.0112) PD/MSA/PSP karşılaştırmalı örneği incelendi; otomatik korpus/pilot adayı değildir ve bu incelemede development exposure oldu. PMID 42157002 browser challenge nedeniyle doğrulanamadı; engel aşılmadı ve sonuç varsayılmadı.

**S0–S2 mevcut durum:** S0 kapsamı, S1 kod/test ve S2 sınırlandırılmış gerçek smoke tamamlandı; sonuçlar aşağıdadır. S3–S6 başlatılmadı.

**Tarihsel ara kontrol:** İlk çalıştırmada 32 testten 1'i Git executable bulunamadığından atlandı; sonraki teslimde Git yolu BIOMED_TEST_GIT ile tanımlanınca aynı test de geçti. İlk aşamada OAI istemcisi ve bütçe testleri henüz yoktu; aşağıdaki teslim bu eksikliği giderir.

## S0–S2 uygulama kanıtı / araştırmacı incelemesi

**S0:** D-015 ve `configs/plan003_corpus.json` araştırmacının onayladığı 300+10 operasyonel hedef, ampirik araştırma, PD merkezli karşılaştırmalı kohort, B başlangıç ilişkisi ve sınırları kaydeder. Nihai N/D-004/D-011 onayı açık. Ek example PMC11915115 / PMID 40094699 exposure `results/feasibility/plan003_development_exposure.json` içinde; PMID 42157002 browser challenge nedeniyle doğrulanmadı, ihtiyaten ayrılır.

**S1:** `src/plan003_smoke.py` mevcut `parse_pubmed` ve `SharedPolicy` kullanır; yalnız önceden maruz kalınmış PMID 39074992 / PMC11292896, yalnız PubMed EFetch ve PMC OAI GetRecord, sabit 6 istek/10 MiB/1 retry üst sınırı. Bütçe ve cache hash'i süreçler arası kilit altında, istek ve okuma ilerleyişi diske işlenir; cache tekrarında ağ yok. 401/403/429 veya HTML challenge'da dur; HTTP 5xx sınırlı retry, shared rate 2/sn, gizli değer yanıt içinde yansırsa cache'e alma. Ortak `SharedPolicy` iç içe kullanımda thread kilidi RLock oldu. Bu yalnız smoke istemcisidir, kapsamlı batch toplayıcı/JATS parser değildir; diğer süreçlerin aynı policy dizinini kullanması gerekir, dış programlar ve farklı cihazlar kontrol edilemez.

**Testler:** `BIOMED_TEST_GIT` GitHub Desktop Git executable yoluna ayarlanıp `uv --cache-dir .cache/uv run --locked --offline python -m unittest discover -s tests -v` → **40 test, tamamı geçti, atlanan yok**. Önceki skip Git'in PATH'te bulunmamasıydı; araştırmacının Git yazarlığı değiştirilmedi. Sekiz yeni test tek ID/endpoint, istek/byte/retry, hash/cache, 403 ve HTML challenge shared stop, metadata/kimlik/lisans ve OA set hatalarını sınar. Süreçler arası ortak hız testi mevcut pakette geçti. Gerçek servis kimlik alanı `pmcid` ile fixture `pmc` farkı ilk kontrolde hata verdi; ham yanıt yeniden indirilmeden kod/fixture düzeltilip test edildi.

**S2:** [Smoke manifesti](../../../results/feasibility/plan003_smoke.json). Gerçek **2 ağ isteği**, **167.818 bayt**, **1 benzersiz makale**, retry yok; yeniden kontroller iki cache hit ile ağsız. PubMed PMID/PMCID/DOI, başlık/abstract/yazar/dergi/tarih/yayın türü alanları ve OAI JATS gövdesi eşleşti; `pmc-open` set ve makaleye özgü CC BY 4.0 URI gözlendi. Üçüncü taraf izinleri ayrıca incelenmeli; scientific eligibility bu smoke'ta kararlaştırılmadı. Yanıt hash'leri manifestte, ham XML `.cache/plan003-smoke/` altında Git dışında. Manifest zamanı yeniden doğrulama gözlemidir; ilk HTTP erişim timestamp'i istemcide tutulmadığı için geriye dönük uydurulmadı. PMID mevcut Plan 001 30 development-exposure listesinde zaten vardı, yeni makale exposure oluşturulmadı.

**S3 devri:** JATS section/alt section, body dışı table-wrap/xref, inline ve target alanları için kaynak konumlu parser, fixture'lar ve gerçek lisans istisnaları; OAI envelope ve `pmcid` aliası göz önünde tutulmalı. Parser/ana korpus henüz üretilmedi; S3–S6 araştırmacı incelemesine kadar başlamaz.

## S3 — model bağımsız JATS parser teslimi / 10 Aralık 2026

**Yetki ve kapsam:** Araştırmacı S0–S2'yi kabul edip yalnız S3'ü onayladı. `src/jats_parser.py` ham XML byte'larını değiştirmeden SHA-256 hesaplar; tek article/OAI envelope seçer. Çıktı model girdisi değil, kaynak yapıdır: orijinal qualified tag/attributes, node ID, namespace'ten bağımsız sibling-indeksli path, `text`/`tail` ve sıralı `children`; `front`, hiyerarşik `body`, `targets`, `back_matter`, diğer article içeriği, IDs, article permissions, tables, figures, xref konumları, leakage adayları ve warnings. XML parser'ın normalleştirdiği lexical entity/newline biçimi ham byte ile korunur; tree metninden byte birebir yeniden üretim iddia edilmez.

Body dışı tablolar article genelinde indexlenir; tekrarlı xref'ler tek tabloya bağlanır. Aynı ID'li farklı düğümler warning + quarantine; source tree korunur. Fig caption ve grafik node'ları ayrı, resim çözümlemesi yok. Her tablo/şekilde `component_rights=unverified`, `third_party_exceptions=review_required`; article lisansı parçaya otomatik aktarılmaz. Structured/alternate abstract ve keywords front'ta ayrı listelenir; body'de target başlıklı node'lar ve uzun abstract paragraf benzerlikleri `leakage_candidates` olarak işaretlenir, hiçbir meşru Results cümlesi silinmez. Bu işlem kapsamlı semantik leakage denetimi veya son model girdisi değildir. Missing/malformed XML, eksik meta/body ve kimlik uyuşmazlığı quarantine; bilinmeyen node'lar korunur ve warning verilir.

**Sentetik testler:** `tests/test_jats_parser.py` nested sections/sıra, inline Unicode/CI/birim, list, body dışı tablo/iki xref, başlık/hücre/dipnot, duplicate-ID quarantine, structured/alternate abstract, keyword, target/legitimate tekrar, figure caption/third-party, malformed/missing, konum ve ham hash ile pmc/pmcid aliasını kapsar. Smoke gelecekte yeni yanıt cache'lerken `*_retrieved_at_utc` yazar; eski cache timestamp'i uydurulmadı ve yeni timestamp testi eklendi. Git yolu ile `uv --cache-dir .cache/uv run --locked --offline python -m unittest discover -s tests -v`: **43 test tamamı geçti**.

**Gerçek kaynak karşılaştırması:** Yerel Plan 001 exposure cache'i üzerinde kaynak response SHA-256 manifesti doğrulandı, XML body `itertext` çıktısıyla parser ağacından reconstructed metin birebir eşleşti, section/table sayıları kaynakla karşılaştırıldı ve input hash değişmedi: PMC10634419 **4 bölüm/1 tablo/12 uyarı**, PMC11292896 **16/4/13**, PMC12056365 **21/5/22**. PMC11292896 için ek olarak S2 OAI envelope ve PMID/PMCID/DOI kimlik kontrolü geçti. Bunlar development-exposure kayıtlarıdır; ana OOF korpusundan aileleriyle dışlanır. Bu karşılaştırmalar tüm korpusun bilimsel kalitesini veya her tablonun semantik doğruluğunu doğrulamaz.

**Sınırlılıklar/S4 kapısı:** Uyarılardaki bilinmeyen yapıların anlamı, partial/paraphrase leakage, kolon/rowspan ve görüntü tablosu semantiği, üçüncü taraf hakları ve kaynak konumunun downstream gösterimi örnek/korpus QC'sinde incelenmelidir; `unresolved_xref` her zaman kayıp tablo anlamına gelmez. S4 için araştırmacı onayı, güncel PMC erişim/ortak rate ve bounded batch kuralları, mevcut exposure/aile izolasyonu, manifest/cache güvenliği ve yeni parser'ın gerçek karmaşık tablo QC'si gerekir. Hiçbir ağ isteği/yeni makale/model/tokenizer indirme, training veya S4–S6 yürütülmedi.

## S3 bağımsız inceleme F1–F7 düzeltmeleri / 10 Aralık 2026

Bağımsız değerlendirme kabul edildi; yeniden üretim eski parser/aynı 31 yerel XML ile yapıldı. Bu düzeltme yeni execution plan değildir. Teknik `status` ile `review_required` / `review_reasons` ayrıdır: **S5 hiçbir kaydı yalnız `status == parsed` ile uygun kabul etmez**; review_required gerekçeleri, hedef/lisans/aile ve scientific eligibility ilgili kayıt bazlı inceleme sonuçlarıyla çözülmeden uygunluk verilmez. Leakage adayı otomatik dışlama/karantina değildir.

| Bulgu | Yeniden üretim / düzeltme / test | Sınırlılık ve S4 etkisi |
|---|---|---|
| F1 | Teknik parsed durumuna rağmen leakage ayrıydı; review_required ve nedenler eklendi. Parsed + leakage fixture'ı incelenmeli. | İnceleme bayrağı eligibility değildir; S4 metadata edinimi blokeri değil, S5 kabul kapısıdır. |
| F2 | Alt-string yaklaşımı gömülü kopyayı kaçırıyordu. Structured abstract paragraf/cümle sınırı korunur; normalize edilmiş en az 8 token exact örtüşme, inline ve xref varyasyonları için aday. Tam cümle/partial ayrı, metin silinmez. Çok paragraf ve uzun body fixture'ları geçti. | 8 token doğal tekrar/false-positive üretebilir; semantik/parafraz tespiti çözülmedi. S4 blokeri değil; S5 inceleme kuyruğu zorunlu. |
| F3 | Başlık tespiti sınırlıydı; noktalama/boşluk normalize, graphical abstract, lay summary, highlights, significance statement, key points, research in context ve kısa bold/italic başlıklar aday. Genel Summary otomatik hedef değil. Fixture geçti. | Aday başlık silinmez; başka başlıklar kaçabilir. S4 blokeri değil. |
| F4/F6 | 31 dosyada 1.289 unknown ve 37 diğer uyarı yeniden üretildi. Bilinen JATS metadata türleri sınıflandırıldı, processing-meta korunarak uyarısı giderildi, region/impact ve code/path dedup eklendi; bilinmeyen yapı korunup uyarılır. | 26 uyarı kaldı; bilimsel body/table veya kimlik warning'leri S5'te incelenir. S4 erişim blokeri değil. |
| F5 | Nullable expected metadata çökmesi ve derin XML riski yeniden üretildi. Null beklentiler atlanır, 200 derinlik sınırı ve entity declaration engeli, malformed/XML quarantine, bağımsız kayıtların batch izolasyonu ve art arda üç quarantine'de stop uygulandı; programlama hataları yutulmaz. XXE/entity amplification ve external DTD fixture'ları geçti. | 200 sınırı aşan meşru makaleler karantinada; DTD network erişimi yapılmaz. S4 blokeri değil, karantina oranı izlenmeli. |
| F7 | Farklı tag'lerde ID çakışması ve tekrar article-id sessiz kalabiliyordu. Tag bağımsız collision, conflicting article-id quarantine; sub-article scope, image-only tablo, tür/kapsam doğrulamalı xref ve table-wrap-group ilişkisi eklendi. İlgili fixture'lar geçti. | OCR, görüntüden bulgu ve colspan/rowspan semantik çözümlemesi yapılmadı; S4 blokeri değil, S5 QC sınırlılığı. |

**Regresyon:** Aynı 31 yerel XML yanıtında (Plan 001'in 30 yanıtı ve mevcut S2 OAI yanıtı; OAI aynı makalenin ikinci sürüm/yanıtıdır, 31 benzersiz makale değildir) ham hash, reconstructed body text hash, source path hash, section/table sayıları önce/sonra birebir aynı; 0 quarantine. Başlangıç 31 `parsed_with_warnings`, 1.326 uyarı (1.289 unknown + 37 unclassified); sonra 22 `parsed`, 9 `parsed_with_warnings`, 26 uyarı (20 unknown + 6 unclassified). Önce 1 leakage adayı, sonra 109 aday / 27 yanıt; eşik farklılaştığı için yeni tespitler hata sayısı veya prevalans değildir. Toplam 28 yanıt review_required (27 leakage, 2 structural, örtüşen bir yanıt). Kaynak metin silinmedi; S5 kararı yok.

**Kontroller:** `BIOMED_TEST_GIT` ile `uv --cache-dir .cache/uv run --locked --offline python -m unittest discover -s tests -v` → **50 test geçti, skip yok**. Yerel regresyon kodu `.cache/s3_review_regression.py`, before/after özetleri `.cache/s3-before.json` / `.cache/s3-after.json`; ham içerikler Git'e alınmaz. Yedi yeni odaklı test partial/inline kopya, bold başlık, group/scope/xref, ID çakışması, nullable/namespace/OAI, güvenlik ve batch/dedup davranışlarını sınar. Yeni PubMed/PMC isteği, makale, model, tokenizer veya eğitim yok. S4–S6 ve main merge başlamadı; araştırmacı S3 düzeltme incelemesinde durulur.


## S3 DR7 reflection ve leakage triage / 10 Aral?k 2026

**Kapsam ve kaynak:** Yerel, Git d???nda korunan `docs/literature/current/DR7.md` ara?t?rma girdisidir, ba??ms?z bilimsel kan?t de?ildir. ?? birincil kaynak mevcut registry ve notlara eklendi: P-058 PMC-Large (arXiv v1 preprint, CC BY 4.0), P-059 NEWSROOM (ACL 2018, CC BY 4.0), P-060 Faithful or Extractive? (ACL 2022, CC BY 4.0). PDF, URL, eri?im tarihi, s?r?m ve SHA-256 registry'dedir; Git d???d?r. P-007 ve P-054 notlar?na yaln?z ilgili do?rulama eklendi. P-058 ?3.1 abstract tekrarlar?n? filtreler ancak y?ntem/e?ik/filtreye ?zg? say? a??klamaz; ?3.2?3.3 ?n i?leme tercihlerinin t?m? bu projeye ta??nmaz. NEWSROOM ?4.1 coverage ve density betimleyicidir; BIGPATENT Tablo 1 PubMed density 5.8'i o veri seti i?in verir, Parkinson veya leakage oran? de?ildir. P-060'?n deneyleri di?er veri setlerindedir ve otomatik olarak bu projeye genellenmez. NISO JATS abstract/trans-abstract ve JATS4R article-meta konumlar?n? tan?mlar. Cohan ?5'te Summary sonu? b?l?m? olabilece?i i?in tek ba??na hedef say?lmaz. Say?sal e?ik veya semantik ba?ar? uydurulmad?.

**D-016:** ?nceki F1/F2 tarihsel inceleme kayd?ndaki t?m lexical adaylar?n review olu?turmas? bu kararla de?i?ti. A hedef alanlar? `isolated_targets` ile korunur; B a??k hedef b?l?m? veya en az iki c?mleli tam abstract ve kutulu biti?ik kopya review gerektirir; C genel ba?l?k veya ilk b?l?m ?ncesi ba?l?ks?z blok yerel ?rt??meyle birle?irse review gerektirir; D tek c?mle ve 8-token ?rt??me yaln?z tan?d?r. Kalibrasyonsuz 8-token bilimsel standart de?ildir. B/C metinleri silinmez. Tek c?mleli abstract kopyalar? ve farkl? bi?imde ayr?lm??/parafraz kopyalar lexical ?l??tle B olarak garanti edilmez. Yerel sinyaller ger?ek do?ruluk etiketi de?ildir. Gelecekte onaylanan temizlik yollar? kaynakla kaydedilir ve ortak temiz temel t?m temsillere uygulan?r; pilot d??? sonu?larla politika ayarlanmaz.

**Regresyon:** Ayn? 30 benzersiz development-exposure makalesinin 31 yerel yan?t?nda eski 109 lexical sinyalin tamam? D olarak korundu; 64 A izolasyonu, 0 B ve 0 C g?zlendi. Yan?t say?lar? ba??ms?z makale say?s? de?ildir. ?nce 28/31 yan?tta review_required, ?imdi 2/30 benzersiz makalede review_required (yap?sal warning); paydalar farkl?d?r ve review s?resi veya ger?ek leakage prevalans? ?l??lmedi. 26 yap?sal warning (20 unknown, 6 unclassified), 0 quarantine de?i?medi. Her yan?t?n ham SHA-256, g?vde metin hash'i, kaynak yolu hash'i, section ve tablo say?s? ?nceki ??kt?yla e?le?ti. Say?lar ve kaynak hash'leri `results/feasibility/plan003_dr7_triage.json` i?indedir.

Seed 23 ile D sinyali olan ama review gerektirmeyen be? makale (PMC9916952, PMC11447157, PMC10688096, PMC10634419, PMC12909314) ba?l?k/?st b?l?m yap?lar? ?zerinden kontrol edildi; bu k?s?tl? tarama uzman anotasyonu veya s?z?nt? yoklu?u kan?t? de?ildir. Ger?ek PMC11292896 XML'inin yaln?z bellekte ?retilen test kopyas?na kendi ?ok c?mleli abstract'? kutulu blok olarak eklendi?inde B ve review olu?tu; orijinal XML de?i?tirilmedi. Do?rulanm?? ger?ek pozitif bulunmad???ndan ger?ek pozitif duyarl?l??? ?l??lmedi. Sentetik ?ok paragrafl? tam kopya, a??k yap?, birle?ik C ve do?al Results ?rt??mesi testleri ge?ti. Tam paket: 53 test ge?ti, skip yok; model/temsil veya veri girdisi ?retilmedi.

**S4 i?in ?neri, yetki de?ildir:** ?nce sabitlenmi? s?ralamadan en fazla 25 adayl?k batch; checkpoint toplam?nda en fazla 100 aday. ?lk batch toplam en fazla 30 HTTP denemesi (retry dahil), istek ba??na en fazla bir retry, en fazla 50 MiB indirme; k?m?latif ?st s?n?r 120 deneme ve 200 MiB. Cache hit a? b?t?esi t?ketmez; ortak servis limiti/circuit breaker ve mevcut gizlilik politikas? ge?erlidir. Her batch sonunda kay?t/istek/bayt, eri?im/lisans/kimlik, a??klanmayan eksikler, exposure ve kalite incelemesi raporlan?r; eri?im reddi, tekrarl? limit, sistematik parse/kimlik sorunu veya b?t?ede durulur. Uygunluk d???kse ?nce neden/?rnekleme ve rezerv de?erlendirilir, bilinmeyen s?f?r say?lmaz; ancak ayr?ca onaylanan s?n?rlar i?inde geni?leme ?nerilir. Bu hesap say?lar? tahmini ?st s?n?rd?r, indirme maliyeti ve uygunluk oran? ?l??lm?? de?ildir. D-004, D-006 ve ??retim ?yesi onay? a??k; S4?S6 ba?lat?lmad?.
