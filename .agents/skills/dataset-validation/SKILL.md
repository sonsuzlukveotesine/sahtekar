---
name: dataset-validation
description: Sahtekar verisinin Python ile deterministik yapısal doğrulamasını partial ve strict production modlarında tasarlamak veya yürütmek için kullanılır.
---

## Purpose
Veri şeması ve sayısal hedefleri tekrarlanabilir biçimde doğrulamak; semantik kalite iddiasında bulunmamak.

## Trigger Conditions
Batch, kaynak veya üretim veri seti doğrulaması istendiğinde.

## Required Context
`AGENTS.md`, `REQUIREMENTS.md`, `ROADMAP.md`, mevcut kaynak ve üretilmiş dosyalar. Yeni validator script'i henüz yoktur.

## Inputs
Veri dosyaları, alan tanımları ve `partial` veya `strict production` modu.

## Workflow
Python `assert` yerine açık hata kodları/mesajları kullan. JSON şemasını, boş/geçersiz alanları ve izinli seviyeleri denetle. Unicode normalizasyonu ve Türkçe büyük/küçük harf eşlemesini açık bir karşılaştırma kuralıyla uygula. Hedef kelimelerin kategori içi/arası tekrarlarını, yalnız aynı hedef kelimenin 27 ipucundaki tekrarları, kelimenin kendi ipucu olmasını, kaynak ile üretilmiş dosya tutarlılığını kontrol et. Farklı hedef kelimeler ve kategoriler arasında aynı ipucu serbesttir. Partial modda batch yapısını doğrula ve eksik hedefleri bildir. Strict modda tam 30 kategori, kategori başına 300 ve 100/100/100, 9.000 kelime, kelime başına 9/9/9 ve 27 farklı ipucu, 243.000 toplam kayıt şarttır.

## Outputs
Mod, dosya kimlikleri, programatik sayımlar, hata listesi ve sonuç durumu.

## Acceptance Criteria
Aynı girdi aynı sonucu verir; strict moddaki her hata production geçişini durdurur. Partial mod production onayı değildir.

## Failure Handling
Hatalı kaydın konumunu ve nedenini bildir; sessiz düzeltme yapma.

## Restrictions
Yapısal doğrulamayı semantik onay sayma; henüz olmayan script veya şemayı varmış gibi gösterme.
