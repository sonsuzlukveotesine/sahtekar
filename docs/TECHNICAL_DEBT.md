# Teknik borç ve açık kararlar

- Dört TOML custom agent tanımının otomatik keşfi doğrulanmadı. Native subagent araçlarıyla açık rol delegasyonu çalıştı; bu, custom agent keşfiyle aynı değildir.
- Skill dosyalarının okunduğu agent raporlarından görüldü, ancak bağımsız bir skill kullanım runtime izi yok. Önceki smoke testte bu ölçüt `PARTIAL` idi.
- Kelime ve ipucu zorlukları gerçek oyuncu testleriyle henüz kalibre edilmedi. LLM incelemesi oyuncu testi veya ölçülmüş tahmin skoru değildir.
- `Ülkeler` kategorisinde 300 benzersiz ve kaliteli öğe hedefi çözülmemiş ürün kararıdır; kullanıcı onayı olmadan kapsam değiştirilmez.
- Mevcut veri 30 kategoride 450 kelime ve 3.348 ipucu içerir; 9.000 kelime ve 243.000 ipucu production hedeflerini karşılamaz. Yalnızca 21 kelimede 27 ipucu vardır.
- Batch üretimi, manifest/checkpoint yönetimi, bağımsız semantik review kaydı ve kontrollü merge henüz uygulanmamıştır. `data/schemas/` sözleşmeleri bu özelliklerin çalıştığını kanıtlamaz.
- Mevcut `scripts/build.py`, korunmuş altı ipuçlu metin kaynakları ve ek dosya biçimiyle çalışır. İlerideki 9/9/9 kanonik kategori kayıtlarını okuyacak entegrasyon Data Engineering Pipeline aşamasında yapılmalıdır; mevcut production kapısına bu entegrasyon olmadan erişilemez.
- JavaScript ve Python için kapsamlı regresyon ve tarayıcı/telefon testleri sonraki aşamalarda tamamlanmalıdır. Bu belgedeki açık işler tamamlanmadan production release ilan edilmez.
