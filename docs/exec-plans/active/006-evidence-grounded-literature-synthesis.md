# Plan 006 — Evidence-Grounded Biomedical Literature Synthesis

**Durum / tarih:** B0-v5 dahil deneyler tamamlandı, D korundu, post-hoc E adayı S6 araştırmacı incelemesi bekliyor. B1 ertelendi / 16 Aralık 2026, İstanbul

**Devir.** [Plan 007](007-final-integration-reporting.md) aktif. Deney kayıtları korunur. Plan 006 kapanışı ve main birleştirmesi yapılmadı.

**Araştırmacı onayı:** S4 ve S5–S6 hazırlığı onaylı. 16 Aralık B0 kararı aşağıdaki eski çıkarım akışının yerini alır. İngilizce 700–850 kelime, B0, Qwen NF4, 35 CU üst sınır. GPU yalnız araştırmacıyla.

**Uygulama dalı:** `plan/006-evidence-grounded-literature-synthesis`, ayrı `biomedical-literature-summarization-task-b` worktree’si

**Guide aşaması:** P6, P7 için sonuç devri

## Amaç, kapsam ve kapsam dışı

Ders v4 §5 ve rubriğe göre **B0** çıktısı Parkinson üzerine en az 200 özgün yazar abstract’ına dayanan, 500–1.000 kelimelik, ≥3 bilimsel alt başlıklı bütüncül sentez. Hedef 300/300 ana kaydın kanıt değerlendirmesi, 4–5 bölüm, İngilizce 700–850 kelime. Ortak ve farklı bulgular, belirsizlikler, yıl eğilimleri ve korpustaki boşluklar gösterilecek. Her önemli iddia gerçek PMID ve izlenebilir kanıt gerektirir. Kaynak listesini sıralamak sentez sayılmaz. V4 derlemeleri koşullu ele alıyor. Araştırmacı yönlendirmesi ve D-015 gereği burada yalnız özgün araştırmalar var.

B0’ın ana sorusu hangi karşılaştırılabilir bulguların birlikte ve hangi sınırlamalarla raporlanabildiğidir. B1a ve B1b yalnız zaman kalırsa yazar abstract’ını OOF tahminiyle değiştirmenin etkisini inceler. Eski Guide §6’daki B0/B1 kart ayrımı bu planda **cümle seçimi / yapılandırılmış çıkarım** diye adlandırılır. Tek hastalık, dondurulmuş korpus. Yeni veri toplama, model eğitimi, formal meta-analiz, tıbbi tavsiye, tüm literatür için konsensüs veya boşluk iddiası yok.

## Girdiler ve kayıt bağlantıları

- [Guide §6](../../ULTIMATE_PROJECT_GUIDE_v1.1.md), [protokol](../../MODEL_TRAINING_PROTOCOL.md), [kararlar](../../DECISIONS.md) D-004/006/009/011/013–017, [C-005](../../CLAIMS.md), [teknik borç](../tech-debt.md), [Plan 002](../completed/002-methodological-literature-verification-reference-archive.md), [003](../completed/003-parkinson-corpus-construction-data-quality.md), [004](../completed/004-document-representation-model-feasibility-pilot.md), [pilot sonuçları](../../../results/plan004/retention.csv).
- [Manifest](../../../results/feasibility/plan003_acquisition.json) içindeki corpus_release ile orijinal dizinde salt okunur data/processed/plan003/{main,pilot}.jsonl SHA-256 eşleşti. 300 ana, 10 bağımsız pilot, 7 rezerv. Kaynak metadata.abstract, metadata.pmid, metadata.dates, qc.family ve reference_target hizalaması. A için ayrılan hedef B0’ın tek bilimsel metin kaynağıdır. Pilot ve rezerv B0’a girmez.
- [Registry](../../literature/registry.yaml) tek indeks. DR9 dosyaları orijinal worktree’de Git dışında. Chatgpt Deep Research 9.md SHA-256 `2efdc8e94b188a4f90b8fc5c2c16d23015e0f499569d2ca0be8e0d07b383c811`, Claude Deep Research 9.md `5d84842fb31992b396dc0ab89ec55443a298098c85b6fd641a3a7686a4fd4984`. DR6’dan kaynak ve referans metriklerinin ayrımı, DR6’dan kaynak ve referans metriklerinin ayrımı, DR7’den doğal örtüşme uyarısı geçerli. Eski görev tanımları taşınmaz.

### D-014 ve DR9 sentezi

İki raporun bulgu düzeyinde ara kayıt, kaynak cümlesine dönüş, tek ana Qwen, eşleştirilmiş küçük B1 ve kapsam ayrımı önerilerini al. ChatGPT’nin SPECTER2 + kümeleme başlangıcını ve Claude’un MedCPT + ikinci encoder, MiniCheck ve çok sayıda ikili LLM kontrolünü zorunlu tutma. Sabit taksonomi ve lexical kontrol daha hızlı ve denetlenebilir. Modele PMID gösterme. İki rapordaki dengeli maliyetler (yaklaşık 6,8–8 ve 6–11 CU) farklı çağrı ve hız varsayımlarına bağlı. Ne bütçeye sığma ne de geçerli JSON garanti. Greedy başlangıç ayarı, bilimsel üstünlük iddiası yok.

| Birincil kaynak ve gözlem | Projeye çıkarım ve sınanacak risk |
|---|---|
| P-028 MS² s.3 Tablo 2 müdahale, outcome, kanıt ve yönü ayırıyor. P-056 BioMDSum özetinde kümeleme/PageRank ve LED ardışık. P-030 yerel OpenScholar 2024 sürümü s.1 pasaj retrieval ve atıflı üretim. | Kapalı koleksiyonda bulgu ve özgün pasajı birlikte taşı. PICO dışındaki çalışmalar korunur. Bu kaynaklar 300 Parkinson abstract’ında Qwen başarısını göstermez. |
| P-072 özet ve Tablo 6, sıraya fazla ve bileşime yetersiz tepki. P-077 Tablo 1’de 100 konudaki üçüncü görev recall 0,539. P-076 Şekil 1, Tablo 2, kategori düzeni ile recursive üretim farklıdır. arXiv v2, daha güçlü yayın statüsü teyitsiz. P-017 Summⁿ çok aşamalı sıkıştırma örneği. | Tema düzeni kullan, ara model özetini sonraki aşamanın tek kanıtı yapma. Azınlık bulgusu kaybını sıradan ve kaynak seçiminden ayrı izle. |
| P-074 Tablo 3 MDS’de yerel atıf yaklaşımında süre 47→22 sn, AIS 89,3→79,9. P-075 Tablo 1’de 394 kayıt, 320 abstract, 394 çalışma PICO’su. | Önce kanıt seçmek kontrolü kolaylaştırabilir. Destek artışı garanti değil. Uzman alanlarını otomatik çıkarmanın eşdeğerliği varsayılmaz. |
| P-078 sistematik derleme özetinde eksik bırakma öne çıkıyor. P-079 RCT deney özetinde ikili grup büyüklüğü %91–94, sürekli sonuç ortalama/SD %24–56 doğruluk. İkisi de yalnız yayın özetinden kontrol edildi. | Omission için kaynaktan çıktıya, desteksiz üretim için ters yönde denetim gerekir. Bu oranlar Qwen tahmini değildir. |
| P-073 Tablo 4’te insan boyutlarıyla çoğu otomatik korelasyon zayıf. P-029 ALCE s.6468–69 destek ve atıf katkısını ayırır. P-061 LongEval ve P-063 FactPICO notları kısa iddia ve klinik alan denetimini destekler. P-033 MiniCheck destek sınıflandırıcısı. | Gold sentez yok. ROUGE/BERTScore ana ölçüt olmaz. NLI eksik kalan bilgiyi bulamaz. FActScore iki dalın registry’sinde yok, ayrı uygulama gerekli görülmedi. |
| P-055 MedCPT Tablo 1 biomedical retrieval, P-080 SciRepEval Tablo 1–2 dört format ve 24 görev. | Tema kümeleme başarısı çıkarılamaz. Çok sayıda çözülemeyen tema uyuşmazlığı olmadıkça embedding yok. |

Plan 004’te donmuş FLAN hiyerarşisinde altı birimin biri doğru aktarıldı, beş çelişki iki makaledeydi. Qwen 20/20 çıktıda 150 tokena ulaştı. Pilot kapsamı, prompt ve ara bütçe etkileri ayrıştırılmadı. B0’da seçilen bilginin korunması, destek ve kesilme ayrı ölçülür.

## Çıktılar ve bilgi sahipliği

Onaydan sonra yalnız `task_b` veya `plan006` adlı kod, test, config, notebook ve sonuçlar. Küçük paylaşılabilir ölçümler `results/plan006/`, içerik, kanıt cümleleri, prompt, ara çıktılar ve manuel tablo yerel/Drive `runs/plan006/<run_id>/` içinde. Kaynakları veya PDF arşivini çoğaltma. Nihai metin ve sunum için tablo P7’ye gider. Ortak belgelerin sahibi geçici olarak Claude Code. Plan 005’in bağımlılıkları, deneyleri ve çalışma ağacı değişmez. Ek bağımlılık zorunlu olursa önce bildir.

## Dal ve yetki kuralları

- Use a dedicated branch from updated main for every execution plan.
- Merge completed plans only after researcher approval.
- Follow the branch policy in docs/AGENT_WORKFLOW.md.
- [Workflow §7](../../AGENT_WORKFLOW.md), D-007 ve geçici sahiplik uygulanır. Plan 005 a70be52 yalnız okundu. Main’de P-063, diğer dalda P-071 son kimlikti. P-064–071 aralığı Plan 005’indir. Ortak registry’ye eklemeleri entegrasyonda ID bazında birleştir, son satırı tek taraflı seçme. Şimdi merge/rebase yok.

## Slice'lar ve kabul kriterleri

S1’de B1 listesini manifestten dondur. B1 uygulaması S7’de. Pilot ön değerlendirmesi yalnız orijinal abstract üzerinden agent tarafından yapılır. Plan 004 birimleri kullanılmaz. Boş ve başarısız yanıtlar kapsama kazandırmaz. İkincil, negatif, anlamsız ve alt grup bulgularını ayrı izle. İnsan alanları boş bırakılır.

Aşağıdaki komut ve dosyalar gelecekteki uygulama önerisidir. CPU test komutu `uv run --locked --group pilot python -m unittest discover -s tests -p "test_task_b*.py"`. Her aşamada aynı config, kaynak hash, prompt/model revision, seed, çalışma ve çıktı kimliklerini koru.

### S0 — Kapsam ve bilimsel kararlar

Girdi v4 §5, DR9, manifest ve yukarıdaki kanıtlar. Onayla `configs/plan006_task_b.json` içinde B0, kaynak dili, taksonomi, hata toleransları, bütçe ve B1 seçim kuralını sabitle. Kabul testi 300/10/7 ayrık kimlik, doğru kaynak hash ve sıfır A tahmini erişimi. Ortak kayıtlar yalnız son bölümde.

### S1 — Abstract ve temalar, CPU

S0 sonrası `src/task_b_data.py` ve testleri. Dondurulmuş PMID sırasına göre sabit P001…P300, pilot için farklı ön ek. Yıl tanımı manifestle aynı. UTF-8 metin hash’i, sıra, karakter başlangıç/bitişleri ve yapısal başlıklar korunur. Ondalık, p değeri, kısaltma, doz, parantez, yüzde, Unicode, numaralı başlık fixture’ları. Her S-ID özgün metne birebir çözülür. Hiçbir cümle sessizce kesilmez. Başlık, MeSH ve metadata temaya yardımcı olabilir, bulgu kanıtı yalnız abstract.

Çoklu etiketler için başlangıç sözlüğü genetik/moleküler mekanizma, biyobelirteç/tanı, görüntüleme/hesaplama, motor ve motor dışı semptom, ilerleme/prognoz, farmakolojik tedavi, rehabilitasyon/yaşam kalitesi, epidemiyoloji/risk. Ana dağılıma bakarak sentezden önce sürümlü eşleme ile 4–5 bilimsel başlığa topla. Klinik, hayvan, hücre, karma ve belirsiz sistemleri yöntemden ayır. Genetik veya hesaplamalı bir çalışma aynı zamanda klinik olabilir. Sözcük ve TF-IDF en yakın tema ile önerilen etiketlerin uyuşmadığı örnekleri, küçük temaları ve unknown kayıtları incele. Otomatik ikame yapma. Kabul 300 benzersiz kayıt, cümle geri dönüşü %100, hiçbir pilot/rezerv karışımı yok.

### S2 — Kanıt çıkarımı ve doğrulayıcılar, CPU

S1 sonrası `src/task_b_evidence.py`, `src/task_b_inference.py`, `notebooks/006_task_b.ipynb`, testler. Plan 004 pilot_resources ve representation_pilot içindeki ağırlık doğrulama, NF4, chat template, sayaç ve resume mantığını kullan. Plan 005 task_a_train ve task_a_data üzerinden yalnız padding, çıktı dilimleme ve güvenli durum kontrolünü incele. Aktif A modüllerine import veya bağımlılık yok. Tek notebook, commit sabitleme, uv ve farklı Drive kökü. Prompt içine eklenen kaynak metni veri kabul et, içindeki talimatları çalıştırma.

**Önerilen yerel JSONL sözleşmesi** (şema gösterimi, gerçek veri yok)

```text
paper_id, pmid, year, family_id, source_sha256, status       programatik
sentences[] = {sid, start, end, text}                       programatik
study_type?, evidence_domain[], theme_labels[], limitations?
findings[] = {
  evidence_id,                                               programatik
  population_or_model?, intervention_or_exposure?, comparator?,
  outcome?, timepoint?, finding, effect_direction?, statistical_significance?,
  numerical_evidence[]: {literal, unit?, group?, denominator?, sid},
  evidence_sentence_ids[], limitations?
}
```

Model 1–3 ana bulgu ve yerel S-ID seçer. P017:S04 örneğinde P017 önekini, P017:F02 bulgu anahtarını ve gerçek PMID’yi kod atar. Eksiklik null, bulgu yoksa gerekçeli boş liste ve inceleme. Özellikle ikinci outcome, null veya ters yönü kaybetme. ID, tür, enum, aynı belgeye üyelik, bitiş, JSON, rakam ve birim eşleşmesi test edilir. Her rakamın yazımı normalize edilse de orijinali saklanır. Doğru payda, grup, zaman, yön ve anlam için ayrıca bağlam kontrolü. Bilinmeyen ID, modelden gelen PMID veya kesilmiş JSON kabul edilmez. Tek kontrollü yeniden deneme, sonra kanıt cümlesi seçimi veya inceleme. S2 kabulü bozuk JSON, sahte ve çapraz ID, doğru sayı/yanlış grup, eksik negasyon, boş bulgu, kesinti ve tekrar çalıştırma fixture’larının beklenen sonuçlarıdır.

### S3 — Araştırmacının T4 veya L4 pilotu

S2 sonrası yalnız araştırmacı 10 bağımsız makaleyi çalıştırır. Önce her abstract için çıktıyı görmeden 1–3 temel bulgu, yön ve kanıt yolları işaretlenir. Qwen2.5-7B-Instruct NF4, greedy, do_sample=false, num_beams=1, repetition_penalty=1,05 açık config. Çıkarımda ilk max_new_tokens 512, kesilmede yalnız bir 768 denemesi. Batch 1’de on makale, aynı sabit sekizinde 4 ve bellek uygunsa 8. Kısa/uzun padding, output-only decode, EOS, geçerli JSON, doğru bağlantı, sıra etkisi ve içerik kaybını karşılaştır. Bellek payı en az %15 ve kalite kapıları korunuyorsa en hızlı güvenli batch. S5’te iki küçük tema paketinde aynı kanıtları ters sırayla ver, ayrıca bir azınlık bulgusunu çıkarıp uygun ifadenin değişimini gözle. Yapay bulgu ekleme.

**Yerel pilot eşiği.** İlk tur ≥9/10 geçerli JSON, tek düzeltme sonrası 10/10 izlenebilir sonuç veya gerekçeli boşluk, kabul edilen bağlantılarda %100 geçerli ID, kaynakta önceden işaretli bulguların ≥%80’i doğru aktarılmış, üretilenlerin ≥%90’ı tam destekli ve çözülmemiş kritik sayı/yön/grup hatası sıfır. Pay ve paydayı göster. Pilot hipotez testi veya popülasyon garantisi değildir.

Kapı geçilmezse aynı onda yalnız cümle ID seçimi + temalar + orijinal cümlelerle üretimi dene. Eksik bağlamda tek komşu göster. Aynı destek ve kapsam koşullarını seçili kanıt üzerinde denetle. Yetersizse sonuç cümlelerini insan kontrollü seç, bilimsel doğrulamayı atlama. Zaman veya maliyet yetmiyorsa kapsam sapmasını bildir. Kabul artifact’i profiler ve tercih gerekçesi.

### S4 — Ana 300 kayıt ve tematik organizasyon

S3 seçimi sabitlenince aynı runner ile ana kayıtları işle. Her PMID’de kaynak ve config hash’i, deneme, hata, ham yanıt, doğrulanmış cümleler, tema, seçim durumu saklanır. Drive’a doğrulanmış snapshot ve en son tamamlanma işareti, tekrar başlatmada yalnız eksikler. CPU’da `src/task_b_evidence.py` ile temalara ters indeks, yıl × tema × sistem sayıları, ayrışan etiketler ve yinelenen aileler. Her kaynak bütün ilgili tema havuzlarına girer. Doğrulanmış bulgu yoksa kaynak cümlesine dön. Salt okunmuş, hata vermiş veya yalnız metadata’sı sayılmış kayıt katkı sayılmaz.

**Kabul.** Kaynak manifestine karşı eksik/çift PMID testi, 300 durum kaydı ve 300 bilimsel inceleme hedefi. Her kayıt için kullanılabilir en az bir doğrulanmış pasaj veya belgeli çekimserlik, tema/unknown ve seçilme/elenme nedeni. Aynı PMID ve tema bir kez sayılır. Katkı sunan özgün abstract sayısı 200 altındaysa ders koşulu karşılanmaz. 200–299 ise eksiklik ve nedenler görünür, 300 hedefi tamamlandı yazılmaz. Sistematik hata varsa dur. Rastgele sabit 20 ana kayıtta ve riskli sayısal/azınlık örneklerinde kaynaktan eksik bırakma kontrolü yap, seçilim biçimlerini ayrı raporla. A tarafına hiçbir örnek, etiket veya karar aktarma.

### S5 — Karşılaştırma, seçim ve sentez

S4 kanıtlarıyla `src/task_b_synthesis.py`. Tüm kayıtlar üzerinden tema × araştırma sistemi × outcome blokları oluştur. Anahtarlar popülasyon/model, müdahale veya maruziyet, karşılaştırıcı, sonlanım ölçümü, süre, yön ve belirsizlik. Aynı kohort tekrarını bağımsız destek sayma. Ortak veritabanı tek başına aile oluşturmaz.

| Karar | Gerekli yorum |
|---|---|
| Agreement | Karşılaştırılabilir koşullarda uyumlu yön ve kapsam. Ortak bulgu için ideal olarak ≥2 bağımsız aile. |
| Apparent conflict | Ayrım doz, model, ölçüm, zaman veya tasarımla açıklanabilir. Farkı açık yaz. |
| Potential substantive conflict | Yeterince benzer koşullarda uyumsuz yön/büyüklük. Kaynak çiftini insan inceler, otomatik kesin çelişki yok. |
| Inconclusive evidence | Eksik bağlam, geniş belirsizlik veya yetersiz veri. Anlamsız sonuç eşdeğerlik sayılmaz. |
| Not comparable | Farklı popülasyon, sistem veya sonlanım. Hayvan/hücre sonucu insan etkisine taşınmaz. |

Anlamlı ve anlamsız iki test tek başına çelişmez. Çelişki bulunmazsa bunu taranan gruplarla sınırla. Formal etki birleştirme ve oy sayımı yok. Yıl trendi için tema içindeki benzersiz PMID / o yıl değerlendirilen benzersiz PMID. Manifestte 2023–2026 sırasıyla 75/71/75/79, eksikse gerçek payda ayrıca. Çoklu etiket yüzdeleri toplanmaz. 2026 8 Kasım’da kesiliyor. Yıl tabakaları, OA/lisans seçimi ve ilk 200 aday sonrası değişen örnekleme evreni nedeniyle artış tüm yayın hacmini göstermez. Boşluk ifadesi yalnız bu korpusta az temsil edilen karşılaştırma düzeyinde kalır.

**Seçim.** Tüm bulgulardan karşılaştırma tablosu oluştur. Önce önemli uyuşmazlık çiftlerini, negatif/null bulguları ve küçük temaları koru. Sonra tema büyüklüğünün kareköküyle orantılı ek yer, aile başına ilk turda tek kayıt, sistem/yıl çeşitliliği ve yeni outcome katkısı. Sabit seed 6006 ile eşitlik çöz, girişte yönleri ve yılları serpiştir. Paket taşarsa outcome’a böl. Karşı kanıtı kesme. Her adayın dahil/haricini, tekrarını ve gerekçesini kaydet. Küçük bir pakette sıra ters çevirme ve karşı kanıt çıkarma kontrolü, aynı ayarlarda yön ve kapsam değişimi. Çıkarılan karşı kanıt yalnız tanı koşulunda, nihai girişte iki taraf da kalır.

**Üretim.** Doğrulanmış özgün cümleler + sınırlı bağlam + E-ID listesi ve tema istatistikleriyle 4–5 bölüm. Önce bulguları karşılaştıran cümle planı, sonra bölüm üretimi. Sayısal trendi kod hesaplar. Model serbest PMID, kaynakça veya yeni sayı üretmez. İstatistik kimliği de dayandığı PMID kümesine çözülür. Bütünleştirmede yeni iddia eklemeden tekrarları kaldır, geçişleri ve kapsamı kontrol et. Her revizyonu özgün cümlelere dönerek denetle. Hedef ~150 kelime/bölüm, giriş ve sınırlılıklarla tamamla. İlk bölüm tavanı 512 yeni token, kesilmede kontrollü tek tekrar. Kabul testleri tipoloji fixture’ları, aile tekilleştirme, olumsuz sonucu koruma, tek başına anlamlılık farkı ve sahte ID reddi. Finalde ≥3 başlık, görünür gövde hem PMID parantezleriyle hem hariç 500–1.000 kelime.

### S6 — Atıf ve bilimsel doğrulama

S5 ardından `src/task_b_evaluation.py` ve yerel inceleme tablosu. Tek önermeye ayrılabilen iddiaları ayrı say. İç ID → izinli bulgu → özgün cümle → PMID zinciri kodla çözülür. Serbest rakamsal PMID ve listede olmayan ID bloklanır. Birleştirilmiş iddia her parçası ve karşılaştırma bağıyla desteklenmeli. Eğilim ve boşluk için hesap izi ve dayanak PMID kümesi tabloda, metinde ilgili gerçek örnek PMID’ler ile kapsam işareti. Örnek PMID tüm oranın kanıtı sayılmaz.

ALCE’de cümle recall için en az bir atıf ve birleşik NLI desteği gerekir. Precision ayrıca o atfın tek başına destek vermesi veya çıkarılınca desteğin bozulmasını arar. Aşağıdakiler yerel, atomik ve insan denetimli uyarlamalardır. Orijinal ALCE skorları diye yayımlanmaz. Her oranda n/N, sıfır paydada N/A. İlk taslak ve düzeltilmiş final ayrı.

| Ölçü | Pay / payda |
|---|---|
| PMID validity | Ana manifestte doğru ID’ye çözülen atıf kullanımları / tüm atıf kullanımları |
| Citation completeness | En az bir geçerli atıflı önemli iddia / tüm önemli iddialar |
| Claim support rate | Atıf kümesiyle tamamen desteklenen iddia / tüm önemli iddialar, atıfsızlar dahil |
| Citation correctness | Tam destekli iddiaya tek başına yeterli veya birleşik destek için gerekli bağlar / tüm iddia–PMID bağları, geçersizler dahil |
| Numerical consistency | Değer, birim, grup, payda ve bağlamı doğrulanan sayısal önerme / tüm sayısal önermeler |
| Processing ve kullanım | Bilimsel taraması tamamlanan, doğrulanmış kanıt sağlayan, üretim paketine giren ve finalde atıf alan benzersiz PMID sayıları ayrı ayrı / 300 |
| Thematic coverage | Destekli iddia ile temsil edilen uygun tema / seçimden önce kilitli uygun temalar. Küçük temaları ayrıca göster. |
| Contradiction preservation | Her iki yönü ve belirsizliği doğru aktarılan önemli uyuşmazlık grubu / sentezden önce doğrulanmış önemli uyuşmazlık grupları |
| Omission / unsupported | Kaynaktan belirlenen ama atlanan birim / önceden işaretli birim. Desteksiz üretilen bulgu / incelenen üretilmiş bulgu. Çelişenleri ayrıca say. |

**Araştırmacı görünümü**

| Claim | PMID | Evidence sentence | Support label | Review note |
|---|---|---|---|---|
| Atomik iddia ve ID | Koddan | Birebir cümle + SID | supported / partially supported / unsupported / contradicted / not assessable | Grup, yön, eksik destek, düzeltme |

Bağ satırları ve birleşik iddia kararı ayrıdır. Otomatik kontrol, agent etiketi ve araştırmacı onayı ayrı sürümlenir. Kanıt yokluğu yanlışlık değildir. MiniCheck ancak ek bütçe ve pilotta sayı/negasyon hatalarını ayırabildiği gösterilirse önceliklendirme içindir. Varsayılan kapalı. Araştırmacı tüm önemli iddiaları yan yana denetler. Kısmi iddiayı daralt, desteklenmeyeni düzelt veya çıkar, bilimsel karşıt bulguyu koru. Yeniden denetim sonrası geçersiz, atıfsız, desteklenmeyen veya denetlenmemiş önemli iddia ve yanlış sayı sıfır. Kriz halinde daha kısa, doğrulanmış metin kullan. Sınırın altına düşerse teslimi başarılı gösterme.

### S7 — Koşullu B1 ve kapanış

B0 güvence altında ve A seçimleri kilitli olmalı. Ana performansı açmadan önce seed 6006 ve yıl kotaları 10/10/10/10 ile güçlü aile başına en çok bir PMID seç. Yıl içinde kaynak uzunluğu dilimlerinden dengeli al. Listeyi hash’le. G2 seed 23 gerçek dış test OOF’si tek aday, fold/split/PMID ve checkpoint bağı kontrol edilir. Eksikse başarılı tahminle ikame etme. Eksik çiftleri göster, yeterli ve doğrulanmış set yoksa ertele.

- **B1a.** Aynı 40’ın yazar ve OOF metninde aynı çıkarıcı, şema, prompt, decoding ve sabit B0 temaları. Değişen cümleler kendi SID alanında. B0 sonucunu yalnız ayarlar birebir aynıysa yeniden kullan. Yazar metninden kör tanımlı önemli birimlere göre yöntem/sonuç korunumu, atlama, yön/sayı kaybı, desteksiz ekleme ve doğrulanabilir kanıt bağı farklarını PMID bazında eşleştir. Tam metin gerektiğinde ikincil hakem, abstract’ta bulunmama etiketini silmez. Sentez kalitesi sonucu çıkarma.
- **B1b.** Süre yeterse iki bağımsız 40’lık sentezde aynı kaynak yuvaları, sıralama, tema, prompt, tavan ve doğrulama. OOF tarafında eksik bilgi yerine başka makale koyma. Atıf desteğini hem verilen metne hem gerçek yazar kanıtına karşı ayır. B0’ın 300’lük finali kontrol kolu olamaz. Yalnız burada son sentez kalitesi hakkında sınırlı karşılaştırma yapılabilir.

Kabul testi sahte in-fold ve yanlış seed reddi, aynı PMID/sıra ve config hash karşılaştırması. İkincil çalışma yetişmezse nedeni kaydedilir. Sonuç, manuel tablo ve kaynak eşlemesini B0 tesliminden ayır. B’den A’ya eğitim, HPO, decoding veya test seçimi geri beslemesi yok.

## Riskler ve açık kararlar

**Kaynak ve takvim.** L4 ~22,5 GiB, gözlenen 2,73 CU/saat. 20 CU yaklaşık 7,33 saat, 35 CU 12,82 saat. Ayrı B sayacı, ortak proje bakiyesi kontrolü. Plan 004’te 4096 giriş ve 150 çıkış, beam 4 için 27,7 sn ve 8,85 GB. Greedy ve batch aktarımı ölçülmedi. Pilot, yükleme, bekleme, tekrar, aktarım ve B1 dahil bağlı oturum süresini say. Yeni oturumu yalnız araştırmacı açar. A çalışırken GPU’ya müdahale edilmez.

| Varsayımsal etkin saniye / abstract | 300 kayıt | +2 saat pilot, yükleme, sentez ve aktarım ile CU |
|---|---|---|
| 20 | 1,67 sa | 10,01 |
| 45 | 3,75 sa | 15,70 |
| 90 | 7,50 sa | 25,94 |

Bunlar hız tahmini değil, duyarlılık senaryoları. Gerçek profil ısınma hariç toplam batch süresi / kayıt, üretilen padding hariç token/sn, p50 ve yavaş batch, peak allocated/reserved ve gerçek retry oranını kaydeder. Kalan saat = kalan kayıt × ölçülen etkin saniye × (1 + tekrar payı) / 3600 + ölçülen tema ve aktarım süreleri. Aynı tekrarı iki kez sayma. Yeni işten önce %25 zaman tamponu ve final kayıt payıyla kontrol et. 20 CU’da B1b ve ek kontrolleri yeniden değerlendir. 35 CU öngörülüyorsa önce B1b sonra B1a’yı bırak, doğrulanmış daha ucuz yola geç. Tavan aşımı için ayrı onay gerekir.

- 13 Aralık Pazar, onay sonrası CPU’da S0–S2, doğrulayıcı, tema sözlüğü, tablo, eşleme ve resume testleri. A’ya dokunma.
- 14 Pazartesi, ilk uygun araştırmacı penceresinde S3. Aynı notebook’ta güvenli checkpoint ile S4. Pilot bilimsel kontrolü olmadan toplu geçiş yok.
- 15 Salı, S4–S6, öncelik B0. CPU’da kıyas ve değerlendirme, araştırmacı akşam iddia denetimi. B1 yalnız rapor ve sunum tamponu korunuyorsa.
- 16 Çarşamba, yeni genişletme yok. 20–25 sayfalık rapor ve sunum için doğrulanmış sentez, kaynak ve sınırlılık tablosu. GPU penceresi kalmazsa aynı kanıt kurallarıyla CPU cümle seçimi ve araştırmacı yazımı olasılığını ayrıca değerlendir, bunu model üretimi diye sunma.

Araştırmacı A ile çakışmayacak ilk T4 veya L4 penceresini belirler. Öğretim üyesi konu onayı ayrıca izlenecek.

## Uygulama kanıtı

Hazırlık tabanı origin/main a5dad16. D-014 kontrolü, yedi yeni PDF, iki yayın özeti, iki DR9 ve iki kaynak hash doğrulaması. Yeni çalıştırıcı, inference, eğitim, Colab veya ana veri analizi yapılmadı. Bilimsel run ID yok. S0–S2 CPU teslimi tamamlandı. İlk teslim anında S3 bekleniyordu.

### S0–S2 teslimi · 13 Aralık

- Config `configs/plan006_task_b.json`. Özgün manifestte 300/10/7 ayrık, ana ve pilot dosyaları SHA-256 ile doğrulandı. 300 ana metin yerelde cümle ve ofsetlere ayrıldı. Sözlük + TF-IDF ağırlıklı ilk tema önerileri 74 genetik/mekanizma, 59 semptom, 55 tedavi, 29 hesaplama, 29 epidemiyoloji, 23 tanı, 18 rehabilitasyon, 9 ilerleme, 4 unknown. Bunlar geçici tarama etiketleri, bilimsel dağılım sonucu değildir. Çoklu adaylar korunuyor.
- B1 listesi [40 PMID](../../../results/plan006/task_b_b1_sample.json). Yıl içinde gövde kelime sayısı ve PMID sırası, on dilimden birer aile, seed 6006 ile SHA-256 sırası. Dört yılda onar, 40 ayrı güçlü aile. Sıralı PMID JSON dizisi hash’i `374a37fc2e037141e29def1127290f6780a36884e2d2d2456f7fa3ca59ec3ead`. G2/23 sabit, OOF okunmadı. B0:PMID, DEV:PMID ve ileride B1:PMID ayrımı zorunlu.
- [Ön değerlendirme](../../../configs/plan006_task_b_reference.json) yalnız özgün abstract’lardan 26 agent bulgusu. Birimlerin kanonik JSON hash’i `57be487449c7b53d34b20d1eae2f4c2f4e055530d3aad97c5a14a5b4cef5240b`. 10 secondary, 3 null/benzer, 3 subgroup, 2 negative, 2 uncertain etiketleri örtüşebilir. İnsan kararı boş. 26 üzerinden eksik birimler ve gerçekten oluşturulan bulgular üzerinden tam destek ayrı. Başarısız/boş makale tüm referanslarını kaçırmış sayılır, sıfır üretimde destek N/A. Fallback’i structured başarısına katma.
- Yeniden hazırlama `python -m src.task_b_data "../biomedical-literature-summarization"`. Git dışında `runs/plan006/task_b_main.jsonl`, `task_b_reference_review.csv` ve 33.670 baytlık `plan006-pilot-input.zip`. ZIP SHA-256 `ae585ff656c63f4cf4503a28290da52ef0622101c9036dbaf054bdb1335edf94`. Yalnız on DEV belgesi, ana metin ve referans birimleri yok. Ortak şema claim_rows ile nihai bağ denetimine hazır.
- [Tek notebook](../../../notebooks/006_task_b.ipynb). Drive MyDrive/biomedical-literature-summarization/artifacts/plan006/, RUN_ID plan006-b0-pilot-v1. Hücre 1–6. 1×10, ilk sekiz üzerinde 4×2 ve uygun bellekle 8×1. Başlangıç 512, hata veya kesilmede tek 768 tekrar. ID seçimine düşenleri ayrı izle. Bilimsel kontrol gerekirse IDS_ONLY ile aynı onda ayrı koşu. Ters sıra ve bileşim duyarlılığı üretilmiş kanıt paketleri gerektirdiğinden S5’e devredildi. S3’te ana kayıt çalıştırma yolu yok.
- 20 Görev B testi ve toplam 131 regresyon testi geçti. CPU testleri `python -B -m unittest discover -s tests`. Model veya tokenizer indirilmedi. Boş uv ortamı NumPy içermedi, çevrimdışı uv önbelleğinde Torch bulunmadı. Mevcut Python ortamı kullanıldı. CUDA, Drive FUSE kesintisi ve gerçek model cache’i Colab’da sınanacak. Tek yazıcı ve 60 dk kilit kuralı uygulanır. Bütçe sayacı açılışta 4 saate kadar rezerv ayırır, yarım kalan oturumda ihtiyatlı tutar. Araştırmacı gerçek bakiye ve boşta geçen süreyi kontrol eder. Hata dahil hücre 6 ile `plan006-pilot-share.zip`. İndirdikten sonra GPU bağlantısını kapat.

**14 Aralık, S3 erişim güncellemesi.** Araştırmacı L4 bulunamadığında T4 kullanımını onayladı. Tek boş T4 (≥14 GiB) veya L4 (≥20 GiB), FP16 hesaplama ve aynı NF4 model. CU_PER_HOUR gerçek oturumdan girilir. 2,73 yalnız önceki L4 ölçümüdür. Önce 10 tekli, aynı cihazda en az %15 bellek payı kalırsa 4 ve ardından 8. Opsiyonel OOM daha büyük denemeyi durdurur. Cihaz değişirse süreler ayrı raporlanır, farklı GPU ölçümlerine dayanarak batch büyütülmez. Bu güncelleme sırasında GPU koşusu bekleniyordu.

### 15 Aralık · S3 ilk koşu ve karar

**S4 kapalı.** Araştırmacı L4 koşusu `plan006-b0-pilot-v1`, commit `587378bb4d9bed2dd1c055229282b7a7a995d211`, özel ZIP SHA-256 `91cae3f4f0dd0974a82dcb98c070450b9a36ade0639a0c5946c5095215501be1`. Commit dosyaları, config, sabit Qwen revizyonu, prompt, şema ve on DEV kaydıyla yeniden hesaplanan kimlik `a87498655648653605c883c6d7b71c9d502a40af10c8f7086eb959ea0daf6231`. ZIP ve snapshot özetleri, 31/31 görev, 44 satır, PMID sırası ve doğrulayıcı sonuçları tutarlı. Prefix ve sol padding denetimi koşuda etkin. Token dizileri saklanmadı, gerçek kesintiden devam sınanmadı.

| Tur | Çağrı / satır | JSON / mekanik / EOS | saniye | çıktı token/s | tepe GiB ayrılan / rezerve |
|---|---:|---:|---:|---:|---:|
| Tekli 512 |10/10|7/1/7|245,44|15,95|5,46/6,72|
| Tekrar 768 |9/9|4/0/9|216,25|16,17|5,47/6,72|
| ID yedeği |9/9|2/2/9|13,98|14,10|5,44/6,71|
| Batch 4 |2/8|5/0/5|157,51|20,95|5,94/6,65|
| Batch 8 |1/8|5/0/5|93,10|35,45|6,69/7,22|

İlk sekiz tekli 207,31 s. İki profil de aynı sekiz metni birebir üretti, bilimsel paydaya eklenmedi. İlk tur 3/10 tavanda kesildi. Tekrarların beşinde Markdown, diğerlerinde alan hataları. 726,28 s inference, 349,55 s yükleme, toplam 1628,92 s × 2,73 CU/saat ≈ 1,235 CU. Gerçek fatura araştırmacıda.

**Agent denetimi.** Ön kayıttaki 26 birim sırası 1 tabanlı. Aşağıda yalnız mekanik kabulden geçen son paketlerde tam korunan birimler. Reddedilen ilk üretim gözlemleri tanı amaçlı. Tam destek için sonuçla birlikte belirtilen grup, yön, zaman ve sayısal bağın da kaynakta dayanağı olmalı. Eksik ayrıntı uydurma sayılmaz.

| PMID | Korunan / toplam | Kabul edilen yol ve birim | Kaynak kontrolü ve kayıp |
|---|---:|---|---|
|37941369|1/3|ID F01 S12 → 2|HADS aralığı 1’i kapsıyor. 22/36 ve benzer kullanım kayıp. İlk üretimde bakım yükü OR değeri kontrole bağlanmış, 24 hafta sonuçlara özgü değil.|
|37312046|0/3|—|S09’daki 120 varyant çağrısı S11’deki iki varyantın OR paydası değil. S10 belirsizliği eksik.|
|37547135|0/3|—|Kesildi. S08 eşleme öncesi/sonrası ilişki, S09 alt grup ve doğrusal olmayan ilişki için kanıt yokluğu ayrı.|
|36677744|0/2|—|S08 ROT öncesi tedavi, bağımsız iki kol gibi anlatılamaz. S12–14 kemirgen bulguları, sayısal alanda metin ve birleşik SID.|
|41618357|1/3|ID F01 S09/10/17 → 12|Sinek fenotipi korunuyor. S17 hipotez, S14 kurtarma ve S15 insan olgularının yerini tutmuyor. İlk üretimde hayvan alanı eksik ve çıktı kesik.|
|37373475|0/3|—|S06 farelerde sham karşılaştırması. S07 SNpc anlamlı, striatum anlamsız. Sayı alanında nitel metin.|
|37229140|0/2|—|S07 karşılıklılık, S08–09 konuşma öncesi yön. İlk yanıt sözcük üstünlüğünü belirtmedi, tema geçersiz.|
|38732120|0/2|—|Kesildi. S06 erken sıçan tedavisi kaybı azalttı. S08 sinaptozom önleme bulgusu ayrı. S07 geç tedavi daha zayıf.|
|39337061|0/2|—|S10 F1 değerleri doğru fakat bulgu S09/11’e bağlandı. Tanı bir araştırma alanı etiketi yerine kullanıldı.|
|41811427|1/3|structured F01 S11/14 → 24|S05 popülasyon, S11 uyum. F02 S15 ayrışma destekli, S12 daha düşük korelasyon negatif işaret kanıtı değil. S13 ICC kayıp.|

İlk JSON 7/10 FAIL. Tek düzeltme sonrası structured 1/10 FAIL. Yedekle 3/10, gerekçeli boş 0, başarısız 7. ID geçerliliği PASS (4/4 F, 7/7 S). Structured koruma 1/26 FAIL, tam destek 1/2 FAIL, kısmi 1/2, destek yok 0/2, çelişen 0/2. Tek sayısal alanın iki değeri de S11 ile uyumlu, bağlam S05 ile doğrulandı. Kritik yön 1/2 FAIL. Alıntı yedekleriyle birlikte 3/26 koruma, 23/26 kayıp, 3/4 tam ve 1/4 kısmi destek. Sözlü bulgu düzeyinde 4/4 kaynak bağlantısı ilgili, yön dahil 3/4 yeterli. Sadece ilgili olmak atıf yeterliliği sağlamaz. İkincil 1/10, null 0/3, alt grup 0/3, negatif 0/2 (örtüşen etiketler). İnsan anotasyonu yok.

İlk ham geçerli JSON’lardaki 11 bulguyu da ayrı inceledik. Tüm alanları ve gösterilen sonuç cümlelerini birlikte değerlendirince 37229140 iki bulgu ve 41811427 F01 tam, kalan sekiz kısmi. 37941369 zaman ve grup, 37312046 payda ve tüm çağrıların en iyi pipeline’a bağlanması riski, 36677744 karşılaştırıcı, 37373475 bölge ve anlamlılık ayrımı, 39337061 sayısal bağlantı, 41811427 yön. Bu tanısal okuma kabul hesabına eklenmez. Temalar henüz aday (ör. 39337061’de hesaplama eksik). Çelişki, sıra, sentez ve nihai atıf deneyi yapılmadı.

**C seçeneği.** Sadece yedi sondaki Markdown kapanışını çıkarınca dokuz yedekte ön kayıt SID kümelerinin 17/23’ü tam bulunuyor. Bu sonradan yapılan erişim kontrolü, kabul veya bilimsel destek skoru değildir. 1–3 grup sınırı korunuyor. Seçilen cümleler ve komşu bağlam ayrı, özgün bulgu ve hipotez ayrı incelenecek. Aynı on DEV ve aynı 26 birimle `plan006-b0-ids-v2`, IDS_ONLY açık, gerçek önceki CU en az 1,24 olarak girilir. Katı JSON payına biçim onarımı girmez. Tekli 512, geçersizse bir 768 tekrar, güvenli bellekte 4/8 karşılaştırma. Aynı eşikler, en az 21/26 ve bilimsel inceleme zorunlu. `plan006-ids-share.zip` değerlendirilmeden S4 yok.

L4 için planlama varsayımı 5 s/makale ve %25 tekrar, 350 s yükleme, 600 s I/O, 6 × 60 s sentez, 900 s pilot. 4085 s, ek %25 ile 5106 s ≈ 3,87 CU, öncekiyle ≈ 5,11 CU. Yeni oturum yüklemeleri ayrıca. B1a varsa eş orijinal koşul yeniden kullanılabilirse 40 ek metin, B1b 12 varsayımsal sentez çağrısı. Tekrar oranı, benzersiz cümle oranı, EOS/tavan, sembol kaybı ve eksik bulgular çift bazında raporlanacak. B1 başlamadı.

### 15 Aralık · S3 cümle seçimi v2

**S4 kapalı.** `ce9816d13fdb6b7878758c824eaf0012c09a2a04`, `plan006-b0-ids-v2`. Özel ZIP SHA-256 `444c96dcb2d75653321e6f0c608ca56b1e8791e938e37460b0fe1aa5ca59e883`, yeniden hesaplanan koşu kimliği `7f1cc37f2bee7adbd0f5db57379ce22b5c403e544f9a816918254a64fcfd521a`. Aynı model revizyonu, paket, 10 DEV kaynağı, 26 ön kayıt ve v1 ZIP hash’i doğrulandı. 300/10/7 ve aile ayrımı korundu. Arşiv, PMID sırası, snapshot ve validasyon tekrarları tutarlı. Gerçek resume sınanmadı.

| L4, 2,73 CU/saat | Çağrı / satır | Katı JSON / mekanik / EOS | s | token/s | GiB allocated / reserved |
|---|---:|---:|---:|---:|---:|
| Tekli 512 |10/10|1/5/10|23,99|13,96|5,45/6,71|
| Tekrar 768 |5/5|0/1/4|59,37|15,55|5,45/6,72|
| Batch 4 |2/8|1/3/8|16,28|16,70|5,89/6,65|
| Batch 8 |1/8|1/3/8|10,44|26,05|6,59/6,92|

İlk sekiz tekli 19,63 s. Her iki profilde 7/8 ham yanıt aynı. 37229140 ek boş dizi ile bozuldu. ID dizileri 8/8 aynı, profil puana katılmadı. 37312046 tekrarında 48,73 s süren tekrarlı ek 768 tavanına ulaştı. 18 çağrı, 31 satır, 110,09 s üretim, 388,47 s yükleme, 605,69 s oturum, tahmini 0,459 CU, kümülatif sayaç 1,699 CU.

**Agent incelemesi.** İlk tekli ve gerektiğinde tek tekrar. Geçersizde bütün birimler kayıp. SID kapsamı, birimin ön kayıtlı tüm cümlelerinin seçilmesi. Tam koruma, ayrıca önceden kaydedilmiş grup/model, karşılaştırma, yön, belirsizlik ve sayıların seçilen pasajda yorumlanabilmesi. Kısaltma açılımı ve komşular ayrı inceleme yardımı. Kendiliğinden destek veya insan kararı yok.

| PMID | Seçilen S / toplam cümle | SID birimi | Tam birim | Bağlam denetimi |
|---|---|---:|---:|---|
|37941369|— /15|0/3|0|Bozuk kapanış ve çift nesne. Tamamlama yok.|
|37312046|— /13|0/3|0|Bozuk son, tekrarda kesildi.|
|37547135|08,09 /11|3/3|2|8–9 alt grup ve doğrusal olmayan ilişki için kanıt yokluğu. 7 için S10 yaş verir, ABD kapsamı S01’de.|
|36677744|12–14 /15|2/2|0|10–11 antioksidan ve nöronal etki mevcut. Rotenonlu kemirgen bilgisi S07’de.|
|41618357|— /18|0/3|0|JSON sonrası noktalı virgül. İnsan olgularına ait S15 eksik.|
|37373475|06–08 /10|3/3|3|15–17 fare/sham, SNpc ve striatum ayrımı korunuyor. S08 ek sonuç.|
|37229140|05–09 /10|2/2|2|18–19 S05 görev bağlamı, S08 olmadan S09’daki gönderim eksik. S06 yöntem ayrıntısı bu birimler için gereksiz.|
|38732120|06–07 /9|2/2|0|20–21 doğru doz ve zaman karşılaştırması, erkek sıçan bilgisi S04’te. S08 farklı sistem.|
|39337061|09–11 /14|2/2|2|22–23 S10 iki doğru F1. S09 karşılaştırma, S11 olasılık yorumu. Klinik doğrulama sayılmaz.|
|41811427|— /16|0/3|0|Tekrarda ek noktalı virgül. Güvenilirlik S13 yok.|

- **FAIL** ham JSON 1/10, **FAIL** tek tekrar sonunda izlenebilir 6/10 (beşinde izinli Markdown onarımı), **PASS** kabul edilen ID 7/7 grup ve 18/18 SID. Gerekçeli boş 0/10.
- **FAIL** önemli bulgu 9/26, kayıp 17/26. Sonuç cümlesi erişimi 14/26, kayıp 12/26. Her seçime soldan ve sağdan birer komşu eklemek iki sayıyı da değiştirmedi. Tam / SID / toplam sırasıyla ikincil 2/4/10, null 2/2/3, alt grup 3/3/3, negatif 0/1/2. Etiketler örtüşür.
- **FAIL** yedek mimaride tek başına yeterli kanıt paketi 4/7. 37547135 F01, 36677744 F01 ve 38732120 F01 kapsamı eksik. Üretilmiş serbest iddia desteği N/A (0 iddia). **PASS** aktarılan sayı/yön/grupta gözlenen kritik değişiklik 0/7. Eksik popülasyonlar tam destek almaz ve çözülmeden senteze giremez.
- Tekil seçim 18/131, geçerli alt kümede 18/69 cümle. Unicode `\w+|[^\w\s]` sözcük/noktalama sayımı 517/3498, geçerli alt kümede 517/1935. Komşulu 30/131 ve 810/3498. Qwen kaynak tokenları v2’de ayrı kaydedilmedi. En yüksek seçim 5/10 cümle. Ön kayıt SID’leri 12, yardımcı 2 (37229140 S05, 39337061 S09), ek sonuç 2 (36677744 S13, 37373475 S08), yöntem ayrıntısı 1, yorum 1 (39337061 S11).
- V1 structured üretilmiş bulgu aktarımı 1/26, alıntı yedekleri dahil 3/26. Yalnız ortak dokuzda kabul edilen ID sonuçlarının SID kapsamı v1 2/23, v2 14/23. V1 kapanış temizliğiyle 17/23. V2 ilk ham yanıtlardan yalnız S kodlarını okuyunca aynı dokuzda 21/23, tümünde 23/26. Bunlar hata tanısı, geçerli kayıt veya bilimsel başarı sayılmaz.

**En küçük düzeltme.** Sadece aynı on pilotta JSON yapısı ile yerel ID seçeneklerini üretim sırasında sınırla. Boş liste mümkün, başarısız sayılır. Grup için gereken yöntem cümlesini iste. Kaynak ve seçimin Qwen tokenlarını ayrı kaydet. `plan006-b0-ids-v3`, `plan006-ids-v3-share.zip`, aynı input, önceki CU en az 1,70. Tekli 512, geçersizse tek 768, koşullu 4/8. Sözdizimi garantisi bilimsel başarı değildir. Aynı eşikler, yeni GPU ve agent doğrulaması gerekli. Yetersizse plandaki araştırmacı kontrollü cümle seçimine geç. S4/S5 başlatılmadı.

V2 hızlarıyla 300 kayıt ilk geçiş 6,5–12 dk, tekli tekrar yükü dahil 41,7 dk. Bir yükleme ve gözlenen üretim dışı süre bir kez eklenince yaklaşık 50 dk, %25 payla 62,4 dk / 2,84 CU. Veri kalitesi ve kısıtlı üretim hızı v3’te yeniden ölçülmeli. Sentez bu ölçümün dışında.

### 16 Aralık · S3 V3 değerlendirmesi

**Bilimsel kabul başarısız. S4 kapalı, mimari karar araştırmacıda.** Aynı 10 DEV özeti geliştirmede üç kez kullanıldı. Ölçümler bağımsız genelleme kanıtı veya insan uzman anotasyonu değildir. Yalnız tekli koşular bilimsel paydada.

- V3 `53a358246f3a62b67900857bbdc4dc1276bd4f3e`, ZIP SHA-256 `6e8c2ffdbf90cb653eec4eb8e6653b7afa15a718f022da55dc3aaf2313963093`, birleşik kimlik `8c02c440fbb0d53a50a20288a603cc2e69fe937b7560ade34e233635fe4f0aab`. Commit blob’ları, config, task_b.ids.v3, prompt ve kaynaklardan tekrar hesaplandı. 26/26 chat prompt hash’i, 13 snapshot, state, rapor, PMID sırası, özgün pilot kaynakları/ofsetler, 26 ön kayıt, 300/10/7 ayrımı, V1/V2 ZIP özetleri doğrulandı.
- Qwen2.5-7B-Instruct NF4 `a09a35458c702b33eeacc393d103063234e8bc28`. Model ve tokenizer dosya hash’leri üç koşuda aynı. Sabit kodun ID yolunda prefix_allowed_tokens_fn zorunlu. 26/26 JSON, şema ve EOS, 103/103 geçerli SID bağı. Retry, kesilme, boş yanıt ve aynı yanıt içinde yinelenmiş ID yok. Ham token başına maske izi kaydedilmedi.
- L4 tekli 10×1 27,06 s (14,04 token/s, 5,45/6,71 GiB allocated/reserved), 2×4 15,74 s (19,44, 5,90/6,65), 1×8 11,27 s (27,14, 6,62/6,92). Ortak sekiz tekli 21,99 s. Batch 4 ve 8 her biri 8/8 aynı ham yanıt. Toplam inference 54,07 s, yükleme 293,75 s, oturum 1272,13 s, 2,73 CU/saat ile 0,965 CU. Sayaç 2,665/35. V3 varsayımsal 300 kayıt batch 8 ile salt inference 423 s, bir yükleme ve gözlenen diğer oturum süresi bir kez eklendiğinde %25 payla 34,2 dk / 1,56 CU. Sentez ve manuel inceleme hariç.

| Ana tekli ölçüm | V1 | V2 | V3 |
|---|---:|---:|---:|
| İlk katı JSON /10 |7|1|10|
| İlk katı JSON + şema /10 |1|1|10|
| İlk mekanik /10 (izinli onarım dahil) |1|5|10|
| Bir tekrar sonu /10 |1 (ID yedeğiyle 3)|6|10|
| Geçerli F ve S / kabul edilen |4/4, 7/7|7/7, 18/18|29/29, 39/39|
| Sonuç SID erişimi /26 |3|14|23|
| Tam /26 |3|9|17|
| Tam destek / grup |3/4|4/7|13/29|
| Kritik değişiklik |1|0|0|
| Cümle /131 |7|18|39|
| Sözcük ve noktalama /3498 |239|517|1199|
| İlk s/kayıt |24,54|2,40|2,71|
| Toplam üretim s / oturum CU |726,28 / 1,235|110,09 / 0,459|54,07 / 0,965|

V1 kabul sonrası değerleri yedek dahil. Salt structured tam aktarım 1/26 ve destek 1/2. Üretilen iddia ve orijinal kanıt grubu farklı ölçüm nesneleri. V2 ham 23/26 tanısaldı. V3 prompt ve decoding birlikte değişti. Nedensel ayrıştırma yapılamaz. Saf Qwen token V3 1520/4347 (%35,0), önceki koşularda yok. Tam abstract seçimi 0/10, en yüksek 37229140 8/10 cümle ve 255/311 token.

**Agent denetimi.** Birim numarası sabit REF sırası. Tam birim aynı PMID’nin seçilen pasajları birlikte okunduğunda ön kayıttaki sonuç, grup, yön, varsa değer, zaman ve belirsizliği koruyor. Kısmi birimler sonuç cümlesine ulaşıyor fakat belirtilen bağlam eksik. Ayrı grup ölçümünde her F kendi başına orijinal çalışmanın kullanılabilir sonucu olmalı. Salt arka plan, yorum ve öneriye kredi yok. Eksik bağlam yanlış değer üretimi sayılmaz.

| PMID | Tam | Kısmi | Eksik | Tek başına yeterli F | Kanıt ve sınırlılık |
|---|---|---|---|---|---|
|37941369|2,3|–|1|01,02|S12 HADS OR 2,06 ve geniş aralık, S13 gruplar benzer. S10 22/36 yok. S14 yorum.|
|37312046|4,5|6|–|01,02|S09 115/120 çağrı, S10 11/13 belirsiz. S11 iki varyant OR 4,11, Norveç S05 eksik.|
|37547135|8,9|7|–|02|S08 eşleme öncesi/sonrası pozitif ilişki, ABD ve yaş S01 eksik. S09 alt grup farkı ve doğrusal olmayan ilişki için kanıt yokluğu ayrı.|
|36677744|–|10,11|–|–|S12–14 myrcene savunma ve nöron kaybı sonuçları. S07 rotenon kemirgen modeli yok. S15 tedavi olasılığı.|
|41618357|12,13|–|14|01|S10 sinek bağlamı S14 kurtarmasını açıklıyor. F02 tek başına modeli belirtmiyor. S17 hipotez, S15 insan olguları yok.|
|37373475|15–17|–|–|01|S06–08 fare/sham, SNpc anlamlı ve striatum anlamsız. S09 yorum, S10 klinik araştırma ihtiyacı.|
|37229140|18,19|–|–|01|S05 görev, S07 karşılıklılık, S08–09 yön ve sözcük üstünlüğü. S01–03 arka plan.|
|38732120|–|20,21|–|03|S06–07 0,1 mg/kg erken ve geç ayrımı doğru, S04 erkek sıçan yok. S08 ayrı sinaptozom sonucu.|
|39337061|22,23|–|–|01|S10 konuşma %95,74 ve yazı %96,72 F1. S11 ve S14 yorum ve doğrulama ihtiyacı.|
|41811427|24,25|–|26|01,02,03|S11 uyum, S12 daha zayıf korelasyon, negatif işaret çıkarılamaz. S15 ayrışma destekli ama tekrarlı. S13 ICC yok.|

PASS ilk JSON 10/10, izlenebilir 10/10, F 29/29 ve S 39/39, gözlenen kritik sayı/grup/yön değişikliği 0/29. FAIL 17/26 tam (<21), 13/29 grup (<%90). Tam kayıp 9/26 (6 kısmi, 3 eksik), SID kaybı 3/26. Teknik redden kayıp 0. Tam / SID / toplam ikincil 6/8/10, null 3/3/3, negatif 1/2/2, alt grup 3/3/3. Dokuz makale üç grup üretti. Kısıtlar boş listeye izin veriyor. Gereksiz seçim gözlendi, zorlandığı gösterilemedi. Serbest üretilen iddia doğruluğu N/A.

**Sonradan yapılan CPU karşılaştırması.** Yalnız pilot belleğinde, referanslar seçim bittikten sonra değerlendirildi. A seçime yöntem/tasarım/katılımcı bölümlerini ve popülasyon, kohort, kontrol, insan, hayvan veya hücre belirten cümleleri ekledi. C aynı bağlamla Results/Findings/Outcomes alanlarını aldı. JATS etiketleri ve satır başı bölüm başlıkları kullanıldı. Açık sonuç sınırı yoksa bütün abstract korundu. B, C ile V3 birleşimi. D tüm cümleler. Tekil kaynak sırası, V2 ile aynı Unicode sözcük/noktalama sayımı.

| Seçenek | Cümle | Birim /3498 | Tam erişim | Tam abstract |
|---|---:|---:|---:|---:|
|A|79|2285|24/26|0|
|B|113|3105|26/26|5|
|C|110|3028|26/26|5|
|D|131|3498|26/26|10|

A’da 14 ve 26 yok. B ek GPU gerektiriyor ve C üstünde erişim kazancı göstermedi. Öneri C, gerektiğinde D ve tam kaynaktan doğrulama. Qwen’i yalnız dengeli tema paketlerinden sentez için kullanmayı değerlendir. Bunlar kaynak erişimi ölçümleri. Bilimsel grup desteği, gerçek sentez ve atıf doğruluğu henüz gösterilmedi. Eşikler ve V3 başarısızlığı korunuyor. Mimari onayı öncesi uygulama, ana koşu ve yeni notebook yok.

### 16 Aralık · Onaylanan B0 mimarisi ve S4 teslimi

**Full-Abstract Evidence-Grounded Thematic Synthesis** önceki S4–S6 çıkarım tasarımının yerini aldı. S3 değerlendirmesi tamamlandı, V3 bilimsel kapıdan geçmedi. Araştırmacı tam abstract kullanımını onayladı. Aynı 10 geliştirme makalesinde üç tur, uzman anotasyonu yok. Bağlam gereksinimi birimler arasında eşit değildi. Örneğin Norveç ve erkek sıçan bağlamları aranırken ParkinsonNet F1 için kohort büyüklüğü şart değildi. ID ile kopyada kritik metin değişikliğinin sıfır olması sınırlı bilgi taşır. 16 yetersiz V3 grubunda bağlam ve arka plan/yorum ayrımı yoruma açıktır. Yaklaşık 7/9 ayrımı ve 20/29 karşıolgusal tahmini ölçülmüş başarı sayılmadı. Prompt ve decoding birlikte değişti. Pilotların hiçbiri nihai sentez performansı kanıtı değildir. `python -m src.task_b_posthoc` yalnız pilotta A–D erişim sayılarını yeniden üretir.

**S4 tamamlandı.** `python -m src.task_b_cards ../biomedical-literature-summarization` dondurulmuş kaynak dosyasını salt okunur kullanır. 300 ana kayıt, 293 aile, 73.439 boşluk ayrımlı kelime, 3.269 cümle. 118 etiketli yöntem ve sonuç, 21 satır içi başlıklı, 158 yapılandırılmamış ve 3 diğer. 161 sayısı varsayımsal fallback, gerçekte 300 tam abstract korundu. 300/10/7, SHA, özgün bölüm, ofset ve cümle doğrulaması geçti. İki üretimde aynı 327.553 baytlık özel `runs/plan006/plan006-b0-input.zip`, SHA-256 `dd77ec6ded3686d90a4867493b8c6c01b9bb0e9a01c10998c8af8df50cc63e77`. Her kartta özgün bölümler, cümleler ve bölüm içi karakter aralıkları, dosya/satır/abstract özetleri, aile, yıl ve geçici sınıflar var.

Başlık ağırlıklı terim puanları, ikincil eşik max(4, birincil puanın %55’i), en çok iki ikincil. 221 tek, 65 çift, 14 üçlü (önce 197 üçlü). En sık ortaklıklar semptom/tedavi 11, semptom/rehabilitasyon 10, hesaplama/tanı 9, mekanizma/tedavi 9, semptom/ilerleme 9. TF-IDF + küresel KMeans, k=ceil(n/16), seed 6006 ve uzak merkez başlangıcı. Terimler ve merkez başlıkları gözle kontrol edildi. Bazı kümeler heterojen, karşılaştırılabilirlik garantisi yok. 6006/QC hash sırasıyla 20 başlık ve sonuç ifadesi tarandı. 38748304 tedavi ve görüntüleme kesişimi, 36986543 bilinmeyen sistem. İlk eşleşmeyen greft ve kök hücre çalışmalarından sonra genel sözlüğe ilgili terimler eklendi. Doğrulanmış etiket veya doğruluk skoru yok.

| Birincil tema | N | Alt küme boyları | 2023/24/25/26 | İnsan/hayvan/hücre/hesaplama/karma/belirsiz |
|---|---:|---|---|---|
| Genetik ve moleküler mekanizmalar |102|24,15,23,14,7,16,3|23/28/23/28|24/21/4/3/38/12|
| Biyobelirteç ve tanı |27|11,16|3/8/7/9|18/0/0/1/8/0|
| Görüntüleme ve hesaplama |17|13,4|3/3/6/5|9/1/0/1/5/1|
| Semptomlar |70|24,15,11,16,4|23/14/15/18|53/7/0/0/10/0|
| İlerleme ve prognoz |9|9|2/4/2/1|9/0/0/0/0/0|
| Tedavi |42|12,19,11|15/10/8/9|34/0/0/0/5/3|
| Rehabilitasyon ve yaşam kalitesi |17|11,6|5/2/7/3|16/0/0/0/1/0|
| Epidemiyoloji ve risk |16|16|1/2/7/6|13/0/0/0/0/3|

`runs/plan006/task_b_distribution.json` oranlar ve merkez terimlerini içerir. Yıl paydaları 75/71/75/79. Epidemiyoloji payları %1,33 / 2,82 / 9,33 / 7,59. 2026 8 Kasım’a kadar, yıl tabakalı, OA ve lisans seçilimli. Küresel artış veya konsensüs çıkarılamaz. 56 null ve 189 belirsizlik sinyali. `task_b_classification_review.csv` 121 tekil kayıt (45 tema, 86 sistem, 10 kesişim). `task_b_pairs.csv` aynı tema ve sistem, farklı aile, kosinüs ≥0,13 ile 183 ön aday. Örneğin 38233432 ve 39283636 hava kirliliği için karşılaştırma adayı. 39759396 ve 36944760 yürüyüş donmasıyla ilişkili olsa da fizyolojik korelasyon ve müdahale ayrı. Tersi yön ve anlamsızlık ayrımı, popülasyon, müdahale, kıyas, ölçüm zamanı ve outcome incelemesi olmadan çelişki etiketi yok.

**S5 koşu öncesi tahmini.** `notebooks/006_task_b_synthesis.ipynb`, `configs/plan006_task_b_synthesis.json`, `src/task_b_synthesis.py`. Tek L4, mevcut NF4 cache zorunlu, önceki 2,665 CU veya gerçek yüksek değer, 35 CU tavan. 300 işlendi/sınıflandı/istatistiğe katıldı, B0 ana GPU sunumu 0, destek ve nihai atıf henüz N/A. Tüm makaleler bir ana pakete atanır. Aile kodları, yıllar ve yerel ID’ler sabit. Alt kümelerde merkeziyet ve aile/sistem/yıl/null çeşitliliği. Pilot uzunluk oranıyla yaklaşık 120.495 kaynak tokenı. 90/200/300 senaryosu tahmini 8/12/19 paket. Colab gerçek chat ve tekrar prompt’larını ölçer, en fazla 9600 girdi + 512 çıktı. 300 koşusu en uzun gerçek paketle başlar, OOM’da böl, başarısız tekili sakla. Kesme yok. İlk yanıt ve tek onarım ayrı. Uygun ilk küçük paketin ters sırası ayrıca saklanır. Azınlık çıkarma ve B1 ertelendi.

**S6 ön kayıt.** Ham satırlar taslak, iddiaları atomik ayır. `task_b_review.html` yerel bağlantı, tam kanıt, uyarı ve ayrı araştırmacı JSON dışa aktarımı. `src/task_b_review.py` içindeki adjudicate düzenlenmiş yerel ID’li satırları ayrı değerlendirir. Agent ve araştırmacı kararlarını ayrı geçir. Değişen iddia yeniden değerlendirilir. Geçerli PMID ve önemli iddialarda bağlantı %100, çözümlenmemiş kritik sayı/grup/yön/klinik kapsam hatası 0, her bağlantı ve iddia destekli olmalı. Eksikse düzelt veya kaldır. Metriklerde boş payda N/A, bekleyenleri ayrıca raporla. Destek, bağlam, sayı ve karşılaştırma oranları değerlendirilebilir iddialarda, atıf doğruluğu tekil bağlarda. Null/çelişki korunumu önceden doğrulanan karşılaştırılabilir vakalara göre. Otomatik uyarıların temiz olması bilimsel kabul sağlamaz.

Beş bölüm için yaklaşık 165/145/145/135/120 kelime ve kısa giriş/sınırlılıklar. İngilizce 700–850 hedef, 500–1000 zorunlu, ≥3 başlık. Ham çıktılar korunur. Her önemli ifade, sayı ve çoklu kaynağın ortak yeterliliği özgün cümlelerden incelenir. En az 200 gerçek kaynak katkısı izlenmeden uyum varsayma. Yıl/tema istatistikleri için Python sayımları ve dayanak PMID kümeleri kullanılacak. Korpus boşluğu ile dünya literatüründeki boşluğu ayır. Yeni model özeti turu yok.

## 16 Aralık · S5 gerçek koşu ve S6 araştırmacı taslağı

`plan006-b0-synthesis-v1` · 5ae2b5fd407ef081facff62fd849d60ac11e8b93 · B0 ZIP SHA-256 c05d6c698805b85c7c0dccd722f41864b89e5872888b4d75fa434fb88ba75829. Üç önceki paylaşımın hash değerleri korundu. Yerel paketlerle `python -B -m src.task_b_delivery` çalıştırılır. Girdiler değişirse manuel etiketler taşınmaz. Çıktılar yalnız `runs/plan006/b0-delivery/` içinde. 16 dosyanın iki üretimi özdeş. Önce ham denetim kaydedildi. Bilimsel puanlar agent okumasıdır. İnsan alanları boş.

Araştırmacının L4 koşusu Qwen2.5-7B-Instruct NF4, greedy, beam 1, ceza 1,05, 512 yeni token. Kaydedilen varsayılan sampling ayarını generate çağrısı geçersiz kılıyor. Gerçek 116.998 abstract tokenı, 90/200/300 için 8/13/20 paket. İlk tur 155.918 girdi ve 3.323 çıktı, 263,81 s. Onarım 131.208 ve 1.796, 157,78 s. Ters sıra 2.850 ve 105, 7,56 s. En büyük girdi 9.579. 37 EOS, kesme ve OOM yok. Yükleme 403,22 s, kayıtlı oturum 1.054,35 s, 2,73 CU/saat ile 0,800 CU. Sayaç 2,665 ile başladı, toplam 3,465. Pilotların yuvarlak toplamı 2,659. ZIP dışa aktarma gecikmesi aktif süre sayılmadı. Token sayıları GPU kayıtlarından, metin ve chat hash’leri CPU’da doğrulandı.

300/300 tek ana paket, 251 kayıt tekrar sunuldu. Mekanik geçiş önce 4/20, sonra 9/20 (119 makale). 11 geçemeyen paketin metni de korundu. 36 ana yanıtta 62 makale (61 aile) anıldı, 51’i cümle adresli, 30’u katı biçimde. 55 makalede en az bir önerme kendi abstract’ında tam destekli. Bu sayılar 200 ayrı bilimsel katkı kanıtlamaz. 300 gerçek girdi ve 300 kayıtlık tema analizi kanıtlandı. 25 işaretli anılan kaydın kapsamı ayrı sütunda. Tema ve sistem etiketleri otomatik, doğruluk tahmini yok.

| Aşama | Tam | Kısmi | Çelişen | Desteksiz | Belirsiz |
|---|---:|---:|---:|---:|---:|
| İlk |74|24|7|1|3|
| Onarım |50|13|1|1|0|
| V1 son yanıtlar |68|18|3|2|0|
| Ters |3|0|2|1|0|

V0 tüm çağrıları saklar. V1 son ana yanıtları mekanik birleştirir, yalnız katı adresleri dönüştürür. Tekrarlar bağımsız örnek değildir. `task_b_grades.txt` satırları ada göre sıralı denemelerdir. Her birim kaynak kartı, abstract düzeyinde F/P/C/U/N, katkı veren özgün cümle son eki ve kısa odak içerir. +/− nicel bağlam kararı, ~ null. İlişkili sonuçlar bazen birlikte kodlandı. Kaynak belirtilmemişse başarı yok. Katı kapsam aynı önerme kaynağının pakette tam köşeli etiketi, tanısal çözümleme parantez ve birleşik adresleri de tanır. Katkı bir cümle adresinin kendi yanıtındaki en az bir önermeye katkısıdır. Bağlam göstergesi tam abstract desteği ve en az bir katkılı cümle gerektirir, tek başına yeterlilik kanıtlamaz. Bunlar ALCE uyarlamalarıdır. Geçerli adres yön hatasını engellemedi (37700815). 38002546 için iki p değeri yüzde iyileşmeye dönüştü. 42939585 için striatal bulgu yanlış bölgeye taşındı. 37509570 için Alzheimer ilişkisi Parkinson’a aktarıldı. Kopya uyarısı iki çağrıda, tüm girdilerde en uzun birebir dizi 21 sözcük.

Sonradan seçilen dört null örneği PRKN, semptomatik tedavi, donma ve engel geçişidir. İlk turda 4/4 anıldı, son yanıtlarda 3/4, V2’de 2/4. Örnek seçimi yanlı olabilir. 183 adaydan altı çift hedefli incelendi. NO2 ve sistemik inflamasyon indeksinde yön uyumu, ayrı karşılaştırıcılar veya ölçümler nedeniyle diğerlerinde sınırlılık. Doğrulanmış doğrudan çelişki paydası yok. Ham metinde ortak soruyu iki çalışmanın bulguları ve tasarımları üzerinden açıkça yanıtlayan paket saptanmadı. Konuşma modelleri yan yana, yürüyüş sonuçları farklı sonlanımlarla karşılaştırıldı. Tek ters sıra deneyinde aynı beş kaynaktan 4 ve 2 kullanıldı, kesişim 2/4. İlk sıra 7/9, ters 3/6 tam destek. Ters sırada 41055897 yönü değişti. Nedensellik ve genelleme yok.

V2 agent düzenlemesidir. 18 kanıt bloğu, 8 karşılaştırma, 24 PMID, 24 aile. 41346381 ve 38233432 aynı girdiden agent tarafından eklendi. Diğer bloklarda da ek bağlam, null sonuçlar ve yorumlar var. Açılış ve sonuç agent yazımıdır. Korpus sayımları ayrı veri kaydıdır. Düzenleme haritası kaynak denemeleri ve dayanak cümlelerini bağlar. V2 puanları yalnız sabit taslak için manuel agent kararlarıdır, otomatik doğruluk veya model kazanımı değildir. Araştırmacı HTML kararlarını JSON olarak ayrıca saklayacak. Görev A’da olduğu gibi girişte erişim doğru aktarıma yetmiyor. B1 uygulanmadığından üretilmiş abstract etkisi bilinmiyor.

## Kapanış

B0 koşulları, hata ve kapsam sayıları, gerçek CU, kullanılan sürümler, manuel denetim ve varsa B1 sonuçları burada kaydedilecek. Plan 005 main’e girdikten sonra ayrı entegrasyon talimatıyla ortak kimlikler atanacak. Geçici referans ve çakışma kontrolünden sonra araştırmacı kapanış ve merge kararı alınacak.

## B0-v2 ve B0-v3 · üretim öncesi kilit, 16 Aralık 2026

B0-v1 ana deney. Dosya sürümleri ham çağrılar, son denemelerin mekanik birleşimi ve 792 kelimelik agent düzenlemesi. Extraction pilotları ayrı. B0-v1 çıktıları görüldükten sonra onaylanan iki keşifsel deney, bilimsel kör doğrulama veya yeni ana deney sayılmaz. B1 ertelendi.

### B0-v1 düzeltme kaydı

300 özgün abstract, 20 paket, 37 çağrı. İlk 109 önermede 74 makale desteği, 45 tam makale desteği ve katkılı bağlantı. 65 onarımda 50 ve 32, 6 ters sıra önermesinde 3 ve 1. Son 91 önermede 68/91 (%74,73) ve 45/91 (%49,45). İkinci ölçü, atıf cümlesinin tek başına tam destek verdiği anlamına gelmez. Katı biçim, gerçek kaynak, anlamsal yeterlilik ve paket kabulü ayrı. 9/20 son mekanik geçiş. 105 cümlede (65 ilk, 38 tekrar, 2 ters) iki farklı makale kimliği birlikte 0. Sekiz “In contrast” kullanımı (00 ilk, 11 iki deneme, 12 iki deneme, 13 onarım, 15 ilk, 16 onarım) ortak bir karşıt bulgu göstermedi. Örneğin dans ve anestezi ilişkisiz, iki ses sistemi ise farklı ölçütler kullanıyor. Bağlaç tek başına karşılaştırma değildir.

- P054 37700815 main07-0 S09/11/14 iki taraf ters. P045 37509570 main14-0 S06/07 antihipertansif ilişki Alzheimer için, PD için kaynak yok. Geçerli ID bilimsel hata ile birlikte bulunabilir.
- P101 38656628 main17-0/1 S08/09 tüm gruplardaki görev farkı PD'ye özgü alan bozukluğunu göstermez. Benzerlik ifadesi etkilenme derecesini gizler. Son yanıttaki görev sırası korunuyor, PD'ye özgü yorum kabul edilmez. P298 43005157 main00-0 S13 fare kapsamını taşır. Onarım S08/11 tek başına MT1, ROS ve nöron korunmasını kanıtlamaz. S13 ile sonradan makale düzeyinde destek bulunması P2 başarısı sayılmaz.
- 38002546 main11-0 p değerlerini yüzdeye çevirdi, onarım yüzdeleri çıkardı. 38610019 main05-0 striatal roller ters, onarım yönü düzeltti ama orta beyin için S08 eksik. 41055897 hatası yalnız ters sıra reverse-main10-0-0, S05 yöntem, S06/08 yön hatası ve kontrol grubu yok.
- Taslak değişmedi. E11 için 41490946 S07/08 öznel altıncı ay null bulgusu yanında nesnel ölçümlerde iyileşmeyi ekle, 41375716 S07/08 dil dışındaki korunan işlevleri belirt. Farklı kohort ve sonlanımlardan genel iletişim etkisi çıkarma. E12 için 38002546 S03/07/08 deney kolu içi değişim, diğer ölçümlerde anlamlı fark bildirilmedi. Etkin kontrol üstünlüğü iddia etme. Girişte seçim kapsamı, eğilimlerde yıllık pay ve 2026 kesiti, boşluklarda yöntemsel sınır ve doğrudan kaynak sınırlılığını ayır. Qwen 22 kaynağı anmıştı. İki ek kaynak, giriş, geçişler, karşılaştırmalı yorumlar ve sonuç agent düzenlemesidir.

### Sabit tasarım

H2 aynı kaynağa daha açık talimatla P1 ve P2 artabilir. H3 aynı prompt ile ortak sorulu C çiftlerinde destekli kıyas üretilebilir, R'de sahte kıyaslardan kaçınılabilir. Sonuca göre paket, ölçüt veya hipotez değişmez. `configs/plan006_task_b_compare.json` talimat ve hash kilidi. B0-v1 gerçek yürütme sırası, içerik ve bölüm sabit. Sistem ve kullanıcı talimatı birlikte değişir. NF4, greedy, tek beam, ceza 1,05, 512 çıktı, 10240 girdi. İlk yanıt birincil. Aynı doğrulayıcı ve tek onarım eki, ABSTAIN onarılmaz. OOM kaydedilir, yeniden paketleme yok.

183 adaydan 104'ü 0,15 eşiğinde. Bilimsel uygunluk ve çakışmasızlıkla amaçlı 16 çift, her biri için aynı tema ve otomatik sistemde <0,08 kontrol. Yalnız büyükten küçüğe greedy seçim, farklı soruları eşleştireceğinden reddedildi. R seçimi sırayla, aile dışlama, karakter farkı ve seed 6006 ile küçük rastgele bağ kırma. Karma etiket biyolojik eşdeğerlik değildir. V3 toplam 64 farklı aile. Tarama agent kararı, sonuç ipuçları ve null adayları `results/plan006/task_b_screen.txt` içinde. Her satır sıfır tabanlı aday sıra no, C kart.cümleler, soru, sistem, karşılaştırıcı, aday bulgu, R kart.cümleler ve ayrışma içerir. Modele yalnız bölüm ve özgün render ile aynı talimatlar gider. Ortak çiftler C02/18, C04/11, C07/00, C08/19, C10/15 ve C14/16 (sağda main numarası). Yalnız eşlenmiş fırsat incelemesi, kompozisyon ve boyut etkileri ayrışmaz.

### Ölçüm ve denetim

- P1 sınıfları destekli uyum, ayrışma, yöntem farkı, desteksiz kıyas, ilgisiz eşleme, tekil sonuç, arka plan/diğer. İlk üç için ortak soru, iki çalışmanın doğru ve kaynaklı ilişkisi, bağlam ve belirsizlik gerekli. Cümle paydası üretilen içerik cümleleri. Paket paydası atanmış 20 veya 16, başarısız ve çekimser dahil. Fırsat paydası ön seçili C için 16 ve ortak çiftlerde 6. Sahte kıyas oranı ilgisiz eşleme / tüm kıyas girişimleri. R paketlerinde en az bir sahte kıyas oranını ayrıca ver.
- P2 doğru biçimli özgün adreslerin birlikte tam desteklediği atomik önerme / atıfsız dahil tüm incelenen önermeler. Cümleleri değerlendirmede böl, benzersiz alt kimlik ver. Eksik, kısmi, değerlendirilemez başarı değildir. Makale desteği, desteksiz ve çelişen oranları aynı paydada ayrı. Atıf kapsamı geçerli adresli önerme / tümü, doğruluk katkılı bağ / tüm bağ, biçim katı / tüm adres girişimleri. Gevşek yalnız tanısal. Sayı, grup/sistem, yön ve anlamlılıkta doğru / ilgili önermeler. Null korunumu önceden işaretlenmiş açık null fırsatları üzerinden. Sıfır payda N/A.
- Tüm cümleler karışık ve maskeli sınıflanır. Derin denetim main00,01,04,07,10,12,13,16,18,19 eşli ilkler ve tüm C/R. Diğer kıyaslar ve sayı/yön riskleri ayrıca taranır, ana örnekleme karıştırılmaz. Örtüşme tek kimlik. Makale başına değil paket başına 100 sözcükte benzersiz katı kaynak, uzunluk, tekrar uyarısı, ABSTAIN/eksik, token/s, VRAM ve süre. Eşlenmiş n/N ve farklar betimsel. Agent daha önce B0-v1 gördü. İnsan değerlendirmesi ayrı, seed 6006 ile 20 atom ve tüm Contradicted.
- `python -B -m src.task_b_lock` yerel hazırlık. `runs/plan006/compare/` girdileri özel. Araştırmacı ZIP'i buraya koyduktan sonra `python -B -m src.task_b_compare_review` ile ilk cümle kuyrukları, maskeli HTML/CSV, maliyetler ve eşleştirme tabloları. Anahtar ayrı tutulur. Atomik bölme ve kararlar üretim sonrasında yapılır. GPU sonuçları henüz yok.

## B0-v4 • 16 Aralık 2026 — uygulama onaylı, GPU ve bilimsel kabul bekleniyor

### Karar izi ve ders gereksinimi

Düzeltilmiş v4 §5 ve rubrik (10 puan) ≥200 abstract'tan bütüncül sentez, 500–1000 kelime, en az üç bilimsel başlık, ortak ve farklı sonuçlar, eğilimler, boşluklar, önemli iddialarda PMID ve mevcut çelişkilerin korunmasını ister. Tek prompt, her kaynağa atıf veya hiyerarşi zorunlu değil. Araştırmacının daha güçlü koşulu ilk model aşamasında 300 özgün girdinin tamamı ve bilimsel anlatımın Qwen tarafından yazılması. Guide'daki önceki önerilere göre bu karar geçerlidir. S6'da her gereksinim ayrıca denetlenir.

- Plan 004 kapanışında üç tam kaynak, 118 çağrı, 43/115 ara kesilme, altı birimden biri finalde doğru, iki makalede beş çelişki. Ara hatalar taşınabildi. Donmuş FLAN, 64 token ara tavanı, prompt ve birleştirme düzeniyle sınırlı.
- S3 ve b0_pilots.csv. Extraction V1 structured (yedek dahil), V2 serbest ID ve V3 constrained ID tam korunum 3, 9 ve 17/26. V3 JSON/schema 10/10, SID 39/39, sonuç 23/26 fakat yeterli grup 13/29. Genetik popülasyon, deneysel sistem, karşılaştırıcı ve yöntem kaybı, ikincil/null sonuç atlama, spekülasyon, yön/anlamlılık, yanlış payda veya SID riskleri. Aynı on DEV tekrar kullanıldı. Agent kararları uzman anotasyonu değil. Prompt ve decoding birlikte değişti. CPU post-hoc A/B/C/D erişimi 24/26, 26/26, 26/26, 26/26. Tam sentez testi sayılmaz. Kartlarla yeniden sayımda 158 serbest, 118 etiketli MR, 21 satır içi, 3 diğer. Bölüm çıkarmanın getirisi sınırlı.
- B0-v1. 300 özgün kaynak, 20 paket, 37 çağrı. İlk 4/20, son 9/20 mekanik kabul. 109 ilk, 65 retry, 6 ters sıra önerme. Son denemeler 68 tam, 18 kısmi, 3 çelişen ve 2 desteksiz /91. Katkılı cümle bağlantılı tam destek 45/91, tüm bağın eksiksizliği varsayılmaz. Ham 62 PMID, tam desteğe katkı 55. Önceki 0/105 ortak açık atıf ve sahte bağlaç örnekleri yukarıda. C çiftlerinden yalnız altısı birlikte paketlendi. 792 kelimelik Codex düzenlemesindeki 18 bloğun hiçbiri ham üretimde aynen yok. Bilimsel model performansı, örnek prompt, gold veya final olarak kullanılmayacak.
- Compare post-hoc. 8ecb355, 97 çağrı, ZIP ve snapshot hash'leri, model ve prompt, sıra ve kaynak eşleşti. B0-v2 20 ilk, 20 retry, mekanik 0→3/20. İlk yedi tavanda. Geçerli katı adres 96/72 (ilk/retry), benzersiz kaynak 70/48, birleşim 82/300. Null sinyalli 17/56. Birleşimde 30 genetics, 14 epidemiology, 14 symptoms, 9 treatment, 8 diagnosis, 7 rehabilitation, progression ve computational sıfır. Human 50, Mixed 19, Animal 7, Unknown 4, Computational 2, Cell 0. Etiketler geçici. Atıf varlığı null korunumu veya bilimsel destek değildir. Tüm 300 girdi görüldü, kayıt bazlı değerlendirme için yetersiz. B0-v3 C/R ilk mekanik 5 ve 2/16, retry 11 ve 14. İlk ortak katı atıflı cümle B0-v2/C/R 0/4/0. Dördü de C01. 41578528 S09 yalnız SIRI, 41657423 S05 SIRI ve SII. İkisine ortak SII çıkarımı desteksiz. S14/S09 AUC sayıları adreslerle uyuşsa da popülasyonlar eşdeğer değil. Bu hedefli kontrol tam kör önerme değerlendirmesi değildir.

### S5 • Dondurulmuş akış

1. python -B -m src.task_b_final_lock. B0-v1 giriş ve çıktı kilidi, ana PMID kümesi ve Compare kontrolü. Özel runs/plan006/final/plan006-b0-v4-input.zip. Bölüm metnine önceki üretimler girmez. Önceki 13–16 doğrudan bölüm paketi önerisi yerini aşağıdaki iki aşamaya bıraktı.
2. A. B0-v2'nin gerçek 20 paketinde 300 tam abstract yeniden Qwen'e. B0-v2 metni ve atıf sıklığı seçici değil. Makale başına bir aday SID veya NA. Geçersiz/eksik ve kaçınma ayrı. Bir adresin bulunması bilimsel yeterlilik değil.
3. B/C. screen.csv içindeki 16 çift, beş null, üç finding ve dört gap slotunda 45 ayrı aile. Her bilimsel bölüme geçerli Qwen adresli en çok bir ek finding. Aile tekrarı yasak. Alt küme, ana tema, sistem ve yayın yılı frekanslarının ters ağırlığı, merkezilik ve null sinyali. Modelin atladığı kayıt sabit gruplardan girebilir. Her çağrı özgün abstract ve adresleri kullanır. Karşılaştırma sorusu açık, beklenen cevap gizli. C02 NO₂ yön uyumu adayı, C03 günlük ON tanımları farklı, C06 morfoloji değişkenleri ve ölçekler farklı, C11 takip farklı. Agreement, divergent findings, apparent conflict, potential contradiction, inconclusive evidence ve not comparable ayrımı popülasyon, maruziyet, kontrol, ölçüm, zaman, yön, anlamlılık ve belirsizlikle incelenir. Null tek başına ters sonuç sayılmaz. Doğrudan karşıtlık kanıtlanmadı.
4. NULL 39518995 S04, 37458046 S10, 42499083 S10, 39687490 S07, 42056066 S11. GAP dış doğrulama 42698292 S11, 43109017 S13/S15 ve ayrı DBS 40322896 S12. Çok merkezli gereksinim 41908284 S12, ters nedensellik 42137646 S15. Yazar sınırlılığı, ortak kanıt boşluğu ve az temsil ayrı. STAT yıllık epidemiyoloji 1/75, 2/71, 7/75, 6/79. 32 hücrenin tüm pay ve payda PMID kümeleri statistics.json. LIMIT yöntem kaydı S4 ve Plan 003, yıl tabakalı OA/lisans örneği, otomatik etiket, yayın tarihi, 8 Kasım 2026 kesiti. Küresel büyüme çıkarımı yok.
5. D/E. Tek L4, offline NF4, seed 6006. Önceki ölçüm azami 9623 token. Yeni 10240 + 512 sınırı chat template dahil gerçek tokenizer ile denetlenir. Taşma/OOM durur. Intro, beş bölüm, sonuç 45/135/120/150/125/145/40. T0 ayrı, slot başına en çok bir otomatik T1 ve kategori ile hedefli T2. Adres, sayı ve biçim kontrolleri bilimsel hakem değil. REPAIR_JSON yalnız slot ve izinli hata türleri. Kaynaklar otomatik gelir. Bilimsel metin geri bildirimi yasak.
6. F. python -B -m src.task_b_final_review ile özel share ZIP hash dizininde cost, coverage, comparison, selection, provenance, scientific_flags, citation_metrics, scientific_metrics, claim_audit, review.html ve candidate.md. Araştırmacı decisions.json çıkarır. Agent ve insan ayrı. Her bağımsız önermeyi ayrı atom satırına ayır, aynı sentence içinde atom numarası benzersiz. Destek ve doğru bağ yes/no, diğer uygunluklar yes/no/N/A. Karşılaştırma sınıfı kodları review modülünde. Aday hash ve audit hash checks.json'dan signoff.json'a candidate_sha ve audit_sha olarak alınır. coherence ve dimensions true, critical_errors, unsupported, false_comparisons sıfır ve tüm kabul denetimleri tamamlanırsa final.md. Yalnız model alt dizgisi, mekanik başlık/atıf dönüşümü ve tüm cümle çıkarma. Yeni bilimsel cümle, global rewrite yok.

### S6 • Sonuç öncesi ölçüm kilidi

T0, T1, T2 ve final ayrı. T0 tam ve doğru kaynaklı atom / atıfsızlar dahil bütün atomlar ≥%90. Gerçek karşılaştırma içeren bölüm ≥3/5. Beş uygun null varsa ≥4/5. Proje hedefleri, ders eşiği değil. Boş payda N/A, belirsiz başarı sayılmaz. Eksik slotlar ayrıca raporlanır. Gerçek veya sahte ilişki / karşılaştırma girişimi, destek ve bağ tamlığı / atom, katkı / atıf, sayı, bağlam, popülasyon, null, karşıtlık, eğilim ve gap korunumu / ilgili doğrulanabilir birim. Tekrar / cümle, tema / 8, kaynak / 300. İşlenen, A girdisi, adresli, odak, bölüm girdisi, doğrulanmış katkı ve atıf ayrı. Agent ve insan müdahalesi, düzeltme ve çıkarma sayılır. Bütün önemli iddialar doğrulanmış, geçerli bağlantı ve model kökeni %100. Bilinen kritik hata, uydurma, desteksiz önerme ve sahte karşılaştırma sıfır. Tüm bilimsel boyutları araştırmacı denetler. Durum açık.

## Pending Shared Registry Updates

16 Aralık 2026 · [Plan 007 eşleştirmesi](007-final-integration-reporting.md) ile kayıtlar aktarıldı. Eski bekleme ifadeleri ilgili aşamaya aittir. Son D10/C13 E adayı için geçerli. S0–S2 için araştırmacı onayı mevcut.

- **P006-D01 → D-004 kapanışı bekliyor.** Araştırmacının aktardığı ders sorumlusu yanıtı “Farklı ama bağdaştırabiliyorsan neden olmasın”. Ayrı üreticiye izin verildiği, bağlantının isteğe bağlı olduğu yorumu kabul edildi. Konu onayını kapatmaz.
- **P006-D02.** B0 özgün yazar abstract’ları, B1a eşli çıkarım, B1b eşli sentez. Guide §6 ve protokoldeki eski adlandırma ile 20–30 önerisini 10 bağımsız teknik pilot ve ayrı 40 eşli deneyden ayır. D-006/011 sabit.
- **P006-D03.** B0 ana mimari, cümle seçimi yedeği, 20–35 CU ve yalnız araştırmacı Colab kuralı. Pilot kararı ve gerçek harcama sonra eklenecek.
- **P006-C01.** P-072/073/074/076 sıra, bileşim, atıf ve otomatik ölçüm sınırlılıkları. B0 performans iddiası yok.
- **P006-C02.** P-075/078/079 uzman alanları, eksik bırakma ve sayısal bağlam riskleri. Klinik sonuç veya Qwen oranı değildir.
- **P006-TD01.** P-078 yerel yayın PDF izni doğrulanmadı. P-079 yayıncı yanıtından geçerli PDF doğrulanamadı. Özetle sınırlı kontrol, B0 engeli yok.
- **P006-TD02.** Entegrasyonda P-064–071 ve P-072–080 kimlik/DOI/path/hash kontrolü, ortak sonuç kayıtları, D-004 referansları, giriş belgeleri ve geçici kimliklerin çözülmesi. O zamana kadar Plan 005 ortak kayıtlarına yazma.

- **P006-D04.** İlk S3 eşikleri geçmedi. On DEV kaydında cümle seçimi yedeği doğrulanacak. B0, B1 örneklemi ve eşikler sabit.
- **P006-C03.** S3 v1 sonuç kaydı yukarıda. Structured 1/26, iki alıntı paketi dahil 3/26. Küçük pilot ve agent değerlendirmesiyle sınırlı.
- **P006-C04.** S3 v2 teknik ve bilimsel sonuçları yukarıda. Ön kayıt SID erişimi 14/26, grup dahil tam koruma 9/26. S4 onayı yok.
- **P006-TD03.** V2 kapanış hataları için kısıtlı cümle seçimi hazırlandı. V3 teknik düzeltmesi doğrulandı. Bilimsel kabul açık.
- **P006-C05.** V3 S3 17/26 tam bilimsel korunum ve 13/29 yeterli grup. CPU alternatifleri yalnız post-hoc geliştirme gözlemi. Mimari kararı bekleniyor.
- **P006-D05.** 16 Aralık araştırmacı onayı ile tam abstract paketleri, Qwen yalnız tematik sentez, B1 ertelendi. S3 kanıtı korundu.
- **P006-C06.** S4 dağılımları geçici CPU sınıflarıdır. S5/S6 gerçek sonuçları bekleniyor.
- **P006-TD04.** Gerçek tokenizer maliyeti, L4 uzun paket belleği, riskli kart ve iddiaların bilimsel denetimi açık.

- **P006-C07.** B0 tam kaynak erişimi 300/300, ilk yanıt desteği 74/109, son yanıtlar 68/91. S6 düzenlemesi ayrı.
- **P006-TD05.** On bir pakette biçim kapısı geçilmedi. S6 taslağı inceleme ve araştırmacı JSON kararları bekliyor.

- **P006-D06.** B0-v2 ve B0-v3 post-hoc tasarım ve ölçüm kilidi yukarıda. GPU yalnız araştırmacıda.
- **P006-C08.** 45/91 katkılı bağ, tam cümle desteği ölçümü değildir. İki farklı çalışmaya ortak açık atıf 0/105. Bilimsel sınırlılıklar yukarıda.
- **P006-TD06.** E11/E12, eğilim ve boşluk revizyonları araştırmacı incelemesinde. B0-v1 ham ve editoryal sürümleri donduruldu.

- **P006-D07 — Hierarchical Evidence Selection with Original-Source Grounded Synthesis.** 16 Aralık 2026 araştırmacı onaylı, uygulandı, GPU bekleniyor. Projeye özgü açıklayıcı ad. Yukarıdaki karar izi, koşullar ve S6 kriterleri bu kaydın parçası. Ders ≥200, araştırmacı A'da 300 özgün kaynak istedi. A alternatifi salt 45 odaklı retrieval düşük yük ancak dar model erişimi. B recursive map-reduce ara metni tek kanıt yapma ve hata aktarma riski taşıdı. C seçildi. CPU gruplama, tüm kaynaklarda Qwen adres seçimi, 45–50 özgün abstract'a geri dönüş, Qwen bölüm ve onarımı, cümle izli mekanik birleştirme. Başarısız ilk çağrılar saklanır. Etiket ve sıra yanlılığı, kısa slot bütçesi ve doğrulama yükü sürüyor. Gerçek karşılaştırma, azınlık sonuçları ve aşama maliyeti açık.
- **P006-D07 dış dayanak.** P-076 Hsu vd. arXiv 2510.23104 Tablo 2 s.7 Task 3 Mistral-7B uzman ortalamaları coverage/factuality/coherence. Plain 3,86/3,18/4,17. Expert hierarchy 3,81/3,27/3,50. Recursive expert 3,51/2,70/4,05. Organizasyon ve recursive sıkıştırma ayrı. P-072 sıra ve bileşim duyarlılığı, P-077 CHIME kategori atama hataları, P-073 tıbbi otomatik metriklerle insan değerlendirmesi ayrışması. P-029 ALCE bağ yeterliliği ve katkı, P-061 LongEval ince önerme ve P-063 FactPICO popülasyon/sonuç kontrollerini motive ediyor. Yerel eşikler bu yayınların sonucu değil.
- **P006-L01 — geçici paper note ve registry önerisi.** Pratapa & Mitamura (2025), Scaling Multi-Document Event Summarization: Evaluating Compression vs. Full-Text Approaches, NAACL Short 514–528, DOI 10.18653/v1/2025.naacl-short.44, https://aclanthology.org/2025.naacl-short.44/ . Registry başlık ve DOI taramasında yok. 09-literature-synthesis, P2. Yayın PDF s.514 özet doğrulandı. Yaklaşık yüz belgeli üç olay veri kümesinde Llama-3.1, Command-R ve Jamba-1.5-Mini ile retrieval, hierarchical, incremental ve full-text. Çoğu koşulda full-text ve retrieval önde. Ara sıkıştırmada belirgin bilgi kaybı riski. Kaynaklara dönüş gerekçesi, biyomedikal veya Qwen üstünlüğü kanıtı değil. Çevrimiçi okuma, yerel PDF veya yeniden kullanım izni varsayılmadı.
- **P006-TD07.** Compare teslim eksikliği giderildi. Oturum tabanı 3,465 + 1,833489 = 5,298489 CU. İlk v4 için 5,299 aşağı sınır. Tüm atomların bağımsız insan denetimi, v4 gerçek tokenizer ve model davranışı henüz açık.
- **P006-C09 / results adayı.** Compare yukarıdaki teknik ölçümler, koşu kimlikleri plan006-b0-v2-prompt ve plan006-b0-v3-comparable. Commit 8ecb3557160348a338d115bffe602a6324098919, share SHA-256 c6ad105bdd52d7dc4417df207b4f3347dc919954dfdefedfc9daaf9742f757ba. Keşifsel, bilimsel üstünlük ölçülmedi.
- **P006-C10 / results bekleyen alan.** plan006-b0-v4-final. Giriş 61a8c35151aa88322e93ae59daff3e1409f6d9b6ea63e1f3fd0be4033b0db414. python -B -m unittest discover -s tests ile 161 CPU testi geçti. Commit, share, süre, CU, aşama paydaları, kaynak katkıları, doğrulama ve müdahale sonrası doldurulacak. Henüz deney sonucu yok.

### P006-C10 • B0-v4 T0/T1 gözlemi, 16 Aralık

cb003d20f998939e6d54db058f5689f2c92c0f69, plan006-b0-v4-final, share SHA d5cb3e0dd7066b2d99e3132d9bbfeed2e16871be0eea02c337019edbb30d8547. ZIP, snapshot, seçim, kaynak ve chat doğrulandı. L4, 1273,62 s, +0,96583 CU, toplam 6,26483 CU. 20 A çağrısı 300/300 girdi, 105/300 tekil geçerli aday, 195 eksik veya geçersiz, sekiz tavan. 45 sabit ve 5 dinamik kaynak. T0 yedi bölümde 0/38 mekanik geçiş, T1 38 çağrıda 3/38. İki aşamada da tüm çağrılar EOS. 57 kelimelik mekanik aday teslim edilemez. Slot başlığının tekrarı ve ayrıştırıcı dışı bilimsel satırlar var. 0/38 bilimsel doğruluk oranı olarak yorumlanamaz. T0 doğru bağ hedefi karşılanmadı, üç bölümde karşılaştırma ve dört null korunumu gösterilemedi. T1 s3-B P165:S09 tüm sonuçlarda anlamlılık göstermiyor. s5-A NO2 odds P126:S10, gösterilen S09 PM2.5. Agent çağrı incelemesi ve özel tablolar python -B -m src.task_b_t2_audit ile yeniden üretilebilir. Uzman etiketi yok.

- **P006-TD08.** T2 mevcut onarım kapsamında ayrı koşuda. Önceki başlık/etiket biçimi yeniden kullanılmayacak. T0/T1 üstüne yazılmadan plan006-b0-v4-final-t2, aynı özgün girdi ve 6bca7914 seçim kilidi. 34 slot, 44 kaynak. s1-Z spekülatif, s2-C farklı asimetri eksenleri, s3-D farklı müdahale ve takip, s3-Z simülasyon kapsamı nedeniyle onarım dışında. Qwen yalnız bilimsel cümleyi üretir. Kaynak adayları plan tarafından atanır, modelin kendi atıf başarısı olarak ölçülmez. Yeni biçim post-hoc kurtarma, T0 hedefleri sabit. Özgün kanıt, araştırmacı ve agent denetimi, global boyutlar ve son metin açık. 163 CPU testi geçti. T2 GPU henüz gözlenmedi.

### P006-D08 • Tam cümle ve iki ayrı çıktı — araştırmacı kararı

16 Aralık 2026. T0/T1/T2 arşivleri değişmez. İlk post-hoc 717 ve 643 kelimelik çalışma taslaklarında cümle içi kesme ve nokta ekleme yapıldı (kök hücre, trend ve DBS pasajları). Bunlar geri çekildi. Üst dizindeki researcher_draft.md ve ilişkili inceleme dosyaları geçersiz. P006-D07 bilimsel içerik kökeni kuralı güçlendirildi. Tek geçerli değerlendirme dizini runs/plan006/final/23f33014660d97d4/whole_sentences. Yeni GPU yok.

Model-generated katman, 2ed2f1b100c26519ef3c7b52cd82c4e7cc3d044d kaynaklı T2 share 23f33014660d97d4656d78a692b29187916ff6d9557406d280048271fc3935ca içinde 34 tam çağrı. Önceki 38 slotun dördü onarım dışında kaldı, son T1 yanıtlarındaki iki ABSTAIN ve iki plan etiketi missing_slots.csv'de. T2 seçimi önceki sonuçlardan sonra yapıldı. A bu kuyruğun bütün çıktılarıdır, ilk deneme performansı değildir. Algorithmically post-processed A, sabit sıra, bölüm başlığı ve bütün plan adreslerinin PMID eşlemesi veya corpus etiketi. Hatalı bağlantılar dahi korunur. Agent-assisted scientific filtering B, A'nın sırasını ve bağlarını değiştirmeden yalnız tam destekli ve bağlantıları katkılı tam cümleleri ve kapsam girişini tutar. Boş bölümler gösterilmez. Her metin tüm çağrıya birebir eşit olmalı. Aralık Unicode [0, len(raw)). Bilimsel metin ekleme, yeniden ifade ve birleştirilmiş yeni cümle yok. İnsan incelemesi açık.

### P006-C11 • T2 sonrası betimsel değerlendirme

python -B -m src.task_b_assemble. A 34 cümle 832 kelime, B 11 cümle 258 kelime. Başlık ve atıflar hariç boşluk sayımı. 23 tam cümle ve 574 kelime çıkarıldı (%68,99). İki kapsam ifadesi hariç atomlar S/P/U/C sırasıyla A 77/19/13/6, B 20/0/0/0. Gerekçe ve kanıtlar sentence_audit.csv, claim_audit.csv, excluded.csv. Tam abstract ve korpus kayıtlarına göre agent kodlaması. İnsan etiketi ve bağımsız test yok. B'nin %100 desteği seçim koşuludur. Tam cümle filtresi 57 destekli atomu da kaybetti.

PMID gerektiren atomda bağlantı A 102/102, B 20/20. Korpus önermeleri ayrı. Strict citation correctness tüm atomları destekli ve tüm makaleleri katkılı biyomedikal cümle / PMID bağlı cümle, 9/29 ve 9/9. Kısmi bile olsa ilgili makale bağlantısı 43/44 ve 10/10. Bunlar otomatik kaynak atama sonrası ölçümler, modelin kendi atıf becerisi veya yalnız anchor yeterliliği değil. Sayısal bağlam kontrolü, kapsam girişi dışında ölçüm, oran, zaman ve payda birimleri, 12/17 ve 3/3. Aynı niceliğin yıl ve değerini birlikte değerlendir. Tema otomatik ana etiket. A 44 PMID ve 8 tema, B 10 PMID ve 5 tema. Karşılaştırma girişimi 14 ve 1, tam destekli ilişki her ikisinde yalnız bir bölüm. Null planı 4/5 nitelikli. Keşifsel fark kontrolünde C03 ve C06 farklılıkları yanlış birleştirildi, C11 eksik. İki sürümde 0/3, doğrulanmış doğrudan çelişki paydası yok. A uzunluğu geçer ancak hatalı. B uzunluğu geçmez, eğilim ve epidemiyoloji kaybolur. İkisi de nihai kabul almadı. 34 EOS, 90,33 sn inference. İki oturum +1,1382 CU, toplam 7,4032 CU. Plan açık.

### P006-D09 • B0-v5 Atomic Evidence Generation with Comparative Micro-Synthesis

Araştırmacı son ek ana deneyi onayladı. Post-hoc gerekçe B0-v4'te 77/115 destekli önermenin 57'sinin tam cümle süzgecinde kaybedilmesi. 1–2 önermeli cümlelerde 7/8, ≥3 önermeli cümlelerde 2/24 kabul var. Görevler ve kaynak bileşimi değiştiği için nedensel üstünlük çıkarılamaz. D08 ve dondurulmuş 832/258 kelimelik çıktılar korunur.

- plan006-b0-v5-atomic, configs/plan006_task_b_atomic.json ve notebooks/006_task_b_atomic.ipynb. python -m src.task_b_atomic_review mevcut v4 paketlerini doğrular ve yerel runs/plan006/atomic girdisini hazırlar. Stage A 300 sunum, 105 geçerli bireysel seçim. Bu aşama yeniden çalışmaz. 40 benzersiz odak kaynağı ana ve yedek toplamıdır. Önceki metinler prompt'a girmez.
- Ana 46 görev. 1B/1C/2B/3A/3B/4A/4C/5A gruplarında A ve B bulguları ile ilişki ayrı. 5 null, 4 gap, 2 secondary, 5 diğer bulgu, 2 eğilim ve 4 kapsam/sınırlılık/kapanış. Sabit 8 yedek de aynı oturumda üretilir, yalnız eksik veya tekrar nedeniyle açık kalan kapsam için kullanılır. Her çağrıda tek bağımsız tam cümle. Açık ABSTAIN korunur. EOS/biçim/bağımlı açılış hatasına en fazla bir düzeltme. Semantik hatalar değerlendirmede tüm cümleyle çıkarılır. Yeni deney yok.
- İlk ana üretimde tam destek ve doğru atıf birlikte sağlanan atomik bilimsel önerme / tüm ana ilk bilimsel önermeler ≥%90. Ayrıca başarılı görev / 46, ABSTAIN, teknik kayıp, retry ve yedekler ayrı. Kısmi, desteksiz ve çelişenler başarısız. Atıf kapsamı bağlantılı önerme / tüm önemli önermeler, doğruluğu katkılı bağlantı / tüm atanan bağlantılar. Aday eşlemesi programatiktir. Gerçek karşılaştırma en az üç bilimsel bölümde aynı soruya ilişkin iki destekli çalışmayı bağlamalı. Listeleme sayılmaz. Beş null fırsatından ≥4, ortak ve farklı bulgular, eğilim ve açık yazar boşlukları denetlenir. Sıfır payda N/A.
- Nihai hedef 700–850 İngilizce kelime, zorunlu 500–1000 ve ≥3 bilimsel başlık. Önemli iddialarda %100 doğrulanmış bağlantı ve %100 tam Qwen kökeni. Bilinen kritik hata, sahte karşılaştırma, desteksiz iddia, uydurma sayı/kaynak, agent bilimsel kelimesi ve cümle içi değişiklik sıfır. Hedefler sağlanmazsa eksikleri raporla.
- Share ZIP yolu aynı CPU komutuna argüman verilir. A ham, B ana görevlerin son teknik geçişleri (aday etiketleri), C doğrulanmış v5 ve D yeniden denetlenen v4 ile birleşik sürüm. C/D ancak özel decisions.json ile. Çağrı başına include ve note zorunlu. Kabulde support=full, correct, complete, independent, ilişkide genuine ve refs (Pnnn:Snn veya STAT/LIMIT) zorunlu. Tam metin değiştirilemez. Aynı bulgu tekrarını, bağlamı ve atıfları manuel kontrol et. Agent-assisted scientific filtering ile araştırmacı denetimi ayrı. C/D uzunluk ve bilimsel kapsam kontrolünden önce teslim kabul edilmez.

### P006-C12 • B0-v5, 16 Aralık 2026 — agent değerlendirmesi, araştırmacı denetimi açık

- plan006-b0-v5-atomic, bad799f49cf63ae2266b3a2953fe3202cb57ec54. Özel plan006-b0-v5-share.zip SHA-256 b62776b903750f46bd49df07e90467586ab1becb7415f58b24ade1cd6a00e2ad. python -B -m src.task_b_atomic_audit ile yerel sonuçları yeniden üret. Stage A 300/105 sunum/seçim, v5 özgün girdi 32 ana, yedeklerle 40. 61/61 EOS, 0 tavanda, 47589 giriş ve 2066 çıkış tokenı. Generation 147,94 s (retry 17,82 s), oturum 577,85 s, ledger +0,4382 ve toplam 7,8422 CU.
- Agent etiketleri önerme sırasıyla S tam, P kısmi, U desteksiz, C çelişen, tire çekilme. İlk 46 ana görevde 9 çekilme, 7 bağımlı açılış, 30 teknik geçiş. 21/46 tüm önermeleri destekli, 15/46 seçildi. 59 S, 16 P, 4 U, 1 C. İki korpus istatistik cümlesindeki üç S ayrıldığında bilimsel destek 56/77. Bu doğru atıfla birleşik başarının üst sınırı, %90 hedefi kaçtı. İlk ham metinde model PMID üretmez. Yedi retry (9/4/2/0 ve bir çekilme), sekiz yedek (11/6/0/1) ayrı. Retry seçimi 0, yedek seçimi 2.
- İlk sekiz RELATION içinde iki çekilme ve altı bağımlı açılış. Dans ve talamus ilişkilerinin bilimsel dayanağı var, fakat sabit biçim denetimi ikisini de reddetti. Kabul edilen 0/8. Aynı paragraftaki iki bulgu karşılaştırma sayılmadı. Beş hedef null için C 2/5, D 4/5. Lagged CCB cümlesinin outcome bilgisi eksik. P219 öznel/nesnel altıncı ay karışmış, P011 yanlış hücre genotipi. Doğrudan karşıt çalışma çifti muhasebesi N/A.
- Özel runs/plan006/atomic/b62776b903750f46 içinde A/B/C/D. C 17 cümle, 382 kelime, 16 PMID. D önceki dokuz tam Qwen cümlesiyle 26 cümle, 589 boşluk birimi (yalnız alfanümerik içeren 582), 22 PMID, 8 otomatik ana tema. D içinde 23 çalışmaya dayalı cümle, üç yöntem/istatistik bağlantısı. s2-Z test ve yanıt bağlamı tekrar incelendi. s4-F yalnız P300, s4-C dışarıda. D'de 26/26 tam metin kökeni, 0 agent bilimsel kelimesi ve 0 cümle içi edit. Agent-assisted scientific filtering sonrası adaydır. Nicel uzunluk sağlandı, karşılaştırma, anlatı bütünlüğü ve geniş sonuç yorumu sınırlı. Hedeflerin tamamı karşılanmadı. Araştırmacı kararı bekleniyor. Yeni koşu yok.

### P006-D10 • Son CPU incelemesi, araştırmacı yetkisi

D ve kilitli RELATION 0/8 korunur. E_posthoc_integrated yalnız post-hoc editorial selection sensitivity analysis. Sıralı ve kabul edilmiş iki öncül, özgün iki abstract desteği ve ham Qwen tam cümlesi birlikte zorunlu. 3B ikinci motor öncül geçersiz. 4A ilk üretim farklı ölçümleri doğru sırada ayırıyor. E bağımsız başarı ölçümü değildir. Yeni GPU yok.

### P006-C13 • Devir adayı

D 26/589 ve E 27/624 cümle/kelime. E tek ek yöntem karşılaştırması, 22 PMID sabit. Stage A 300, 105 aday, 195 eksik etiket, 0 açık NA, 0 mevcut ama geçersiz etiket. V5 ana 32, toplam 40, T2 ile birleşim 44. Kaynak katkısı agent değerlendirmesi. Sonuç ve rubrik sınırları results/plan006/report_handoff içinde. Özel E dosyaları runs/plan006/atomic/b62776b903750f46 altında. Araştırmacı denetimi bekleniyor.
