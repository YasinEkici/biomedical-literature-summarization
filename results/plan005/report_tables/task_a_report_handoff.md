# Görev A — Rapor ve sunum devir belgesi (Plan 005)

**Durum:** 16 Aralık 2026. Bu belge nihai rapor değildir; rapora ve sunuma aktarılacak doğrulanmış bulguları, yöntemleri, sayıları, sınırlılıkları ve tablo/şekil yollarını toplar. Plan 005 açıktır. Manuel hata analizi araştırmacı doğrulaması bekliyor; aşağıda agent ön incelemesine dayanan hiçbir sayı sonuç olarak raporlanmamalıdır.

Bütün sayılar kilitli artifact'lerden okunmuştur: `runs/plan005-main/eval/scores.jsonl` (4.200 satır, sha256 `bf355bcf…`), `results/plan005/*.csv`, iş ve fold kayıtları, `configs/plan005_task_a.json` ve `results/feasibility/plan003_acquisition.json`. Yeni deney, eğitim veya inference yapılmadı. Tabloları ve şekilleri üreten iki komut:

```
uv run --group pilot python -m src.task_a_posthoc
uv run --group pilot python -m src.task_a_report
```

Her iki komut da kilitli 15 dosyanın SHA-256'sının değişmediğini doğrular.

## 1. Veri ve korpus

- **Konu ve sorgu:** Parkinson hastalığı. Sorgu: `("Parkinson Disease"[MeSH Terms] OR "Parkinson disease"[Title/Abstract] OR "Parkinson's disease"[Title/Abstract] OR "idiopathic Parkinson disease"[Title/Abstract]) AND ("2023/01/01"[dp] : "2026/11/08"[dp]) AND english[la] AND hasabstract`. Sorgu dizgeleri ve yıl sayımları: [T01a](T01a_query_frames.csv).
- **İki ayrı örnekleme çerçevesi (D-017).** Bunlar tek bir ardışık huni olarak gösterilmemeli.
  - (a) Özgün PubMed çerçevesi: yukarıdaki sorgu ve yayın türü dışlamaları (Review, Editorial, Preprint vb.); yıl bazında sayımlar T01a'da.
  - (b) Core OA çerçevesi: aynı sorgu PMC'ye bağlı, güncel OA ve makale düzeyinde CC BY/CC0 indeksiyle süzülmüş. PubMed sayımları 8.636 / 9.244 / 10.500 / 9.789 (toplam 38.169); core OA indeksi 3.463 / 3.482 / 3.928 / 3.725 (toplam 14.598).
  - Adaylar her iki çerçeveden çekildi. Ana 300 makalenin 64'ü özgün çerçeveden, 236'sı core OA çerçevesinden geliyor. Örneklem karışık çerçeveli, lisanslı bir araştırma örneğidir; PD literatürünü temsil etmez.
- **Kabul aşamaları ([T01b](T01b_acquisition_stages.csv)):**
  - Metadata adayı 775 → tam metin 378 → kabul 317 (kabul edilmeyen 458).
  - Yayın: 300 ana + 10 bağımsız pilot + 7 kullanılmayan yedek.
  - Kapı başarısızlıkları örtüşüyor: [T03b](T03b_exclusion_gates.csv).
- **Lisans ([T03a](T03a_license_by_role.csv)):** Ana 300 makale: CC BY 4.0 279, CC0 19, CC BY 3.0 1, CC BY 2.0 1. Lisans JATS permissions alanından makale bazında okundu.
- **Metadata ([T02](T02_metadata_schema.csv)):** PMID, PMCID, DOI, başlık, abstract, yazarlar, dergi, tarih, yayın türü, dil, kaynak URL, ham XML hash'i, erişim zamanı ve lisans 300/300 dolu. MeSH 172/300, tablo 226/300, şekil 289/300 (her makalede olması gerekmiyor).
- **Yıllar ([T04](T04_roles_by_year.csv)):** Ana korpus 2023–2026 için 75/71/75/79.
- **Girdi ve hedef ayrımı (D-016):** Hedef, yazar abstract'ıdır. Girdi temizlenmiş gövdedir; abstract, author summary, keywords ve significance kutuları girdiden çıkarıldı. Bölüm payları ve temsiller: [T05](T05_representations.csv). R-main 1024 token payları: Results %43,9, Methods %29,3, Discussion %20,3, Introduction %5,9. 300 makalenin 292'sinde Results içeriği var.
- **Fold ve aile izolasyonu ([T06](T06_folds_family_isolation.csv)):**
  - 5 dış fold, her biri 216 train / 24 validation / 60 test.
  - 293 çalışma ailesi grubu (bir 7 üyeli ve bir 2 üyeli aile); hiçbir aile fold'lar arasında bölünmedi.
  - Yakın kopya kenarı 0, gruplar arası en yüksek başlık Jaccard 0,565.
  - Pilot ve exposure kümeleriyle kesişim 0. Split seed 2026, sha `41f9d7ea…`.

## 2. Yöntemler

| Sistem | Tanım | Girdi | Eğitim |
|---|---|---|---|
| E0 | Lead-3 (temiz gövdenin ilk üç bilimsel cümlesi) | tam temiz metin | yok |
| E1 | Belge içi leksikal TextRank, kaynak sırasında ilk 3 cümle | tam temiz metin | yok (korpusa fit yok) |
| G0 | FLAN-T5-base zero-shot | R-main v2 1024 | yok |
| G1 | FLAN-T5-base full fine-tuning | R-main v2 1024 | fold başına 216 makale, 3 seed |
| G2 | FLAN-T5-base LoRA (r8/α16, q,v; 884.736 parametre) | R-main v2 1024 | aynı |
| G2-alt | G2 reçetesi, eşit bütçeli baştan kesim | R-alt 1024 | aynı (**LR, G2'nin seçiminden devralındı**) |
| L0 | Qwen2.5-7B-Instruct NF4 zero-shot | R-main 512 pasajları | yok |
| L1 | Qwen2.5-7B-Instruct NF4 zero-shot | L0 pasajları + kaynak sırasıyla 4096 tokena genişletme | yok |

- **Model ve hiperparametreler ([T07](T07_models_hyperparameters.csv)):**
  - Revizyonlar: FLAN `7bcac572…`, Qwen `a09a3545…`, BERTScore roberta-large katman 17 (IDF yok, rescale yok).
  - Eğitim: AdamW, BF16, micro-batch 2, effective batch 8.
  - Donanım: Colab NVIDIA L4.
- **HPO ([T08](T08_hpo_selection.csv)):**
  - Her fold ve kolda 3 LR (full FT 3e-5/1e-4/3e-4, LoRA 1e-4/3e-4/1e-3), seed 101, validation ROUGE-L ile seçim.
  - **Seçilen LR 10 seçimin 7'sinde ızgaranın ucunda:** full FT 4/5, LoRA 3/5.
- **Early stopping ([T09](T09_early_stopping.csv), [F5](figures/fig5_learning_curves.svg)):**
  - Token ağırlıklı validation NLL, patience 3, en çok 15 epoch; en iyi checkpoint geri yüklendi.
  - 15 epoch sınırına ulaşan final koşular: G1 7/15, G2 4/15, G2-alt 3/15. LoRA HPO koşularında bu oran 8/15.
- **Decoding ([T10](T10_decoding_validation.csv)):** 10 aday yalnız validation'da denendi; 5/5 fold'da `D-beam2-len384` seçildi. Test bir kez, yalnız seçilen ayarla üretildi. v4'teki max_length 50/100/150 seçenekleri validation çıktılarının tamamını tavanda kesti; ızgara bu yüzden 384/640'a genişletildi. Gerekçe raporda yazılmalı.
- **Seed'ler:** 23/42/7, 45 final eğitim. Her PMID'de üç seed ortalanır; 900 çıktı bağımsız 900 gözlem sayılmaz.
- **Bootstrap:** PMID birimli, aile kümeli (293 küme), eşleştirilmiş percentile bootstrap, 10.000 tekrar, seed 20261212. Aralıklar eğitilmiş modellere koşulludur; yeniden eğitim belirsizliğini kapsamaz.

## 3. Ana sonuçlar ([T11](T11_main_results.csv), [T12](T12_fold_means.csv), [F1](figures/fig1_main_performance.svg))

| Sistem | R-1 | R-2 | R-L [%95 CI] | R-Lsum | BERTScore F1 | Kelime |
|---|---|---|---|---|---|---|
| E0 | .217 | .061 | .130 [.126, .135] | .195 | .812 | 76 |
| E1 | .371 | .125 | .192 [.186, .197] | .328 | .841 | 120 |
| G0 | .116 | .053 | .084 [.081, .088] | .107 | .833 | 19 |
| G1 | .384 | .129 | .220 [.214, .225] | .349 | .839 | 203 |
| G2 | .347 | .112 | .209 [.204, .214] | .310 | .830 | 201 |
| G2-alt | .343 | .103 | .201 [.197, .206] | .307 | .829 | 207 |
| L0 | .454 | .163 | .223 [.218, .228] | .420 | .852 | 240 |
| L1 | .500 | .209 | .263 [.257, .269] | .463 | .863 | 302 |

- ROUGE-L fold SD 0,006–0,011. FLAN kollarında seed aralığı: G1 .218–.222, G2 .208–.212, G2-alt .198–.204.
- Referans abstract ortalaması 247 kelime. Referansların %64'ü FLAN'ın 383 tokenlik çıktı tavanından uzun.

## 4. Karşılaştırmalar ([T13](T13_comparisons_bootstrap.csv), [F6](figures/fig6_ablation_differences.svg))

**Birincil, önceden belirlenmiş karşılaştırma: G2 − G1 (LoRA − full FT).**
- ROUGE-L −0,011 [−0,014, −0,007]. R-1 −0,037, R-Lsum −0,039, BERTScore −0,009; hepsinde CI sıfırı dışlıyor.
- 15 seed×fold hücresinin 13'ünde negatif. Uzunluk eşleştirilmiş tanıda −0,009.
- Yorum: Full FT'nin üstünlüğü **yalnız bu kurulumla sınırlıdır**: q/v r8 LoRA, 3 noktalı LR ızgarası, uçta kalan LR kazananları ve 15 epoch sınırı.

**İkincil ve keşifsel karşılaştırmalar.** Çoklu karşılaştırma düzeltmesi yapılmadı; bunlar betimsel/destekleyici olarak raporlanmalı.

| Karşılaştırma | Tür | ROUGE-L farkı [CI] | Not |
|---|---|---|---|
| G1 − G0 | ikincil, ablation (fine-tuning bileşeni) | +0,136 [0,130, 0,141] | Uzunluk 19 → 203 kelimeye çıkıyor; prefix eşleştirmede −0,010. Kazancın önemli bir kısmı uzunluk ve biçim öğrenmesinden geliyor. |
| G2 − G2-alt | ikincil, ablation (bölüm duyarlı seçim) | +0,008 [0,002, 0,014] | R-2 anlamlı; R-1, R-Lsum ve BERTScore anlamsız. Küçük ve metriğe bağlı. Girdideki referans sayıları 822'ye 346, çıktıdakiler 284'e 125. |
| L1 − L0 | keşifsel, ablation (bağlam uzunluğu) | +0,040 [0,035, 0,045] | Uzunluk eşleştirmesiyle +0,032; kırpılmamış BERTScore alt kümesinde +0,017. |
| G1 − E1 / G2 − E1 | ikincil | +0,028 / +0,017 | G2, R-1 ve R-Lsum'da E1'in altında; BERTScore'da G1 ≈ E1. E1 daha kısa (120 kelime). |
| L0 − G1 | keşifsel, çok etmenli | +0,003 (anlamsız) | |
| L1 − G1 | keşifsel, çok etmenli | +0,044 | Kapasite, eğitim, çıktı tavanı (1024 / 383) ve kaynak kapsamı birlikte değişiyor; tek etmene bağlanamaz. |

**Ablation özeti** ([T14](T14_ablations.csv)): sabit tutulan ve değişen faktörler tabloda. Gerçek ablation'lar G1↔G0, G2↔G2-alt ve L1↔L0. G2↔G1 kontrollü karşılaştırma. Qwen↔FLAN ve abstractive↔extractive sistem karşılaştırması, ablation değil.

## 5. Sıkıştırma, uzunluk ve davranış

**Sıkıştırma (denetim R18; [compression_by_system](compression_by_system.csv), [by_fold](compression_by_fold.csv), [by_seed](compression_by_seed.csv)).** Tam metin ortalaması 6.816 kelime.

| | E0 | E1 | G0 | G1 | G2 | G2-alt | L0 | L1 |
|---|---|---|---|---|---|---|---|---|
| Çıktı / tam metin | .013 | .020 | .003 | .034 | .034 | .035 | .041 | .051 |
| Çıktı / model girdisi | .013 | .020 | .032 | .346 | .343 | .362 | .827 | .128 |
| Çıktı / referans | .33 | .53 | .08 | .89 | .88 | .90 | 1.05 | 1.31 |
| Girdi / tam metin | 1 | 1 | .099 | .099 | .099 | .097 | .049 | .400 |
| Fragment density (tam metne göre) | 72.3 | 46.4 | 6.1 | 11.4 | 10.9 | 12.7 | 11.6 | 8.9 |

Tanımlar:
- **Tam metin paydası:** hedeflerden ayrılmış temiz makale metni, tüm bloklar dahil (başlık, paragraf, tablo, şekil başlığı, ek bölümler). Yalnız gövde paragraflarıyla yapılan duyarlılık analizi `ratio_to_fulltext_narrative` sütununda.
- **Model girdisi paydası:** modele verilen bilimsel içerik. Bölüm etiketleri ve makaleden türetilen kısaltma satırı dahil. FLAN'ın 8 kelimelik görev prompt'u, Qwen'in system talimatı ve chat şablonu hariç. E0 ve E1 tam metinden seçim yaptığı için onların girdisi tam metindir. Bölüm etiketleri sayıldığı için L1, kısa bir makalede (PMID 37567463) bütün metni ve etiket satırlarını görür; girdi/tam metin oranı orada 1,003'tür.

**Eski tanımın düzeltilmesi.** Kilitli `ratio_to_source`, `coverage` ve `density` sütunları modelin kendi girdisine göre hesaplandı. Bu tanımla:
- E0/E1'de payda sistemin kendi çıktısı (oran 1,0, coverage 1,0).
- G2-alt'ta payda prompt'u da içeriyor.
- Qwen'de payda system talimatını ve şablonu içeriyor.

Bu sütunlar değiştirilmeden korundu. E0/E1 için bilimsel sonuç olarak **kullanılmamalı**. Yeni değerler [oof_compression.csv](../oof_compression.csv) dosyasında, ayrı sütunlarda.

**Kesilme ve tekrar ([T15](T15_truncation_repetition.csv), [F4](figures/fig4_length_repetition_truncation.svg)).**
- Fine-tuned FLAN çıktılarının %82–89'u 383 token tavanında EOS olmadan kesiliyor. Ortalama tekrarlı trigram oranı .38–.49 (TD-010).
- Qwen'de bu oranlar: tavanda kesilme L0 %0, L1 %3; tekrar .04–.05.
- L1'in EOS'suz kesilen 9 çıktısının hepsi girdinin neredeyse sözcüğü sözcüğüne kopyası.
- FLAN sözlüğünde `<` ve bazı Yunan harfleri (α, β) yok; bu semboller çıktıda düşüyor (TD-011).

**BERTScore kırpması ([T16](T16_bertscore_truncation.csv)).**
- 510 tokeni aşan çift oranı: L1'de %42, diğer sistemlerde %12–13 (çoğu referans tarafında).
- Duyarlılık analizi (iki tarafı da kırpılmamış çiftler): L1 − L0 +0,017. Kırpma, L1'in farkını büyütmüyor.

**Sayısal bilgi zinciri ([T17](T17_number_chain.csv), [F3](figures/fig3_number_chain.svg)).** Otomatik dizge eşleştirmesine dayanan bir işaretçidir.
- Referans abstract'lardaki 1.989 sayının 1.852'si temiz tam metinde de var.
- Model girdisinde bulunanlar: R-main 1024 822, R-alt 346, L0 516, L1 1.184.
- Çıktıya aktarılanlar (PMID içinde seed ortalaması): G1 352, G2 284, G2-alt 125, G0 37, E1 199, L0 489, L1 744.
- Kaynakta bulunmayan sayı içeren çıktı: L1 18/300, L0 11/300, G1 17/900, G2 18/900.
- Tanım notları:
  - Plan 005 kaydındaki G1 341 değeri farklı bir tanımla hesaplanmıştı; burada seed ortalaması kullanılıyor.
  - E0/E1'in girdisi tam metin olarak düzeltildi; kilitli zincirde kendi çıktılarına göre hesaplanmıştı.
  - Eşleşme bağlamın, birimin ve etki yönünün doğru olduğunu kanıtlamaz.

**Maliyet ([T18a](T18a_cost_runtime.csv), [T18b](T18b_compute_ledger.csv), [F2](figures/fig2_fullft_vs_lora.svg)).**

| | Full FT (G1) | LoRA (G2) | Qwen L1 |
|---|---|---|---|
| Eğitilebilir parametre | 247.577.856 | 884.736 | — (zero-shot) |
| Final iş başına süre | 9,7 dk | 7,2 dk | — |
| Tepe bellek | 15,7 GB | 11,7 GB | 8,9 GB |
| Çıktı başına üretim | 1,5 sn | 1,9 sn | 82,2 sn |

- Checkpoint: full FT durumu 2,97 GB, en iyi ağırlıklar 0,99 GB; LoRA 10,8 MB. Full FT ağırlıkları OOF sonrası silindi.
- Plan 005 toplamı 26,04 saat ve 71,10 CU (L4, 2,73 CU/saat).

## 6. Hata analizi (durum: araştırmacı doğrulaması bekliyor)

**Örneklem.** Değiştirilmedi.
- FLAN: 22 birincil + 26 yedek (D-021).
- Qwen ek örneklemi: 12 birincil + 12 yedek (D-022).
- Örneklem parmak izi `ffa32d04…`.

**Başarısızlık kriterleri.** `p005-failure-criteria-v1`, sha `795bddaf…`, insan değerlendirmesi başlamadan sabitlendi. Metin `src/task_a_review.py` içindeki `CRITERIA` ve Plan 005 S6'da.

**Araçlar.**
- İnceleme ekranı (Git dışı): `runs/plan005-main/eval/review/task_a_failure_review.html`.
- Araştırmacı dışa aktarımından tabloları üreten komut:
  ```
  uv run --group pilot python -m src.task_a_review summarize --decisions <export.json> --draft runs/plan005-main/eval/review/agent_draft.json
  ```
  Bu komut `results/plan005/review/` altına öğe, hata, kategori ve kaynak tabloları ile agent–araştırmacı uyum özetini yazar.

**Agent ön incelemesi.** 34 birincil örneğin hepsi tam metne bakılarak incelendi. Bunlar öneridir, araştırmacı tarafından doğrulanmadı; etiket listesi [agent_draft_labels.csv](../review/agent_draft_labels.csv).
- Agent önerisi: 29 başarısız, 3 kararsız, 2 başarısız değil.
- Öne çıkan desenler (rapora ancak araştırmacı onayından sonra taşınmalı):
  - Girişteki önceki çalışma bulgusu bu çalışmanın sonucu gibi sunulmuş: FLAN G2-alt (baştan kesim) örnekleri ve Qwen L1'de bir örnek.
  - Uydurma sayılar:
    - flan-01: kaynakta olmayan p değeri ve ters çevrilmiş sonuç.
    - flan-17: uydurma örneklem büyüklüğü ve RCT olarak sunulan randomize olmayan tasarım.
    - qwen-01: L1'de uydurma AUC değerleri (kaynakta 0,750/0,700, çıktıda 0,85/0,83).
    - qwen-10: L0'da yanlış örneklem büyüklüğü (n=140, gerçekte 406).
  - Temsil kaynaklı ana sonuç kayıpları: sonuç paragrafları girdiye ulaşmamış.
  - FLAN'da tekrar döngüsü ve tavanda kesilme.
  - TD-011 sembol kayıpları (±, <, α, β).
- Örneklemdeki 9 sayı işaretinin agent sınıflaması: uydurma 5, biçim farkı 2 (bunlardan biri temiz metindeki 'a17.7%' bitişikliği yüzünden değerlendirme kaynaklı yanlış alarm), tokenizer 1, doğru dış bilgi 1.

**Raporlama dili.** "Agent-assisted, researcher-verified" denmeli; bağımsız insan değerlendirmesi olarak sunulmamalı. Hedefli örneklemden prevalans çıkarılmamalı. Tek değerlendirici ve agent taslağına bağlanma (anchoring) riski sınırlılık olarak yazılmalı. ≥20 başarısız özet şartı, araştırmacının doğrulamasından sonra `review_summary.json` dosyasındaki `requirement_20_met` alanıyla gösterilir.

## 7. Rapora taşınması gereken sınırlılıklar

1. **G2 − G1 tek birincil karşılaştırmadır;** diğerleri ikincil veya keşifsel. Çoklu karşılaştırma düzeltmesi yapılmadı.
2. **Full FT üstünlüğü kurulumla sınırlı:** 3 noktalı LR ızgarası, 10 seçimin 7'si ızgara ucunda, bazı koşular 15 epoch sınırında, q/v r8 LoRA.
3. **G2-alt kendi LR'ını seçmedi;** G2'nin seçimini devraldı. Bu, G2 lehine hafif bir avantajdır.
4. **FLAN çıktıları bozuk:** çıktıların %82–89'u tavanda kesiliyor ve yoğun tekrar var (TD-010). Referansların %64'ü tavandan uzun. Ağırlıklar silindiği için yeniden decoding, yeniden eğitim gerektirir.
5. **TD-011:** FLAN sözlüğünde bilimsel semboller (<, α, β, ±) yok.
6. **Qwen L1 otomatik metriklerde en yüksek.** Ancak 9 çıktı EOS'suz kopya, kaynakta olmayan sayı işareti 18/300 ve örneklemde en az bir uydurma AUC vakası var (araştırmacı doğrulaması bekliyor).
7. **ROUGE/BERTScore factuality ölçmez.** Yüksek skor, sadık bir abstract anlamına gelmez.
8. **Qwen ile FLAN karşılaştırması çok etmenlidir:** kapasite (7B / 248M), eğitim, kaynak kapsamı (512 / 1024 / 4096) ve çıktı tavanı (1024 / 383) birlikte değişiyor.
9. **BERTScore 510 token kırpması:** L1 çiftlerinin %42'si kırpılıyor; duyarlılık analizi T16'da.
10. **OA/CC BY ve karışık çerçeve yanlılığı:** sonuçlar PD literatürünün tamamına genellenemez.
11. **Ön eğitim kontaminasyonu dışlanamaz:** Qwen'in eğitim verisi 2023–2024 PMC OA makalelerini içeriyor olabilir. Bu bir test değil, sınırlılıktır.
12. **Bootstrap aralıkları eğitilmiş modellere koşulludur.** Fold SD tek başına güven ölçüsü değildir.
13. **Tek değerlendirici ve agent desteği.** `study_class` etiketleri eksik (TD-006). Alan uzmanı anotasyonu yok.

## 8. Kullanılan model, veri, kod, yapay zekâ araçları ve servisler — beyan taslağı

> Araştırmacı, aşağıdaki listede yalnız gerçekten kullanılan araçları bırakmalıdır.

- **Hazır modeller:**
  - google/flan-t5-base, rev `7bcac572…`, Apache-2.0.
  - Qwen/Qwen2.5-7B-Instruct, rev `a09a3545…`, Apache-2.0; 4-bit NF4 ile çalıştırıldı.
  - FacebookAI/roberta-large, yalnız BERTScore için.
  - Pilotta yalnız denenenler: BioBERT (seçici), BioBART, LongT5.
- **Kütüphaneler:** PyTorch, Hugging Face transformers, peft, bitsandbytes, accelerate, rouge-score 0.1.2, bert-score, matplotlib. Sürümler `uv.lock` dosyasında.
- **Veri:** NCBI PubMed (E-utilities: ESearch/EFetch/ELink) ve PMC OAI-PMH üzerinden yalnız açık erişimli, makale düzeyinde CC BY/CC0 lisanslı tam metinler. Her makale PMID/PMCID/DOI ile atıflanır. İletişim adresi kodda ve çıktılarda yer almaz.
- **Hesaplama ve servisler:** Google Colab (NVIDIA L4), Google Drive (artifact depolama), GitHub (özel depo).
- **Yapay zekâ araçları (araştırmacı doğrulamalı):**
  - Kodlama ajanları: Claude Code, Codex.
  - Literatür taraması: ChatGPT Deep Research. Raporlar yalnız ipucu olarak kullanıldı; birincil kaynak doğrulaması ayrıca yapıldı.
  - Hata analizi ön incelemesi Claude Code tarafından yapıldı. Ön inceleme etiketleri araştırmacı kararlarından ayrı tutuldu; nihai kararları araştırmacı verdi.
  - Bilimsel seçimler, deney onayları ve rapordaki iddialar araştırmacının sorumluluğundadır.
- **Tıbbi uyarı:** Bu çalışma yalnız bir doğal dil işleme ders projesidir. Üretilen özetler ve sentezler tıbbi tavsiye değildir; klinik karar için kullanılamaz. Otomatik özetler bilimsel hata ve uydurma sayı içerebilir.

## 9. Tablo ve şekil dizini

| Dosya | İçerik |
|---|---|
| T01a, T01b | Sorgu çerçeveleri, yıl sayımları, kabul aşamaları |
| T02 | Metadata şeması ve doluluk |
| T03a, T03b | Lisans dağılımı, eleme kapıları |
| T04 | 300/10/7 ve yıl dağılımı |
| T05 | Temsiller ve bölüm payları |
| T06 | Fold ve aile izolasyonu |
| T07 | Modeller ve hiperparametreler |
| T08, T09, T19 | HPO seçimleri, early stopping, epoch bazında validation NLL |
| T10 | Decoding validation |
| T11, T12 | Sekiz sistem, fold ortalamaları ve SD |
| T13, T14 | Bootstrap karşılaştırmaları (birincil/ikincil), ablation'lar |
| compression_* | Sıkıştırma ve uzunluk (sistem, fold, seed) |
| T15, T16, T17 | Kesilme/tekrar, BERTScore kırpması, sayı zinciri |
| T18a, T18b | Süre, VRAM, checkpoint, CU |
| figures/fig1–fig6 (SVG + 300 dpi PNG) | Ana performans; full FT vs LoRA; sayı zinciri; uzunluk/tekrar/kesilme; öğrenme eğrileri; ablation farkları |

## 10. Doğrulanmamış veya erişilemeyen noktalar

- Ders sorumlusunun konu onayı (D-011) ve D-004'ün bu daldaki durumu açık. Bu belge ikisini de kapatmaz.
- Colab koşu hash'leri yeniden hesaplanmadı; Plan 005 kayıtlarına dayanılıyor. GPU belirlenimliliği gösterilmedi.
- Qwen üretim süreleri ve checkpoint boyutları Plan 005 kayıtlarından alındı (T18a'da kaynak sütunu var).
- Manuel hata etiketleri ve 1–3 insan puanları henüz yok.
