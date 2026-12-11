# Açık veri kalitesi işleri

Bu liste, bağımsız semantik incelemede saptanıp mevcut kontrollü merge zincirinde güvenle düzeltilemeyen kayıtları izler. Listedeki `REVISE` kararı önceki `PASS` geçmişini silmez; production kalite açığını gösterir. Çözüm, tam veri seti QA aşamasında güncel kayıt hash'i, bağımsız review, yapısal doğrulama ve izlenebilir güncelleme kapısıyla yapılmalıdır.

| Kategori | Hedef / konum | Mevcut ipucu | Karar ve gerekçe | Durum |
|---|---|---|---|---|
| Yiyecek ve içecek | Gnocchi, `hard[0]`, `c-2a56ff781af0-hard-b0007` | Rigagnocchi tahtası | REVISE: hedef sözcüğü içinde taşıyan teknik ad, cevabı sızdırır. | Açık; MERGED kayıt değiştirilmedi. |
| Yiyecek ve içecek | Zerde, `hard[0]`, `c-2a56ff781af0-hard-b0008` | Zerdeçal alternatifi | REVISE: hedef sözcüğü doğrudan içerir; ayrıca zerde ve zerdeçal ilişkisini yanıltıcı biçimde “alternatif” olarak sunar. | Açık; MERGED kayıt değiştirilmedi. |

`scripts/batch_manager.py` durum makinesinde `MERGED` son durumdur; `scripts/merge_dataset.py` yalnız onaylı batch'i kanonik veri ve runtime'a ekler. Mevcut pipeline'da review geçmişini ve hash zincirini koruyan bir post-merge düzeltme işlemi bulunmadığından bu iki kayda yerinde müdahale edilmedi. Bu işler production kalite onayı öncesinde çözülmelidir.

## Partial validator uyarıları

`python3 scripts/validate_dataset.py --mode partial --json` çıktısı: **0 hata, 6 uyarı**. Validator, hedefin normalize edilmiş karakter dizisini ipucunda bulunca “olası cevap türevi” uyarısı verir; tek başına semantik hüküm değildir.

| Konum | Hedef | İpucu | Kaynak |
|---|---|---|---|
| `Doğa ve kamp[1].easy[4]` | Kamp | kampçı | Hedef dizisi ipucunda. |
| `Doğa ve kamp[1].easy[8]` | Kamp | kamp alanı | Hedef dizisi ipucunda. |
| `Sanat[224].easy[4]` | İmge | ressamın seçtiği simge | “simge” içinde hedef dizisi. |
| `Yiyecek ve içecek[260].hard[0]` | Gnocchi | Rigagnocchi tahtası | Hedef dizisi ipucunda; yukarıdaki açık kalite işi. |
| `Yiyecek ve içecek[295].hard[0]` | Zerde | Zerdeçal alternatifi | Hedef dizisi ipucunda; yukarıdaki açık kalite işi. |
| `Şehirler[11].easy[2]` | Porto | Porto şarabı | Hedef dizisi ipucunda. |
