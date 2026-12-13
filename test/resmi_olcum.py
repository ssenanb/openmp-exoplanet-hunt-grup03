"""G1/G2/G3 için seri, Z1, Z2 ve Z4'ü ortak bench.h ile ölçer."""
import argparse
import csv
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / ".cache/z4-task/resmi-olcum"
DATA_ROOT = ROOT / "kod"


def command_output(command, env, log):
    log.write("$ " + " ".join(map(str, command)) + "\n")
    result = subprocess.run(command, cwd=ROOT, env=env, text=True,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    log.write(result.stdout)
    log.write(f"exit={result.returncode}\n\n")
    log.flush()
    if result.returncode:
        raise RuntimeError(f"başarısız komut: {' '.join(map(str, command))}")
    return result.stdout


def source_from_git(ref, path, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("wb") as fp:
        subprocess.run(["git", "show", f"{ref}:{path}"], cwd=ROOT,
                       stdout=fp, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--threads", nargs="+", type=int, default=[1, 2, 4, 8, 12])
    parser.add_argument("--datasets", nargs="+", default=["G1-ffi", "G2-karisik", "G3-uzun"])
    parser.add_argument("--output", type=Path, default=ROOT / "sonuc/z4-task/resmi_olcumler.csv")
    args = parser.parse_args()
    if any(p < 1 for p in args.threads):
        parser.error("thread sayıları pozitif olmalı")
    if not all((DATA_ROOT / f"{name}.lcb").is_file() for name in
               ("G1-ffi", "G2-karisik", "G3-uzun")):
        subprocess.run(["make", "-C", str(ROOT / "kod"), "veri_z4_hizli"], check=True)

    CACHE.mkdir(parents=True, exist_ok=True)
    output = args.output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        output.unlink()
    log_path = output.with_suffix(".log")
    source_dir = CACHE / "kaynak"
    # Z1 ve Z2 kaynakları ölçüm için uzak dallardan geçici olarak alınır.
    source_from_git("origin/sena", "kod/bls_paralel_z1.c", source_dir / "bls_paralel_z1.c")
    source_from_git("origin/z2-ic-paralellik", "kod/bls_paralel_z2.c", source_dir / "bls_paralel_z2.c")

    compiler = os.environ.get("CC", "gcc")
    flags = ["-O3", "-march=native", "-fopenmp", "-Wall", "-Wextra", "-I" + str(ROOT / "ortak")]
    binaries = {
        "seri": (ROOT / "kod/bls_seri.c", []),
        "z1_dis_static": (source_dir / "bls_paralel_z1.c", ['-DYONTEM_ADI="z1_dis_static"']),
        "z2_ic_static": (source_dir / "bls_paralel_z2.c", ['-DYONTEM_ADI="z2_ic_static"']),
        "z4_task": (ROOT / "kod/bls_paralel_z4_task.c", []),
    }
    with log_path.open("w", encoding="utf-8") as log:
        for method, (source, extra) in binaries.items():
            exe = CACHE / method
            command_output([compiler, *flags, *extra, str(source), "-o", str(exe), "-lm"],
                           os.environ.copy(), log)

        env_base = dict(os.environ, OMP_DYNAMIC="FALSE", OMP_PLACES="cores",
                        OMP_PROC_BIND="close", OMP_SCHEDULE="static",
                        BENCH_CSV=str(output))
        rows = []
        for dataset in args.datasets:
            data = DATA_ROOT / f"{dataset}.lcb"
            if not data.is_file():
                raise FileNotFoundError(data)
            reference = CACHE / f"{dataset}_seri.csv"
            command_output([CACHE / "seri", "-i", data, "-o", reference],
                           dict(env_base, OMP_NUM_THREADS="1"), log)
            for method, (source, extra) in binaries.items():
                points = [1] if method == "seri" else args.threads
                for thread in points:
                    candidate = CACHE / f"{dataset}_{method}_p{thread}.csv"
                    command = [CACHE / method, "-i", data, "-o", candidate,
                               "--ref", reference, "--olc"]
                    command_output(command, dict(env_base, OMP_NUM_THREADS=str(thread)), log)
                    rows.append((dataset, method, thread, candidate))

    # bench.h her satırda dogru alanını üretir; burada tüm kayıtlar kontrol edilir.
    bench_rows = list(csv.DictReader(output.open(encoding="utf-8")))
    expected = sum(1 if method == "seri" else len(args.threads)
                   for _ in args.datasets for method in binaries)
    if len(bench_rows) != expected:
        raise RuntimeError(f"bench satır sayısı {len(bench_rows)}, beklenen {expected}")
    if any(row["dogru"] != "1" for row in bench_rows):
        raise RuntimeError("dogru=0 olan ölçüm bulundu")
    print(f"Ölçüm tamamlandı: {len(bench_rows)} satır, tüm dogru alanları 1.")
    print(f"CSV: {output}")
    print(f"Log: {log_path}")


if __name__ == "__main__":
    main()
