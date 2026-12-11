# Sinema easy: aday kelime checkpoint'i

Bu liste yalnız kelime adayıdır. İpucu ön elemesi, bağımsız semantik inceleme ve batch merge tamamlanmadan üretim verisi sayılmaz. Tüm adaylar özgün film adıdır; başka dilde aynı filmin ikinci adını ayrı hedef olarak içermez. Film ve seri ayrımı ipucu üretiminde ayrıca incelenmelidir.

**Kota güncellemesi:** `Müslüm` ve `Kelebeğin Rüyası`, medium b0002 kelime ön elemesinde o batch için ayrıldı. Medium b0002 bu hedeflerle merge edilirse easy b0004 için iki yeni aday seçilmelidir; iki listede birden üretime alınmamalıdır.

| Batch | Adaylar (hepsi easy) | Hintability ve sınıflandırma gerekçesi |
|---|---|---|
| b0003 (10) | Şaban Oğlu Şaban; Kibar Feyzo; Süt Kardeşler; Banker Bilo; Züğürt Ağa; Çiçek Abbas; Muhsin Bey; Davaro; Mavi Boncuk; Gülen Gözler | HIGH: Türk sinemasının yaygın komedileri; karakter, mekân, olay, oyuncu ve dönem bağlantıları çoktur. Muhsin Bey ve Çiçek Abbas için bilinirlik medium sınırında, ipucu ön elemesi gerekir. |
| b0004 (10) | Aile Arasında; Organize İşler; Kelebeğin Rüyası; Mucize; Cep Herkülü: Naim Süleymanoğlu; Deliha; Müslüm; Arif V 216; Recep İvedik; Kocan Kadar Konuş | HIGH: yakın dönem Türk sinemasında yaygın adlar, karakter/oyuncu/tema ipuçları mümkün. Kelebeğin Rüyası ile Kocan Kadar Konuş easy/medium sınırında. |
| b0005 (10) | Geleceğe Dönüş; Terminatör; Rambo; Rocky; E.T.; Jumanji; Narnia Günlükleri; Alacakaranlık Efsanesi; Açlık Oyunları; Örümcek Adam | HIGH: geniş kitlece bilinen film veya açıkça seri adları; karakter, nesne, tür ve popüler kültür bağı bulunur. Seri ile tekil film adı ayrımı korunmalı. |
| b0006 (10) | Demir Adam; Kara Panter; Kaptan Amerika: İlk Yenilmez; Aquaman; Galaksinin Koruyucuları; Deadpool; Logan; Doktor Strange; Ant-Man; Wonder Woman | HIGH: süper kahraman sinemasının tanınan film adları; oyuncu, karakter, güç ve evren bağlantıları çeşitli. Karakter kategorisindeki aynı adlı hedefler için kategori sınırı incelemesi gerekli. |
| b0007 (10) | Sevimli Canavarlar; Oyuncak Hikâyesi; Arabalar; Ters Yüz; Yukarı Bak; Ratatuy; Elemental; İnanılmaz Aile; Coco; Neşeli Ayaklar | HIGH/MEDIUM: bilinen animasyon filmleri. Çizgi film ve animasyon kategorisiyle kategori uygunluğu ve tam tekrar kontrolü özellikle gerekli. Elemental easy/medium sınırında. |
| b0008 (10) | Çizmeli Kedi; Rio; Kung Fu Panda; Madagaskar; Çılgın Hırsız; Minyonlar; Ejderhanı Nasıl Eğitirsin; Moana; Karlar Ülkesi; Zootropolis | HIGH: yaygın animasyon film/seri adları. Çizgi film ve animasyon kategorisiyle sınır incelemesi gerekli. |
| b0009 (10) | Kral Şakir: Oyun Zamanı; Rafadan Tayfa: Dehliz Macerası; Kaptan Pengu ve Arkadaşları; Doru; Ayı Kardeşler: Kurtarma Operasyonu; Patron Bebek; Sing; Evcil Hayvanların Gizli Yaşamı; SüngerBob KarePantolon: Firarda; Otel Transilvanya | MEDIUM: çocuk sinemasında bilinirlik daha değişken; birçoğu easy sınırında değil. 27 doğal ipucu üretilebilirliği ve başka kategorilerdeki karakter/seri çakışmaları için ön eleme zorunlu; alternatif film adları gerekebilir. |
| b0010 (5) | La La Land; Not Defteri; Aşk Her Yerde; Pretty Woman; Bir Yıldız Doğuyor | MEDIUM: romantik film repertuvarında bilinirlik değişken; easy sınıflandırması ve ipucu üretilebilirliği ön elemesi gerekli. |

## Ön eleme sonucu

Bu checkpoint 75 kota yuvası için geniş bir aday havuzu gösterir; **75 kabul edilmiş kelime içermez**. b0007–b0008 animasyon hedeflerinin kategori sınırı ve b0009–b0010'un easy bilinirliği çözülmeden batch'e yazılmamalıdır. Adaylar `scripts/word_index.py` indeksine karşı normalize tam tekrar açısından tarandı: **0 tam tekrar**. Bu tarama aynı filmin farklı dillerdeki adları gibi anlamsal tekrarları veya gelecek batch çakışmalarını dışlamaz.
