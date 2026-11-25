---
name: hint-generation
description: Sahtekar kelimeleri için zorluklara ayrılmış ipuçları ve ilişki gerekçeleri üretirken kullanılır; bağımsız onay vermez.
---

## Purpose
Kelime başına `REQUIREMENTS.md` hedefindeki 9 easy, 9 medium, 9 hard ipucunu hazırlamak.

## Trigger Conditions
Kelime veya batch için ipucu üretimi ya da revizyonu istendiğinde.

## Required Context
`AGENTS.md`, `REQUIREMENTS.md`, `ROADMAP.md`, kelime/kategori/zorluk ve mevcut ipuçları.

## Inputs
Kelime kayıtları, batch kimliği ve varsa değerlendirme geri bildirimi.

## Workflow
Fiziksel, çevresel, işlevsel, kültürel, deneyimsel ve dolaylı ilişkileri çeşitlendir. Her ipucunun kısa ilişki gerekçesini geliştirme verisinde tut; runtime'a yalnızca gereken ipucu alanlarını aktar. Semantic relevance, guessability ve ambiguity ölçütlerini ayrı düşün. Zor ipucunu alakasız ipucuyla karıştırma. Kelimeyi veya cevabı açık eden türevleri, tekrarları ve yapay eş anlamlı varyasyonları ele. Kalıcı geliştirme şeması henüz belirlenmedi.

## Outputs
Seviye bazlı 27 yapılandırılmış ipucu adayı, ayrı gerekçeler ve eksik/şüpheli kayıt raporu.

## Acceptance Criteria
Her seviyede dokuz, toplamda 27 farklı açıklanabilir aday bulunur; çıktı henüz semantik onay değildir.

## Failure Handling
Yeterli nitelikli ipucu yoksa sayısal açığı bildir, yapay ipucuyla doldurma.

## Restrictions
Runtime kodunu veya gereksinimleri değiştirme; doğrulanmamış ipuçlarını yayınlanabilir sayma.
