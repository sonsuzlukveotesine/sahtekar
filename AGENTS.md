# Repository agent talimatları

- Her göreve başlamadan önce `REQUIREMENTS.md` ve `ROADMAP.md` dosyalarını oku. Ürün ayrıntıları için `REQUIREMENTS.md` esas alınır; kullanıcı onayı olmadan gereksinimleri değiştirme.
- Mevcut çalışan sürümü koru. Gereksiz bağımlılık ekleme; kullanıcı onayı olmadan ücretli API kullanma, commit veya push yapma.
- Veri üretimi ve doğrulamasını oyun runtime kodundan ayır. Nihai runtime çevrimdışı ve bağımsız kalmalıdır.
- Veri üretimini kategori ve batch bazında, kesinti sonrası devam edilebilir tasarla. Veri üretimi, semantik değerlendirme ve yapısal doğrulamayı ayrı sorumluluklar olarak ele al.
- Uygun Agent Skills kullan; desteklendiğinde ve görev izin verdiğinde subagent mimarisinden yararlan. Paralel agent'ların aynı dosyaya eş zamanlı yazmasını engelle.
- Sayısal hedefler için alakasız, yapay veya tekrarlı veri üretme. Doğrulanmamış veriye doğrulanmış deme; yapılmayan testleri başarılı raporlama. İstatistikleri programatik hesapla.
- Harici veri kaynağı kullanıldığında kaynağı ve lisansını kaydet. Tamamlanmayan hedefleri ve açık kararları açıkça raporla.
