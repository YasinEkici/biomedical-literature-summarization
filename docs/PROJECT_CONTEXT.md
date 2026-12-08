# Project Context

Güncel kapsam ve onaylı tercihler [DECISIONS](DECISIONS.md) içindedir. [Plan 000](exec-plans/completed/000-project-initialization.md) tamamlandı; aktif [Plan 001](exec-plans/active/001-disease-selection-feasibility.md) araştırmacı tarafından onaylandı. Tek hastalık/en az 200 geçerli kayıt kararı D-001'dir. Hastalık henüz seçilmedi; gerçekleşen bilimsel sorgu ve sonuçların durumu aktif planda tutulur.

Plan 000'ın ortam/Colab/Drive kabul kanıtı doğrulandı ve araştırmacı kapanışı onayladı. Bu doğrulama bilimsel deney sonucu değildir; ayrıntılar tamamlanan planda tutulur.

## Kaynak haritası ve otorite

| Kaynak | Rol |
|---|---|
| Yerel `NLP_Donem_Projesi_Biyomedikal_Metin_Ozetleme_duzeltilmis_v4.docx` | Dersin zorunlu teslimleri; Git dışında tutulan özgün girdi. |
| [ULTIMATE_PROJECT_GUIDE_v1.1.md](ULTIMATE_PROJECT_GUIDE_v1.1.md) | Bilimsel ana rehber; güncel araştırmacı kararlarıyla birlikte okunur. |
| [AGENT_WORKFLOW.md](AGENT_WORKFLOW.md) | Çalışma, slice, onay ve dal metodolojisi. |
| [MODEL_TRAINING_PROTOCOL.md](MODEL_TRAINING_PROTOCOL.md) | Taslak eğitim/inference/runtime sözleşmesi; yürütülmüş deney değildir. |

Güncel araştırmacı kararları eski belge önerilerini ilgili konuda günceller. Kalan farklılıklar aktif planda görünür tutulur; kapsam kendiliğinden değişmez. Görev B'nin model kullanım koşulu D-004'te açık araştırma kararıdır; altyapıyı engellemez.

## Çalışma alanları

GitHub kod, config, notebook ve gelişen proje dokümantasyonunu taşır. Colab çalıştırıcıdır; çekirdek bilimsel mantık ileride `src/` içinde tutulur. Drive izinli büyük artifact'lerin kalıcı deposudur; mantıksal yol/sürüm/hash kullanılır. Git yetkisi/yazarlığı için [AGENT_WORKFLOW §7](AGENT_WORKFLOW.md#git-and-branch-policy) ve D-007 geçerlidir; `main`'e merge açık araştırmacı onayını bekler.

Yerel `literature/current/` ve `literature/legacy/` ham araştırma raporları Git dışındadır; başka checkout'ta bulunmaları beklenmez. Bunlar birincil yayın doğrulaması değildir. [Literatür registry](literature/registry.yaml) ve kullanılan kaynakların `literature/papers/<paper_id>/note.md` notları Git'e uygundur. Makale PDF'leri Git dışındadır.

Kararlar DECISIONS, bilimsel iddialar [CLAIMS](CLAIMS.md), gerçek teknik eksikler [tech-debt](exec-plans/tech-debt.md), uygulama kanıtı ilgili plan içinde tutulur. DATA ve EVALUATION_PROTOCOL belgeleri ilgili aşama gelince açılır; ek araştırma planı veya protokol kopyası üretilmez.
