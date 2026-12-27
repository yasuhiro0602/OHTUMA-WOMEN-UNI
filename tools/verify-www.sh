#!/bin/sh
# 同梱www鮮度検証: 2つのディレクトリのファイル一覧+SHA256 を照合する。
# 使い方: tools/verify-www.sh <dirA> <dirB>
# ネイティブ同梱前に「最新のWeb成果物 == 同梱www」を機械的に確認するためのもの。
set -e
A="$1"; B="$2"
if [ -z "$A" ] || [ -z "$B" ]; then echo "usage: verify-www.sh <dirA> <dirB>" >&2; exit 2; fi
list() { (cd "$1" && find . -type f ! -name "*.png" ! -name "*.jpg" ! -name "verify-*" | sort | xargs sha256sum); }
list "$A" > /tmp/www-a.txt; list "$B" > /tmp/www-b.txt
if diff -u /tmp/www-a.txt /tmp/www-b.txt; then echo "MATCH: $A == $B"; else echo "MISMATCH" >&2; exit 1; fi
