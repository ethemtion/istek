# İstek

[Kip](https://github.com/kip-dili/kip) diliyle yazılan bir web çatısı. Kip, fonksiyonların argümanlarını Türkçenin hâl ekleriyle ayırt eden bir programlama dili. İstek adı hem HTTP isteğinden hem de dilbilgisindeki istek kipinden geliyor.

```
isteği yükle.

(bu isteğin) (karşılama yanıtı), "Merhaba dünya!"nın düz-yanıtıdır.

(bu isteği) (zar-atmak yanıtı),
  sayı için 1'den 6'ya sayı-çekip,
  (["Zar: ", sayının dizge-hali, " geldi"]'nin bütününün) düz-yanıtıdır.

rotalar, ["/"dan karşılamayla eşleme, "/zar"dan zar-atmakla eşleme]'dir.

rotaları sun.
```

**Deneysel.** Yönlendirme ve düz metin yanıtları çalışıyor. HTML, form ve ara katman henüz yok, adlar değişebilir.

## Kendi uygulamanız

Kip'i derlemek için [Rust](https://rustup.rs) 1.92 ya da üstü, yerel sunucu için Python 3 gerekir. Windows'ta komutları Git Bash'te çalıştırın ve `python3` yerine `python` yazın.

1. Kip'i kurun:

   ```bash
   git clone https://github.com/kip-dili/kip
   cd kip
   git checkout 7e61074
   ./install.sh
   cd ..
   ```

2. İstek'i indirin:

   ```bash
   git clone https://github.com/ethemtion/istek
   cd istek
   ```

3. Örnek uygulamayı kopyalayıp çalıştırın:

   ```bash
   cp örnekler/merhaba.kip uygulamam.kip
   python3 araçlar/sunucu.py uygulamam.kip
   ```

4. Tarayıcıda <http://127.0.0.1:8080/zar> adresini açın. `uygulamam.kip` dosyasını değiştirince sunucuyu yeniden başlatmanız gerekmez, sayfayı yenilemeniz yeter.

Uygulamanızda kullanabilecekleriniz:

| Yazım | Ne yapar |
|---|---|
| `"/yol"dan işleyiciyle eşleme` | Bir yolu bir işleyiciye bağlar |
| `"/selam/{isim}"den işleyiciyle eşleme` | `{isim}` yerine gelen her metne uyar |
| `isteğin "isim" parametresi` | `{isim}` yerine gelen metin |
| `"POST /yol"dan işleyiciyle eşleme` | Yalnızca POST kabul eder, öbür yöntemlere 405 döner |
| `rotaları sun` | Gelen isteği, yolu uyan ilk rotaya verir |
| `isteğin yolu`, `isteğin yöntemi`, `isteğin sorgusu` | İsteğin parçaları |
| `"metin"in düz-yanıtı` | 200 ile düz metin döner |
| `["Zar: ", "3"]'ün bütünü` | Metin listesini tek metinde birleştirir |
| `"/adres"e yönlendirme` | 302 ile başka bir adrese gönderir |
| `"201 Created"la başlıklardan "gövde"ye cevap` | Durumu ve başlıkları kendiniz seçersiniz |

x86-64 Linux'ta uygulamayı tek dosyaya derleyebilirsiniz. Çıkan program bir CGI programıdır, `sunucu.py` onu da çalıştırır:

```bash
kip compile -o uygulamam uygulamam.kip
```

## Nasıl çalışıyor

Kip'te ağ soketi yok, bu yüzden İstek CGI kullanıyor. Web sunucusu her istekte programı bir kez çalıştırır. İsteğin yöntemi, yolu ve sorgusu ortam değişkenlerinden okunur, programın standart çıktıya yazdığı metin yanıt olur.

## Sırada ne var

1. Ara katman: kayıt tutma, hata sayfası
2. HTML üretimi, otomatik kaçışlama ve form çözme
3. Örnek uygulama olarak bir ziyaretçi defteri

## Testler

`araçlar/sına.sh` bütün testleri koşar. x86-64 Linux'ta `--derle` eklerseniz aynı testler `kip compile` ile derlenmiş hâlde de koşar.

## In English

İstek is an experimental web framework written in [Kip](https://github.com/kip-dili/kip), a Turkish programming language that uses grammatical case to tell function arguments apart. Routing and plain-text responses work; HTML, forms and middleware do not exist yet. Kip has no network sockets, so an İstek app is a CGI program that a web server runs once per request. To try it, install Kip and run `python3 araçlar/sunucu.py örnekler/merhaba.kip`. The documentation is in Turkish.

## Lisans

[MIT](LICENSE)
