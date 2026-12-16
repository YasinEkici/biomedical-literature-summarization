# Görev B | Karar zinciri

| Adım | Gözlem | Sonraki tercih |
|---|---|---|
| Plan 004 | Üç makalede 115 ara üretimin 43’ü tavanda. Altı birimin biri son özette doğru. | Donmuş FLAN ve 64 token koşuluna özgü. Ara metnin tek kanıt olmasını önle. |
| Extraction V1 | İlk JSON 7/10, şema 1/10. Yapılandırılmış çıktı 1/26, ID yedeğiyle 3/26. | Serbest cümle seçimini dene. |
| Extraction V2 | Ham erişim 23/26, teknik kabul sonrası 14/26, tam korunum 9/26. | Biçimi constrained decoding ile sınırla. |
| Extraction V3 | Şema 10/10, geçerli ID 39/39, sonuç erişimi 23/26, bağlamıyla 17/26, bağımsız yeterli grup 13/29. | Aynı 10 geliştirme makalesinde bilimsel eşikler geçilemedi. Tam abstract’a dön. |
| B0-v1 | 20 ana paket, tüm 300 kaynak. Son denemeler 68/91 makale desteği, 45/91 destek ve katkılı cümle atfı. | Karşılaştırma ve atıf gereksinimlerini açıklaştır. |
| B0-v2 | Aynı 20 paket. İlk ve retry birleşiminde katı referans 82 benzersiz çalışma. | Seçim yanlılığı nedeniyle tek başına eleme kapısı yapma. |
| B0-v3 | C/R 16’şar paket, ilk mekanik geçiş 5/16 ve 2/16. C’de dört ortak atıf aynı pakette. | Çoklu atıf bilimsel ilişki kanıtlamıyor. |
| B0-v4 | Stage A, özgün kanıta dönüş ve bölüm planı. T2 832 kelimeden 258 kaldı. 77 destekli önermenin 57’si tam cümle süzgecinde kaybedildi. | Bulguyu ve ilişkiyi ayır. |
| B0-v5 | 46 ana, 8 yedek ve 7 düzeltme. 17 cümle C’ye alındı. | D’de dokuz eski tam cümle ekle. E’de bağlam etkisini ayrı incele. |

Extraction V1–V3 ve B0-v1–v3 farklı deneylerdir. pilots.csv ilk üç pilotta JSON, şema ve teknik sayılar için 10 makale, son iki sütun için 26 birim kullanır. V1 teknik sayı ID yedeğini içerir. Aynı pilotların tekrar kullanılması ve değişen prompt’lar bağımsız genelleme çıkarımını sınırlar. 792 kelimelik editoryal örnek ve cümle içi kesilmiş taslaklar teslim kapsamı dışındadır.
