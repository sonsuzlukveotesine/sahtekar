# Sahtekar — yol haritası

Başlangıç durumu: **30 kategori, 450 oyun kelimesi, 3.348 ipucu**; yalnızca **21 kelimede 27 ipucu** var. Nihai hedef **9.000 kelime ve 243.000 ipucu**. Aşağıdaki ölçütler karşılanmadan production release tamamlanmış sayılmaz.

| # | Aşama | Durum | Ölçülebilir kabul ölçütü |
|---|---|---|---|
| 1 | Repository Discovery | Tamamlandı | Dizinler, oyun akışı, veri şeması ve mevcut sayılar dosyalar incelenerek raporlandı. |
| 2 | Git Setup | Tamamlandı | Yerel Git deposu mevcut ve kişisel GitHub `origin` bağlantısı tanımlı. |
| 3 | Context Engineering | Tamamlandı | Kök dizinde `AGENTS.md`, `REQUIREMENTS.md`, `ROADMAP.md` bulunur; ürün hedefleri, çalışma kuralları ve açık kararlar tutarlıdır. |
| 4 | Skill Engineering | Kısmi doğrulandı | Yedi skill keşfedildi ve smoke testte rol/skill okuması agent raporlarıyla görüldü; ayrı runtime kullanım izi bulunmuyor. |
| 5 | Multi-Agent Architecture | Tamamlandı (açık rol delegasyonu) | Sorumluluklar ve dosya sahipliği tanımlandı; üç native subagent paralel, Quality Agent sonradan çalıştı. Custom agent otomatik keşfi doğrulanmadı. |
| 6 | Project Architecture Refactoring | Tamamlandı (geliştirme build'i) | HTML/CSS/JS kaynakları ayrıldı; mevcut 30/450/3.348 veri ve açılış kimliği korundu; tek dosyalık çevrimdışı geliştirme çıktısı üretildi. Deterministik arayüz regresyonu geçti; gerçek tarayıcı/telefon testi yapılmadı. |
| 7 | Data Engineering Pipeline | Tamamlandı (kapsam sınırıyla) | Batch planlama/yönetim, partial/strict doğrulama, kontrollü merge, durum raporu ve build entegrasyonu uygulandı; 38 geçici fixture testi geçti ve bağımsız QA düzeltmeleri doğruladı. Tam ölçekli review→merge→strict başarı zinciri uçtan uca test edilmedi. |
| 8 | Pilot Dataset Generation | Bekliyor | Önceden belirlenmiş pilot kapsamındaki kelime ve her kelime için 27 ipucu üretilir; kapsam ve sayılar kaydedilir. |
| 9 | Pilot Dataset Quality Assurance | Bekliyor | Pilotun semantic relevance, guessability, ambiguity ve zorluk değerlendirmeleri ayrı kaydedilir; hatalar düzeltilir veya reddedilir. |
| 10 | Large-Scale Dataset Generation | Bekliyor | Onaylı kategori kapsamlarında 30 × 300 = 9.000 benzersiz kelime ve kelime başına 27 ipucu hazırlanır; açık kategori kararları çözülür. |
| 11 | Full Dataset Validation | Bekliyor | 30 kategori, kategori başına 100/100/100 zorluk, kategoriler arası tekrarsız 9.000 kelime, kelime başına 9/9/9 benzersiz ipucu ve 243.000 toplam kayıt doğrulanır; kalite incelemesi tamamlanır. |
| 12 | Software Testing | Bekliyor | 3–10 oyuncu, 1–3 sahtekar, seçim/dağıtım/gizleme/oylama ve yeni tur sınır durumları test edilir; test sonuçları kaydedilir. |
| 13 | Production Build | Bekliyor | Test edilmiş veri ve koddan tek HTML üretilir; çevrimdışı ve mobil çalışma doğrulanır; önceki tüm kabul ölçütleri karşılanır. |

`Ülkeler` gibi doğal olarak 300 özgün öğe sağlamayabilecek kategorilerin kapsamı bir ürün kararıdır. Kaliteyi düşürerek hedef doldurulmaz; kapsam değişikliği kullanıcı onayı gerektirir. Pilot kapsamı ve ölçüm yöntemi ilgili aşamadan önce belirlenir.
