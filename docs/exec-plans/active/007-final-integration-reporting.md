# Plan 007 — Final Integration, Scientific Reporting and Submission

**Etkin · 16 Aralık 2026, İstanbul · D-034.** Araştırmacı bu aşamanın entegrasyon ve hazırlık kapsamını doğrudan onayladı. Ders koşulları [SUBMISSION_REQUIREMENTS](../../reporting/SUBMISSION_REQUIREMENTS.md), okuma düzeni [README_FIRST](../../reporting/README_FIRST.md). Araştırmacı hazırlığı kabul etti ve D-035 ile rapor yazımını ayrıca yetkilendirdi.

## Amaç, kapsam ve yetki

İki yerel deney tarihçesini koru, sonuç ve kaynak çelişkilerini düzelt, aynı bilimsel kanıttan rapor ve sunum hazırlanabilmesini sağla. Yeni veri, eğitim, HPO, inference, performans deneyi veya yeniden seçim yok. İnsan kararları doldurulmaz. Main’e birleştirme ve teslim yok. Dal `plan/007-final-integration-reporting`, ayrı `-final` çalışma ağacı. Kaynaklardaki runs, data, yerel arşivler, inceleme ve teslim dosyaları yerinde kalır.

## Girdiler ve durum

|Plan|Son kanıt ve devir|
|---|---|
|000–002|Başlatma ve konu fizibilitesi kapalı. 002 S0–2 kabul edildi. Geniş S3/S4 ertelendi. D-014 ve P-049 açığı sürer.|
|003–004|D-006 korpusu kabul edilmiş, temiz kaynak ve gerçek pilot kapalı. 004 C-004/005 yalnız geliştirme. 005 C-006 giriş kapsamını ayrıca ele aldı.|
|005|09ebab5, 75 eğitim ve sekiz sistem OOF değerlendirmesi bitti. S6 materyali hazır. Araştırmacı hata denetimi ve resmî kapanış açık.|
|006|e5b57c7, pilotlar ve B0-v1–5 çalıştı. Son S6 adayı E, D korunmuş karşılık. E insan doğrulaması ve resmî kapanış açık. B1 ertelendi.|

Girdi belgeleri düzeltilmiş v4 (metin ve iki tablo), güncel duyuru, sözlü açıklamalar, D-001–022, C-001–008, TD-001–011, Guide §3–6, eğitim protokolü §4–9, iki dalın Pending Shared Registry Updates kayıtları. Literatürde 005 DR8 ve 006 DR9 notları, P-007/008/011/014/065 ve P-028/072–077 başta olmak üzere ilgili yayın pasajları kullanıldı. Yeni kapsamlı tarama yok. Matrisin kaynak konumları bilimsel kullanım sınırıdır.

## Uygulama ve kabul kanıtı

|Slice|Kabul ve gözlem|
|---|---|
|S0 · İzolasyon|`git worktree list --porcelain`, `git status --short --branch`, `git fetch origin`, `git rev-list --left-right --count` ile main, 005, 006 için 0/0. 005’in izlenmeyen references dizini korunur. `git worktree add -b plan/007-final-integration-reporting <final> main`, `git merge --ff-only 09ebab5`, `git merge --no-commit --no-ff e5b57c7`. Tek çatışma registry ekleme sınırı. 064–071 ve 072–080 birlikte korundu. P-014/018/020/025/026/027’nin daha ileri denetimi geri alınmadı. 90dd51c iki yerel ucun doğrudan çocuğu.|
|S1 · Bilimsel kayıt|Salt okunur Python/CSV/JSONL/ZIP karşılaştırması. 300 PMID’nin bilinen grupları her katta ayrık. 300/300 pasaj kümesi ilişkisi doğru. 4.200 benzersiz sistem/seed/PMID, T11’in beş F1 ve kelime ortalamaları, T13’ün 98 satırında fark, aralık ve K/E/L eşleşti. A yerel paketi 124/124 SHA-256, temiz veri 300 ana + 10 pilot. B’de özgün cümlelerin prompt erişimi, 61 çağrı ve 46 ilk denetim, E_sources sayımları, D ve E’de tüm ham cümle/hash/aralık/PMID bağları doğrulandı. E’den tek 4A ekini çıkarınca D ile metin aynı. Bilimsel insan onayı çıkarılmaz. [Düzeltme kaydı](../../reporting/PROJECT_EVIDENCE_MAP.md).|
|S2 · Kayıtlar|[İndeks](../../literature/registry.yaml) 81 kayıt ve ayrı not. Normalize DOI 70, not/URL’lerde tanımlı PMID 10, başlık 81. Büyük/küçük harf, noktalama ve Unicode farkları giderilerek yinelenen anahtar bulunmadı. Eksik kimlikler eşleşme sayılmadı. Yakın iki başlık P-035/036 farklı sürüm aileleri (2507.05201 ve 2604.05081). 68 arşiv yolu/hash doğrulandı. P-081 yayıncı kaydı ve s.514–515 çevrimiçi kontrol edildi. 22 ilgili matris satırı ve kısmi pasaj notları. [Sonuç indeksi](../../../results/registry.csv) 74 tarihsel satır korunarak 40 kayıt eklendi.|
|S3 · Yazım ve devir|11 ana belge. `delivery/preparation/presentation_handoff/` v1.0 Git dışında, MANIFEST.csv + 78 dosya, 78 hash eşleşti. 12 SVG ve 12 PNG, iki görev devri, seçili CSV, E değişmeden. Sunum planı 16 slayt/990 sn. Rapor bütçesi 24 sayfa. Yerel kimlik kaydı paket dışında.|
|S4 · Teknik kontrol|`uv lock --check --offline` 71 paket. A’nın tek lock’u B ile uyumlu, bert-score ek bağımlılığı, matplotlib ve Pillow çözümde. 005/006 config ve kaynak kodu değişmedi. `uv run --offline --no-sync --group pilot python -B -m unittest discover -v -s tests` mevcut pilot ortamında 223 test, 210 geçti, 13 özel girdi yokluğundan atlandı. A’da LockedArtifacts 1/1, B’de ilgili özel testler 12/12 ayrıca geçti. İlk koşuda B sahte model testi Windows saat çözünürlüğünde sıfır süre verdi. Yalnız o testin saatini sabitleyerek giderildi. Gerçek zaman ve deney ölçümü değiştirilmedi.|
|S5 · Bilimsel rapor|Kabul edilen hazırlığın ardından 16 Aralık’ta ayrıca yetkilendirildi. Yerel ve Git dışı delivery/report altında kaynak metin, düzenlenebilir Word belgesi, PDF, kanıt defteri ve öz denetim kaydı. 25 A4 sayfa, 7 tablo, 4 özgün proje şekli, 6 Word denklemi ve 25 çift yönlü atıf. 22 yayınlık matris sabit. Dikkat ve nicemleme tanımları için P-082 ve P-083, metin örtüşmesi için P-059 kullanıldı.|
|S6 · Rapor denetimi|Word PDF dışa aktarımı ve 25 sayfanın görsel denetimi. T11/T12 için 200 kat ortalaması, 40 F1 hücresi, 24 uzunluk/oran, T13 için 98 satır, raporda 15 fark ve 30 GA sınırı kontrol edildi. 20 örnek yalnız ajan ön incelemesi. E için 27 ham cümle, 624 sözcük ve 22 farklı PMID doğrulandı. H1, H2 ve nihai insan kabulü açık. Kanıt ve sürüm özetleri yerel kayıtlarda. Yeni koşu, birleşik arşiv, yükleme veya main birleştirmesi yapılmadı.|
|S7 · Akademik revizyon|Araştırmacı talebiyle ilk taslak korundu. Yerel kaynak `REPORT_SOURCE_ACADEMIC.md`, üretim komutu rapor dizininde `python build_academic_report.py`. Akademik DOCX ve PDF için SHA-256 başlangıçları sırasıyla `bd9d2f22b414` ve `516baa8ea05b`. H1 ve H2 geldiğinde bu kaynak ve üretici kullanılır.|
|S7 · Öz denetim|İlk okuma ve kanıt denetimi aynı ajan tarafından yapıldı. R1 (major) sayfa temelli anlatım ve çift başlıklar dokuz bölüme dönüştürüldü. R2 (minor) Şekil 3’te dekoratif başlık görünümden çıkarıldı, eklerdeki tek paragraf taşması kaynak kayıtlarıyla birlikte düzenlendi. 25 sayfa Word ve PDF, tüm sayfaların görsel kontrolü, 7 tablo, 4 özgün şekil, 6 denklem, 40 F1 hücresi, 15 eşli fark ve aralıkları, 25 kaynak ve iki biçimde 66 benzersiz bağlantı doğrulandı. E metni 27/27 ham cümleyle eşleşti. Tablo 6 ajan ön incelemesidir. İnsan doğrulaması ve kabul açık.|

### Kayıt kuralları ve kalıcı kimlikler

Eski etiketler özgün planlarında kaldı. D-023–033, C-009–023 ve TD-012–022 ilgili kanonik kayıtlardır. Aynı geçici kimliğin “bekliyor” ve sonraki gözlemi tek kayıtla temsil edilir. P006-C10 bunun örneğidir. Her birinin karşılığı aşağıdadır.

|Geçici|Kanonik|Konu|
|---|---|---|
|P005-C01|C-009|Doğru sıkıştırma paydası|
|P005-C02|C-010|İnsan hata değerlendirmesi|
|P005-D01|D-023|Başarısız özet kabul ölçütü|
|P005-R01|plan005-main-20261214 / s6_posthoc, s6_reporting, s6_review, s6_package|Görev A devir kayıtları|
|P005-TD01|TD-012|Kilitli girdi paydası|
|P005-TD02|TD-013|Sayı eşleştirme|
|P005-TD03|TD-014|Kaynakta olası sayı hatası|
|P006-C01|C-011|Sıra, bileşim ve atıf|
|P006-C02|C-012|Alan ve eksik bırakma riski|
|P006-C03|C-013|V1 çıkarım pilotu|
|P006-C04|C-014|V2 çıkarım pilotu|
|P006-C05|C-015|V3 çıkarım pilotu|
|P006-C06|C-016|S4 geçici temalar|
|P006-C07|C-017|B0-v1 ham destek|
|P006-C08|C-018|B0-v1 atıf katkısı|
|P006-C09|C-019|B0-v2 ve v3|
|P006-C10|C-020|B0-v4 T0/T1|
|P006-C11|C-021|B0-v4 T2|
|P006-C12|C-022|B0-v5 atomik denetim|
|P006-C13|C-023|D ve E devir adayları|
|P006-D01|D-024|Ayrı üreticiye ilişkin sözlü dayanak|
|P006-D02|D-025|Sentez ve eşli deney adları|
|P006-D03|D-026|İlk B0 tasarımı ve bütçe|
|P006-D04|D-027|Çıkarım pilotu yedeği|
|P006-D05|D-028|Tam abstract ve tematik sentez|
|P006-D06|D-029|B0-v2 ve v3|
|P006-D07|D-030|Özgün kaynağa dönüş|
|P006-D08|D-031|Tam cümle bütünlüğü|
|P006-D09|D-032|B0-v5 atomik üretim|
|P006-D10|D-033|D ve post-hoc E|
|P006-L01|P-081|Pratapa ve Mitamura|
|P006-TD01|TD-015|Tam metin erişimi|
|P006-TD02|TD-016|Ortak kayıt entegrasyonu|
|P006-TD03|TD-017|Çıkarım geçerliliği|
|P006-TD04|TD-018|Paket ve kaynak riski|
|P006-TD05|TD-019|B0 biçim geçişi|
|P006-TD06|TD-020|Eski editoryal revizyon|
|P006-TD07|TD-021|Compare ve v4 denetimi|
|P006-TD08|TD-022|T2’den nihai seçime|

P005-R01’in kalıcı anahtarı run_id + stage + system_id + metric birleşimidir. P006-C09 iki ayrı alt deney kimliği ile kaydedildi, paylaşılan `plan006-compare` arşivine işaret eder. T2 kimliği 006 planındaki son ekle ayrılır, ZIP state içinde kök v4 kimliği vardır. D/E kayıtları yeni koşu sayılmaz. `n` ölçüm paydasıdır. Metin kelime ve ekleme satırlarında cümle sayısı, tekil PMID satırında korpus büyüklüğüdür. 005 S6 kod alanı paket kaynak sürümü, B’de ZIP state commit’i veya D/E değerlendirme sürümü. Bilinmeyen execution_base_commit ve dirty_at_execution boş kalır. SHA-256 orijinal çalışma ağacının byte dizisine aittir. Windows checkout CRLF farkında önce kaynak hash’ini, sonra normalize metin eşliğini kontrol et. Tarihsel deneylerin kilidi güncel bağımlılık çözümüne göre geriye dönük değiştirilmez.

## Üç referansın kural aktarımı

Orijinal yerel `references/report-examples/` girdileri tamamen okundu ve değiştirilmedi. Hedef dışı deneyler, özel adlar ve sonuçlar aktarılmadı.

|Referans ve SHA-256 başlangıcı|Aynen korunan|NLP’ye uyarlanan|Önceki hedefte kalan|Güncel talimatla değişen|
|---|---|---|---|---|
|AGENT_REPORT_RULES v2.4 · b4c0f42b1253|§1–5, 7–10, 12 doğruluk, anlatı, on kalite boyutu, dil, iki kanıt katmanı, özgün pasaj karşılaştırması, insan sorumluluğu, görsel ve bölüm denetimi|§6 değerlendirme birimi PMID/aile, donmuş farklar ve seçilmiş metin. §8 matris A/B/C, §9 metrik ve bütçe|Eski yayın biçimi, sonuç kotası, bilimsel kollar ve hedefe özel caption istisnası|§11 rol ve çalışma yolları, rutin dal commit/push yetkisi, AI katkısını açık beyan|
|PAPER_NARRATIVE_FRAMING v2.2 · b5f89e32352c|§1–10 tek soru, kontrol mantığı, geliştirme/ana analiz ayrımı, statü, katkı, görsel işlevi, terim ve açık kararlar|İki paralel kaynak kullanımı, ölçüt/kanıt ayrımı, maruziyet sınırı ve B müdahalesi|Eski başlık, deney değerleri, kontroller, düzeltilmiş aralık ve onaylı şekil seti|Başlık öneri. Anlatı tek merkez, sayısal sınırlar truth’ta. Ayrı 24 sayfa ve 16 slayt planları|
|PAPER_WORKFLOW v2.3 · cfb4cf64951c|§2–6 ilk sürüm ve izlenim, iki aşama, gerekçeli bulgu, kapsam sınırı, hedefli değişiklik, tekrar kontrol ve insan kabulü|Rapor bölümü ve slayt grubu için tek kayıt, dört önem düzeyi, özgün kaynak ve değişiklik denetimi|Eski çıktı klasörleri, yazar sırası, hedefe özel Word düzeni ve yayın kapanışları|§1 Codex rapor, Claude sunum, ChatGPT danışma, araştırmacı karar/teslim. Her bölümde onay veya ayrı agent yok. Öz denetim bağımsız sayılmaz.|

## Açık işler ve kapanış

H1 ve H2 araştırmacıda. D-004’te sözlü dayanak ile resmî kapanış, D-011’de seçim ile öğretim üyesi onayı ayrıdır. Kayıt bulunmayan onay oluşturulmadı. Raporun belge üretimi ve öz denetimi tamamlandı. Sonraki insan kararlarıyla hedefli güncelleme, teslim bütünü ve yükleme ayrı adımlardır. Sunumun durumuna ilişkin doğrulama yapılmadı. Bu kayıt insan kabulü veya plan kapanışı anlamına gelmez.

## S8 · B0-v6 karşılaştırmalı tematik paragraflar — 17 Aralık 2026

Araştırmacının yeni onayı bu keşifsel deneyle sınırlıdır. Önceki sonuçlardan sonra tasarlandı (post-hoc). Bilimsel açıdan ilişkili küçük gruplarda paragraf üretimi kaynak desteğini koruyarak çalışmalar arası bütünleştirmeyi geliştirebilir mi? B0-v5’te tek başına değerlendirilen ilişkilerde altı bağımlı açılış ve iki çekilme vardı. Teknik kabul 0/8 olarak kalır. E’de bağlam içinde seçilen tek ilişki bu sayıyı değiştirmez. T2 tam destek 77/115, v5 ilk bilimsel destek 56/77. Kapsam 300 işlenmiş ve sunulmuş, 105 geçerli seçim, 195 eksik, ilk bölüm üretimi 50, T2 44, v5 40, E 22 yayın. Yeniden tarama yok.

**Koşu öncesi sabitleme.** Kaynak planı v5 girdi SHA-256 6fabefc962b135cb1a2cc0243eed2b87997b469338167dae3701500291c2ba09, ham kayıt b62776b903750f46. A kolu aynı sırada aynı başlık, tam özgün özet, odak adresleri ve sorularla 1B, 1C, 2B, 3A, 3B, 4A, 4C, 5A. Talamus ve SIRI ikinci kez sorulmaz. B kolunda E’deki dar kapanış ve tekil bulgular nedeniyle DBS (166/181/219), BIO (142/073), GBA (136/011), GAP (166/300), END (254/300/259) seçildi. Numaralar özgün P kartlarıdır. Farklı sonlanım, örnek, analiz sistemi ve doğrulama ihtiyaçlarını ayrı tut. END için doğrulanmış yıllık sayımlar ayrıca sunulur. 26 benzersiz kaynak. E, önceki üretimler ve hazır cevaplar isteme girmez.

Qwen revizyonu, çevrimdışı NF4, L4, tohum 6006, açgözlü üretim ve 1,05 tekrar cezası v5 ile ortak. 61 üretimde 2066 token, en çok 72 gözlendi. 2–4 cümle ve kaynak etiketleri için 256 yeni token, giriş en fazla 10240, kesme yok. Önce 13 ilk yanıt, sadece biçim/EOS hatasında kategoriyle bir tekrar, çekilmeye tekrar yok. Süre veya bütçe kesilirse eksikleri ayrı kaydet. Önceki ledger 7,8422064131 CU, ek üst sınır 2 CU, oturum 1800 saniye, 2,73 CU/saat varsayımı. Girdi ve model karması, çağrı kimliği, istem, ham metin, başlangıç/bitiş ve süre saklanır. Sonuç henüz yok.

**Ortak bilimsel ölçüm.** A için v5 RELATION-first ve v6 ilk paragrafları sekiz eşte ayrı oku. Önce eski çıktıyı kendi başına değerlendir. Eski iki FINDING öncülüyle bağlamsal okuma yalnız ayrı duyarlılık analizidir. Eski kaynak adresleri sunulmuş kanıtı gösterir, üretilmiş atıf sayılmaz. Aynı iki kaynakta doğru öncüller, her iki kaynağın gerekli katkısı, açık ilişki ve uyumlu kapsam geçerli ilişki için birlikte aranır. Ortak yön, tamamlayıcılık, farklı sonuç, yöntem farkı, görünür veya olası gerçek uyuşmazlık, yetersizlik ve karşılaştırılamazlık ayrı kodlanır. Salt yan yana aktarım, iki etiket veya anlamlılık farkı yetmez. Zamirleri açık öncüllere geri bağla. SIRI/SII, grup içi/gruplar arası, OR ölçeği, anizotropi/hacim ve klinik/preklinik ayrımları özellikle denetlenir.

- A ilk ve tekrar sonrası teknik seçim (ilk geçerliyse ilk, aksi durumda tek tekrar) ayrı, B ayrı raporlanır. Biçimce geçerli içerik, ABSTAIN ve geçersiz yanıt sayıları / gerçekleştirilen çağrı. Eksik / planlanan. Geçerli ilişki / 8, iki öncülü birlikte desteklenen ilişki / ileri sürülen ilişkiler. Çekilme karşılaştırma başarısı değildir. 8 eş için iki yönlü geçiş sayılarını göster. İstem, birim, etiket, bütçe ve doğrulama değiştiği için nedensel üstünlük çıkarma.
- Teknik retler dahil okunabilen her iddiayı atomik önermelere ayır. Tam, kısmi, desteksiz ve çelişen sayıları / tüm bilimsel önermeler. Korpus iddiaları ayrı. Doğru bağlantı / verilen kaynak bağlantıları, tam atıflı / atıf gerektiren önermeler. Bağlamı doğru / bağlama bağlı önermeler, değer-birim-payda-zamanı doğru / sayısal iddialar, temelsiz genelleme / bilimsel önermeler. Önceden belirlenen beş null fırsatından korunan / 5 nihai metinde, görevlerde yalnız sunulan fırsatlar paydası. Sıfır payda veya ölçülemeyen özellik N/A.
- Kaynak kapsamı benzersiz doğru atıflar / sunulan benzersiz kaynaklar ve /300, temsil edilen birincil temalar /8. Sözcükler etiketsiz boşluk ayrımıyla, tekrarlanan üçlüler / tüm üçlüler, EOS yok ve tavana erişim ayrı / çağrı. Tüm ham yanıt ve retlerde de say. Üretim saniyesi toplamı ve çağrı başına ortalama, oturum süresi × tarife /3600 tahmini CU. Ajan ön incelemesi ile araştırmacı kararlarını ayrı tut, ikincisini doldurma.

**F kararı sonuçlardan sonra.** D ve E korunur. Tüm bilimsel cümleler ham Qwen alt dizgisi olmalı. Etiket eşlemesini ve sıra/seçim etkisini kaydet. 500–1000 sözcük, tercihen 650–850, beş bilimsel bölüm, mümkünse sekiz tema, dört güvenilir ilişki, null bulgular, eğilim, boşluk ve çok kaynaklı sonuç hedeflenir. Sayı, yön, grup veya nedensellik hatası açıkken kabul yok. E (624 sözcük, 27/27, 22 PMID, 8 tema, 4/5 null) ile bütünlük ve destek yönünden karşılaştır. Kazanç yetersizse E korunur. Bu turda F veya teslim değişikliği yok.
