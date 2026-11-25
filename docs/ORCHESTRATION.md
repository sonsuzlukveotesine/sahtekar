# Sahtekar multi-agent orchestration protokolü

Ana Codex oturumu **Orchestrator** rolündedir. Bu belge `AGENTS.md`, `REQUIREMENTS.md` ve `ROADMAP.md` ile birlikte uygulanır; ürün gereksinimlerini değiştirmez.

## Kapasite ve görev sırası

- Ana agent dahil en fazla dört eş zamanlı agent slotu kullanılır; aynı anda en fazla üç subagent çalışır. Proje `.codex/config.toml` dosyası subagent thread üst sınırını üçe ayarlar.
- Bu CLI için doğrulanmış bir maksimum delegation depth yapılandırma anahtarı yoktur. Tek seviyeli görev ağacı kuralı görev talimatlarıyla uygulanır: yalnızca Orchestrator subagent başlatır; subagent başka subagent başlatmaz. Bu kural teknik sandbox sınırı olarak sunulmaz.
- Başlangıç batch boyutu **10 oyun kelimesidir**; pilot sonuçlarındaki kalite, süre ve bağlam kullanımı ölçülerek değiştirilebilir.
- Sıra: kategori bazlı kelime adayları ve sınıflandırma → seçilmiş kelimeler için ipuçları → bağımsız semantik inceleme ve yapısal doğrulama → onaylı kayıtların kontrollü merge işlemi → oyun testleri ve strict validation → production build. Bağımsız batch'ler uygun slotlar içinde paralel işlenebilir.
- `Ülkeler` kategorisinde 300 benzersiz ve kaliteli öğe hedefi çözülmemiş ürün kararıdır. Kullanıcı onayı olmadan kategori kapsamı değiştirilmez veya sayı yapay veriyle doldurulmaz.

## Görev sözleşmesi ve dosya sahipliği

Orchestrator her görevde kategori, zorluk, batch kimliği ve hedef sayıyı; girdi yollarını; **tekil yazılabilir dosya yollarını**; beklenen çıktı ve acceptance criteria'yı açıkça verir. Henüz pipeline batch dizinleri/şeması oluşturulmadığından var olmayan yollar mevcut sayılmaz. Yazma izni verilmemiş yollar salt okunur kabul edilir. Aynı dosya iki eş zamanlı agente tahsis edilmez; paylaşılan kaynaklar, ana veri seti ve build çıktısı yalnızca kontrollü entegrasyon aşamasında tek sahip tarafından yazılır. Subagent mesajları büyük JSON gövdesi yerine dosya yolu, sayım, durum ve kısa hata özeti taşır.

| Agent | Girdi | Yazma sahipliği | Kabul ölçütü |
|---|---|---|---|
| Word Agent | Kategori, mevcut kelime havuzu, batch kapsamı | Tahsis edilmiş kelime adayı batch'i | Özgün, kategoriye uygun adaylar; easy/medium/hard gerekçeleri ve tekrar taraması |
| Hint Agent | Kilitlenmiş kelimeler ve mevcut ipuçları | Tahsis edilmiş ipucu batch'i | Kelime başına 9/9/9 farklı, gerekçeli ipucu adayı veya açık eksik raporu |
| Quality Agent | Word/Hint çıktıları ve gerekçeler | Tahsis edilmiş değerlendirme raporu | Kayıt bazlı PASS/REVISE/REJECT; ayrı semantik ve yapısal sonuçlar |
| Software Agent | Kod, veri şeması ve doğrulama/test gereksinimleri | Tahsis edilmiş pipeline, oyun veya test dosyaları | Çalıştırılan test kanıtı; strict kapılı ve çevrimdışı build tasarımı |

## İnceleme, geri dönüş ve merge

Orchestrator tamamlanan dosyaların varlığını, şemasını, programatik sayımlarını, görev kapsamını ve rapor kanıtını doğrular. Quality Agent'ın `REVISE` veya `REJECT` kararı ilgili üretim agent'ına gerekçeyle geri verilir. Revize edilen batch tekrar bağımsız incelemeden geçer; reddedilenler onaylı havuza girmez. Sadece PASS kararı ve gerekli yapısal kontrolü geçmiş kayıtlar kontrollü, tekrarlanabilir merge ile ana veri setine alınır. Nihai production için ayrıca strict doğrulama ve oyun testleri gerekir. LLM incelemesi gerçek oyuncu testi olarak sunulmaz.

## Kesinti ve yetki sınırları

Her batch kendi kimliği, girdi sürümü, durum ve çıktı yoluyla izlenir; tamamlanmış ve doğrulanmış batch yeniden üretilmeden devam edilebilir. Limit, kesinti veya hata halinde mevcut çıktılar korunur; kısmi dosya onaylı sayılmaz. Başarısız batch yalnızca hata nedeni ve yazma sahibi netleştirildikten sonra yeniden çalıştırılır. Agent'lar birbirlerinin dosyasına eş zamanlı yazmaz. Kullanıcı onayı olmadan commit veya push yapılmaz.
