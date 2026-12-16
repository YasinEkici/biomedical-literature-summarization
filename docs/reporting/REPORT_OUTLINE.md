# Teknik raporun bölüm planı

**v1.0 · 16 Aralık 2026 · Etkin** · Codex için sonraki yazım görevinin yapısı ve sayfa bütçesi. Rapor metni değildir.

**Kapsam** 005 @ 09ebab5 ve 006 @ e5b57c7 · **İlk sürüm** 007 entegrasyonu.

**Dayanak** Düzeltilmiş v4 §4–10, güncel duyuru, T01–19, B değerlendirme tabloları ve değişmez E dosyası.

**Hedef 24 sayfa.** Kapak, kaynakça ve ekler dahil planlama varsayımıdır. Öğretim üyesi bu dahil etme ayrıntısını belirtmedi. Biçim ve sayfa akışı doğrulandığında 20–25 sayfa içinde kal. Metinde kaynaklar yazar-yıl, B çıktısında gerçek PMID. Bu bir editoryal tercihtir. Önce README_FIRST.

|Sayfa|Amaç ve soru|Sonuç, dayanak ve görsel|Bağlantı ve sakınılacak çıkarım|
|---|---|---|---|
|1|Kapak, tek başlık ve öğrenci kimliği|Anlatı §1, yerel kapak kaydı. Ders adı. Bilimsel şekil gerekmez.|Başlığı iki paralel görevi kapsayacak şekilde seç. Öğretim üyesi onayı varsayma.|
|2|Öz. Bilgi seçimi hangi kanıtla incelendi?|K1–3, A3, A6, B3–6. Birincil farkı GA ile ver. Editoryal seçimi ve kapsam sınırını koru. Yeni literatür veya tablo gerekmez.|Tek cümlelik soruya bağla. L1 skorunu tek başarı ölçütü yapma.|
|3|Giriş ve problem. Tek sonuç cümlesinde grup ve zaman neden önemlidir?|Y1, P-007/028/063. İki ayrı giriş-hedef çiftini tanımla. Yerleşim önerisi iki sütunlu kısa görev tablosu.|B’nin kaynağına yönel. Kronoloji ve A→B üretim zincirinden kaçın.|
|4–5|İlgili çalışmalar. Seçme, üretim, uyarlama ve atıf hangi sorunları çözer?|P-008/009/010/011, 013/014/065, 073/074/076. Matristen yöntem, veri, ölçüm, yerel soru tablosu. Gerektiğinde P-054.|Dış koşulları K1’e bağla. Puan lig tablosu kurma.|
|6–7|Veri toplama. Yeniden üretilebilir seçim ve haklar nasıl sağlandı?|K1–2, T01–04, P-007/054. Sorgu kavramları, dışlamalar, iki çerçeve, tarih, API, lisans, tekrar ve metadata. Tam sorgu ve PMID dosyalarına teslim ekinde yer ver.|Hedef ayrımına geç. İki sorgu evrenini aynı filtre zinciri gibi gösterme.|
|8–9|Ön işleme ve yöntemler. Metnin hangi bölümü nerede kullanıldı?|K2, P1, A1–2, T05/07. Giriş, yöntem, bulgu ve tartışma, eşit bütçe, TextRank, FLAN-T5, LoRA ve Qwen. P-008/010/013/031.|Kontrollerin sabitlerini tasarıma taşı. Encoder’ı üretici diye tanıtma.|
|10–11|Deney tasarımı ve ölçütler. Seçim ve test nasıl ayrıldı?|K3, A1, A11, T06/08–10/12, fig5 gerekirse. Seed, kontrol noktası, decoding, F1, R-L/Lsum, BERTScore, uzunluk, aile bootstrap. P-019/020/021/062.|Önce birincil farkı belirt. Fold SD’yi güven aralığı sayma.|
|12–13|A sonuçları. Tam uyarlama ve LoRA’nın kalite ve maliyet farkı nedir?|A2–3, A8–9. T11 tablo, fig2 ve T18. Kat sonuçlarını T12 ekiyle birlikte bildir. P-014/065 ile farklı yönleri burada tart.|Maliyet ile kaynak seçimini ayır. Fig1 ile tabloyu gereksiz yineleme.|
|14|Ablation. Uyarlama, bölüm seçimi ve geniş bağlam hangi farkları gösterdi?|A4–7, fig6, T13–14. Her fark için sabitleri ve GA’yı göster. P-007/011.|Üretim uzunluğuna geç. Qwen−FLAN çok etmenli.|
|15–16|Hata analizi. Referansa yakınlık hangi sorunları kaçırıyor?|A10–12, H1. Fig4, T15–17, compression_by_system. P-062/063. Araştırmacı kararıyla ≥20 gerçek başarısız örneğin izlenebilir listesi, kısa iki örnek, hata türü, önem, kaynak ve düzeltme gerekçesi. Tam kayıt teslim ekinde.|Açıkken yalnız yöntem ve otomatik tanıları yaz. İnsan sonuç alanını boş tut. Seçimli örnekten prevalans çıkarma.|
|17|B yöntemi. Altın sentez yoksa iddia nasıl sınanır?|BP, B2–3, P-028/029/072. 01_architecture. Tema, tam abstract, seçim, bağımsız bulgu ve ilişki çağrısı, teknik denetim, atom ve PMID bağı.|Kabul ölçütlerini çıktıdan önce tanıt. Pilot ile B0 sürümlerini ayır.|
|18–19|B sonuçları. Kaç kaynak temsil edildi ve her önerme desteklendi mi?|B2–7, H2, 04_coverage, support ve versions. P-073/074/076. 0/8 ile E’deki tek bağlamsal seçimi ve kaynakların farklı ölçümlerini ayrı göster. B7 yıl eğilimine sınır koy.|Ek A’ya gönder. Son metnin seçilmiş desteğini ham başarı diye verme.|
|20|Ortak tartışma. Ne kaybediliyor ve literatür nerede ayrışıyor?|Y1–2, A3–6, A11, B3–6. P-014/065, P-011, P-073/076/081. Yöntem, rejim ve ölçüte göre benzerlik, fark ve alternatif açıklama. Matrisin kısa seçkisi.|Sınırları ve katkıyı birlikte kur. Aynı koşulda dış üstünlük veya nedensellik çıkarma.|
|21|Sonuç, sınırlılıklar, gelecek ve etik. Hangi soru açık kaldı?|Y1–3, H1–3. Tek konu, OA, son yıl, ön eğitim, tekrar, semantik kırpma, araştırmacı ve agent ayrımı. Model, veri, hizmet, kod ve yapay zekâ beyanı. Klinik kullanım uyarısı.|Özeti kopyalama. Yeni bulgu veya gelecek çalışma sonucu ekleme.|
|22|Kaynakça ve ek dizini. İddialar hangi sürüme dayanıyor?|Matristen yalnız atıf yapılan yayınlar, veri ve kod kaynakları. İki yönlü atıf kontrolü. T12, T13, hata listesi, sorgu dosyaları ve toplu PMID dayanağını dijital ek olarak listele.|Gerekirse kaynakça 23’e taşar, toplam 25. İç dosya kodlarını bibliyografik kayıt yapma.|
|23–24|Ek A. İngilizce sentezin özgün biçimi nasıl korunur?|B5–6. W/E_posthoc_integrated.md eksiksiz. Metin dışı Türkçe üst notta sonradan seçim, üretim kökeni, filtre ve doğrulama statüsü. Başlıklar, kaynak etiketleri ve iki öncül sırası sabit.|Metni düzeltme, çevirme veya araya açıklama ekleme. E_sources ve statistics ile eşleştir. D karşılaştırma arşivinde kalır.|

**Yazım sırası** — Önce veri, yöntem ve dondurulmuş sonuçlar. Sonra literatür bağları, tartışma ve sonuç. Öz en son. H1 ve H2 gelmeden sayfa 15–16 ve Ek A’nın onay durumu kesinleştirilemez. Yer sıkışırsa yinelenen şekilleri azalt. Atıf, güven aralığı, hata kanıtı ve E bütünlüğünden vazgeçme.
