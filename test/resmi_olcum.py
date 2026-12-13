"""G1/G2/G3 için seri, Z1, Z2 ve Z4'ü ortak bench.h ile ölçer."""
import argparse
import csv
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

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
        raise RuntimeError(f"Başarısız komut {' '.join(map(str, command))}\n{result.stdout}")
    return result.stdout


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--threads", nargs="+", type=int, default=[1, 2, 4, 8, 12])
    parser.add_argument("--datasets", nargs="+", default=["G1-ffi", "G2-karisik", "G3-uzun"])
    parser.add_argument("--output", type=Path, default=ROOT / "sonuc/olcumler.csv")
    args = parser.parse_args()
    if any(p < 1 for p in args.threads):
        parser.error("iş parçacığı sayıları pozitif olmalı")

    dataset_names = list(dict.fromkeys(args.datasets))
    inputs = [DATA_ROOT / f"{name}.lcb" for name in dataset_names]
    missing = [p.name for p in inputs if not p.is_file()]
    if missing:
        subprocess.run(["make", "-C", str(DATA_ROOT), *missing], check=True)

    CACHE.mkdir(parents=True, exist_ok=True)
    output = args.output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    log_path = output.with_suffix(".log")
    if log_path == output:
        parser.error("ölçüm çıktısı için .log dışında bir uzantı kullanın")

    with TemporaryDirectory(dir=CACHE) as run_dir, TemporaryDirectory(dir=output.parent) as result_dir:
        run_measurements(Path(run_dir), Path(result_dir), inputs, args.threads, output, log_path)


def run_measurements(run_dir, result_dir, inputs, threads, output, log_path):
    compiler = os.environ.get("CC", "gcc")
    flags = ["-O3", "-march=native", "-fopenmp", "-Wall", "-Wextra", "-I" + str(ROOT / "ortak")]
    sources = {
        "seri": "bls_seri.c",
        "z1_dis_static": "bls_paralel_z1.c",
        "z2_ic_static": "bls_paralel_z2.c",
        "z4_task": "bls_paralel.c",
    }
    bench_tmp = result_dir / "olcumler.csv"
    log_tmp = result_dir / "olcumler.log"
    env_base = dict(os.environ, OMP_DYNAMIC="FALSE", OMP_PLACES="cores",
                    OMP_PROC_BIND="close", OMP_SCHEDULE="static",
                    BENCH_CSV=str(bench_tmp))
    expected = []
    with log_tmp.open("w", encoding="utf-8") as log:
        for method, source in sources.items():
            command_output([compiler, *flags, f'-DYONTEM_ADI="{method}"',
                            DATA_ROOT / source, "-o", run_dir / method, "-lm"],
                           os.environ.copy(), log)

        for data in inputs:
            reference = run_dir / f"{data.stem}_seri.csv"
            command_output([run_dir / "seri", "-i", data, "-o", reference, "--olc"],
                           dict(env_base, OMP_NUM_THREADS="1", OMP_THREAD_LIMIT="1"), log)
            expected.append((data.name, "seri", 1))
            for method in sources:
                if method == "seri":
                    continue
                for thread in threads:
                    candidate = run_dir / f"{data.stem}_{method}_p{thread}.csv"
                    command_output([run_dir / method, "-i", data, "-o", candidate,
                                    "--ref", reference, "--olc"],
                                   dict(env_base, OMP_NUM_THREADS=str(thread),
                                        OMP_THREAD_LIMIT=str(thread)), log)
                    expected.append((data.name, method, thread))

    with bench_tmp.open(encoding="utf-8", newline="") as fp:
        bench_rows = list(csv.DictReader(fp))
    actual = [(r["girdi"], r["yontem"], int(r["p"])) for r in bench_rows]
    if actual != expected or any(r["dogru"] != "1" for r in bench_rows):
        raise RuntimeError("Beklenen ölçüm satırları veya doğruluk kontrolü uyuşmadı")
    log_tmp.replace(log_path)
    bench_tmp.replace(output)
    print(f"Ölçüm tamamlandı. {len(bench_rows)} satır seri referansla uyumlu.")
    print(f"CSV {output}")
    print(f"Log {log_path}")


if __name__ == "__main__":
    main()
