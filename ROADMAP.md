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
| 8 | Pilot Dataset Generation | Tamamlandı | Doğa ve kamp için üç 10 kelimelik batch üretildi; toplam 30 yeni kelime ve 810 ipucu kontrollü merge edildi. |
| 9 | Pilot Dataset Quality Assurance | Tamamlandı | Üç pilot batch bağımsız semantik inceleme, hedefli revizyon, yapısal doğrulama ve hash bağlı onaydan geçti; 30/30 kelime ve 810/810 ipucu PASS. Gerçek oyuncu testi yapılmadı. |
| 10 | Large-Scale Dataset Generation | Sürüyor | Doğa ve kamp, Spor, Coğrafya ve Sanat kategorileri 300/300 tamamlandı. Sıradaki üretim kategorisi Yiyecek ve içecek; Ünlüler en son üretilecek. Ülkeler BLOCKED durumundadır. Hedef 30 × 300 = 9.000 kelime ve 243.000 ipucu. |
| 11 | Full Dataset Validation | Bekliyor | 30 kategori, kategori başına 100/100/100 zorluk, kategoriler arası tekrarsız 9.000 kelime, kelime başına 9/9/9 benzersiz ipucu ve 243.000 toplam kayıt doğrulanır; kalite incelemesi tamamlanır. |
| 12 | Software Testing | Bekliyor | 3–10 oyuncu, 1–3 sahtekar, seçim/dağıtım/gizleme/oylama ve yeni tur sınır durumları test edilir; test sonuçları kaydedilir. |
| 13 | Production Build | Bekliyor | Test edilmiş veri ve koddan tek HTML üretilir; çevrimdışı ve mobil çalışma doğrulanır; önceki tüm kabul ölçütleri karşılanır. |

## Kategori üretim sırası

Tamamlanan Doğa ve kamp → Spor → Coğrafya → Sanat dizisini Yiyecek ve içecek → Sinema → Diziler → Müzik → Hayvanlar → Teknoloji → Meslekler → Tarih → Mitoloji → Bilim → Uzay ve astronomi → Video oyunları → Markalar → Araçlar ve ulaşım → Ev eşyaları → Giyim ve aksesuar → Çizgi film ve animasyon → Kurgusal karakterler → Edebiyat → Ülkeler → Şehirler → Günlük yaşam → Duygular ve kavramlar → Hobiler ve aktiviteler → Mekanlar → Ünlüler izler. Bu yalnızca **üretim sırasıdır**; kategori kimliği, veri şeması, legacy kayıtları ve oyun arayüzündeki sıra korunur. Ünlüler, diğer 29 kategorinin üretimi tamamlanmadan başlatılmaz. Her tamamlanan kategori için `AGENTS.md` checkpoint kuralı uygulanır; sonraki kategori kullanıcı talimatıyla başlar.

Ülkeler BLOCKED durumundadır. Kullanıcının onayladığı gelecek kapsam **“Ülkeler ve tarihi devletler”**dir; bu karar mevcut blokajı kaldırmaz veya bugünkü kategori kimliğini değiştirmez. Kaliteyi düşürerek hedef doldurulmaz. Pilot kapsamı ve ölçüm yöntemi ilgili aşamadan önce belirlenir.

Phase 2 token optimizasyonu: review-v2 kapısı, hash bağlı review geçmişi, hedefli PASS devri ve kompakt kelime indeksi uygulanıyor. Token tasarrufu henüz ölçülmedi; ayrı LLM benchmark'ı bu üretim oturumunun kapsamında değildir.
