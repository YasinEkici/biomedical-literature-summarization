# Project Context

Güncel kapsam ve onaylı tercihler [DECISIONS](DECISIONS.md) içindedir. [Plan 000](exec-plans/completed/000-project-initialization.md) ve [Plan 001](exec-plans/completed/001-disease-selection-feasibility.md) tamamlandı. Araştırmacı Parkinson hastalığını seçti (D-011); ders sorumlusu konu onayı takipte; D-006, Plan 003 kapanışında 300 ana + 10 bağımsız pilot + 7 kabul edilmiş rezerv ile kapandı. S1–S5 kanıtları ve sonraki korpus/parser planına devir tablosu tamamlanan Plan 001'dedir.

[Plan 002 — Methodological Literature Verification and Reference Archive](exec-plans/completed/002-methodological-literature-verification-reference-archive.md) tamamlandı: S0–S2 kabul edildi, 51 yöntemsel ve altı biyomedikal kayıt/konu bazlı arşiv korunuyor. Geniş bilimsel incelemeler gelecek plan hazırlıklarına devredildi (D-014); P-049 Xia biyomedikal temsil incelemesine ait açık kaynak eksiğidir. [Plan 003](exec-plans/completed/003-parkinson-corpus-construction-data-quality.md) S6 dahil tamamlandı ve kabul edildi: 300 ana + 10 bağımsız pilot + 7 kabul edilmiş rezerv (D-006 kapalı). 003 kapanışındaki girdi hazırlığı açığı 004–005 sırasında ele alındı. TD-006 araştırma türü sınırlılığı korunur. [004](exec-plans/completed/004-document-representation-model-feasibility-pilot.md) tamamlandı. [005](exec-plans/active/005-task-a-training-evaluation.md) A değerlendirmesi, [006](exec-plans/active/006-evidence-grounded-literature-synthesis.md) özgün abstract sentezi ve insan kontrolü bekleyen S6 adaylarını taşır. [007](exec-plans/active/007-final-integration-reporting.md) etkin entegrasyon ve raporlama planıdır. [Bağlayıcı belgeler](reporting/README_FIRST.md), [kanıt yolları](reporting/PROJECT_EVIDENCE_MAP.md) ve [teslim durumu](reporting/SUBMISSION_REQUIREMENTS.md) ayrı sahiplerdir. Özel girdiler iki kaynak worktree’de kalır.

Plan 000'ın ortam/Colab/Drive kabul kanıtı doğrulandı ve araştırmacı kapanışı onayladı. Bu doğrulama bilimsel deney sonucu değildir; ayrıntılar tamamlanan planda tutulur.

## Kaynak haritası ve otorite

| Kaynak | Rol |
|---|---|
| Yerel `NLP_Donem_Projesi_Biyomedikal_Metin_Ozetleme_duzeltilmis_v4.docx` | Dersin zorunlu teslimleri; Git dışında tutulan özgün girdi. |
| [ULTIMATE_PROJECT_GUIDE_v1.1.md](ULTIMATE_PROJECT_GUIDE_v1.1.md) | Bilimsel ana rehber; güncel araştırmacı kararlarıyla birlikte okunur. |
| [AGENT_WORKFLOW.md](AGENT_WORKFLOW.md) | Çalışma, slice, onay ve dal metodolojisi. |
| [MODEL_TRAINING_PROTOCOL.md](MODEL_TRAINING_PROTOCOL.md) | Taslak eğitim/inference/runtime sözleşmesi. Gerçekleşen koşular sonuç kayıtlarında. |

Güncel araştırmacı kararları eski belge önerilerini ilgili konuda günceller. Kalan farklılıklar ilgili plan ve karar kaydında görünür tutulur; kapsam kendiliğinden değişmez. D-004’ün sözlü dayanağı D-024’te. Resmî kapanış ve konu onayı varsayılmaz.

## Çalışma alanları

GitHub kod, config, notebook ve gelişen proje dokümantasyonunu taşır. Colab çalıştırıcıdır; çekirdek bilimsel mantık `src/` içinde tutulur. Drive izinli büyük artifact'lerin kalıcı deposudur; mantıksal yol/sürüm/hash kullanılır. Git yetkisi/yazarlığı için [AGENT_WORKFLOW §7](AGENT_WORKFLOW.md#git-and-branch-policy) ve D-007 geçerlidir; `main`'e merge açık araştırmacı onayını bekler.

Yerel `literature/current/` ve `literature/legacy/` ham araştırma raporları Git dışındadır; başka checkout'ta bulunmaları beklenmez. Bunlar birincil yayın doğrulaması değildir. [Literatür registry](literature/registry.yaml) ve kullanılan kaynakların `literature/papers/<category>/<paper_id>/note.md` notları Git'e uygundur. Makale PDF'leri Git dışındadır.

Kararlar DECISIONS, bilimsel iddialar [CLAIMS](CLAIMS.md), gerçek teknik eksikler [tech-debt](exec-plans/tech-debt.md), uygulama kanıtı ilgili plan içinde tutulur. Ölçümlerde gerçek çalışma config ve kayıtları geçerlidir. Ek protokol kopyası üretilmez.
