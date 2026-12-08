# Tech Debt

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
