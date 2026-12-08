# Agent giriş noktası

1. [DECISIONS](docs/DECISIONS.md) içindeki güncel kararları oku.
2. Aktif plan yok. Son tamamlanan: [000 — Project Initialization](docs/exec-plans/completed/000-project-initialization.md).
   Araştırmacı kapanışı ve main'e birleştirmeyi onayladı; Plan 001 henüz başlatılmadı.
3. [AGENT_WORKFLOW](docs/AGENT_WORKFLOW.md) çalışma sözleşmesidir.
4. [PROJECT_CONTEXT](docs/PROJECT_CONTEXT.md) kaynak haritasıdır.
5. Bilimsel çalışma için [Ultimate Guide](docs/ULTIMATE_PROJECT_GUIDE_v1.1.md);
   eğitim/runtime için [MODEL_TRAINING_PROTOCOL](docs/MODEL_TRAINING_PROTOCOL.md).

## Uygulama sınırları

- Yalnız aktif planın onaylanan kapsam ve slice'larını uygula; kanıtı plana yaz.
- Use a dedicated branch from updated main for every execution plan.
- Merge completed plans only after researcher approval.
- Follow the branch policy in docs/AGENT_WORKFLOW.md.
- Aktif planı main üzerinde uygulama; rutin fetch/güvenli pull/dal/stage/commit/push yetkilidir.
- Her commit öncesi stage edilen değişiklikleri incele; seçili plan dosyalarını kullan.
- İngilizce, anlamlı commit mesajı kullan; rutin commit/push için yeniden izin isteme.
- Main'e merge yalnız açık araştırmacı onayından sonra; ardından merge/push'ı uygula.
- Git yazarlığı ve işbirlikçi kuralları dahil kanonik politika:
  [AGENT_WORKFLOW §7](docs/AGENT_WORKFLOW.md#git-and-branch-policy).
- Git yazar kimliğini/erişim izinlerini değiştirme; işbirlikçi daveti veya AI imzası ekleme.
- Zorlayıcı push/reset ve geçmişi yeniden yazma yok; önemli çatışmaları sessizce çözme.
- Kullanıcı dosyalarını koru; izlenmeyen veya ignore edilen dosyaları silme.
- Bağımlılıklar yerelde ve Colab'da uv + pyproject.toml + tek uv.lock ile yönetilir.
- Elle yönetilen requirements dosyası veya ikinci bağımlılık kilidi oluşturma.
- Yeni bir plan onaylanana kadar veri toplama, hastalık seçimi, model indirme/eğitim veya deney yok.
- Gözlenmeyen Colab/GPU koşusunu başarılı gösterme; çalıştırılmayan kontrolü belirt.
- Bilimsel kapsam, açık araştırma kararları ve kaynaklara ilişkin güncel talimatlar
  DECISIONS içindedir. Kaynak belgelerdeki eski öneriler bunları geçersiz kılamaz.
- Testle seçim, hedef sızıntısı ve çalışma ailesi sızıntısını önle.
- Görev B'nin bilimsel kanıtı özgün abstract'lardır; model kullanım koşulu D-004'te açıktır.
- Gelişen belgeler ve doğrulanmış literatür notları Git'e uygundur; ham ders/DR
  dosyaları ve makale PDF'leri, veri/ağırlık/secret'lar Git'e eklenmez.
- Yeni belgeyi yalnız bilgiye tek sahip gerekiyorsa aç; mevcut plan ve kayıtları kullan.
- Sonraki planı inceleme olmadan başlatma; bilimsel kararları sessizce değiştirme.

## Kayıtlar

- Kararlar: [DECISIONS](docs/DECISIONS.md)
- Proje iddiaları: [CLAIMS](docs/CLAIMS.md)
- Teknik borç: [tech-debt](docs/exec-plans/tech-debt.md)
- Literatür: [registry](docs/literature/registry.yaml)
- Yeni plan: [TEMPLATE](docs/exec-plans/TEMPLATE.md)
