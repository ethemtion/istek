"""İstek uygulamalarını yerelde denemek için küçük bir CGI sunucusu.

Kullanım: python3 araçlar/sunucu.py UYGULAMA [KAPI]

UYGULAMA bir .kip dosyasıysa yorumlayıcıyla, değilse derlenmiş program olarak
her istekte bir kez çalıştırılır. KAPI verilmezse 8080 kullanılır.
"""

import os
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote

ISTEK_KLASORU = Path(__file__).resolve().parent.parent


def calistirma_komutu(uygulama):
    if uygulama.suffix == ".kip":
        return ["kip", "-I", str(ISTEK_KLASORU), "--exec", str(uygulama)]
    return [str(uygulama)]


def catiyi_onbellege_al():
    """Kip'in her istekte çatıyı baştan çözümlemesini önler, sayfalar hızlanır.

    Sonuç istek.iz dosyasına yazılır. Çatı değişince Kip onu kendiliğinden yok sayar.
    """
    subprocess.run(
        ["kip", "-I", str(ISTEK_KLASORU), "--build", str(ISTEK_KLASORU / "istek.kip")],
        stdout=subprocess.DEVNULL,
    )


def cgi_ortami(istek):
    yol, _, sorgu = istek.path.partition("?")
    ortam = {
        **os.environ,
        "GATEWAY_INTERFACE": "CGI/1.1",
        "SERVER_PROTOCOL": istek.request_version,
        "REQUEST_METHOD": istek.command,
        "PATH_INFO": unquote(yol),
        "QUERY_STRING": sorgu,
        "CONTENT_TYPE": istek.headers.get("Content-Type", ""),
        "CONTENT_LENGTH": istek.headers.get("Content-Length", ""),
    }
    for ad, deger in istek.headers.items():
        # HTTP_PROXY uygulamanın vekil sunucusunu değiştirir: https://httpoxy.org
        if ad.lower() != "proxy":
            ortam["HTTP_" + ad.upper().replace("-", "_")] = deger
    return ortam


class YerelSunucu(ThreadingHTTPServer):
    # Windows'ta SO_REUSEADDR, dolu bir kapının ikinci kez açılmasına izin verir:
    # https://learn.microsoft.com/en-us/windows/win32/winsock/using-so-reuseaddr-and-so-exclusiveaddruse
    allow_reuse_address = os.name != "nt"


class Sunucu(BaseHTTPRequestHandler):
    def yanitla(self):
        govde = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        sonuc = subprocess.run(
            self.server.komut, input=govde, env=cgi_ortami(self), capture_output=True
        )
        if sonuc.returncode != 0:
            sys.stderr.buffer.write(sonuc.stderr)
            self.gonder(500, [("Content-Type", "text/plain; charset=utf-8")], sonuc.stderr)
            return
        baslik_bolumu, _, govde = sonuc.stdout.partition(b"\n\n")
        durum, basliklar = 200, []
        for satir in baslik_bolumu.decode("latin-1").split("\n"):
            ad, _, deger = satir.partition(": ")
            if ad == "Status":
                durum = int(deger.split(" ")[0])
            else:
                basliklar.append((ad, deger))
        self.gonder(durum, basliklar, govde)

    def gonder(self, durum, basliklar, govde):
        self.send_response(durum)
        for ad, deger in basliklar:
            self.send_header(ad, deger)
        self.send_header("Content-Length", str(len(govde)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(govde)

    do_GET = do_HEAD = do_POST = do_PUT = do_PATCH = do_DELETE = yanitla


def main():
    # Git Bash penceresi UTF-8 gösterir, Python ise oraya Windows'un yerel kodlamasıyla yazar:
    # https://docs.python.org/3/library/sys.html#sys.stdout
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__.strip())
    uygulama = Path(sys.argv[1]).resolve()
    if not uygulama.is_file():
        sys.exit(f"Dosya bulunamadı: {uygulama}")
    kapi = int(sys.argv[2]) if len(sys.argv) == 3 else 8080
    try:
        sunucu = YerelSunucu(("127.0.0.1", kapi), Sunucu)
    except OSError as hata:
        sys.exit(
            f"{kapi} kapısı açılamadı: {hata}\n"
            "Başka bir sunucu açıksa onu kapatın ya da sona başka bir kapı yazın, örneğin 8081."
        )
    sunucu.komut = calistirma_komutu(uygulama)
    if uygulama.suffix == ".kip":
        catiyi_onbellege_al()
    print(f"http://127.0.0.1:{sunucu.server_port} adresinde çalışıyor, durdurmak için Ctrl+C", flush=True)
    try:
        sunucu.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
