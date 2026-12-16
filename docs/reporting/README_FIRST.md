# Önce oku · Rapor ve sunum hazırlığı

**v1.0 · 16 Aralık 2026 · Etkin** · Plan 007’nin giriş noktası ve uyuşmazlık çözümü.

**Kapsam** 005 @ 09ebab5 ve 006 @ e5b57c7 · **İlk sürüm** 007 entegrasyonu.

**Dayanak** 16 Aralık talimatı, düzeltilmiş v4, yerel iki deney dalı, birleşim 90dd51c.

**Claude yalnız sunumdan sorumlu.** Bu sürüm deney sonrasındaki hazırlık paketidir. Ana belgeler `docs/reporting/` içindedir. Sunum klasörü salt okunur bir kopyadır. Kopyadaki içerik yetersizse yalnız ilgili birincil kaydı aç. Yeni olgu türetme. Sonradan gelen insan kararını önce ana kayıtlara işle, ardından yeni sürüm oluştur.

## Zorunlu sıra

1. Bu dosya → [ders ve açık koşullar](SUBMISSION_REQUIREMENTS.md) → [bilimsel sınırlar ve yasaklı iddialar](SCIENTIFIC_TRUTH.md). H1–H3 kontrol edilmeden insan sonucu, onay veya teslim iddiası kurulamaz.
2. [Anlatı ve sözlük](PAPER_NARRATIVE_FRAMING.md) → [yazım kuralları](AGENT_REPORT_RULES.md) → [iş akışı](PAPER_WORKFLOW.md). Prompt tek başına yazım izni veya kanıt kaynağı oluşturmaz.
3. [Kanıt haritasındaki düzeltmeler](PROJECT_EVIDENCE_MAP.md) → [literatür matrisinin kullanım kuralları ve kullanılan satırlar](LITERATURE_COMPARISON_MATRIX.md) → [seçilen şekil ve tablo satırları](FIGURE_TABLE_INVENTORY.md).
4. Claude [sunum kılavuzunu](PRESENTATION_GUIDE.md), ardından pakette `TASK_B_FINAL_RESULTS.md`, `TASK_B_MODEL_AUTHORSHIP.md`, `TASK_B_LIMITATIONS.md` ve E’yi okur. A için `TASK_A_REPORT_HANDOFF.md` §2–7’yi haritanın düzeltmeleriyle kullanır. Codex sonraki rapor görevinde `REPORT_OUTLINE.md` ve ilgili özgün kanıtları okur.
5. Gerektiğinde B rapor devri, yöntem geçmişi, rubrik ve karşılaştırma ekleri, A’nın diğer bölümleri, CSV’ler ve görseller açılır. Her sayıda ilgili tabloya dön. Seçilen yayın pasajının sürüm ve konumu matristedir. Yeni iddiada özgün kaynağa git. Bütün depoyu tarama.

## Yetki sıraları

- **Ders ve teslim** — Güncel doğrudan öğretim üyesi talimatı → orijinal düzeltilmiş v4 → doğrulanmış sözlü açıklamalar → yardımcı rehberler.
- **Bilimsel olgu** — Dondurulmuş protokol ve gerçek çıktı → doğrulanmış tablo ve değerlendirme kodu → karar, claim ve deney kayıtları → SCIENTIFIC_TRUTH ve PROJECT_EVIDENCE_MAP → eski agent özeti.
- **Literatür** — Özgün metin, tablo ve ek → resmî yayıncı ve doğrulanmış sürüm → doğrulanmış paper note ve registry → eski araştırma raporları.
- **Anlatı** — Doğrulanmış kanıt → PAPER_NARRATIVE_FRAMING → AGENT_REPORT_RULES → hedefe özgü outline veya guide.

Çelişkide birincil kanıtı incele, farkı haritaya işle ve ilgili özeti düzelt. Protokol neyin planlandığını, çıktı neyin gerçekleştiğini gösterir. Ayrışmaları saklama. Doğrulanamayan iddiayı kesin dille kullanma. Anlatı kanıtı değiştirmez.

## Sürüm ve sahiplik

v1.0 ilk bütünleşik hazırlık. Her belgenin başındaki deney çifti geçerlidir. Değişiklikte tarih, gerekçe ve etkilenen kimlikleri ilgili belgeye ekle. `MANIFEST.csv` sunum kopyasında köken yolu, sürüm ve SHA-256’yı taşır. A tabloları paket kökünde, şekilleri `figures/` içinde. B tabloları ve şekilleri kökte. `TASK_A_REPORT_HANDOFF.md` içindeki `../` göndermeleri özgün depoya aittir. `REPORT_OUTLINE.md` yalnız rapor çalışma alanındadır. Özel model metni, insan denetimi ve kimlik bilgilerini herkese açık paylaşma. Bu klasörü Ekampüs teslim arşivi yerine kullanma.
