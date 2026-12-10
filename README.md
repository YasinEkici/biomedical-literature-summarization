# Biomedical Literature Summarization

Araştırma konusu Parkinson hastalığıdır; en az 200 geçerli kayıt hedefiyle makale özetleme ve PMID bağlantılı literatür sentezi projesi. Nihai korpus büyüklüğü ve ders sorumlusu konu onayı takibi [DECISIONS](docs/DECISIONS.md) içindedir; kaynak haritası [PROJECT_CONTEXT](docs/PROJECT_CONTEXT.md) dosyasındadır.

Son tamamlanan: [Plan 002 — Methodological Literature Verification and Reference Archive](docs/exec-plans/completed/002-methodological-literature-verification-reference-archive.md). S0–S2 kabul edildi; geniş bilimsel incelemeler ilgili gelecek planlara devredildi (D-014). Aktif Plan 003 kapanış incelemesinde: 300 ana makale + 10 bağımsız pilot ve 7 kabul edilmiş rezerv hazır (D-017). Kaynak veri ve hash/provenance hazır; model girdisi hazırlığı sonraki plana ait. Edinim durdu; main merge araştırmacı onayını bekler. Agent girişi: [AGENTS.md](AGENTS.md); Claude Code girişi: [CLAUDE.md](CLAUDE.md).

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

İlk kurulum paket gerektiriyorsa internet erişimi gerekir; Plan 000 ortamı harici Python bağımlılığı içermez. Linux/Colab proje yorumlayıcısı `.venv/bin/python` olur. Mevcut notebook çekirdeğine paket kurmak yerine uv'nin proje ortamındaki Python kullanılır. Model/GPU paketleri ilgili sonraki planlarda eklenir.

## Colab

[Minimal bootstrap notebook'u](notebooks/000_colab_bootstrap.ipynb) CPU runtime içindir. Araştırmacı plan dalında yayımlanan belirli commit'i seçer; erişim private repo için yetkili credential helper üzerinden sağlanır. Token URL'ye veya hücreye yazılmaz. Notebook uv sürümünü manifestten okur, `uv sync --locked` çalıştırır ve ortam raporunu gösterir. İsteğe bağlı Drive kontrolü yalnız araştırmacının belirlediği geçici alanda sentetik dosya yazıp okur.

Notebook GPU eğitimi, model indirme veya bilimsel deney içermez. Araştırmacının sunduğu gerçek Colab/Drive raporu ve doğrulaması tamamlanan Plan 000 içinde kayıtlıdır.

## Dosyalar ve Git

Gelişen proje belgeleri, protokoller, planlar ve doğrulanmış literatür notları sürüm kontrolüne dahildir. Orijinal yönerge DOCX'i, ham Deep Research raporları, makale PDF'leri, veri, checkpoint ve secret'lar yerelde/izinli Drive alanında kalır; `.gitignore` bunları dışlar. Yerel kaynakların bulunmaması yeni checkout'ta beklenir; kaynak haritası nerede kullanıldıklarını açıklar.

Git işleyişi ve yazarlık kuralları [kanonik Git politikasında](docs/AGENT_WORKFLOW.md#git-and-branch-policy) tanımlıdır. Agent rutin plan dalı işlemlerini yönetir; `main`'e merge açık araştırmacı onayını bekler. GitHub Desktop araştırmacının takip ve manuel kontrol arayüzüdür.
