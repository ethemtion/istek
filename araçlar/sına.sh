#!/usr/bin/env bash
# Testleri koşar: sınamalar/ altındaki her X.kip programının çıktısını X.out ile
# bayt bayt karşılaştırır, sonra Kip dosyalarının biçimini, yorumlarını ve
# belgelerdeki örnekleri denetler. Süzgeç verilmezse sunucu.py'yi de sınar.
#
#   araçlar/sına.sh            yorumlayıcıyla
#   araçlar/sına.sh --derle    yorumlayıcıyla ve derlenmiş hâlde (yalnızca x86-64 Linux)
#   araçlar/sına.sh k1         yalnızca yolunda "k1" geçen testler
#
# X.kip'in yanına, gerekiyorsa şunlar konur:
#   X.in      standart girdi
#   X.env     ortam değişkenleri, her satırda AD=değer; {geçici} yerine o koşuya özel boş bir klasör gelir
#   X.yollar  -I ile verilecek klasörler, her satırda bir tane, X.kip'in klasörüne göre
set -uo pipefail
export LC_ALL=C.UTF-8

kok="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
turler=(yorumla)
suzgec=""
for arg in "$@"; do
  case "$arg" in
    --derle) turler=(yorumla derle) ;;
    -*) printf 'Bilinmeyen seçenek: %s\n' "$arg" >&2; exit 2 ;;
    *) suzgec="$arg" ;;
  esac
done

if ! command -v kip >/dev/null; then
  printf 'kip komutu bulunamadı. Kurulum için README.md dosyasına bakın.\n' >&2
  exit 2
fi

gecici="$(mktemp -d)"
trap 'rm -rf "$gecici"' EXIT

calistir() {
  local dosya="$1" tur="$2" program="$3" temel="${1%.kip}" girdi=/dev/null yol
  local -a ortam=() yollar=()
  local bos_klasor
  [ -f "$temel.in" ] && girdi="$temel.in"
  [ -f "$temel.env" ] && mapfile -t ortam <"$temel.env"
  if [[ "${ortam[*]}" == *'{geçici}'* ]]; then
    bos_klasor="$(mktemp -d -p "$gecici")"
    command -v cygpath >/dev/null && bos_klasor="$(cygpath -m "$bos_klasor")"
    ortam=("${ortam[@]//'{geçici}'/$bos_klasor}")
  fi
  if [ -f "$temel.yollar" ]; then
    while IFS= read -r yol; do yollar+=(-I "${dosya%/*}/$yol"); done <"$temel.yollar"
  fi
  # Git Bash "/yol" gibi değerleri Windows yoluna çevirir: https://www.msys2.org/docs/filesystem-paths/
  [ "${#ortam[@]}" -gt 0 ] && ortam+=("MSYS2_ENV_CONV_EXCL=$(printf '%s;' "${ortam[@]%%=*}")")
  if [ "$tur" = derle ]; then
    kip compile "${yollar[@]}" -o "$program" "$dosya" || return
    env "${ortam[@]}" "$program" <"$girdi"
  else
    env "${ortam[@]}" kip "${yollar[@]}" --exec "$dosya" <"$girdi"
  fi
}

sina() {
  local dosya="$1" tur="$2" sonuc="$3" kod
  calistir "$dosya" "$tur" "$sonuc.program" >"$sonuc.cikti" 2>"$sonuc.stderr"
  kod=$?
  if [ "$kod" -ne 0 ] || ! cmp -s "$sonuc.cikti" "${dosya%.kip}.out"; then
    {
      printf 'DÜŞTÜ %s (%s, çıkış kodu %s)\n' "${dosya#"$kok"/}" "$tur" "$kod"
      diff -u --label beklenen "${dosya%.kip}.out" --label gelen "$sonuc.cikti"
      cat "$sonuc.stderr"
    } >"$sonuc.hata"
  fi
}

sina_sunucu() {
  local python
  for python in python3 python; do "$python" -c '' 2>/dev/null && break; done
  "$python" "$kok/sınamalar/sunucu.py" >"$gecici/sunucu.txt" 2>&1 || touch "$gecici/sunucu.bozuk"
}

sayi=0
calisan=0
es_zamanli="$(nproc 2>/dev/null || echo 4)"
yer_ac() {
  if [ "$calisan" -ge "$es_zamanli" ]; then wait -n; else calisan=$((calisan + 1)); fi
}

# Çatı önceden çözümlenmezse her test onu yeniden çözümler.
kip --build "$kok/istek.kip" >/dev/null || exit 1
[ -n "$suzgec" ] || { yer_ac; sina_sunucu & }
while IFS= read -r beklenen; do
  dosya="${beklenen%.out}.kip"
  for tur in "${turler[@]}"; do
    yer_ac
    sayi=$((sayi + 1))
    sina "$dosya" "$tur" "$gecici/$sayi" &
  done
done < <(find "$kok/sınamalar" -name '*.out' -path "*$suzgec*" | sort)
wait

if [ "$sayi" -eq 0 ]; then
  printf 'Eşleşen test yok.\n' >&2
  exit 2
fi

dusen=0
for hata in "$gecici"/*.hata; do
  [ -e "$hata" ] || continue
  dusen=$((dusen + 1))
  cat "$hata"
done

bicim=0
mapfile -t kip_dosyalari < <(find "$kok" -name '*.kip' -not -path '*/.git/*' -not -path "$kok/uygulamam.kip" | sort)
kip fmt --check "${kip_dosyalari[@]}" || bicim=1

yorum=0
grep -azoHE '\(\*([^*]|\*+[^*)])*\*+\)' "${kip_dosyalari[@]}" >"$gecici/yorumlar"
[ "$?" -le 1 ] || exit 2
while IFS= read -r satir; do
  yorum=1
  printf 'YORUM %s\n' "${satir#"$kok"/}"
done < <(tr '\n\0' ' \n' <"$gecici/yorumlar" | grep -vE 'https://|Örnek kullanım:')
if [ "$yorum" -ne 0 ]; then
  printf '%s\n' \
    'Yorum kodu anlatmasın: adı, tipi ya da testi düzelt, yorumu sil.' \
    'Yalnızca dışarıya açık bir fonksiyonun "Örnek kullanım:" içeren belgesi' \
    've bağlantısı verilen bir dış kısıt kalabilir.'
fi

belge=0
{
  printf '%s\n' 'örnekler/merhabayı yükle.' '(bu dizgenin) (plaka-uyarısı dizgesi), "".' \
    'görev, 1'\''le "ad=Süt al"dan istek-satırdır.'
  sed -n 's/.*Örnek kullanım: \(.*\)/\1./p' "$kok"/istek/*.kip
} >"$gecici/belge.kip"
if ! kip check -I "$kok" "$gecici/belge.kip"; then
  belge=1
  echo 'istek/ altındaki bir "Örnek kullanım:" satırı artık geçerli değil:'
  cat -n "$gecici/belge.kip"
fi

sunucu=temiz
if [ -n "$suzgec" ]; then
  sunucu=atlandı
elif [ -e "$gecici/sunucu.bozuk" ]; then
  sunucu=bozuk
  cat "$gecici/sunucu.txt"
fi

durum() { [ "$1" -eq 0 ] && echo temiz || echo bozuk; }
printf '%s koşu, %s düştü. Biçim: %s. Yorumlar: %s. Belgeler: %s. Sunucu: %s\n' "$sayi" "$dusen" \
  "$(durum "$bicim")" "$(durum "$yorum")" "$(durum "$belge")" "$sunucu"
[ "$dusen" -eq 0 ] && [ "$bicim" -eq 0 ] && [ "$yorum" -eq 0 ] && [ "$belge" -eq 0 ] \
  && [ "$sunucu" != bozuk ]
