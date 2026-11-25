# Sahtekar — geliştirme sürümü

30 kategori, her kategoride 5 kolay + 5 orta + 5 zor kelime. Toplam **450 kelime ve 3.348 ipucu** vardır: 360 kelimede 6, 69 kelimede 9, 21 kelimede 27 ipucu bulunur. Hedef 9.000 kelime ve 243.000 ipucu henüz tamamlanmadı. İpuçları LLM tarafından oluşturuldu; embedding veya knowledge graph doğrulaması yapılmadı. Zorluk sınıflandırması deneysel ve insan testi gerektirir.

`python3 scripts/build.py` korunmuş metin kaynaklarından JSON ve tek dosyalık çevrimdışı geliştirme sürümünü üretir. `data/curated.txt`, `data/extra.txt`, `data/third.txt` düzenlenebilir kaynaklardır; `src/index.html`, `src/style.css`, `src/game.js` arayüz kaynaklarıdır; `dist/sahtekar.html` oynanabilir çıktıdır. `src/legacy.html` önceki sürümün kopyasıdır. Veri mimarisi ve ileriki batch sözleşmesi için [DATA_ARCHITECTURE.md](docs/DATA_ARCHITECTURE.md) dosyasına bakın.

V3: 21 records with 27 hints, 69 with 9, 360 with 6; 3 impostor mode filters to 90 eligible records. Random mode chooses one common difficulty per round, then samples distinct hints.
