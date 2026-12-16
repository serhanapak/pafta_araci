#!/bin/zsh
# Run manually from Finder/Terminal, outside the coding tool's sandbox.
set -u
root_dir="$(cd "$(dirname "$0")/.." && pwd)"
cd "$root_dir" || exit 1
result_dir="$root_dir/dogrulama/yayin_oncesi_20261208/normal-oturum-$(date +%Y%m%d-%H%M%S)"
mkdir -p "$result_dir"
export PYTHONDONTWRITEBYTECODE=1 QT_QPA_PLATFORM=offscreen SCA_DIL=en
export SCA_AYAR_DOSYASI="$result_dir/settings.ini"
{
  /usr/sbin/sysctl -n hw.memsize
  /usr/bin/vm_stat
  .venv/bin/python -c 'from gui.donanim import oku,surec_bellegi; print(oku()); print("rss_bytes",surec_bellegi())'
  .venv/bin/python -m pytest -p no:cacheprovider -q testler/test_donanim.py::test_live_probe_on_this_system
} > "$result_dir/donanim.txt" 2>&1
status=$?
cat "$result_dir/donanim.txt"
echo "Sonuç klasörü: $result_dir"
echo "Test çıkış kodu: $status (0 = geçti)"
read -r "?Kapatmak için Enter. "
exit "$status"
