# Birincil kanıt haritası

**v1.0 · 16 Aralık 2026 · Etkin** · Kaynak çözümleme, sürüm ve düzeltmeler. Sayıların yorumu SCIENTIFIC_TRUTH’ta.

**Kapsam** 005 @ 09ebab5 ve 006 @ e5b57c7 · **İlk sürüm** 007 entegrasyonu.

**Dayanak** Yerel A ve B çalışma ağaçları, 90dd51c birleşimi, ham çıktı parmak izleri, ilgili değerlendirme kodu.

## Kökler ve sürümler

- A = `D:\Python Projects\biomedical-literature-summarization` @ `09ebab5e8b974be05c3cd69b52d446651876c114`. B = aynı yolun `-task-b` eki @ `e5b57c78abcf1a673f8d49eca3590aa30c49ddb4`. Entegrasyon `-final`. İzlenen yollar entegrasyondan, özel data/runs yalnız ilgili orijinal kökten okunur.
- T = `results/plan005/report_tables/`, U = A `runs/plan005-main/`, V = `results/plan006/report_handoff/`, W = B `runs/plan006/atomic/b62776b903750f46/`. Paket kökünde T ve V altındaki tablolar dosya adıyla, E özgün adıyla bulunur.
- Ders v4 A `docs/` SHA-256 `198c4e72844b44fa03dcc3d369a8697488c0dd9136d5e046d8768aad01eb528b`. İki tablonun ve metnin denetimi SUBMISSION_REQUIREMENTS içinde. 000–004 kapanışları `docs/exec-plans/completed/`, 005–007 durumları `active/` içinde.
- 005 `configs/plan005_task_a.json` models, training, decoding, qwen, evaluation, locked_recipe. FLAN `7bcac572ce56db69c1ea7c8af255c5d7c9672fc2`, Qwen `a09a35458c702b33eeacc393d103063234e8bc28`, RoBERTa `722cf37b1afa9454edce342e7895e588b6ff1d59`. Eğitim a70be52, Qwen e1ed5b4. 006 `configs/plan006_task_b{,_reference,_synthesis,_compare,_final,_atomic}.json`. v4 cb003d2, T2 2ed2f1b, v5 bad799f, D 083d378. v5 seed 6006, bütçe 10240/128, NF4 greedy, tekrar cezası 1,05. Geçmiş çalıştırma ile devir commit’ini ayır.

## İddia → dosya → alan

|Kayıt|Birincil konum ve kontrol|
|---|---|
|K1|`results/feasibility/plan003_acquisition.json#corpus_release`, `article_audit.csv`, `configs/plan003_corpus.json`, T01–04. U `delivery/task_a_package/corpus/corpus_manifest.csv` ve `data/task_a_clean_dataset.jsonl` içinde pmid, pmcid, license, author_abstract_reference, clean_body_blocks. `src/feasibility.py`, `ncbi_policy.py`, `corpus_acquisition.py`, `jats_parser.py`, `corpus_quality.py` (src altında).|
|K2–3, P1|A `data/processed/plan005/` altında `splits.json` folds, groups, balance_keys, split_seed, `representations.jsonl` name/passage_ids ve `qwen_inputs.jsonl` L0/L1.passage_ids. `results/feasibility/{s3_sample,plan003_development_exposure}.json`. `results/plan004/` ve `results/plan005/{pilot_units,qwen_pilot}.csv`. `src/task_a_data.py`.|
|A1|`results/plan005/training_jobs.csv` role, fold, arm, seed, best_epoch, stop_reason, best_val_nll. `decoding_validation.csv` selected/decoding/cap_rate. T08–10/19. `src/task_a_train.py`.|
|A2–8|U `eval/scores.jsonl` SHA-256 `bf355bcf249964c8d773513b36d90d1dfcf48f977a61b79e313896fa6d23bf68`. system, seed, pmid, rouge1_f, rouge2_f, rougeL_f, rougeLsum_f, bertscore_f. U `eval/summary.json` folds/bootstrap/length_link, `eval/bertscore.jsonl`. `results/plan005/oof_{system_summary,fold_means,paired_bootstrap,length_link}.csv`. system/baseline, metric, estimate, n_pmids/n_clusters, ci_low/high, wins/ties/losses. `src/task_a_eval.py` cluster_bootstrap, lsum. T11–14.|
|A9–12|T18a source, minutes_per_job_mean, peak_allocated_gb_max ve T18b charged_hours/cu. T15 cap_reached_rate ve ended_with_eos_rate ayrı. Ortak koşul scores satırlarında. T16 pairs_truncated_rate, T13 bertscore_f_untruncated. `results/plan005/oof_compression.csv` ratio_to_fulltext, ratio_to_model_input, ft_coverage, ft_density. T17 transferred_to_output_total. `src/task_a_posthoc.py` ve `src/task_a_report.py`.|
|H1|`src/task_a_review.py` CRITERIA, `results/plan005/failure_review{,_qwen}.csv` ve `review/agent_draft_labels.csv`. U `eval/review/task_a_failure_review.html` ve `agent_draft.json`. Araştırmacı dışa aktarımı sonrası `results/plan005/review/review_summary.json` requirement_20_met aranır. Henüz yok.|
|BP, B2|V pilots, coverage, `TASK_B_EXPERIMENT_HISTORY.md`. B `runs/plan006/task_b_main.jsonl` pmid/sentences. `final/plan006-b0-v4-share.zip` ve `final/plan006-b0-v4-t2-share.zip` içindeki batch verisi chat, votes, tier. W `E_sources.csv` stage_A, selection, missing, v4_T0, v4_T2, v5_actual, cited.|
|B3–4|W `A_raw.json`, `counts.json#main_first`, `agent_audit.csv` arm/technical/marks/include/researcher ve `decisions.json`. V support, relations. `src/task_b_atomic_audit.py` ve `task_b_assemble.py`. 3B ve 4A ayrıntısı V `TASK_B_FINAL_RESULTS.md`.|
|B5–7, H2|B `runs/plan006/atomic/plan006-b0-v5-share.zip` SHA-256 `b62776b903750f46bd49df07e90467586ab1becb7415f58b24ade1cd6a00e2ad`. W `D_integrated.md`, `D_integrated_provenance.csv`, `E_posthoc_integrated.md`, `E_provenance.csv` call, experiment, prompt_sha, raw_sha, [start,end), text, evidence, citation. `statistics.json` numerator/denominator, `E_review.html`, `results/plan006/b0v5_sensitivity.csv`. V versions, runtime, themes. `src/task_b_handoff.py`.|
|D/E kimliği|D SHA-256 `5f4f24f5426e85eec0712f0bfbb7506f021beabb3879eecab255e568297dfd53`. E SHA-256 `8d2707e7f173ffb2e507aee7b7556b799adacf12a36b12f9082ebc18f02a6585`. Sözcük içi müdahale yok.|
|H3, literatür|`docs/DECISIONS.md` D-004/006/011, 006 P006-D01, güncel duyuru. `docs/literature/registry.yaml` paper_id → note_path → archive.path/sha256, P-081 çevrimiçi. Matris yalnız doğrulanan konumlar için geçerli.|

## Öncelikli düzeltmeler · eski devir metinlerini bu sınırlarla oku

1. 005’teki 341 ve 8/10/4 seed 23 işaretleridir. T17 tüm seed’lerde aktarımı PMID bazında ortalar, destek işaretini çıktı bazında sayar. Eski G2-alt BERTScore 0,830 yerine C-007 düzeltmesi ve T11’deki 0,829 geçerli.
2. Kilitli ratio_to_source, coverage, density özellikle E0/E1’de kendine referanslı. G2-alt prompt ve Qwen şablonu eski paydaya girer. Tam metin iddiasında yalnız düzeltilmiş compression ve T17. Sayı eşleşmesine “doğru aktarıldı” deme.
3. A devri §2’de kısa ayarların tamamı için %100 genellemesini T10 sampling satırları desteklemiyor. Tavan ve EOS ayrı olaylar. T16 sistem ortalamalarını çıkararak eşli alt küme farkı elde edilmez, T13 gerekir.
4. A devri §4’te uzunluğa yüklenen payı kullanma. C-007 düzeltmesi ve A4 geçerli. §6–8 ön etiketler ve “nihai kararları verdi” taslak beyanı insan kanıtı değildir. Qwen bağlamı C-008’deki nominal 512 yerine A7’deki kesin pasaj ilişkisiyle anlatılır.
5. 006’da pilot V1–V3 ile B0 sürümlerini ayır. 792 kelimelik editoryal metin, geri çekilmiş 717/643, 57 kelimelik mekanik taslak, T2 258 ve C 382 teslim adayı olamaz. `review.html` D’yi gösterir. E için `E_review.html`. B0-v4 ilk kayıtta birleşik eksik/geçersiz kategorisi B2’de ayrıldı.
6. Altın sentez yoktur. V `support.csv` bilimsel önermeleri, `counts.json` toplu olanları da kapsar. 0/8’den post-hoc 4A çıkarılamaz. İki PMID, iki ayrı ölçümdür. Yeni ilişkiye bağımsız deney etiketi verme.
