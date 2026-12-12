#!/usr/bin/env bash
# Tek seferde bir ölçüm çalıştırır. Girdi dosyalarını önce make -C kod veri_z4_hizli ile üretin.
set -euo pipefail
cd "$(dirname "$0")/.."
out=${1:-sonuc/z2-i1-i4-$(date +%Y%m%d-%H%M%S)}
mkdir -p "$out"
export BENCH_CSV="$out/olcumler.csv"
export OMP_PLACES=cores OMP_PROC_BIND=close OMP_SCHEDULE=dynamic,1 OMP_DYNAMIC=FALSE
if [[ -e "$BENCH_CSV" || -e "$out/vektor.txt" ]]; then
    echo "Yeni bir sonuç dizini seçin." >&2
    exit 1
fi
work=$(mktemp -d)
trap 'rm -r -- "$work"' EXIT
flags=(-O3 -march=native -fopenmp -Wall -Wextra -Iortak)
source_z2=kod/bls_paralel_z2.c
gcc "${flags[@]}" kod/bls_seri.c -lm -o "$work/seri"
for g in G3-uzun G1-ffi G2-karisik; do
    OMP_NUM_THREADS=1 "$work/seri" -i "kod/$g.lcb" -o "$work/$g.csv" --olc
done

olc() {
    local yontem=$1 girdi=$2 p=$3
    OMP_NUM_THREADS=$p "$work/$yontem" -i "kod/$girdi.lcb" -o "$work/aday.csv" \
        --ref "$work/$girdi.csv" --olc
}

for cc in gcc clang; do
    vec=()
    if [[ $cc == gcc ]]; then
        vec=(-fopt-info-vec="$out/vektor.txt")
    fi
    "$cc" "${flags[@]}" '-DYONTEM_ADI="ic_runtime"' "$source_z2" -lm -o "$work/z2"
    "$cc" "${flags[@]}" -DI1 -fno-trapping-math "${vec[@]}" '-DYONTEM_ADI="z2_i1"' "$source_z2" -lm -o "$work/i1"
    "$cc" "${flags[@]}" -DI4 '-DYONTEM_ADI="z2_i4"' "$source_z2" -lm -o "$work/i4"
    for g in G1-ffi G2-karisik G3-uzun; do
        olc z2 "$g" 8
        olc i1 "$g" 8
    done
    olc i4 G3-uzun 8
    if [[ $cc == gcc ]]; then
        for p in 2 4 16 1; do
            olc z2 G3-uzun "$p"
            olc i4 G3-uzun "$p"
        done
    fi
done
