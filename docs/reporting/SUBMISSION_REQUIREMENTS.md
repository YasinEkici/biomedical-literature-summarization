# Ders gereksinimleri ve teslim kontrolü

**v1.0 · 16 Aralık 2026 · Etkin** · Zorunlu koşullar, kaynak farkları ve açık işler. Puan tahmini yapılmaz.

**Kapsam** 005 @ 09ebab5 ve 006 @ e5b57c7 · **İlk sürüm** 007 entegrasyonu.

**Dayanak** Araştırmacının aktardığı son duyuru ve sözlü bilgiler, orijinal NLP_Donem_Projesi_Biyomedikal_Metin_Ozetleme_duzeltilmis_v4.docx §1–11 ve iki tablosu, öğretim üyesi yanıtı P006-D01.

## Güncel duyuru ve öncelik

- **16 Aralık 2026, 23.59 Türkiye saati.** Ayrıntılı rapor ve kodlar ZIP veya RAR içinde yalnız Ekampüs’e yüklenir. E-posta veya geç gönderim kabul edilmez. Yüklemenin tamamlandığını araştırmacı sistemden kontrol eder.
- Raporda **Yasin Ekici** ve öğrenci numarası zorunlu. Numara 16 Aralık’ta araştırmacıdan alındı. Özel kapak kaydı `delivery/preparation/kapak.txt` içinde yerel tutulur. Kapakta aktarımı ve basılmış sürümü kontrol et. Sunum için numara şartı bildirilmedi.
- 17 Aralık ve gerekirse 24 Aralık 2026 sunum. Sıra belirsiz, her iki gün katılım zorunlu. 17’sinde sunanlar 24’ünde katılmayabilir. **16–17 dakika + 5–6 dakika soru** güncel süredir. V4 §7’deki 10 dakika tarihsel.
- Raporda özetleme yaklaşımları, değerlendirme yöntemleri ve sonuçlar açıklanır. Sözlü beklentiler model özellikleri, anlaşılır yöntem açıklaması, metrik yorumu ve özellikle literatür karşılaştırmasıdır. Sunum dosyasının ayrıca yüklenmesi, biçim, dosya sınırı, atıf stili ve özel AI beyan şablonu bildirilmedi.
- V4 §1’de üç konu × 100 ifadesi var. §3, §8 ve araştırmacının aktardığı sözlü açıklama tek hastalık ve en az 200 geçerli kayıt ile uyumlu. D-001 uygulanır. Ayrı modeller kullanılabileceği sözlü olarak aktarıldı. D-004 takibinde yazılı teyit üretilmedi. Parkinson seçimi araştırmacı kararıdır, öğretim üyesinin konu onayına ait kanıt hâlâ açık (D-011).

## V4 §8 · 100 puanlık rubrik

|Ölçüt|Puan|Durum ve kanıt|Kalan iş|
|---|---:|---|---|
|Veri toplama ve sorgu kalitesi|15|Karşılandı. K1, T01a/b, T02, PMID listeleri ve API kodu.|Konu onayını ayrıca takip et. İki tam sorguyu, tarih ve sonuç sayılarını ekte ver.|
|Ön işleme ve veri yönetimi|10|Karşılandı. K2–3, T03–06, temiz kayıtlar, manifest ve kaynak hash’leri.|Eksik study_class ve OA seçimini belirt.|
|Extractive ve abstractive yöntemler|20|Karşılandı. A1–3, A8, T07. İki seçici, FLAN ve Qwen yapılandırmaları, tam/LoRA kontrolü.|Üretici ile yardımcı encoder’ı ayır.|
|Deneysel değerlendirme|10|Otomatik bölüm karşılandı. A2–7, A11 ve T11–16. İnsan boyutu kısmi.|Kat ortalama/SD, GA, eşli fark, uzunluk ve kırpmayı rapora taşı.|
|Hastalık düzeyinde sentez|10|Kısmi. B2–6. Girdi, 500–1.000 kelime ve ≥3 bilimsel başlık sağlandı. E’de bulgu atıfları var.|İnsan kontrolü, bağlamsal katkı, farklı sonuçlar ve çelişki sınırı. Üç kapsam cümlesi için toplu kaynak eki.|
|Ablation ve hata analizi|10|Kısmi. A4–6 ve T14 hazır. H1 eksik.|En az 20 gerçek başarısız özeti araştırmacı doğrular.|
|Rapor, sunum ve kod kalitesi|25|Kısmi. Kod, kilit, yönerge ve hazırlık mevcut. Rapor ve sunum eksik.|Nihai eserler, kaynakça, çalıştırma ve birleşik arşiv kontrolü.|

## V4 §§2–7 ve §9 · Tamamlanma ölçütleri

|Alan|Kanıt, açık sınır ve teslim eylemi|
|---|---|
|§3 veri|T01a tam MeSH/Title-Abstract sorguları, yayın aralığı, İngilizce ve erişim zamanı. Özgün 26.433, ayrı OA sorgusu 38.169, indeks eşleşmesi 14.598. Ham sayımlar uygun kayıt sayısı değildir. K1, T02–04 ve manifest ile yazar, tarih, dergi, tür, DOI, PMID/PMCID, URL, abstract, bölüm ve lisansı göster. ESearch/EFetch, XML ayrıştırma, toplu istek, önbellek ve sınırlı tekrar kodunu ekle. Özel iletişim ve anahtarları çıkar.|
|§4.1 yöntem tablosu|En az 1 extractive, 2 üretici model/ayar, 1 kontrollü derin öğrenme deneyi sağlandı. T05–10. Introduction, Methods, Results, Discussion ve sonuç içeriğini, hedef izolasyonunu, token bütçesini ve kesimi anlat. BioBERT yardımcı seçici, RoBERTa değerlendirme aracıdır.|
|§4.2 ve §6 tasarım|K3, A1. Beş kat, %80/%20, eğitim kısmının %10’u validation. Aynı bölmeler, uyarlananlarda ortak üç seed, sabit sistemler bir kez. Her iş ilk checkpoint’ten. Belge içi TextRank korpusa fit edilmez. Validation ile durdurma, HPO ve decoding. En az üç sistem ve bir ablation sağlandı. Model, sürüm, süre, donanım, seed T07–10/18. Hastalık dışı genelleme isteğe bağlı ve yapılmadı.|
|§4.2 ve §6 sonuç|T11–13, compression tabloları. R-1/2/L, BERTScore, sıkıştırma, fold sonuçları ve eşli GA mevcut. R-Lsum ek. Author highlights isteğe bağlı. H1’de atlama, yanlış ilişki, sayı, uydurma nedensellik ve çelişki silme kaynakla incelenir.|
|§5 sentez|300 özgün abstract model erişiminde. Geçerli bireysel seçim 105. V4 nihai metinde 200 ayrı atıf şartı yazmıyor. E tam metin, PMID’ler ve toplu istatistik eki birlikte. Derlemeler/meta-analizler ana kaynak dışında. Ortak ve farklı bulgular, eğilim, boşluklar ve çelişkiler kısmi. 700–850 kelime, %90 birleşik başarı ve üç bölümde karşılaştırma proje hedefleridir, karşılanmadı.|
|§7 veri ve kod|A’nın özel `task_a_package/` dizininde `queries/`, `corpus/pmid_lists.csv`, `data/task_a_clean_dataset.jsonl` (ayrıştırılmış PMC gövdesi ve referans), kod, `REPRODUCE.md`, tahminler, örnekler ve tablolar mevcut. Ham XML alternatifi yerine ayrıştırılmış veriler. Yeniden dağıtım koşullarını, atıfları ve gerçek arşiv içeriğini son kez denetle.|
|§7 açık teslimler|A ZIP’i tek başına yetersiz. B kodu, config, kullanım yönergesi, E ve kanıt ekleri, doğrulanmış hata analizi, 20–25 sayfa rapor, sunum/demo ve birleşik yükleme henüz tamamlanmadı.|
|§9–11 dürüstlük|Kaynak, model, kod, dış servis, AI ve editoryal müdahaleyi açıkla. Yanlış sayı veya uydurulmuş kaynağı sonuç diye kabul etme. Tıbbi tavsiye ve klinik karar amacı yok. OA, küçük örneklem ve varyansı tartış. §10 sırası REPORT_OUTLINE’da. §11 başlangıç bağlantıları yöntem belgeleridir.|

**Son kontrol sahibi araştırmacı.** Kapak → manuel kararlar → E ve ekler → AI beyanı ve atıflar → açılabilen, secretsız ZIP/RAR → Ekampüs teslim kaydı. Hazırlık dosyası bu işlerin yapıldığına kanıt oluşturmaz.
