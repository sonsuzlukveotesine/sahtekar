# Sahtekar veri ve build mimarisi

`REQUIREMENTS.md` ürün hedeflerinin kaynağıdır. Bu belge veri dosyalarının görevlerini ve sonraki pipeline aşamasının sözleşmesini tanımlar. Şemaların bulunması, batch pipeline'ının uygulanmış olduğu anlamına gelmez.

## Dizinler ve sahiplik

| Yol | Amaç ve yazma sahibi |
|---|---|
| `data/curated.txt`, `data/extra.txt`, `data/third.txt` | Korunan mevcut düzenlenebilir kaynaklar. Mevcut build bunlardan veri üretir; bu aşamada taşınmaz veya değiştirilmez. |
| `data/legacy/` | İleride kaynak geçişinin okunur arşivi; bugün boştur. |
| `data/categories/` | İleride onaylı kategori bazlı kanonik kayıtlar; yalnızca kontrollü merge yazar. |
| `data/batches/` | Kategori ve batch bazlı geliştirme kayıtları; her batch'in tek yazma sahibi vardır. |
| `data/reviews/` | Bağımsız Quality Agent değerlendirmeleri; üretim agent'ları yazmaz. |
| `data/manifests/` | Batch durumları ve checkpoint hash'leri; Orchestrator'ın kontrollü geçişleriyle güncellenir. |
| `data/schemas/` | Runtime, geliştirme kaydı ve manifest için sürümlü JSON Schema sözleşmeleri. |
| `data/words.json` | Mevcut kaynaklardan üretilmiş runtime veri seti. Geliştirme metadata'sı içermez. |
| `dist/sahtekar.html` | Tek dosyalık çevrimdışı build çıktısı. |

## Veri modelleri

Runtime kayıt şeması [`runtime-record.schema.json`](../data/schemas/runtime-record.schema.json) içindedir. Mevcut `data/words.json`, kategori adını anahtar ve runtime kayıtlarını dizi olarak tutar. Her kayıtta yalnızca `word`, `category`, `difficulty`, `hints.easy`, `hints.medium`, `hints.hard` bulunur. Geliştirme kaydı [`development-record.schema.json`](../data/schemas/development-record.schema.json) içinde runtime kaydını `runtime` altında taşır; ayrıca `schema_version`, `record_id`, `batch_id`, kaynak/lisans, üretim bilgisi ve kalite kararı tutar. Gerekçeler ve kaynak bilgileri HTML'ye gömülmez.

Şemalar alan biçimini tanımlar. Kategoriler arası benzersizlik, Unicode/Türkçe karşılaştırma, 30 × 300 hedefi, kelime başına 9/9/9 ipucu, toplam 243.000 ipucu ve semantik kalite kontrolleri tek kayıt JSON Schema ile sağlanamaz. Bunlar sonraki pipeline aşamasında deterministik validator ve bağımsız incelemeyle uygulanacaktır. Şema sürümü `"1"`dir; geriye dönük değişiklikler açık sürüm kararı gerektirir.

## Batch kimliği ve manifest

Önerilen kararlı kimlik: `c-<NFC kategori adının SHA-256 ilk 12 hex karakteri>-<easy|medium|hard>-b<dört basamaklı sıra>`. Kategori hash'i ve batch sıra numarası aynı girdide aynı kimliği verir. İlk hedef 10 kelime/batch'tir; son batch ve ileride farklı büyüklükler `target_records` ile temsil edilir. `record_id`, normalize edilmiş kategori ile kelimenin birleşiminden türetilen kararlı hash olmalıdır. Unicode karşılaştırmasının Türkçe I/İ/ı/i davranışı validator aşamasında tek bir kural olarak sabitlenmelidir.

[`batch-manifest.schema.json`](../data/schemas/batch-manifest.schema.json) sözleşmesine uygun **örnek** (gerçek dosya veya tamamlanmış batch değil):

```json
{
  "schema_version": "1",
  "batch_id": "c-<12-hex>-easy-b0001",
  "category": "Doğa ve kamp",
  "difficulty": "easy",
  "batch_number": 1,
  "target_records": 10,
  "current_records": 0,
  "status": "PENDING",
  "source_sha256": null,
  "checkpoint_sha256": null
}
```

`<12-hex>` gösterim amaçlı yer tutucudur; gerçek manifestte hesaplanan değer kullanılır.

## Yaşam döngüsü ve devam etme

`PENDING → WORDS_GENERATED → HINTS_GENERATED → UNDER_REVIEW → APPROVED → VALIDATED → MERGED` olağan akıştır. İnceleme başarısızsa `UNDER_REVIEW → REVISION_REQUIRED`; düzeltme ilgili üretim aşamasına döner. `REJECT` kayıtlar onaylı havuza girmez. Her geçişte kayıt sayıları, kaynak hash'i, çıktı/checkpoint hash'i ve şema sürümü doğrulanır. Aynı batch'e eş zamanlı iki yazıcı verilmez. Kesintiden sonra yalnızca hash'leri ve şema sürümü eşleşen tamamlanmış aşamalar yeniden kullanılabilir; kısmi çıktı onay sayılmaz. Çakışmada merge durur ve mevcut onaylı veri korunur. Bu mekanizma **tasarımdır**, henüz uygulama değildir.

## Build akışı

Bu aşamada korunmuş üç metin kaynağı `scripts/build.py` tarafından runtime JSON'a dönüştürülür. `src/index.html`, `src/style.css`, `src/game.js` ve JSON tek `dist/sahtekar.html` içinde birleştirilir. Eksik 450 kelimelik veriyle yalnızca development build mümkündür. Production build tam hedefleri karşılayan strict doğrulama gerektirir. Geliştirme metadata'sı runtime çıktısına girmez. Build başarısızlığında eski dağıtım dosyasının korunması ve geçerli çıktının atomik olarak değiştirilmesi gerekir. Sonraki Data Engineering Pipeline aşaması batch üretimi, manifest işlemleri ve kontrollü merge'i uygulayacaktır.
