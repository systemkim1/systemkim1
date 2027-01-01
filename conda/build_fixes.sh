#!/usr/bin/env bash
# Dedicated Linux dashboard prefix only. Never write through Conda cache hard links.
set -euo pipefail
prefix=$(realpath "${1:?dashboard prefix required}")
test -d "$prefix/conda-meta"
[[ "$prefix" == */dashboard || "$prefix" == */security-dashboard ]]
test ! -f "$prefix/bin/conda"
py="$prefix/bin/python"
root=$(cd "$(dirname "$0")" && pwd)
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
export PATH=/usr/bin:/bin
unset LD_LIBRARY_PATH PYTHONPATH
cd "$work"
fetch() {
  local out="$1" sha="$2" url
  shift 2
  for url in "$@"; do
    if curl --proto '=https' --proto-redir '=https' -fsSL --connect-timeout 15 --max-time 180 --retry 2 "$url" -o "$out"; then
      if echo "$sha  $out" | sha256sum -c -; then
        return 0
      fi
    fi
    rm -f "$out"
    echo "warn: failed to fetch or verify $url" >&2
  done
  echo "error: failed to fetch $out from all configured HTTPS sources" >&2
  return 1
}
if compgen -G "$prefix/conda-meta/libsqlite-3.55.0-*.json" >/dev/null; then
  fetch sql.zip 253298b330bb5c78035db3334610b7aad3f03f92f6079a667ab22d58e3c91a8f \
    https://www.sqlite.org/2026/sqlite-src-3550000.zip
  echo "b98a23355a424a461fa82a7044422ea4fa23c8f88dd9df58a2bdb1e5ff5bb196  $root/fts5.patch" | sha256sum -c -
  unzip -q sql.zip
  (
    cd sqlite-src-3550000
    git apply --whitespace=nowarn "$root/fts5.patch"
    ./configure --enable-fts5 --disable-tcl > configure.log
    make -j2 sqlite3.c > make.log
    gcc -O2 -shared -fPIC -fstack-protector-strong -Wl,-z,relro,-z,now -Wl,-soname,libsqlite3.so.0 \
      -DSQLITE_ENABLE_FTS5 -DSQLITE_ENABLE_FTS3 -DSQLITE_ENABLE_FTS4 -DSQLITE_ENABLE_RTREE \
      -DSQLITE_ENABLE_COLUMN_METADATA -DSQLITE_ENABLE_MATH_FUNCTIONS -DSQLITE_ENABLE_DBSTAT_VTAB \
      -DSQLITE_ENABLE_UNLOCK_NOTIFY -o ../libsqlite3.so.0 sqlite3.c -lm -ldl -lpthread
  )
fi
if compgen -G "$prefix/conda-meta/ld_impl_linux-64-2.46.1-*.json" >/dev/null; then
  fetch bin.tar.xz 154ab23b60070e8f27013c22977f1129425d67d1e8acd6e13010e617811e4cff \
    https://ftp.gnu.org/gnu/binutils/binutils-2.47.tar.xz \
    https://sourceware.org/pub/binutils/releases/binutils-2.47.tar.xz \
    https://mirrors.kernel.org/gnu/binutils/binutils-2.47.tar.xz \
    https://ftpmirror.gnu.org/gnu/binutils/binutils-2.47.tar.xz
  tar xf bin.tar.xz
  mkdir b
  (
    cd b
    ../binutils-2.47/configure --disable-nls --disable-werror --disable-gas --disable-gprof \
      --disable-gprofng --disable-binutils --disable-gdb --disable-sim --disable-gold --enable-ld \
      --without-zstd --disable-shared > configure.log
    make -j4 all-ld MAKEINFO=true > make.log || { tail -30 make.log; exit 1; }
    ./ld/ld-new --version
    echo 'int example;' | gcc -x c -c -o demo.o -
    ./ld/ld-new -r demo.o -o linked.o
    test -s linked.o
  )
fi
"$py" -I "$root/python_fixes.py"
replace_file() {
  local real
  real=$(realpath -e "$2")
  [[ "$real" == "$prefix/"* ]]
  install -m 755 "$1" "$real.patch-$$"
  mv -f "$real.patch-$$" "$real"
}
if test -f libsqlite3.so.0; then
  replace_file libsqlite3.so.0 "$prefix/lib/libsqlite3.so.0"
  sha256sum libsqlite3.so.0 | cut -d' ' -f1 > "$prefix/.dashboard-sqlite.sha256"
fi
if test -f b/ld/ld-new; then
  for file in "$prefix"/bin/{ld,*-ld,ld.bfd,*-ld.bfd}; do
    if test -f "$file"; then replace_file b/ld/ld-new "$file"; fi
  done
  sha256sum b/ld/ld-new | cut -d' ' -f1 > "$prefix/.dashboard-ld.sha256"
fi
"$py" -I "$root/verify_fixes.py"
