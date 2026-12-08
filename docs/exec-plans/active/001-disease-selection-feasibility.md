# Plan 001 — Disease Selection and Data Feasibility

**Durum / tarih:** Onaylı; S0/S1 tamamlandı, S2 sürüyor; S3–S5 başlamadı / 8 Aralık 2026.

**Araştırmacı onayı:** Araştırmacı genel tasarımı; alan çeşitliliği, dışlama rezervi, çeşitliliği koruyan örnekleme, belirsizlik ayrımı ve ikincil insan değerlendirmesi düzeltmeleriyle onayladı. Aktif planı kaydetme, güncel main'den dal açma ve S0 uygulaması açıkça yetkilendirildi. S0 sonunda sonuç ve S1'e geçiş önerisi raporlanacak; bu checkpoint S1'i yürütmez.

**Uygulama dalı:** `plan/001-disease-selection-feasibility`.

**Guide aşaması:** P0 — hastalık ve veri fizibilitesi.

## Amaç, kapsam ve kapsam dışı

Görev A'nın tam makale gövdesi → yazar abstract'ı üretimi ve Görev B'nin özgün abstract'lardan PMID destekli tematik sentezi için ortak hastalık adaylarını karşılaştır. En güçlü 2–3 aday ve gerekçeli birincil öneri üret; nihai hastalık seçimi araştırmacınındır. Ham PubMed hit sayısı kullanılabilir eğitim verisi sayısı değildir.

D-001/D-006 uyarınca A için en az 200 lisansa uygun, işlenebilir özgün araştırma gövdesi–abstract çifti, B için aynı hastalıkta en az 200 geçerli özgün araştırma abstract'ı gerekir. Tercih 250–300, kalite uygunsa 300'dür. 400–500 yalnız fizibilite alternatifidir; yeni zorunluluk değildir. Ana N dışında PMID/yakın kopya/çalışma ailesi düzeyinde bağımsız 10 pilot hedefi korunur. Sayı için kalite ve konu uygunluğu gevşetilmez; nihai N bu planda sabitlenmez.

Plan; sınırlı resmi API sorguları, aday başına sınırlı metadata incelemesi, en güçlü adaylarda küçük XML örneklemi ve bunları destekleyen küçük araçları kapsar. Tam ölçekli toplama/parser pipeline'ı Plan 002'nin konusudur. Model/tokenizer indirme, inference, GPU kullanımı, temsil pilotunu yürütme, fold üretme, fine-tuning/LoRA/HPO veya ana deney yoktur.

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
- **Bölüm koruma kabulü:** İç içe JATS body/sec sırası ve başlıkları korunabilir mi; Methods/Results/Discussion veya eşdeğerleri mevcut mu; front abstract, gövde içindeki author summary ve keywords/hedef tekrarları güvenli biçimde ayrılabiliyor mu kaynak XML üzerinden kontrol edilir. Başarısızlıklar kaydedilir; nihai veri şeması ve tam parser pipeline'ı Plan 002'de tamamlanır.

### S4 — Karşılaştırma, riskler ve öneriler

- **Amaç/yöntem:** Zorunlu koşullar ve nitel avantaj/dezavantajlar üzerinden 2–3 finalist ve birincil öneri; kanıt yetersizse öneri koşullu, zorla kazanan yok.
- **Dosyalar/çıktı:** Aday CSV'si ve bu planın öneri bölümü; gerekirse kanıt bağlantılı C/TD kaydı.
- **Bağımlılık:** S2–S3.
- **Kabul:** Hedef + rezerv, doğrulanmış kayıt + tahmin + bilinmeyenler ayrılmış; 250–300 tercih ve büyük N alternatifleri korunmuş; lisans/indeksleme/OA seçilim/örneklem sınırları görünür; alan bilgisi ana eleme gerekçesi değil. Nihai hastalık/N seçilmemiş.
- **Kontrol:** Öneri → CSV/JSON/PMID kanıt zinciri. D-005'in 45 ana eğitimine ek HPO/pilot/inference yükü maliyet sürücüsü olarak dikkate alınır; ölçülmemiş Colab süresi vaat edilmez.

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

Plan açık; S2 sürüyor, S3–S5 başlamadı. Planın kapanışı S5 ve araştırmacı onayı gerektirir; S2 onayı main merge yetkisi değildir. Commit/push öncesi seçili stage incelemesi yapılır; main güncellenmez.
