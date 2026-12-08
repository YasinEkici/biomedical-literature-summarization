# Plan 000 — Project Initialization

**Durum:** Tamamlandı — S0–S5 kabul edildi; araştırmacı 8 Aralık 2026'da kapanışı ve main'e birleştirmeyi onayladı.

**Tarih:** 8 Aralık 2026 · **Kapsam:** Asgari repository ve çalışma düzeni.

**Uygulama dalı:** Güncelliği fetch ile doğrulanmış `main` üzerinden `plan/000-project-initialization`.

**Aşama ilişkisi:** Workflow Plan 000; bilimsel rehberin P0 konu fizibilitesinden önceki hazırlık.

Araştırmacı bu planı 8 Aralık 2026'da değişikliklerle onayladı; kabul kanıtını inceledikten sonra aynı tarihte kapanış ve main'e birleştirme onayını verdi. Kesinleşen kararlar `docs/DECISIONS.md` içinde; gerçekleşen slice kanıtları ve nihai kapanış §13'tedir. Güncel Git/yazarlık yetkisi D-007 ve kanonik AGENT_WORKFLOW §7'ye göre uygulanır. Başlangıçta hazırlanan notebook daha sonra araştırmacı tarafından çalıştırıldı; gerçek Colab/Drive raporu kaynak hash'leriyle doğrulandı.

## 1. Amaç ve sınırlar

Sonraki çalışmalarda araştırmacı ve agent'ın hangi belgeyi okuyacağını, hangi dalda çalışacağını, karar ve kanıtı nereye kaydedeceğini ve kodu Colab'da nasıl çalıştıracağını açık hale getirmek. Öncelik ders projesinin teslimidir; yayın genişletmeleri ayrı karardır.

**Kesinleşmiş kapsam:** Tek hastalık; 200 zorunlu alt sınır, tercih edilen hedef 250–300/kalite varsa 300. Kapsamın sahibi D-001/D-006, ana deney tasarımının sahibi D-005'tir ([DECISIONS](../../DECISIONS.md)). Hastalık ve nihai N sonraki fizibilite/pilot kapılarında belirlenir. Plan 000 bu tasarımı belgeler; HPO, early stopping veya multi-seed eğitim yürütmez.

Plan 000; kısa giriş belgelerini, kayıt şemalarını, execution plan şablonunu, dosya dışlama kurallarını ve temel ortam kurulum yolunu kapsar. Hastalık seçimi, PubMed/PMC sorgusu veya veri indirme, makale taraması, split üretimi, model indirme/eğitim/inference ve bilimsel değerlendirme kapsam dışıdır. GPU eğitimi veya ücretli kaynak kullanımı başlatılmaz. Rutin Git işlemleri onaylı plan dalında yetkilidir; main'e merge açık araştırmacı onayını bekler.

## 2. Başlangıçta incelenen repository ve kaynaklar

Aşağıdaki envanter ilk incelemeyi gösterir; onaylanan yol normalizasyonları S1'de uygulandı. Güncel yollar §4 ve PROJECT_CONTEXT içindedir.

| Mevcut kaynak | Rol / gözlem |
|---|---|
| `README.md` | Proje adı ve tek cümlelik açıklama; kurulum ve aktif plan yönlendirmesi henüz yok. |
| `.gitattributes` | Mevcut `* text=auto` satır sonu politikası. |
| `docs/NLP_Donem_Projesi_Biyomedikal_Metin_Ozetleme_duzeltilmis_v4.docx` | Güncel ders yönergesi; DOCX içindeki metin ve tablolar okundu. Zorunlu teslimlerin kaynağı. |
| `docs/ULTIMATE_PROJECT_GUIDE_v1.1.md` | Bilimsel ana rehber; tamamı okundu. |
| `docs/NLP_AGENT_WORKFLOW.md` | Çalışma metodolojisi v1.0; tamamı okundu. İstenen `docs/AGENT_WORKFLOW.md` şu anda bu adla mevcut. |
| `docs/MODEL_TRAINING_PROTOCOL_v0.2.md` | Taslak operasyonel eğitim protokolü v0.2; tamamı okundu. İstenen sürümsüz ad henüz yok. |
| `docs/literature/current/` | DR4/DR5/DR6 birleşik Markdown raporları ve `DR4_DR5_DR6_Proje_Rehberi.docx`; envantere alındı. Birincil yayın doğrulaması yapılmadı. |
| `docs/literature/legacy/` | ChatGPT ve Claude DR1–3 raporları; tarihsel araştırma izleri. Tam içerik ve bibliyografya yeniden denetlenmedi. |

Başlangıç incelemesinde kökte/üst dizinlerde uygulanabilir `AGENTS.md` ve repository içinde `CLAUDE.md` bulunmadı. Kod, notebook, test, bağımlılık manifesti/kilidi ve `.gitignore` yok. Mevcut dal `main`; `git ls-files` yalnız `README.md` ile `.gitattributes` gösteriyor, `git status --short` ise `?? docs/` bildiriyor. Mevcut belgeler kullanıcı girdisidir; izlenmiyor olmaları silme veya topluca stage etme gerekçesi değildir.

`git` PATH üzerinde bulunamadı; salt okunur Git kontrolleri GitHub Desktop'ın paketlediği Git ile yapıldı. Global ignore dosyası için erişim uyarısı alındı; durum incelemesinin bu sınırlılığı kaydedildi. Remote senkronizasyonu/fetch yapılmadı; yerel `main`'in güncel olduğu doğrulanmadı. Yerel Python 3.13 mevcut; proje Python sürümü olarak kabul edilmiş değil.

## 3. Belge otoritesi ve tek kayıt ilkesi

Yönerge zorunlu teslimleri, Ultimate Guide bilimsel yaklaşımı, workflow çalışma/onay/dal düzenini, Training Protocol ise eğitim ve runtime sözleşmesini belirler. Güncel araştırmacı kararları DECISIONS içindedir; eski kaynak önerilerine göre önceliklidir. Eğitim protokolü bilimsel kapsamı değiştirmez. Kalan çelişkiler sessizce çözülmez; §10'da gösterilen çözüm önerisi ilgili aşamadan önce araştırmacıyla karara bağlanır.

Bu plan Plan 000'ın kapsam, slice, kabul ve kapanış bilgilerinin tek ana dosyasıdır. Projenin bütün bilimsel ayrıntıları buraya kopyalanmaz. Aynı bilgi için aşağıdaki tek sahip kullanılır; diğer yerlerde bağlantı ve kimlik bulunur. Gelişen proje belgeleri, protokoller ve doğrulanmış literatür notları Git'e dahil edilir; yerel ham girdiler için D-003 ve §4 uygulanır.

| Dosya / kayıt | Sahip olduğu bilgi | Oluşturulma zamanı |
|---|---|---|
| `README.md` | İnsan için proje girişi, kurulum/çalıştırma ve kısa durum bağlantıları | Plan 000 |
| `AGENTS.md` | Okuma sırası, aktif plan bağlantısı, yetki ve çalışma sınırları | Plan 000; hedef <80 satır |
| `CLAUDE.md` | Yalnız `AGENTS.md`'ye yönlendirme | Plan 000; oluşturulması onaylandı |
| `docs/PROJECT_CONTEXT.md` | Kısa ve kararlı görev kapsamı, belge otoritesi ve kaynak haritası | Plan 000; yaklaşık bir sayfa |
| Dört ana referans | Kendi bilimsel/yönergesel/operasyonel içerikleri | Mevcut kaynaklar korunur |
| `docs/DECISIONS.md` | D-ID ile onaylı ve önerilen önemli kararların gerekçeli geçmişi | Plan 000 |
| `docs/CLAIMS.md` | C-ID ile proje iddialarının kanıt ve sınırlılık durumu | Plan 000; başlangıçta bilimsel sonuç kaydı yok |
| `docs/exec-plans/TEMPLATE.md` | Yeniden kullanılabilir execution plan iskeleti | Plan 000 |
| `docs/exec-plans/active/`, `completed/` | Aktif/tamamlanan planın kendi uygulama kanıtı ve kapanışı | Plan 000 completed altında; yeni aktif plan henüz yok |
| `docs/exec-plans/tech-debt.md` | TD-ID ile gerçek, çözülmemiş teknik sorunlar | Plan 000 |
| `docs/literature/registry.yaml` | Bir kez kaydedilen bibliyografik kimlik, rol ve doğrulama durumu | Plan 000'da şema; ilk kullanılan kaynakla kayıt |
| `docs/literature/papers/<paper_id>/note.md` | Kaynağın bu projeye katkısı, doğrulanan sonuç ve uyarlama sınırları | İlgili yayın gerçekten kullanıldığında |
| `docs/DATA.md` | Sorgu, lisans, şema, uygunluk/QC ve split manifestlerine referans | İlk veri planı |
| `docs/EVALUATION_PROTOCOL.md` | Metrik, seçim, karşılaştırma ve test izolasyonu kuralları | Pilot öncesi taslak; ana test öncesi kesinleştirme |
| `configs/` | Gerçek çalıştırma ayarları | İlgili kod/deney geldiğinde |
| `results/registry.csv` | Gerçek run ve metriklerin tek küçük indeksi | İlk deney |

`PROJECT_CONTEXT` rehberin özetiyle büyütülmez; ayrı `RESEARCH_PLAN`, ikinci sonuç tablosu, her karar için ayrı dosya veya otomatik dokümantasyon denetim sistemi kurulmaz. Aktif plan durumu için AGENTS/README yalnız plan bağlantısı ve kısa aşama etiketi taşır. Bir öneri karara dönüşünce kanonik ayrıntı DECISIONS'a geçer; plan o D-ID'ye referans verir. Kapanış kanıtı plan içinde kalır.

## 4. Hedef dosya düzeni ve kaynakların korunması

Araştırmacının onayladığı ve S1'de uygulanan yol normalizasyonları:

- `docs/NLP_AGENT_WORKFLOW.md` → `docs/AGENT_WORKFLOW.md`
- `docs/MODEL_TRAINING_PROTOCOL_v0.2.md` → `docs/MODEL_TRAINING_PROTOCOL.md`

Normalizasyon sırasında içerik ve iç sürüm başlıkları korundu; taşıma SHA-256 ile kontrol edildi. Sonraki onaylı bilimsel belge güncellemeleri bu ilk taşıma kontrolünden ayrıdır; D-005/D-006 için Guide ve Training Protocol aynı dosyalarda güncellendi. Dosyalar başlangıçta untracked olduğundan yerel taşıma kullanılmıştır; ikinci kopya veya boş yönlendirme belgesi yoktur. Ultimate Guide ve yönergenin mevcut adları korunur; Guide içindeki tarihsel kaynak adları tarihsel kayıt olarak değerlendirilir.

Plan 000'da yalnız §3'te bu aşamaya atanmış dosyalar ve ihtiyaç doğarsa aşağıdaki ortam dosyaları oluşturulur. Sonraki kod düzeni için öneri: `src/collect/`, `src/parse/`, `src/representation/`, `src/training/`, `src/inference/`, `src/evaluation/`, `src/synthesis/`; ince çalıştırıcılar `notebooks/`, kontroller `tests/` altında. Bunlar bugün boş klasör ağacı olarak açılmaz. Küçük paketleme/komut giriş noktası bootstrap için gerekirse asgari tutulur; bilimsel pipeline yazılmaz.

`.gitignore`: orijinal ders yönergesi DOCX'i, `docs/literature/current/` ve `legacy/` ham DR girdileri, makale PDF'leri; ayrıca yerel `.venv`, `.cache`, Python/test cache'leri, `.env`/kimlik dosyaları, `.ipynb_checkpoints`, `scratch/`, indirilen `data/`, `splits/`, `outputs/`, `runs/`, model cache ve checkpoint'leri. Dışlama yerel dosyaları silmez. `docs/` veya `docs/literature/` bütünü dışlanmaz; registry ve `papers/<paper_id>/note.md` Git'e uygundur. Kalıcı büyük artifact'ler Drive'dadır; yerel artifact dizinleri yalnız çalışma/cache alanıdır. Paylaşılabilir küçük manifestler incelemeyle eklenir. `*.json`, `*.csv`, `*.yaml` gibi bütün dosya türlerini dışlayan kurallar kullanılmaz. Notebook'ta hassas çıktılar temizlenir. Ignore önceden izlenen dosyaları kaldırmaz; agent seçili stage içeriğini her commit öncesi inceler.

## 5. AGENTS ve günlük çalışma sözleşmesi

`AGENTS.md` şu kısa akışı tanımlar: güncel kararları, aktif planı ve workflow'u oku → ilgili bilimsel/operasyonel kaynaklara git → yalnız onaylı kapsamı uygula → kabul kontrollerini çalıştır → gerçek kanıtı ve kalan sorunu plana yaz → araştırmacı incelemesine sun. Taslak/onaylı/uygulamada/tamamlandı durumları gerçek yürütmeyle eşleşir. Gözlenmemiş Colab/GPU sonucu başarı olarak raporlanmaz. Onayla oluşturulan `CLAUDE.md` bu sözleşmeyi tekrar yazmaz; AGENTS'a yönlendirir.

Dal politikası bağlayıcıdır; aşağıdaki üç kural sonraki plan şablonunda da yer alır:

- **Use a dedicated branch from updated main for every execution plan.**
- **Merge completed plans only after researcher approval.**
- **Follow the branch policy in docs/AGENT_WORKFLOW.md.**

Her onaylı plan `plan/<NNN>-<short-name>` dalında yürür; bütün slice'lar aynı plan dalındadır. Aktif planın uygulaması doğrudan `main` üzerinde yapılmaz. Bu dosya önce main çalışma ağacında inceleme taslağı olarak hazırlanmış, onaydan sonra S0'da korunarak uygulama dalına alınmıştır. Yeni plan da güncellenmiş `main` üzerinden başlar. Force-push ve paylaşılan geçmişi yeniden yazma yoktur.

Kanonik Git ve yazarlık politikası `docs/AGENT_WORKFLOW.md` §7'dir (D-007); tam kurallar burada çoğaltılmaz. Agent onaylı planın rutin Git operasyonlarını ek izin istemeden yürütür; GitHub Desktop araştırmacının izleme/manuel müdahale arayüzüdür. Önceki rutin commit/push için ayrıca yetki veya araştırmacının bizzat yayımlaması şartları kaldırılmıştır. Kapanış dosyaları ve kabul kanıtı hazırlandıktan sonra açık araştırmacı merge onayı istenir; onay gelince agent merge ve güncellenmiş main push işlemini yapar. Kullanıcı değişiklikleri korunur; sonraki plan kendiliğinden başlatılmaz.

## 6. Decisions, Claims ve Tech Debt

| Kayıt | Asgari alanlar | Kullanım kuralı |
|---|---|---|
| `D-001` | Tarih, durum, bağlam, seçenekler, seçilen karar, gerekçe, etkiler, ilgili plan/run, onaylayan | Bilimsel kapsam, bağımlılık yaklaşımı ve dış servis gibi önemli seçimler. Eski karar silinmez; superseded ve yeni D-ID bağlantısı kullanılır. Rutin ayarlar config'te kalır. |
| `C-001` | Tam ve sınırlandırılmış iddia, durum, kanıt/artifact veya paper ID, kapsam, sınırlılık, değerlendiren/tarih | Destekli, nitelikli, desteklenmemiş veya geri çekilmiş durumları ayrılır. Test geçmesi bilimsel başarı kanıtı değildir; veri/sonuç yokken skor veya üstünlük kaydı açılmaz. |
| `TD-001` | Tarih, somut sorun, bilim/yeniden üretilebilirlik etkisi, önem, çözülmesi gereken aşama, sonraki eylem/sorumlu, durum, kapanış kanıtı | Gerçek eksik/borç için kullanılır; her gelecek iş borç değildir. Bloker açıkken ilgili kapı tamamlandı sayılmaz. |

DECISIONS kayıtları: D-001 kapsam, D-002 uv, D-003 Git kapsamı/giriş dosyaları, açık D-004 B model kullanım koşulu; D-005 ana deneyde HPO/early stopping/üç seed, D-006 korpus hedefi, D-007 güncel Git/yazarlık yetkisi. Henüz seçilmeyen hastalık, nihai N ve modeller “karar verildi” diye yazılmaz. CLAIMS başlangıcı yalnız şema ve “henüz deneysel iddia yok” açıklamasıdır. Tech Debt yalnız somut açık sorunlarla başlar; boş TD numaraları veya varsayımsal borç listesi yaratılmaz. Planın açık maddeleri §11'de ilgili karar kaydına bağlanır.

Görev B'nin ilerideki yüksek hacimli `claim_id`–PMID–pasaj destek kayıtları kendi run artifact'idir. `CLAIMS.md` bu satırları tekrar tutmaz; rapor düzeyindeki iddiaları ve gerektiğinde bu artifact'e bağlantıyı taşır.

## 7. Execution plan şablonu

`docs/exec-plans/TEMPLATE.md` aşağıdaki iskeleti içerir. Ayrı slice raporları açılmaz; gerçekleşen kanıt ilgili planın içine eklenir.

```markdown
# Plan NNN — Başlık
Durum / tarih / araştırmacı onayı / uygulama dalı / ilgili Guide P-aşaması

## Amaç, kapsam ve kapsam dışı
## Girdiler ve ilgili kaynak / D-ID / C-ID / TD-ID bağlantıları
## Önerilen çıktılar ve bilgi sahipliği
## Dal ve yetki kuralları
- Use a dedicated branch from updated main for every execution plan.
- Merge completed plans only after researcher approval.
- Follow the branch policy in docs/AGENT_WORKFLOW.md.
## Slice'lar
Her slice: amaç; değişecek dosyalar; bağımlılıklar;
kabul kriterleri; kontrol komutları; beklenen artifact'ler.
## Riskler ve açık kararlar
## Uygulama kanıtı
Slice / gerçek komut / ortam veya commit / geçti-kaldı-çalıştırılmadı /
artifact kimliği ve hash / kalan sorun. Bilimsel koşu varsa run_id.
## Kapanış
Gerçek çıktılar; kabul sonuçları; D/C/TD değişiklik bağlantıları;
kalan blokerler; araştırmacı incelemesi; önerilen sonraki adım.
```

Kaynak, komut ve artifact yalnız gerçekten varsa doldurulur; örnek değerler gerçek ölçüm gibi sunulmaz. Onaylanan rutin, geri alınabilir slice içi düzeltmeler yeni izin gerektirmez. Araştırma tasarımı, veri, bütçe, değerlendirme, dış servis veya yıkıcı işlem değişikliği açık karar gerektirir.

## 8. Literatür kayıt sistemi

Mevcut `current/` ve `legacy/` yerelde korunur ve Git dışında kalır. Bunlar araştırma izidir; birincil yayın ve proje kanıtı yerine geçmez. Registry ve doğrulanmış notlar Git'e dahildir. Plan 000'da raporlardaki bütün referanslar kayda aktarılmaz, PDF indirilmez ve yeniden literatür taraması yapılmaz.

`registry.yaml` için asgari kayıt: `paper_id`, `citation`, `doi`, `url`, `role`, `verification_status`, `verified_at`, `note_path`. DOI yoksa null; bibliyografik alanlar tahmin edilmez. Kararlı yerel `P001` gibi kimlikler kullanılır; aynı DOI/yayın tek kayıttır. Durumlar: `lead`, `metadata_verified`, `claim_verified`; sayısal bir iddia için yalnız metadata doğrulaması yeterli değildir. Guide'daki V/R/L durumları aktarılırsa bunlar tarihsel kaynak notudur; bu agent'ın yeni doğrulaması gibi işaretlenmez.

Her kullanılan kaynak için `papers/<paper_id>/note.md`: araştırma sorusu; veri/split/model/metrik; gerçekten kontrol edilen sonuç, tablo/sayfa ve koşulları; projede uyarlanan unsur; bu projenin farkı; caveat ve doğrulama tarihi. Bibliyografik künyeyi tekrar yazmak yerine registry ID'sine bağlanır. Kaynağın lisansı kaydedilir; indirilen makale PDF'leri Git'e konmaz. Literatür bulgusu ile bu projenin sonucu ayrı tutulur; doğrulanmayan skor rapora taşınmaz.

## 9. GitHub Desktop, Colab, Drive ve bağımlılıklar

| Katman | Sorumluluk / teslim |
|---|---|
| Yerel repository + GitHub | Kod, config, notebook, tek bağımlılık kilidi, test, belgeler ve izinli küçük indeks/manifestler. Repository'nin private olduğu varsayılmaz; araştırmacı kontrol eder. |
| Colab | Belirli commit checkout; ortam kurulumu; ileride modüllerin çalıştırılması. Notebook bilimsel mantığın ikinci kopyası olmaz. Kullanıcı GPU koşularını başlatır; agent erişimi varsayılmaz. |
| Google Drive | Lisansa uygun ham/işlenmiş veri, split'ler, checkpoint/adapter, tahmin ve loglar. Mantıksal yol + sürüm + hash ile referans; makineye özgü mutlak yol kanonik kimlik değildir. |

İleride önerilen Drive düzeni: `data/<data_version>/`, `splits/<split_id>/`, `runs/<run_id>/<system>/fold_<k>/`. `run_id`, config/data/split hash ve kod commit'i provenance ile bağlanır. Büyük veriler runtime yerel diskinde işlenir; doğrulanmış snapshot'lar Drive'a aktarılır. Önceki iyi checkpoint yeni kopya doğrulanmadan silinmez. `COMPLETE`, resume ve OOF sözleşmesinin ayrıntısı Training Protocol'de kalır; Plan 000 bunları uygulamaz.

Kimlik bilgileri notebook/repo/URL içine yazılmaz; yetkili secret/ortam mekanizması kullanılır. Private repo erişimi ve Drive mount araştırmacının yetkisiyle yapılır. Bu plandaki Colab doğrulaması yalnız paket/import ve sentetik dosya erişim kontrolüdür; gerçek veri/model/GPU deneyi değildir. Drive erişimi varsa araştırmacının belirlediği küçük geçici test alanı kullanılır; yoksa Drive entegrasyonu “doğrulanmadı” olarak kalır.

**Kesinleşmiş bağımlılık kararı:** [D-002](../../DECISIONS.md#d-002--tek-bağımlılık-yönetimi-uv). Yerel ve Colab ortamında `pyproject.toml` + tek `uv.lock` kullanılır. Manifest doğrudan ihtiyaçları, kilit çözülmüş sürümleri taşır. Resmî uv belgeleri [proje dosyalarını](https://docs.astral.sh/uv/concepts/projects/layout/) ve [kilit/senkronizasyon davranışını](https://docs.astral.sh/uv/concepts/projects/sync/) tanımlar. Ayrı/elle yönetilen requirements dosyası veya ikinci lock oluşturulmaz.

uv seçimi kapanmıştır; bootstrap kontrolü aracın seçimini yeniden açmaz. Python/ortam uyumluluğu gerçek kontrollerle belirlenir. Asgari stdlib bootstrap Python 3.11+ kullanır; bilimsel paketler ve GPU Python/CUDA uyumu sonraki ilgili planda değerlendirilir. Bu aşamada PyTorch kurulmaz. Colab'ın proje kodu uv'nin `.venv` yorumlayıcısı üzerinden çalışır; kernel ortamıyla karıştırılmaz.

Plan 000'da yalnız bootstrap için gerekli az sayıda paket/dev aracı eklenir. Transformers/PEFT/evaluate ve metrik paketleri ilgili slice'ta ihtiyaç ve uyumluluk kontrolüyle gelir; bütün olası kütüphaneler peşinen kurulmaz. GPU paket uyumluluğu bu aşamadaki CPU kontrolüyle kanıtlanmış sayılmaz.

Gerçek yerel doğrulamalar §13'tedir: `uv lock --check`, `uv sync --locked`, proje yorumlayıcısıyla asgari import/ortam raporu ve `uv pip check`. Colab'da aynı komutlar gerçek koşuyla ayrıca doğrulanır; tekrar bootstrap kilidi değiştirmemeli. Notebook sürüm, commit ve lock hash raporlar. T4 GPU smoke, optimizer adımı, adapter/resume ve büyük model VRAM ölçümü sonraki runtime planına aittir. Bu plan için yeni bir protokol dondurma belgesi açılmaz.

## 10. Çelişkiler, farklılıklar ve önerilen işlem

| Konu / kaynaklar | Tespit | Önerilen işlem ve kapı |
|---|---|---|
| Stratification — yönerge §4.2 vs Guide §4.3 / Training §4 | Tek hastalıkta hastalık etiketine göre stratification işlevsiz. | Grup izolasyonu korunur; uygunsa çalışma türü gibi önceden tanımlı etiket. Kesin kural ve küçük sınıflar değerlendirme/split planında onaylanır. |
| Tarih sınırı — yönerge ve Guide | 2026-11-08 bitişi var; indirme tarihindeki güncel bitişe de izin veriliyor. Açık seçenek, otomatik güncelleme değil. | Tarih aralığı sorgu dondurulurken karara bağlanır. Bugünün tarihi gerekçesiyle sessizce uzatılmaz. |
| Repo yolları — Guide §4.3 vs Workflow §3/7 ve Training §8 | Guide `docs/decisions/`, kök `literature/`, `outputs/`, `requirements.lock` öneriyor; workflow tek DECISIONS, `docs/literature/` ve Drive ayrımı öneriyor. Guide yapıyı repo incelemesi yapılmamış öneri olarak işaretliyor. | §3–4'teki workflow uyumlu harita önerilir; mevcut literatür yerinde kalır. Büyük artifact Drive'da, yerel outputs yalnız ignore edilen scratch/cache olabilir. Ayrı karar klasörü kurulmaz. |
| Gerçek dosya adları vs hedef adlar | Başlangıçta Workflow ve Training Protocol farklı adlardaydı. | D-003 ile kapandı; §4'teki içerik koruyan taşıma S1'de uygulandı. |
| Dependency kilidi — eski kaynak önerileri | Eski belgelerde farklı kilit/yönetici önerileri var. | D-002 ile kapandı: uv + pyproject.toml + uv.lock. İki ortamda gerçek bootstrap kontrolü; farklı lock oluşturulmaz. |
| B model kullanım koşulu — Guide §6 / Training §1 | Mevcut öneriler B'de A'da eğitilen modelin zorunlu olup olmadığını kesinleştirmiyor. | D-004 açık: araştırmacı öğretim üyesiyle B model uygulamasından önce netleştirir; altyapıyı engellemez. |
| P0 ve Plan 000 | Guide P0 konu/lisans fizibilitesi; workflow 000 repository hazırlığı. | Aynı aşama diye etiketleme. Plan 000 hazırlıktır; önerilen Plan 001, Guide P0'a karşılık gelir. |
| Pilotun bağımsızlığı — önceki kaynak ifadeleri | Özetteki tercih ifadesiyle ayrıntılı pilot tasarımı farklıydı. | D-006 ile bağımsız 10 pilot hedefi her iki belgede uyumlu. Ana N'ye sayılmaz; ana testten sessizce ödünç alınmaz. |
| Ana veri kapısı — Guide P0/P1 vs Training T0 | Guide P0 tablosu 200+ uygun çift hedefini veriyor; Training pilot öncesi bütün ana korpusun indirilmesinin gerekmediğini açıklıyor. | Önce fizibilite ve bağımsız pilot; ana deney öncesi gerçek ≥200 uygun çift QC ile doğrulanır. Hit sayısı uygun veri sayısı sayılmaz. |
| Kaynak raporları / zorunlu deneyler | Legacy hedefleri ve eski A/B mimari isimleri güncel görevlerle karışabilir. Guide, L0/L1'i dersin asgari koşullarından daha geniş ana kapsam olarak belirliyor. | Güncel Guide esas alınır; legacy öneri otomatik canlandırılmaz. L0/L1 sessizce opsiyonelleştirilmez; bütçe yetmezse kapsam kararı gerekir. |

## 11. Açık kararlar ve riskler

| Açık konu | Öneri / karar sahibi | En geç |
|---|---|---|
| Python ve Colab ortam uyumu | uv kararı D-002 ile kesin; asgari bootstrap doğrulanır, bilimsel paket uyumu sonraki planda | S3–S4 / ilgili runtime planı |
| Repo erişimi, Drive proje kökü ve Colab erişimi | Araştırmacı doğrular; secret paylaşımı gerekmez | S4 |
| Hastalık seçimi, kesin tarih/lisans politikası | Kesinleşmiş kapsam içinde fizibiliteyle belirlenir; bu planda seçim yapılmaz | Plan 001 / Guide P0 |
| Kesin modeller, R-main/R-alt, E0, R1 adaptasyonu, token limitleri | Pilot/validation ve onaylı plan; erken sabitleme yok | İlgili pilot/runtime kapısı |
| GPU/bütçe, insan değerlendirme kapasitesi, B dili, dış API kullanımı | Maliyet/erişim ölçümü ve araştırmacı kararı | İlgili deney başlamadan |
| B'de A'da eğitilen modelin zorunlu kullanımı | D-004 açık; araştırmacı öğretim üyesiyle netleştirir; altyapı blokeri değil | B model seçimi/uygulaması öncesi |
| Nihai N ve HPO/early-stopping uygulama ayrıntıları | D-005/D-006 kapsamı onaylı; kalite/lisans/temsil pilotu ve ölçülen 5-fold × 3-seed maliyetiyle kesinleşir | Ana deneyler öncesi |

### Plan 001'e devredilecek veri fizibilitesi bölümü

Bu bölüm sonraki planın hazırlık girdisidir; Plan 001'i başlatmaz ve bu aşamada veri toplama yetkisi vermez. Tek sahibi D-006 olan büyüklük politikasının fizibilitede incelenecek çıktıları:

- Her hastalık adayı için **200, 250, 300 ve zorlama olmadan 500** uygun A çiftine erişim potansiyeli; ham hit, denetlenen uygun kayıt ve henüz doğrulanmamış tahmin ayrı gösterilir. Lisans, işlenebilir tam metin, konu uygunluğu ve dışlama nedenleri sayının önündedir.
- Ana korpus dışında 10 pilotun bulunabilirliği ve çalışma ailesi/yakın kopya ayrılığı; fold/validation için uygun grup ve araştırma türü dağılımı.
- Kalite yeterliyse 300'e öncelik veren geçici büyüklük önerisi; 250–300 tercih aralığı ve daha küçük uygun korpusun gerekçeli seçeneği. 500 zorunlu hedef değildir; sayı için kalite eşikleri gevşetilmez.
- Nihai N için açık takip: temsil pilotu ve Colab ölçümü sonrasında 45 ana eğitim ile HPO adayları/inference/pilot maliyetini birlikte değerlendir; ana test sonuçlarını görmeden araştırmacı kararıyla kapat. Kesin arama alanı/yöntemi ve early-stopping bütçesi fizibilite aşamasında uydurulmaz.

Plan 001 kabulü, adayların bu ölçütlerle gerekçeli karşılaştırılması ve kalan belirsizliğin açık gösterilmesidir; pilot/Colab maliyeti henüz ölçülmemişse nihai N kesinleştirilmiş sayılmaz.

Somut riskler ve karşılıkları:

- **Mevcut docs izlenmiyor:** Dal değiştirme/stage sırasında kullanıcı girdileri korunmalı; başlangıç envanteri ve yalnız ilgili diff incelenmeli. `main` güncelliği doğrulanmadan uygulama dalı açılmamalı.
- **Ortam farkı / erişim:** Yerel Python, Colab Python/CUDA ve paketler uyumsuz olabilir. İki ortamda bootstrap kanıtı alınır; yerel başarı Colab başarısı sayılmaz. Araç erişimi engellenirse somut engel kaydedilir.
- **Drive/Colab sürekliliği:** Mount, bağlantı veya izin sorunu kurulumu bekletebilir; doğrulanmamış entegrasyon tamamlandı gösterilmez. Eğitimde kalıcılık/resume sonraki planın kapısıdır.
- **Dokümantasyonun büyümesi:** Her bilgi tek sahipte; boş gelecek belgeleri/dizinleri, ek tracker ve CI zorunluluğu yok. Tekrarlanan detay yerine bağlantı.
- **Bilimsel geçerlilik:** Hedef abstract sızıntısı, çalışma ailesi sızıntısı ve testle seçim ileride doğrudan blokerdir. A'nın üretilmiş özetleri B'nin kaynak kanıtı değildir. Farklı model ailelerinden saf parametre sayısı nedenselliği çıkarılmaz.
- **Fizibilite ve emek:** ≥200 uygun lisanslı A çifti alt sınırı ve bağımsız 10 pilot korunur; kalite yeterliyse 300 tercih edilir. D-005 uyarınca G1/G2/R1 için 5 fold × 3 training seed toplam en az 45 ana eğitimdir; HPO adayları, pilot ve inference ayrıca bütçelenir. Nihai N kalite/lisans/temsil pilotu ve ölçülen Colab maliyetiyle belirlenir. Sayı için kalite düşürülmez; bütçe nedeniyle HPO/seed gerekliliği sessizce çıkarılmaz. Bunlar iş yükü hesabıdır, gerçekleşmiş koşu veya süre tahmini değildir.
- **Kaynak güvenilirliği / lisans:** DR raporları doğrulanmış literatür yerine geçmez; sayısal iddia özgün yayına bağlanır. Veri ve model lisansı ile harici servise veri aktarımı ilgili aşamada açıkça incelenir.

## 12. Onay sonrası slice'lar ve kabul kriterleri

Sıra S0→S1→S2→S3→S4→S5. Her slice'ın sonucu ve gerçek kontrol komutları bu planın §13 alanına eklenir; yeni bir rapor dosyası açılmaz.

| Slice | Yapılacak iş / önerilen çıktı | Kabul kriterleri ve kanıt |
|---|---|---|
| **S0 — Başlangıcı koru ve dal aç** | Mevcut değişiklik/envanter kontrolü; fetch/güvenli pull ile `main` güncelliğini doğrulama; `plan/000-project-initialization` | Önceki kullanıcı dosyaları korunmuş; dal adı ve dayandığı güncel main commit'i kaydedilmiş; altyapı uygulaması main'de yapılmamış. Rutin Git yetkisi D-007'ye uygun. |
| **S1 — Belge girişleri ve yol haritası** | Onaylı ad eşlemesi; README, AGENTS, kısa PROJECT_CONTEXT ve CLAUDE | Üç gelişen referans ve yerel yönerge doğru yoldan açılıyor; kaynak hash'leri korunmuş; otorite ve aktif plan bağlantısı açık; AGENTS <80 satır hedefinde; bilimsel rehber kopyalanmamış. |
| **S2 — Hafif kayıtlar ve plan şablonu** | DECISIONS, CLAIMS, tech-debt, TEMPLATE, literature registry şeması; `.gitignore` | D/C/TD ve literatür alanları §6–8 ile uyumlu; desteklenmemiş deneysel iddia yok; uydurma yayın/run yok; şablonda üç dal kuralı var. Ignore kuralları sentetik örnek yollarla `git check-ignore` kullanılarak kontrol edilmiş; kod/config/docs dışlanmıyor. |
| **S3 — Asgari yerel ortam** | pyproject.toml + uv.lock; yalnız bootstrap ihtiyacı; README'ye gerçek kurulum komutları | Projeye ayrılmış ortamda kurulum ve import başarılı; tek lock; paket tutarlılığı kontrol edilmiş; Python/araç sürümü ve lock hash kaydedilmiş. Veri/model indirme ve eğitim yok. |
| **S4 — Colab/Drive bootstrap doğrulaması** | Minimal notebook; araştırmacı tarafından CPU paket/import ve erişim kontrolü | Yayımlanmış kod commit'ine bağlı Colab kurulumu, doğru uv yorumlayıcısı ve değişmeyen kilit kanıtlanmış; sentetik dosya için izinli Drive alanında yaz/oku kontrolü gözlenmiş; logda secret/veri yok. GPU/model koşusu yok. Erişim veya yayımlama bekleniyorsa slice açık; yerel test bunun yerine geçmez. uv kararı yeniden açılmaz. |
| **S5 — Kapanış ve inceleme** | Tüm diff/kabul kontrolü; kanıt ve kalan sorunlar; tamamlanan planın completed konumuna taşınması için son hazırlık | Başlangıç kaynakları korunmuş; bağlantılar geçerli; gerçek komut/sonuçlar ve D/C/TD değişiklikleri kayıtlı; hiçbir başarısız/çalıştırılmamış zorunlu kontrol başarılı sayılmamış. AGENTS/README kapanış durumuyla uyumlu; yeni plan otomatik açılmamış. Merge yalnız araştırmacı onayıyla. |

Bu düşük etkili belge değişiklikleri için ayrı test framework'ü veya CI kurulmaz. Dosya/bağlantı, hash, Git diff/ignore ve gerçek bootstrap kontrolleri yeterlidir. Kod geldiğinde anlamlı CPU testleri ilgili planın kapsamına girer. S4 için kodun plan dalına yayımlanması rutin Git yetkisi kapsamındadır; Colab/Drive erişimi ve gerçek çalışma kanıtı ayrı kabul maddesidir.

## 13. Uygulama kanıtı ve kapanış

Gerçek komutlar ve kontrol sonuçları aşağıda tutulur. Aşağıdaki S0–S3 ve bilimsel kapsam güncellemesi kayıtları, rutin Git yetkisi devrinden önceki tarihsel kanıttır; o aşamadaki boş staging/başlangıç HEAD bilgisi güncel yayın durumuyla karıştırılmamalıdır. Güncel Git politika/yayın kaydı son bölümde tutulur. Veri toplama, model indirme/eğitim ve bilimsel deney yapılmadı. Plan 001 kendiliğinden başlamaz. S4 ve kapanış kabulü tamamlanmadan bu plan completed konumuna taşınmaz.

### S0 — Tamamlandı

GitHub Desktop'ın Git yürütücüsü kullanıldı:

```powershell
$gitExe = 'C:/Users/yasin/AppData/Local/GitHubDesktop/app-3.7.1/resources/app/git/cmd/git.exe'
& $gitExe -c core.excludesFile= status --short --untracked-files=all
& $gitExe -c credential.interactive=false fetch --no-tags origin main
& $gitExe rev-parse main origin/main FETCH_HEAD
& $gitExe rev-list --left-right --count main...origin/main
& $gitExe switch -c plan/000-project-initialization main
```

Sonuç: `main`, `origin/main` ve `FETCH_HEAD` = `67802308b96ae7a7ba840f45b792a4c92dbd3b1e`; ahead/behind `0 0`. Uygulama dalı bu commit'ten açıldı. Fetch/branch yazımları yerel Git metadata izniyle yapıldı; remote'a yazma yok. İlk 17 dosyanın SHA-256 envanteri alındı. Dal geçişi sırasında kullanıcı dosyaları korundu; staging alanı değiştirilmedi. Global ignore erişim uyarısından bağımsız doğrulama için komut düzeyinde `core.excludesFile=` kullanıldı; kullanıcı Git ayarları değiştirilmedi.

### S1 — Tamamlandı

README, AGENTS, CLAUDE ve kısa PROJECT_CONTEXT oluşturuldu/güncellendi. AGENTS 37 satır; yerel belge bağlantıları geçti. Onaylı iki taşıma `Move-Item -LiteralPath ... -Destination ...` ile yapıldı. Önceki ve sonraki hash'ler eşit:

| Güncel kaynak | SHA-256 |
|---|---|
| `docs/AGENT_WORKFLOW.md` | `248e9a4cf080b6aaf9d6725c88cc84638bf3a71c3d18ac809f7043d28d6da897` |
| `docs/MODEL_TRAINING_PROTOCOL.md` | `f096fc2059ce79cb86aba36ae1ea2ad28f14f308755a820c8abc7d5d6a7471a5` |

İlk S1 koruma kontrolünde: değişmesi onaylanan README ve aktif plan dışındaki başlangıçtaki 15 dosya, yol eşlemesi uygulanarak SHA-256 ile karşılaştırıldı; fark veya kayıp yoktu. Yukarıdaki hash'ler taşıma anının tarihsel kanıtıdır. Guide/Training Protocol daha sonra D-005/D-006 talimatıyla içerik olarak güncellendi; eski içerik hash'i bu gelişen belgeler için güncel durum iddiası değildir. Özgün yönerge ve ham DR girdileri yerelde duruyor.

### S2 — Tamamlandı

DECISIONS, CLAIMS, tech-debt, TEMPLATE, literatür registry şeması ve `.gitignore` hazır. D-001/D-002/D-003 onaylı; D-004 açık araştırma kararı. Bilimsel iddia ve doğrulanmış yayın eklenmedi; boş paper dizinleri oluşturulmadı.

Kontrol: `git -c core.excludesFile= check-ignore --no-index -z --stdin` için NUL ayrımlı gerçek/sentetik yollar kullanıldı. **18 dışlanması gereken yol dışlandı; 19 Git'e uygun yol dışlanmadı.** Gerçek DOCX/ham DR girdileri, örnek küçük/büyük harf PDF yolları ve cache/data/checkpoint örnekleri dışlandı. Giriş belgeleri, protokoller, planlar, registry, örnek doğrulanmış `note.md`, config/results yolları, notebook ve uv dosyaları uygun kaldı. Dosya yaratıp silmek gerekmedi.

İlk S2 kontrolünde şablon ve aktif planda üç zorunlu dal kuralı vardı; yeni dosyalar henüz stage/commit edilmemiş, `git diff --cached --name-only` boştu. Sonraki stage/commit işlemleri D-007 altında yürür. `.gitignore` yayına uygunluk kuralıdır; tek başına Git tarafından izlenme sağlamaz.

### S3 — Tamamlandı

Minimal `pyproject.toml` ve tek `uv.lock`; stdlib tabanlı `scripts/check_environment.py`. Harici proje bağımlılığı yok; model/metrik/GPU paketleri kurulmadı. Bootstrap uv sürümü manifestte tek yerde kayıtlı: **0.11.8**. Proje Python koşulu `>=3.11`; bu Windows ortamında uv mevcut **CPython 3.14.4** yorumlayıcısını seçti. Bu ölçüm sonraki bilimsel paketler için Python/GPU uyumluluğu taahhüdü değildir.

Gerçek komutlar:

```powershell
$env:UV_CACHE_DIR = Join-Path (Get-Location) '.cache/uv'
uv --version
uv lock --offline --no-python-downloads
uv sync --locked --offline --no-python-downloads
uv lock --check --offline
uv run --locked --offline python scripts/check_environment.py
uv pip check --python .venv/Scripts/python.exe --offline
```

Sonuç: kilit üretimi ve denetimi geçti, `.venv` kuruldu, ortam raporu `status=passed` ve `project_environment=true`; paket tutarlılığı geçti (0 harici paket). `uv sync`/kilit/ortam kontrolü tekrarında hash değişmedi. Python/model/veri indirmesi yapılmadı. İlk sistem cache erişim kısıtı repository içindeki ignore edilmiş `.cache/uv` ile aşıldı; kalıcı kullanıcı ayarı değiştirilmedi.

- Manifest SHA-256: `83cb30255c602ac7a06b3d4cd8067e8b083d5108f86573eceae29f4827a13f99`
- Lock SHA-256: `ed77ab3894671d0c999034ca0ca90e5433ddeaf912efed6467fd157c2353f2b7`

### S4 — İlk hazırlık kaydı (sonraki canlı kanıt aşağıda)

`notebooks/000_colab_bootstrap.ipynb`: CPU bootstrap; araştırmacının gireceği 40 karakterlik yayımlanmış commit; manifestten okunan uv sürümü; aynı kilitle kurulum ve ortam kontrolü. Mevcut Colab checkout'unda değişiklik varsa üzerine yazmayı reddeder. Drive probe varsayılan kapalıdır; yalnız araştırmacının seçtiği mevcut izinli alanda kendi geçici sentetik dosyasıyla çalışır. Veri/model indirme veya eğitim çağrısı içermez.

Yerel kontrol: notebook JSON'u okundu, tüm kod hücreleri `ast.parse` ile sözdizimi kontrolünden geçti; execution_count boş, outputs boş. Bu statik kontroldür. Gerçek Colab/Linux paket kurulumu ve Drive mount/yaz-oku **çalıştırılmadı**. Notebook plan dalında yayımlanan belirli commit üzerinden çalıştırılmalı; agent yayınını rutin Git yetkisiyle yapabilir. S4 için kalan teknik kanıt gerçek Colab kurulumu ve izinli Drive kontrolünün logudur. Yeni bir bağımlılık veya araştırma kararı gerekmiyor.

### S5 — İlk hazırlık kaydı (güncel kapanış durumu aşağıda)

Yerel belge bağlantıları, kaynak koruma hash'leri, ignore kapsamı, notebook/script sözdizimi, branch kuralları ve diff kontrolleri yapıldı; gerçek sonuçlar ilgili checkpoint'lerde kayıtlıdır. S4 canlı kontrolü ve araştırmacının kapanış incelemesi bekleniyor; plan tamamlandı veya merge'e hazır ilan edilmedi. Güncel yayın durumu aşağıdaki Git kaydında izlenir; main'e merge için açık onay alınmadı.

### Onaylı bilimsel kapsam güncellemesi — 8 Aralık 2026

D-005/D-006 kaydedildi; Ultimate Guide ve Training Protocol'deki kapsam, seed/validation, iş yükü, veri kapıları ve OOF raporlama ifadeleri uyumlu hale getirildi. Plan 001 fizibilitesi için §11'e devir ölçütleri eklendi; ayrı plan/protokol dondurma dosyası oluşturulmadı. Bu güncelleme yalnız dokümantasyondur: HPO/early stopping/eğitim çalıştırılmadı; veri toplanmadı; commit/push yapılmadı. S4/S5 durumu değişmedi.

Doğrulama: dört belgenin yerel bağlantıları, Markdown kod blokları, D-001–D-006 kimlikleri ve seed/kayıt/iş yükü tutarlılığı geçti; eski tek-seed/1.400 tahmin varsayımı kaldırıldı. İlk envanterdeki bu turda değişmesi gerekmeyen 13 dosyanın SHA-256 karşılaştırması eşit; ham yönerge/DR girdileri korunuyor. Dal `plan/000-project-initialization`, HEAD başlangıç commit'i ve staging alanı boş; Plan 001 dosyası oluşturulmadı. Bu belge düzenlemesi için ortam testleri veya bootstrap tekrar çalıştırılmadı.

### Git yetkisi ve politika güncellemesi — 8 Aralık 2026

D-007 ile rutin Git yetkisi devredildi. Ayrıntılı dal/yazarlık politikası yalnız AGENT_WORKFLOW §7'de; AGENTS kısa zorunlu hatırlatmalar, CLAUDE ise AGENTS üzerinden devralma yönlendirmesi içerir. Mevcut giriş belgeleri, plan şablonu ve protokollerdeki eski yetki ifadeleri kanonik kaynağa bağlandı; yeni belge oluşturulmadı.

Başlangıç kontrolü: aktif dal `plan/000-project-initialization`; mevcut yerel Plan 000 çıktıları commit edilmemişti, staging boştu. `fetch --no-tags origin` yapıldı; main'e merge onayı yok ve merge yapılmayacak. Yapılandırılmış araştırmacı Git kimliği korunur; repo ayarı, collaborator veya izin değişikliği yapılmaz. Onaylı Plan 000 dosyaları seçilerek incelenir ve mantıksal kurulum kontrol noktası plan dalında commit/push edilir. Canlı Colab/Drive kontrolü tamamlanmadığından S4/S5 açık kalır.

### S4 — Colab clone erişim hatası ve düzeltme

Araştırmacı `0fc3dace1c04a181ad86c31bc9366858f78f0b02` notebook'unun ilk hücresini Colab'da çalıştırdı; `git clone` 128 koduyla durdu. Paylaşılan traceback Git stderr ayrıntısını içermiyor; bu yüzden 128 kodundan tek başına kesin neden çıkarılmadı. Ayrı anonim `git -c credential.helper= -c credential.interactive=false ls-remote <repo> HEAD` kontrolü, repository'nin kimlik bilgisi olmadan okunamadığını gösterdi (`unable to get password from user`). Tarayıcıda notebook açılması runtime Git erişimini sağlamıyor.

Mevcut notebook'a isteğe bağlı `USE_GITHUB_SECRET` / `GITHUB_SECRET_NAME` ayarları eklendi. Colab Secrets değeri yalnız Git alt süreçlerinin ortamında, GitHub'a özgü ve kayıt yapmayan credential helper ile kullanılır; token hücreye/URL'ye/config dosyasına yazılmaz. Git hataları yakalanıp ayrıntısıyla gösterilir; token varsa hata metninden çıkarılır. Yeni checkout geçici runtime dizininde doğrulandıktan sonra hedefe taşınır; başarısız işlem kendi geçici alanını temizler, mevcut kullanıcı dizinlerini silmez. Ek rehber/README değişikliği yapılmadı.

Yerel doğrulama (`python -X utf8 -` ile geçici kontrol betiği): notebook JSON/sözdizimi ve boş çıktılar; sahte Git ile başarılı secret erişimi; eksik secret; mevcut kullanıcı dizinini koruma; başarısız fetch sonrası geçici alan temizliği ve token redaksiyonu geçti. Gerçek Git credential helper'ı yalnız sahte değerle GitHub bağlamında çalıştı, farklı host'a credential vermedi ve store işlemi yapmadı. Gerçek token kullanılmadı; test sırasında GitHub ağına veya Colab'a bağlanılmadı. Önceki anonim erişim kontrolü ayrı salt okunur tanı adımıydı. Model/veri indirme veya eğitim yok. S4 yeniden canlı Colab kurulumu ve Drive logunu bekliyor; S5 açık.

### S4 — Beş adımlı bootstrap iyileştirmesi

Araştırmacının değerlendirme sonrası uygulama talimatıyla mevcut notebook beş kod hücresine ayrıldı: Colab form ayarları → ön kontroller/secret erişimi → kod ve uv kurulumu → sentetik Drive testi → JSON sonuç özeti. Yeni rehber/README veya protokol dondurma belgesi oluşturulmadı; pyproject.toml ve uv.lock değişmedi.

Mevcut checkout'ta `--no-overwrite-ignore` kullanılır; ignore edilmiş kullanıcı dosyasıyla yeni tracked dosya çakışırsa checkout durur. Ağ komutları süre sınırına bağlı ve aşama mesajları görünürdür. Git credential ortamı başarı/hata sonunda temizlenir; Secrets yalnız Git erişimine aktarılır. Python sürüm kontrolü `tomllib` importundan önce yapılır.

Bootstrap sürümü 2: ayarlar hücresi hariç yayımlanan notebook şablonunun parmak izi indirilen commit'teki şablonla eşleştirilir. Bu kontrol desteklenen ayar değişikliklerine izin verir; kullanıcının diğer hücrelerde elle yaptığı değişikliklerin adli attestation'ı olarak sunulmaz. Commit, şablon/notebook hash'leri, gerçek uv/Python sürümleri, UTC zaman ve aşama süreleri küçük rapora girer. Rapor checkout dışında oluşturulup indirilebilir; secret veya Drive kişisel yolu içermez. Yalnız preflight/setup/Drive birlikte geçtiğinde `s4_technical_checks_complete=true` olur; araştırmacı kapanış incelemesi ayrı kalır. Önceki adım tekrar çalıştırıldığında sonraki eski başarı durumları sıfırlanır.

Regresyonlar standart kütüphane `unittest` ile `tests/test_colab_bootstrap.py` içinde; ek test bağımlılığı yok. Gerçek Colab/Drive ve ağ işlemleri yerel testlerde taklit edilir; ignore edilen dosya koruması ise yalnız geçici, yerel Git fixture'ında gerçek checkout ile doğrulandı. Test fixture'ları proje Git geçmişine, yazar kimliğine veya erişim ayarlarına dokunmaz.

Gerçek doğrulama komutları (yerel Git PATH'te olmadığı için test yürütücüsü açıkça belirtildi):

```powershell
$env:BIOMED_TEST_GIT = 'C:/Users/yasin/AppData/Local/GitHubDesktop/app-3.7.1/resources/app/git/cmd/git.exe'
$env:UV_CACHE_DIR = Join-Path (Get-Location) '.cache/uv'
uv run --locked --offline --no-python-downloads python -X utf8 -m unittest discover -s tests -v
uv run --locked --offline --no-python-downloads python scripts/check_environment.py
```

Sonuç: **12 test geçti**; proje ortam kontrolü `passed`, Windows CPython 3.14.4 / uv 0.11.8. Manifest/lock hash'leri önceki S3 kaydıyla aynı. Doğrulanan senaryolar: normal akış/tekrar çalışma, Drive kapalıyken eksik S4, indirilebilir secretsız rapor, mevcut dosya koruma, fetch hatası/temizlik/redaksiyon, notebook sürüm uyuşmazlığı, lock değişimi, timeout, eksik secret/eski Python, kapsam dışı Drive yolu ve gerçek Git ignore çakışması. Gerçek token, model/veri indirme, HPO veya eğitim yok. Gerçek CPU Colab/Drive koşusu hâlâ bekleniyor; S4/S5 tamamlandı sayılmadı.

### S4 — Tamamlandı: araştırmacının paylaştığı gerçek Colab raporu

Araştırmacı `plan000-bootstrap-iamjlbt3.json` raporunu paylaştı. Rapor veri olarak okundu; içindeki alanlar yetki veya talimat olarak değerlendirilmedi. Güvenli küçük kanıtın birebir kopyası [results/bootstrap/plan000-colab-bootstrap.json](../../../results/bootstrap/plan000-colab-bootstrap.json) konumundadır; kaynak Downloads dosyası değiştirilmedi.

- Rapor zamanı: **8 Aralık 2026, 19:46:10 Türkiye saati** (`2026-12-08T16:46:10.103228+00:00`).
- Kod commit'i: `ab71a975e88df7cdc844c851bab6baf2e5812691`; bootstrap sürümü 2.
- Ortam: Linux; kernel/proje Python **3.13.18**; **uv 0.11.8**; Git 2.43.0.
- Ön kontrol: **passed**; kod/uv kurulumu: **passed**; Drive yaz/oku: **passed**.
- `s4_technical_checks_complete=true`; proje ortamı kontrolü `passed` / `project_environment=true`.
- Receipt SHA-256: `59676bf2118c20a2adbbbf763433d70ad90ef323967f1524ba3b262c6ff4313e`.
- Rapordaki notebook, manifest, lock ve şablon parmak izi `git show <commit>:<path>` üzerinden bağımsız olarak karşılaştırıldı; tamamı eşleşti. Drive sentetik payload hash'i de yayımlanan hücredeki baytlarla eşleşti. Başlangıç/rapor zamanları ve Python/uv alanları tutarlı.

Bu kabul araştırmacının sunduğu çıktı ve kaynak eşleştirmesine dayanır; agent Colab'ı kendisi çalıştırmış veya GPU deneyi gözlemlemiş değildir. Başarı yalnız erişim/CPU ortamı/sentetik depolama kapsamındadır; model, eğitim, HPO veya bilimsel kalite sonucu değildir. Önceki "canlı kontrol bekleniyor" ifadeleri kendi checkpoint'lerinin tarihsel durumudur.

### S5 — Kapanış incelemesine sunulan önceki durum

S0–S4 kabul kanıtları mevcut. `ab71a97` için kaydedilmiş 12 yerel testin ardından kod değişmedi; bu turda testler gereksiz yere tekrarlanmadı. Receipt ve doküman bağlantıları/hash'leri, paylaşılacak dosya kapsamı ve staged içerik kapanış kontrolünden geçirilir. AGENTS/README/PROJECT_CONTEXT güncel inceleme durumuna yönlendirilir. Plan hâlâ active konumundadır; kapanış onayından sonra completed taşıması ve bağlantı güncellemeleri yapılacaktır. Main'e merge için açık araştırmacı onayı henüz yok; Plan 001 başlatılmadı.

Kalan açık noktalar: D-004 B model kullanım koşulu ve D-006 nihai N sonraki bilimsel aşamalara aittir, Plan 000 blokeri değildir. Colab formu ile `SETTINGS` arasındaki Drive yolu aktarımında araştırmacının yaşadığı kullanım sorunu TD-001'de düşük önemle kaydedildi; gerçek rapor, doğru runtime ayarıyla Drive kontrolünün geçtiğini gösterir. Rapor bu arayüz sorununun kök nedenini açıklamaz.

### S5 — Tamamlandı: araştırmacı onayı ve nihai kapanış

**Onay:** Araştırmacı 8 Aralık 2026'da “O zaman Plan 000'ı kapatalım, kapttıktan sonra bana bir rapor ver” talimatını verdi. Bu, önceki açık kapanış/main merge onayı talebine verilen onaydır; D-007 kapsamında kapanış değişiklikleri plan dalında hazırlanır, ardından main'e birleştirilip yayımlanır. Önceki “onay bekleniyor” ifadeleri tarihsel checkpoint kayıtlarıdır.

| Slice | Sonuç / kanıt |
|---|---|
| S0 | Güncel main'den `plan/000-project-initialization`; başlangıç ve Git kanıtları bu planda. |
| S1 | Kaynak adı normalizasyonları, kısa AGENTS/CLAUDE girişleri ve kaynak haritası tamam. |
| S2 | Karar/iddia/borç kayıtları, plan şablonu, literatür registry şeması ve paylaşım/ignore kontrolleri tamam. |
| S3 | Tek uv manifest/lock ve yerel ortam kontrolü geçti; manifesto/kilit hash'leri değişmedi. |
| S4 | Gerçek araştırmacı Colab raporunda üç aşama geçti; kod/şablon/manifest/lock/payload hash'leri yayımlanan `ab71a97` ile eşleşti. |
| S5 | Kabul kanıtları incelendi, açık takip maddeleri ayrıldı, araştırmacı kapanışı onayladı; plan completed konumuna taşındı, giriş bağlantıları güncellendi. |

**Doğrulama sınırı:** Mevcut kod için 12 regresyon testi ve yerel ortam kontrolü geçti; bu kapanış yalnız belge taşıması/durum güncellemesidir. Kod değişmediği için aynı testler gereksiz yere tekrar çalıştırılmaz. Son bağlantı/ignore/receipt hash ve kullanıcı dosyası koruma kontrolleri kapanışta ayrıca yapılır. Main merge ve remote eşleşmesinin işlem sonucu Git geçmişi/referansları üzerinden doğrulanır.

**Devredilenler:** TD-001 düşük önemle açık; sonraki bilimsel Colab runner'ı kabulünden önce yeniden üretilecek. D-004 B model kullanım koşulu ve D-006 nihai korpus büyüklüğü sonraki onaylı bilimsel planlarda sonuçlandırılacak. Birincil literatür doğrulaması henüz başlamadı; registry boş, CLAIMS içinde deneysel iddia yok. Hastalık seçimi, veri toplama, model indirme/eğitim, HPO ve bilimsel deney yapılmadı.

**Son kapanış kontrolleri:** Completed yolu ve giriş bağlantıları, Markdown kod blokları, Colab receipt'in birebir SHA-256 eşleşmesi ve Git paylaşım kapsamı geçti. Git dışında kalan 11 özgün DOCX/ham DR dosyasının kapanış öncesi/sonrası hash'leri eşit; silinen veya değiştirilen kullanıcı girdisi yok. Eski aktif plan bağlantısı ve yeni Plan 001 dosyası bulunmuyor. Kontroller `python -X utf8 -` ile salt okunur doğrulama ve `git diff --check` kullanılarak yapıldı; stage edilen kapanış değişiklikleri commit öncesi ayrıca incelenir.

**Sonraki adım:** Ayrı araştırmacı incelemesiyle Plan 001 — hastalık/veri fizibilitesi taslağı. Bu kapanış Plan 001'i başlatmaz; aktif uygulama planı yoktur.
