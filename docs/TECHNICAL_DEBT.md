# Teknik borç ve açık kararlar

- Dört TOML custom agent tanımının otomatik keşfi doğrulanmadı. Native subagent araçlarıyla açık rol delegasyonu çalıştı; bu, custom agent keşfiyle aynı değildir.
- Skill dosyalarının okunduğu agent raporlarından görüldü, ancak bağımsız bir skill kullanım runtime izi yok. Önceki smoke testte bu ölçüt `PARTIAL` idi.
- Kelime ve ipucu zorlukları gerçek oyuncu testleriyle henüz kalibre edilmedi. LLM incelemesi oyuncu testi veya ölçülmüş tahmin skoru değildir.
- `Ülkeler` kategorisinde 300 benzersiz ve kaliteli öğe hedefi çözülmemiş ürün kararıdır; kullanıcı onayı olmadan kapsam değiştirilmez.
- Mevcut veri 30 kategoride 450 kelime ve 3.348 ipucu içerir; 9.000 kelime ve 243.000 ipucu production hedeflerini karşılamaz. Yalnızca 21 kelimede 27 ipucu vardır.
- Batch planlama, manifest/checkpoint yönetimi, yapısal doğrulama ve kontrollü merge Python ile uygulanmıştır. Kelime/ipucu içerik üretimi ve gerçekten bağımsız semantik review kararı Codex agent görevleridir; Python reviewer kimliğinin bağımsızlığını kriptografik olarak kanıtlamaz.
- Tam 9.000 kayıtla review→manifest→merge→strict CLI başarı zinciri uçtan uca test edilmedi. Sentetik 9.000/243.000 test saf strict validator'ın sayı ve yapı yolunu doğrular; production onayı değildir.
- Sahiplik devrinde `confirm-owner-stopped` Orchestrator'ın harici doğrulamasına dayanır. Python, eski agent'ın gerçekten durduğunu tek başına ispatlayamaz.
- `scripts/build.py` korunmuş altı ipuçlu legacy kaynakları ve onaylı 9/9/9 kanonik kategori kayıtlarını development çıktısında birleştirir. Mevcut 450 legacy kayıt bağımsız semantik incelemeden geçmediği için production kapısı onları onaylı saymaz.
- JavaScript ve Python için kapsamlı regresyon ve tarayıcı/telefon testleri sonraki aşamalarda tamamlanmalıdır. Bu belgedeki açık işler tamamlanmadan production release ilan edilmez.
