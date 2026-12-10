# P-060 — Faisal Ladhak, Esin Durmus, He He, Claire Cardie, Kathleen McKeown. 2022. Faithful or Extractive? On Mitigating the Faithfulness-Abstractiveness Trade-off in Abstractive Summarization. ACL, 1410–1421.

- **Öncelik / kimlik:** P1; DOI 10.18653/v1/2022.acl-long.100; [resmi kayıt](https://aclanthology.org/2022.acl-long.100/).
- **Sürüm / arşiv:** ACL 2022 published version; [yerel PDF](Ladhak-2022-Faithful-or-Extractive.pdf); hash ve erişim bilgisi registry'de. ACL Anthology 2016+ CC BY 4.0; makale lisansı veri/model eğitimi izni olarak genellenmez.
- **Bağlantı:** DR7 yerel araştırma girdisi, Plan 003 S3 triage; D-014 ve ilgili target-leakage kararı.

## Doğrulanan dar kaynak bulgusu

§3–5, basılı s.1412–1416: Gigaword ve WikiHow koşullarında faithfulness–extractiveness eğrisi ve aynı coverage karşılaştırması kullanılır. Bu karşılaştırmalar Parkinson literatüründe leakage eşiği veya nedensel doğruluk garantisi değildir.

## Proje çıkarımı ve sınır

Yalnız lexical örtüşme target leakage veya faithfulness ground truth değildir; yapı, konum ve hedef rolü ayrıca incelenir. 8-token eşiği burada evrensel standart olarak doğrulanmadı. Bu çıkarım bizim kuralımızdır; kaynak, Parkinson korpusunda leakage oranı veya yöntem üstünlüğü ölçümü sunmaz. Deneylerin diğer sonuçları incelenmedi; daha geniş claim doğrulaması pending kalır.
