"""araçlar/sunucu.py testleri. Kip gerekmez, uygulamanın yerine küçük Python programları geçer."""

import importlib.util
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

sys.dont_write_bytecode = True
KOK = Path(__file__).resolve().parent.parent
tanim = importlib.util.spec_from_file_location("sunucu", KOK / "araçlar" / "sunucu.py")
sunucu = importlib.util.module_from_spec(tanim)
tanim.loader.exec_module(sunucu)


class SunucuTesti(unittest.TestCase):
    def setUp(self):
        gecici = tempfile.TemporaryDirectory()
        self.addCleanup(gecici.cleanup)
        klasor = Path(gecici.name).resolve()
        (klasor / "statik" / "alt").mkdir(parents=True)
        (klasor / "statik" / "stil.css").write_text("b{}", encoding="utf-8")
        (klasor / "statik" / "alt" / "çay.js").write_text("1", encoding="utf-8")
        (klasor / "gizli.txt").write_text("gizli", encoding="utf-8")
        self.sunucu = sunucu.YerelSunucu(("127.0.0.1", 0), SessizSunucu)
        self.sunucu.statik = klasor / "statik"
        self.sunucu.sure_siniri = 60
        self.uygulama(
            "import sys; sys.stdout.buffer.write("
            "b'Status: 404 Not Found\\nContent-Type: text/plain\\n\\nuygulama')"
        )
        threading.Thread(target=self.sunucu.serve_forever, daemon=True).start()
        self.addCleanup(self.sunucu.server_close)
        self.addCleanup(self.sunucu.shutdown)

    def uygulama(self, kod):
        self.sunucu.komut = [sys.executable, "-X", "utf8", "-c", kod]

    def iste(self, adres, yontem="GET"):
        istek = urllib.request.Request(
            f"http://127.0.0.1:{self.sunucu.server_port}{adres}", method=yontem
        )
        try:
            yanit = urllib.request.urlopen(istek, timeout=30)
        except urllib.error.HTTPError as hata:
            yanit = hata
        with yanit:
            return yanit.status, yanit.headers["Content-Type"], yanit.read().decode()

    def test_statik_dosya(self):
        self.assertEqual(self.iste("/statik/stil.css?v=2"), (200, "text/css; charset=utf-8", "b{}"))
        durum, tur, govde = self.iste("/statik/alt/%C3%A7ay.js")
        self.assertEqual((durum, govde), (200, "1"))
        self.assertIn("javascript", tur)
        self.assertEqual(self.iste("/statik/stil.css", "HEAD")[2], "")

    def test_klasorden_cikilamaz(self):
        mutlak = str(self.sunucu.statik.parent / "gizli.txt").replace("\\", "/")
        for adres in (
            "/statik/../gizli.txt",
            "/statik/%2e%2e/gizli.txt",
            "/statik/..%5cgizli.txt",
            "/statik/alt/../../gizli.txt",
            "/statik/" + urllib.request.quote(mutlak),
            "/statik//" + urllib.request.quote(mutlak),
            "/statik/",
            "/statik/alt",
            "/statik/yok.css",
        ):
            with self.subTest(adres):
                self.assertEqual(self.iste(adres), (404, "text/plain", "uygulama"))

    def test_bos_karakterli_adres(self):
        self.assertEqual(self.iste("/statik/a%00b")[0], 400)

    def test_statik_dosyaya_yazilamaz(self):
        self.assertEqual(self.iste("/statik/stil.css", "POST")[2], "uygulama")

    def test_coken_uygulama(self):
        self.uygulama("import sys; sys.exit('bozuk')")
        durum, _, govde = self.iste("/")
        self.assertEqual((durum, govde.strip()), (500, "bozuk"))

    def test_takilan_uygulama(self):
        self.sunucu.sure_siniri = 1
        self.uygulama("import time; time.sleep(20)")
        durum, _, govde = self.iste("/")
        self.assertEqual(durum, 500)
        self.assertIn("1 saniyede yanıt vermedi", govde)


class SessizSunucu(sunucu.Sunucu):
    def log_message(self, *_):
        pass


if __name__ == "__main__":
    unittest.main()
