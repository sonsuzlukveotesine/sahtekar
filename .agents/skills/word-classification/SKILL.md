---
name: word-classification
description: Sahtekar oyun kelimelerini gerekçeli olarak easy, medium veya hard sınıfına atamak için kullanılır; yeni kelime üretmez.
---

## Purpose
Kelime zorluğunu `REQUIREMENTS.md` tanımlarına göre tutarlı değerlendirmek.

## Trigger Conditions
Yeni adaylara zorluk atanması veya mevcut atamaların incelenmesi gerektiğinde.

## Required Context
`AGENTS.md`, `REQUIREMENTS.md`, `ROADMAP.md`, adaylar ve kategori başına mevcut sayımlar.

## Inputs
Kategori ve kelime kayıtları, varsa önceki değerlendirme.

## Workflow
Bilinirlik, günlük kullanım, kavramsal derinlik ve hakkında konuşma kolaylığını değerlendir. `hard` seviyesini bilinmeyen terimle eşitleme. Seviyeyi ve gerekçeyi mevcut geliştirme kaydının `generation.rationale` alanında sakla. Kategori başına 100/100/100 hedefini programatik izle, kaliteyi sayıya uydurma.

Kelime zorluğunu hintability'den ayrı karara bağla. HIGH/MEDIUM/LOW hintability gerekçesini gözden geçir: `hard` bir kelime, dar bir ilişki kümesinden 27 yapay varyasyon türetmeyi gerektiriyorsa uygun değildir. Sınıflandırma kararı ipucu üretilebilirliğini tek başına kanıtlamaz; sınırdaki adayı ipucu ön elemesine yönlendir.

Zorluk seviyeleri nitel ve kısmen özneldir. Farklı bir makul seviye yorumu tek başına ret nedeni değildir; bilinirlik, kategori ve hakkında konuşma güçlüğüyle somut gerekçe ver. Kelimeyi seçerken ipucu üretilebilirliği bulgusunu ayrı kaydet.

## Outputs
Kelime kimliği, önerilen seviye, kısa gerekçe, belirsizlik ve kategori sayımları.

Zorluktan ayrı hintability düzeyi ve gerekçesi ile gerektiğinde ön eleme isteği.

## Acceptance Criteria
Her atama gerekçelidir ve hedefe uzaklık hesaplanır.

## Failure Handling
Sınırdaki kelimeleri incelemeye gönder; nitelikli kelime açığını raporla.

## Restrictions
Kelime veya ipucu üretme; sınıflandırmayı bağımsız semantik onay sayma; gereksinimleri değiştirme.
