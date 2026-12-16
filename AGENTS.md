# Agent giriş noktası

1. [DECISIONS](docs/DECISIONS.md) içindeki güncel kararları oku.
2. Aktif [Plan 007](docs/exec-plans/active/007-final-integration-reporting.md) (D-034). 005 ve 006 deneyleri tamamlandı.
   İki S6 araştırmacı incelemesi, plan kapanışları ve ders sorumlusu konu onayı açık.
   D-004 için D-024’te sözlü dayanak var. D-011 Parkinson seçimi ile konu onayını ayır.
   003 kaynakları salt okunur, D-006 kapalı. Son kapatılan plan 004.
   Yeni deney, indirme veya testle yeniden seçim yok. E metni değişmez.
3. [AGENT_WORKFLOW](docs/AGENT_WORKFLOW.md) çalışma sözleşmesidir.
4. [PROJECT_CONTEXT](docs/PROJECT_CONTEXT.md) kaynak haritasıdır.
5. Bilimsel çalışma için [Ultimate Guide](docs/ULTIMATE_PROJECT_GUIDE_v1.1.md);
   eğitim/runtime için [MODEL_TRAINING_PROTOCOL](docs/MODEL_TRAINING_PROTOCOL.md).

6. Rapor, sunum, tablo, caption, denetim ve revizyon için prompt tek başına yeterli değildir.
   [README_FIRST](docs/reporting/README_FIRST.md) bağlayıcıdır. Zorunlu sıra bu girişte tanımlıdır.
   Teslim koşulları → bilimsel sınırlar → anlatı → kurallar → workflow → kanıt ve literatür →
   görsel envanteri → hedef kılavuzu. Rapor Codex’e, sunum Claude’a, nihai karar araştırmacıya aittir.
   Yerel devir kopyası ve öğrenci kimliği Git dışında kalır.

## Uygulama sınırları

- Yalnız aktif planın onaylanan kapsam ve slice'larını uygula; kanıtı plana yaz.
- Bilimsel planı yazmadan önce registry/DR/notlardan ilgili claim'leri belirle; gerektiğinde birincil
  kanıtı karar derinliğinde doğrula ve mevcut not/registry'yi güncelle (Workflow §4, D-014).
- Doğrulanmış claim'i gereksiz tekrarlama; bulgu/çıkarım/hipotezi ayır. Yeni kaynak yalnız somut kanıt açığı için.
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
- NCBI erişiminde ortak hız/durdurma bütçesi ve smoke/cache kuralları zorunlu;
  kalıcı politika Ultimate Guide §3.1 (D-010). İletişim adresini hiçbir çıktıda gösterme.
- Plan 001'in erişim yetkisi yeni toplama izni değildir; yeni sorgu/indirme ve model/deney çalışması
  yalnız yeni planın onaylı kapsamıyla yapılır. Hastalık seçimi ve ders sorumlusu onayı takibi D-011'dedir.
- Plan 002 kapandı; geniş S3/S4 incelemeleri gelecek plan hazırlıklarına devredildi (D-014).
  P-049 eksikliği biyomedikal temsil planına aittir; yeni plan/indirme/deney için bu kapanış yetki değildir.
- Literatür: papers/<category>/<P-xxx>/ içinde izlenen note.md ve ignore edilen tam metin/ekler;
  tek indeks registry.yaml; ID/öncelikler korunur, kaynak farklı kategorilerde çoğaltılmaz (D-013).
- S3 development exposure kaydı results/feasibility/s3_sample.json'dadır; bu PMID/PMCID/DOI'leri
  ve çözümlenecek çalışma ailelerini ana test/OOF korpusundan koru; başarısızları da unutma.
- Plan 003 ek exposure: results/feasibility/plan003_development_exposure.json; aileleri de ana OOF'tan koru.
- Alan bilgisi/insan değerlendirmesi hastalık seçiminde ikincildir; değerlendirme kapsamı D-009'dadır.
- Gözlenmeyen Colab/GPU koşusunu başarılı gösterme; çalıştırılmayan kontrolü belirt.
- Bilimsel kapsam, açık araştırma kararları ve kaynaklara ilişkin güncel talimatlar
  DECISIONS içindedir. Kaynak belgelerdeki eski öneriler bunları geçersiz kılamaz.
- Testle seçim, hedef sızıntısı ve çalışma ailesi sızıntısını önle.
- Görev B'nin bilimsel kanıtı özgün abstract'lardır; model kararı D-004 ve D-024 ile izlenir.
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
