# Tech Debt

## TD-011 — FLAN-T5 kelime dağarcığında eksik karakterler

- **13 Aralık 2026 / açık, belgelenecek sınırlılık.** FLAN-T5 SentencePiece sözlüğünde `<` ve Yunan harfleri (α, β, κ…) yok; bunlar `unk` olur ve çıktı çözümünde silinir. 300+10 hedefin 156'sında, R-main 1024 girdilerinin 283/310'unda `unk` var. Sonuç: "p < 0.001" çıktıda "p 0.001", "α-synuclein" "-synuclein" olarak görünür.
  - ROUGE tokenleştiricisi bu karakterleri zaten attığı için ROUGE etkilenmez; sayısal ve istatistiksel sadakat etkilenir.
  - Hata incelemesinde "anlamlılık/yön değişti" etiketi verilirken bu karakter kaybı ayrıca not edilmeli. Teslimden önce tokenizer veya model değişikliği yok.
  - 14 Aralık: Qwen tokenizer'ı bu karakterleri koruyor (çıktılarda "p < 0.001", "α-synuclein" var). Sorun yalnız FLAN kollarına özgü; açık kalır.

## TD-010 — Fine-tuned FLAN'da durmama ve tekrar döngüsü

- **13 Aralık 2026 / açık, raporlanacak.** Seçilen `D-beam2-len384` ayarında G1/G2/G2-alt test çıktılarının %82/%89/%86'sı EOS'suz tavanda bitiyor; tekrarlı trigram oranı 0,38/0,49/0,47. Validation'da tavan 640'a çıkınca tekrar artıyor, EOS %22–41'de kalıyor. Decoding `repetition_penalty=1,0` ve `no_repeat_ngram_size=0` ile önceden kilitliydi (D-019).
  - Kilitli ana sonuçlar değişmez. Post-hoc tekrar indirgeme ROUGE-L'i neredeyse değiştirmiyor (G1 0,220 → 0,219, G2 0,209 → 0,206).
  - Görev B'nin B1 sistemi (G2 seed 23) aynı çıktıları kullanır; tekrar ve kesilme B tarafında girdi kalitesi riski olarak bilinmeli.
  - Olası düzeltmeler (n-gram engeli, uzunluk cezası, EOS ağırlığı) yeni bir decoding kuralı ve ayrı validation seçimi gerektirir; araştırmacı kararı olmadan uygulanmaz.
  - 14 Aralık: Qwen'de tekrar döngüsü yok (tekrarlı trigram 0,04–0,05; L0 300/300, L1 291/300 EOS). L1'in 9 EOS'suz çıktısı farklı bir hata: girdiyi kopyalama (C-008). FLAN sorunu açık kalır; yeni decoding denemesi yapılmadı.

## TD-009 — Drive Çöp Kutusu ve checkpoint dönüşümü

- **13 Aralık 2026 / açık, izleniyor.** Colab'da bağlı Drive'dan silinen dosyalar Çöp Kutusu'na gider ve kotaya sayılır. Kapsam A'da full FT en iyi ağırlıkları (30 × 0,99 GB) yazılıp silindiği için koşu boyunca ~30–35 GB çöp birikebilir; S3 profili de ~8 GB bıraktı.
  - Önlem: LoRA her-epoch snapshot'ı kaldırıldı (D-020). Notebook Drive boş alanını yazar; 8 GB altında başlamaz, 40 GB altında uyarır. `Store.save` yer yetmezse kod 4 ile güvenli durur, önceki sürüm korunur.
  - Kalan iş: full FT ağırlıklarını yalnız yerel diskte tutup kayıpta yeniden eğitmek çöpü kaldırır, ama kesinti sonrası yeniden eğitilen ağırlık GPU belirlenimsizliğiyle farklılaşır. Teslimden önce gerekmedikçe yapılmayacak.

## TD-008 — R1 pasaj sınırları ve bağlam

- **12 Aralık 2026 / açık.** Plan 004 S4 kapanış denetimindeki numara ve atıf parçaları, ROT tanımı ve tremor öncülü için ana deney öncesi sürümlü R-main temizliği ve sınırlı komşu kontrolü gerekiyor. Bilimsel başlık ve sonuçlar korunmalı. Eski girdiler değişmeyecek.
- **13 Aralık 2026 / uygulandı, izleniyor.** R-main v2 (D-019, `src/task_a_data.py`).
  - Tek başına kırıntılar aday değil, cümle kırıntıları komşuya eklenir. Uzun cümleler eşit token pencerelerine bölünür; iki pencereye kadar olanlar bütün kalır.
  - Başlıklar numarasız ve bağlı içerikle verilir. "et al.", "Fig." ve parantez içinde bölme yapılmaz.
  - 36677744'te `ROT = rotenone` sözlükte. 41811427'de "It is characterized…" öncülsüz seçilmiyor.
  - Kalan izler: paragrafı zamirle açan cümlelerin önceki paragrafı yok (300'de 253 işaret, yanlış pozitif dahil); 158 tanımlı kısaltma sözlük bütçesine sığmadı. Eski Plan 004 girdileri değişmedi.

## TD-007 — Üretim sınırında EOS ve uzunluk sayımı

- **12 Aralık 2026 / açık.** Plan 004 S4, C-005. BioBART 3/3 finalde forced EOS ayarı ile tavanda. `possible_truncation=false` tek başına güvenilir bir tamamlanma ölçüsü değil. H ara çıktılarında iki doğal sınır/EOS çakışması da var.
- **Sonraki üretim öncesi.** Başlangıç hariç token, tavan, EOS, checkpoint zorlama ayarı ve bitiş belirsizliğini ayrı tut. Zorlanmış ve doğal bitişi salt son token üzerinden ayırt etme. Referans medyanını kayıtlı token listesinden üret. Pilotun özgün kayıtları değiştirilmedi.
- **13 Aralık 2026 / Plan 005 kodunda karşılandı, gerçek üretimde doğrulanacak.** FLAN üretimi `forced_eos_token_id=None`, min_length 0 ve sabit length/repetition ayarlarını açık verir. Her satır decoder başlangıcı hariç token, tavan (max_length−1 veya max_new_tokens), EOS ve `stop_reason` taşır. Qwen satırlarında checkpoint üretim varsayılanları ve açık decoding ayrı kaydedilir. Hedef medyanları kayıtlı token listelerinden hesaplanır (300 ana: 418,5).

## TD-006 — Araştırma türü etiketlerinin tamamlanması

- **Tarih / durum / önem:** 11 Aralık 2026 / Açık, sonraki temsil ve veri analizi planına devredildi / Düşük; Plan 003 kapanış blokeri değil.
- **Kanıt / etki:** Kabul edilmiş 300 ana makalenin 64'ünde standart `study_class` var (42 klinik, 19 preklinik/temel, 2 hesaplamalı, 1 karma); 236 ana, 8 pilot ve 7 kabul edilmiş rezervde bu etiket eksik. Bilimsel eligibility kabulü bu ek sınıflamadan ayrıdır. Mevcut alt kümeden tüm korpusun klinik/preklinik oranı çıkarılmaz.
- **Sonraki eylem / kapı:** İlgili sonraki planın veri analizi hazırlığında mevcut metadata/QC kanıtıyla gerekli sınıfları tamamla; belirsizleri açık tut. Bu kapanışta yeniden makale incelemesi veya yeni edinim yapılmaz. Kaynak metinler, kabul kararları ve JSONL dosyaları korunur.

- **Plan 004 S0–S2:** Kaynak JSONL değiştirilmeden türev metadata'da eski 64 ana etiket korundu; Methods ipuçlarıyla 140 geçici etiket, 96 unknown. Pilotta 2 eski +5 geçici etiket, 3 unknown. Bu otomatik ipuçları uzman etiketi değildir; 7 rezerv yeniden incelenmedi. Açık kalır, her bilinmeyeni çözmek bu pilotun kabul şartı değildir.

## TD-005 — Kaynak abstract artefaktı ve matematiksel hedef gösterimi

- **Tarih / durum:** 10 Aralık 2026 / Açık, model girdisi/hedef gösterimi planına devredildi; MathML dönüşümü tek başına korpus kabul kapısı değildir (D-017).
- **Kanıt:** PMID 38989954 PubMed AbstractText başında `JOURNAL/.../image-tiff` medya yolu var; JATS author abstract'ı bu öneki taşımıyor. PMID 39964544 JATS abstract'ında MathML/TeX alternatiflerini basit itertext birleştirmek preamble/tekrarlı gösterim üretiyor. Eski PMID 40065217 de TeX farkıyla bekler, ayrıca bilimsel NMA dışlaması vardır.
- **Etki / eylem:** Orijinal kaynaklar korunur, otomatik prefix silinmedi ve model hedefi oluşturulmadı. Kaynak seçimi/non-author not ayrımı ile math-aware serialization ilgili hedef hazırlığında kayda özgü çözümlenmeli. Bu iki yeni kayıt genel parser mimarisi veya yeni leakage araştırma döngüsü açmak için gerekçe değildir; diğer edinim devam edebilir.
- **S6 sınırı:** PMID 38989954 ayrıca noncore lisanslı, PMID 39964544 ayrıca D-015 bilimsel kapsamı belirsizdir; korpusa alınmadılar. Bunlar salt matematik serialization nedeniyle reddedilmiş kayıtlar değildir. Yeterli açık uygun kayıt bulunduğu için rezerv sorunlarını zorla çözme gerekmez.
- **11 Aralık kapanış devri:** Seçilmiş korpusta B kaynak yollarının ve açık üçüncü taraf bileşen dışlamalarının uygulanması, tablo/MathML/caption serialization, tokenizer ve model girdisi hazırlığı sonraki onaylı temsil planına aittir. Kaynak korpus kabul edildi; bu işler tamamlanmış gösterilmez. Veri edinimi durdu.

- **Plan 004 S1 kısmi çözüm:** Basit fraksiyon/alt-üst indis, tek MathML/TeX alternatif gösterimi ve tablo/caption serialization uygulandı. Seçilmiş 310 kayıtta 1.379 karmaşık MathML gösterim uyarısı ve 30 korunmuş TeX işareti var; 8 tabloda makinece okunur hücre yok. Kaynak yolları/ham XML korunur; ileri matematik semantiği ve OCR çözülmüş değildir. Somut model/pilot hatası gerekmedikçe yeni parser geliştirme turu açılmaz.

## TD-004 — S5 yerel izin çelişkisi ve erişilemeyen düzeltme metinleri

- **Tarih / durum:** 10 Aralık 2026 / İlgili rezerv kayıtları için açık; seçilmiş 300+10 korpusun kapanış blokeri değil. Belirsizler kabul edilmedi.
- **Kanıt:** PMID 37901127 / PMC10601670 JATS `license_ref` CC BY-NC, izin paragrafı CC BY bildiriyor. Çelişki çekirdeğe kabul edilmedi; kayıt ayrıca tek vaka nedeniyle bilimsel olarak dışarıda. Dört başka tam metinde yalnız text-mining/fair-use beyanı var; bunlardan CC BY/CC0 izni çıkarılmadı.
- **Düzeltme bağlantıları:** PMID 39178731 → ErratumIn 39242277; PMID 37719154 → ErratumIn 40822239. Yerel metadata bağlantıları gerçek, düzeltme metinleri cache'de yok. İlk kayıt noncore; ikinci kayıt provisional kabul havuzundan beklemeye alındı. Düzeltme bulundu diye retracted sayılmadı.
- **İkinci döngü güncellemesi:** PMID 41664511 → ErratumIn 43068878 yerel metadata'da bulundu; metin yok ve kayıt pending. Tam metindeki bilinmeyen izin sayısı toplam 8'e çıktı; çelişki 1 aynı vaka kaydı. Bunları çözmek için ek correction/diagnostic isteği yapılmadı. UK Biobank veya aynı veri tabanı tek başına aile kanıtı sayılmıyor; gerçek çalışma/katılımcı örtüşmesi gösterilmeden bu gerekçeyle ret uygulanmaz.
- **Sonraki eylem / bütçe:** Bu tur sıfır ağ. Önce tek PubMed EFetch metadata batch'i ile iki erratumun içeriği, gerekirse çelişkili izin için resmî yayıncı izin kaydı önerilir: iki ilk deneme, en fazla iki retry, toplam 4 HTTP denemesi ve 1 MiB tavan, ayrıca onay gerekir. Eksik lisansları zorla çözmek için ağ/izin sınırı aşılmaz. Bilimsel vaka dışlaması nedeniyle izin çelişkisinin çözümü öncelikli korpus büyütme blokeri değildir; düzeltme kaydı ve olası aile ilişkileri S5 kabul kapılarıdır.
- **S6 güncellemesi:** D-017 güncel PubMed kontrolünde core/ampirik adaylardan beşinde ErratumIn bağlantısı var: 37719154, 41664511, 40383932, 38182602, 37481569. Düzeltmenin maddi etkisi kanıtlanmadığından beşi de rezervde; erratum geri çekilme veya kesin ret sayılmadı. Çelişkili bir ve bilinmeyen sekiz JATS lisansı çekirdeğe alınmadı. Eski sıfır-ağ/ayrı bütçe satırı tarihsel öneridir; gerçekleşen güncel kontrol ana acquisition manifestindedir. Tüm rezervleri çözme zorunluluğu kaldırıldı.

## TD-002 — Yardımcı article-id çokluğu nedeniyle S4 karantinası

- **Tarih / durum:** 10 Aralık 2026 / Çözüldü; parser çok değerli yardımcı kimlikleri koruyor. Makale lisans/eligibility kabulü ayrı ve açık.
- **Kanıt:** PMID 41386553 / PMC12965335 ilk OAI yanıtında aynı türde farklı `manuscript-id-alternative` değerleri var. Mevcut F7 politikası `conflicting_article_id` ve quarantine üretti. PMID/PMCID/DOI mismatch uyarısı yok; yardımcı kimlik çokluğu ile ana kimlik çelişkisi ayrımı incelenmeli. Ham yanıt hash'i ve warning yolları `results/feasibility/plan003_acquisition.json` içindedir.
- **Etki / sonraki adım:** İlk yerel durma koşulu tek kayıtta gereğinden katıydı; mevcut üç ardışık karantina politikasına uyumlanıp sayaçlar sıfırlanmadan devam edildi. Parser değişmedi, kaydın karantinası korunur. Makale ayrıca CC BY-NC-ND 4.0; çekirdek yeniden kullanım lisansı yok, otomatik kabul edilemez. Yardımcı kimliklerin çok değerli korunması S5 öncesinde hedefli olarak değerlendirilebilir; yeni parser araştırma döngüsü değildir.
- **Sorumlu / kapı:** Coding agent + araştırmacı; S5 kabulünden önce kayıt bazlı çözüm. Tek örnekten sistematik hata oranı çıkarılmaz.
- **Kapanış kanıtı:** Araştırmacının recovery onayıyla `article_identifiers` kaynak konumlu tüm değerleri, `auxiliary_ids` yardımcı listeleri korur. Primary ID/alias ve XML ID collision korumaları test edildi. 32 XML'de source tree/hash aynı; yalnız PMC12965335 quarantine → parsed_with_warnings. 62 test geçti; CC BY-NC-ND çekirdeğe alınmadı. Önceki satırlar durma geçmişidir; bu düzeltme yeni parser mimarisi oluşturmadı.

## TD-003 — S4 ikinci OAI isteğinde HTTP 400

- **Tarih / durum:** 10 Aralık 2026 / Recovery engeli çözüldü; kayıt istenen formatta erişilemez olarak korunuyor. İlk kayıp yanıtın kesin içeriği bilinmiyor.
- **Kanıt:** PMID 37187951 / PMC10172433 için OAI GetRecord HTTP 400 döndürdü. İlk başka makale OAI isteği başarılıydı. Hata gövdesi elde tutulmadı; erişim yasağı, lisans engeli veya kalıcı servis arızası olduğu varsayılmaz. Tekrar istek yapılmadı. Bütçe state'i kalıcı stopped durumunda; toplam üç HTTP denemesi.
- **Sonraki eylem / kapı:** Araştırmacı durma değerlendirmesi; gerekirse mevcut onaylı bütçe içinde tek hedefli hata incelemesi. Alternatif endpoint/proxy veya sınır aşımı yok. Gelecekte hata denemelerinin de UTC timestamp/endpoint/sanitized parametre/HTTP status ledger'ı kalıcıdır; geçmiş hata zamanı uydurulmadı.
- **Kapanış kanıtı:** Onaylı tek tanılamada HTTP 400 + OAI `cannotDisseminateFormat` gözlendi; resmî OAI §4.1 ve PMC format erişimiyle eşleştirildi. Sunucunun eksik request echo'su yalnız yönlendirmesiz allowlist isteğine ve resmî base URL'ye yerel bağla çözüldü; belirsiz 400/403/limit politikası değişmedi. Hata gövdesi sınırlandırılmış/redakte; status/code/time/params/classification ledger'da. Orijinal 3 + recovery/devam 62 = 65 deneme; 100 aday sınırında duruldu. Teknik hata loglama düzeldi; bu kaydın lisans veya bilimsel uygunluğu doğrulanmış sayılmaz.

Colab/Drive teknik kontrolleri gerçek raporla geçti. Aşağıdaki kullanım gözlemi açık takip maddesidir; altyapı kapanışı için bloker değildir.

Somut eksik için TD-001 biçiminde kayıt: tarih, sorun, bilim/yeniden üretilebilirlik etkisi, önem, çözülmesi gereken aşama, sonraki eylem/sorumlu, durum, ilgili plan/run ve kapanış kanıtı. Blokeri kapatmadan ilgili kapı tamamlandı sayılmaz. Gelecekteki her iş borç kaydı değildir.

## TD-001 — Colab formundaki Drive yolunun runtime ayarına aktarımı

- **Tarih / durum / önem:** 8 Aralık 2026 / Açık; kök neden doğrulanmadı / Düşük, Plan 000 için bloker değil.
- **Gözlem:** Araştırmacı formda Drive yolu göründüğünü bildirdi; preflight ise `SETTINGS["drive_parent"]` değerini boş gördü. Hangi hücrenin hangi sırayla çalıştığı veya form değeri aktarımının kök nedeni uzaktan doğrulanamadı; kesin notebook kusuru varsayılmıyor.
- **Etki:** İlk kullanımda takılma ve ayarı yeniden girme ihtiyacı. Yanlış/boş ayarda preflight durur; başarısız kontrol başarı diye raporlanmaz.
- **Geçici çözüm / kanıt:** Araştırmacıya runtime'daki `SETTINGS` alanını açık yolla güncelleme adımı verildi; sonrasında sunulan gerçek Colab raporunda üç aşama ve hash doğrulamaları geçti. Kullanıcı dosyası veya scientific config değiştirilmedi.
- **Sonraki eylem / sorumlu:** Bir sonraki Colab runner düzenlemesinde temiz runtime'da form girdisi → Ayarlar hücresi → Ön kontrol sırasını yeniden üret; gerekirse arayüz/ayar gösterimini düzelt. Coding agent + araştırmacı.
- **Çözülmesi gereken aşama:** Bilimsel Colab runner'ının kabulü öncesi; Plan 000 kapanışını bekletmez.
- **İlgili:** Plan 000 S4; `results/bootstrap/plan000-colab-bootstrap.json`. Kök nedenin yeniden üretimi ve kalıcı düzeltme doğrulaması olmadan kapatılmaz.

## 007 entegrasyon devri · 16 Aralık 2026

Kaynak her satırdaki geçici kimliğin 005 veya 006 plan kaydıdır. Önceki borçların durumu değişmedi.

## TD-012 — Kilitli girdi paydası

**P005-TD01** · Açık, yüksek. task_a_eval.model_input E0/E1 öz referansını ve G2-alt/Qwen talimatlarını içerir. Raporda task_a_posthoc ve T17 kullan. Gelecek değerlendirme sürümünde düzelt.

## TD-013 — Sayı eşleştirme

**P005-TD02** · Açık, orta. Harfe bitişik sayı yanlış alarm verebilir. H1 sırasında kaynağa git, sonraki evaluator için ayırıcı testi ekle.

## TD-014 — Kaynakta olası sayı hatası

**P005-TD03** · Açık, orta. “28 (66%)” örneğini insan incelemesinde asıl yayınla doğrula. Aynen aktarılan kaynak hatasını modele yükleme.

## TD-015 — Tam metin erişimi

**P006-TD01** · Açık, düşük. P-078 yayıncı PDF izni ve P-079 geçerli PDF yok. Tablo iddiasından önce doğrula. Özetle sınırlı kal.

## TD-016 — Ortak kayıt entegrasyonu

**P006-TD02** · 007 ile çözüldü. Geçici kimlikler plan tablosunda, çakışma denetimi ve 68 arşiv hash’i S2’de. D-004 takibinin açık kalması ayrı konudur.

## TD-017 — Çıkarım geçerliliği

**P006-TD03** · Kısmi, orta. V3 şema kapanışını giderdi. Bilimsel eşikler geçilmedi. Çıkarımı yeniden kullanmadan önce kapsam ve bağlamı doğrula.

## TD-018 — Paket ve kaynak riski

**P006-TD04** · Kısmi, yüksek. Gerçek L4, token ve bellek v5 runtime.csv içinde. Tüm riskli kart ve iddiaların insan incelemesi eksik. Teslim öncesi H2.

## TD-019 — B0 biçim geçişi

**P006-TD05** · Tarihsel açık, orta. V1’de 11 paket geçmedi, araştırmacı JSON’u yok. Eski taslağı dışarıda bırak. Yeniden kullanımda yeni inceleme gerekir.

## TD-020 — Eski editoryal revizyon

**P006-TD06** · Tarihsel açık, orta. E11/E12, eğilim ve boşluk düzeltmeleri araştırmacı onayı almamıştır. 792 kelimelik sürümü kullanma.

## TD-021 — Compare ve v4 denetimi

**P006-TD07** · Kısmi, yüksek. Compare ZIP ve v4 gerçekleşti. İlk CU ara toplamını son toplam gibi sunma. Tüm atomların bağımsız insan denetimi eksik.

## TD-022 — T2’den nihai seçime

**P006-TD08** · Kısmi, yüksek. 34 çağrı ve 44 kaynak gözlendi, teknik onarım gerçekleşti. Otomatik atanmış kaynakların yeterliliği ve global kapsam için araştırmacı incelemesi H2 bekleniyor.
