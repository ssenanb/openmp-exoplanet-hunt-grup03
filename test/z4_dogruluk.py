"""Z4 task kodunu birden fazla veri kümesi ve thread sayısıyla seri referansa karşılaştırır."""
import argparse
import csv
import os
from pathlib import Path
import subprocess


def run(command, env, log):
    log.write("$ " + " ".join(map(str, command)) + "\n")
    result = subprocess.run(command, cwd=ROOT, env=env, text=True,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    log.write(result.stdout)
    log.write(f"exit={result.returncode}\n\n")
    log.flush()
    if result.returncode:
        raise RuntimeError(f"komut başarısız: {' '.join(map(str, command))}")
    return result.stdout


def rows_match(reference, candidate):
    ref_rows = list(csv.DictReader(reference.open()))
    got_rows = list(csv.DictReader(candidate.open()))
    if len(ref_rows) != len(got_rows):
        return False, f"satır {len(got_rows)}/{len(ref_rows)}"
    for ref, got in zip(ref_rows, got_rows):
        if ref["tic"] != got["tic"]:
            return False, f"TIC {got['tic']} != {ref['tic']}"
        p0, p1 = float(ref["periyot_g"]), float(got["periyot_g"])
        sr0, sr1 = float(ref["sr"]), float(got["sr"])
        if not (abs(p0 - p1) / max(abs(p0), 1e-30) < 1e-6 or
                abs(sr0 - sr1) / max(abs(sr0), 1e-30) < 1e-6):
            return False, f"TIC {got['tic']} periyot/SR farkı"
        if abs(float(ref["sde"]) - float(got["sde"])) >= 1e-3:
            return False, f"TIC {got['tic']} SDE farkı"
    return True, f"{len(ref_rows)}/{len(ref_rows)} yıldız"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--d", action="store_true",
                        help="240 yıldızlı D doğrulama kümesini de çalıştır (uzun sürer)")
    parser.add_argument("--d-tam", action="store_true",
                        help="D kümesini 1,2,4,8,12 thread ile çalıştır")
    parser.add_argument("--real", type=Path, metavar="LCB",
                        help="yerel gerçek veri paketini de ekle; dosya yolu isteğe bağlıdır")
    parser.add_argument("--threads", nargs="+", type=int,
                        help="kullanılacak thread sayıları; varsayılan donanıma göre seçilir")
    parser.add_argument("--rapor", type=Path,
                        help="CSV rapor yolu; varsayılan .cache/z4-task/dogruluk_matrisi.csv")
    args = parser.parse_args()
    ncpu = os.cpu_count() or 1
    threads = sorted(set(args.threads or [1, min(2, ncpu), min(4, ncpu), min(8, ncpu)]))
    threads = [p for p in threads if p > 0]
    data_dir = ROOT / "veri/sentetik"
    if not all((data_dir / f).is_file() for f in ("kucuk.lcb", "G1-ffi.lcb", "G2-karisik.lcb", "G3-uzun.lcb")):
        subprocess.run(["make", "-C", str(ROOT / "kod"), "veri_z4_hizli"], check=True)
    # Eski Makefile düzeninde make veri dosyaları kod/ altında üretilebilir.
    if not (data_dir / "kucuk.lcb").is_file():
        data_dir = ROOT / "kod"
    datasets = {
        "kucuk": (data_dir / "kucuk.lcb", threads),
        "G1-ffi": (data_dir / "G1-ffi.lcb", threads),
        "G2-karisik": (data_dir / "G2-karisik.lcb", threads),
        "G3-uzun": (data_dir / "G3-uzun.lcb", threads),
    }
    if args.d or args.d_tam:
        datasets["D-dogrulama"] = (data_dir / "D-dogrulama.lcb",
                                    [1, 2, 4, 8, 12] if args.d_tam else [1, 4])
    if args.real:
        real_path = args.real.resolve()
        datasets[real_path.stem] = (real_path, threads)
    outdir = ROOT / ".cache/z4-task/matrisi"
    outdir.mkdir(parents=True, exist_ok=True)
    report = (args.rapor or (ROOT / ".cache/z4-task/dogruluk_matrisi.csv")).resolve()
    report.parent.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, OMP_DYNAMIC="FALSE", OMP_PLACES="cores", OMP_PROC_BIND="close")
    serial = ROOT / "kod/bls_seri"
    task = ROOT / "kod/bls_paralel_z4_task"
    subprocess.run(["make", "-C", str(ROOT / "kod"), "bls_seri", "bls_paralel_z4_task"],
                   check=True)
    results = []
    with report.with_suffix(".log").open("w", encoding="utf-8") as log:
        for name, (data, threads) in datasets.items():
            if not data.is_file():
                log.write(f"ATLANDI {name}: {data} yok\n")
                continue
            reference = outdir / f"{name}_seri.csv"
            if not reference.exists():
                run([serial, "-i", data, "-o", reference], dict(env, OMP_NUM_THREADS="1"), log)
            for thread in threads:
                candidate = outdir / f"{name}_p{thread}.csv"
                output = run([task, "-i", data, "-o", candidate, "--ref", reference],
                             dict(env, OMP_NUM_THREADS=str(thread)), log)
                ok, detail = rows_match(reference, candidate)
                if "referansla karşılaştırma:" not in output or not ok:
                    raise RuntimeError(f"{name}, p={thread}: doğrulama başarısız: {detail}")
                results.append({"girdi": name, "thread": thread, "durum": "uyumlu",
                                "ayrıntı": detail})
                print(f"{name:12s} p={thread:2d}: uyumlu ({detail})", flush=True)
    with report.open("w", newline="", encoding="utf-8") as fp:
        writer = csv.DictWriter(fp, fieldnames=["girdi", "thread", "durum", "ayrıntı"])
        writer.writeheader()
        writer.writerows(results)
    print(f"Toplam doğrulanan koşu: {len(results)}; kayıt: {report}")


ROOT = Path(__file__).resolve().parents[1]

if __name__ == "__main__":
    main()
