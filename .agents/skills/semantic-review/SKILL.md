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
Kelime bilinirliği, kategori uygunluğu ve kelime zorluğunu değerlendir. İpuçlarında anlamsal ilişki, cevap tahmin edilebilirliği, başka kavramlara açıklık, seviye tutarlılığı, çeşitlilik, cevap sızıntısı ve anlamsal tekrarları ayrı incele. Her değerlendirmeye gerekçeli `PASS`, `REVISE` veya `REJECT` ver; retleri raporla.

## Outputs
Kayıt ve ölçüt bazlı kararlar, gerekçeler, ret listesi ve inceleme kapsamı.

## Acceptance Criteria
İncelenen her kayıt için izlenebilir karar vardır; PASS yalnızca incelenen kapsamı ifade eder.

## Failure Handling
Bağlam yetersizse kararı beklet ve eksik bilgiyi belirt.

## Restrictions
Ölçülmemiş embedding skoru veya corpus istatistiği uydurma. LLM incelemesini oyuncu testi ya da matematiksel ölçüm sayma. Yapısal validator yerine geçme.
