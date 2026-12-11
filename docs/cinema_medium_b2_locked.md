# Sinema medium b0002 — kelime ön elemesi

Bu 10 hedef, Word Agent'ın **kelime ve nitel hintability ön elemesinden geçen** adaylarıdır. İpucu üretimi ve bağımsız semantik onay henüz yapılmadı; 27 güvenilir ipucu çıkarılamayan hedef batch'e yazılmadan geri gönderilmelidir. Zorluk önerisi hepsi `medium`dur. Harici kaynak kullanılmadı; film ayrıntıları ipucu üretiminde doğrulanmalıdır.

| Hedef | Hintability | Medium gerekçesi ve bağımsız ipucu eksenleri |
|---|---|---|
| Kış Uykusu | HIGH | Tanınan festival filmi; Kapadokya oteli, Aydın–Nihal ilişkisi, Nuri Bilge Ceylan, Cannes, sınıf/taşra çatışması. |
| Ahlat Ağacı | HIGH | Bilinen fakat gündelik değil; Sinan, Çanakkale, yazarlık, baba–oğul, öğretmenlik, borç ve taşra eksenleri. |
| Uzak | MEDIUM | Sinema genel kültüründe bilinir; Mahmut–Yusuf, İstanbul, fotoğrafçılık, taşra–kent karşıtlığı, Cannes. Kısa başlık için film kimliği ayrıca sınanmalı. |
| Mustang | HIGH | Orta bilinirlik; beş kız kardeş, Karadeniz, okul, ev içi baskı, özgürlük, yönetmen ve uluslararası dolaşım. |
| Kurak Günler | HIGH | Yakın dönem tanınan film; Emre, Yanıklar, kuraklık, belediye siyaseti, çukur, kasaba gerilimi. |
| Kuru Otlar Üstüne | HIGH | Tanınan ödüllü film; Samet, Doğu Anadolu, öğretmenlik, kış, Sevim, Nuray, Cannes. |
| Nefes: Vatan Sağolsun | HIGH | Türk savaş sineması içinde tanınır; sınır karakolu, komutan, telsiz, dağ, askerlik, çatışma ve gerilim. Tarihsel olay gibi anlatılan ayrıntılar doğrulanmalı. |
| Dağ II | HIGH | Yaygın bilinen yerli aksiyon filmi; iki asker, özel kuvvetler, kurtarma görevi, sınır, ekip bağı, Alper Çağlar. `Dağ` ilk filminden ayrı tekil film kimliği korunmalı. |
| Müslüm | HIGH | Yaygın bilinen biyografik film; Müslüm Gürses, arabesk, çocukluk, baba, Muhterem Nur, oyuncu ve müzik bağlantıları. Easy/medium sınırında; doğrudan ipucunu dozlamalı. |
| Kelebeğin Rüyası | HIGH | Bilinen dönem filmi; iki şair, Zonguldak, maden, tüberküloz, şiir, aşk, yönetmen ve oyuncu bağlantıları. Easy/medium sınırında. |

Ön aday listesinden **Kader, Masumiyet, İklimler, Kız Kardeşler** çıkarıldı: bu batch için bilinirlik ve 27 doğal ipucu üretimi daha riskli. `Uzak` için kısa ad belirsizliği ve 27 ipucu kalitesi ayrıca sınanmalı. `Müslüm` ve `Kelebeğin Rüyası` easy ön aday listesinden buraya taşınmıştır; sonraki easy seçiminde yeniden kullanılmamalıdır. `Nefes: Vatan Sağolsun` ve `Dağ II` başka taslak batch'te yer almıyor.

`scripts/word_index.py` mevcut legacy, kanonik ve aktif batch kayıtlarına karşı normalize tam tekrar taraması bu 10 ad için **0** buldu. Bu tarama farklı dilde eşdeğer adları ve film kimliği belirsizliğini kanıtlamaz. İpucu üretimi sırasında gerçek 9/9/9 ayrımı sınanmalı; başarısız hedef için yeni kelime ön elemesi istenmeli.
