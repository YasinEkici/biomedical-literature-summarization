# Şekil ve tablo envanteri

**v1.0 · 16 Aralık 2026 · Etkin** · Varlıkların tek dizini, kullanım ve caption kontrolü.

**Kapsam** 005 @ 09ebab5 ve 006 @ e5b57c7 · **İlk sürüm** 007 entegrasyonu.

**Dayanak** T ve V altındaki mevcut CSV, SVG ve PNG dosyaları, kilitli OOF tabloları, 004–006 devir kayıtları.

T = `results/plan005/report_tables/`, V = `results/plan006/report_handoff/`. A şekilleri `T/figures/`, B şekilleri V. Paket içinde T ve V kökü doğrudan klasör köküdür. A alt klasörü `figures/` korunur. Her gövde için `.svg` ve `.png` bulunur. Vektör tercih edilir. PNG’ler 300 DPI, B 3600×2025. Aşağıdaki S numaraları PRESENTATION_GUIDE ile eşleşir.

## Şekiller

|Gövde|Soru, kanıt ve rapor yeri|Sunum ve caption sınırı|
|---|---|---|
|fig1_main_performance|A2, T11. Sekiz sistemin benzerlik ölçütleri, ana bulgular.|S8. 300 PMID, uyarlananlarda 3 seed ortalaması, %95 GA. Fark için fig6.|
|fig2_fullft_vs_lora|A3/A9, T11 ve T18a. Kalite ve maliyet, ana karşılaştırma.|S9. Parametre milyon ve log eksen, dk/final, tepe GB.|
|fig3_number_chain|A12, T17. Sayı aktarımı, hata analizi.|Yedek. Referans sayısı, kelime veya PMID sayısı değil. E1 girdisi temiz kaynak.|
|fig4_length_repetition_truncation|A10, T15. Uzunluk ve tekrar, tanılar.|S11. Kelime, tavan ve trigram oranı. 900/300 çıktı ayrımı, E kollarında tavan tanımsız.|
|fig5_learning_curves|A1, T19. Validation NLL, yöntem eki.|Yedek. 45 final işinde epoch ve en iyi nokta, düşük iyi.|
|fig6_ablation_differences|A3–6, T13–14. Eşli farklar, bulgular.|S10. Soldan sağa etiket yönünü koru. GA sıfır çizgisi, G2−G1 kontrollü birincil, L1−L0 keşifsel.|
|01_architecture|B2–5, coverage/runtime. B yöntemi, süreç şeması.|S12. 54 görev ve 7 ek çağrı. B içinde kaynak seçimi, A özetlerine bağlama.|
|02_pilots|BP, pilots. Geliştirme, yöntem eki.|Yedek. JSON/şema için 10, bilgi için 26. V1 yedeği dahil.|
|03_support|B3, support. Ham önerme desteği, bulgular.|S14. 115 ve 77 önerme, agent, farklı koşullar.|
|04_coverage|B2, coverage. Kaynak erişimi, bulgular.|S13. 300’e göre ayrı kümeler, ardışık eleme gibi açıklama.|
|05_themes|B7, themes. Yıl içi örneklem payları, tartışma.|Yedek. Otomatik etiket, eksik 2026, epidemiyolojik prevalans çıkarma.|
|06_versions|B5–6, versions ve relations. C/D/E, sentez eki.|S15. Cümle, kelime, benzersiz PMID. D sabit ve E post-hoc.|

## T tabloları · her adın uzantısı .csv

|Dosya|İçerik ve kayıt|Rapor / sunum|
|---|---|---|
|T01a_query_frames, T01b_acquisition_stages|K1, tarih, tam sorgu ve sayımlar|Veri ve ek / S3, iki çerçeve|
|T02_metadata_schema|K1, alan ve doluluk|Veri eki / yedek|
|T03a_license_by_role, T03b_exclusion_gates|K1, makale lisansı ve örtüşen dışlama nedenleri|Veri / S3, dışlamalar toplanmaz|
|T04_roles_by_year|K1, rol × yıl|Veri / S3|
|T05_representations|K2, A5–7, bölüm ve token payı|Yöntem / S5|
|T06_folds_family_isolation|K2–3, kat ve denge|Tasarım / S4, qwen_subset planlı yedek|
|T07_models_hyperparameters|A1, sürüm ve ayarlar|Yöntem / S5–6|
|T08_hpo_selection, T09_early_stopping|A1, öğrenme oranları ve durma nedeni|Tasarım / S6|
|T10_decoding_validation|A1, ayar ve validation skorları|Yöntem eki / yedek, test kıyası yok|
|T11_main_results, T12_fold_means|A2, F1, GA, kat ortalaması ve SD|Bulgular ve ek / S7–8|
|T13_comparisons_bootstrap, T14_ablations|A3–8, eşli fark, kazanç, kontrol ve değişken|Bulgular / S9–10|
|T15_truncation_repetition, T16_bertscore_truncation|A10–11, üretim tavanı ve değerlendirme kırpması|Tanılar / S11|
|T17_number_chain|A12, sayı dizgeleri|Hata / yedek|
|T18a_cost_runtime, T18b_compute_ledger|A9, iş ve oturum süresi, GB, CU|Bulgular / S9|
|T19_learning_curves_long|A1, 885 epoch satırı|Ek / fig5 kaynağı|
|compression_by_system, compression_by_fold, compression_by_seed|A10, sözcük, oran, tam metin parçaları|Ana tablo ve duyarlılık eki / S11|

## V tabloları

|Dosya|Rapor / slayt|Kontrol|
|---|---|---|
|pilots.csv|Geliştirme / yedek|BP, şema ve korunum|
|coverage.csv|Bulgular / S13|B2, aşama başına benzersiz PMID|
|support.csv|Bulgular / S14|B3, S tam, P kısmi, U desteksiz, C çelişen|
|relations.csv|Tartışma / S15|B4, iki özel çift. Kilitli sekiz görevin tümü sanma.|
|versions.csv|Ek / S15|B5–6, çağrı, teknik geçiş ve seçilmiş metin|
|themes.csv|Veri / yedek|B7, n/N ve yüzde, dört yıl × sekiz etiket|
|runtime.csv|Yöntem / yedek|B7, saniye, GiB, tahmini CU. A’daki GB ile doğrudan toplama.|

## Ek kaynaklar ve tekrarlar

`results/plan005/` altında `training_jobs, decoding_validation, splits_summary, representation_summary, s3_profile_summary, pilot_units, qwen_pilot` CSV’leri seçim ve geliştirme kanıtıdır. `oof_system_summary, oof_fold_means, oof_paired_bootstrap, oof_length_link, oof_compression` CSV’leri T11–17’nin kaynaklarıdır. Aynı bulguyu iki tablo olarak basma. `g2_seed23_oof_manifest` yalnız kimlik kaydı. `failure_review, failure_review_qwen, review/agent_draft_labels` ve `results/plan006/b0v5_sensitivity.csv` insan sonucu yerine gösterilmez.

`results/plan004/{summary,selection,pred_metrics,paired,retention,units,claims,hierarchy,length}.csv` yalnız P1 geliştirme geçmişi. `results/feasibility/{candidate_summary,s3_candidate_summary,s3_scientific_audit,s3_structural_audit,article_audit}.csv` ilk aday ve kalite denetimleri. Ana veri sayıları T01–04’ten gelir. `results/registry.csv` iç indeks. `E_provenance.csv` ve `E_sources.csv` özel denetim eki. B0 taslaklarından ekran görüntüsü alma. Şekil altında dil, veri sürümü, yön ve komşu metin aynı yorumu taşımalı. Şemayı ölçüm gibi sunma.
