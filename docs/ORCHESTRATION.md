# Sahtekar multi-agent orchestration protokolü

Ana Codex oturumu **Orchestrator** rolündedir. Bu belge `AGENTS.md`, `REQUIREMENTS.md` ve `ROADMAP.md` ile birlikte uygulanır; ürün gereksinimlerini değiştirmez.

## Doğrulanmış native çalışma yöntemi

Custom agent TOML dosyalarının runtime tarafından otomatik keşfi henüz doğrulanmadı. Doğrulanmış yöntem: Orchestrator standart native `spawn_agent` ile görev açar, ilgili `.codex/agents/<rol>.toml` dosyasının `developer_instructions` içeriğini görev talimatı olarak aktarır ve ilgili `.agents/skills/<skill>/SKILL.md` dosyalarını okumasını açıkça ister. Bu, otomatik custom agent seçimi değildir. Önceki smoke testte üç standart subagent eş zamanlı `running` görüldü; Quality Agent üretim çıktılarından sonra ayrı bağlamda çalıştı. Rol/skill okuması agent raporuyla gözlendi; ayrı skill yürütme izi bulunmadığından bu kanıt `PARTIAL` düzeyindedir.

## Kapasite ve görev sırası

- Ana agent dahil en fazla dört eş zamanlı agent slotu kullanılır; aynı anda en fazla üç subagent çalışır. Proje `.codex/config.toml` dosyası subagent thread üst sınırını üçe ayarlar.
- Bu CLI için doğrulanmış bir maksimum delegation depth yapılandırma anahtarı yoktur. Tek seviyeli görev ağacı kuralı görev talimatlarıyla uygulanır: yalnızca Orchestrator subagent başlatır; subagent başka subagent başlatmaz. Bu kural teknik sandbox sınırı olarak sunulmaz.
- Başlangıç batch boyutu **10 oyun kelimesidir**; pilot sonuçlarındaki kalite, süre ve bağlam kullanımı ölçülerek değiştirilebilir.
- Sıra: kategori bazlı kelime adayları ve sınıflandırma → seçilmiş kelimeler için ipuçları → bağımsız semantik inceleme ve yapısal doğrulama → onaylı kayıtların kontrollü merge işlemi → oyun testleri ve strict validation → production build. Bağımsız batch'ler uygun slotlar içinde paralel işlenebilir.
- Kategori üretim sırası `ROADMAP.md` içinde tanımlıdır. Tamamlanan Doğa ve kamp, Spor, Coğrafya ve Sanat'tan sonra Yiyecek ve içecek üretilir. Ünlüler, diğer 29 kategori tamamlandıktan sonra son sırada başlatılır. Bu plan kategori kimliklerini, veri şemasını, legacy kayıtları veya oyun arayüzündeki sırayı değiştirmez.
- Bir kategori 300 runtime kelimeye ve 100/100/100 zorluk kotasına ulaşıp planlı batch'leri MERGED olduğunda `AGENTS.md` checkpoint'i uygulanır; sonraki kategoriye kullanıcı talimatı olmadan geçilmez.
- `Ülkeler` BLOCKED durumunda kalır. Onaylanan gelecek kapsam “Ülkeler ve tarihi devletler”dir; bugünkü blokajı kaldırmaz. Kaliteyi düşürerek hedef doldurulmaz.

## Görev sözleşmesi ve dosya sahipliği

Orchestrator her görevde kategori, zorluk, batch kimliği ve hedef sayıyı; girdi yollarını; **tekil yazılabilir dosya yollarını**; beklenen çıktı ve acceptance criteria'yı açıkça verir. Batch pipeline uygulanmıştır; görev sahibi yalnız tahsis edilmiş dosyalara yazar. Yazma izni verilmemiş yollar salt okunur kabul edilir. Aynı dosya iki eş zamanlı agente tahsis edilmez; paylaşılan kaynaklar, ana veri seti ve build çıktısı yalnızca kontrollü entegrasyon aşamasında tek sahip tarafından yazılır. Subagent mesajları büyük JSON gövdesi yerine dosya yolu, sayım, durum ve kısa hata özeti taşır.

| Agent | Girdi | Yazma sahipliği | Kabul ölçütü |
|---|---|---|---|
| Word Agent | Kategori, mevcut kelime havuzu, batch kapsamı | Tahsis edilmiş kelime adayı batch'i | Özgün, kategoriye uygun adaylar; easy/medium/hard gerekçeleri ve tekrar taraması |
| Hint Agent | Kilitlenmiş kelimeler ve mevcut ipuçları | Tahsis edilmiş ipucu batch'i | Kelime başına 9/9/9 farklı, gerekçeli ipucu adayı veya açık eksik raporu |
| Quality Agent | Word/Hint çıktıları ve gerekçeler | Tahsis edilmiş değerlendirme raporu | Kayıt bazlı PASS/REVISE/REJECT; ayrı semantik ve yapısal sonuçlar |
| Software Agent | Kod, veri şeması ve doğrulama/test gereksinimleri | Tahsis edilmiş pipeline, oyun veya test dosyaları | Çalıştırılan test kanıtı; strict kapılı ve çevrimdışı build tasarımı |

## Pipeline ile görev yönetimi

Orchestrator `plan_batches.py --dry-run` ile hedef ve mevcut manifestleri okur; açık ürün kararı bekleyen `Ülkeler` batch'lerini üretime vermez. Onaylanan plan için manifest oluşturulur. Word/Hint Agent'a tekil batch sahipliği `batch_manager.py claim` ile atanır; içerik yalnızca `batch_manager.py write` yoluyla kaydedilir. Doğrudan `data/batches/<batch_id>.json` yazımı yasaktır. `write`, batch içeriği ve manifest checkpoint'ini aynı sahiplik ve OS advisory lock altında günceller. Süreç kesintisinde Orchestrator eski yazarın durduğunu doğrular; ancak o zaman beklenen checkpoint hash'iyle sahiplik devri yapar. Quality Agent ayrı bağlamda `data/reviews/<batch_id>.json` kararlarını yazar. `validate_dataset.py` partial/strict yapıyı kontrol eder; `merge_dataset.py --dry-run` çakışmaları yazmadan gösterir. Başarılı merge `data/categories/` içindeki kanonik kaydı günceller. `dataset_status.py` planlanan, tamamlanan ve production-ready ilerlemeyi ayrı ölçer. Bu scriptler agent'ın içerik üretme veya semantik inceleme görevini üstlenmez.

## İnceleme, geri dönüş ve merge

Kelime adaylarında zorluk ile hintability ayrı değerlendirilir; seçim ve ipucu üretimi birlikte sınanır. Hintability HIGH/MEDIUM/LOW nitel karardır, matematiksel skor değildir. Hint Agent varsayılan olarak doğrudan 9/9/9 ipucu üretir; yalnız gerektiğinde 36–45 adaylık alternatif havuz kullanır. Artan adaylar runtime'a girmez. Aynı kavramın çekim/eş anlam/yeniden ifadeleri tekrar, aynı ilişki türündeki farklı nesne ve olaylar otomatik tekrar değildir. İlişkili ipuçları sırf ilişkili diye reddedilmez; zayıf bağ, cevap sızıntısı ve yapay ifade denetimi sürer. Zorluk nitel ve kısmen özneldir. Revizyonda yalnız sorunlu ipuçları değiştirilir; geçerli ipuçları korunur. 27 güvenilir ipucu çıkmayan kelime Word Agent'a geri döner. Üretimden ayrı native Quality Agent ilk incelemede her kaydın 27 ipucunu inceler ve PASS/REVISE kararlarını kısmi review-v2 olarak yayımlar. Böylece değişmeyen PASS kararları sonraki checkpoint'te hash ve kapsam doğrulamasıyla devralınabilir.

Global benzersizlik yalnız hedef kelimeler için geçerlidir. İpucu benzersizliği ve anlamsal çeşitlilik her hedef kelimenin kendi 27 ipucunda incelenir; farklı hedef kelimeler ve kategoriler aynı veya benzer ipucunu kullanabilir. Bir ipucunu başka hedefte kullanıldığı için REVISE/REJECT etme. Aynı ilişki türündeki ipuçlarının farklı anlamsal bağlantılar sunup sunmadığını ayrıca değerlendir; cevap sızıntısı, anlamsal ilişki, zorluk ve tahmin edilebilirlik denetimleri sürer.

Orchestrator tamamlanan dosyaların varlığını, şemasını, programatik sayımlarını, görev kapsamını ve rapor kanıtını doğrular. Quality Agent'ın `REVISE` veya `REJECT` kararı ilgili üretim agent'ına gerekçeyle geri verilir. Revizyondan **önce** kısmi v2 review `publish_review` ile saklanır; yalnız geçici sorun listesi bırakmak PASS devrini mümkün kılmaz. Revize edilen kayıtların 27 ipucunun tamamı yeniden bağımsız incelenir; batch genelindeki semantik tekrar/ilişki kontrolü yenilenir. Yalnız önceki v2 incelemede PASS olan, runtime hash'i değişmeyen ve önceki batch semantik kontrolü PASS olan kayıtlar `carried_from` alabilir. Reddedilenler onaylı havuza girmez. Sadece batch geneli PASS kararı ve gerekli yapısal kontrolü geçmiş kayıtlar kontrollü, tekrarlanabilir merge ile ana veri setine alınır. Nihai production için ayrıca strict doğrulama ve oyun testleri gerekir. LLM incelemesi gerçek oyuncu testi olarak sunulmaz.

## Kesinti ve yetki sınırları

Her batch kendi kimliği, girdi sürümü, durum ve çıktı yoluyla izlenir; tamamlanmış ve doğrulanmış batch yeniden üretilmeden devam edilebilir. Limit, kesinti veya hata halinde mevcut çıktılar korunur; kısmi dosya onaylı sayılmaz. Başarısız batch yalnızca hata nedeni ve yazma sahibi netleştirildikten sonra yeniden çalıştırılır. Agent'lar birbirlerinin dosyasına eş zamanlı yazmaz. Kullanıcı onayı olmadan commit veya push yapılmaz.

## Phase 2 görev bağlamı

Bir agent görevi birden fazla bağımsız 10 kelimelik batch'i içerebilir; kalıcı batch boyutu ve paralel agent varsayılanı değişmez. Görev paketinde yalnız ilgili kategori, batch kimlikleri, sahiplik, kompakt kelime indeksi yolu ve gerekli rubrik bulunur. Her batch için ayrı checkpoint ve review hash zinciri korunur. Hint Agent doğrudan 9/9/9 üretir; `generation.rationale` isteğe bağlıdır. Quality Agent 27 ipucunun tamamını bağımsız inceler ve ilk turda sorun varsa kısmi review-v2 REVISE/REJECT, tüm kapılar geçince PASS yayımlar. Eski v1 review yalnız MERGED geçmiş uyumluluğu için okunur.
