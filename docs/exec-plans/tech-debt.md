# Tech Debt

## TD-002 — Yardımcı article-id çokluğu nedeniyle S4 karantinası

- **Tarih / durum:** 10 Aralık 2026 / Açık, tek kayıt karantinada; S5 kabulü öncesinde çözülmeli.
- **Kanıt:** PMID 41386553 / PMC12965335 ilk OAI yanıtında aynı türde farklı `manuscript-id-alternative` değerleri var. Mevcut F7 politikası `conflicting_article_id` ve quarantine üretti. PMID/PMCID/DOI mismatch uyarısı yok; yardımcı kimlik çokluğu ile ana kimlik çelişkisi ayrımı incelenmeli. Ham yanıt hash'i ve warning yolları `results/feasibility/plan003_acquisition.json` içindedir.
- **Etki / sonraki adım:** İlk yerel durma koşulu tek kayıtta gereğinden katıydı; mevcut üç ardışık karantina politikasına uyumlanıp sayaçlar sıfırlanmadan devam edildi. Parser değişmedi, kaydın karantinası korunur. Makale ayrıca CC BY-NC-ND 4.0; çekirdek yeniden kullanım lisansı yok, otomatik kabul edilemez. Yardımcı kimliklerin çok değerli korunması S5 öncesinde hedefli olarak değerlendirilebilir; yeni parser araştırma döngüsü değildir.
- **Sorumlu / kapı:** Coding agent + araştırmacı; S5 kabulünden önce kayıt bazlı çözüm. Tek örnekten sistematik hata oranı çıkarılmaz.

## TD-003 — S4 ikinci OAI isteğinde HTTP 400

- **Tarih / durum:** 10 Aralık 2026 / Açık; gerçek S4 durma sebebi.
- **Kanıt:** PMID 37187951 / PMC10172433 için OAI GetRecord HTTP 400 döndürdü. İlk başka makale OAI isteği başarılıydı. Hata gövdesi elde tutulmadı; erişim yasağı, lisans engeli veya kalıcı servis arızası olduğu varsayılmaz. Tekrar istek yapılmadı. Bütçe state'i kalıcı stopped durumunda; toplam üç HTTP denemesi.
- **Sonraki eylem / kapı:** Araştırmacı durma değerlendirmesi; gerekirse mevcut onaylı bütçe içinde tek hedefli hata incelemesi. Alternatif endpoint/proxy veya sınır aşımı yok. Gelecekte hata denemelerinin de UTC timestamp/endpoint/sanitized parametre/HTTP status ledger'ı kalıcıdır; geçmiş hata zamanı uydurulmadı.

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
