# Görev B | Rapor ve sunum devri

Önce [sonuçları](TASK_B_FINAL_RESULTS.md), [uyum matrisini](TASK_B_REQUIREMENTS_AUDIT.md) ve [üretim kökenini](TASK_B_MODEL_AUTHORSHIP.md) okuyun. Raporun yöntem bölümü için [deney geçmişi](TASK_B_EXPERIMENT_HISTORY.md), tartışma için [literatür](TASK_B_LITERATURE_COMPARISON.md) ve [sınırlılıklar](TASK_B_LIMITATIONS.md) kullanılır.

**Teslim önerisi** E’yi araştırmacı kontrolünden sonra açık post-hoc etiketiyle verin. D’yi dondurulmuş karşılık olarak saklayın. Deney sonucu 0/8. Tek ekleme, mevcut Qwen cümlesinin iki açık öncülle okunmasıdır. Yeni sonuç, model başarısının bağımsız doğrulaması sayılamaz.

## Özel dosyalar

Plan 006 kökünden `runs/plan006/atomic/b62776b903750f46/`. A_raw.json, B_mechanical.md, C_verified.md, D_integrated.md ve E_posthoc_integrated.md. review.html yalnız D’yi içerir. E değişikliği için E_review.html, E_provenance.csv ve E_sources.csv kullanılır. Ham metin ve kanıtlar özel kalır. Araştırmacı kararı henüz yok.

## Şekil seçimi

| Dosya gövdesi | Sunumda anlatılacak ayrım | Tablo |
|---|---|---|
| 01_architecture | Kaynak planlama ile bilimsel üretim | coverage.csv |
| 02_pilots | Geçerli biçim ve bilgi kaybı | pilots.csv |
| 03_support | Farklı üretim koşullarında önerme desteği | support.csv |
| 04_coverage | Girdi, seçim ve kaynak katkısı | coverage.csv |
| 05_themes | Otomatik etiketlerin yıl içi payı | themes.csv |
| 06_versions | Model üretimi ve sonradan seçim | versions.csv |

SVG vektör, PNG 3600 × 2025 ve 300 DPI. Özgünlük kaydı için model adını, seçimi ve agent denetimini şekil altında belirtin. Tek slaytta yer varsa 04 ile 06’yı önceleyin. Süre ve doğrulama kapsamı runtime.csv ve relations.csv içinde.

Yeniden üretim için özel girdiler ve dondurulmuş A–D ile proje kökünde `python -B -m src.task_b_handoff`, ardından mevcut Matplotlib ve Pillow ortamında `python -B scripts/plan006_figures.py`. Ortak bağımlılıklar değişmedi.
