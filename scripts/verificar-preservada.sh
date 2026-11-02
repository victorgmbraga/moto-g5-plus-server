#!/bin/sh
# Somente leitura; nao conversa com o telefone.
set -eu
folder=${1:-"$HOME/moto-g5-headless"}
test -f "$folder/moto-g5-server.img"
test -f "$folder/lk2nd-msm8953-22.0.img"
(cd "$folder" && printf '%s\n' \
  '233c702abdd0d86ded1134b95c39027a0ea0e812aac521cf14102af4b937e0bd  moto-g5-server.img' \
  '79dfe0e49238612bd27cde0d0f2b88c7b65d8917b1673df7529d494e93eeeb3c  lk2nd-msm8953-22.0.img' | sha256sum -c -)
