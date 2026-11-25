---
name: word-generation
description: Sahtekar için kategori ve batch bazında Türkçe oyun kelimesi adayları üretirken kullanılır; sınıflandırma ve ipucu üretimi kapsam dışıdır.
---

## Purpose
`REQUIREMENTS.md` kapsamına uygun, kültürel olarak tanınabilir kelime adayları hazırlamak.

## Trigger Conditions
Bir kategoriye yeni oyun kelimesi adayları gerektiğinde.

## Required Context
Önce `AGENTS.md`, `REQUIREMENTS.md`, `ROADMAP.md` ve mevcut kelime havuzunu oku; açık kategori kararlarını kontrol et.

## Inputs
Kategori, batch kimliği ve boyutu, mevcut kelimeler, varsa izinli harici kaynaklar.

## Workflow
Nesne, olay, kişi, mekân, eylem ve soyut kavram çeşitliliğiyle aday üret. Türkçe kültürel aşinalığı değerlendir; aşırı nadir ve uzmanlık terimlerini ele. Mevcut havuzda kategori içi ve arası tekrarları, Unicode ve Türkçe harfleri gözeterek kontrol et. Yapay varyasyonlarla hedef doldurma. Kaynak kullanırsan künye ve lisansını kaydet. Kalıcı pipeline şeması henüz yoktur; var olmayan script'e dayanma.

## Outputs
Kategori ve batch kimlikli yapılandırılmış JSON adayları, kaynak/provenans bilgisi, elenenler ve eksik hedef raporu.

## Acceptance Criteria
Adaylar kategoriye uygun ve mevcut havuzda tekrarsızdır; batch tanımlıdır. Adaylar henüz doğrulanmış üretim verisi sayılmaz.

## Failure Handling
Yeterli nitelikli aday yoksa açığı ve nedenini bildir; belirsiz lisansı işaretle.

## Restrictions
Kullanıcı onayı olmadan ücretli API veya kategori kapsamı değişikliği yok. Runtime'a yazma, zorluk atama veya semantik onay verme.
