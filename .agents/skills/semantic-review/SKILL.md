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
Kelime bilinirliği, kategori uygunluğu ve kelime zorluğunu değerlendir. İpuçlarında anlamsal ilişki, cevap tahmin edilebilirliği, başka kavramlara açıklık, seviye tutarlılığı, çeşitlilik, cevap sızıntısı ve anlamsal tekrarları ayrı incele. 27 ipucunun tamamını bağımsız incele. Review-v2 için kelime kararı, tam kapsam beyanı ve toplu PASS kaydet; yalnız REVISE/REJECT ipuçlarında konumlu somut açıklama ver.

Kelime zorluğundan ayrı hintability kararını ve doğrudan üretilen 27 ipucunu incele; gerektiğinde kullanılan 36–45 adaylık havuzu da değerlendir. Aynı kavramın çekim, eş anlam ve yeniden ifadelerini tekrar say. Aynı ilişki türündeki farklı nesne, olay veya kavramları otomatik tekrar sayma; ilişkili iki ipucunu yalnız ilişkili oldukları için reddetme. Bir ipucunun birden fazla kavrama bağlanabilmesi oyunda olumlu olabilir. Zayıf ilişki, cevap sızıntısı, gerçek tekrar ve yapay ifade kararlarında somut gerekçe ver. Zorluk seviyeleri nitel olduğundan yalnız makul bir öznel fark için ret verme. Sorunlu ipuçlarını açıkça işaretle; geçerli olanların korunmasını sağla. Onay, üretimden ayrı native agent bağlamında ve güncel batch hash'ine bağlı olmalıdır. Ölçülmemiş hintability skoru verme.

## Outputs
Kayıt ve ölçüt bazlı kararlar, gerekçeler, ret listesi ve inceleme kapsamı.

## Acceptance Criteria
İncelenen her kayıt için izlenebilir karar vardır; PASS yalnızca incelenen kapsamı ifade eder.

## Failure Handling
Bağlam yetersizse kararı beklet ve eksik bilgiyi belirt.

## Restrictions
Ölçülmemiş embedding skoru veya corpus istatistiği uydurma. LLM incelemesini oyuncu testi ya da matematiksel ölçüm sayma. Yapısal validator yerine geçme.
