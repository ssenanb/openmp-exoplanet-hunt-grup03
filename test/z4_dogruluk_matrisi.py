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
    parser.add_argument("--d-tam", action="store_true",
                        help="D doğrulama kümesini 1,2,4,8,12 thread ile de çalıştır")
    args = parser.parse_args()
    sibling = ROOT.parent / "openmp-exoplanet-hunt-grup03"
    datasets = {
        "kucuk": (sibling / "veri/sentetik/kucuk.lcb", [1, 2, 4, 8, 12]),
        "G1-ffi": (sibling / "veri/sentetik/G1-ffi.lcb", [1, 2, 4, 8, 12]),
        "G2-karisik": (sibling / "veri/sentetik/G2-karisik.lcb", [1, 2, 4, 8, 12]),
        "G3-uzun": (sibling / "veri/sentetik/G3-uzun.lcb", [1, 2, 4, 8, 12]),
        "TIC757030": (sibling / ".cache/akis-tic757030/cikti/tek_yildiz.lcb", [1, 2, 4, 8, 12]),
        "D-dogrulama": (sibling / "veri/sentetik/D-dogrulama.lcb",
                        [1, 2, 4, 8, 12] if args.d_tam else [1, 4]),
    }
    outdir = ROOT / ".cache/z4-task/matrisi"
    outdir.mkdir(parents=True, exist_ok=True)
    report = ROOT / "sonuc/z4-task/dogruluk_matrisi.csv"
    report.parent.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, OMP_DYNAMIC="FALSE", OMP_PLACES="cores", OMP_PROC_BIND="close")
    serial = ROOT / "kod/bls_seri"
    task = ROOT / "kod/bls_paralel_z4_task"
    subprocess.run(["make", "-C", str(ROOT / "kod"), "bls_seri", "bls_paralel_z4_task"],
                   check=True)
    results = []
    with (ROOT / "sonuc/z4-task/dogruluk_matrisi.log").open("w", encoding="utf-8") as log:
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
