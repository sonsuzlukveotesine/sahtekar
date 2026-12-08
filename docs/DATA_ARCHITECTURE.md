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

Korunmuş üç metin kaynağı legacy veriyi oluşturur. Development build, `data/categories/` içindeki onaylı kanonik kayıtları da ekler; aynı kelime iki kaynakta varsa yalnızca eşdeğer içerik kabul edilir, çakışma reddedilir. Development build partial, production build strict doğrulamadan geçer. Strict mod 9.000/243.000 hedeflerini ve her kayıt için review/manifest/batch hash zincirini gerektirir; onaysız legacy kayıtlar production için yeterli değildir. `src/index.html`, `src/style.css`, `src/game.js` ve yalnızca runtime alanları tek HTML'de birleştirilir. Hatalı build çalışan HTML'yi korur. Mevcut ölçüm 1.050 runtime kelime ve 19.548 ipucudur; strict production hedefi henüz karşılanmaz.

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

## Review-v2 ve hedefli yeniden inceleme

Yeni onay/merge kapısı `data/schemas/review-v2.schema.json` ve `scripts/review_contract.py` sözleşmesini kullanır. `checkpoint_sha256` batch dosyasının SHA-256 değeridir; `record_sha256` yalnız runtime kaydının kanonik JSON hash'idir. `hint_positions` her seviyede 0–8 konumlarını tanımlar. Her kayıt `word_decision`, `coverage: all_27_hints_reviewed` ve toplu `decision` taşır. `hint_issues` yalnız REVISE/REJECT konumları ve somut gerekçeleri için kullanılır; PASS kaydında boş olmalıdır. İlk bağımsız inceleme, sorunlu kayıtlar bulunsa bile kısmi v2 `REVISE`/`REJECT` olarak yayımlanır; kayıt bazlı PASS kararları böylece korunur. Nihai onayda batch geneli `semantic_cross_record_check: PASS` ve tüm kayıtlar PASS gerekir. Üretici ve bağımsız inceleyen kimlikleri farklı olmalıdır. Bu alanlar kapsam beyanını deterministik denetler; semantik incelemenin gerçekten yapıldığını matematiksel olarak kanıtlamaz.

`publish_review(root, batch_id, review)` kısmi v2 incelemeyi de saklar; eski review baytlarını `data/review_history/<batch_id>/<sha256>.json` altında değişmez biçimde arşivler. Yeni review `previous_review.path` ve `previous_review.sha256` ile kaynağa bağlanır. Değişmeyen kayıt için `carried_from` ancak eski v2 incelemedeki kayıt bazlı PASS kararı, eski batch semantik kontrolü PASS, tam kapsam, aynı record hash ve yeni batch üzerinde `changed_record_cross_check: PASS` ile kabul edilir; eski batch genelinin REVISE olması tek başına engel değildir. Değişen kayıt için 27 ipucunun tamamı yeniden bağımsız incelenir. Global kelime tekrarları ve kota kontrolleri yeniden çalışır; son onay her zaman güncel batch hash'ine bağlıdır. Kısmi review APPROVED/VALIDATED/MERGED veya merge kapısını geçemez. Eski v1 MERGED kayıtlar okunur ve korunur; v1 kararından PASS devri yapılmaz.

## Kelime indeksi ve context

`scripts/word_index.py --candidate <aday.json>` legacy, kanonik, aktif batch ve aynı görevde verilen diğer aday dosyalarını tarar. Normalize tam tekrarlar üretim öncesi engellenir; noktalama/aksan kaynaklı yakın yazımlar `near_review` ile bağımsız değerlendirmeye sunulur ve otomatik kesin ret olmaz. `batch_manager.py write`, WORDS_GENERATED ve HINTS_GENERATED geçişlerinde global tam tekrar kapısını uygular. Aday dosyaları oyun verisinden ayrıdır. Orchestrator görev ile ilgili kategori, batch kimliği, dosya yolu, hash, sayım ve durum kodlarını iletir; agent yalnız kendi dosyasını ve kompakt kelime indeksini açar. Büyük üretim ve review JSON'ları root context'ine taşınmaz.

## Benchmark prosedürü

Bu aşamada LLM benchmark'ı çalıştırılmaz. Karşılaştırma için aynı 10 kelimelik görev kapsamı ve kalite ölçütüyle eski ve yeni yöntem ayrı koşulda çalıştırılır; gerçek veri üretimi için ayrıca görev onayı gerekir. Her agent çağrısında input, cached input, uncached input, output, reasoning, süre, compaction ve çağrı kimliği kaydedilir. Toplam input = cached + uncached; aynı kümülatif sayaç yalnız son değer veya ardışık farklar ile bir kez sayılır. Agent başlatma sayısı, ilk bağımsız inceleme PASS oranı ve revizyon sayısı kaydedilir. Nihai PASS alan 10 kelime başına tüketim = toplam token / nihai PASS kelime sayısı × 10. Abonelik kotası token sayısından türetilmez. Aynı veri kalitesi ve gerçek bağımsız inceleme korunmadan tasarruf sonucu ilan edilmez.
