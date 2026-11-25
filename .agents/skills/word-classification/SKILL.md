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
Bilinirlik, günlük kullanım, kavramsal derinlik ve hakkında konuşma kolaylığını değerlendir. `hard` seviyesini bilinmeyen terimle eşitleme. Seviyeyi ve gerekçeyi geliştirme verisinde sakla; kalıcı şema sonraki pipeline aşamasında belirlenecek. Kategori başına 100/100/100 hedefini programatik izle, kaliteyi sayıya uydurma.

## Outputs
Kelime kimliği, önerilen seviye, kısa gerekçe, belirsizlik ve kategori sayımları.

## Acceptance Criteria
Her atama gerekçelidir ve hedefe uzaklık hesaplanır.

## Failure Handling
Sınırdaki kelimeleri incelemeye gönder; nitelikli kelime açığını raporla.

## Restrictions
Kelime veya ipucu üretme; sınıflandırmayı bağımsız semantik onay sayma; gereksinimleri değiştirme.
