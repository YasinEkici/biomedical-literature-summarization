# Decisions

Önemli kararlar tek yerde tutulur. Alanlar: ID, tarih, durum, bağlam/seçenekler, karar, gerekçe, etkiler, ilgili plan/run ve onaylayan. Yeni kararla eski kayıt silinmez; superseded durumu ve yeni ID kullanılır. Rutin ayarlar config'e aittir.

## D-001 — Bilimsel kapsam

- **Tarih / durum:** 8 Aralık 2026 / Onaylı.
- **Bağlam:** Araştırmacı projenin kapsamını kesinleştirdi.
- **Karar:** Tek hastalık, en az 200 geçerli kayıt. A için en az 200 lisansa uygun, işlenebilir PMC gövdesi–yazar abstract'ı çifti; B için aynı hastalıkta en az 200 geçerli özgün PubMed abstract'ı. Uygunluk ve tekrar kontrolleri sonrası sayı kullanılır.
- **Gerekçe / etki:** Bütün yeni plan ve belgeler bu kapsamı esas alır; ek kapsam teyidi beklenmez. Hastalık seçimi sonraki fizibilite planındadır.
- **İlgili:** Plan 000 §1; bilimsel veri/run henüz yok.
- **Onaylayan:** Araştırmacı, bu oturumdaki açık talimat.
- **Netleştirme:** 200 kayıt zorunlu alt sınırdır; nihai korpus hedefi ve seçim kapısı D-006'dadır.
- **Güncel durum / 9 Aralık 2026:** Plan 001 tamamlandı; araştırmacının Parkinson seçimi ve konu onayı takibi D-011'dedir. Yukarıdaki başlangıç bağlamı tarihsel kayıttır.

## D-002 — Tek bağımlılık yönetimi: uv

- **Tarih / durum:** 8 Aralık 2026 / Onaylı.
- **Bağlam / seçenekler:** Plan 000'da uv ve alternatif kilitleme yaklaşımları değerlendirildi; araştırmacı uv'yi kesinleştirdi.
- **Karar:** Yerel geliştirme ve Colab, `pyproject.toml` + tek `uv.lock` kullanır. Ayrı, elle yönetilen `requirements.txt` veya ikinci lock yoktur. Bootstrap uv sürümü manifestte kayıtlıdır.
- **Gerekçe / etki:** İki ortam aynı bağımlılık çözümünü kullanır. Colab'a özgü hazırlık adımları olabilir; ortam uyumsuzluğu başka yöneticiyi sessizce devreye sokma gerekçesi değildir. Python/ileride GPU paketlerinin uygunluğu gerçek kontrollerle doğrulanır.
- **İlgili:** Plan 000 S3–S4; `pyproject.toml`, `uv.lock`.
- **Onaylayan:** Araştırmacı, Plan 000 onayı madde 5.

## D-003 — Git kapsamı ve giriş dosyaları

- **Tarih / durum:** 8 Aralık 2026 / Onaylı.
- **Bağlam / seçenekler:** Yerel referans girdileriyle gelişen proje dokümantasyonunun saklanma düzeni.
- **Karar:** AGENTS/CLAUDE, karar/iddia/borç kayıtları, execution plan'lar, protokoller, bilimsel rehber ve doğrulanmış literatür notları Git'e uygundur. Orijinal ders yönergesi DOCX'i, ham DR raporları ve indirilen makale PDF'leri ignore edilir; yerel dosyalar silinmez.
- **Karar:** Workflow → `docs/AGENT_WORKFLOW.md`; Training Protocol → `docs/MODEL_TRAINING_PROTOCOL.md`. İçerik korunur. CLAUDE yalnız AGENTS'a yönlendirir.
- **Gerekçe / etki:** Repo gelişen çalışma bilgisini taşır; yerel ham kaynakları yayımlamaz. Yeni checkout'ta yerel girdiler bulunmayabilir; kaynak haritası bunu açıklar. Plan başına güncel main'den dal ve araştırmacı onaylı merge politikası korunur; commit/push araştırmacıdadır.
- **İlgili:** Plan 000 S1–S2; `.gitignore`.
- **Onaylayan:** Araştırmacı, Plan 000 onayı maddeler 1–4.
- **Kısmen superseded:** İlk commit/push yetkisi sınırlaması D-007 ile değişti; dosya paylaşım ve koruma kararları geçerlidir.

## D-004 — Görev B'de Görev A modelinin kullanım koşulu

**16 Aralık güncellemesi.** Sözlü açıklama ve uygulanmış model ayrımı D-024’te. Aşağıdaki netleştirme bekleyen kayıt başlangıç durumudur. Açık kapanış takibi korunur.

- **Tarih / durum:** 8 Aralık 2026 / Açık araştırma kararı; altyapı için bloker değil.
- **Bağlam:** Görev B'de A'da eğitilen modelin kullanılması gerekip gerekmediği öğretim üyesiyle netleşmedi.
- **Seçenekler:** A'da eğitilen modelin B üreticisi olması; ayrı bir üreticinin kullanılabilmesi. Henüz seçim yapılmadı.
- **Karar bekleyen konu:** Araştırmacı öğretim üyesinden kullanım koşulunu netleştirecek; B model seçimi ve uygulamasından önce kayıt güncellenecek.
- **Gerekçe / etki:** Mevcut altyapı ilerler. B'nin bilimsel kanıtı her iki durumda da özgün abstract'lardır; A'nın üretilmiş özetleri kaynak kanıt yerine geçmez. A modelinin B'de kullanılması ile A özetlerinin B girdisi olması farklı kararlardır. Mevcut rehberlerdeki ayrı üretici önerileri bu gerekliliği kapatmış sayılmaz.
- **İlgili:** Plan 000 §11; ileride Görev B planı.
- **Karar sahibi:** Araştırmacı / öğretim üyesi.

## D-005 — Ana deneyde validation optimizasyonu, early stopping ve üç training seed

- **Tarih / durum:** 8 Aralık 2026 / Onaylı.
- **Bağlam / seçenekler:** Öğretim üyesinin validation tabanlı hyperparameter optimization, early stopping ve randomness kontrolüne verdiği önem doğrultusunda bunlar ana deney kapsamına alındı; opsiyonel genişletme değildir.
- **Karar:** Başlangıç tasarımı 5 dış grup fold'u × 3 training seed: **23, 42, 7**. G1/G2/R1'in her biri aynı fold'larda bu üç seed ile orijinal checkpoint'ten eğitilir. Validation tabanlı hiperparametre optimizasyonu ve early stopping zorunludur. Optuna veya ayrı bir HPO aracı zorunlu değildir.
- **Açık uygulama ayrıntıları:** Kesin arama alanları, optimizasyon yöntemi, deneme/eğitim bütçesi, early-stopping metriği/patience/değerlendirme sıklığı ve seed'ler arasında seçim ayarlarının paylaşımı pilot ve ölçülen Colab maliyeti sonrasında, ana deneylerden önce belirlenir. Bunların henüz seçilmemiş olması ana kapsamı opsiyonel yapmaz.
- **Gerekçe / etki:** Split seed ile training seed ayrılır; dış ve iç split'ler training seed boyunca sabit kalır. Fit yalnız ilgili train'de; HPO, early stopping, checkpoint ve decoding seçimi yalnız ilgili validation'da yapılır. Bütün fold/seed seçimleri tamamlanmadan test skorları incelenmez. En iyi test seed'i seçilmez; seed etkisi fold etkisinden ayrı raporlanır. Kontrol edilemeyen nondeterminism kaydedilir.
- **İş yükü:** G1/G2/R1 için 3 sistem × 5 fold × 3 seed = **45 ana eğitim koşusu**; HPO aday eğitimleri, pilotlar, baseline/inference ve tekrar başlatmalar ayrıca bütçelenir. Adaptasyonsuz sistemler için sahte training-seed tekrarları sayılmaz.
- **İlgili:** Ultimate Guide §4.3; Training Protocol §2–6/9/11; Plan 000. Bu karar Plan 000'da HPO veya eğitim yürütme izni vermez.
- **Onaylayan:** Araştırmacı, bu oturumdaki açık talimat.

## D-006 — Korpus alt sınırı, tercih edilen hedef ve fizibilite kapısı

- **Güncel karar / durum:** 11 Aralık 2026 / Araştırmacının Plan 003 S6 kabulüyle **kapalı: 300 ana makale, ana korpustan bağımsız 10 pilot ve 7 kabul edilmiş rezerv**. PMID/PMCID/DOI ayrımı, kaynak hash'leri, provenance ve bilinen güçlü aile izolasyonu kapanışta doğrulandı; rezervler ana N'ye dahil değildir.
- **Etki / sınır:** Kaynak korpus hazırdır; model girdisi, tokenizer, temsil ve Colab eğitim maliyeti henüz doğrulanmadı. Bu maliyet belirsizliği araştırmacının kesinleştirdiği korpus büyüklüğünü açık karar olarak bırakmaz. Gelecekte bir değişiklik ancak gerekçeli yeni araştırmacı kararıyla yapılır. D-004 ve D-011 konu onayı açık kalır; model/eğitim/CV veya yeni edinim yetkisi verilmez.
- **Kanıt / onay:** [Tamamlanan Plan 003](exec-plans/completed/003-parkinson-corpus-construction-data-quality.md), `results/feasibility/plan003_acquisition.json#corpus_release`; araştırmacının açık kapanış ve main merge/push talimatı. Aşağıdaki fizibilite/öneri satırları 8–9 Aralık başlangıç çerçevesinin tarihsel kaydıdır.
- **İlk çerçeve / tarih:** 8 Aralık 2026 / Onaylı; o aşamada nihai veri seti büyüklüğü açıktı.
- **Bağlam / seçenekler:** D-001'deki 200 uygun makale zorunlu alt sınırdır. Hastalık fizibilitesinde **200, 250, 300 ve zorlama olmadan 500** uygun A çiftine ulaşma potansiyeli incelenecek; ham PubMed hit sayısı yeterli kabul edilmeyecek.
- **Karar:** Tercih edilen hedef **250–300**; yeterli kalitede veri varsa araştırmacının tercihi **300**. 300 veya 500 zorunlu kota değildir. Sayıyı artırmak için düşük kaliteli, konu dışı veya lisans/işlenebilirlik koşullarını karşılamayan makale dahil edilmez. B için en az 200 geçerli özgün abstract koşulu korunur.
- **Seçim kapısı:** Plan 001 hastalık adaylarının uygunluk/lisans/erişim potansiyelini karşılaştırır; büyüklük önerisi geçicidir. Nihai N, veri kalitesi ve QC, lisans uygunluğu, temsil pilotu ve 5-fold × 3-seed düzeninin ölçülen Colab eğitim maliyeti birlikte değerlendirilerek ana deneylerden önce araştırmacı tarafından belirlenir; test skorlarıyla seçilmez.
- **Pilot:** Ana korpustan PMID, yakın kopya ve çalışma ailesi düzeyinde bağımsız **10 pilot makale** hedefi korunur; bu 10 kayıt ana N'ye eklenerek alt sınır sağlanmış sayılmaz.
- **Gerekçe / etki:** Daha büyük uygun korpusun eğitim/validation kapasitesiyle maliyet dengesi fizibilitede incelenir; daha yüksek sayının otomatik kalite veya performans artışı sağladığı iddia edilmez. Yalnız 200–249 uygun kayıt mümkünse gerekçeli seçenek olarak raporlanır; kalite ölçütleri gevşetilmez.
- **İlgili:** D-001 ve D-005; sonraki Plan 001 / Guide P0–P3. Plan 001 henüz başlatılmadı; Plan 000'da veri toplama yapılmaz.
- **Karar sahibi / onaylayan:** Nihai N için araştırmacı; çerçeve bu oturumdaki açık talimatla onaylı.
- **Güncel durum / 9 Aralık 2026:** Plan 001 kapandı; nihai N açık kalır. Minimum 200, tercih 250–300, koşullu 400–500 ve ana korpustan bağımsız 10 pilot korunur. Sıradaki Plan 002 yöntemsel literatür doğrulamasıdır; korpus/parser devir koşulları tamamlanan Plan 001 S4'tedir. Önceki "Plan 001 henüz başlatılmadı" ifadesi kararın başlangıç tarihine aittir.

## D-007 — Rutin Git yetkisi, dal yönetimi ve yazarlık

- **Tarih / durum:** 8 Aralık 2026 / Onaylı; önceki araştırmacıya bırakılan rutin commit/push politikasının yerine geçer.
- **Bağlam / seçenekler:** Araştırmacı rutin Git operasyonlarını agent'a devretti; GitHub Desktop takip, inceleme ve manuel müdahale arayüzü olarak kalıyor.
- **Karar:** Ayrıntılı kuralların tek sahibi [AGENT_WORKFLOW §7](AGENT_WORKFLOW.md#git-and-branch-policy) ve aynı dosyadaki Git authorship and collaborator policy bölümüdür. AGENTS kısa zorunlu hatırlatmaları taşır; CLAUDE bunları AGENTS üzerinden devralır. Rutin plan dalı işlemleri için ayrı onay gerekmez; main'e merge açık araştırmacı onayına bağlıdır.
- **Gerekçe / etki:** Kontrol noktaları incelenmiş seçili dosyalarla, mevcut araştırmacı kimliği korunarak yayımlanabilir. Önceki commit/push için ek onay veya araştırmacının bizzat yayımlaması koşulları geçersizdir; paylaşım, veri koruma ve merge onayı sınırları korunur. Tam politika başka dosyalarda çoğaltılmaz; repository belgeleri kalıcı ve yetkili kaynaktır.
- **İlgili:** Plan 000; AGENTS.md; CLAUDE.md; önceki D-003'ün yalnız Git yetkisi kısmı.
- **Onaylayan:** Araştırmacı, bu oturumdaki açık uygulama talimatı. Bu onay main'e merge onayı değildir.

## D-008 — Plan 001 tarih aralığı ve lisans katmanları

- **Tarih / durum:** 8 Aralık 2026 / Onaylı.
- **Bağlam / seçenekler:** Sabit ders tarihi veya güncel bitiş; yalnız çekirdek lisanslar veya çekirdek ve ayrı koşullu katman karşılaştırıldı.
- **Karar:** Plan 001 adayları için ortak PubMed yayın tarihi aralığı **2023-01-01–2026-11-08**, iki uç dahil. **CC0 ve CC BY çekirdek katman**, diğer lisanslar ayrı koşullu katmandır. CC BY-NC/SA/ND gibi farklı aileler CC BY diye eşleştirilmez; belirsiz veya eksik lisans uygun kabul edilmez.
- **Uygulama:** OA üyeliği, lisans ailesi/URI'si, makaleye özgü lisans ve istisnalar, XML erişimi ayrı kontrol edilir. Koşullu kayıtlar ek inceleme ve açık araştırmacı onayı olmadan uygun korpus sayısına eklenmez. Çekirdek sınıflandırması da tek başına bütün uygunluk kontrollerinin geçtiği anlamına gelmez. Tarih başka PMC tarih alanıyla sessizce değiştirilmez.
- **Gerekçe / etki:** Ortak zaman penceresi karşılaştırılabilirliği korur; erişim ile yeniden kullanım uygunluğunu ayırır. Config yürürlükteki sorgu ayarlarını, sorgu çıktıları gerçekleşen ayarların tarihsel kaydını taşır. Nihai N D-006 kapsamında açık kalır.
- **İlgili:** [Plan 001 S0–S3](exec-plans/completed/001-disease-selection-feasibility.md); D-001/D-003/D-006.
- **Onaylayan:** Araştırmacının tarih/lisans seçeneklerine verdiği yanıtlar ve eklemelerle Plan 001 uygulama onayı.

## D-009 — Değerlendirme önceliği ve insan incelemesinin kapsamı

- **Tarih / durum:** 8 Aralık 2026 / Onaylı; önceki kapsamlı kör değerlendirmeyi zorunlu gösteren önerilerin yerine geçer.
- **Bağlam / seçenekler:** Ders teslimi için uygulanabilir değerlendirme ile kapsamlı, çok değerlendiricili kör çalışma ayrıldı.
- **Karar:** Öncelik otomatik değerlendirme metrikleri, kontrollü model karşılaştırmaları, factuality analizi ve seçilmiş başarısız örneklerin incelenmesidir. Hastalık seçiminde biyomedikal alan bilgisi ve insan değerlendirmesinin uygulanabilirliği **ikincil kriterdir**; adaylar ağırlıklı olarak bu nedenle elenmez.
- **Korunan zorunluluk:** Ders yönergesinin manuel uygunluk/kalite incelemeleri, bilimsel kanıt ve PMID desteği kontrolleri, **en az 20 gerçek hatalı/başarısız özetin hata analizi** korunur. Hedefli başarısız örneklerden genel hata prevalansı çıkarılmaz. Otomatik metrik başarısı tek başına olgusallık kanıtı değildir.
- **Koşullu seçenek:** Kapsamlı, çok değerlendiricili ve kör insan değerlendirmesi mevcut aşamanın zorunlu hedefi değildir; ihtiyaç veya akademik yayına dönüşüm halinde kapsam/bütçe kararıyla ele alınabilir. Gerçekleşmeyen değerlendirici erişimi veya inceleme süresi ölçülmüş gibi sunulmaz.
- **Gerekçe / etki:** Ders gerekliliklerini korurken insan değerlendirmesi organizasyonunun hastalık seçimini yönlendirmesini ve gereksiz kapsam genişlemesini önler. D-005'in kontrollü deney ve randomness gereklilikleri değişmez.
- **İlgili:** [Plan 001](exec-plans/completed/001-disease-selection-feasibility.md); Ultimate Guide §5/9; Model Training Protocol §9/11.
- **Onaylayan:** Araştırmacının Plan 001 ek kapsam düzeltmesi ve açık uygulama onayı.

## D-010 — NCBI erişim güvenliği ve özel iletişim bilgisi

- **Tarih / durum:** 8 Aralık 2026 / Onaylı.
- **Bağlam:** Araştırmacı NCBI iletişim adresini özel kullanım için sağladı; erişim, rate limit ve gizlilik kontrollerinin kalıcı/kodla uygulanmasını istedi.
- **Karar:** Kanonik toplama erişim politikası Ultimate Guide §3.1'dir; ortak süreçler arası bütçe, sınırlı retry/cache/smoke, erişim uyarısında durma ve proxy/IP değişimi yasağı burada tanımlıdır. İletişim adresi karar kaydına veya diğer paylaşılan artifact'lere eklenmez.
- **Gerekçe / etki:** S2 yetkili kapsamda devam eder; gerçek API başarısı ayrı kanıtlanır. Yerel hız koordinasyonu dış uygulama/paylaşımlı IP trafiğini kontrol etmez; kusursuz erişim garantisi verilmez. Durdurulan erişim sessizce tekrar başlatılmaz.
- **İlgili:** Plan 001 S2; `src/ncbi_policy.py`, `src/feasibility.py`; D-003/D-007.
- **Onaylayan:** Araştırmacının özel iletişim adresi ve kalıcı API kuralları talimatı.

## D-011 — Parkinson hastalığının seçimi ve konu onayı takibi

- **Tarih / durum:** 9 Aralık 2026 / Parkinson seçimi kapalı ve onaylı; ders sorumlusu konu onayı ayrı açık takip maddesi.
- **Bağlam / seçenekler:** Plan 001 S1'de farklı alanlardan sekiz aday, S2'de ortak yöntemle metadata fizibilitesi, S3'te Parkinson/T2D/endometriozis için kilitli onar makale ve S4'te nitel karar matrisi incelendi. Araştırmacı S4'ü kabul edip araştırma konusunu açıkça seçti.
- **Karar:** Görev A ve Görev B için ortak hastalık **Parkinson hastalığıdır**. Tip 2 diyabet gerekçeli alternatif olarak korunur; otomatik konu değişimi veya ikinci hastalık korpusu yetkisi verilmez. Yeniden değerlendirme gerekirse araştırmacı kararı kaydedilir.
- **Gerekçe / kanıt:** Parkinson örneklerindeki mekanizma, genetik/görüntüleme ve rehabilitasyon temaları B sentezine; uzun gövdeler ve bölüm çeşitliliği A temsil karşılaştırmasına; P-001/P-006'daki payda/alt grup örnekleri factuality denetimine dayanak sağlar. S2'de 1.000 metadata kaydında 413 çekirdek indeks eşleşmesi ve yaklaşık 10.022 yıl ağırlıklı çekirdek metadata havuzu tahmini, tercih edilen N için araştırmaya değer rezerv gösterir. Bunlar kesin uygun çift sayısı değildir. T2D'nin daha büyük tahmini rezervi ve P-002'nin tablo/doz örnekleri alternatif gerekçesidir; Parkinson'ın ölçülmüş model/maliyet üstünlüğü iddia edilmez.
- **Sınırlar / etkiler:** Küçük çeşitlilik örneklemi literatüre genellenmez; nihai N, tüm korpus eligibility/lisans/aile denetimi ve Colab maliyeti doğrulanmış değildir. D-006'nın minimum 200, tercih 250–300, koşullu 400–500 ve ayrı 10 uygun pilot hedefi değişmez. D-004 ile D-005'in pilot sonrası HPO/early-stopping/bütçe ayrıntıları açık kalır. S3 maruziyetleri ve ilişkili aileler ana OOF korpusundan korunur; veri toplama, metadata, lisans, tablo, hedef sızıntısı ve scientific eligibility kabul koşulları aşağıdaki planın S4 devir tablosundadır.
- **Ders sorumlusu takibi / sorumlu:** Yerel güncel v4 yönergesi §3 konu seçimini ders sorumlusunun onayına bağlar. Bu onayın alındığına dair kanıt henüz yoktur. Araştırmacı onayı takip edip tarih/kanıt referansını bu kayda işleyecek; sonraki bilimsel plan incelemelerinde durum görünür tutulacak. Araştırmacı seçimi öğretim üyesi onayı yerine geçmez. Bu açık takip Plan 001'in onaylanan kapanışını engellemez.
- **İlgili:** [Tamamlanan Plan 001 S1–S5](exec-plans/completed/001-disease-selection-feasibility.md), `results/feasibility/` S2/S3 artifact'leri; C-001/C-002; P-001/P-002/P-006. Sonraki plan **002 — Methodological Literature Verification and Reference Archive**; korpus/parser çalışmaları bundan sonraki planın konusudur. Plan sırası Workflow §4'tedir.
- **Onaylayan:** Araştırmacı; S4 kabulü, Parkinson seçimi, Plan 001 kapanışı ve main merge/push için açık talimat. Bu onay Plan 002'yi başlatmaz.

## D-012 — Yöntemsel literatürün domain model ve kompakt temsil kapsamı

- **Tarih / durum:** 9 Aralık 2026 / Araştırmacı onaylı literatür kapsamı; S0–S1 kabul edildi, ardından S2 arşivleme onaylandı. S3 henüz onaylanmadı.
- **Bağlam:** DR4–DR6 ve legacy kaynaklar korunurken biyomedikal domain modelleri × uzun bilimsel metin işleme ile domain bilgili kompakt temsil kesişimi eksik kaldı. Yeni araştırma var olan incelemeyi tekrar etmeden bu boşluklara odaklanır.
- **Karar:** LongT5, Longformer/LED, Summⁿ ve DANCER P1; MiniCheck P2 ayrıntılı factuality literatür alternatifi, AlignScore/QAFactEval koşullu kalır. HPO, early stopping, randomness, cross-validation ve seçim yanlılığı kaynakları korunur. MedGemma sürümleri, SciFive, BioBART, Clinical-Longformer, BioMistral, PMC-LLaMA ve gerekçeli yeni adayların mimari/parametre/context, domain adaptation, görev, doğrudan kanıt, adaptasyon, erişim/lisans ve contamination alanları incelenir.
- **Araştırma sorusu:** Aynı makale gövdesi, üretici-token bütçesi, abstract üreticisi ve eğitim/değerlendirme koşullarında genel ve biyomedikal alan bilgili temsil seçenekleri karşılaştırılabilir mi? Encoder/embedding, MeSH/UMLS, entity/relation/graph, yapı ve extractive→abstractive kaynakları bu soruya bağlanır. Hedef abstract seçiciye verilmez; supervised etiketler yalnız ilgili train fold'unda, seçim validation'da, dış test izole kalır.
- **Öncelik / sınırlar:** Yeni kaynak otomatik P1 değildir; görev yakınlığı, temsil katkısı, kanıt, küçük-veri/Colab aktarımı ve yeniden üretilebilirlik gerekçesi registry/notlarda tutulur. Encoder-only doğrudan üretici sayılmaz. İlan edilen, deneyde kullanılan ve bizim ölçtüğümüz bağlam ayrılır; QA/klinik/lay/extractive/MDS başarısı full-text→abstract sonucu gibi aktarılmaz.
- **Etki:** Bu literatür kararı model, temsil, metric veya yeni deney seçmez. D-004/D-006 ve D-005'in pilot sonrası ayarları, D-011 konu onayı açık kalır. S2 arşivi sonradan onaylandı; S3 sonuç/claim denetimi öncesinde araştırmacı değerlendirmesinde durulur. Veri/model/tokenizer indirme, eğitim/inference/HPO ve main merge yetkisi yoktur. Tek registry + paper note düzeni korunur; yeni bilimsel sonuç iddiası eklenmez.
- **İlgili / onaylayan:** [Tamamlanan Plan 002](exec-plans/completed/002-methodological-literature-verification-reference-archive.md), registry P-007–P-057; araştırmacının kapsam genişletmesi ve açık S0–S1 talimatı. D-001/D-005/D-009 bilimsel kontrolleri ve D-002/D-003/D-007/D-010 operasyonel kuralları değişmez.

## D-013 — Literatür notu ve yerel tam metnin konu bazlı birlikte saklanması

- **Tarih / durum:** 9 Aralık 2026 / Araştırmacı tarafından onaylı ve S2'de uygulandı.
- **Karar:** `docs/literature/papers/<category>/<paper_id>/` içinde izlenen `note.md` ile ignore edilen PDF/HTML ve ham ekler birlikte tutulur. Ana kategori projenin baskın kullanım amacı; diğer ilişkiler mevcut registry topics/RQ/decision alanlarındadır. P-xxx ve P1/P2 değişmez; tek registry vardır, kaynaklar kategorilerde çoğaltılmaz. Yeni kategori ancak somut ihtiyaçla açılır.
- **Güvenli taşıma / edinim:** Kopya hedefte SHA-256 ile doğrulanmadan eski dosya kaldırılmaz. Manuel kaynaklarda bilinmeyen URL/tarih/izin uydurulmaz; kaynak URL'si ve bibliyografik URL ayrıdır. Yerel referans kopyası, model eğitimi veya yeniden dağıtım izni sağlamaz. Ham girdiler Git dışı, notlar/registry Git içinde kalır.
- **S2 kabul sınırı:** İzin/erişim belirsizliği olan tüm P2'lerin edinimi kapanış koşulu değildir. Eksik P1'in karar etkisi görünür raporlanır; P-049 Xia eksikliği bu makalenin bilimsel karşılaştırma iddialarının denetimini bekletir. D-004/D-006 ve diğer bilimsel kararlar değişmez; S3 başlamaz.
- **İlgili / onaylayan:** Araştırmacının literatür arşivi düzenleme ve S2 tamamlama talimatı; aktif Plan 002 ve registry. Ayrı arşiv protokolü/indeksi oluşturulmaz.

## D-014 — Plan öncesi ihtiyaç odaklı, aşamalı literatür doğrulaması

- **Tarih / durum:** 9 Aralık 2026 / Araştırmacı onaylı; Plan 002 S2 kabulü ve kapsam değişikliği.
- **Karar:** Plan 002 S0–S2 ve kaynak arşivi korunur. Geniş S3 bilimsel claim denetimi ve S4 ayrıntılı yöntem değerlendirmesi tamamlanmış sayılmadan ilgili geliştirme planlarının hazırlığına devredilir. Bu kapanışta yalnız sonraki korpus/parser işini doğrudan etkileyen veya geri dönüşü maliyetli bir kararı engelleyen kritik claim varsa gerekli ölçüde incelenir. P1/P2 öncelikleri korunur, bütün envanteri geliştirmeden önce ayrıntılı okuma zorunluluğu kalkar.
- **Kalıcı yöntem / tek sahibi:** AGENT_WORKFLOW §4. Mevcut registry/DR/notlar → gerektiğinde birincil bölüm/tablo/ek ve claim kontrolü → mevcut not/registry güncellemesi → veri/deney/bütçeyle plan tasarımı → araştırmacı incelemesi. İnceleme karar derinliğindedir; doğrulanmış claim gerekçesiz yeniden denetlenmez. Bulgu/çıkarım/hipotez ayrılır; DR iddiası tek başına uygulama dayanağı olmaz. Yeni kaynak yalnız somut kanıt açığı için eklenir. Yeni protokol/rapor/indeks yoktur.
- **Durum ve devir:** Metodolojik kayıtlar metadata_verified, bilimsel claim soruları pending_S3 kalır; bu eski etiket artık gelecek plan öncesi bekleyen incelemeyi belirtir. Devir eşleştirmesi tamamlanan Plan 002 içindedir. P-048 yeni manuel PDF bibliyografik olarak doğrulandı; P-049 hâlâ eksik ve ilgili temsil incelemesine devredilir. Model/temsil/eğitim/evaluator veya nihai N kararı verilmez; D-004/D-006 ve diğer açık kararlar kapanmaz.
- **Yetki / kapanış:** Araştırmacı son teslimi ve D-014'ü kabul ederek Plan 002 completed taşıması, kapanış commit'i, güncel main ile güvenli birleştirme ve main push'ı açıkça onayladı. Geniş S3/S4 bilimsel olarak tamamlanmadı; P-049 eksikliği biyomedikal temsil planına devredildi ve kapanış blokeri değil. Plan 003 başlatılmaz. Kapanış kanıtı tamamlanan Plan 002'dedir.

## D-015 — Parkinson korpusu: ampirik araştırma ve karşılaştırmalı kohort kapsamı

- **Güncel yetki:** Aşağıdaki 200 adaylık sınır tarihsel kayıttır. Sadeleştirilmiş kabul, ek tek bounded edinim ve S6 hazırlığı D-017 ile yetkilendirildi; main merge hâlâ ayrı kapanış onayı bekler.

- **Güncel uygulama yetkisi / 10 Aralık 2026:** Araştırmacı ilk 100 adaylık S4 ve S5 pilot QC'yi kabul etti; 100 yeni aday için dört 25'lik S4/S5 batch'i, ek 120 HTTP denemesi ve 200 MiB onayladı. Eski sayaçlar korunur; batch 30 deneme/50 MiB değişmez. İkinci döngü tamamlandı, toplam 200 adayda inceleme beklenir. Operasyonel hedef 300 ana + 10 bağımsız pilot; D-006 nihai N değildir. Aynı veri tabanı veya UK Biobank kaynağı tek başına study-family/katılımcı örtüşmesi kanıtı değildir; gerçek kohort/çalışma bağı aranır. İlk pilot sayıları tarihsel korunur, bu açıklamayla somut reassessment ayrı kaydedilir. Aşağıdaki S0 yetki sınırı tarihsel kayıttır; güncel onay bu paragraf ve aktif plan kapsamındadır. D-004/D-006/D-011 açık, S6/model/eğitim/split/merge yetkisi yok.

- **Tarih / durum:** 9 Aralık 2026 / Araştırmacı onaylı Plan 003 S0–S2 kapsamı; nihai N ve eğitim kararları açık.
- **Karar:** 2023-01-01–2026-11-08 ve mevcut Parkinson sorgusu korunur; operasyonel hedef 300 uygun ana makale ve ayrı 10 uygun pilot, minimum 200 ve D-006 nihai büyüklük kapısı değişmez. Yıl tabakalı seed kontrollü rastgele seçim; katı yıl/tema/tasarım kotası yok, 400–500 deterministik rezerv seçenekleri koşullu.
- **Bilimsel eligibility:** A/B çekirdeğinde özgün ampirik araştırma; review/meta-analysis, vaka raporu, protokol, editorial/opinion, retracted veya ampirik sonuçsuz makale dışlanır. Case series sistematik özgün sonuç varsa koşullu. Bu dışlama metodolojik kaynak arşivine uygulanmaz.
- **Karma kohort:** PD merkezi amaç, PD'ye özgü veya yorumlanabilir karşılaştırmalı sonuç varsa diğer hastalıklar otomatik dışlama değildir. PD kovaryat/yüzeysel veya sonuçları ayrıştırılamayan grup dışlanır. A özgün gövde–abstract çiftini korur; B grup/PMID ayrımını korur. Cohort scope etiketi ve gerektiğinde diğer hastalık metadata'sı tutulur; kota, yeni model veya test sonuçlarına dayalı kapsam ayarı yok.
- **B ve QC:** Uygun A çiftleri B başlangıç çekirdeği; B-only şema desteği var fakat ayrı toplama zorunlu değil. Tüm kayıtlarda title/abstract taraması, otomatik kontroller, şüphelide hedefli tam metin ve rastgele QC; agent/insan kararları ayrı, çözülemeyen karantina.
- **Sınırlar:** D-004, D-006, D-011 öğretim üyesi onayı ve diğer açık kararlar kapanmaz. S0–S2 onaylı; S2 en fazla 6 ağ isteği (retry dahil), 1 makale, 1 retry/istek, 10 MiB. S3–S6 ve eğitim/model indirme yetkili değil. Örnek PMC11915115 gelişim maruziyeti kaydedildi; PMID 42157002 doğrulanamadı ve ihtiyaten dışlanır.


## D-016 — Yapısal hedef izolasyonu ve doğal örtüşme ayrımı

- **Tarih / durum:** 10 Aralık 2026 / araştırmacı onaylı S3 hedefli iyileştirmesi.
- **Karar:** A yapısal abstract, alternatif özet, keywords ve sub-article hedefleri ayrı tutulur ve gelecekte Görev A girdisine alınmaz. B açık hedef bölümü veya özet bloğundaki tam/bitişik büyük hedef kopyası kaynak konumuyla zorunlu incelemeye gider. C genel başlık/konum gibi belirsiz işaretler, yerel örtüşme dahil birleşik bağlam varsa hedefli incelemeye gider. D doğal bilimsel cümle ve normalize 8-token örtüşme yalnız tanı bilgisidir; tek başına review, karantina veya dışlama oluşturmaz. Bu kategoriler gerçek leakage ground truth değildir; eşik evrensel standart değildir.
- **Veri sözleşmesi:** `status == parsed` tek başına uygunluk değildir. Yapısal uyarılar ve B/C review gerekçeleri S5'te ayrıca çözülür. Şüpheli metin doğrulanmadan silinmez/maskelenmez; güvenilir ayrım mümkün değilse uygunluk kararı ertelenir veya karantina değerlendirilir. Aynı temizlenmiş temel veri gelecekte tüm temsil yöntemlerinde kullanılır. Eşik ve temizleme politikası development/pilot verisinde belirlenir, OOF/test sonucuna göre değiştirilmez.
- **Kanıt ve sınır:** P-058 yalnız body'de abstract tekrarının filtrelendiğini belirtir; tespit yöntemi veya eşiği belirtilmemiştir. P-059 coverage/density tanımlayıcı ölçülerdir, leakage dedektörü değildir. P-060 farklı görevlerde faithfulness ile extractiveness ilişkisini araştırır; Parkinson için doğrudan etki kanıtı değildir. Genel 8-token örtüşmesi tek başına hedef sızıntısı sayılmaz. Plan 003'ün önceki F1/F2 satırlarında her lexical adayın inceleme gerektirdiği izlenimi bu kararla güncellenmiştir; tespit sinyalleri korunur.
- **İlgili:** Aktif Plan 003 S3 DR7 kaydı, P-058–P-060, P-007/P-054, D-014; S4 henüz yetkilendirilmedi.

## D-017 — Kanıt kapılarıyla korpus kabulü ve core OA aday evreni

- **Tarih / durum:** 10 Aralık 2026 / Araştırmacının darboğaz analizi sonrası açık uygulama onayı; kapanış incelemesinde.
- **Kapanış / 11 Aralık 2026:** S6 dahil teslim araştırmacı tarafından kabul edildi; Plan 003 tamamlandı ve D-006, 300 ana + 10 bağımsız pilot + 7 kabul edilmiş rezerv ile kapandı. Önceki inceleme/açık-N satırları teslim tarihinin kaydıdır. Plan dalı commit/push ve güncel main'e güvenli merge/push açıkça onaylandı. D-004 ve öğretim üyesi onayı açık; sonraki plan başlamaz.
- **Kabul:** Makaleye özgü core lisans, D-015 bilimsel uygunluk, metadata/kimlik, parse edilebilir kaynak, hizalı author abstract, gerçek exposure izolasyonu, güncel retraction/EOC kontrolü ve ciddi bütünlük sorunlarının yokluğu çalıştırılabilir kapılardır. Sabit `final_acceptance=False` ve her kayıt için açık uçlu aile ispatı kaldırıldı. Belirsizler rezervde kalır. Erratum tek başına ret değildir; maddi etkisi belirsiz düzeltmeler ilgili kaydı bekletir.
- **Aile / girdi ayrımı:** Kanıtlı çalışma/özgül kayıt veya gerçekten yeniden kullanılan aynı veri seti bağları gruplanır; salt PPMI/UK Biobank/NHANES ya da genel kaynak adı aile oluşturmaz. Bilinen exposure aileleri korunur. Korpus kabulü model girdisi hazır demek değildir: B blokları ve açık üçüncü taraf bileşen yolları gelecekte dışlanır, ham metin silinmez. C/D tekil incelemesi kabul zorunluluğu değildir; tablo/MathML serialization, token/chunk/temsil işlemleri sonraki plana aittir. D-016'nın eski tüm B/C incelemelerini kabul kapısı gibi okutan ifadesi bu kararla sınırlandırılır.
- **Örnekleme değişikliği:** Aynı PubMed Parkinson sorgusu, İngilizce/abstract koşulu, 2023-01-01–2026-11-08 ve seed 1729 korunarak PubMed sonuçları resmî ELink ile PMC'ye bağlandı; güncel OA + tam CC BY/CC0 lisans indeksinde ön filtrelendi. Yıl ağırlıkları bu filtreli havuzda yeniden hesaplandı; uzunluk, kolaylık veya sonuç seçimi yapılmadı. JATS lisansı son kapıdır. İlk 200 kayıt korunur ve yeniden indirilmez. İki evren eşdeğer değildir; karışık örneklem OA/lisans/yayıncı/yıl etkileri taşıyabilir, Parkinson literatürüne prevalans genellemesi yapılmaz.
- **Yetki / gerçekleşen:** En çok 800 yeni metadata adayı, 1.000 ek HTTP denemesi ve 1 GiB ek ağ; ortak 2 istek/s, cache ve mevcut durma kuralları değişmedi. Resmî izinli toplu E-utilities ile 575 yeni aday / 47 deneme / 17.583.420 ağ baytı kullanıldı; hedefte duruldu. Güncel yayın durumu toplu PubMed EFetch ve yerel JATS ile kontrol edildi; mutlak güvence değildir. Kanonik kanıt aktif Plan 003 ve acquisition manifestidir.
- **Açık kalanlar:** 300 ana + 10 pilot için kaynak veri hazır; 7 kabul edilmiş rezerv var. D-006 için öneri 300'dür, ölçülmüş Colab temsil maliyeti ve araştırmacı kararı beklenir. D-004, D-011 öğretim üyesi onayı ve diğer açık kararlar kapanmaz; model/eğitim/CV/sonraki plan veya main merge yetkisi verilmez.

## D-018 — Plan 004 pilot kapsamı, öncelikler ve bütçe

- **Tarih / durum:** 11 Aralık 2026 / Araştırmacı onaylı; S0–S2 ve tek Colab runner hazırlığı yetkili. Gerçek Colab sonucu olmadan S3 tamamlanmaz.
- **12 Aralık 2026:** Araştırmacı T4/L4 teknik teslimini kabul etti ve kayıtlı pilot üzerinde S4 analizini onayladı. S4 deney önerileri Plan 005 için kesin seçim veya yeni çalıştırma yetkisi değildir. D-004 ve öğretim üyesi konu onayı açık.
- **Karar:** P0 temiz kaynak/izolasyon/tokenizer; P1 FLAN R0–R4, Qwen L0/L1, full-FT/LoRA smoke; P2 LongT5 native ve optimizer; P3 bounded hierarchy, 1024 ve iki ayrı pilotta 150/300 çıktı kontrolü; P4 opsiyonel BioBART. LED yalnız gerekçeli LongT5 fallback. Tek çalışma tavanı 4 GPU saati, bütün warm-up/ara/teknik çağrılar dahil 200 generation, 25 GiB yeni model/encoder dosyası, 40 GiB çalışma diski. Sayaçlar yeniden başlatmada sıfırlanmaz; çekirdek kollar eksik kalırsa açıkça bildirilir.
- **Deney sınırı:** R3/R4 aday/pooling/algoritma/çeşitlilik/bütçe sabit; küçük/büyük model aynı pasajları kullanır. Base checkpoint farkı mimari/domain üstünlüğü, kısa optimizer smoke görev öğrenimi değildir. Ana abstractlar yöntem seçimine girmez; v4 uzunluk deneyleri, validation HPO/early stopping ve 5-fold × seed 23/42/7 Plan 005'te korunur.
- **Değişiklik / 12 Aralık 2026 (araştırmacı onaylı):** Toplam generation tavanı 200 → 300; hiyerarşi yaprak tavanı 24 → 48, en çok 4 üretim seviyesi korunur. Çağrı sınırları ölçülmüş yaprak sayılarından (21/35/48) ve en kötü fan-in 6 varsayımından türetildi: makale başına 59, üç pilotta toplam 127. 4 GPU saati, 25 GiB yeni indirme, tekrar indirme ve 40 GiB disk tavanları ile önceki kullanım değişmez. Config hash'i `b05b224b…` → `fa5714d0…`; `config_lineage` eski hash'i birebir yeniden üretir ve yalnız çağrı/hiyerarşi alanlarına izin verir, tamamlanan çıktılar geçerli kalır. Qwen L1 4 beam ile daha büyük GPU'da yeniden denenir; OOM gerçek blocker olarak kaydedilir, beam/model/bağlam sessizce değişmez.
- **Korunanlar:** Plan 003 kaynak hash ve 300/10/7 ayrımı değişmez; D-006 kapalı, D-011 Parkinson seçimi kapalı, D-004 ve öğretim üyesi konu onayı açık. Yeni korpus edinimi, ana eğitim/fold ve main merge yetkisi yok. Kanonik uygulama kapsamı tamamlanan Plan 004/config içindedir.
- **Kapanış / 12 Aralık 2026.** Araştırmacı S4 düzeltmeleriyle Plan 004 kapanışını ve main merge/push işlemini onayladı. Devir önerileri kesin model seçimi değildir. Plan 005 başlamadı.

## D-019 — Plan 005 aktivasyonu ve Görev A ana deney kuralları

- **Tarih / durum:** 13 Aralık 2026 / Araştırmacı onaylı. Codex taslağı 12 Aralık akşamı genel olarak onaylandı, uygulama sorumluluğu Claude Code'a devredildi ve S0–S2 yetkilendirildi. Ana kuyruk, S3 profiler incelemesinden sonra config'e `locked_recipe` commit edilmeden çalışmaz.
- **Temsil (TD-008).** R-main v2 hedef-kördür, Plan 004 R1'i değiştirmez.
  - Tek başına kalan numara ve atıf kırıntıları aday olmaz. Cümle kırıntıları komşu cümleye eklenir, bilimsel içerik silinmez.
  - Başlıklar numarasız ve yalnız bağlı içerikle verilir.
  - Bölüm kotaları korunur. Bölüm içinde paragraf-başı sırasıyla seçilir. Metin kaynak sırasında paketlenir.
  - Zamirle başlayan cümle, aynı paragraftaki önceki cümleyle tek birim sayılır.
  - Tanımsız kısaltmalar için makale içi ilk "uzun ad (KISALTMA)" tanımından tek satırlık sözlük eklenir.
  - 1024 girdi, 512 seçimini aynen içerir.
  - R-alt, aynı temizlenmiş akışın eşit bütçeli baştan kesimidir.
- **1024 kuralı.** Aynı 20 Plan 004 biriminde girdi kapsamı: eski R1 11/20 (9 yöntem, 2 sonuç), v2-512 14/20 (10+4), v2-1024 16/20 (10+6). v2-512, eski R1'deki 37547135 sonucunu kaybeder; 1024 onu geri getirir. Kodlama tek agent'ındır ve kör değildir (C-006). Önceden yazılan ≥2 net birim, daha fazla sonuç ve kritik kayıpsızlık kuralı 1024 lehine sağlandı. Kesin seçim S3 bellek/süre ölçümüne ve kapsam hesabına bağlıdır. 512 seçilirse bu kayıp açık sınırlılıktır.
- **Bölme.** Plan 003 300/10/7 ayrımı korunur. Aile ve yakın kopya grupları bölünmez (başlık Jaccard ≥0,8 veya abstract 5-gram ≥0,5 ile kenar bulunmadı).
  - Split seed 2026, fold'lar 1–5, iç seed 2026+fold.
  - Her fold 216 train / 24 validation / 60 test. Yıl, gövde uzunluğu ve çalışma sınıfı yumuşak dengelenir.
  - Split hash `41f9d7ea…`. Fold başına 10 PMID'lik Qwen alt kümesi sonuçtan bağımsız olarak önceden kilitlendi.
- **Hedef.** Yayımlanan PubMed abstract bölümleri sırasıyla ve etiketleri bir kez ("ETİKET: metin") tutulur, tek EOS eklenir, kırpılmaz.
  - Train hedef üst sınırı 995 FLAN tokenı; sert sınır 1024, aşılırsa durulur.
  - Etiketsiz referans ve tahmin ikincil puandır.
  - Hedef uzunluğu yalnız train fold'undan raporlanır. Generation tavanı ayrıdır.
- **Eğitim.**
  - Her eğitim orijinal FLAN revizyonundan başlar. AdamW, %10 warmup ve ardından sabit LR, efektif batch 8.
  - Loss, birikim penceresindeki maskesiz hedef tokenlarına bölünür; son eksik pencere tutulur.
  - Early stopping ve checkpoint seçimi token ağırlıklı validation NLL ile yapılır (en çok 15 epoch, patience 3). Protokoldeki ROUGE-L varsayılan önerisi buna değişti, çünkü her epoch'ta uzun üretim yapmak maliyetli ve 24 kayıtta gürültülüdür.
  - LR seçimi her adayın en iyi NLL checkpoint'inden greedy 512 validation makro ROUGE-L ile yapılır.
  - Full FT LR ızgarası 3e-5/1e-4/3e-4 olarak değişti, LoRA 1e-4/3e-4/1e-3 kaldı. Gerekçe: 216 örnek ve en çok 405 update'te 1e-5 eksik uyum riski taşır. Dayanak P-014 Tablo 1–2 değil, düşük veri deneyimi ve DR8 temkinidir; optimum garantisi yoktur.
  - LoRA r8/α16, q/v. Kapsamlar A 75, B 65, C 40 eğitimdir. C, 45 finalin 30'a inmesi ve temsil eğitimi karşılaştırmasının kaybı olarak açıkça kaydedilir.
- **Decoding ve Qwen.**
  - v4 blokları korunur: max_length 50/100/150, beam 2/4/6, temperature 0,3/0,7/1,0 (do_sample açık, beam 1).
  - Geniş 384/640 tavanlar validation'da ek adaydır. Fold'un ortak ayarı iki HPO kazananının ortalamasıyla seçilir.
  - Qwen önce 10 pilot × L0/L1 × 512/1024 ile ölçülür. Beam 4, repetition_penalty=1,05 açık config'tedir. Ana kapsam 300 → 50 → yalnız pilot sırasıyla bütçeye göre belirlenir.
- **Bütçe.** Görev A tavanı 190 CU'dur ve Plan 005 öncesi proje tüketimi bundan düşülür. Ledger kesintide son kalp atışı ile en çok 900 sn'lik gözlenmeyen aralığı sayar, sıfırlanmaz. 250 CU üstüne otomatik geçiş yoktur.
- **Korunanlar.** Test fold'ları seçimde kullanılmaz; test skoru bütün fold'lar kilitlenmeden hesaplanmaz. Seed'ler 23/42/7, ≥20 başarısız özet incelemesi, D-004 ve öğretim üyesi onayı açık. Protokoldeki eski alternatif temsil kodu R1 bu planda G2-alt'tır.

## D-020 — S3 ölçümüyle Görev A reçete kilidi

- **Tarih / durum:** 13 Aralık 2026 / Claude Code, D-019 ve araştırmacının S3 sonrası yetkisi içinde. Kapsam, bütçe veya yöntem değişikliği yok; onaylı A→B→C ve 1024 kuralları uygulandı.
- **Dayanak.** NVIDIA L4 profili, commit `b68d83b`, 12 Aralık 22.16–22.24 UTC, 0,41 CU (`results/plan005/s3_profile_summary.csv`). En kötü şekilde (girdi + 995 tokenlı hedef) 8 vakanın hiçbirinde OOM yok. Gradient checkpointing gerekmedi. En yüksek ayrılan bellek 1024 full FT BF16'da 13,6 GiB (22 GiB kart). Gerçek resume iki yöntemde de doğrulandı.
- **Kilit.** BF16 autocast (FP32 ana ağırlık), microbatch 2 (efektif batch 8 = 4 adım birikim), checkpointing kapalı, girdi 1024, kapsam A. BF16, FP32'den 1,4–1,5 kat hızlı ölçüldü.
  - 1024 seçimi D-019'daki önceden yazılmış kurala dayanır: 20 birimde 16'ya 14 ve kritik kayıp yok. Ölçüme göre 15 epoch ve %25 payla 26,8 saat ve 73 CU, yani tavan içinde.
  - Seçimde hiçbir model skoru kullanılmadı.
- **Teknik değişiklikler.**
  - Her fold'da HPO sonrası teknik sağlık kapısı. Ölçütler: uyarlanmış validation NLL'nin eğitilmemiş FLAN'ın altında olması, boş çıktı en çok %10, ortalama en az 20 token, en az %50 farklı çıktı, kazanan ROUGE-L en az 0,10. Kapı yalnız hata yakalar, seçim yapmaz. Başarısızlık kod 4 ile durur. Geçerse kuyruk kendiliğinden sürer.
  - Aynı run'da canlı ikinci oturum reddedilir. Ölçüt, 10 dakikadan yeni ve kapanmamış kalp atışı.
  - Ara durum snapshot'ı yalnız 15 dakikalık aralıkla ve güvenli oturum durmasında yazılır. LoRA için her epoch yazma kaldırıldı: Drive'da silinen sürümler Çöp Kutusu'nda kotayı doldurur. Ani VM kaybında en çok tek iş (~12 dk) yeniden eğitilir.
  - Ölçülmemiş Qwen süresi kapasite hesabında sıfır sayılmaz.
- **Açık.** Qwen pilotu koşmadı (ikinci oturum `MODE=profile`). Qwen tavanı ve kapsamı `queue,qwen_pilot` oturumundaki pilottan sonra, `qwen_main` öncesinde kilitlenir. 300 → 50 → yalnız pilot sırası korunur.

## D-021 — Qwen kilidi ve S5 değerlendirme tanıları

- **Tarih / durum:** 13 Aralık 2026 / Claude Code, D-019 kuralları içinde. Kapsam, bütçe veya yöntem değişikliği yok.
- **Qwen kilidi.** Yalnız 10 bağımsız pilottan, ana referanslara bakmadan. 512 yeni tokenda L0 1/10, L1 4/10 çıktı EOS'suz tavanda; 1024'te 0/20. Ölçülen L4 süreleri (L0 56,5, L1 77,4 sn) ile 300 çift 11,2 sa, %25 payla 14,0 sa ve ~38 CU. Kalan süre ve CU tavanına sığıyor. Önceden yazılmış kurala göre iki kola ortak `max_new_tokens=1024` ve kapsam `all_300` (`locked_recipe`). Kuyruk ve FLAN sonuçları kilitten bağımsız.
- **Önceden kayıtlı çıktıların korunması.** Seçilen decoding (`D-beam2-len384`) ve LR'ler test sonuçları görüldükten sonra değişmez. Tekrarlı/tavanda biten FLAN çıktıları ana sonuç olarak raporlanır.
- **Eklenen tanılar (post-hoc, sistem değil, seçimde kullanılmaz).**
  - Prefix eşleştirme: daha uzun çıktı, makale bazında kısa olanın kelime sayısına kesilip ROUGE-L yeniden hesaplanır (Plan 004 `prefix_delta` ile aynı mantık).
  - Tekrar indirgeme: aynı normalize cümlenin ilk geçişi tutulur ve ROUGE-L yeniden hesaplanır.
  - Sayı zinciri: referans sayıları için kaynak → model girdisi → çıktı; çıktıdaki sayıların girdi ve kaynakta bulunması. Bağlam, birim ve yönü ölçmez; yalnız inceleme işaretçisi.
- **Hata inceleme örneklemi.** Seed 23 (G0 seed'siz) G2 6, G1 6, G2-alt 6, G0 4 = 22 birincil, tekil PMID. Tabakalar yalnız otomatik işaretlerden: kaynakta olmayan sayı, tekrar/tavan, sistem içi en düşük ROUGE-L çeyreği ve diğer. Tabakalar ve çalışma türleri sırayla dolaşılır, seed 20261213. Sıradaki 26 satır yedek. Etiket sütunları boş; doldurma araştırmacıya aittir, agent etiketi insan değerlendirmesi sayılmaz.

## D-022 — Qwen ana sonuçlarının değerlendirmeye eklenmesi

- **Tarih / durum:** 14 Aralık 2026 / Claude Code, D-019 ve D-021 içinde. Ana metrikler, bootstrap yöntemi, seçimler ve kilitli sonuçlar değişmez; yeni koşu yok.
- **Eşleştirme.** Qwen her PMID'de tek deterministik üretimdir ve FLAN'ın seed ortalamasıyla eşleşir. Prefix tanısında tek üretimli kol diğer kolun her seed'iyle ayrı eşleşir. Önceki kod bu durumda satırları atlıyordu; FLAN karşılaştırmaları bundan etkilenmez. Qwen kolları, tam kapsamda FLAN ile aynı OOF denetiminden geçer; COMPLETE işareti olmayan kol puanlanmaz.
- **Eklenen karşılaştırmalar ve özetler.**
  - Araştırmacının istediği L0 − G0 ve L1 − E1 karşılaştırmaları.
  - Her farkta medyan ve makale bazlı kazanma/beraberlik/kaybetme sayısı. Bunlar betimseldir; güven aralığı yalnız ortalama için verilir.
  - Yönergenin istediği fold bazında R-1/R-2/R-L/R-Lsum/BERTScore tablosu.
- **BERTScore duyarlılığı.** Ana BERTScore kırpılmış haliyle kalır. Ayrıca yalnız iki tarafı da 510 tokenın altında olan makalelerde fark hesaplanır. Bu alt küme seçilmiş ve daha kısadır; yalnız tanıdır.
- **Tanı sütunları (sistem değil).** Kopyalanan `[[n]]` atıf işareti sayısı, bölüm etiketiyle başlama ve sayı zinciri alanları sistem özetine eklendi.
- **Tamamlayıcı hata örneklemi.**
  - Birincil 22'lik örneklem korunur. Qwen için ayrı örneklem: seed 20261214; L1 5, L0 5 ve G1'den yalnız yüksek ROUGE tabakasından 2. Birincil PMID'ler dışlanır.
  - Tabakalar otomatik işaretlerden: kaynakta olmayan sayı, tekrar/tavan, sistem içi en yüksek ROUGE-L çeyreği, en düşük çeyrek ve diğer.
  - Yüksek ROUGE tabakası, yüksek skorlu ama hatalı olabilecek çıktıları da okutmak için eklendi. Kural Qwen sonuçlarının toplu tablosu görüldükten sonra yazıldı; bir metrik veya seçim değil, inceleme sırasıdır.
  - Etiket sütunları boş.

---

**007 entegrasyon kaydı · 16 Aralık 2026.** D-023–033 geçmiş yerel kararların aktarımıdır. Tarih, yetki, seçenekler, gerekçe ve ilk durum ilgili 005/006 planının aynı geçici kimliğinde korunur. Bu aktarım yeni deney veya kabul yetkisi vermez.

## D-023 — Başarısız özet kabul ölçütü

**P005-D01** · 005 S6, p005-failure-criteria-v1. Araştırmacı kaynağa dönerek en az bir major veya critical hata doğrular. Salt tavan veya minor yeterli olmaz. Birincil kayıtlar önce, gerekirse sabit sırada yedekler. Agent önerisi, karar ve 1–3 insan puanı ayrıdır. H1 açık.

## D-024 — Ayrı üreticiye ilişkin sözlü dayanak

**P006-D01** · 006’da araştırmacının aktardığı öğretim üyesi yanıtı “Farklı ama bağdaştırabiliyorsan neden olmasın”. 007’de araştırmacı iki görevde farklı modeller kullanılabileceğini yeniden belirtti. Bu sözlü dayanakla B’de ayrı üretici yorumunu kayda al. D-004’ün resmî kapanışı ve D-011 konu onayı üretilmedi. Özgün abstract kaynak kuralı sürer.

## D-025 — Sentez ve eşli deney adları

**P006-D02** · B0 özgün yazar abstract’larından sentez. B1a eşli çıkarım ve B1b eşli sentez tasarımı tarihsel rehber adlandırmasının yerini alır. 10 bağımsız pilot ve 40 eşli örnek tasarımı farklı. B1, D-028 ile ertelendi.

## D-026 — İlk B0 tasarımı ve bütçe

**P006-D03** · 006 başlangıç kararı. B0 ve cümle seçimi yedeği, 20–35 CU planı, GPU yalnız araştırmacıda. Bütçe gerçekleşen harcama değildir. Mimari D-027 ve D-028 ile aşamalı değişti.

## D-027 — Çıkarım pilotu yedeği

**P006-D04** · İlk eşikler geçilmediği için aynı on geliştirme kaydında sınırlı cümle seçimi denendi. Eşikler geçmişe dönük değişmedi. D-028 sonrasında yalnız pilot kanıtı.

## D-028 — Tam abstract ve tematik sentez

**P006-D05** · 16 Aralık araştırmacı tercihiyle bilimsel koruma kaybı nedeniyle tam özgün abstract paketlerine dönüldü. B1 ertelendi. V1–V3 pilotları yerinde kaldı. Sonraki B0 uygulama değişiklikleri D-029–033.

## D-029 — B0-v2 ve v3

**P006-D06** · B0-v1 sonrasında prompt ve karşılaştırılabilirlik tasarımları ayrı kilitlendi. Post-hoc keşif, yeni bir bağımsız test veya önceden planlanmış başarı ölçümü sayılmaz.

## D-030 — Özgün kaynağa dönüş

**P006-D07** · Araştırmacının seçtiği hiyerarşik kaynak seçimi ve asıl abstract ile üretim. Ara özeti tek kanıt yapma riskine karşı CPU gruplama ve Qwen adres seçimini üretimden ayır. Sıra ve bağlam kaybı açık kalır.

## D-031 — Tam cümle bütünlüğü

**P006-D08** · T0/T1/T2 korunur. Cümle içi kısaltılmış taslaklar geri çekildi. T2 için whole_sentences altındaki ham ve seçilmiş metinler ayrı. D-032 ve D-033 bu köken kuralını sürdürür.

## D-032 — B0-v5 atomik üretim

**P006-D09** · T2’de destekli önermeler de tam cümle süzgecinde kayboldu. Araştırmacının onayıyla tekil bulgu ve karşılaştırma üretimi ayrıldı. İlk yanıt, yeniden deneme, yedek ve editoryal bütünleştirme ayrı tutuldu. Eşikler ve ölçümler 006 P006-D09/C12 içinde.

## D-033 — D ve post-hoc E

**P006-D10** · Araştırmacı son CPU incelemesini yetkilendirdi. D ve ham RELATION kuralı sabit. İki sıralı öncül ve iki asıl kaynak denetimiyle tek tam Qwen cümlesi E’ye alındı. Aday metin onayı ve uzman değerlendirmesi bekliyor.

## D-034 — Entegrasyon ve hazırlık

**007** · 16 Aralık araştırmacı talimatıyla 007 etkin. Yerel 005 ve 006 birleşti. Ölçüm, model ve deneyler kapalı kapsam. Kanıt ve anlatı sahibi docs/reporting, yerel sunum kopyası salt okunur. Yeni rapor, sunum, teslim ve main birleştirmesi bu hazırlıkta yapılmaz.

## D-035 — Bilimsel raporun yazımı

16 Aralık 2026’da araştırmacı 007 hazırlığını kabul etti ve akademik raporun, kaynak metnin ve kanıt defterinin hazırlanmasını, belgenin denetlenmesini istedi. Araştırmacı H1 ve H2 üzerinde ayrıca çalışıyor. Ön inceleme etiketi korunur. Kişisel kapak ve model metni içeren rapor yerel kalır. Sunum ve ilgili devir kopyası bu görevin dışındadır. Yeni deney, birleşik arşiv, yükleme veya main birleştirmesi için yetki verilmedi.
