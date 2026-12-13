"""Z4 periyot bloklarını değişmeyen bench.h ile karşılaştırır (1 ısınma + 5 tekrar)."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import platform
import random
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--girdi', type=Path, required=True)
    parser.add_argument('--ref', type=Path, required=True)
    parser.add_argument('--thread', type=int, default=4)
    parser.add_argument('--blok', nargs='+', type=int, default=[32, 64, 256])
    parser.add_argument('--sonuc', type=Path, required=True)
    args = parser.parse_args()
    if args.thread < 1 or any(b < 1 for b in args.blok) or len(set(args.blok)) != len(args.blok):
        parser.error('Thread/blok değerleri pozitif, blok değerleri benzersiz olmalı.')
    root = Path(__file__).resolve().parents[1]
    data, ref, output = args.girdi.resolve(), args.ref.resolve(), args.sonuc.resolve()
    if not data.is_file() or not ref.is_file():
        parser.error('Girdi ve seri referans dosyaları mevcut olmalı.')
    if output.exists():
        parser.error('Sonuç dosyası zaten var; yeni bir --sonuc yolu seçin.')
    output.parent.mkdir(parents=True, exist_ok=True)
    cache = root / '.cache/z4-task/blok'
    cache.mkdir(parents=True, exist_ok=True)
    source = root / 'kod/bls_paralel_z4_task.c'
    order = args.blok.copy()
    random.Random(23060510).shuffle(order)
    env = dict(os.environ, OMP_NUM_THREADS=str(args.thread), OMP_DYNAMIC='FALSE',
               OMP_PLACES='cores', OMP_PROC_BIND='close', BENCH_CSV=str(output))
    sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    metadata = dict(girdi=str(data), girdi_sha256=sha(data), ref_sha256=sha(ref),
                    kaynak_sha256=sha(source), bench_sha256=sha(root/'ortak/bench.h'),
                    platform=platform.platform(), derleyici=subprocess.check_output(
                        ['gcc', '--version'], text=True).splitlines()[0],
                    sira=order, thread=args.thread, isinma=1, tekrar=5, istatistik='medyan',
                    kapsam='Girdi ve çıktı hariç hepsini_isle; VMware yerel blok karşılaştırması')
    output.with_suffix('.json').write_text(json.dumps(metadata, ensure_ascii=False, indent=2)+'\n')
    with output.with_suffix('.log').open('w') as log:
        for block in order:
            exe = cache / f'bls_task_b{block}'
            compile_cmd = ['gcc', '-O3', '-march=native', '-fopenmp', '-Wall', '-Wextra',
                           f'-DZ4_BLOK_BOYU={block}', f'-DYONTEM_ADI="z4_task_b{block}"',
                           '-I'+str(root/'ortak'), str(source), '-o', str(exe), '-lm']
            cmd = [str(exe), '-i', str(data), '-o', str(cache/f'aday_b{block}.csv'),
                   '--ref', str(ref), '--olc']
            for command in [compile_cmd, cmd]:
                log.write(json.dumps(command, ensure_ascii=False)+'\n'); log.flush()
                subprocess.run(command, cwd=root, env=env, stdout=log, stderr=log, check=True)
            print(f'Blok {block}: 1 ısınma + 5 tekrar ve referans kontrolü tamamlandı.', flush=True)
    rows = list(csv.DictReader(output.open()))
    assert len(rows) == len(order) and all(r['dogru'] == '1' for r in rows)
    for row in sorted(rows, key=lambda r: float(r['sure_s'])):
        print(f"{row['yontem']}: medyan {row['sure_s']} s", flush=True)


if __name__ == '__main__':
    main()
