# P-083 — Tim Dettmers, Artidoro Pagnoni, Ari Holtzman and Luke Zettlemoyer. 2023. QLoRA: Efficient Finetuning of Quantized LLMs. Advances in Neural Information Processing Systems 36.

[Özgün sürüm](https://arxiv.org/abs/2305.14314v1) · [Yayıncı](https://proceedings.neurips.cc/paper_files/paper/2023/hash/1feb87871436031bdc0f2beaa62a049b-Abstract-Conference.html)

16 Aralık 2026 · Section 3, 4-bit NormalFloat Quantization, PDF pages 4–5

Raporun §4.4 bölümünde NF4 düzeylerinin seçimini açıklamak için kullanıldı. NF4 ağırlıkların normal dağılıma yakın olduğu varsayımına dayanan nicemleme düzeylerini kullanır. Dört bitlik ağırlık saklama ile matris hesabının duyarlılığı farklı olabilir.

Makale düşük bitli sabit ağırlıklar üzerinden bağdaştırıcı eğitimini araştırıyor. Projede Qwen yalnız üretimde NF4 ile çalıştı. FLAN üzerindeki LoRA eğitimi ayrı deneydir. QLoRA eğitimi, kaynak çalışmanın veri bölmesi, bellek veya başarı sonuçları bu projeye mal edilmedi.

Yalnız ilgili kavram denetlendi. Çevrimiçi okuma, tam metin ve ekler depoya alınmadı. Yeniden dağıtım veya eğitim lisansı değerlendirilmedi.
