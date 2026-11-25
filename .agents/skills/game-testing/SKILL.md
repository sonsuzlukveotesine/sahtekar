---
name: game-testing
description: Sahtekar oyun algoritması, gizli bilgi akışı, mobil arayüz ve çevrimdışı kullanım testlerini planlamak veya yürütmek için kullanılır.
---

## Purpose
`REQUIREMENTS.md` oyun kurallarının gözlenebilir davranışını doğrulamak.

## Trigger Conditions
Oyun kodu değiştiğinde veya yazılım testi aşamasında.

## Required Context
`AGENTS.md`, `REQUIREMENTS.md`, `ROADMAP.md`, güncel oyun kaynağı ve mevcut test ortamı; test altyapısını varsayma.

## Inputs
Oynanabilir HTML, senaryolar, veri havuzu ve çalıştırma ortamı.

## Workflow
3–10 oyuncu, 1–3 sahtekar ve en az bir dürüst oyuncu sınırlarını; kategori/kelime/ipucu zorluğu filtrelerini; rastgele sahtekar seçimi, aynı turda farklı ipuçları ve random modunda ortak ipucu seviyesini test et. Gizli gösterimi, kapatmadan ilerleyememeyi, oy sınırını, sonuçta her sahtekarın ipucunu ve yeni turu kontrol et. Mobil dikey görünümü ve ağsız açılmayı gözlemle. Deterministik rastgelelik testi için kontrollü RNG veya dependency injection değerlendir; uygulanması ayrı kod aşamasıdır.

## Outputs
Senaryo, ortam, beklenen/gerçek sonuç, PASS/FAIL/SKIP ve hata kanıtı.

## Acceptance Criteria
Kritik sınır durumları ölçülür; başarılı denilen testler gerçekten çalıştırılmıştır.

## Failure Handling
Ortam yoksa SKIP/BLOCKED kaydet; hatayı yeniden üretme adımlarıyla bildir.

## Restrictions
Test planını test başarısı olarak sunma; ürün kimliğini veya gereksinimleri değiştirme.
