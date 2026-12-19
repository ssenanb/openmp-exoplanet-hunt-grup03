"""Grup 03 raporunun şekillerini yerel CSV kayıtlarından üretir."""

import argparse
import csv
import math
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch, Rectangle
from matplotlib.ticker import FuncFormatter

DIZIN = Path(__file__).resolve().parent
KOK = DIZIN.parent
VERI = DIZIN / "veri"
OLCUM = KOK / "sonuc" / "yerel-olcumler"

MUREKKEP = "#171717"
GRI = "#595959"
IZGARA = "#dedede"
GRI_ACIK = "#eeeeee"
CIZGI = [
    dict(color=MUREKKEP, marker="o", linestyle="-"),
    dict(color=MUREKKEP, marker="s", linestyle="--", markerfacecolor="white"),
    dict(color=GRI, marker="^", linestyle="-.", markerfacecolor="white"),
    dict(color=GRI, marker="D", linestyle=":", markerfacecolor="white"),
]

plt.rcParams.update({
    "font.family": "DejaVu Serif", "font.size": 8,
    "axes.titlesize": 9, "axes.labelsize": 8,
    "axes.labelcolor": MUREKKEP, "axes.edgecolor": MUREKKEP,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.linewidth": 0.65, "xtick.major.width": 0.65, "ytick.major.width": 0.65,
    "text.color": MUREKKEP, "xtick.color": MUREKKEP, "ytick.color": MUREKKEP,
    "legend.frameon": False, "legend.fontsize": 8,
    "lines.linewidth": 1.25, "lines.markersize": 4,
    "mathtext.fontset": "dejavuserif", "pdf.fonttype": 42,
    "svg.fonttype": "path", "svg.hashsalt": "grup03-rapor",
    "figure.facecolor": "white", "savefig.facecolor": "white",
})


def oku(yol):
    with yol.open(encoding="utf-8", newline="") as dosya:
        return list(csv.DictReader(dosya))


def sayi(deger, basamak=2):
    metin = f"{deger:,.{basamak}f}"
    return metin.translate(str.maketrans(",.-", ".,−"))


def eksen(ax, baslik, x, y):
    ax.set_title(baslik, loc="left", pad=6)
    ax.set(xlabel=x, ylabel=y)
    ax.grid(axis="y", color=IZGARA, linewidth=0.55)
    ax.set_axisbelow(True)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda deger, _: sayi(deger, 2).rstrip("0").rstrip(",")))


def sekil_notu(fig, metin):
    fig.text(0.5, 0.04, metin, ha="center", va="bottom", size=7.5, color=GRI)


def svg_kaydet(fig, yol, metadata):
    fig.savefig(yol, metadata=metadata)
    svg = yol.read_bytes()
    yol.write_bytes(b"\n".join(satir.rstrip(b" \t") for satir in svg.split(b"\n")))


def kaydet(fig, dosya, aciklama):
    bicim = Path(dosya).suffix
    uretici = "Python / Matplotlib (sekil/rapor_sekilleri.py)"
    svg_metadata = {"Title": aciklama, "Creator": uretici, "Date": None}
    if bicim == ".pdf":
        metadata = {"Title": aciklama, "Creator": uretici, "CreationDate": None}
    else:
        metadata = {"Title": aciklama, "Software": uretici}
    if bicim == ".svg":
        svg_kaydet(fig, DIZIN / dosya, svg_metadata)
    else:
        fig.savefig(DIZIN / dosya, dpi=600, metadata=metadata)
    if bicim == ".pdf":
        onizleme = DIZIN / "onizleme"
        onizleme.mkdir(exist_ok=True)
        svg_kaydet(fig, onizleme / Path(dosya).with_suffix(".svg"), svg_metadata)
    plt.close(fig)


def kutu(ax, x, y, w, h, metin, renk="white"):
    ax.add_patch(Rectangle(
        (x - w / 2, y - h / 2), w, h,
        linewidth=0.7, facecolor=renk, edgecolor=GRI,
    ))
    ax.text(x, y, metin, ha="center", va="center", linespacing=1.22)


def ok(ax, bas, son):
    ax.annotate("", son, bas, arrowprops=dict(arrowstyle="-|>", lw=0.8, color=GRI,
                                               shrinkA=0, shrinkB=0, mutation_scale=7))


def paralel_stratejiler():
    fig, ax = plt.subplots(figsize=(7.16, 2.60))
    fig.subplots_adjust(left=0.065, right=0.98, top=0.98, bottom=0.04)
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.axis("off")
    etiketler = [
        ("Z1 · Dış", "Yıldız döngüsü\nparallel for", "Her yıldızda\nseri periyot taraması", "Yıldız sonucu"),
        ("Z2 · İç", "Yıldızlar\nsırayla", "Her yıldızda\nperiyotlar için omp for", "Yıldız sonucu"),
        ("Z4-A · İç içe", "Dış ekip\nyıldızları dağıtır", "Uygun yıldızlarda\niç ekip periyotları tarar", "Yıldız sonucu"),
        ("Z4-B · Görev", "Tek ekipte single\nyıldız görevleri açar", "taskloop\n≤ 512 periyot/görev", "Bloklar biter,\nsonuç indirgenir"),
    ]
    for i, (ad, ilk, ikinci, son) in enumerate(etiketler):
        y = 0.86 - i * 0.24
        ax.text(0.015, y, ad, weight="bold", va="center")
        for x, w, metin in [(0.31, 0.21, ilk), (0.61, 0.26, ikinci), (0.885, 0.18, son)]:
            kutu(ax, x, y, w, 0.17, metin)
        ok(ax, (0.415, y), (0.48, y))
        ok(ax, (0.74, y), (0.795, y))
    kaydet(fig, "parallel_strategies.svg", "Şekil 1. OpenMP ile BLS aramasında iş dağıtımı")


def deterministik_indirgeme():
    fig, ax = plt.subplots(figsize=(7.16, 2.55))
    fig.subplots_adjust(left=0.075, right=0.95, top=0.83, bottom=0.09)
    fig.text(0.5, 0.93, r"Örnek spektrum $r_k$ ve aday çifti $(r_k,k)$", ha="center")
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.axis("off")
    kutu(ax, 0.24, 0.83, 0.38, 0.28,
         "Özel sonuç A\n" + r"$r_0=2,\ r_1=5\ \Rightarrow\ (5,1)$"
         + "\n" + r"$\sum r_k=7,\ \sum r_k^2=29$")
    kutu(ax, 0.76, 0.83, 0.38, 0.28,
         "Özel sonuç B\n" + r"$r_2=5,\ r_3=1\ \Rightarrow\ (5,2)$"
         + "\n" + r"$\sum r_k=6,\ \sum r_k^2=26$")
    ok(ax, (0.24, 0.69), (0.39, 0.515))
    ok(ax, (0.76, 0.69), (0.61, 0.515))
    kutu(ax, 0.50, 0.39, 0.54, 0.25,
         "Birleştirme · önce büyük puan, eşitse küçük indeks\n"
         + r"Kazanan çift $(5,1)$ · $\sum r_k=13,\ \sum r_k^2=55$",
         GRI_ACIK)
    ax.text(0.50, 0.085, r"Argmax başlangıcı $(-\infty,\ \mathrm{INT\_MAX})$ · "
            "Toplamların başlangıcı 0", ha="center", color=GRI)
    kaydet(fig, "deterministic_reduction.svg", "Şekil 2. Z3 deterministik argmax ve toplamlar")


def z4_secimi():
    fig, (sol, sag) = plt.subplots(1, 2, figsize=(7.16, 2.95))
    fig.subplots_adjust(left=0.095, right=0.98, top=0.88, bottom=0.28, wspace=0.36)
    sekil_notu(fig, r"Yerel ölçümler ($p=8$). Her turda 1 ısınma ve 5 ölçüm.")
    kayit = {}
    for r in oku(OLCUM / "z4_iki_tur.csv"):
        if r["yontem"] == "Z4-A" and (r["ekip"], r["ic_esik"], r["ic_zamanlama"]) == ("1x8", "256", "dynamic,1"):
            yontem = "Z4-A"
        elif r["yontem"] == "Z4-B" and (r["ekip"], r["blok_boyutu"]) == ("8", "512"):
            yontem = "Z4-B"
        else:
            continue
        anahtar = (r["girdi"], r["tur"], yontem)
        if r["dogru"] != "1" or anahtar in kayit:
            raise ValueError(f"Geçersiz veya yinelenen Z4 ölçümü {anahtar}")
        kayit[anahtar] = float(r["medyan_s"])

    girdiler = ("G1-ffi", "G2-karisik", "G3-uzun")
    for i, girdi in enumerate(girdiler):
        x = np.array([3*i, 3*i + 1.35])
        for j, yontem in enumerate(("Z4-A", "Z4-B")):
            sureler = [kayit[girdi, tur, yontem] for tur in ("1", "2")]
            sol.plot(x, sureler, label=yontem if i == 0 else None, **CIZGI[1-j])
            for tur, sure in enumerate(sureler, 1):
                diger = kayit[girdi, str(tur), ("Z4-B", "Z4-A")[j]]
                etiket = f"{yontem[-1]} {sayi(sure, 3)}" if abs(sure - diger) < 0.1 else sayi(sure, 3)
                sol.annotate(etiket, (x[tur-1], sure), xytext=(0, 8 if sure > diger else -13),
                             textcoords="offset points", ha="center", fontsize=7)
        if i:
            sol.axvline(3*i - 0.825, color=IZGARA, lw=0.7)
    sol.set_xticks([3*i + 0.675 for i in range(3)], ("G1", "G2", "G3"))
    sol.set(xlim=(-0.8, 8.15), ylim=(1, 4.2))
    eksen(sol, "(a) Her girdide 1. ve 2. tur", "", r"Tur medyanı $T_p$ (s)")
    sol.legend(["Z4-A · İç içe", "Z4-B · Görev"], loc="upper center", bbox_to_anchor=(0.51, -0.13), ncol=2)
    turlar = oku(VERI / "z4_blok_turlari.csv")
    for i, (blok, stil) in enumerate(zip((256, 512), (CIZGI[1], CIZGI[0]))):
        deger = {int(r["tur"]): float(r["medyan_s"]) for r in turlar
                 if r["girdi"] == "G2-karisik" and r["ayar"] == f"T{blok}"}
        sag.plot((1, 2), (deger[1], deger[2]), **stil, label=f"{blok} periyot")
        for tur, sure in sorted(deger.items()):
            sag.annotate(sayi(sure, 3), (tur, sure), xytext=(0, 7 if i == 0 else -13),
                         textcoords="offset points", ha="center", color=stil["color"])
    sag.set(xlim=(0.70, 2.30), ylim=(0, 11.5))
    sag.set_xticks((1, 2), ("Tur 1 · 256 önce", "Tur 2 · 512 önce"))
    eksen(sag, "(b) G2 blok deneyi", "", r"Tur medyanı $T_p$ (s)")
    sag.legend(loc="upper center", bbox_to_anchor=(0.51, -0.13), ncol=2)
    kaydet(fig, "z4_strategy_selection.pdf", "Şekil 3. Z4 yöntem ve blok boyutu seçimi")


def olceklenme():
    fig, paneller = plt.subplots(1, 3, figsize=(7.16, 2.95), sharey=True)
    fig.subplots_adjust(left=0.095, right=0.98, top=0.88, bottom=0.31, wspace=0.24)
    kaynak = oku(OLCUM / "tablo2_sureler.csv")
    yontemler = [
        ("Dış, dynamic,1", "Dış · dynamic,1", "Seri", CIZGI[2]),
        ("İç (periyot)", "İç · periyot", "Seri", CIZGI[1]),
        ("Son strateji (Z4)", "Z4-B · Görev", "Seri (Z4-B oturumu)", CIZGI[0]),
        ("Dış, static", "Dış · static", "Seri", CIZGI[3]),
    ]
    for i, (ax, girdi) in enumerate(zip(paneller, ("G1-ffi", "G2-karisik", "G3-uzun"))):
        veri = sorted((r for r in kaynak if r["Girdi"] == girdi and r["p"].isdigit()),
                      key=lambda r: int(r["p"]))
        p = [int(r["p"]) for r in veri]
        ax.axvspan(8, 18, facecolor=GRI_ACIK, zorder=0)
        ax.axvline(8, color=GRI, linewidth=0.7, linestyle=":", zorder=1)
        for sutun, ad, seri, stil in yontemler:
            ax.plot(p, [float(veri[0][seri]) / float(r[sutun]) for r in veri], label=ad, **stil)
        ax.set_xscale("log", base=2)
        ax.set_xticks(p, [str(n) for n in p])
        ax.set(xlim=(0.88, 18), ylim=(0, 7))
        eksen(ax, f"({chr(97 + i)}) {girdi.split('-')[0]}", r"İş parçacığı $p$",
              r"Hızlanma $S(p)$" if i == 0 else "")
    tanimlar, adlar = paneller[0].get_legend_handles_labels()
    fig.legend(tanimlar, adlar, loc="lower center", bbox_to_anchor=(0.52, 0.09), ncol=4)
    sekil_notu(fig, r"Gri alan $p>8$ değerlerini gösterir. Z4-B için ayrı seri referans kullanıldı.")
    kaydet(fig, "scalability.pdf", "Şekil 4. G1, G2 ve G3 hızlanması")


def karp_flatt():
    fig, ax = plt.subplots(figsize=(7.16, 2.65))
    fig.subplots_adjust(left=0.116, right=0.96, top=0.94, bottom=0.35)
    sekil_notu(fig, r"$e(p)=[1/S(p)-1/p]/[1-1/p]$. Kaynak Tablo 5.")
    veri = [r for r in oku(OLCUM / "tablo5_karp_flatt.csv") if r["p"].isdigit()]
    p = [int(r["p"]) for r in veri]
    ax.axhline(0, color=GRI, linewidth=0.85, linestyle=":", zorder=1)
    sutunlar = [("G2, son strateji: e", "G2 · Son strateji"),
                ("G3, iç: e", "G3 · İç"),
                ("G3, iç + paralel detrend (İ4): e", "G3 · İç + İ4")]
    for (sutun, ad), stil in zip(sutunlar, CIZGI):
        ax.plot(p, [float(r[sutun]) for r in veri], label=ad, **stil)
    ax.set_xscale("log", base=2)
    ax.set_xticks(p, [str(n) for n in p])
    ax.set(xlim=(1.75, 9.2), ylim=(-0.19, 0.27))
    eksen(ax, "", r"İş parçacığı $p$", r"Deneysel seri pay $e(p)$")
    fig.legend(loc="lower center", bbox_to_anchor=(0.5, 0.09), ncol=3)
    kaydet(fig, "karp_flatt.pdf", "Şekil 5. Karp–Flatt deneysel seri payı")


def binleme():
    fig, (sol, sag) = plt.subplots(1, 2, figsize=(7.16, 2.95))
    fig.subplots_adjust(left=0.095, right=0.98, top=0.88, bottom=0.28, wspace=0.40)
    sekil_notu(fig, r"D kümesi, Z4-B ($p=4$). Süre, 1 ısınmanın ardından 5 ölçümün medyanıdır.")
    kayit = {r["surum"]: r for r in oku(VERI / "i3_d_p4.csv")}
    for i, (anahtar, ad, renk, tarama) in enumerate([
        ("task", "Binlemesiz", GRI, "///"),
        ("task_onbin10", "10 dk binleme", GRI, ""),
    ]):
        r = kayit[anahtar]
        yuzde = [100 * float(r[k]) / float(kayit["task"][k]) for k in ("sure_s", "nokta")]
        sutun = sol.bar(np.arange(2) + 0.18 * (2 * i - 1), yuzde, 0.34, label=ad,
                        color="white" if tarama else renk, edgecolor=renk, hatch=tarama, linewidth=0.8)
        sol.bar_label(sutun, labels=[f'{sayi(float(r["sure_s"]))} s',
                                     f'{sayi(float(r["nokta"]) / 1e6, 3)} M'],
                      padding=2, fontsize=8)
    sol.set_xticks((0, 1), ("Hesap süresi", "Kullanılan nokta"))
    sol.set_ylim(0, 123)
    eksen(sol, "(a) İş yükü ve hesap süresi", "", "Binlemesiz koşula göre (%)")
    sol.legend(loc="upper center", bbox_to_anchor=(0.51, -0.13), ncol=2, columnspacing=1)
    for i, anahtar in enumerate(("tumu", "yanlis_alarm")):
        once, sonra = (kayit[k][anahtar] for k in ("task", "task_onbin10"))
        if once != sonra:
            raise ValueError("İ3 koşullarının sayımları ayrıştı.")
        n, toplam = map(int, once.split("/"))
        q = 100 * n / toplam
        sag.bar([i], [q], width=0.48, color=GRI_ACIK, edgecolor=GRI, linewidth=0.9)
        sag.annotate(f"{once} · %{sayi(q)}", (i, q), xytext=(0, 5), textcoords="offset points",
                     ha="center", color=MUREKKEP)
    sag.set_xticks((0, 1), ("Geri bulma", "Yanlış alarm"))
    sag.set_ylim(0, 100)
    eksen(sag, "(b) İki koşulda aynı sayım", "", r"Oran (%) · $\mathrm{SDE}\geq 7$")
    kaydet(fig, "binning_tradeoff.pdf", "Şekil 6. İ3 önceden binleme karşılaştırması")


def aday_binlerini_cikar(paket, adaylar):
    sys.path.insert(0, str(KOK / "kod"))
    from lcb import oku as lcb_oku

    hedef = {int(r["tic"]): r for r in adaylar}
    egri = {tic: (sektor, zaman, aki) for tic, sektor, zaman, aki in lcb_oku(paket) if tic in hedef}
    if egri.keys() != hedef.keys():
        raise ValueError(f"LCB içinde bulunamayan TIC: {hedef.keys() - egri.keys()}")
    alanlar = ["tic", "dt_saat", "medyan_yuzde", "q25_yuzde", "q75_yuzde", "n"]
    with (VERI / "sektor61_faz_binleri.csv").open("w", encoding="utf-8", newline="") as dosya:
        yaz = csv.DictWriter(dosya, alanlar, lineterminator="\n")
        yaz.writeheader()
        kenarlar = np.linspace(-6, 6, 49)
        for tic, r in hedef.items():
            sektor, zaman, aki = egri[tic]
            if sektor != int(r["sektor"]):
                raise ValueError(f"TIC {tic} için Sektör {sektor} beklenmiyordu.")
            periyot, t0 = float(r["periyot_g"]), float(r["t0_btjd"])
            dt = ((zaman - t0 + periyot / 2) % periyot - periyot / 2) * 24
            yuzde = (aki.astype(float) - 1) * 100
            for sol, sag in zip(kenarlar[:-1], kenarlar[1:]):
                secim = yuzde[(dt >= sol) & (dt < sag) & np.isfinite(yuzde)]
                if not secim.size:
                    continue
                q25, medyan, q75 = np.percentile(secim, [25, 50, 75])
                yaz.writerow(dict(tic=tic, dt_saat=f"{(sol + sag) / 2:.3f}",
                                  medyan_yuzde=f"{medyan:.6f}", q25_yuzde=f"{q25:.6f}",
                                  q75_yuzde=f"{q75:.6f}", n=secim.size))


def aday_tanilari(adaylar):
    fig, paneller = plt.subplots(1, len(adaylar), figsize=(7.16, 3.10), sharey=True)
    fig.subplots_adjust(left=0.10, right=0.97, top=0.79, bottom=0.30, wspace=0.25)
    sekil_notu(fig, "TESS Sektör 61. Geçiş merkezine göre katlanmış akı, 15 dk aralıklarla özetlendi.")
    faz = defaultdict(list)
    for r in oku(VERI / "sektor61_faz_binleri.csv"):
        faz[r["tic"]].append(r)
    for i, (ax, aday) in enumerate(zip(paneller, adaylar)):
        tic = aday["tic"]
        dt, medyan, q25, q75 = np.array(
            [[float(r[k]) for k in ("dt_saat", "medyan_yuzde", "q25_yuzde", "q75_yuzde")]
             for r in faz[tic]]
        ).T
        yarim = float(aday["sure_saat"]) / 2
        ax.axvspan(-yarim, yarim, facecolor=GRI_ACIK, edgecolor=GRI,
                   linewidth=0.7, linestyle="--", zorder=0)
        ax.axhline(0, color=GRI, linewidth=0.7, linestyle=":", zorder=1)
        ax.errorbar(dt, medyan, yerr=(medyan - q25, q75 - medyan), fmt="o",
                    color=MUREKKEP, ecolor=GRI, ms=2.8, elinewidth=0.7, capsize=1.4,
                    label="Medyan ve 25.–75. yüzdelikler")
        ax.set(xlim=(-6.15, 6.15), xticks=(-6, -3, 0, 3, 6))
        eksen(ax, "", r"Geçiş merkezinden $\Delta t$ (saat)",
              "Bağıl akı farkı (%)" if i == 0 else "")
        ax.set_title(f"({chr(97 + i)}) TIC {tic}", loc="left", y=1.14, pad=0)
        ax.text(0, 1.025,
                f'$P$ = {sayi(float(aday["periyot_g"]), 5)} gün  ·  '
                f'SDE = {sayi(float(aday["sde"]), 3)}', transform=ax.transAxes, color=GRI, va="bottom")
    paneller[0].set_ylim(
        min(float(r["q25_yuzde"]) for grup in faz.values() for r in grup) - 0.15,
        max(float(r["q75_yuzde"]) for grup in faz.values() for r in grup) + 0.15,
    )
    fig.legend([paneller[0].containers[0], Patch(facecolor=GRI_ACIK, edgecolor=GRI, linestyle="--")],
               ["Medyan ve 25.–75. yüzdelikler", "BLS geçiş penceresi"], ncol=2,
               loc="lower center", bbox_to_anchor=(0.52, 0.086))
    kaydet(fig, "candidate_diagnostics.png", "Şekil 7. Sektör 61 adaylarının geçiş çevresi")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lcb", type=Path, help="Sektör 61 faz binlerini bu paketten yeniden hesapla.")
    args = parser.parse_args()
    adaylar = oku(VERI / "sektor61_adaylar.csv")
    if args.lcb:
        aday_binlerini_cikar(args.lcb, adaylar)
    paralel_stratejiler()
    deterministik_indirgeme()
    z4_secimi()
    olceklenme()
    karp_flatt()
    binleme()
    aday_tanilari(adaylar)


if __name__ == "__main__":
    main()
