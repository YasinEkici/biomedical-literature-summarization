# Plan 001 — Disease Selection and Data Feasibility

**Durum / tarih:** Tamamlandı (S0–S5); araştırmacı S4'ü kabul edip Parkinson'ı seçti ve kapanış/main merge/push işlemlerini açıkça onayladı. Nihai N ve ders sorumlusu konu onayı takibi açık / 9 Aralık 2026.

**Araştırmacı onayı:** Araştırmacı genel tasarımı; alan çeşitliliği, dışlama rezervi, çeşitliliği koruyan örnekleme, belirsizlik ayrımı ve ikincil insan değerlendirmesi düzeltmeleriyle onayladı. Aktif planı kaydetme, güncel main'den dal açma ve S0 uygulaması açıkça yetkilendirildi. S0 sonunda sonuç ve S1'e geçiş önerisi raporlanacak; bu checkpoint S1'i yürütmez.

**Uygulama dalı:** `plan/001-disease-selection-feasibility`.

**Guide aşaması:** P0 — hastalık ve veri fizibilitesi.

## Amaç, kapsam ve kapsam dışı

Görev A'nın tam makale gövdesi → yazar abstract'ı üretimi ve Görev B'nin özgün abstract'lardan PMID destekli tematik sentezi için ortak hastalık adaylarını karşılaştır. En güçlü 2–3 aday ve gerekçeli birincil öneri üret; nihai hastalık seçimi araştırmacınındır. Ham PubMed hit sayısı kullanılabilir eğitim verisi sayısı değildir.

D-001/D-006 uyarınca A için en az 200 lisansa uygun, işlenebilir özgün araştırma gövdesi–abstract çifti, B için aynı hastalıkta en az 200 geçerli özgün araştırma abstract'ı gerekir. Tercih 250–300, kalite uygunsa 300'dür. 400–500 yalnız fizibilite alternatifidir; yeni zorunluluk değildir. Ana N dışında PMID/yakın kopya/çalışma ailesi düzeyinde bağımsız 10 pilot hedefi korunur. Sayı için kalite ve konu uygunluğu gevşetilmez; nihai N bu planda sabitlenmez.

Plan; sınırlı resmi API sorguları, aday başına sınırlı metadata incelemesi, en güçlü adaylarda küçük XML örneklemi ve bunları destekleyen küçük araçları kapsar. Tam ölçekli toplama/parser pipeline'ı sonraki korpus planının konusudur (önerilen Plan 003); sıradaki Plan 002 yöntemsel literatür doğrulaması ve referans arşividir. Model/tokenizer indirme, inference, GPU kullanımı, temsil pilotunu yürütme, fold üretme, fine-tuning/LoRA/HPO veya ana deney yoktur.

## Girdiler ve kayıt bağlantıları

- [Plan 000](../completed/000-project-initialization.md), [Workflow](../../AGENT_WORKFLOW.md), [kaynak haritası](../../PROJECT_CONTEXT.md), yerel güncel v4 ders yönergesi, [Ultimate Guide](../../ULTIMATE_PROJECT_GUIDE_v1.1.md), [Training Protocol](../../MODEL_TRAINING_PROTOCOL.md).
- [DECISIONS](../../DECISIONS.md): D-001/D-006 kapsam ve N; D-002 uv; D-003 paylaşım; D-004 B model koşulu; D-005 ana deney; D-007 Git; D-008 tarih/lisans; D-009 değerlendirme kapsamı.
- [CLAIMS](../../CLAIMS.md), [Tech Debt](../tech-debt.md), [literatür registry](../../literature/registry.yaml).
- Git dışındaki güncel DR4–DR6 birleşik raporları ve ilgili legacy bölümleri incelendi. Bu plan için yalnız veri toplama, kimlik/çalışma ailesi, kaynak-hedef ayrımı, yapısal çeşitlilik ve PMID/tema izlenebilirliğiyle ilgili kaynaklar izlenir. Eski görev/korpus önerileri taşınmaz; rapor iddiaları bağımsız doğrulanmış sayılmaz.

Planlama sırasında kontrol edilen resmi dayanaklar (8 Aralık 2026): [PubMed Help](https://pubmed.ncbi.nlm.nih.gov/help/) — alanlar ve publication type/indexleme sınırları; [PMC OA](https://pmc.ncbi.nlm.nih.gov/tools/openftlist/) — OA/lisans ayrımı ve izinli servisler; [ID Converter](https://pmc.ncbi.nlm.nih.gov/tools/id-converter-api/) — kimlik eşleme ve batch; [E-utilities kullanım kuralları](https://eutilities.github.io/site/API_Key/usageandkey/) — hız ve toplu sorgular. Bu kontrol hastalık sorgusu veya korpus sonucu değildir; endpoint'ler S2'de küçük gerçek kontrolle doğrulanır.

## Çıktılar ve bilgi sahipliği

| Konu | Tek sahibi |
|---|---|
| Kapsam, slice kabulü, nitel karşılaştırma, öneri ve uygulama kanıtı | Bu plan; ayrı hastalık raporları yok |
| Yürürlükteki sorgu ve inceleme ayarları | [configs/disease_feasibility.json](../../../configs/disease_feasibility.json); aday terimleri S1'de eklenecek |
| Gerçek sayımlar ve aday karşılaştırma alanları | `results/feasibility/candidate_summary.csv` — S2'de oluşturulur |
| İncelenen kayıtların metadata/yapı/uygunluk gözlemleri | `results/feasibility/article_audit.csv` — S2/S3'te oluşturulur |
| Gerçekleşen sorgu ve çalıştırma provenance'ı | `results/feasibility/query_runs.json` — sorgu/config snapshot'ı, hash, UTC zaman, çeviri/uyarı, kapsam/hata; S2'de oluşturulur |
| Kararlar, sınırlı iddialar, somut eksikler | Mevcut D/C/TD kayıtları; yalnız gerekli değişiklikler |
| Kullanılan önemli bilimsel kaynaklar | Mevcut registry ve `docs/literature/papers/<paper_id>/note.md` |
| S3 kilitli seçim ve development exposure | `results/feasibility/s3_sample.json`; tamamı ana test/OOF dışında |
| S3 yapısal/bilimsel gözlemler ve türetilmiş üçlü karşılaştırma | `s3_structural_audit.csv`, `s3_scientific_audit.csv`, `s3_candidate_summary.csv`; S2 artifact'leri değişmez |
| S3 indirme ve ağsız ayrıştırma kanıtı | `results/feasibility/s3_query_runs.json`; ham XML/yerel tanı metinleri Git dışında |

CSV/JSON'larda aday/query kimliği, doğrulama düzeyi, incelenen payda ve bilinmeyenler bulunur. Aday özetinde her N senaryosu için potansiyel, rezerv dayanağı ve riski; makale denetiminde PMID/PMCID, lisans URI/kanıt kaynağı, erişim, yapı/uzunluk, tema, uygunluk/dışlama ve geliştirme maruziyeti bulunur. Aynı gözlem elle ikinci tabloda tutulmaz; plan gerektiğinde artifact'e bağlanır.

Ham API yanıtı, XML ve abstract metinleri Git dışındaki `data/raw/plan001/` içinde önbelleklenir; kalıcı büyük artifact gerekiyorsa izinli Drive konumu/hash'i kullanılır. Paylaşılabilir küçük metadata/özellikler Git'e uygundur; ham metin, PDF, token veya kişisel iletişim bilgisi sonuçlara eklenmez. Mevcut bootstrap/uv düzeni korunur; yeni Colab notebook'u veya bağımlılık varsayılmaz. DATA/EVALUATION belgeleri ilgili sonraki aşamada açılır.

## Dal ve yetki kuralları

- Use a dedicated branch from updated main for every execution plan.
- Merge completed plans only after researcher approval.
- Follow the branch policy in docs/AGENT_WORKFLOW.md.
- Rutin Git/yazarlık işlemleri D-007 ve [Workflow §7](../../AGENT_WORKFLOW.md#git-and-branch-policy) kapsamındadır. Stage içeriği her commit öncesi incelenir; main merge için bu plan onayı yeterli değildir.

## Araştırma yöntemi ve karşılaştırma kuralları

### Sorgu, lisans ve uygunluk

D-008'deki ortak tarih/lisans çerçevesinin çalıştırılabilir ayarları config'tedir. Her adayda doğrulanmış MeSH terimleri ve eş anlamlı Title/Abstract ifadeleri OR ile birleştirilir; ortak tarih, İngilizce ve abstract koşulları uygulanır. MeSH tek başına zorunlu tutulup indekslenmemiş kayıtlar kaybedilmez. Tür filtrelerinin indeksleme sınırları raporlanır; sonuç "özgün araştırma adayı" olarak adlandırılır. Özgün sonuç içermeyen derleme/protokol/editoryal/yorum/düzeltme, geri çekilmiş yayın ve preprint ana havuzdan ayrılır. Özgün sonuç içeren belirsiz formatlar manuel incelenir. Klinik ve temel bilim çeşitliliği için humans-only filtresi varsayılmaz.

Sayım zinciri: PubMed toplamı → İngilizce/abstract/tür adayları → PMID–PMCID → PMC OA → makaleye özgü lisans → XML erişimi → içerik/kalite uygunluğu. Her basamağın kendi paydası ve doğrulama düzeyi vardır. PMC tarihleri PubMed yayın tarihi yerine geçmez; eşleşmeler aynı PMID havuzuna bağlanır. OA üyeliği, çekirdek lisans sınıfı ve işlenebilir XML birbirinin yerine kullanılamaz. B'de kullanılabilen fakat A tam metni bulunmayan kayıtlar ayrı gösterilir; derlemeler 200 özgün abstract şartını sağlamaz.

### Aday ve örneklem çeşitliliği

Sekiz aday farklı biyomedikal araştırma alanlarını temsil eder; alanlar ve seçim gerekçeleri aşağıdaki S1 kaydındadır. Çeşitlilik için konu dışı aday eklenmez.

Metadata incelemesi config limitine tabidir; havuz limiti aşarsa yıllara dağıtılmış deterministik örnekleme yapılır. Örnekleme seed'i yalnız fizibilite içindir; training veya split seed değildir. S3'te güçlü üç adayın metadata havuzundan yıl/araştırma türü/makale yapısını mümkün olduğunca koruyan çeşitlilik örneklemi seçilir. Tablo, farklı abstract/section yapısı ve uzunluk çeşitliliği gözetilir; kolay XML koşuluyla seçim yapılmaz. Kullanılan çerçeve, kategoriler, seçim sırası, seed ve varsa ikameler manifestte kaydedilir. Bilinmeyen yapı ayrı kategori olarak korunur; başarısız erişim/parse görünür kalır ve sessiz ikame yapılmaz. Tam metin inceleme limiti, başarısız denemeler dahil benzersiz makale sayısına uygulanır; limit dolduğunda eksiklik raporlanır.

S3 makaleleri geliştirme maruziyeti olarak işaretlenir; ana test havuzuna sessizce geri alınmaz. Seçilen hastalıktaki uygun makaleler bağımsız pilot için aday olabilir; bu plan 10 uygun pilotun kesinleştiğini iddia etmez. Aile bağımsızlığı ve nihai pilot seçimi sonraki veri planında doğrulanır.

### Rezerv, belirsizlik ve karar matrisi

Her 200/250/300/400/500 ana N senaryosunda, bağımsız pilot ihtiyacı ve sonraki konu/lisans/tekrar/aile/parse/QC dışlamaları için rezerv değerlendirilir. Havuz büyüklüğü, bilinen dışlamalar, aday fazlalığı ve henüz bilinmeyen kayıp ayrı yazılır; sabit rezerv yüzdesi veya keyfi uygunluk eşiği dayatılmaz. Aynı makale/grup hem pilot hem ana rezerv diye sayılmaz. Metadata fazlalığı yalnız potansiyel göstergesidir, doğrulanmış uygun rezerv değildir.

API ile doğrulanmış sorgu sayısı, metadata denetimi, içerikle doğrulanmış uygun kayıt sayısı, tahmini potansiyel ve bilinmeyenler ayrı sütun/alanlardır. Örneklem oranı bütün korpusun kesin oranına dönüştürülmez; çeşitlilik örnekleminden temsili prevalans veya dar güven aralığı üretilmez. API hatası sıfır değildir; kısmi sorgu tam havuz gibi sunulmaz. Kesin uygun korpus sayısı gerçek eligibility/QC sonrasında belirlenir.

Keyfi toplam puan yoktur. Zorunlu koşullar "destekleniyor / belirsiz / karşılanmıyor" biçiminde kanıtla değerlendirilir: A ≥200 uygun çift + bağımsız pilot potansiyeli; B ≥200 özgün abstract potansiyeli; uygun lisans ve işlenebilir XML; izlenebilir kimlikler; en az üç temayı destekleyebilecek bilimsel çeşitlilik ve konu tutarlılığı. Plan 001'de bunlar nihai korpus sertifikası değil fizibilite değerlendirmesidir.

Ardından veri kalitesi, rezerv, A yapısal çeşitliliği, B tematik kapsamı, temizleme ve hesaplama yükü nitel karşılaştırılır. B'de mekanizma, tanı/biyobelirteç, tedavi, klinik/temel bilim, eğilim ve karşılaştırılabilir bulgular araştırılır; gerçekten gözlenmeyen çelişki varsayılmaz. En güçlü adaylarda önerilen temalar örnek PMID'lerle desteklenir.

D-009 uyarınca biyomedikal alan bilgisi ve insan değerlendirmesinin uygulanabilirliği ikincil kriterdir; adaylar ağırlıklı olarak bu nedenle elenmez. Öncelik otomatik metrikler, kontrollü karşılaştırmalar, factuality ve başarısız örnek analizidir. Zorunlu manuel kontroller korunur; kapsamlı çok değerlendiricili/kör çalışma şart değildir. Gerçekleşmeyen insan incelemesi veya süresi ölçülmüş gibi gösterilmez.

## Slice'lar ve kabul kriterleri

### S0 — Araştırma kapsamı ve karşılaştırma kriterleri

- **Amaç/yöntem:** Onaylanan kapsamı kaydet; güncel main'den dal aç; ortak ayarları ve değerlendirme önceliğini mevcut belgelere uyumla. API aracı veya hastalık listesi üretme.
- **Dosyalar:** Bu plan, config, AGENTS/README/PROJECT_CONTEXT girişleri; DECISIONS D-008/D-009; Ultimate Guide ve Training Protocol'deki ilgili ifadeler. CLAUDE, Workflow, arşiv Plan 000, bootstrap, manifest/lock ve ham kullanıcı girdileri korunur.
- **Bağımlılık:** Açık araştırmacı uygulama onayı ve temiz/güvenli Git başlangıcı.
- **Kabul:** Aktif plan ve kapsam doğru; aday çeşitliliği, rezerv, örnekleme ve sayım ayrımları yazılı; insan değerlendirmesi ikincil; dersin en az 20 gerçek başarısız özet analizi korunmuş; D-004 ve nihai N açık; ortak config geçerli; linkler ve paylaşım kontrolleri geçmiş; kod/API/veri/eğitim sonucu uydurulmamış.
- **Kontrol/çıktı:** Git başlangıç referansları, `git diff --check`, salt okunur JSON/link/kapsam/koruma kontrolü, stage incelemesi ve rutin plan dalı commit/push kanıtı. Test dosyası veya yeni denetim framework'ü oluşturulmaz.

### S1 — Hastalık adaylarının belirlenmesi

- **Amaç/yöntem:** Farklı alanlardan sekiz aday, resmi MeSH kontrolü, eş anlamlılar ve hastalık sınırları; popülerlik tek seçim nedeni değildir.
- **Dosyalar/çıktı:** Config'e aday terimleri; `candidate_summary.csv` aday/alan/kapsam gerekçeleri; bu planda kısa gerekçe; kullanılırsa mevcut registry/paper note.
- **Bağımlılık:** S0 teslimi.
- **Kabul:** Sekiz adayın alanı, dahil/dışlanan yakın konuları, A/B inceleme gerekçesi, MeSH ve Title/Abstract sorgusu var; tek aileye yoğunlaşma kontrol edilmiş; doğrulanmamış erişim/çeşitlilik iddiası sonuç değil.
- **Kontrol:** Resmi MeSH sayfaları/scope note ve ortak config sorgu kontrolleri; henüz nihai seçim yok.

### S2 — PubMed/PMC sorguları ve veri fizibilitesi

- **Amaç/yöntem:** Küçük test edilebilir `src/` modülü ve ince CLI ile resmi sayımlar, sınırlı metadata ve kimlik/lisans katmanları. Standart kütüphane tercih edilir; gerekirse yalnız uv ile bağımlılık eklenir.
- **Dosyalar/çıktı:** İhtiyaç kadar `src/`, `scripts/`, `tests/`; üç sonuç artifact'i ve config aday sorguları. Ham cache Git dışındadır.
- **Bağımlılık:** S1 sorguları.
- **Kabul:** Sekiz adayın ortak sorgusu/UTC zamanı/çevirisi/uyarısı ve sayım kapsamı kayıtlı; PMID–PMCID/OA/lisans/XML ayrılmış; N senaryoları ve rezerv dayanağı görünür; eksik/kısmi sonuç unknown kalır; örneklem popülasyon sayısı değildir; API anahtarı zorunlu değil, secret/metin Git'te yok.
- **Metadata kabulü (v4 §3.1/3.3/4/5/7/8):** PMID, başlık, etiketli abstract, bireysel/kurumsal yazarlar, dergi, yayın tarihi (MedlineDate dahil), DOI varsa, yayın türü ve kaynak URL'si ayrıştırılır. PMCID/MeSH/dil, sorgu ve EFetch hash/indirme zamanı korunur. Eksiklikler alan bazında ve paydalı raporlanır; DOI yokluğu zorunlu alan eksikliği değildir. Ham metinler Git dışındadır. PMC lisans arama indeksi üyeliği, makaleye özgü lisans URI doğrulaması ve tam metin uygunluğu ayrı kanıtlardır; son ikisi S2 metadata sonucu diye sunulmaz.
- **Kontrol:** Çevrimdışı fixture testleri ve küçük gerçek API smoke ayrı raporlanır. Batch, cache, zaman aşımı, 429/5xx için sınırlı retry/backoff, Retry-After ve kısmi başarısızlık uygulanır; config hız sınırı kullanılır. NCBI_EMAIL ortamdan alınır, iletişim bilgileri/anahtarlar URL/log/artifact'e sızdırılmaz. ID Converter batch sınırı korunur; HTML scraping yok.

### S3 — Güçlü adaylarda yapısal ve bilimsel örneklem analizi

- **Amaç/yöntem:** S2 kanıtıyla ön eleme; güçlü üç adayda onar makaleye ortak kontrol. A: gövde–abstract kimliği/kalitesi, structured abstract, bölüm yapısı ve Methods/Results/Discussion veya eşdeğeri, kelime/karakter uzunluğu, tablo/sayısal bulgu ve temsil çeşitliliği. B: gözlenen tema, klinik/temel araştırma, karşılaştırılabilir bulgu ve PMID desteği.
- **Dosyalar/çıktı:** `article_audit.csv`, `candidate_summary.csv` türetilmiş özetleri ve plandaki kısa gözlemler; metinler yerel cache'te.
- **Bağımlılık:** S2 ve görünür ön eleme gerekçesi.
- **Kabul:** Aday başına 10 kayıt denetlenmiş veya limit/erişim nedeniyle eksik kalma açık; yöntem ve yıl/tür/yapı çeşitliliği kayıtlı; başarısızlar gizlenmemiş; her kaydın uygunluk/dışlama/belirsizliği var; yapı oranları paydalı, uzunluk dağılımı görünür; B temaları örnek PMID'li. İnsan değerlendirmesi zorluğu ikincil gözlem; gerçek süre yoksa tahmin diye etiketli. Geliştirme maruziyeti işaretli.
- **Kontrol:** Ham kaynakla denetim satırı eşleştirmesi; kaynak/abstract ayrımı ve XML hash; örnekleme limitleri. Tokenizer/model indirilmez; sayısal bulgu varlığı bilimsel doğrulukla eşitlenmez.
- **Bölüm koruma kabulü:** İç içe JATS body/sec sırası ve başlıkları korunabilir mi; Methods/Results/Discussion veya eşdeğerleri mevcut mu; front abstract, gövde içindeki author summary ve keywords/hedef tekrarları güvenli biçimde ayrılabiliyor mu kaynak XML üzerinden kontrol edilir. Başarısızlıklar kaydedilir; nihai veri şeması ve tam parser pipeline'ı sonraki korpus/parser planında tamamlanır.

### S4 — Karşılaştırma, riskler ve öneriler

- **Amaç/yöntem:** Zorunlu koşullar ve nitel avantaj/dezavantajlar üzerinden 2–3 finalist ve birincil öneri; kanıt yetersizse öneri koşullu, zorla kazanan yok.
- **Dosyalar/çıktı:** Mevcut aday/denetim CSV ve JSON'ları salt okunur dayanak; karşılaştırma ve önerinin tek sahibi bu plan. Gerekirse kanıt bağlantılı D/C/TD ve mevcut literatür kaydı güncellenir; aynı sayımları tutan ikinci tablo dosyası üretilmez.
- **Bağımlılık:** S2–S3.
- **Kabul:** Hedef + rezerv, doğrulanmış kayıt + tahmin + bilinmeyenler ayrılmış; 250–300 tercih ve büyük N alternatifleri korunmuş; lisans/indeksleme/OA seçilim/örneklem sınırları görünür; alan bilgisi ana eleme gerekçesi değil. Nihai hastalık/N seçilmemiş.
- **Kontrol:** Öneri → CSV/JSON/PMID kanıt zinciri. D-005'in 45 ana eğitimine ek HPO/pilot/inference yükü maliyet sürücüsü olarak dikkate alınır; ölçülmemiş Colab süresi vaat edilmez.
- **S4 sınırı / devir kabulü:** Yeni API, indirme, tokenizer/model veya deney çalıştırmadan Parkinson–T2D karşılaştırması ve üçüncü alternatif gerekçelendirilir. Tablo ayrıştırma, makale lisansı, bilimsel eligibility, hedef sızıntısı, çalışma ailesi ve development exposure için sonraki veri planının somut kabul koşulları aşağıdaki S4 tesliminde kaydedilir. S5 ve merge yürütülmez.

### S5 — Araştırmacının hastalık seçimi ve kapanış

- **Amaç/yöntem:** Araştırmacı seçimini, gerekçesini ve koşullarını kaydet; sonraki korpus/parser planına devret.
- **Dosyalar/çıktı:** DECISIONS, completed konumuna taşınan bu plan ve mevcut giriş bağlantıları.
- **Bağımlılık:** S4 ve açık araştırmacı seçimi/kapanış onayı.
- **Kabul/kontrol:** Seçim kayıtlı; D-004 ve nihai N gerekiyorsa açık; gerekli test/gerçek sorgu/paylaşım kanıtları tamam; kabul edilmemiş koşul tamamlandı gösterilmez. Merge için ayrı açık onay; sonra main merge/push. Sonraki plan incelemesiz başlatılmaz.

## Riskler ve açık kararlar

- D-004 B'de A modelinin zorunlu olup olmadığı açık; kanıt her durumda özgün abstract. Hastalık fizibilitesi için bloker değil.
- D-006 nihai N; temsil pilotu, gerçek QC ve ölçülen Colab maliyeti sonrasında ana deney öncesi araştırmacı tarafından belirlenir. HPO alanı/yöntemi, early-stopping ayarları ve seed'ler arası seçim paylaşımı pilot sonrasına aittir; D-005 gereklilikleri opsiyonel olmaz.
- API sayımları sorgu zamanında geçerlidir; sabit yayın tarihi veri tabanı güncellemelerini durdurmaz. Query translation ve sonradan eklenen/indekslenen kayıtlar fark yaratabilir.
- Metadata/çeşitlilik örneklemi nihai eligibility, aile bağımsızlığı veya 200 çift garantisi değildir. Rezerv bilinmeyen dışlamaları kesin telafi edecekmiş gibi sunulmaz.
- Koşullu lisansların kullanımı ek inceleme/onay ister. CC0/CC BY sınıfı makaleye özgü istisna/QC kontrolünü kaldırmaz.
- D-009 zorunlu manuel incelemeyi korur; kapsamlı kör çalışma veya uzman değerlendirici erişimi seçimin ön şartı değildir.
- TD-001 Colab form/Drive aktarımı açık kalır; bilimsel Colab runner kabulünden önce ele alınacak, bu CPU fizibilite planının blokeri değil. Mevcut notebook yeniden üretilmez.
- Çelişki/tutarlılık: Rehberdeki tarih/lisans açıklığı D-008, zorunlu gibi görünen kapsamlı insan değerlendirmesi D-009 ile güncellendi. Training Protocol'de hâlâ seçenek gibi duran dependency yaklaşımı D-002'ye yönlendirildi. Önceki kararlar/arşiv tarihsel kayıtları silinmez.

## Uygulama kanıtı

### S0 — Tamamlandı / 8 Aralık 2026

- Başlangıç çalışma ağacı temiz; `main`/yerel `origin/main` başlangıç referansı `0dd7d59c6dbf79b1b7af99f505dfb9e2b8d6ddfd`.
- GitHub Desktop'ın Git binary'si kullanıldı. `git -c core.excludesFile= fetch origin` varsayılan sandbox'ta `.git/FETCH_HEAD: Permission denied` ile çalışmadı; aynı yetkili işlem yükseltilmiş izinle geçti. Ardından `pull --ff-only origin main` → `Already up to date`; `switch -c plan/001-disease-selection-feasibility` → başarılı. Git yazarlık/erişim ayarları değiştirilmedi.
- Düzenleme öncesi 11 yerel ham DOCX/DR girdisi ve 9 korunacak tracked dosyanın SHA-256 değerleri; mevcut Git user.name/user.email birleşiminin yalnız hash'i oturumda alındı. Son kontrolde karşılaştırılacak; kişisel değerler artifact'e yazılmadı.
- İlk inline kapsam kontrolü PowerShell → Python stdin aktarımındaki Türkçe literal kodlaması nedeniyle başarısız oldu; aynı terimler Unicode escape ile tek tek doğrulandı. Salt okunur kontrol komutu ASCII/Unicode escape biçimine alınarak tekrar çalıştırıldı; kaynak belgelerde bu nedenle değişiklik yapılmadı.
- `python -X utf8 -` ile salt okunur JSON/link/kapsam/koruma kontrolü → **PASS, 17 kontrol**: tarih/lisans ve N hedefleri, örnekleme limitleri, rezerv/belirsizlik ayrımı, ikincil insan değerlendirmesi, altı slice, plan onayı/kapsamı, giriş durumu ve rehber/protokol uyumu doğrulandı. **45 yerel Markdown bağlantısı**, AGENTS <80 satır, D-001–D-007'nin aynen korunması, **20 korunan dosyanın SHA-256 eşitliği** ve bunlar içindeki **11 ham girdinin ignore durumu** geçti. Git user.name/user.email hash'i aynı; plan dalı tabanı başlangıç commit'iyle eşit. Config içinde hastalık listesi ve `results/feasibility/` altında bilimsel çıktı yok.
- Config SHA-256: `2dcfe774d1ba543e578aea55064dec63c9978fc2b78bfeedad92ecbdb8566526`. `git -c core.excludesFile= diff --check` → geçti. Stage edilen yeni dosyalar dahil son içerik/paylaşım incelemesi commit öncesi ayrıca yapılır; rutin commit/push sonucu Git geçmişi/remote referansları ve teslim raporunda doğrulanır.
- `git diff --cached --name-status` → yalnız onaylanan **8 dosya** (6 belge güncellemesi + aktif plan ve config); `git diff --cached --check` → geçti. Stage edilen plan ve belge/config diff'leri okundu; ham veri/kısıtlı dosya/credential veya plan dışı değişiklik yok. Son kanıt satırları eklendikten sonra plan tekrar stage edilip commit öncesi son kontrol yapılır.
- Yeni test veya denetim framework'ü eklenmedi. Runtime kodu, bağımlılık veya notebook değişmediği için bootstrap regresyon/GPU testleri tekrar çalıştırılmadı; bu kabul belge/config kontrolüdür, bilimsel başarı kanıtı değildir.
- S0 sırasında hastalık adayı/API sorgusu, bilimsel veri indirme, model/optimizasyon/eğitim veya GPU koşusu yapılmadı. Registry boş kaldı; bilimsel iddia eklenmedi.

### S1 — Tamamlandı / 8 Aralık 2026

Araştırmacı 491b9d7 üzerinden S1'i onayladı. Sekiz aday farklı alanları kapsar; Parkinson ve multipl skleroz nöroloji içinde farklı nörodejeneratif/nöroimmün alanları temsil eder. A/B avantaj ve riskleri **ön hipotezdir**, uygun makale sayısı veya gözlenmiş korpus özelliği değildir.

| Aday | Alan | Resmi MeSH | Kapsam / yakın hastalık sınırı | Seçilme gerekçesi, A/B potansiyeli ve risk |
|---|---|---|---|---|
| Tip 2 diyabet | Endokrinoloji | [Diabetes Mellitus, Type 2](https://meshb.nlm.nih.gov/record/ui?ui=D003924) | Tip 2; tip 1, gebelik ve monogenik diyabet ayrı. | A: metabolik araştırma çeşitliliği olabilir; komorbidite gürültüsü. B: mekanizma ve tedavi temaları olabilir; geniş kapsam riski. |
| Romatoid artrit | Romatoloji | [Arthritis, Rheumatoid](https://meshb.nlm.nih.gov/record/ui?ui=D001172) | Romatoid artrit; juvenil, osteoartrit ve psöriyatik artrit ayrı. | A: inflamasyon ve tedavi tasarımları olabilir; komorbidite riski. B: otoimmünite ve tedavi temaları olabilir; alt gruplar heterojen olabilir. |
| Parkinson hastalığı | Nörodejenerasyon | [Parkinson Disease](https://meshb.nlm.nih.gov/record/ui?ui=D010300) | Primer Parkinson; sekonder parkinsonizm ve Lewy cisimcikli demans ayrı. | A: görüntüleme ve deneysel çalışmalar olabilir; modeller heterojen olabilir. B: mekanizma ve biyobelirteç temaları olabilir; nedensellik riski. |
| Endometriozis | Jinekoloji | [Endometriosis](https://meshb.nlm.nih.gov/record/ui?ui=D004715) | Endometriozis/endometrioma; endometriyal kanser ve yalnız adenomyozis ayrı. | A: cerrahi ve moleküler yöntemler olabilir; seçilim yanlılığı riski. B: tanı ve tedavi temaları olabilir; fenotipler karışabilir. |
| Astım | Solunum | [Asthma](https://meshb.nlm.nih.gov/record/ui?ui=D001249) | Bronşiyal astım; kardiyak astım ve yalnız KOAH ayrı. | A: fenotip çeşitliliği olabilir; komorbidite riski. B: inflamasyon ve tedavi temaları olabilir; fenotipler ayrılmalı. |
| Crohn hastalığı | Gastroenteroloji | [Crohn Disease](https://meshb.nlm.nih.gov/record/ui?ui=D003424) | Crohn; yalnız ülseratif kolit veya belirsiz IBD ayrı. | A: endoskopi ve klinik çalışmalar olabilir; karma IBD kohortları riski. B: immün mekanizma ve tedavi temaları olabilir; alt gruplar ayrılmalı. |
| Psöriyazis | Dermatoloji | [Psoriasis](https://meshb.nlm.nih.gov/record/ui?ui=D011565) | Deri psöriyazisi; yalnız psöriyatik artrit ve egzama ayrı. | A: biyopsi ve tedavi çalışmaları olabilir; alt tip heterojenliği. B: inflamasyon ve tedavi temaları olabilir; yalnız eklem araştırmaları ayrılmalı. |
| Multipl skleroz | Nöroimmünoloji | [Multiple Sclerosis](https://meshb.nlm.nih.gov/record/ui?ui=D009103) | Multipl skleroz alt tipleri dahil; nöromiyelitis optika ve diğerleri ayrı. | A: görüntüleme ve kohortlar olabilir; alt tip heterojenliği. B: immün mekanizma ve tedavi temaları olabilir; alt tipler ayrılmalı. |

MeSH descriptor ve seçilen eş anlamlılar resmi NLM kayıtlarının scope note ve entry term alanlarından kontrol edildi; eş anlamlıların tamamı sorguya alınmadı. Çok anlamlı kısaltmalar (MS, RA, PD), geniş IBD ve tarihsel/özgül olmayan adlar gürültü riskinden ötürü eklenmedi. NLM kayıtları bazı sayfalarda 2027 descriptor sürümü, bazılarında 2026 göstermektedir; görüntülenen sürüm S1 kontrolüdür, S2 sorgu çalıştırmasındaki geçerli indeks/çeviri ayrıca kaydedilir. MeSH patlaması, indeksleme eksikliği, ifade çevirisi ve karma hastalık kayıtları S2/S3'te doğrulanmalıdır. MeSH aday tanımı tek başına klinik uygunluk doğrulaması değildir.

Sorgu bileşenleri config'te tek kaynak olarak tutulur: her adayda MeSH OR eş anlamlı Title/Abstract; aynı yayın tarihi, İngilizce ve hasabstract koşulları. Yayın türü dışlama ve özgün araştırma kontrolleri S2'de ortak uygulanır; sorguların canlı çalışması/çevirisi henüz doğrulanmadı. Endometrioma gibi MeSH entry term'ler spesifik alt tip olarak kapsama alınır. Yakın hastalık sınırları otomatik NOT filtresi değildir; ortak çalışmaların hatalı silinmesini önlemek için eligibility aşamasında kontrol edilir.

S1 çıktıları config ve aday CSV'sidir. Resmi MeSH web kayıtları bu plan/config'te bağlantılıdır; kullanılan bağımsız araştırma yayını olmadığı için bilimsel yayın registry'sine sahte paper kaydı eklenmedi. Hiçbir PubMed/PMC sayım sorgusu, makale indirme veya nihai hastalık seçimi yapılmadı.

Doğrulama: `python -X utf8 -` ile JSON/CSV ayrıştırma, sekiz benzersiz MeSH kimliği, sekiz alan, config/CSV aday kimliği ve her sorguda bir MeSH ile bütün Title/Abstract alanlarının bulunması kontrolü **PASS**. `git diff --check` **PASS**. Resmi descriptor kayıtları insan gözüyle incelendi; PubMed sorgu çevirisinin ve sonuçlarının doğrulanması S2'ye aittir. Kod/model değişmediği için eğitim veya bootstrap testi çalıştırılmadı.

## Kapanış

### S2 hazırlık checkpoint'i — 8 Aralık 2026

Araştırmacı S1'i kabul ederek S2'yi ve v4 metadata/izlenebilirlik eklerini onayladı; S3 öncesi karşılaştırma teslimi isteniyor. v4 §3.1/3.3/4/5/7/8 yeniden okundu. Rubrikte veri toplama/sorgu kalitesi 15, ön işleme/veri yönetimi 10 puan; zorunlu metadata ve kaynak/hedef ayrımı S2/S3 kabulüne işlendi. Kaynak girdiler değiştirilmedi; nihai veri şeması oluşturulmadı.

`src/feasibility.py` standart kütüphane ile yeniden kullanılabilir EFetch ayrıştırma, önbellek/hash/zaman, sınırlı retry ve hata provenance'ı; ortak sayım katmanları; yıl tabakalı seed'li örnekleme (250/yıl üst sınırı), 10k ESearch sınırında aylık bölme ve eksik/tekrar denetimi; örneklenen PMCID'lerde OA/CC indeks katmanlarını destekler. İlk N sonuç örneklemesi yapılmaz. Araç `uv run --locked --offline python -m src.feasibility` ile çalıştırılır; NCBI_EMAIL yalnız yerel ortamda gereklidir, NCBI_API_KEY isteğe bağlıdır. İletişim bilgisi config/log/commit'e eklenmez. Ham yanıtlara `data/raw/plan001/` ignore alanı ayrılmıştır.

`uv run --locked --offline python -m unittest discover -s tests -p test_feasibility.py -v` → **7/7 PASS**: mixed XML text, kurumsal yazar/MedlineDate, eksik optional alanlar, bozuk XML, sayısız/hatalı sorgu yanıtı, 429 retry/cache timestamp, iletişim/log redaksiyonu, terminal HTTP hatası ve sıra bağımsız/tekrarlanabilir ilk-N olmayan örnekleme. Birim testleri gerçek NCBI metadata sonucu değildir.

İlk ağ erişimi sandbox'ta WinError 10013 ile engellendi; yetkili yükseltilmiş ağ kontrolünde resmi ESearch HTTP 200 verdi. Bu yalnız bağlantı kontrolüdür, hastalık karşılaştırması değildir; genel astım sorgusunun filtresiz bağlantı sayısı fizibilite çıktısına alınmadı. Ortamda **NCBI_EMAIL yok**; v4 §3.3 ve planın tool/email koşuluna göre toplu sorgu öncesi araştırmacıdan iletişim adresi istendi. Adres beklenirken sekiz aday için gerçek sayım/metadata çalışması başlamadı; S2 tamamlanmış sayılmaz, sonuç tablosu veya öncelikli üç aday uydurulmaz. S1 aday CSV'si bu checkpoint'te korunur. PMC OA web servisinin eski adresi erişilemedi; resmi güncel PMC User Guide lisans filtreleri kontrol edildi, uygulama desteklenen E-utilities PMC indeks sorgularını kullanır: https://pmc.ncbi.nlm.nih.gov/about/userguide/#by-license .

**S0 sonucu:** Kabul kriterleri sağlandı; aktif plan/config ve D-008/D-009 kaydedildi, mevcut giriş/rehber/protokol ifadeleri uyumlandı. CLAUDE, Workflow, arşiv, bootstrap, bağımlılık dosyaları, iddia/borç/literatür kayıtları ve kullanıcı girdileri korundu. S0 için açık bloker yok; D-004, D-006 ve TD-001 kendi sonraki aşamalarında açık kalır.

**Sonraki adım:** S2'nin gerçek sorgu çalışması NCBI_EMAIL sağlandıktan sonra yürütülecek; sekizli tablo ve öncelikli üç aday ancak gerçek kanıtla raporlanacak. S3 başlatılmadı; nihai hastalık seçimi yapılmadı.

### S2 — Tamamlandı / 8 Aralık 2026

Araştırmacı özel iletişim adresini sağladı; değer yalnız Git dışındaki yerel ayardan süreç ortamına alınır ve bu planda gösterilmez. D-010 ve Ultimate Guide §3.1 güncel resmi NCBI kurallarıyla kaydedildi; `src/ncbi_policy.py` ortak OS kilidiyle thread/süreç toplam hız bütçesini, kalıcı erişim/rate durdurmasını uygular. Ortam proxy'leri kullanılmaz; ağ kimliği değiştirilmez. S2 kapsam/batch sınırları ve PMC tam metin EFetch yasağı kodda denetlenir. Adresin saklanan yanıt/provenance'a yansıması redakte edilir.

**Gerçek çalışma:** Son kabul edilen çalışmanın UTC aralığı **2026-12-08 19:57:58–20:02:52**. Aynı sorgu/filtreler sekiz adaya uygulandı; 279 istek kaydı (19 cache), her adayda dört yıl tabakasından toplam 1.000 kayıt, **8.000 metadata**. Önceki denemeler `query_runs.json/previous_attempts` içinde korunur; nihai karşılaştırma yalnız son çalışmaya dayanır. İlk denemelerde eski yayın türü adı hata/uyarı üretti; resmi PubMed yardımında güncel **Retraction Notice** doğrulanıp ortak config düzeltildi. Son çalışmada sorgu çevirisi hata/uyarısı yok. Dört istekte 502 kaydı sınırlı retry ile tamamlandı; 429/401/403 veya ortak durdurma sinyali görülmedi. Bu gözlem ileride erişim garantisi değildir.

**Yeniden üretim:** `uv --cache-dir .cache/uv run --locked --offline python -m src.feasibility` (NCBI_EMAIL yerel ortamda; değer komutta/logda gösterilmez), ardından `uv --cache-dir .cache/uv run --locked --offline python scripts/summarize_feasibility.py`. Ham yanıtlar/ayrıştırılmış abstract ve bibliyografya ignore edilen `data/raw/plan001/` alanında; paylaşılabilir alan varlıkları/kimlikler CSV'de. Sorgular, çeviri/uyarılar, UTC zamanları, seçilen PMID'ler, yanıt hash'leri ve config snapshot'ı JSON'da. JSON'daki toplama config hash'i gerçek koşuya; scenario_config hash'i kayıp senaryolarını içeren analiz ayarına aittir. Windows LF/CRLF farkı snapshot doğrulamasında açıkça ele alınır.

**Örnekleme/kanıt sınırı:** Yıl havuzları bütünüyle listelendi; 10k sınırında ay parçalarına ayrıldı, union sayısı kontrol edildi. Birden fazla yılla eşleşen PMID ilk eşleşen tabakaya atandı; tekrar seçilmedi. Sabit seed ile yıl başına en fazla 250 seçim; EFetch istenen/dönen PMID eşitliği kontrol edildi. İlk görünürde eksik 3 kayıt `PubmedBookArticle` idi; ayrıştırıcı bunları da kimlikleriyle korur ve kitap olarak dışlar. Son toplam 23 kitap kaydı özgün araştırma olarak sayılmadı. Son tabaka frame toplamları her adayın araştırma potansiyeli sayısıyla eşleşti.

**Uygulama sapması / inceleme notu:** Yayın türü filtresinin hata düzeltmesi sonrası örnekleme frame'i değiştiği için önceki ve son denemeler birlikte aday başına 1.262–1.868 farklı PMID seçimine, aday atamaları toplamında 12.524 metadata kaydına ulaştı. Dolayısıyla 1.000 sınırı nihai analiz örneğinde korundu, bütün denemelerin kümülatif metadata erişiminde aşıldı. Bu sapma gizlenmez; örneklem büyüklüğü kararı değiştirilmiş sayılmaz. Eski denemeler nihai örneğe eklenmedi, raw/cache ve provenance ile saklandı; başka toplama veya ek tekrar yapılmadan araştırmacı incelemesine sunuluyor. Hiçbir tam metin veya model indirilmedi.

**Sonuçların tek sayısal kaynağı:** [candidate_summary.csv](../../../results/feasibility/candidate_summary.csv), [article_audit.csv](../../../results/feasibility/article_audit.csv), [query_runs.json](../../../results/feasibility/query_runs.json). İlk beş sayım bütün PubMed sorgu havuzuna aittir; çekirdek/koşullu/unknown lisans sütunları **yalnız 1.000 kayıtlık örneklemdeki PMC indeks üyeliğidir**. Koşullu sütun çekirdek dışı CC lisanslarını; OA unknown sütunu eşleşmeyen/belirsiz veya diğer lisansları kapsar. Makaleye özgü lisans URI'si ve tam metin/bölüm uygunluğu incelenmedi; fulltext_verified alanı unknown kalır, sıfır uygun makale anlamına gelmez.

**Metadata kalitesi:** 8.000 kayıtta PMID ve başlık mevcut. 23 kitap dışında dergi/tarih/yayın türü alanları mevcut; 12 kayıtta abstract, 2 endometriozis kaydında yazar eksik. DOI 73 kayıtta yok (opsiyonel); MeSH 2.518 kayıtta yok, bu nedenle MeSH yokluğu otomatik dışlama değildir. Zorunlu metadata alanları tam dergi makalesi adayları hastalık başına 992–999; bu sayılar B için konu/özgün araştırma/çalışma ailesi uygunluğunun kesin doğrulaması değildir. A için çekirdek indeksine eşleşen bütün örnekler zorunlu bibliyografik alanları taşıyor; lisans ve işlenebilir gövde kontrolü yine S3/sonraki korpus planına aittir. Soyut alan varlığı bilimsel kalite kanıtı değildir.

**N ve rezerv:** Gözlenen çekirdek indeks sayısı hastalık başına 286–413. 200/250 + bağımsız 10 pilot senaryoları örneklem düzeyinde bile metadata rezervi gösteriyor; 300+10 için psöriyazisin gözlenen alt havuzu yetersiz, diğerlerinde farklı büyüklükte fazlalık var. Bu bir eğitim verisi onayı değildir. Yıl frame büyüklükleriyle ağırlıklı çekirdek metadata havuzu tahminleri yaklaşık 2.181–19.366; tüm popülasyonun kesin uygunluk oranı sayılmaz. 10/20/30% kayıp yalnız **varsayımsal duyarlılık senaryosu**, ölçülmüş QC başarısı değildir; 30% senaryosunda bile 500 ana +10 pilot için tahmini metadata fazlalığı tüm adaylarda pozitif (en düşük yaklaşık 1.017). Bu yalnız 400–500 alternatifini araştırmayı destekler; 250–300 tercihini değiştirmez. Konu, aile/duplicate, lisans istisnası, XML ve ölçülen Colab maliyeti nihai N'yi hâlâ değiştirebilir. Tahminin hassas ondalıkları doğruluk garantisi değildir.

**S3 için öncelikli üç aday (nihai seçim değil):**

1. **Parkinson:** 413 çekirdek indeks örneği; zorunlu metadata alanları bu çekirdek grupta tam. Üç aday içinde en büyük gözlenen çekirdek havuz, 300+10 üzerinde 103 metadata fazlası. Nörodejeneratif klinik/deneysel temsil çeşitliliği hâlâ S1 hipotezi; sekonder parkinsonizm ve model çalışmalarının konu uyumu S3'te kontrol edilmeli.
2. **Tip 2 diyabet:** 391 çekirdek örnek ve büyük tahmini metadata rezervi; 300+10 üzerinde 81 fazlalık. Endokrin/metabolik alanı temsil eder. Komorbidite odaklı ve hedef hastalığın merkezde olmadığı kayıt riski henüz içerikle ölçülmedi; S3 bu riski sınamalı.
3. **Endometriozis:** 371 çekirdek örnek; daha dar sorgu havuzuna rağmen 300+10 üzerinde 61 fazlalık ve pozitif varsayımsal kayıp rezervi. Jinekolojik alanı temsil ederek üçlüye farklı bir yapı/araştırma profili adayı katar. İki yazar eksikliği ve endometrioma/adenomyozis sınırı kontrol edilmeli; cerrahi/moleküler çeşitlilik henüz hipotezdir.

Bu öneri keyfi toplam puana veya yalnız PubMed hit sayısına dayanmaz: gözlenen çekirdek metadata desteği, alan çeşitliliği ve incelenecek kapsam riskleri birlikte kullanıldı. Diğer beş aday elenmedi; S3 başarısızlığı halinde gerekçeli alternatiflerdir. İnsan değerlendirmesi kolaylığı ana eleme ölçütü yapılmadı. Tematik çeşitlilik/çelişki varlığı bu aşamada doğrulanmış bilimsel bulgu gibi sunulmaz.

**Kontroller:** `uv --cache-dir .cache/uv run --locked --offline python -m unittest discover -s tests -p test_feasibility.py -v` → **16/16 PASS**; süreçler arası hız bütçesi, ortak durdurma, 429/5xx sınırlı retry, HTTP 200 rate hatası, cache/redaksiyon, kitap/eksik metadata, tabakalı seçim ve tahminin bilinmeyen frame'i kapsandı. Gizlilik/yanıt hash/8.000 kayıt/örnekleme ve paylaşım kontrolleri commit öncesi ayrıca doğrulanır. S3 başlatılmadı; 30 tam metin sınırı kullanılmadı, model/eğitim/GPU koşusu yok.

Salt okunur artifact denetimi → **PASS**: sekiz aday ve 8.000 son örnek kaydı, istenen/dönen/seçilen PMID eşitlikleri, her frame'in toplam sayımı, bibliyografik eksiklik toplamları, source/CSV hash'leri ve bütün denemelerde başvurulan **537 cache yanıt hash'i** doğrulandı. İletişim adresi, Git'e uygun tüm dosyalarda, sonuçlarda ve ham cache'te tarandı; bulunmadı. Son CSV SHA-256 `58b1bc565a6ec969eba7debbe03341bf42d7882c311ed5a1637cfc89e0354fda`; audit CSV SHA-256 `a8b3089d4b24cf53ffc124caa82ce3b9f6031a61b9f09ecf37f9e05a0c959cbd`. Nihai S2 kabulü ve örnekleme sapması araştırmacı incelemesindedir; S3 çalıştırılmaz.

**Güncel sonraki adım:** S2 karşılaştırması ve üçlü öneri araştırmacı incelemesine sunulur; S3 için bu checkpoint'te durulur. Yukarıdaki e-posta bekleme/hazırlık notları tarihsel checkpoint'lerdir, mevcut engel değildir.

### S3 — Yapısal ve bilimsel inceleme / 9 Aralık 2026

**Onay:** Araştırmacı S2 sonuçlarını ve kümülatif örneklem sapmasını kabul etti; S2 yeniden çalıştırılmadı. Parkinson, tip 2 diyabet ve endometriozis için S3 onaylandı; S4 öncesi durulması istendi. Önceki "inceleme/e-posta bekleniyor" checkpoint'leri tarihsel kayıttır. D-004 ve nihai N açık kalır.

**Seçim / bütçe:** S2'nin kabul edilen son metadata örneğindeki çekirdek indeks havuzları kullanıldı. Yıl kotaları 2023/2024 için üçer, 2025/2026 için ikişer; seed 1729. Yayın türünden araştırma tasarımı işareti, etiketli abstract, abstract uzunluk üçte birlikleri ve dergi yeniliği üzerinden greedy çeşitlilik; eşitliklerde seed/candidate/PMID SHA-256. Bu temsilî rastgele prevalans örneği veya yalnız kolay XML seçimi değildir. Gövde yapısı indirme öncesi bilinmiyordu; abstract/tür işaretleri yalnız proxy'dir. Yıllar S2 PubMed tabakalarıdır, basılı/çevrimiçi yıl farklılıkları olabilir. Yöntem ve seçilen özellikler [manifestte](../../../results/feasibility/s3_sample.json), ayarlar config'in s3 alanındadır.

İlk HTTP çağrısından önce 30 PMID/PMCID kilitlendi; Git dışındaki ortak bütçe kaydı ve manifest aynı listeyi zorunlu kılar. Aday başına **kümülatif 10 farklı makale**, toplam **30 farklı makale** korundu; yeni kimlikle ikame yok. İlk makale smoke testine dahildi. İlk smoke'ta license bağlantısının iç düğümde olması algılanmadı; aynı XML cache'ten yeniden incelendi. Sonraki kontroller license_ref, paragraf/italik abstract başlıkları ve body dışındaki tabloları kapsayacak şekilde yalnız ağsız cache üzerinde geliştirildi. S3 provenance'ta 61 istek kaydı, 30 gerçek ağ yanıtı ve 31 cache erişimi var; 30 benzersiz PMCID, HTTP erişim/429/5xx hatası yok. Önceki ayrıştırma denemesi de saklanıyor. Bu erişim sonucu ileride garanti değildir.

**Çalıştırma:** `uv --cache-dir .cache/uv run --locked --offline python -X utf8 -m src.structural_audit` (iletişim ortamda, değer yazdırılmaz); sonraki analizler `... -m src.structural_audit --offline`. S3 istemcisi yalnız kilitli PMCID'ler için tek makale PMC XML EFetch kabul eder; yeni PubMed sorgusu çalıştırmaz. D-010'un ortak hız/durdurma/cache/redaksiyon/proxy kuralları kullanıldı; NCBI kuralları 9 Aralık'ta resmi sayfalardan tekrar kontrol edildi.

**Ortak teknik sonuç:** 30/30 JATS ayrıştırıldı; makaleye özgü CC BY 3.0/4.0 URI'si, PMID/PMCID/DOI eşleşmesi ve başlık/abstract/yazar/dergi/tarih mevcut. 10 makalede standart üçüncü taraf içerik istisnası ifadesi var; bu URI kontrolü bütün görsel/tablo kredilerini sınırsız yeniden kullanım izni saymaz. Lisans metinleri ham XML ve yerel diagnostic'te korundu. Şekil dosyaları indirilmedi ve görüntü kanıtı okunmuş sayılmadı.

| Gözlem (n=10/aday) | Parkinson | Tip 2 diyabet | Endometriozis |
|---|---:|---:|---:|
| Gövde kelimesi min / medyan / maks | 1.960 / 6.460,5 / 10.906 | 1.301 / 4.578 / 12.978 | 2.473 / 4.171 / 8.872 |
| Gövde + body dışı tablo medyanı | 6.460,5 | 4.951,5 | 4.410,5 |
| Ana abstract kelimesi min / medyan / maks | 143 / 251,5 / 389 | 163 / 260 / 367 | 183 / 289,5 / 455 |
| Structured abstract (sec/paragraf/biçim işaretleri) | 5 | 5 | 8 |
| Methods + Results + Discussion eşdeğerleri birlikte | 8 | 8 | 10 |
| Tablo içeren makale / toplam tablo | 6 / 21 | 7 / 19 | 8 / 36 |
| Body dışındaki tablo sayısı | 0 | 7 (2 makale) | 9 (3 makale) |

Kelime sayımı regex temellidir, tokenizer/token ölçümü değildir. Gövde yalnız JATS body'dir; body dışı tablolar ayrıca sayılır. İç içe bölüm ağacı, başlıklar, XML tablo hücreleri/dipnotları ve gövde referansları yerel diagnostic/raw'da korunur; nihai model girdi pipeline'ı oluşturulmadı. 30 makalede de sayısal işaretler var; otomatik sayısal paragraf sayımı önemli sonuç veya bilimsel doğruluk ölçüsü değildir.

**Hedef ayrımı:** Front abstract/keywords model gövdesi dışında tutuldu. Parkinson XML'lerinde üç ek abstract türü (web-summary, teaser, graphical) ana referanstan ayrıldı. Bir Parkinson ve üç diyabet kaydındaki Supplementary Information abstract alt bölümü referans tanısında ayrıldı. Author summary/keywords/abstract gövde içinde bulunursa çıkarma sentetik testle doğrulandı; bu gerçek örneklerin body'sinde bu adlarla çıkarılacak düğüm yoktu. Temiz gövdede tam ana abstract'ın normalize birebir kopyası saptanmadı; bu, kısmi/parafraz hedef sızıntısının bütünüyle dışlandığı iddiası değildir. PubMed ve JATS referansları yayıncı ek metinleri/başlık biçimleri nedeniyle otomatik eşit kabul edilmez; nihai hedef temizleme kuralı sonraki korpus planında tamamlanacak.

**Bilimsel uygunluk:** Abstract'ların tamamı ve seçilmiş Results/tablo pasajları agent tarafından incelendi; kapsamlı klinik yöntem/risk-of-bias değerlendirmesi yapılmış sayılmaz. Her PMID için tür, tema, kapsam ve kanıt yeri [bilimsel denetim CSV'sinde](../../../results/feasibility/s3_scientific_audit.csv). Yapı başarısı konu/özgün araştırma uygunluğu değildir:

- **Parkinson:** Yedi hastalık odaklı ampirik kayıt (karma PD alt grubu/preklinik model dahil), iki sınır vaka ve MSA odaklı bir kayıt. PMID 39254698'de PD, asıl MSA çalışmasının karşılaştırma grubudur; PMID 40329825 karma bakımveren örneği ve 37954829 Parkinson sendromu/multisistem olgusu doğrudan PD kanıtı gibi genellenmez. Bu 3/10 etiket literatür dışlama oranı değildir.
- **Tip 2 diyabet:** Yedi odaklı ampirik kayıt, sayım politikası açık bir olgu ve iki konu dışı kayıt. PMID 36597023 bilişsel sonuçlara odaklanır, diyabet kovaryattır; PMID 40303645 GCK-MODY'dir. PMID 37378199 T2D komplikasyonu olgusudur; tek olgu özgün araştırma kotasına otomatik dahil edilmiş sayılmaz.
- **Endometriozis:** Beş odaklı ampirik kayıt, bir olgu, bir sınırdaki karma ES/EM hayvan modeli ve üç dışlama. PMID 38226089 genel histerektomi histopatolojisi; PMID 42724071 asıl erken gebelik kanaması GWAS'ıdır. PMID 41362084 derleme protokolüdür: Journal Article türü ve Results başlığı gerçek özgün sonuç bulunduğunu kanıtlamaz. Olgu (36768508) ve karma endosalpingiosis/endometriozis modeli (38728307) ayrıca etiketlendi. Olgu raporlarının ana kotada kullanımı sonraki eligibility kararıdır; burada sessizce kesinleştirilmez.

**Görev B gözlemleri / karşılaştırma:** Parkinson'da α-syn/lysosome/mitokondri mekanizmaları (37710341, 37981650, 38928416, 41893476), genetik/görüntüleme tanısı (39074992, 42851505) ve rehabilitasyon (40679690) görüldü. Diyabette hücresel/metabolik mekanizma (36747238, 39926598, 42696562), metabolomik öngörü (38791370) ve beslenme/tedavi uygulaması/komplikasyonlar (39064619, 40119283, 41697544) var. Endometrioziste ağrı ve hasta deneyimi (38037049, 39459464, 42995486), cerrahi/fertilite/over rezervi (38512463, 41635542) ve koşullu mekanistik örnekler (36768508, 38728307) var; tanı/biyobelirteç kapsamı bu onlu örnekte daha sınırlı. Bu gözlemler 200 abstract'taki tema dağılımı veya yıllara göre araştırma eğilimi tahmini değildir.

Benzer temalar karşılaştırılabilir; aynı etki büyüklüğüne havuzlanamaz. Endometriozis ağrı çalışmaları 44 kişilik randomize müdahale ve altı kişilik karma yöntem fizibilitesiyle farklı kanıt düzeyleridir. Parkinson α-syn çalışmaları farklı preklinik mekanizmaları ele alır. Birbirini dışlayan sonuç iddiası gözlenmedi; farklı uç noktalar, alt gruplar ve çalışma tasarımları "çelişki" diye etiketlenmedi. Çelişki olmadığı tüm literatür için iddia edilmez.

**DR4–DR6 ile temsil/factuality potansiyeli:** Üç adayda da uzun gövde ve kısa hedef ile bölüm çeşitliliği, baştan kırpma / section-based selection / chunking karşılaştırmasını anlamlı kılıyor; hangi temsilin kazanacağı ölçülmedi. Parkinson'ın daha uzun medyanı, diyabetin 12.978 kelimelik üst örneği ve endometriozisin tablo/semptom çeşitliliği farklı stres durumları sağlar. 512 token pilot bütçesiyle kelime sayıları eşitlenmez; model/tokenizer indirilmedi, Colab süresi/VRAM ölçülmedi. Bölüm kotaları başlık eş anlamlılarını ve olgu/protokol gibi farklı yapıları ele almalı; chunking örnekleri makale ve aile düzeyinde aynı grupta tutulmalı. Body dışı 16 tablo atılırsa hedef kanıtı kaybolabilir; sadece paragraf metni factuality değerlendirmesine yeterli varsayılmaz.

Kaynakla doğrulanan factuality stres örnekleri: PD GENEration'da kayıtlı ve sonucu açıklanmış hasta paydaları ayrılır (P-001); diyabet pilotunda doz, koşula göre N ve güven aralıkları farklıdır (P-002); HAMMAM'da ağrı sonucu bütün QoL boyutlarına genişletilmez (P-003); protokol gelecek planı olmuş sonuç gibi yazılmaz (P-004); over rezervi çalışmasında 3.517 taranan kayıt, 339 endometriozis katılımcısı ve 494 kontrol karıştırılmaz (P-005); rehabilitasyonda 90 toplam kişi ile 30 PD kişisi ayrılır (P-006). Registry ve kısa paper note'lar bu dar kontrolleri kaydeder; DR raporlarının bütün sayısal iddiaları yeniden doğrulanmış sayılmaz. Model çıktısı ve otomatik factuality metriği çalıştırılmadı.

**Ön değerlendirme:** Parkinson ve tip 2 diyabet ana seçenekler olarak güçlü kalıyor; Parkinson kaynak çeşitliliği/izlenebilir alt grup örnekleriyle, diyabet geniş metadata rezervi ve en az benzer düzeyde odaklı ampirik örnekleriyle destekleniyor. Endometriozis daha kısa gövde medyanı ve semptom/cerrahi çeşitliliği sunuyor, fakat bu onlu örnekte protokol ve konu sınırı denetimi daha belirgin. Bu kolaylık puanı veya nüfus genellemesi değildir; nihai seçim ve S4 karşılaştırması yapılmadı. Daha büyük korpus, model başarısı veya eğitim maliyeti için garanti yok.

**Development exposure:** Başarısız smoke ayrıştırması dahil aynı 30 PMID/PMCID/DOI manifestte development_exposure ve exclude_main_test olarak işaretli. Tüm ana örneklerin OOF testte görüneceği tasarımda bu kayıtlar ana OOF korpusuna alınmamalı; yakın kopya/çalışma aileleri sonraki korpus planında çözülerek aynı koruma uygulanmalı. Bu onlu örneklerin tamamı uygun bağımsız pilot olmuş sayılmaz; araştırmacı sonraki planda kaliteye uygun 10 pilotu ayrıca kesinleştirir. Yeni pilot makale seçimi S3'e ikame yapılması anlamına gelmez ve bu turda yapılmadı.

**Teslim / kontroller:** S2 veri artifact'leri korunur; S3 manifest, ham XML hash/provenance, yapısal ve bilimsel CSV'ler ve türetilmiş üçlü özet kaydedildi. `uv --cache-dir .cache/uv run --locked --offline python -X utf8 -m unittest discover -s tests -p test_feasibility.py -v` **16/16 PASS**, aynı komutla `test_structural_audit.py` **4/4 PASS**. Kümülatif sınır/ikame reddi, hedef alanlarını çıkarma, alt düğüm license_ref, body dışı tablo ve izinsiz EFetch engeli test edildi. Ek salt okunur artifact kontrolü **PASS**: 30 farklı PMID/PMCID, aday başına 10 ve 3/3/2/2 yıl dağılımı, 30 gerçek ağ yanıtı, exposure işaretleri, kimlik/lisans/DOI alanları, tüm raw/çıktı/kod hash'leri, S2'nin üç veri dosyası ile uv manifest/lock değişmezliği, altı registry/paper note bağlantısı ve özel iletişim taraması doğrulandı. `git diff --check` geçti. S3 audit SHA-256: `b17ffbfa5a4be6f53371956393d86b4f711e404190b27906a7b4c1c25b1c2de7`. Testler ve XML göstergeleri klinik/model başarısı kanıtı değildir. S3 araştırmacı incelemesine sunulur; S4 başlamaz. Commit öncesi seçili stage içeriği ayrıca incelenir; commit/push sonucu Git referansları ve teslim raporunda doğrulanır.

S3 teslimi bu checkpoint'te durdu; aşağıdaki araştırmacı kabulüyle S4'e geçildi. Önceki inceleme/bekleme ifadeleri tarihsel kayıttır.

### S4 — Karşılaştırma ve gerekçeli öneri / 9 Aralık 2026

**Yetki ve kanıt sınırı:** Araştırmacı S3'ü kabul ederek S4'ü onayladı; S5, hastalık kesinleştirme ve main merge kapsam dışı. Değerlendirme S1 kapsam/sorguları, kabul edilen S2 sayımları ve S3'ün kilitli 30 kaydıyla sınırlıdır. Yeni API sorgusu, makale indirme, tokenizer/model çalıştırma veya bilimsel deney yapılmadı. Güncel v4'ün metadata/izlenebilirlik, A girdi–hedef ayrımı ve B özgün abstract gereklilikleri; D-001/D-004–D-006/D-008–D-010 ve eğitim protokolü esas alındı.

**Öneri:** Birincil aday **Parkinson hastalığı**; güçlü ve yakın alternatif **tip 2 diyabet**, üçüncü seçenek **endometriozis**. Bu bir araştırmacı kararı veya doğrulanmış model üstünlüğü değildir. Zorunlu uygunluk kapıları ve aşağıdaki nitel ödünleşimler kullanıldı; toplam puan hesaplanmadı. Sekiz alanı temsil eden ilk havuz korunur; diğer beş adayda S3 tam metin incelemesi olmadığı için onlar hakkında eşdeğer yapısal/bilimsel sıralama yapılmaz.

#### Uygunluk kapıları ve veri rezervi

S2'nin ortak İngilizce/abstract/tarih ve özgün araştırma adayı filtreleri ile MeSH + Title/Abstract kapsamı karşılaştırılabilir bir başlangıç sağlar; yayın türü filtresi hastalık merkeziliğini veya gerçek ampirik sonucu garanti etmez. [S2 sayım CSV'sindeki](../../../results/feasibility/candidate_summary.csv) PubMed/OA sayıları aday havuzudur. Yıl tabakalı 1.000'er metadata kaydında çekirdek lisans indeksine eşleşen kayıtlar Parkinson'da 413, T2D'de 391, endometrioziste 371'dir. Aynı dosyadaki yıl ağırlıklı çekirdek metadata havuzu tahminleri sırasıyla yaklaşık 10.022, 19.366 ve 2.181'dir; bunlar uygun tam metin veya bağımsız çalışma sayısı değildir. T2D daha büyük tahmini rezerv sunar; 413/391 farkı Parkinson için popülasyon uygunluğu üstünlüğü göstermez.

- **200 ve 250–300:** Üç finalistte de metadata düzeyinde destek var. S2'nin 300 ana kayıt + 10 pilot aritmetiğinde gözlenen indeks fazlası sırasıyla 103/81/61'dir. Bu fazlalık nihai QC rezervi değildir: S3 maruziyetleri/ilişkili aileler, konu dışı kayıtlar, lisans istisnaları ve parser kayıpları henüz tam havuzdan düşülmedi. Bağımsız pilot için ayrıca uygun 10 kayıt doğrulanmalıdır.
- **400–500:** Üç adayda da ağırlıklı metadata projeksiyonu alternatif büyüklüğü destekler; S2'nin varsayımsal kayıp senaryoları da yalnız duyarlılık hesabıdır. İncelenen 1.000 kayıttan kesin 400–500 uygun çift çıkarıldığı söylenemez. Daha büyük N yeni zorunluluk değildir.
- **Doğrulanmış olan:** Her finalistteki seçilmiş 10 kaydın JATS erişimi, kimlik eşleşmesi, zorunlu ön metadata alanları ve makaleye özgü çekirdek lisans URI'si S3'te doğrulandı. Bilimsel denetimde Parkinson ve T2D'de yedişer odaklı ampirik örnek, endometrioziste beş örnek var; karma/preklinik etiketler ve sınır/olgu/protokol kayıtları [ayrı satırlardadır](../../../results/feasibility/s3_scientific_audit.csv). Bu küçük, amaçlı örneklemden korpus uygunluk oranı veya kesin beklenen geçerli N hesaplanmadı.
- **Henüz geçilmeyen kapılar:** A'da en az 200 bütünüyle uygun ve aile denetimi yapılmış çift, B'de en az 200 hastalık odaklı özgün abstract, ana korpus dışındaki 10 uygun pilot ve sürdürülebilir Colab maliyeti üç aday için de henüz doğrulanmadı. OA/çekirdek lisans seçilimi ve örneklem yöntemi genellenebilirlik sınırlılığıdır; eksik kanıt başarısızlık veya sıfır kabul edilmez.

#### Parkinson ve tip 2 diyabet: karar matrisi

Aşağıdaki gözlemler [S3 yapı özeti](../../../results/feasibility/s3_candidate_summary.csv), [yapısal denetim](../../../results/feasibility/s3_structural_audit.csv), bilimsel denetim ve P-001/P-002/P-006 notlarına dayanır. Örneklem bulgusu ile ileriye dönük beklenti ayrılmıştır.

| Boyut | Parkinson | Tip 2 diyabet | Öneriye etkisi ve sınır |
|---|---|---|---|
| Görev A: uzun metin temsili | Daha uzun gözlenen gövde medyanı; mekanizma, genetik, görüntüleme ve rehabilitasyonda farklı bölüm düzenleri. | Daha kısa medyan, fakat örnekteki en uzun gövde; mekanizma, gözlemsel tahmin, müdahale ve uygulama çalışmaları. | İkisi de lead/section-based selection/chunking karşılaştırmasına uygun stres durumları sunuyor. Parkinson'da seçime duyulan baskının daha belirgin olacağı bir ön beklenti; temsil/model başarısı ölçülmedi. |
| Görev B: bilimsel sentez | α-syn/lysosome mekanizmaları (37710341/37981650/38928416), genetik/görüntüleme (39074992/42851505), rehabilitasyon (40679690) arasında hastalık merkezli bağlantılar kurulabilir. | β-hücre/metabolizma (36747238/42696562), risk/biyobelirteç (38791370), beslenme/tedavi uygulaması/komplikasyon (39064619/40119283/41697544) temaları gözlendi. | İkisi de en az üç temalı PMID sentezi için ön dayanak sunar; 200 abstract düzeyindeki denge ve kapsam bilinmiyor. Parkinson'ın bu örneklerdeki bağlantılı tema yapısı birincil öneriyi destekliyor; T2D'de sentezin yetersiz olduğu iddia edilmiyor. |
| Rezerv | Çekirdek metadata havuzu ve örneklem, tercih edilen N için potansiyel sunuyor. | Daha büyük kaynak havuzu ve yıl ağırlıklı çekirdek metadata rezervi. | Rezerv avantajı T2D'de. İkisinde de gerçek bilimsel/lisans/aile kaybı ölçülmedi; ham hit sayısı karar verdirmez. |
| Temizleme ve eligibility | MSA karşılaştırma grubu (39254698), karma bakımveren verisi (40329825), sendrom/multisistem olgusu (37954829) ayrılmalı. Bu on kayıtta body dışı tablo görülmedi. | Kovaryat olarak T2D (36597023), monogenik MODY (40303645), olgu sayım politikası (37378199) ve karma T1D/T2D alt grupları ayrılmalı. İki makalede yedi body dışı tablo görüldü. | Parkinson örneklerinde belirli tablo bağlantı işi daha az gözlendi; bütün Parkinson korpusunun daha kolay temizleneceği çıkarılamaz. İki aday da aynı tam tablo parser'ına ve bilimsel kapsam denetimine ihtiyaç duyar. |
| Factuality | P-001'de kayıtlı/test edilmiş paydalar; P-006'da 90 toplam/30 PD ayrımı; hücre/hayvan sonucunu insan tedavisine taşımama. | P-002'de doz, koşula göre N, güven aralığı ve tablo kanıtı; reçeteleme uygulamasını glisemik iyileşme saymama (40119283). | İkisi de sayısal, popülasyon ve nedensellik hataları için somut kaynak denetimi sunar. T2D'nin tablo/doz örnekleri özellikle güçlüdür; model hatası gözlenmiş sayılmaz. |
| Muhtemel Colab yükü | Uzun medyan tam gövdeyi tarayan seçim veya bütün chunk'ları işleyen yöntemlerde ek yük yaratabilir. | Daha kısa medyan böyle yöntemlerde avantaj sağlayabilir; en uzun gövde uç örneği ayrıca önemlidir. | Bunlar koşullu maliyet beklentileridir. Sabit model girdi bütçesinde tam gövde uzunluğu eğitim süresini doğrudan belirlemez; tokenizer/GPU ölçümü yok. |

**Maliyet yorumu:** Kelime ölçümlerinde body + dış tablo medyanı Parkinson'da 6.460,5, T2D'de 4.951,5'tir; maksimum body sırasıyla 10.906 ve 12.978'dir. Bu sayılar token, VRAM, süre veya maliyet oranına çevrilmedi. Seçilmiş girdinin gerçek token uzunluğu, chunk sayısı, padding/batching, hedef uzunluğu, üretim ayarları ve büyük model bağlamı pilotta ölçülmelidir. Aynı N, girdi sınırı ve modelle toplam kaynak kelimesi daha yüksek diye aynı oranda pahalı eğitim iddia edilemez. Her iki aday için D-005'in **45 ana eğitimi**, validation HPO, early stopping, üç training seed (23/42/7), pilotlar ve inference birlikte bütçelenir; maliyet gerekçesiyle bu zorunluluklar sessizce çıkarılmaz. Nihai N maliyet ve kaliteyle ana deneylerden önce belirlenir.

**Tercih gerekçesi ve alternatifler:** Parkinson; gözlenen bağlantılı bilimsel temalar, uzun metin temsilini zorlayan gövdeler, denetlenebilir alt grup/payda örnekleri ve tercih edilen büyüklüğü araştırmaya elveren metadata rezervini birlikte sunduğu için birincil öneridir. Bu dengeye dayalı bir yargıdır; tek ölçütte baskınlık veya istatistiksel üstünlük değildir. T2D, daha büyük rezervi ve güçlü tablo/doz factuality örnekleriyle çok yakın alternatiftir; rezerv önceliği ağır basarsa veya sonraki pilot Parkinson'ın kalite/maliyet varsayımını desteklemezse araştırmacı tarafından yeniden değerlendirilebilir. Şimdiden sayısal bir geri dönüş eşiği veya veri genişletme talimatı konmadı.

Endometriozis; ağrı/hasta deneyimi, cerrahi/fertilite ve koşullu mekanizma örnekleriyle geçerli üçüncü seçenektir. Daha kısa gövdeler maliyet açısından ön beklenti sunar; fakat bu örnekteki body dışı tablolar, protokol ve konu sınırı vakaları ek dikkat gerektiriyor. P-003/P-005, farklı uç noktalar ve paydaların korunması için güçlü örneklerdir. Tanı/biyobelirteç çeşitliliği bu küçük örnekte daha az gözlendi; bütün alan için yokluk iddiası değildir. Adaylar biyomedikal zorluk/insan değerlendirmesi kolaylığı üzerinden elenmedi (D-009). Hiçbir aday için doğrulanmış çalışmalar arası çelişki varsayılmadı; farklı model, alt grup ve sonlanımlar ayrı tutulur. B'nin kanıtı özgün abstract'lardır; D-004 açık kalır.

#### Sonraki korpus/parser planına devir

Bu tablo sonraki korpus/parser planı taslağının girdisidir (önerilen Plan 003); o planı başlatmaz, yeni indirme veya nihai şema uygulama yetkisi vermez. S5'teki sıra güncellemesiyle önce Plan 002 — Methodological Literature Verification and Reference Archive gelecektir. Devir koşulları seçilen Parkinson hastalığına uygulanır; yalnız Parkinson'ın on örneğinde dış tablo görülmemesi parser kapsamını daraltmaz.

| Gereksinim ve S3 dayanağı | Sonraki veri planında doğrulanacak kabul koşulu |
|---|---|
| **Tablo ve kanıt konumu:** T2D/endometrioziste toplam 16 body dışı tablo; P-002/P-003/P-005. | Body dışındaki table-wrap/float yapıları da bulunur; xref ve tablo kimliğiyle bağlanır. Bölüm sırası, başlık, sütun/satır başlıkları, hücreler, birimler, caption ve dipnotlar izlenebilir korunur; tekrar eklenmez. Zengin örneklerde kaynakla karşılaştırma yapılır. Görselden ibaret/ayrıştırılamayan tablo veya yalnız şekilden gelen kanıt sessizce var sayılmaz; sınır/eksiklik kaydedilir. |
| **Makale lisansı:** 30 çekirdek URI; on kayıtta üçüncü taraf istisna ifadesi. | OA üyeliği ve indeks etiketinden ayrı olarak makalenin lisans URI/sürümü, izin metni ve kullanılacak içeriğe özgü istisna/kredi satırları kontrol edilir. Koşullu/belirsiz kayıtlar ayrı kalır; açık onay olmadan uygun N'ye eklenmez. Yanıt hash'i ve denetim gerekçesi korunur. |
| **Bilimsel eligibility:** MSA/MODY/kovaryat, karma alt grup ve Journal Article etiketli derleme protokolü örnekleri. | Hastalık merkeziliği, gerçek özgün sonuç, tasarım, popülasyon/alt grup ve dahil/dışlama gerekçesi kayıt bazında tutulur. Makale türü veya Results başlığı yeterli sayılmaz. Olgu raporlarının ana kotadaki durumu açık karara sunulur; yalnız sayı tamamlamak için dahil edilmez. B için özgün abstract uygunluğu A'nın XML uygunluğundan ayrı doğrulanır. |
| **Metadata ve provenance:** v4 §3.1/3.3/7/8; S2 alan eksikleri. | PMID, başlık, abstract, yazarlar, dergi, yayın tarihi, DOI varsa, yayın türü, kaynak URL'si; A için PMCID ve bölümler desteklenir. MeSH, kaynak kimlikleri, lisans, tam sorgu/PMID listesi, indirme zamanı, ham yanıt/hash ve parser sürümü saklanır. Alan bazında eksikler/ayrıştırma başarısızlıkları raporlanır; eksik DOI tek başına zorunlu alan kaybı sayılmaz. Mevcut EFetch ayrıştırıcısı yeniden kullanılır; nihai şema bu sonraki planın işidir. |
| **Hedef sızıntısı:** ek abstract türleri, supplementary bölümler, paragraf/italik başlıklar; tam kopya yokluğu kısmi tekrar güvenliği değildir. | Ana referans ile diğer abstract/author summary/keywords ayrı tutulur; gövdedeki hedef niteliğindeki düğümler de temizlenir. PubMed–JATS metin farkları izlenir. Birebir/kısmi tekrar ve gizli hedef alanları için kaynak denetimi yapılır; meşru Results cümleleri yalnız referansa benzediği için otomatik silinmez. Seçici hedef abstract'ı kullanmaz; girdi→bölüm/tablo konumu izlenir. |
| **Study-family:** benzer PMID/DOI tek başına yeterli değil; chunk'lar yeni bağımsız makale değildir. | PMID/PMCID/DOI eşleştirmesi, normalize başlık/abstract yakın kopyaları ve ortak kohort/deney/kayıt kimlikleri incelenir; aile kimliği/gerekçesi ve çözülemeyenler saklanır. Pilot ve ana korpus aile düzeyinde ayrılır. İleride tüm makale/chunk ailesi aynı dış fold ve iç train/validation tarafında tutulur; çözülmemiş aileler için izolasyon doğrulanmış sayılmaz. |
| **Development exposure:** kilitli 30 makalenin tamamı, ilk başarısız smoke ayrıştırması dahil. | [s3_sample.json](../../../results/feasibility/s3_sample.json) ile PMID/PMCID/DOI ve çözümlenen yakın kopya/aile üyeliği üzerinden dışlama join'i yapılır. Tüm ana örnekler OOF testte yer alacağından bu kayıtlar yalnız bir fold'un testinden değil, **ana OOF korpusunun tamamından** çıkarılır. 30 kaydın hepsi uygun pilot sayılmaz; uygun 10 bağımsız pilot ayrıca doğrulanır ve ana N'ye sayılmaz. |
| **Kalite ve maliyet kapısı:** mevcut rezerv tahmini, kesin uygun N değil. | Ham/adayı/uygunu, dışlama nedenlerini ve kalan rezervi ayrı manifestlerde say; 200 alt sınır, 250–300 tercih ve koşullu 400–500 alternatifini koru. Veri planından sonraki temsil/runtime pilotunda gerçek token/kapsama/süre/VRAM ölç; D-005 toplam bütçesiyle nihai N'yi araştırmacıya sun. Test skoruyla seçim yok. D-010 erişim güvenliği, uv ve Git dışı ham cache yeniden kullanılır; S2 yeniden çalıştırılmaz. |

**Kayıt değerlendirmesi:** C-002'ye S3 araştırmacı kabulü işlendi; iddia nitelikli kalır. Yeni hastalık/N kararı alınmadığından DECISIONS'a seçim kaydı eklenmedi; D-004/D-006 açık. P-001–P-006 ve mevcut paper note'lar bu karşılaştırmanın kaynak dayanağıdır; yeni yayın doğrulaması yapılmadığı için registry/notlar yeniden üretilmedi. Devir tablosundaki planlanmış veri işleri yeni teknik borç diye çoğaltılmadı; TD-001 açık ve bilimsel Colab runner kabulü öncesindeki konumunu koruyor. Literatür, karar ve borç kayıtları gözden geçirildi; yeni kayıt gerektiren ayrı bulgu yok.

**Doğrulama / teslim:** S4'ün sayısal dayanakları salt okunur CSV/JSON kontrolüyle, PMID ve P-ID atıfları mevcut denetim/notlarla, yerel bağlantılar dosyalarla karşılaştırılır. S1–S3 artifact'leri, kod/config/bağımlılıklar ve kullanıcıya ait ham girdiler değişmeden korunmalıdır. Kod değişmediği için S3'te geçen 20 birim test yeniden çalıştırılmaz; bu turdaki kontroller belge/kanıt tutarlılığı içindir. Gerçek kontrol sonuçları aşağıda kaydedilir; model veya GPU başarısı çıkarılmaz.

`uv --cache-dir .cache/uv run --locked --offline python -X utf8 -` ile salt okunur inline denetim → **PASS**: S2/S3 CSV'lerindeki çekirdek sayıları, ağırlıklı tahminler, 300+10 rezerv aritmetiği, üç yapısal özet ve 7/7/5 kapsam etiketleri karşılaştırıldı; S4'teki **18 PMID** bilimsel denetimde mevcut, altı paper note erişilebilir. Değişen iki belgedeki **28 yerel bağlantı** ve e-posta biçimi taraması geçti. Başlangıç SHA-256 değerleriyle diğer **41 tracked dosya** (tüm S1–S3 kanıtları, kod/config/uv dahil) ve **11 ham kullanıcı girdisi** aynı; yeni dosya oluşmadı. Aktif dal doğru ve main `0dd7d59` olarak değişmeden duruyor. `git -c core.excludesFile= diff --check` → **PASS**. Birim test, API ve bilimsel runtime çalıştırılmadı. Seçili stage incelemesi ve commit/push referansları teslimde ayrıca doğrulanır.

**Durma noktası:** S4 önerisi araştırmacı incelemesindedir. Plan aktif konumunda açık kalır; S5, nihai hastalık/N kararı, sonraki plan uygulaması ve main merge yapılmadı. Rutin Git işlemleri yalnız mevcut plan dalındadır.

## Kapanış — S5 / 9 Aralık 2026

**Araştırmacı onayı:** Araştırmacı S4'ü kabul etti; Parkinson'ı Görev A/B'nin ortak konusu olarak seçti. Planın kapatılması, completed konumuna taşınması, commit, main merge ve GitHub push açıkça onaylandı. Önceki "seçim/inceleme/merge bekleniyor" ifadeleri ilgili slice'ın tarihsel checkpoint'idir; güncel durum bu kapanıştır.

| Slice | Kapanış kabulü |
|---|---|
| S0 | Ortak kapsam, tarih/lisans katmanları, veri rezervi ve ikincil insan değerlendirmesi kaydedildi; araştırmacı kabul etti (`491b9d7`). |
| S1 | Farklı alanlardan sekiz adayın kapsamı, MeSH/TIAB sorguları ve gerekçeleri doğrulandı; araştırmacı kabul etti (`59b2849`). |
| S2 | Ortak filtrelerle sayımlar, 8.000 son metadata örneği, alan eksikleri, sorgu/yanıt provenance'ı ve N senaryoları kaydedildi. Araştırmacı kümülatif örneklem sapmasını kabul etti; yeniden çalıştırma yapılmadı (`cc6f175`). |
| S3 | Kilitli 10×3 makalede yapı/lisans/kimlik ve bilimsel kapsam ayrı denetlendi; development exposure manifesti korundu. 20 ilgili birim test ve artifact kontrolleri geçti; araştırmacı sonuçları kabul etti (`d439e55`). |
| S4 | Nitel karar matrisi, Parkinson önerisi, yakın T2D alternatifi, belirsiz maliyet ve korpus/parser kabul koşulları birleştirildi; araştırmacı kabul etti (`8db2aab`). |
| S5 | Parkinson seçimi D-011'e gerekçe/alternatif/onay takibiyle kaydedildi; plan arşivlendi, giriş/kanıt bağlantıları ve sonraki plan sırası güncellendi. Kapanış ve merge yetkisi açık; Git sonuçları teslim raporunda doğrulanır. |

**Devredilenler:** S4'teki devir tablosu veri toplama, zorunlu metadata/provenance, makaleye özgü lisans/istisnalar, body dışı tablolar, scientific eligibility, hedef sızıntısı ve study-family kabul koşullarının tek sahibidir. İncelenen 30 kayıt ve ilişkili aileler ana OOF korpusundan çıkarılacak; ana N dışında 10 uygun bağımsız pilot ayrıca doğrulanacak. Nihai veri şeması ve tam korpus bu planın çıktısı değildir. Korpus/parser işleri sonraki korpus planına devredildi; yöntemsel literatür planının veri toplama yetkisi sayılmaz.

**Açık konular:** D-004 B model kullanım koşulu, D-006 nihai N (minimum 200; tercih 250–300; koşullu 400–500; ayrı 10 pilot), D-005'in pilot sonrası HPO/early-stopping/bütçe ayrıntıları ve D-008 koşullu lisansların tekil onayı korunur. Yerel v4 §3 ders sorumlusu konu onayını ister; alınmış onay kanıtı yoktur, sorumlu araştırmacı ve takip sahibi D-011'dir. Bu takip Plan 001 kapanışına engel değildir. TD-001 açık; bilimsel Colab runner kabulünden önce ele alınır.

**Kayıtlar ve koruma:** CLAIMS'teki C-001/C-002 nitelikli kaldı; konu seçimi model üstünlüğü veya kesin 200 çift kanıtına dönüştürülmedi. Altı literatür kaydı ve notların dar doğrulama sınırları korundu; yöntemsel literatürün kapsamlı doğrulaması henüz yapılmadı. Yeni TD veya gereksiz belge oluşturulmadı. S5'te yeni API, makale/model/tokenizer indirme, eğitim veya bilimsel deney yürütülmedi; yalnız kapanış ve belge/Git işlemleri yapıldı.

**Kapanış kontrolleri:** `uv --cache-dir .cache/uv run --locked --offline python -X utf8 -` ile salt okunur inline denetim **PASS**: tüm tracked Markdown belgelerinde **75 yerel bağlantı**, kod bloğu dengesi ve eski aktif plan bağlantısının kalmaması; D-001–D-011 sırası, iki nitelikli claim, altı registry/not/PMID eşleşmesi, JSON geçerliliği, AGENTS <80 satır ve Plan 002 dosyasının/aktif planın bulunmaması doğrulandı. Değişmesi gerekmeyen **34 tracked dosya** (kod, testler, sonuç/config, uv, registry/notlar ve TD dahil) ile **11 özgün ham kullanıcı girdisinin** SHA-256 değerleri aynı; girdiler ignore durumunda. Yapılandırılmış Git yazar kimliği hash'i aynı; kişisel değerler yazdırılmadı. Ayrı gizlilik kontrolünde **43 paylaşılabilir dosya** özel iletişim adresiyle değer gösterilmeden tarandı ve **PASS** verdi. `git -c core.excludesFile= diff --check` geçti. Runtime kodu ve fixture'lar S3'ten beri değişmediği için orada geçen 20 birim test tekrar çalıştırılmadı; API/GPU kontrolü yapılmış gibi gösterilmedi.

**Git kapanış yöntemi:** Başlangıç temiz plan dalı `8db2aab`, main/origin-main `0dd7d59`; `fetch origin` sonrası plan dalında uzakla fark 0/0. Seçili kapanış dosyaları incelenerek plan dalında commit/push edilir; ardından main `pull --ff-only` ile güncellenip onaylı plan birleştirilir ve main push edilir. Zorlama, geçmiş yeniden yazımı, yazar/erişim ayarı değişikliği yoktur. Gerçek commit/merge/remote eşitliği teslim raporu ve Git referanslarıyla doğrulanır; sonraki plan dalı açılmaz.

**Sonraki adım ve durma:** **Plan 002 — Methodological Literature Verification and Reference Archive** için ileride ayrı taslak ve araştırmacı incelemesi gerekir; bu plan henüz oluşturulmadı veya başlatılmadı. Önceki korpus planı numarası 002 olan ileriye dönük atıflar sonraki korpus/parser planına yönlendirildi (önerilen 003); Guide P-aşamaları değişmedi. Aktif uygulama planı yoktur. Bu kapanış yeni korpus, pilot veya model uygulamasını yetkilendirmez.
