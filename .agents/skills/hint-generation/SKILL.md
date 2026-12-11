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
Fiziksel, çevresel, işlevsel, kültürel, deneyimsel ve dolaylı ilişkileri çeşitlendir. Yalnız belirsiz veya uzak çağrışımlarda kısa ilişki gerekçesini isteğe bağlı `generation.rationale` alanında tut; runtime'a yalnızca gereken ipucu alanlarını aktar. Semantic relevance, guessability ve ambiguity ölçütlerini ayrı düşün. Zor ipucunu alakasız ipucuyla karıştırma. Kelimeyi veya cevabı açık eden türevleri, tekrarları ve yapay eş anlamlı varyasyonları ele. Batch içeriğini yalnız `scripts/batch_manager.py` üzerinden yaz.

Kelime seçimini ve hintability düzeyini birlikte değerlendir. **Varsayılan olarak doğrudan 9 easy, 9 medium, 9 hard olmak üzere 27 ipucu üret.** Her ipucu için gerekçe zorunlu değildir. Aynı kavramın çekimleri, eş anlamlıları ve yeniden ifadeleri tekrardır; aynı ilişki türündeki farklı nesne, olay veya kavramlar otomatik tekrar değildir. Birbiriyle ilişkili ipuçlarını sırf bu nedenle eleme; belirsizlik sosyal çıkarım oyununda yararlı olabilir. Zayıf bağları, tanım cümlelerini, cevap kökünü ve yapay ifadeleri ele. 27 güvenilir ipucu çıkmıyorsa yalnız gerektiğinde 36–45 adaylık alternatif havuz oluştur; artan adaylar runtime'a girmez. Yine açık varsa kelimeyi yeniden değerlendirmeye gönder. Kalite geri bildiriminde mümkün olduğunca yalnız sorunlu ipuçlarını değiştir ve diğer geçerli ipuçlarını koru.

İpucu benzersizliğini ve anlamsal çeşitliliği yalnız **aynı hedef kelimenin kendi 27 ipucu** içinde değerlendir. Farklı hedef kelimeler veya kategoriler aynı ya da anlamsal olarak benzer ipuçlarını kullanabilir. Aynı ilişki türünde farklı bağlantılar sunan ipuçlarını ise otomatik olarak farklı sayma; gerçek anlamsal ayrımı incele.

## Outputs
Seviye bazlı 27 yapılandırılmış ipucu adayı, gerektiğinde kısa gerekçeler ve eksik/şüpheli kayıt raporu.

Alternatif aday havuzu kullanıldıysa aday sayısı, elenenler ve nedenleri; seçilen 9/9/9 ve varsa kalite açığı.

## Acceptance Criteria
Her seviyede dokuz, toplamda 27 farklı açıklanabilir aday bulunur; çıktı henüz semantik onay değildir.

## Failure Handling
Yeterli nitelikli ipucu yoksa sayısal açığı bildir, yapay ipucuyla doldurma.

## Restrictions
Runtime kodunu veya gereksinimleri değiştirme; doğrulanmamış ipuçlarını yayınlanabilir sayma.
