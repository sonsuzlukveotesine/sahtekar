---
name: production-build
description: Sahtekar'ın doğrulanmış veriden tek dosyalık çevrimdışı production HTML çıktısını oluşturma ve denetleme iş akışında kullanılır.
---

## Purpose
Yalnızca `REQUIREMENTS.md` ve strict doğrulama koşulları karşılanınca üretim sürümü hazırlamak.

## Trigger Conditions
Production build veya release adayı istendiğinde.

## Required Context
`AGENTS.md`, `REQUIREMENTS.md`, `ROADMAP.md`, HTML/CSS/JS kaynağı, veri, strict validator sonucu ve oyun testleri. Strict validator henüz uygulanmadıysa production build'e geçme.

## Inputs
Doğrulanmış veri, kaynaklar, test kayıtları ve çıktı yolu.

## Workflow
Strict production validation başarısızsa dur. HTML, CSS, JS ve statik veriyi tek HTML'de birleştir. Runtime'da LLM, AI modeli, API, ağ veya harici bağımlılık bulunmadığını kontrol et. JavaScript syntax kontrolü ve gömülü verinin kategori/kelime/ipucu sayımını yap. Dosya byte boyutu ve SHA-256 değerini raporla. Geçici çıktıdan atomik geçişle son çalışan sürümü hata halinde koru. Otomasyon araçları ileriki aşamada geliştirilecek.

## Outputs
Tek HTML, doğrulama ve test kanıtı, gerçek sayılar, byte boyutu ve SHA-256; hata halinde başarısızlık raporu.

## Acceptance Criteria
Strict doğrulama, gerekli oyun testleri, syntax, çevrimdışı ve tek dosya kontrolleri başarılıdır.

## Failure Handling
Kapı başarısızsa production çıktısını değiştirme; eksik veriyle geliştirme sürümünü release diye etiketleme.

## Restrictions
Commit, push ve harici yayın için mevcut yetkilendirme sınırlarına uy; doğrulanmamış veriyle production build yapma.
