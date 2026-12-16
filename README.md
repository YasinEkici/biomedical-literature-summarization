# Biomedical Literature Summarization

Araştırma konusu Parkinson hastalığıdır; en az 200 geçerli kayıt hedefiyle makale özetleme ve PMID bağlantılı literatür sentezi projesi. Nihai korpus büyüklüğü ve ders sorumlusu konu onayı takibi [DECISIONS](docs/DECISIONS.md) içindedir; kaynak haritası [PROJECT_CONTEXT](docs/PROJECT_CONTEXT.md) dosyasındadır.

Tamamlanan [Plan 003](docs/exec-plans/completed/003-parkinson-corpus-construction-data-quality.md); D-006: **300 ana + 10 bağımsız pilot + 7 kabul edilmiş rezerv**. Tamamlanan [Plan 004 — Document Representation & Model Feasibility Pilot](docs/exec-plans/completed/004-document-representation-model-feasibility-pilot.md) temiz kaynak, temsil ve Colab pilotunu kapsar. Kaynak korpus değişmez; S3 Colab koşuları ve S4 bilimsel değerlendirme tamamlandı. Plan 004 kapandı.

**Etkin [Plan 007](docs/exec-plans/active/007-final-integration-reporting.md)** · [Rapor ve sunum hazırlığı](docs/reporting/README_FIRST.md). Görev A ve B deneyleri bütünleştirildi. Plan 005 manuel hata kontrolü ve Plan 006 sentez doğrulaması araştırmacıda. Onay ve teslim durumu [gereksinim kaydında](docs/reporting/SUBMISSION_REQUIREMENTS.md). Girişler [AGENTS.md](AGENTS.md) ve [CLAUDE.md](CLAUDE.md).

Plan 000'ın yerel ve Colab/Drive teknik kontrolleri geçti; araştırmacı kapanışı onayladı. Kanıt ve sonraki aşamalara devredilen takip maddeleri tamamlanan plandadır.

## Yerel kurulum

Python 3.11+ ve uv gerekir. Bootstrap için kullanılan uv sürümü `pyproject.toml` içindeki `[tool.project-bootstrap]` alanında kayıtlıdır. Yerel ve Colab bağımlılıkları aynı `pyproject.toml` ve `uv.lock` ile yönetilir.

Repository kökünde:

```powershell
$env:UV_CACHE_DIR = Join-Path (Get-Location) '.cache/uv'
uv sync --locked --no-python-downloads
uv lock --check --offline
uv run --locked --offline python scripts/check_environment.py
uv pip check --python .venv/Scripts/python.exe
```

İlk kurulum internet gerektirebilir; temel bootstrap bağımlılıksız kalır. Onaylı bilimsel pilot grubu aynı kilitte `uv sync --locked --group pilot --python 3.12` ile kurulur. Notebook kernel'ini değiştirmek yerine uv ortamının Python'ı kullanılır. Windows CPU ve Linux CUDA 12.6 torch kaynakları kilitte platforma göre ayrılır.

## Colab

[Minimal bootstrap notebook'u](notebooks/000_colab_bootstrap.ipynb) CPU runtime içindir. Araştırmacı plan dalında yayımlanan belirli commit'i seçer; erişim private repo için yetkili credential helper üzerinden sağlanır. Token URL'ye veya hücreye yazılmaz. Notebook uv sürümünü manifestten okur, `uv sync --locked` çalıştırır ve ortam raporunu gösterir. İsteğe bağlı Drive kontrolü yalnız araştırmacının belirlediği geçici alanda sentetik dosya yazıp okur.

Notebook GPU eğitimi, model indirme veya bilimsel deney içermez. Araştırmacının sunduğu gerçek Colab/Drive raporu ve doğrulaması tamamlanan Plan 000 içinde kayıtlıdır.

[Plan 004 bilimsel notebook'u](notebooks/004_representation_pilot.ipynb) GPU runtime içindir; aynı bootstrap mantığını kullanır. Yerel `data/processed/plan004/plan004-colab-input.zip` dosyasını Drive proje klasöründe `artifacts/plan004/` altına yükleyin. Notebook'ta commit SHA ve Drive proje yolunu girip hücreleri sırayla çalıştırın; çıktı `pilot-delivery/` altında korunur ve son hücreden ZIP olarak alınır. Detay, bütçe ve gerçek koşu durumu tamamlanan Plan 004 içindedir.

[Plan 005 notebook'u](notebooks/005_task_a.ipynb) aynı bootstrap düzenini kullanır. `python -m src.task_a_data --bundle` ile üretilen `data/processed/plan005/plan005-colab-input.zip` Drive'da `artifacts/plan005/` altına yüklenir. `MODE` seçimi, CU tarifesi ve kuyruk kuralları aktif Plan 005'tedir.

## Dosyalar ve Git

Gelişen proje belgeleri, protokoller, planlar ve doğrulanmış literatür notları sürüm kontrolüne dahildir. Orijinal yönerge DOCX'i, ham Deep Research raporları, makale PDF'leri, veri, checkpoint ve secret'lar yerelde/izinli Drive alanında kalır; `.gitignore` bunları dışlar. Yerel kaynakların bulunmaması yeni checkout'ta beklenir; kaynak haritası nerede kullanıldıklarını açıklar.

Git işleyişi ve yazarlık kuralları [kanonik Git politikasında](docs/AGENT_WORKFLOW.md#git-and-branch-policy) tanımlıdır. Agent rutin plan dalı işlemlerini yönetir; `main`'e merge açık araştırmacı onayını bekler. GitHub Desktop araştırmacının takip ve manuel kontrol arayüzüdür.
