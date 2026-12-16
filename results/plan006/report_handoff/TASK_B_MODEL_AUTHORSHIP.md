# Metin kökeni ve müdahale sınırı

Qwen2.5-7B-Instruct, revision a09a35458c702b33eeacc393d103063234e8bc28, 4-bit NF4, greedy, repetition penalty 1,05. V5 koşu commit’i bad799f49cf63ae2266b3a2953fe3202cb57ec54. D değerlendirmesi 083d378fc041cbe43597754e2c7bf0f197f6999d.

| Katman | Sorumluluk |
|---|---|
| Model-generated | Özgün İngilizce cümlelerin tamamı Qwen çağrılarından |
| Algorithmically post-processed | Plan, başlık, sıra, tam cümle eşlemesi, sayımlar ve PMID biçimi |
| Agent-assisted scientific filtering | Önerme etiketleri, eksik bağlam ve yanlış atıf denetimi, tam cümle kabulü veya reddi |
| Post-hoc editorial selection sensitivity analysis | E’de ilk s4A-RELATION-first, önceki iki Qwen cümlesiyle birlikte |
| Araştırmacı | Karar bekleniyor |

D’de 17 v5 ve 9 v4, E’de 18 v5 ve 9 v4 tam cümlesi. D 26/26 ve E 27/27 ham çağrı, hash, yarı açık karakter aralığı ve kanıt kontrolünden geçti. İçerik ekleyen agent kelimesi 0, cümle içi değişiklik 0. Atıfları model üretmedi. Atama programatik, ilgili kaynakların kontrolü agent tarafından yapıldı. P284 gereksiz bağlantısı önceki s4-F incelemesinde kaldırıldı.

D deney tesliminin korunmuş sürümüdür. E’de hiçbir D cümlesi silinmedi veya değiştirilmedi. E’ye alınan ilk yanıtın teknik durumu “dependent opening” olarak korundu. Tek başına okunduğunda kural yine geçerlidir. D ve E’nin seçilmiş cümlelerindeki yüksek kaynak desteği ham model başarısı olarak raporlanamaz.
