---
name: word-generation
description: Sahtekar için kategori ve batch bazında Türkçe oyun kelimesi adayları üretirken kullanılır; sınıflandırma ve ipucu üretimi kapsam dışıdır.
---

## Purpose
`REQUIREMENTS.md` kapsamına uygun, kültürel olarak tanınabilir kelime adayları hazırlamak.

## Trigger Conditions
Bir kategoriye yeni oyun kelimesi adayları gerektiğinde.

## Required Context
Önce `AGENTS.md`, `REQUIREMENTS.md`, `ROADMAP.md` ve kompakt global kelime indeksini oku; açık kategori kararlarını kontrol et.

## Inputs
Kategori, batch kimliği ve boyutu, mevcut kelimeler, varsa izinli harici kaynaklar.

## Workflow
Nesne, olay, kişi, mekân, eylem ve soyut kavram çeşitliliğiyle aday üret. Türkçe kültürel aşinalığı değerlendir; aşırı nadir ve uzmanlık terimlerini ele. İpucu üretiminden önce `scripts/word_index.py` ile legacy, kanonik, aktif ve eş zamanlı aday batchleri tarayıp normalize tam tekrarları ele; yakın yazım adaylarını semantik incelemeye gönder. Yapay varyasyonlarla hedef doldurma. Kaynak kullanırsan künye ve lisansını kaydet. Geliştirme kayıtları için mevcut `data/schemas/development-record.schema.json` sözleşmesine uy; batch içeriğini yalnız `scripts/batch_manager.py` üzerinden yaz.

Her adayın **hintability** düzeyini HIGH, MEDIUM veya LOW olarak kısa gerekçeyle değerlendir. Bu, 27 farklı, kısa, doğal ve açıklanabilir ipucu üretmeye elverişlilik hakkında nitel bir karardır; kelime zorluğundan bağımsızdır ve ölçülmüş skor değildir. Fiziksel, çevresel, işlevsel, kültürel ve deneyimsel ilişki alanlarını düşün. LOW adayları doğrudan batch'e alma; aynı zorlukta, kategoriye uygun ve mevcut veriyle tekrarsız alternatifleri araştır. Sınırdaki adayları ipucu ön elemesine gönder.

Kelime seçimini ipucu üretimiyle birlikte değerlendir: doğrudan 9/9/9 ipucu çıkarılabiliyor mu, bunu Hint Agent ile sınat. Yalnız zorluk etiketi veya varsayılan hintability düzeyiyle kelimeyi kesinleştirme.

## Outputs
Kategori ve batch kimlikli yapılandırılmış JSON adayları, kaynak/provenans bilgisi, elenenler ve eksik hedef raporu.

Her aday için hintability düzeyi ve gerekçesi; LOW ve sınırdaki adaylar için değiştirme veya ön eleme kararı.

## Acceptance Criteria
Adaylar kategoriye uygun ve mevcut havuzda tekrarsızdır; batch tanımlıdır. Adaylar henüz doğrulanmış üretim verisi sayılmaz.

## Failure Handling
Yeterli nitelikli aday yoksa açığı ve nedenini bildir; belirsiz lisansı işaretle.

## Restrictions
Kullanıcı onayı olmadan ücretli API veya kategori kapsamı değişikliği yok. Runtime'a yazma, zorluk atama veya semantik onay verme.
