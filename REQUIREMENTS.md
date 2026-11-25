# Sahtekar — ürün ve veri gereksinimleri

## Ürün ve çalışma ortamı

Sahtekar, Türkçe bir sosyal çıkarım ve parti oyunudur. Arayüz mobil öncelikli ve dikey ekran için tasarlanır; mevcut açılış mesajı ile görsel kimlik korunur. Nihai ürün tek bir HTML dosyasıdır ve tamamen çevrimdışı çalışır. Runtime aşamasında LLM, AI modeli, API, sunucu veya harici bağımlılık bulunmaz. AI yalnızca geliştirme ve veri hazırlama aşamasında kullanılabilir.

## Oyun kuralları

- Başlangıçta 3–10 oyuncunun isimleri girilir. 1–3 sahtekar seçilir ve her zaman en az bir dürüst oyuncu kalır.
- Bir veya birden çok kategori seçilebilir. Kelime zorluğu ile ipucu zorluğu bağımsızdır; ikisi de `easy`, `medium`, `hard`, `random` seçeneklerine sahiptir.
- Oyun kelimesi seçilen kategori ve kelime zorluğu havuzundan, sahtekarlar oyuncular arasından rastgele seçilir. Dürüst oyuncular aynı kelimeyi görür; sahtekarlar gerçek kelimeyi görmez.
- Her sahtekar farklı bir ipucu alır. İpuçları **Random Sampling Without Replacement** ile dağıtılır. Rastgele ipucu modunda tur için tek bir ortak ipucu zorluğu seçilir.
- Oyuncular gizli bilgilerini sırayla görür; kelime kapatılmadan sonraki oyuncuya geçilemez. Tartışma süresini oyuncular belirler.
- Oylamada sahtekar sayısı kadar oyuncu seçilir. Sonuç ekranında asıl kelime, gerçek sahtekarlar ve her sahtekarın kendi ipucu ayrı ayrı gösterilir. Aynı ayarlarla yeni tur başlatılabilir.

## Kategoriler

1. Doğa ve kamp
2. Spor
3. Coğrafya
4. Sanat
5. Ünlüler
6. Yiyecek ve içecek
7. Sinema
8. Diziler
9. Müzik
10. Hayvanlar
11. Teknoloji
12. Meslekler
13. Tarih
14. Mitoloji
15. Bilim
16. Uzay ve astronomi
17. Video oyunları
18. Markalar
19. Araçlar ve ulaşım
20. Ev eşyaları
21. Giyim ve aksesuar
22. Çizgi film ve animasyon
23. Kurgusal karakterler
24. Edebiyat
25. Ülkeler
26. Şehirler
27. Günlük yaşam
28. Duygular ve kavramlar
29. Hobiler ve aktiviteler
30. Mekanlar

## Veri seti hedefi

Tam olarak 30 kategorinin her birinde, 100 `easy`, 100 `medium`, 100 `hard` olmak üzere 300 benzersiz oyun kelimesi bulunur: toplam **9.000** kelime. Kategoriler arasında oyun kelimesi tekrarı bulunmaz. Her kelimenin 9 `easy`, 9 `medium`, 9 `hard` olmak üzere **27 benzersiz ipucu** vardır: toplam **243.000 ipucu kaydı**.

## Kelime kalite standartları

- `easy`: Günlük hayatta yaygın ve kolay tanınan kavramlar.
- `medium`: Bilinen, fakat üzerine konuşmak biraz düşünme gerektiren kavramlar.
- `hard`: Genel kültür kapsamında bilinen ve daha fazla yaratıcılık gerektiren kavramlar; aşırı nadir, anlaşılmaz veya uzmanlık gerektiren terimler değil.
- Nesne, olay, kişi, mekân, eylem ve soyut kavramlar arasında çeşitlilik ve Türkçe konuşan oyuncular için kültürel aşinalık gözetilir. Sayısal hedefler yapay tekrarlarla doldurulmaz.

## İpucu kalite standartları

- `easy`: Güçlü ve doğrudan çağrışım. `medium`: Anlamlı fakat dolaylı çağrışım. `hard`: Uzak fakat açıklanabilir çağrışım.
- İpuçları alakasız olmaz; gerçek kelimenin kendisini veya cevabı açığa çıkaran türevlerini içermez. Bir kelimenin 27 ipucu farklıdır; eş anlamlı varyasyonlar sayıyı yapay biçimde doldurmaz.
- Fiziksel, çevresel, işlevsel, kültürel, deneyimsel ve dolaylı ilişkiler çeşitlendirilir. **Semantic relevance**, **guessability** ve **ambiguity** ayrı kalite ölçütleri olarak değerlendirilir.

## Açık ürün kararı

`Ülkeler` gibi doğal üye sayısı 300'e ulaşmayabilecek kategorilerde 300 benzersiz ve kaliteli kelime hedefinin nasıl karşılanacağı henüz kararlaştırılmadı. Kategori kapsamı veya sayısal hedef, kullanıcı onayı olmadan değiştirilmez; yapay ya da ilgisiz öğelerle doldurulmaz.
