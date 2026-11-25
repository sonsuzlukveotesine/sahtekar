# Sahtekar veri ve build mimarisi

`REQUIREMENTS.md` ürün hedeflerinin kaynağıdır. Bu belge çalışan Python pipeline'ının veri akışını ve sınırlarını tanımlar. Python kelime veya ipucu üretmez; bu içerikleri agent görevleri hazırlar.

## Dizinler ve sahiplik

| Yol | Amaç ve yazma sahibi |
|---|---|
| `data/curated.txt`, `data/extra.txt`, `data/third.txt` | Korunan mevcut düzenlenebilir kaynaklar. Mevcut build bunlardan veri üretir; bu aşamada taşınmaz veya değiştirilmez. |
| `data/legacy/` | Kaynak geçişinin okunur arşivi; bugün boştur. |
| `data/categories/` | Onaylı kategori bazlı kanonik geliştirme kayıtları; kontrollü merge yazar. |
| `data/batches/` | Kategori/zorluk/batch bazlı geliştirme kayıtları; her batch'in tek yazma sahibi vardır. |
| `data/reviews/` | Bağımsız Quality Agent kararları; üretim agent'ları yazmaz. |
| `data/manifests/` | Batch durumları ve checkpoint hash'leri; `batch_manager.py` kontrollü geçişlerle günceller. |
| `data/schemas/` | Runtime, geliştirme kaydı ve manifest için sürümlü JSON Schema sözleşmeleri. |
| `data/words.json` | Mevcut kaynaklardan üretilmiş runtime veri seti. Geliştirme metadata'sı içermez. |
| `dist/sahtekar.html` | Tek dosyalık çevrimdışı build çıktısı. |

## Veri modelleri

Runtime kayıt şeması [`runtime-record.schema.json`](../data/schemas/runtime-record.schema.json) içindedir. Mevcut `data/words.json`, kategori adını anahtar ve runtime kayıtlarını dizi olarak tutar. Her kayıtta yalnızca `word`, `category`, `difficulty`, `hints.easy`, `hints.medium`, `hints.hard` bulunur. Geliştirme kaydı [`development-record.schema.json`](../data/schemas/development-record.schema.json) içinde aynı dört oyun alanını `runtime` altında taşır; ayrıca `schema_version`, `record_id`, `batch_id`, kaynak/lisans, üretim bilgisi ve kalite kararı tutar. `WORDS_GENERATED` aşamasında ipucu dizileri boş olabilir; `HINTS_GENERATED` ve sonrasında Python 9/9/9 zorlar. Nihai runtime şeması boş ipucu dizisini kabul etmez. Gerekçeler ve kaynak bilgileri HTML'ye gömülmez.

Şemalar alan biçimini tanımlar. Kategoriler arası benzersizlik, Unicode/Türkçe karşılaştırma, 30 × 300 hedefi, kelime başına 9/9/9 ipucu ve toplam 243.000 ipucu `validate_dataset.py` ile denetlenir. Semantik kalite ayrı Quality Agent değerlendirmesidir; Python anlamsal doğruluğu kanıtlamaz. Şema sürümü `"1"`dir; geriye dönük değişiklikler açık sürüm kararı gerektirir. `quality.record_sha256` onayı runtime kayıt içeriğine bağlar.

## Batch kimliği ve manifest

Kararlı kimlik: `c-<NFC kategori adının SHA-256 ilk 12 hex karakteri>-<easy|medium|hard>-b<dört basamaklı sıra>`. İlk hedef 10 kelime/batch'tir; farklı büyüklükler `target_records` ile temsil edilir. `record_id`, Türkçe harf eşlemesi ve boşluk normalizasyonu uygulanmış kategori ile kelimenin birleşiminin SHA-256 değeridir. `identity()` Unicode NFC uygular ve `I→ı`, `İ→i` eşlemesini küçük harfe çevirmeden önce yapar. Bu eşleme ve kayıt hash'i Python standard library kodunda tanımlıdır.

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

`PENDING → WORDS_GENERATED → HINTS_GENERATED → UNDER_REVIEW → APPROVED → VALIDATED → MERGED` olağan akıştır. İnceleme başarısızsa `UNDER_REVIEW → REVISION_REQUIRED`; düzeltme ilgili üretim aşamasına döner. `REJECT` kayıtlar onaylı havuza girmez. Manifest ve batch dosyası sayısı/hash'i karşılaştırılır; durum geçişleri tanımlı tabloda doğrulanır. `claim` ile `writer` sahibi atanır; içerik yalnızca `write` API'siyle, batch ve manifesti kapsayan OS advisory lock altında yazılır. Kilit dosyası kalıcı olabilir fakat süreç çıkınca OS kilidi serbest kalır. Sahipliği devralmak, eski yazarın durduğunun Orchestrator tarafından teyidini ve checkpoint hash'ini gerektirir. Checkpoint değiştiğinde eski kalite onayı geçersizdir. Merge, kanonik kategori dosyasını atomik değiştirir; manifest güncellenmeden kesinti olursa aynı içerik üzerinden kurtarma yolu vardır. `source_sha256`, `checkpoint_sha256` ve review'deki kayıt hash'leri birbirinin yerine geçmez.

## Build akışı

Korunmuş üç metin kaynağı legacy veriyi oluşturur. Development build, `data/categories/` içindeki onaylı kanonik kayıtları da ekler; aynı kelime iki kaynakta varsa yalnızca eşdeğer içerik kabul edilir, çakışma reddedilir. Development build partial, production build strict doğrulamadan geçer. Strict mod 9.000/243.000 hedeflerini ve her kayıt için review/manifest/batch hash zincirini gerektirir; onaysız legacy kayıtlar production için yeterli değildir. `src/index.html`, `src/style.css`, `src/game.js` ve yalnızca runtime alanları tek HTML'de birleştirilir. Hatalı build çalışan HTML'yi korur. Bugün gerçek veri 450/3.348 olduğundan yalnızca development build mümkündür.

## CLI kullanımı ve çıkış kodları

Komutlar proje kökünden çalıştırılır. Başarılı işlem `0`, doğrulama/çakışma/eksik hedef veya kullanım hatası sıfırdan farklı çıkış kodu verir. `--root` geçici fixture veya ayrı çalışma kökü içindir; örnekler gerçek veriye yalnızca okuma yapar.

| Script | Örnek komut | Parametreler ve etki |
|---|---|---|
| `scripts/plan_batches.py` | `python3 scripts/plan_batches.py --dry-run --json` | `--batch-size` varsayılan 10; `--category` ve `--difficulty` tekrarlanabilir filtreler; `--dry-run` yazmaz, onsuz yalnızca eksik manifestleri oluşturur. `Ülkeler` BLOCKED. |
| `scripts/batch_manager.py` | `python3 scripts/batch_manager.py create --category 'Doğa ve kamp' --difficulty easy --number 1` | `create`, `claim <batch_id> --owner <kimlik>`, `write <batch_id> --owner <kimlik> --input <json> --state WORDS_GENERATED`, `advance <batch_id> <state>`, `release <batch_id> --owner <kimlik>`, `check <batch_id>`; `--root` destekler. `--expected-hash` eski checkpoint'i karşılaştırır. Doğrudan batch dosyasına yazma desteklenen yol değildir. |
| `scripts/validate_dataset.py` | `python3 scripts/validate_dataset.py --mode partial --json` | `--mode partial|strict`, `--input`, `--root`, `--json`, `--report <yol>`; JSON raporu atomik yazar. |
| `scripts/merge_dataset.py` | `python3 scripts/merge_dataset.py <batch_id> --dry-run` | `--root`, `--dry-run`; onaysız veya çakışan kayıtları reddeder. Dry-run kanonik veriye yazmaz. |
| `scripts/dataset_status.py` | `python3 scripts/dataset_status.py --json` | `--root`, `--json`; gerçek dosyalardan özet çıkarır, yazmaz. |
| `scripts/build.py` | `python3 scripts/build.py --mode development` | `--mode development|production`; başarılı build runtime JSON ve tek HTML üretir, production strict kapılıdır. |

Kilit ve review dosyalarının içeriğini elle üretmek yerine Orchestrator, ayrı Word/Hint ve Quality Agent sahipliğini uygular. Review dosyasındaki `reviewer` kimliği ve hash denetlenir; Python bu kimliğin gerçekten bağımsız bir agent'a ait olduğunu kriptografik olarak kanıtlayamaz. Bu yetki ayrımı Orchestrator sorumluluğudur. Testler `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v` komutuyla geçici dizinlerde çalışır. Sentetik 9.000/243.000 strict başarı testi saf doğrulama fonksiyonuna onay hash haritası verir; gerçek CLI'da review→manifest→merge→strict zincirinin tam veri ölçeğinde başarı testi değildir.
