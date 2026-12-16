# Claims

Görev A ana deney gözlemleri C-007 (FLAN) ve C-008'dedir (Qwen ve nihai karşılaştırma); önceki kayıtlar sınırlı fizibilite gözlemleridir.

Kanıt geldikçe C-001 biçiminde kayıt açılır: tarih, tam ve sınırlandırılmış iddia, durum (destekli / nitelikli / desteklenmemiş / geri çekilmiş), kanıt ID'si ve artifact/hash veya paper ID, kapsam/sınırlılıklar, değerlendiren ve ilgili plan/run.

Birim test veya bootstrap başarısı bilimsel kalite kanıtı değildir. Literatürdeki bulgu bu projenin sonucu olarak sunulmaz. Görev B'nin run düzeyindeki claim–PMID–pasaj kayıtları burada çoğaltılmaz; gerektiğinde artifact'e bağlantı verilir.

## C-001 — Sekiz adayda metadata düzeyinde korpus potansiyeli

- **Tarih / durum:** 8 Aralık 2026 / Nitelikli.
- **İddia:** Ortak tarih/filtre ve yıl tabakalı 1.000'er metadata örneğiyle incelenen sekiz adayda, çekirdek CC0/CC BY PMC indeksine eşleşen gözlenen kayıt sayısı 286–413'tür. Bu yalnız metadata potansiyelidir; 200 uygun tam metin çifti veya nihai N doğrulanmış değildir.
- **Kanıt:** [Plan 001 S2](exec-plans/completed/001-disease-selection-feasibility.md), [sayım CSV](../results/feasibility/candidate_summary.csv), [sorgu/yanıt hash ve provenance](../results/feasibility/query_runs.json).
- **Sınırlar:** Makale bazlı lisans/istisnalar, konu ve özgün araştırma uygunluğu, çalışma aileleri, XML ve girdi/abstract ayrımı henüz kesinleştirilmedi. Örneklem oranı bütün popülasyonun kesin uygunluk oranı değildir; ağırlıklı tahmin ve varsayımsal QC kaybı bu sınırı kaldırmaz. Model performansı veya B'de çelişkili bulgu varlığı iddia edilmez.
- **Değerlendiren / ilgili:** Coding agent; araştırmacı 9 Aralık 2026'da S2 sonuçlarını ve kümülatif örneklem sapmasını kabul etti. Sınırlar değişmedi.

## C-002 — Kilitli S3 örneğinde yapısal erişim ve bilimsel uygunluk ayrımı

- **Tarih / durum:** 9 Aralık 2026 / Nitelikli; araştırmacı S3 sonuçlarını kabul etti, kapsam sınırları değişmedi.
- **İddia:** Parkinson, tip 2 diyabet ve endometriozis için önceden kilitlenen onar makalede 30/30 JATS ayrıştırma, PMID/PMCID/DOI eşleşmesi ve makaleye özgü çekirdek CC BY URI'si doğrulandı. Yapısal başarı, hastalık odaklı özgün araştırma uygunluğunu tek başına sağlamadı; protokol/konu dışı ve sınır kayıtları ayrı etiketlendi.
- **Kanıt:** [S3 özet](../results/feasibility/s3_candidate_summary.csv), [bilimsel denetim](../results/feasibility/s3_scientific_audit.csv), [ham yanıt hash/provenance](../results/feasibility/s3_query_runs.json), [Plan 001 S3](exec-plans/completed/001-disease-selection-feasibility.md); P-001–P-006 dar kaynak kontrolleri.
- **Sınırlar:** Çeşitlilik odaklı n=10/aday; literatür prevalansı, kesin N, model kalitesi, token/Colab maliyeti veya temsil üstünlüğü tahmini değildir. Üçüncü taraf lisans istisnaları, kısmi hedef tekrarları ve çalışma aileleri nihai veri planında denetlenir. 30 kayıt development exposure olarak korunur; bağımsız 10 uygun pilotun tamamlandığı iddia edilmez.
- **Değerlendiren:** Coding agent; araştırmacı S3/S4 sonuçlarını kabul etti. Plan 001 S5'teki Parkinson seçimi D-011'de kayıtlıdır; bu araştırma kararı deneysel üstünlük veya kesin korpus uygunluğu iddiası değildir. C-001/C-002 nitelikli kalır.

## C-003 — Kaynak korpusu kabulü ve model girdisi hazırlığının ayrımı

- **Tarih / durum:** 11 Aralık 2026 / Nitelikli; Plan 003 S6 teslimi ve kapanışı araştırmacı tarafından kabul edildi.
- **İddia / kanıt:** 775 metadata adayı ve 378 tam metin üzerinden kanıta dayalı kapıları geçen 317 kayıt var; bunlardan 300 ana + 10 güçlü-aile ayrımı korunmuş pilot seçildi, 7 kabul edilmiş rezerv kaldı. Makaleye özgü core lisans, kimlik/metadata, author abstract hizalaması, parse ve güncel PubMed yayın durumu kontrolü kayıt bazlıdır. Kanıt: `results/feasibility/plan003_acquisition.json` içindeki `corpus_acceptance`, `publication_check`, `family_evidence`, `corpus_release` ve artifact SHA-256 kayıtları; D-017.
- **Sınırlar:** Bu sayılar model girdilerinin hazır, tüm çalışma ilişkilerinin bilinir, telif istisnalarının kapsamlı denetlenmiş veya geri çekilme riskinin sıfır olduğunu göstermez. Sabit QC ve agent bilimsel taraması uzman anotasyonu değildir. Karışık seçim evreni popülasyon uygunluk oranı vermez. B blokları ve açık üçüncü taraf bileşenleri temsil aşamasında dışlanmalı; model/tokenizer/eğitim/CV/Colab ölçümü yapılmadı. D-006 araştırmacı onayıyla 300 ana + 10 bağımsız pilot + 7 kabul edilmiş rezerv olarak kapandı; bu karar Colab maliyetinin ölçüldüğü veya model girdilerinin hazır olduğu iddiası değildir. Eksik standart araştırma türü etiketleri TD-006 ile sonraki plana devredildi.

## C-004 — Plan 004 ortak kaynak ve pilot temsil hazırlığı

- **Tarih / durum:** 11 Aralık 2026 / Nitelikli, CPU hazırlık kanıtı; S3 bilimsel sonuç değildir.
- **İddia / kanıt:** Dondurulmuş 300 ana ve 10 pilot kaynaktan hedeflerden ayrı, kaynak konumlu ortak temiz türevler ve 10 pilotta R0–R4 için 50 adet ≤512-token FLAN girdisi üretildi. 83 benzersiz ham response ve iki kaynak JSONL hash'i eşleşti; 300/10/7 ayrımı korunur. Kanonik kapsam/komut/gerçek kaynak karşılaştırmaları tamamlanan Plan 004, asset/source/implementation hash'leri yerel `data/processed/plan004/preparation.json`, taşınabilir ZIP hash'i config içindedir.
- **Sınırlar:** Ana referanslar yöntem/model optimizasyonuna girmedi. Token kapsamı kanıt kapsamı değildir; tokenizer profili veya 95 test model kalitesi/klinik doğruluk/Colab başarısı göstermez. Karmaşık matematik ve hücresiz tabloların sınırları TD-005'te, geçici araştırma türleri TD-006'da açıktır. CPU aşamasında GPU/generation/eğitim yoktu. S3–S4 için C-005 geçerli.

## C-005 — Pilot kanıt seçimi ve üretilen iddialar

- **12 Aralık 2026 / sınırlı gözlem.** [Plan 004 S4](exec-plans/completed/004-document-representation-model-feasibility-pilot.md), [90 final](../results/plan004/pred_metrics.csv), [eşleştirme](../results/plan004/paired.csv), [kanıt zinciri](../results/plan004/retention.csv), [iddialar](../results/plan004/claims.csv). S3 kabulü D-018, yöntem dayanakları P-021/059–063.
- **Gözlem.** On pilotun tamamında Qwen L1−L0 ortalama ROUGE-L F1 farkı +0,0298 (6 artış, 4 azalış). İki kolda da 10/10 tavan. Aynı 20 seçili birimden L0 girdisinde 11, çıktıda doğru 6, L1 girdisinde 16, çıktıda doğru 3 görüldü. FLAN R3/R4 pasaj Jaccard ortalaması 0,151 ve L farkı R4 lehine 4/10. H üç finalde 12 incelenen iddianın 11'i son girdide, altısı gövdede destekli. Beşi ara aşamadan taşınan çelişki.
- **Sınır.** Tek agent denetimi, az sayıda seçili bilgi, aynı makalelerde bağımlı gözlemler, adaptasyonsuz checkpoint'ler ve farklı uzunluklar. Metrik değişimi nedensel bağlam, domain veya kapasite üstünlüğünü göstermez. L1’de bazı giriş ve yöntem anlatımları sonuçlara geçmeden 150 tokenda kesildi. Bu durum aktarımı sınırlayabilir. Ek bağlamın zararı veya kesilmenin tek neden olduğu gösterilmedi. R4−R3 L-F1 ortalaması +1,35 puan, medyanı −0,69. Tavanlı çiftleri çıkarmak sonuçla seçim yanlılığı taşır (post-hoc n=7, +0,18). H gözlemleri yalnız bu donmuş FLAN, prompt, 64 tokenlık ara bütçe ve birleştirme düzenine aittir. İçerik seçimi ile görev adaptasyonunun etkileşimi açık hipotez.

## C-006 — R-main v2 pilot girdi kapsamı

- **13 Aralık 2026 / sınırlı gözlem.** [Plan 005](exec-plans/active/005-task-a-training-evaluation.md), [birim kodlaması](../results/plan005/pilot_units.csv), [temsil özeti](../results/plan005/representation_summary.csv), D-019.
- **Gözlem.** Plan 004'ün aynı 10 pilot ve 20 biriminde girdi kapsamı eski R1 11/20, R-main v2 512 14/20, v2 1024 16/20. Sonuç birimleri sırasıyla 2, 4 ve 6. v2-512, eski R1'deki bir sonucu (37547135) kaybetti. 1024, 512'nin üst kümesi olduğu için bu kaybı içermiyor. 300 ana makalede v2-512 sonuç bölümü tokenlarının payı %45,3; 292/300 makalede Results tokenı var.
- **Sınır.** Tek agent kodlaması, kör değil (eski kodlar ve birimler önceden biliniyordu). Birimler az ve önceden seçilmiş, makaleler bağımlı. Girdi kapsamı çıktı kalitesi veya adapte modelde aktarım değildir. Paragraf-başı seçimi bazen yalnız şekil göndermesi içeren cümleler getiriyor. "Çözülmemiş zamir" sayımı belirteç listesine dayanır, yanlış pozitif içerir. Üstünlük veya genelleme iddiası yok.

## C-007 — Görev A beş fold OOF karşılaştırması (FLAN-T5-base)

- **13 Aralık 2026 / nitelikli.** [Plan 005 S4–S5](exec-plans/active/005-task-a-training-evaluation.md), [sistem özeti](../results/plan005/oof_system_summary.csv), [eşleştirilmiş bootstrap](../results/plan005/oof_paired_bootstrap.csv), [decoding](../results/plan005/decoding_validation.csv), D-019–021. Koşu `plan005-main`, commit `a70be52`, L4.
- **Gözlem.** 300 makalede seed ortalamalı ROUGE-L F1: G1 Full FT 0,220, G2 LoRA 0,209, G2-alt 0,201, E1 TextRank 0,192, E0 Lead-3 0,130, G0 0,084. Birincil fark G2 − G1 −0,011 [%95 GA −0,014, −0,007]; 300 makalenin 95'inde G2 önde. G2 − G2-alt +0,008 [0,002, 0,014]. G1 − G0 +0,136. G1 − E1 +0,028; R-1'de G2, E1'in altında. Uzunluk eşleştirmesinden (prefix) sonra G2 − G1, G2 − G2-alt ve G1/G2 − E1 aynı yönde kalıyor; G1 − G0 −0,010'a dönüyor. BERTScore F1: G1 0,839, E1 0,841, G0 0,833, G2 0,830; G2 − G0 ve G1 − E1 farkları anlamlı değil.
- **Sınır.**
  - Aralıklar sabit split ve eğitilmiş modellere koşullu, aile kümeli; yeniden eğitim belirsizliğini kapsamaz.
  - Seçilen decoding'de (beam 2, max_length 384) fine-tuned çıktıların %82–89'u tavanda bitiyor, tekrarlı trigram oranı 0,38–0,49. G0'a karşı ROUGE kazancı uzunluk ve recall kaynaklı; G0 19 kelimede kalıyor. Fine-tuning'in aynı uzunlukta içerik seçimini iyileştirdiği gösterilmedi.
  - ROUGE ve BERTScore kaynak sadakati göstermez. Kaynakta olmayan sayı işareti G1 8, G2 10, G2-alt 4 çıktıda. FLAN-T5 kelime dağarcığında `<` ve Yunan harfleri yok (TD-011).
  - LR kazananları aralık uçlarında (full 3/5 alt, LoRA 3/5 üst) ve 15 epoch sınırına takılan işler var. Seçim 24 makalelik validation'a dayanıyor.
  - Full FT − LoRA farkı yalnız bu küçük veri, q/v r8 LoRA ve 3 noktalı LR ızgarası için geçerli. Temsil farkı yalnız bu iki seçim kuralı arasındadır.
- **14 Aralık 2026 düzeltmesi.**
  - "G0'a karşı ROUGE kazancı uzunluk ve recall kaynaklı" ifadesi betimseldir: kazanç uzunluk ve recall artışıyla birlikte geliyor.
  - Prefix tanısı nedensel ayrım yapmaz. G0'a karşı yalnız G0'ın ~19 kelimelik açılışını karşılaştırır; zero-shot Qwen L0 da orada geride kalıyor (−0,011, C-008).
  - Fine-tuning modele abstract uzunluğunda üretmeyi öğretti. Bu çıktının içerik kalitesi otomatik metriklerle ayrıştırılamadı.
  - Sayılar değişmedi. Tek düzeltme: G2-alt BERTScore F1 0,829 (plan tablosunda 0,830 yazılmıştı).

## C-008 — Görev A Qwen2.5-7B L0/L1 ve nihai sekiz sistem karşılaştırması

- **14 Aralık 2026 / nitelikli.** [Plan 005 S5 Qwen](exec-plans/active/005-task-a-training-evaluation.md), [sistem özeti](../results/plan005/oof_system_summary.csv), [eşleştirilmiş bootstrap](../results/plan005/oof_paired_bootstrap.csv), [fold ortalamaları](../results/plan005/oof_fold_means.csv), D-021–022. Koşu `plan005-main` qwen_main oturumu, commit `e1ed5b4`, L4, 300 PMID × 2 kol, tek deterministik üretim (beam 4, 1024).
- **Gözlem.** ROUGE-L F1: L1 0,263, L0 0,223, G1 0,220, G2 0,209, E1 0,192. BERTScore F1: L1 0,863, L0 0,852, E1 0,841, G1 0,839.
  - L1 − L0 +0,040 [0,035, 0,045], 242/300 makalede L1 önde; uzunluk eşleştirmesinden sonra +0,032.
  - L0 − G1 ROUGE-L +0,003 [−0,001, 0,008], fark anlamlı değil. R-1, R-2, R-Lsum ve BERTScore'da L0 önde.
  - L1, G1, G2 ve E1'in hepsinden tüm metriklerde önde.
  - Qwen'de tekrar 0,04–0,05. L0'ın hepsi, L1'in 291/300'ü EOS ile bitiyor.
- **Sınır.**
  - L1 − L0 en temiz karşılaştırmadır: aynı model ve decoding, L0 pasajları korunuyor, girdi 512'den 4.096 tokena çıkıyor. Kaynak kapsamının etkisini gösterir; çıktı uzunluğu da değişir.
  - Qwen − FLAN farkları birlikte değişen dört etmeni içerir: kapasite (7B/248M), eğitim (zero-shot/denetimli), çıktı bütçesi (1024/383) ve kaynak (L0'da FLAN girdisinin pasajlarının ~%50'si). Tek bir etmene bağlanamaz.
  - L1'in 9 EOS'suz çıktısı girdinin neredeyse birebir kopyası.
  - L1 adaylarının bir kısmı BERTScore'da 510 tokenda kırpılıyor (makalelerin %42'sinde aday veya referans). Kırpılmamış alt kümede farklar aynı yönde ve daha büyük.
  - Kaynakta olmayan sayı işareti L0'da 11, L1'de 18 çıktıda (FLAN %1–2). Bir kısmı biçim farkı; diğerleri manuel inceleme gerektirir. Daha fazla referans sayısının aktarılması (L1 makale başına 2,5, G1 1,2) sayısal doğruluk kanıtı değildir.
  - Qwen'de seed tekrarı yok; aralıklar makale ve aile örneklemesine koşullu. ROUGE ve BERTScore kaynak sadakatini ölçmez.

## 007 düzeltme anahtarı · 16 Aralık 2026

C-007’nin sayı işaretleri seed 23 kesitidir. T17 tüm çıktıları ve PMID başına seed ortalamasını ayırır. C-007’nin sonraki uzunluk ve G2-alt düzeltmesi geçerlidir. C-008’deki L0, R-main 512 pasaj kümesidir. Qwen tokenizer ile her belgenin tam 512 token olduğu anlamına gelmez. [Kanıt haritası](reporting/PROJECT_EVIDENCE_MAP.md) düzeltme ve dosya sahiplerini, [bilimsel sınırlar](reporting/SCIENTIFIC_TRUTH.md) kullanım koşullarını verir.

## C-009 — Doğru sıkıştırma paydası

**P005-C01** · Nitelikli post-hoc ölçüm. T17 ve compression_by_system, A10–12. Tam temiz metin ve bilimsel girdi paydaları ayrıldı. Eski E0/E1 oranları kullanılmaz.

## C-010 — İnsan hata değerlendirmesi

**P005-C02** · Bekliyor. 005 S6, D-023 ve H1. Ön etiketler sonuç sayılmaz. Doğrulama sonrasında örneklem ve tek değerlendirici sınırıyla aktarılır.

## C-011 — Sıra, bileşim ve atıf

**P006-C01** · Yöntem dayanağı. P-072/073/074/076 kısmi pasaj kanıtları, matris. Yerel sıraya duyarlılık veya performans ölçümü yok.

## C-012 — Alan ve eksik bırakma riski

**P006-C02** · P-075/078/079 notları. Alan, sayı ve bağlam denetimi gerekçesi. Son ikisi özet sınırında. Qwen oranı veya klinik sonuç çıkarılmaz.

## C-013 — V1 çıkarım pilotu

**P006-C03** · 006 S3, pilots.csv. 26 birimde yapılandırılmış 1, ID yedeğiyle 3. Küçük geliştirme ve agent denetimi.

## C-014 — V2 çıkarım pilotu

**P006-C04** · 006 S3, pilots.csv. Kabul sonrası SID erişimi 14/26 ve tam koruma 9/26. Ham erişim ayrı.

## C-015 — V3 çıkarım pilotu

**P006-C05** · 006 S3, BP. Tam koruma 17/26 ve yeterli grup 13/29. Teknik şema geçişi bilimsel kabul sağlamadı. CPU alternatifleri post-hoc.

## C-016 — S4 geçici temalar

**P006-C06** · 006 S4 ve themes.csv. Otomatik sınıflama yıl içi örneklem payıdır. Uzman taksonomisi, prevalans veya boşluk kanıtı yok.

## C-017 — B0-v1 ham destek

**P006-C07** · 006 S5 ve TASK_B_EXPERIMENT_HISTORY. Kaynak erişimi 300/300. İlk yanıt 74/109 ve son yanıt 68/91 makale desteği. Editoryal metin ayrı.

## C-018 — B0-v1 atıf katkısı

**P006-C08** · 006 S6. Katkılı bağ 45/91. İki farklı çalışmaya açık ortak atıf 0/105. Bağ desteği tüm cümle desteğini garanti etmez.

## C-019 — B0-v2 ve v3

**P006-C09** · 006 Compare, 8ecb355. V2’de birleşik 82 benzersiz katı kaynak, v3 C/R ilk mekanik 5/16 ve 2/16. Keşifsel, bilimsel üstünlük ölçülmedi.

## C-020 — B0-v4 T0/T1

**P006-C10** · 006 son P006-C10, cb003d2. İlk bekleyen kaydın yerini gözlem aldı. Mekanik 0/38 ve 3/38. Eksik etiketlerin nihai ayrımı C-023.

## C-021 — B0-v4 T2

**P006-C11** · 006 whole_sentences. Ham 77/115 tam önerme desteği, 34 tam cümleden 11’i kabul. Seçim sonrası 20/20 desteği ham modele genelleme.

## C-022 — B0-v5 atomik denetim

**P006-C12** · bad799f koşusu, counts.json, agent_audit.csv ve truth B3–5. İlk bilimsel önermelerde 56/77, kilitli ilişki 0/8. İnsan denetimi bekliyor.

## C-023 — D ve E devir adayları

**P006-C13** · B2/B5–6, E_sources.csv ve E_provenance.csv. 300 sunum, 105 seçim, 195 eksik. E’de bir ek tam cümle ve aynı 22 PMID. Bilimsel destek agent değerlendirmesi, insan kararı açık.
