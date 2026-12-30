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

**Deneysel.** Yönlendirme, ara katman, HTML şablonları, formlar, form doğrulama, kayıt saklama ve arama, sayfalama, JSON, çerezler ve oturumlar çalışıyor. Dosya yükleme yok, adlar değişebilir.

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
| `"/dosya/{yol...}"dan işleyiciyle eşleme` | `{yol...}` yolun geri kalanının tamamına uyar, boş da olabilir. En sona yazılan `"/{yol...}"` başka rotaya uymayan her adresi yakalar |
| `"POST /yol"dan işleyiciyle eşleme` | Yalnızca POST kabul eder, öbür yöntemlere 405 döner |
| `rotaları sun` | Gelen isteği, yolu uyan ilk rotaya verir |
| `işleyiciyle sun` | Gelen isteği tek bir işleyiciye verir, ara katmanla sarılmış uygulama böyle sunulur |
| `rotaları isteğe dağıtmak` | Yolu uyan rotanın yanıtını döndürür, uyan yoksa 404 ya da 405 |
| `isteğin "isim" parametresi` | `{isim}` yerine gelen metin |
| `isteğin "ad" alanı` | Formdan ya da JSON'dan, orada yoksa adresteki sorgudan (`?ad=Ada`) gelen metin. Hiçbirinde yoksa boş |
| `isteğin "renk" değer-listesi` | Aynı adla gelen değerlerin hepsi: işaretlenen kutular ya da JSON'daki bir liste. Hiçbiri yoksa boş liste |
| `isteğin yolu`, `isteğin yöntemi`, `isteğin sorgusu` | İsteğin parçaları |
| `"metin"in düz-yanıtı` | 200 ile düz metin döner |
| `"/adres"e yönlendirme` | 302 ile başka bir adrese gönderir |
| `yanıtın "404 Not Found"la durumlusu` | Yanıtın durumunu değiştirir |
| `yanıtın "Cache-Control"den "no-store"la başlıklısı` | Yanıta başlık ekler, aynı adda başlık varsa yerine geçer |
| `"201 Created"la başlıklardan "gövde"ye cevap` | Yanıtı baştan kendiniz kurarsınız |
| `["Zar: ", "3"]'ün bütünü` | Metin listesini tek metinde birleştirir |

Öbür özelliklerin yazımı kendi bölümünde: [HTML ve form](#html-ve-form), [form doğrulama](#form-doğrulama), [kayıt saklama](#kayıt-saklama), [sayfalama](#sayfalama), [JSON](#json), [çerez](#çerez), [oturum](#oturum), [başka siteden gelen formlar](#başka-siteden-gelen-formlar), [ara katman](#ara-katman) ve [test yazmak](#test-yazmak).

### HTML ve form

Sayfanın HTML'i ayrı bir dosyada durur. `sayfalar/selam.html`:

```html
<h1>Selam {isim}</h1>
<form method="post">
  <input name="isim" value="{isim}">
  <button>Gönder</button>
</form>
```

İşleyici `{isim}` yerlerini doldurur:

```
isteği yükle.

(bu isteği) (karşılamak yanıtı),
  "sayfalar/selam.html"i ["isim"den (bunun "isim" alanıyla) değer]'le göstermektir.

rotalar, ["/"dan karşılamakla eşleme]'dir.

rotaları sun.
```

| Yazım | Ne yapar |
|---|---|
| `"sayfa.html"i değerlerle göstermek` | Şablon dosyasını doldurup sayfa olarak döner |
| `"parça.html"i değerlerle doldurmak` | Şablon dosyasını doldurur, sonuç başka bir şablona konacak HTML parçasıdır |
| `"ad"dan "Ada"yla değer` | Şablondaki `{ad}` yerine geçecek değer: metin, HTML parçası ya da HTML listesi |
| `"<b>{ad}</b>"nin değerlerle dolgusu` | Metindeki şablonu doldurur, sonuç bir HTML parçasıdır |
| `html'in sayfası` | HTML'i 200 ile sayfa olarak döner |

`değer` ile verilen metin kaçışlanır: ziyaretçi `<script>` yazarsa kod olarak çalışmaz, yazı olarak görünür. Kaçışlama, metnin etiketlerin arasında ya da tırnak içindeki bir özellikte durduğunu varsayar. `<script>` ve `<style>` içine ya da `href` gibi adres bekleyen bir özelliğe ziyaretçiden gelen metni koymayın.

Metnin kaçışlanmadan konması gerekiyorsa `"<b>Yeni</b>"yle ham-html` yazılır. Bunu yalnızca kendi yazdığınız HTML için kullanın.

Her sayfada tekrar eden kısımlar ortak bir iskelette durabilir. `sayfalar/iskelet.html`:

```html
<!doctype html>
<title>{başlık}</title>
<nav><a href="/">Ana sayfa</a></nav>
{içerik}
```

Önce sayfanın kendi parçasını doldurun, sonra onu iskelete koyun:

```
isteği yükle.

(bu isteği) (karşılamak yanıtı),
  parça için "sayfalar/selam.html"i ["isim"den (bunun "isim" alanıyla) değer]'le doldurup,
  "sayfalar/iskelet.html"i ["başlık"tan "Selam"la değer, "içerik"ten parçayla değer]'le
    göstermektir.

rotalar, ["/"dan karşılamakla eşleme]'dir.

rotaları sun.
```

Birden çok işaret kutusuna aynı adı verin, `[]` eklemeniz gerekmez. `isteğin "renk" değer-listesi` işaretlenenlerin hepsini, `isteğin "renk" alanı` yalnızca ilkini verir:

```html
<label><input type="checkbox" name="renk" value="mavi"> Mavi</label>
<label><input type="checkbox" name="renk" value="sarı"> Sarı</label>
```

Değeri verilmeyen `{ad}` sayfada olduğu gibi kalır. 100.000 bayttan büyük formlara 413 döner. Çalışan bir örnek için: `python3 araçlar/sunucu.py örnekler/form.kip`.

Bir şeyi değiştiren formları başka sitelere karşı korumak için uygulamayı [`form-korumak`](#başka-siteden-gelen-formlar) ile sarın.

### CSS, resim ve öbür dosyalar

Uygulamanın yanındaki `statik/` klasöründe duran dosyalar `/statik/` adresinden gelir. `statik/stil.css` için sayfaya şunu yazın:

```html
<link rel="stylesheet" href="/statik/stil.css">
```

Bu dosyaları uygulamanız değil sunucu verir. Klasördeki her dosyayı herkes açabilir, gizli bir şey koymayın. Örneklerin ortak stili [örnekler/statik/stil.css](örnekler/statik/stil.css) dosyasında.

### Form doğrulama

Kurallar bir listedir. `uyarılar` gelen formu kurallarla karşılaştırır, liste boşsa form doğrudur:

```
isteği yükle.

kurallar,
  ["ad"ın zorunluluğu, "ad"ın 2'den 50'ye uzunluk-sınırı, "yaş"ın 18'den 120'ye sayı-sınırı]'dır.

(bu isteğin) (kayıt yanıtı),
  (bunun kurallarla uyarılarına) sorunlar dersek,
  sorunlar boşsa, "Kaydedildi."nin düz-yanıtı;
  değilse, ((sorunların dökümünün) sayfasının) "422 Unprocessable Content"le durumlusudur.

rotalar, ["/"dan kayıtla eşleme]'dir.

rotaları sun.
```

`/?ad=A&yaş=5` adresi iki uyarı gösterir: "Ad 2 ile 50 karakter arasında olmalı." ve "Yaş 18 ile 120 arasında bir sayı olmalı."

| Yazım | Ne yapar |
|---|---|
| `isteğin kurallarla uyarıları` | Kurallara uymayan alanların uyarıları, sorun yoksa boş liste |
| `uyarıların "ad" iletisi`, `uyarıların dökümü` | Bir alanın uyarısı, bütün uyarıların HTML listesi |

| Kural | Alan ne olmalı |
|---|---|
| `"ad"ın zorunluluğu` | Boş olmamalı, yalnızca boşluk da boş sayılır |
| `"ad"ın 2'den 50'ye uzunluk-sınırı` | 2 ile 50 karakter arası |
| `"yaş"ın 18'den 120'ye sayı-sınırı` | 18 ile 120 arasında bir tam sayı |
| `"e-posta"nın posta-adresliği` | E-posta adresi biçiminde |
| `"tema"nın ["koyu", "açık"]'tan seçimi` | Listedekilerden biri |
| `"parola-tekrar"ın "parola"yla aynılığı` | Öbür alanla aynı |
| `"plaka"nın plaka-uyarısıyla özel-kuralı` | Kendi fonksiyonunuz karar verir: metni alır, uyarıyı ya da boş metni döndürür |

- **Boş alan:** Boş bırakılan alanda yalnızca `zorunluluk` ve `aynılık` denetlenir. İsteğe bağlı bir alana `zorunluluk` koymamanız yeter.
- **Birden çok değer:** Aynı adla birkaç değer geldiyse kural hepsine bakar. `"renk"in ["mavi", "sarı"]'dan seçimi`, işaretlenen kutulardan biri bile listede değilse uyarır.
- **Kendi uyarınız:** `("ad"ın zorunluluğunun) "Adını yazmayı unuttun."la özel-iletilisi`.
- **Uyarıyı alanın yanında göstermek** ve yazılanları formda tutmak için [örnekler/defter.kip](örnekler/defter.kip) dosyasına bakın.

### Kayıt saklama

Küçük uygulamalarda veritabanı yerine kullanabileceğiniz bir depo var. Kayıtlar uygulamanın yanındaki `kayıtlar/` klasöründe durur, bu klasörü siz oluşturun.

```
isteği yükle.

(bu kaydın) (satır html'i), "<li>{ad}</li>"nin ["ad"dan (bunun "ad" alanıyla) değer]'le dolgusudur.

(bu isteği) (açmak yanıtı),
  bulunanlar için "kişiler"i getirip,
  ("<ul>{satırlar}</ul>"un ["satırlar"dan (bulunanların satırla eşlemiyle) değer]'le dolgusunun)
    sayfasıdır.

(bu isteği) (kaydetmek yanıtı),
  yeni için (bunun ["ad", "telefon"]'dan seçkisini) "kişiler"e ekleyip,
  "/"ye yönlendirmedir.

rotalar, ["GET /"dan açmakla eşleme, "POST /"dan kaydetmekle eşleme]'dir.

rotaları sun.
```

Bu işlemler dosya okuyup yazdığı için `için … -ip` biçiminde yazılır:

| Yazım | Ne yapar |
|---|---|
| `yeni için bilgileri "mesajlar"a ekleyip` | Yeni kayıt ekler, numarasını verir. Kaydedilemezse `yokluk` |
| `bulunan için "mesajlar"dan 5'i bulup` | 5 numaralı kayıt, yoksa `yokluk`. Sayı yerine yoldan gelen metin de olur: `(bunun "no" parametresini)` |
| `bulunanlar için "mesajlar"ı getirip` | Bütün kayıtlar, en yenisi başta |
| `bulunanlar için "mesajlar"dan dilimi getirip` | Yalnızca o [sayfaya](#sayfalama) düşen kayıtlar |
| `bulunanlar için "mesajlar"dan "mesaj"da "güzel kitap"ı arayıp` | `mesaj` bilgisinde bu sözcüklerin hepsi geçen kayıtlar |
| `adet için "mesajlar"ı sayıp` | Kayıt sayısı |
| `oldu için "mesajlar"dan 5'i bilgilerle değiştirip` | Verilen bilgileri değiştirir, öbürleri kalır. Kayıt yoksa `yanlış` |
| `oldu için "mesajlar"dan 5'i silip` | Kaydı siler. Kayıt yoksa `yanlış` |
| `isteğin ["ad", "mesaj"]'dan seçkisi` | Formdan alınacak bilgiler. Adı yazılmayan alanlar kayda girmez |
| `["bitti"den "evet"le kayıt-alan]` | Bilgileri kendiniz verirsiniz |
| `kaydın "ad" alanı`, `kaydın numarası` | Kayıttaki bilgi, kaydın numarası |
| `kaydın json-hali`, `kayıtların json-listesi` | [JSON](#json) karşılığı |

- **Klasör:** Başka bir klasör için `KAYIT_KLASORU` ortam değişkenine tam yolu yazın. Derlenmiş programda bu gereklidir, yoksa program derlendiği klasöre yazmaya çalışır.
- **Dosyalar:** Her kayıt ayrı bir dosyadır: `mesajlar-1.txt`, `mesajlar-2.txt`. Bir kaydı elle silmek için dosyayı kaldırmayın, içini boşaltın. Kayıtlar sırayla numaralandığı için eksik dosya sayımı bozar.
- **Aynı anda yazanlar:** Kip'te dosyayı kilitlemenin yolu yok. İki kişi tam aynı anda kayıt eklerse biri çok seyrek de olsa kaybolabilir: aralıksız 8 eşzamanlı istekle yapılan iki denemede 1000 kaydın 3'ü kayboldu. [Web sunucusunda](#web-sunucusunda-çalıştırmak) kullanılan `flock` ile hiçbiri kaybolmadı.
- **Uzun listeler:** Binlerce kaydı bir kerede getirmeyin, `dilim` kullanın. Kip'in `eşlem` gibi liste fonksiyonları Windows'ta 1000, Linux'ta 5000 öğe civarında çöküyor. Sayfa sayfa getirince kayıt sayısı süreyi değiştirmiyor.

Aramada büyük küçük harfe bakılmaz ve sözcüğün başı yeter: "kitap" yazınca "Kitaplar" ve "kitabı" da bulunur, "al" yazınca "masal" bulunmaz. En çok 10 sözcüğe bakılır, boş arama bütün kayıtları getirir. Arama her seferinde bütün kayıtları okur, 1000 kayıtta 0,8 saniye sürdü. Aranan bir şey yokken yalnızca gösterilecek sayfayı okumak için [örnekler/blog.kip](örnekler/blog.kip) dosyasındaki `ana-sayfayı-açmak`a bakın.

Ekleme, arama, bitirme ve silme yapan bir örnek: `python3 araçlar/sunucu.py örnekler/görevler.kip`.

### Sayfalama

Uzun bir listeyi sayfalara bölmek için `dilim` kullanılır. Hangi sayfanın gösterileceğini adresteki `?sayfa=2` belirler:

```
isteği yükle.

şehirler, ["Adana", "Ankara", "Bursa", "İzmir", "Van"]'dır.

(bu dizgenin) (satır html'i), "<li>{şehir}</li>"in ["şehir"den bunla değer]'le dolgusudur.

(bu isteğin) (liste yanıtı),
  (bunun şehirlerden 2'yle dilimine) parça dersek,
  ("<ul>{satırlar}</ul>{bağlantılar}"ın ["satırlar"dan ((şehirlerin parçayla kesitinin) satırla
    eşlemiyle) değer, "bağlantılar"dan (parçanın bağlantılarıyla) değer]'le dolgusunun) sayfasıdır.

["/"dan listeyle eşleme]'yi sun.
```

| Yazım | Ne yapar |
|---|---|
| `isteğin listeden 20'yle dilimi` | Listenin gösterilecek sayfası, sayfada 20 öğe |
| `isteğin 57'den 20'yle dilimi` | Liste elinizde değilse yalnızca kaç öğe olduğunu verirsiniz |
| `listenin dilimle kesiti`, `dilimin bağlantıları` | Listenin o sayfaya düşen parçası, önceki ve sonraki sayfanın bağlantıları |

Numara yoksa ilk sayfa, fazla büyükse son sayfa gelir. Bağlantılar adresteki öbür alanları korur, `?ara=çay` kaybolmaz.

[Depodaki](#kayıt-saklama) kayıtlar için `"mesajlar"dan dilimi getirmek` yalnızca o sayfanın kayıtlarını okur, [örnekler/defter.kip](örnekler/defter.kip) böyle çalışır. Başka bir kaynaktan okuyorsanız `dilimin baş-sırası` ve `dilimin son-sırası` hangi öğelerin gerektiğini söyler.

### JSON

Sayfadaki JavaScript'e ya da başka bir programa veri döndürmek için:

```
isteği yükle.

(bu isteğin) (kişi yanıtı),
  (["ad"dan "Ada"yla json-alan, "yaş"tan 36'yla json-alan]'ın json-yanıtı).

rotalar, ["/kişi"den kişiyle eşleme]'dir.

rotaları sun.
```

`/kişi` adresi `{"ad":"Ada","yaş":36}` döndürür.

| Yazım | Ne yapar |
|---|---|
| `"ad"dan "Ada"yla json-alan` | Nesnenin bir alanı: metin, tam sayı, doğruluk ya da hazır JSON alır |
| `alanların json-yanıtı` | Alanları 200 ile JSON nesnesi olarak döner |
| `"Ada"nın json-hali` | Metnin, sayının ya da doğruluğun JSON karşılığı |
| `alanların json-nesnesi`, `uyarıların json-nesnesi` | Alanlardan ya da form uyarılarından bir JSON nesnesi |
| `verilerin json-listesi` | JSON değerlerinden bir liste |
| `verinin json-yanıtı` | Hazır JSON'u 200 ile döner |

- **İç içe nesne:** `"adres"ten (["il"den "İzmir"le json-alan]'ın json-nesnesiyle) json-alan`.
- **Liste:** Her öğeyi JSON'a çeviren bir fonksiyon yazıp `eşlem` ile listeye uygulayın: `((kişilerin kişi-bilgisiyle eşleminin) json-listesi)`.
- **Olmayabilen değer:** `json-verinin olasılığı` da çevrilir, `yokluk` ise `null` olur.

Sayfa yenilenmeden toplama yapan bir örnek: `python3 araçlar/sunucu.py örnekler/hesap.kip`.

**JSON gönderen istekler** form gibi okunur, ayrı bir yazım gerekmez:

```js
fetch("/kayıt", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ ad: "Ada", adres: { il: "İzmir" }, etiketler: ["yeni", "acil"] })
})
```

| Yazım | Gelen |
|---|---|
| `isteğin "ad" alanı` | `Ada` |
| `isteğin "adres.il" alanı` | `İzmir` |
| `isteğin "etiketler" değer-listesi` | `["yeni", "acil"]` |
| `isteğin "etiketler.1" alanı` | `acil` |

Sayı, `true` ve `false` yazıldığı gibi metin olarak, `null` boş gelir. [Form doğrulama](#form-doğrulama) ve [kayıt saklama](#kayıt-saklama) da aynı çalışır: `örnekler/görevler.kip` formdan geleni de JSON'la geleni de aynı kodla ekler. Bozuk JSON'a 400, 100.000 bayttan büyüğüne 413 döner.

### Çerez

Çerez, döndürdüğünüz yanıta eklenir ve sonraki isteklerde geri gelir:

```
isteği yükle.

(bu isteğin) (karşılama yanıtı), (["Tema: ", bunun "tema" çerezi]'nin bütününün) düz-yanıtıdır.

(bu isteğin) (seçim yanıtı),
  ("/"ye yönlendirmenin) "tema"dan (bunun "tema" alanıyla) 2592000'e çerezlisidir.

rotalar, ["/"dan karşılamayla eşleme, "/seç"ten seçimle eşleme]'dir.

rotaları sun.
```

`/seç?tema=koyu` adresini açınca ana sayfa artık "Tema: koyu" der. Çalışan bir örnek: `python3 araçlar/sunucu.py örnekler/tema.kip`.

| Yazım | Ne yapar |
|---|---|
| `isteğin "tema" çerezi` | Tarayıcının gönderdiği çerez, yoksa boş |
| `yanıtın "tema"dan "koyu"yla 2592000'e çerezlisi` | Yanıta 2592000 saniye (30 gün) saklanan bir çerez ekler |
| `yanıtın "tema"dan "koyu"yla çerezlisi` | Yanıta, tarayıcı kapanınca silinen bir çerez ekler |
| `yanıtın "tema"dan çerez-silinmişi` | Tarayıcıdaki çerezi siler |

- **Güvenmeyin:** Ziyaretçi çerezi görebilir ve değiştirebilir. "Yönetici mi" gibi bir bilgiyi çereze değil [oturuma](#oturum) koyun.
- **Kendiliğinden gelen ayarlar:** `Path=/`, `HttpOnly` (sayfadaki JavaScript okuyamaz) ve `SameSite=Lax`. Web sunucusu `HTTPS=on` bildirirse `Secure` de eklenir. HTTPS'i öndeki başka bir sunucu karşılıyorsa bu bildirim gelmeyebilir.
- **Başka ayar gerekiyorsa** `Set-Cookie` başlığını `başlıklı` ile kendiniz yazın.
- **Sınır:** Tarayıcılar 4 KB'tan büyük çerezi saklamaz.

### Oturum

Oturumda bilgi sunucuda durur, tarayıcıya yalnızca tahmin edilemeyen bir numara gider. Yazımı çerezle aynıdır: işleyici oturumu istekten okur, değişikliği yanıta ekler.

```
isteği yükle.

(bu isteğin) (karşılama yanıtı),
  (["Merhaba ", bunun "kullanıcı" oturumu]'nun bütününün) düz-yanıtıdır.

(bu isteğin) (giriş yanıtı),
  ("/"ye yönlendirmenin) "kullanıcı"dan (bunun "ad" alanıyla) oturum-açılmışıdır.

(bu isteğin) (çıkış yanıtı), ("/"ye yönlendirmenin) oturum-silinmişidir.

rotalar,
  ["/"dan karşılamayla eşleme, "POST /giriş"ten girişle eşleme, "POST /çıkış"tan çıkışla
    eşleme]'dir.

rotaları sun.
```

| Yazım | Ne yapar |
|---|---|
| `isteğin "kullanıcı" oturumu` | Ziyaretçinin oturumunda saklanan bilgi, yoksa boş |
| `yanıtın "sepet"ten "3"le oturumlusu` | Oturuma bir bilgi yazar, boş metin yazmak bilgiyi siler |
| `yanıtın "kullanıcı"dan "Ada"yla oturum-açılmışı` | Giriş yapınca kullanılır: bilgiyi yazar, oturumun numarasını değiştirir |
| `yanıtın oturum-silinmişi` | Çıkış yapınca kullanılır: oturumu siler |
| `yanıtın "durum"dan "Kaydedildi."yle haberlisi` | Yönlendirilen sayfada bir kez görünecek bir haber bırakır |
| `isteğin "durum" haberi` | O haber. Okunduğu istekten sonra silinir, yoksa boş |

Her oturum bir dosyadır. Dosyalar uygulamanın yanındaki `oturumlar/` klasöründe durur, bu klasörü siz oluşturun. Klasör yoksa oturuma yazan sayfa 500 döner. Başka bir klasör için `OTURUM_KLASORU` ortam değişkenine tam yolu yazın, derlenmiş programda bu gereklidir.

Parola soran çalışan bir örnek: `PAROLA=deneme python3 araçlar/sunucu.py örnekler/giriş.kip`.

- **Klasörü koruyun:** Dosya adları oturum numaralarıdır, numarayı bilen o kişinin yerine geçer. Klasörü web sunucusunun kullanıcısından başkası okuyamasın (`chmod 700`) ve web sunucusu onu sayfa olarak açmasın.
- **Süre:** Oturum, tarayıcı kapanınca unutulur. Kip'te saat olmadığı için sunucu eski oturumları kendisi silemez. Bunu günlük bir komuta bırakın: `find oturumlar -name '*.txt' -mtime +7 -delete`.
- **Parola:** Örnekte tek bir parola var. Kip'te parola özetleme (bcrypt gibi) olmadığı için kullanıcı parolalarını dosyada saklamayın.

### Başka siteden gelen formlar

Kötü niyetli bir site, sizin sitenize giriş yapmış birinin tarayıcısına form göndertebilir (CSRF). Oturum çerezi `SameSite=Lax` olduğu için başka siteden gelen formda gitmez. `form-korumak` buna ikinci bir kapı ekler: form başka bir adresten geliyorsa işleyiciniz hiç çalışmaz, 403 döner.

```
(uygulamakla form-korumakla) sun.
```

Forma gizli bir alan eklemeniz gerekmez, tarayıcının gönderdiği `Sec-Fetch-Site` ve `Origin` başlıklarına bakılır. GET istekleri denetlenmez, o yüzden bir şeyi değiştiren rotaların başına `POST` yazın. Banka gibi başka bir sitenin form gönderdiği bir rotanız varsa bütün uygulamayı değil, öbür rotaları tek tek sarın.

### Örnek uygulamalar

[örnekler/defter.kip](örnekler/defter.kip) 50 satırlık bir ziyaretçi defteri: rotalar, ara katman, form doğrulama, şablon, depo ve sayfalama. Yayına almadan önce bilin, istenmeyen mesaj koruması yok.

[örnekler/blog.kip](örnekler/blog.kip) yönetim paneli olan bir blog: giriş, tek katmanla korunan yönetim sayfaları, yazı ekleme, düzenleme ve silme, arama, ortak iskelet, kendi 404 sayfası. Yönetim parolası `PAROLA` ortam değişkeninden okunur. Parola denemelerini sınırlamıyor, yayına alırken tahmin edilemeyecek uzun bir parola seçin.

```bash
python3 araçlar/sunucu.py örnekler/defter.kip
PAROLA=deneme python3 araçlar/sunucu.py örnekler/blog.kip
```

### Ara katman

Ara katman, işleyiciyi içine alan bir fonksiyondur. İşleyiciden önce ve sonra çalışabilir, isterse işleyiciyi hiç çağırmaz:

```
isteği yükle.

(bu isteğin) (karşılama yanıtı), "Merhaba"nın düz-yanıtıdır.

(bu isteğin) (panel yanıtı), "Panel"in düz-yanıtıdır.

(bu isteği) (isteği (işlemek yanıtıyla)) (giriş-istemek yanıtı),
  ((bunun sorgusuyla) "anahtar=123"ün eşitliği) doğruysa, bunu işlemek;
  değilse, "/"ye yönlendirmedir.

rotalar, ["/"dan karşılamayla eşleme, "/panel"den (panelle giriş-istemekle) eşleme]'dir.

rotaları sun.
```

Bütün uygulama da sarılabilir. Katman o zaman hiçbir rotaya uymayan istekleri de görür. [örnekler/merhaba.kip](örnekler/merhaba.kip) kendi 404 sayfasını böyle gösterir:

```
(bu isteği) (uygulamak yanıtı), rotaları buna dağıtmaktır.

(uygulamakla hata-göstermekle) sun.
```

Bir grup sayfa da tek katmanla sarılabilir. Grubun rotaları ikinci bir listede durur, `{yol...}` o adresle başlayan bütün istekleri oraya gönderir:

```
isteği yükle.

(bu isteğin) (karşılama yanıtı), "Merhaba"nın düz-yanıtıdır.

(bu isteğin) (panel yanıtı), "Panel"in düz-yanıtıdır.

(bu isteğin) (üye-listesi yanıtı), "Üyeler"in düz-yanıtıdır.

(bu isteği) (isteği (işlemek yanıtıyla)) (giriş-istemek yanıtı),
  ((bunun sorgusuyla) "anahtar=123"ün eşitliği) doğruysa, bunu işlemek;
  değilse, "/"ye yönlendirmedir.

yönetim, ["/yönetim"den panelle eşleme, "/yönetim/üyeler"den üye-listesiyle eşleme]'dir.

(bu isteği) (yönetmek yanıtı), yönetimi buna dağıtmaktır.

rotalar,
  ["/"dan karşılamayla eşleme, "/yönetim/{yol...}"dan (yönetmekle giriş-istemekle) eşleme]'dir.

rotaları sun.
```

Gruba sonradan eklediğiniz sayfa kendiliğinden korunur, ayrıca sarmanız gerekmez.

İki katman `((uygulamakla içtekiyle) dıştakiyle) sun` biçiminde iç içe geçer, dıştaki önce çalışır.

### Test yazmak

Sunucu açmadan, isteği kendiniz kurup yanıta bakabilirsiniz. Uygulamayı ve onu başlatan `sun` satırını iki dosyaya ayırın, yoksa test dosyası da bir sayfa yazdırır. `uygulama.kip`:

```
isteği yükle.

(bu isteğin) (karşılama yanıtı), "Merhaba"nın düz-yanıtıdır.

(bu isteğin) (panel yanıtı), "/giriş"e yönlendirmedir.

rotalar, ["/"dan karşılamayla eşleme, "/panel"den panelle eşleme]'dir.
```

Sunucuya vereceğiniz `başlangıç.kip`:

```
uygulamayı yükle.

rotaları sun.
```

`deneme.kip`:

```
uygulamayı yükle.

(bu dizgeyi) (açmak yanıtı), rotaları ("GET"le buna ""den boşla gelişe) dağıtmaktır.

sonuç için "/"yi açıp,
  "Ana sayfa açılıyor"u ((sonucun durum-koduyla) 200'ün eşitliğinden) sınayıp,
  "Karşılama görünüyor"u ((sonucun gövde-metninde) "Merhaba"nın bulunuşundan) sınamaktır.

sonuç için "/panel"i açıp,
  "Panel giriş istiyor"u ((sonucun "Location" başlık-değeriyle) "/giriş"in eşitliğinden) sınamaktır.
```

`kip -I . --exec deneme.kip` her beklenti için `geçti` ya da `DÜŞTÜ` yazar. `deneme.kip` uygulamanın yanında dursun, şablonlar çalıştırılan dosyanın klasöründen aranır.

| Yazım | Ne yapar |
|---|---|
| `yanıtın durum-kodu`, `yanıtın gövde-metni` | Yanıtın durumu (`200`), gövdesi |
| `yanıtın "Location" başlık-değeri` | Yanıtın bir başlığı, yoksa boş |
| `metinde "Merhaba"nın bulunuşu` | Metinde bu parça geçiyorsa `doğru` |
| `"beklenti"yi doğruluktan sınamak` | Sonucu beklentinin adıyla yazar |
| `"ad=Ada"yı "POST"la "/kayıt"a ""den boşla getiriş` | Form taşıyan bir istek |

Kip'te programı hata koduyla bitirmek yok. CI'da düşen beklentiyi yakalamak için: `kip -I . --exec deneme.kip > sonuç.txt && ! grep DÜŞTÜ sonuç.txt`.

### Ad seçerken

Kip bazı adları şimdilik karıştırıyor:

- **Ara katman ve işleyici:** `kontrol-etmek`, `kayıt-tutmak` gibi adlar kullanın. `denetlemek`, `hazırlamak`, `bitirmek` gibi türemiş fiilleri Kip fonksiyon olarak verirken tanımıyor.
- **Aynı kök:** Argümanları aynı olan `tuz`, `tuzlu` ve `tuzsuz` fonksiyonlarını tanımlarsanız Kip hangisini yazarsanız yazın en son tanımlananı çalıştırır, uyarı da vermez.
- **Aynı ad, iki liste tipi:** Bir adı hem `html listesi` hem `dizge listesi` için tanımlamayın. Liste boşken Kip tipine bakmaz, en son tanımlananı çalıştırır.
- **Bazı çoğul adlar:** Kendi listenize ya da fonksiyonunuza `yazılar`, `sayılar`, `kapılar` ya da `gelenler` adını verirseniz Kip onu bulamaz, `yazıların tanınmıyor` der. `yazı-listesi` gibi bir ad verin. `sayfalar`, `kayıtlar`, `ürünler` gibi çoğulların çoğu sorunsuz.
- **Standart fonksiyonların çoğulu:** Kendi listenize `öğeler`, `kelimeler`, `uzunluklar`, `toplamlar`, `birleşimler` ya da `yöntemler` adını verirseniz çatının kullandığı `öğe`, `kelimeler` gibi fonksiyonlar bozulur. `kip check` bunu göstermez, sayfa "Burada bir işlev bekleniyordu" hatası verir.

### Web sunucusunda çalıştırmak

`sunucu.py` yalnızca geliştirme içindir. Gerçek bir web sunucusu için uygulamayı x86-64 Linux'ta tek dosyaya derleyin:

```bash
kip compile -o uygulamam uygulamam.kip
```

Çıkan dosya bir CGI programıdır, onu bir web sunucusu çalıştırır. Şablonlar ve statik dosyalar programın içine girmez, `sayfalar/` ve `statik/` klasörlerini yanına koyun.

Örneğin ziyaretçi defterini [lighttpd](https://www.lighttpd.net) ile yayınlamak için `/srv/defter` klasörüne derlenmiş `defter` programını, `örnekler/sayfalar/` ve `örnekler/statik/` klasörlerini, boş bir `kayıtlar/` klasörünü ve çalıştırılabilir bir `defter.cgi` dosyası koyun:

```sh
#!/bin/sh
export KAYIT_KLASORU=/srv/defter/kayıtlar
exec flock /srv/defter/kayıtlar/kilit ./defter
```

Web sunucusunun kullanıcısı `kayıtlar/` klasörüne yazabilmeli. `flock` istekleri sıraya sokar, dosyaya yazmayan uygulamalarda gerekmez. `/statik/` dışındaki bütün adresleri programa gönderen lighttpd ayarı:

```lighttpd
server.document-root = "/srv/defter"
server.modules += ( "mod_rewrite", "mod_cgi" )
url.rewrite-once = ( "^/statik/.*" => "$0", "^/(.*)$" => "/defter.cgi/$1" )
cgi.assign = ( ".cgi" => "" )
mimetype.assign = ( ".css" => "text/css", ".js" => "text/javascript", ".png" => "image/png", ".jpg" => "image/jpeg", ".svg" => "image/svg+xml" )
```

## Nasıl çalışıyor

Kip'te ağ soketi yok, bu yüzden İstek CGI kullanıyor. Web sunucusu her istekte programı bir kez çalıştırır. İsteğin yöntemi, yolu ve sorgusu ortam değişkenlerinden, form standart girdiden okunur. Programın standart çıktıya yazdığı metin yanıt olur.

## Sırada ne var

- Kayıt tutma: Kip'te standart hataya yazma olmadığı için bekliyor
- Dosya yükleme: Kip standart girdiden yalnızca metin okuyabildiği için bekliyor

## Testler

`araçlar/sına.sh` bütün testleri koşar. x86-64 Linux'ta `--derle` eklerseniz aynı testler `kip compile` ile derlenmiş hâlde de koşar.

## In English

İstek is an experimental web framework written in [Kip](https://github.com/kip-dili/kip), a Turkish programming language that uses grammatical case to tell function arguments apart. Routing, middleware, HTML templates with automatic escaping, forms, validation, a small file-based record store, pagination, JSON requests and responses, cookies, sessions and CSRF protection work; file uploads do not exist yet. Kip has no network sockets, so an İstek app is a CGI program that a web server runs once per request. To try it, install Kip and run `python3 araçlar/sunucu.py örnekler/merhaba.kip`, `örnekler/defter.kip` for a guestbook, or `örnekler/blog.kip` for a small blog with an admin panel. The documentation is in Turkish.

## Lisans

[MIT](LICENSE)
