# Sinema hard: aday kelime checkpoint’i

Bu liste **95 ön aday** içerir; doğrulanmış batch, semantik PASS veya runtime verisi değildir. `hard` etiketi genel kültürde tanınan ancak hakkında konuşmak için daha fazla sinema bilgisi isteyen filmler için öneridir. Tüm adaylarda hintability yalnız nitel ön tahmindir; Hint Agent 9/9/9 ipucu sınamasından önce hiçbir hedef kilitlenmez. Kaynak: modelin genel kültür bilgisi; harici veri/lisans kullanılmadı.

| Batch | Hedef | Aday filmler | Ön değerlendirme |
|---|---:|---|---|
| hard-b0001 | 10 | Uzak; Kış Uykusu; Ahlat Ağacı; Mayıs Sıkıntısı; İklimler; Üç Maymun; Kuru Otlar Üstüne; Masumiyet; Kader; Yol | Türk auteur sineması: bilinirlik hard sınırında. Yönetmen, tema, ödül ve karakter eksenleri var; Mayıs Sıkıntısı ve İklimler için 27 ipucu ön elemesi kritik. |
| hard-b0002 | 10 | Selvi Boylum Al Yazmalım; Sürü; Umut; Susuz Yaz; Sevmek Zamanı; Anayurt Oteli; Arabesk; Propaganda; Karpuz Kabuğundan Gemiler Yapmak; Vesikalı Yarim | Yeşilçam ve Türk sinema tarihi: tanınırlık ve kültürel bağ güçlü. Sürü, Umut, Sevmek Zamanı ve Anayurt Oteli için oyuncu kitlesi bilinirliği ayrıca sınanmalı. |
| hard-b0003 | 10 | Citizen Kane; Casablanca; Psycho; Vertigo; Rear Window; North by Northwest; The Birds; 2001: A Space Odyssey; A Clockwork Orange; The Shining | Klasik Hollywood: yönetmen, sahne, oyuncu, teknik etki ve dönem üzerinden 27 ipucu olasılığı yüksek. Türkçe bilinen adlarla aynı filmi ikinci hedef yapma. |
| hard-b0004 | 10 | Bicycle Thieves; La Dolce Vita; 8½; Cinema Paradiso; Life Is Beautiful; The Great Beauty; The Conformist; The Seventh Seal; Wild Strawberries; Persona | İtalyan ve Kuzey Avrupa klasikleri: sinema genel kültüründe bilinir; The Conformist ve Wild Strawberries için ipucu ön elemesi kritik. |
| hard-b0005 | 10 | Breathless; The 400 Blows; Jules and Jim; The Umbrellas of Cherbourg; The Artist; The Intouchables; The Lives of Others; Run Lola Run; Good Bye, Lenin!; Amour | Avrupa sineması: farklı dönem, ülke ve tür. The Umbrellas of Cherbourg ile Amour için genel kültür tanınırlığı ve 27 ipucu ön elemesi gerekli. |
| hard-b0006 | 10 | Seven Samurai; Rashomon; Ikiru; Oldboy; Memories of Murder; The Handmaiden; Burning; In the Mood for Love; Tokyo Story; Shoplifters | Doğu Asya sineması: yönetmen, tür, ödül ve anlatı eksenleri çeşitli. Burning, Tokyo Story ve Shoplifters için tanınırlık eşiği sınanmalı. |
| hard-b0007 | 10 | No Country for Old Men; There Will Be Blood; Black Swan; Birdman; Whiplash; The Revenant; The Grand Budapest Hotel; Her; Moonlight; Everything Everywhere All at Once | Yakın dönem ödüllü filmler: oyuncu, yönetmen, görsel dil ve tema eksenleri güçlü. Bazıları medium olarak yeniden sınıflanabilir. |
| hard-b0008 | 10 | City of God; Central Station; Roma; Y Tu Mamá También; Amores Perros; Pan’s Labyrinth; The Secret in Their Eyes; A Separation; The Salesman; The Hunt | Latin Amerika, İran ve Avrupa karması: yer, tarih, yönetmen ve tema eksenleri var. Central Station ve The Salesman için ipucu ön elemesi gerekli. |
| hard-b0009 | 10 | Blade Runner; Alien; The Thing; The Exorcist; The Godfather Part II; Chinatown; Taxi Driver; Apocalypse Now; Full Metal Jacket; The Deer Hunter | Tür sineması ve Amerikan Yeni Dalgası: çok sayıda bağımsız çağrışım ekseni. Film serisi/tekil bölüm ayrımı The Godfather Part II için korunmalı. |
| hard-b0010 | 5 | The Big Lebowski; The Hateful Eight; Pulp Fiction; Reservoir Dogs; Kill Bill | Kült filmler: geniş sinema genel kültürü bağları; Kill Bill film serisi mi tekil film mi kararını ipucu öncesi netleştir. |

## Tekrar ve kalite kapıları

- `scripts/word_index.py` çıktısındaki global hedef indeksiyle normalize tam tekrar: **0**. Adayların kendi aralarında normalize tam tekrar: **0**. Toplam 95 aday, son batch 5 hedef.
- İngilizce/Türkçe alternatif başlıklar aynı filmin ikinci kaydı olarak alınmamalı. Özellikle klasik Hollywood ve Avrupa filmlerinin yerelleştirilmiş adları sonraki adaylarla karşılaştırılmalı.
- Film/seri kimliği, aynı adlı dizi veya kitapla sınır ve 27 doğal ipucu üretilebilirliği her batch yazılmadan önce kontrol edilmeli. `The Godfather Part II` tekil filmdir; `Kill Bill` kapsamı netleşmezse yerine başka hedef seçilmeli.
- `hard` adaylarının bir bölümü medium’a daha uygun bulunabilir. Kota uğruna seviye zorlanmamalı.
- Bu tarama film bilgisi doğruluğunu veya anlamsal başlık eşdeğerliğini doğrulamaz; bağımsız review gerekir.
