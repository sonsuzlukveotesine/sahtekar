---
name: semantic-review
description: Sahtekar kelime ve ipuçlarını üretimden bağımsız anlamsal kalite açısından PASS, REVISE veya REJECT olarak değerlendirmek için kullanılır.
---

## Purpose
Yapısal kontrollerin kapsamadığı oyun kalitesini `REQUIREMENTS.md` ölçütleriyle incelemek.

## Trigger Conditions
Üretilmiş veya revize edilmiş kayıtlar kalite incelemesine geldiğinde.

## Required Context
`AGENTS.md`, `REQUIREMENTS.md`, `ROADMAP.md`, adaylar ve üretim gerekçeleri. Mümkünse üretenden ayrı görev bağlamı kullan; görev izni olmadan subagent başlatma.

## Inputs
Kelime, kategori, zorluk, ipuçları, ilişki gerekçeleri ve kaynaklar.

## Workflow
Kelime bilinirliği, kategori uygunluğu ve kelime zorluğunu değerlendir. İpuçlarında anlamsal ilişki, cevap tahmin edilebilirliği, başka kavramlara açıklık, seviye tutarlılığı, çeşitlilik, cevap sızıntısı ve anlamsal tekrarları ayrı incele. İlk turda her kaydın 27 ipucunun tamamını bağımsız incele. Review-v2 için kelime kararı ve tam kapsam beyanı kaydet; sorun varsa batch genelini REVISE/REJECT ve sağlam kayıtları PASS olarak `publish_review` ile **revizyondan önce** yayımla. Yalnız REVISE/REJECT ipuçlarında konumlu somut açıklama ver; PASS için ayrı açıklama yazma. Geçici sorun raporu yayımlanmış review-v2 yerine geçmez.

Kelime zorluğundan ayrı hintability kararını ve doğrudan üretilen 27 ipucunu incele; gerektiğinde kullanılan 36–45 adaylık havuzu da değerlendir. Aynı kavramın çekim, eş anlam ve yeniden ifadelerini tekrar say. Aynı ilişki türündeki farklı nesne, olay veya kavramları otomatik tekrar sayma; ilişkili iki ipucunu yalnız ilişkili oldukları için reddetme. Bir ipucunun birden fazla kavrama bağlanabilmesi oyunda olumlu olabilir. Zayıf ilişki, cevap sızıntısı, gerçek tekrar ve yapay ifade kararlarında somut gerekçe ver. Zorluk seviyeleri nitel olduğundan yalnız makul bir öznel fark için ret verme. Sorunlu ipuçlarını açıkça işaretle; geçerli olanların korunmasını sağla. Revizyonda değişen kayıtların 27 ipucunun tamamını yeniden incele. Önceki kısmi veya tam v2 review'daki PASS kayıtlarını yalnız aynı runtime hash'i, önceki semantik batch kontrolü PASS ve güncel batch ilişki kontrolü PASS ise `carried_from` ile devral; değişen kayıt veya v1 kararını devralma. Batch genelindeki semantik tekrar kontrolünü her checkpoint'te yenile. Onay, üretimden ayrı native agent bağlamında ve güncel batch hash'ine bağlı olmalıdır. Ölçülmemiş hintability skoru verme.

Global benzersizlik yalnız hedef kelimelere uygulanır. İpucu benzersizliği ve anlamsal çeşitlilik yalnız aynı hedef kelimenin 27 ipucu içinde aranır. Başka hedef kelimede veya kategoride aynı ya da benzer ipucunun bulunması tek başına REVISE/REJECT nedeni değildir. Batch genelindeki ilişki kontrolü, hedef kelime tekrarlarını ve her hedefin kendi ipuçlarını bu kapsamda değerlendirir. Aynı ilişki türünü kullanan ipuçlarını farklı anlamsal bağlantılar sundukları doğrulanmadan otomatik olarak tekrar kabul etme.

## Outputs
Kayıt ve ölçüt bazlı kararlar, gerekçeler, ret listesi ve inceleme kapsamı.

## Acceptance Criteria
İncelenen her kayıt için izlenebilir karar vardır; PASS yalnızca incelenen kapsamı ifade eder.

## Failure Handling
Bağlam yetersizse kararı beklet ve eksik bilgiyi belirt.

## Restrictions
Ölçülmemiş embedding skoru veya corpus istatistiği uydurma. LLM incelemesini oyuncu testi ya da matematiksel ölçüm sayma. Yapısal validator yerine geçme.
