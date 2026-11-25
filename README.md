# Sahtekar V2 — ön sürüm

30 kategori, her kategoride 5 kolay + 5 orta + 5 zor kelime. Her kelimede 2 kolay, 2 orta, 2 zor ipucu. Toplam 450 kelime ve 2700 ipucu. Hedef 9000 kelime henüz tamamlanmadı. İpuçları LLM tarafından oluşturuldu; embedding veya knowledge graph doğrulaması yapılmadı. Zorluk sınıflandırması deneysel ve insan testi gerektirir.

`python scripts/build.py` veri yapısını kontrol eder, JSON ve tek dosyalık çevrimdışı oyunu üretir. `data/curated.txt` düzenlenebilir veri kaynağı; `src/index.html` HTML/CSS/JS şablonu; `dist/sahtekar.html` oynanabilir çıktı. `src/legacy.html` önceki sürümün kopyası.

V3: 21 records with 27 hints, 69 with 9, 360 with 6; 3 impostor mode filters to 90 eligible records. Random mode chooses one common difficulty per round, then samples distinct hints.
