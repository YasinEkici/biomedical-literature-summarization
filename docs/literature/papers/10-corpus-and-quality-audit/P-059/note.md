# P-059 — Max Grusky, Mor Naaman, Yoav Artzi. 2018. Newsroom: A Dataset of 1.3 Million Summaries with Diverse Extractive Strategies. NAACL-HLT, 708–719.

- **Öncelik / kimlik:** P2; DOI 10.18653/v1/N18-1065; [resmi kayıt](https://aclanthology.org/N18-1065/).
- **Sürüm / arşiv:** NAACL-HLT 2018 published version; [yerel PDF](Grusky-2018-NEWSROOM.pdf); hash ve erişim bilgisi registry'de. ACL Anthology 2016+ CC BY 4.0; makale lisansı veri/model eğitimi izni olarak genellenmez.
- **Bağlantı:** DR7 yerel araştırma girdisi, Plan 003 S3 triage; D-014 ve ilgili target-leakage kararı.

## Doğrulanan dar kaynak bulgusu

§4.1, basılı s.712 / PDF s.5: coverage = özet içindeki eşleşen parçaların uzunlukları toplamı / özet uzunluğu; density = parça uzunluklarının kareleri toplamı / özet uzunluğu. Bunlar extractiveness betimleyicileridir; hedef sızıntısı sınıflandırması değil.

## Proje çıkarımı ve sınır

Yalnız lexical örtüşme target leakage veya faithfulness ground truth değildir; yapı, konum ve hedef rolü ayrıca incelenir. 8-token eşiği burada evrensel standart olarak doğrulanmadı. Bu çıkarım bizim kuralımızdır; kaynak, Parkinson korpusunda leakage oranı veya yöntem üstünlüğü ölçümü sunmaz. Deneylerin diğer sonuçları incelenmedi; daha geniş claim doğrulaması pending kalır.
