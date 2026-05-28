import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from io import BytesIO
import base64


def hitung_regresi_linier(data_x: list, data_y: list,
                           x_prediksi: float = None) -> dict:
    """
    Menghitung regresi linier dari data titik-titik (x, y).

    Parameter:
        data_x     : list nilai x
        data_y     : list nilai y
        x_prediksi : nilai x untuk prediksi (opsional)

    Return:
        dict berisi a, b, persamaan, R², tabel, prediksi, grafik base64
    """
    # Validasi
    n = len(data_x)
    if n != len(data_y):
        raise ValueError("Jumlah data x dan y harus sama")
    if n < 2:
        raise ValueError("Minimal dibutuhkan 2 titik data")
    if n > 100:
        raise ValueError("Maksimal 100 titik data")

    x = np.array(data_x, dtype=float)
    y = np.array(data_y, dtype=float)

    # ── Hitung komponen rumus ────────────────────────
    n_pts  = len(x)
    sum_x  = np.sum(x)
    sum_y  = np.sum(y)
    sum_xy = np.sum(x * y)
    sum_x2 = np.sum(x ** 2)
    mean_x = np.mean(x)
    mean_y = np.mean(y)

    # Hitung koefisien b dan a
    denom = n_pts * sum_x2 - sum_x ** 2
    if abs(denom) < 1e-12:
        raise ValueError("Data x konstan, regresi tidak bisa dihitung")

    b = (n_pts * sum_xy - sum_x * sum_y) / denom
    a = mean_y - b * mean_x

    # ── Hitung R² (koefisien determinasi) ────────────
    y_pred  = a + b * x
    ss_res  = np.sum((y - y_pred) ** 2)
    ss_tot  = np.sum((y - mean_y) ** 2)
    r2      = 1 - (ss_res / ss_tot) if ss_tot > 0 else 1.0
    r       = np.sqrt(abs(r2)) * np.sign(b)   # koefisien korelasi

    # ── Persamaan string ─────────────────────────────
    persamaan = (
        f"y = {a:.4f} {'+' if b >= 0 else '-'} {abs(b):.4f}x"
    )

    # ── Tabel data ───────────────────────────────────
    tabel = []
    for xi, yi, yp in zip(x, y, y_pred):
        tabel.append({
            'x'      : round(float(xi), 4),
            'y'      : round(float(yi), 4),
            'y_pred' : round(float(yp), 4),
            'residu' : round(float(yi - yp), 4),
        })

    # ── Langkah perhitungan ──────────────────────────
    langkah = [
        f"n = {n_pts} titik data",
        f"Σx  = {sum_x:.4f}",
        f"Σy  = {sum_y:.4f}",
        f"Σxy = {sum_xy:.4f}",
        f"Σx² = {sum_x2:.4f}",
        f"x̄  = {mean_x:.4f}  |  ȳ = {mean_y:.4f}",
        f"b = (n·Σxy - Σx·Σy) / (n·Σx² - (Σx)²)",
        f"b = ({n_pts}×{sum_xy:.4f} - {sum_x:.4f}×{sum_y:.4f}) / "
        f"({n_pts}×{sum_x2:.4f} - {sum_x:.4f}²)",
        f"b = {b:.6f}",
        f"a = ȳ - b·x̄ = {mean_y:.4f} - {b:.4f}×{mean_x:.4f} = {a:.6f}",
        f"Persamaan: {persamaan}",
        f"R² = {r2:.4f}  |  r = {r:.4f}",
    ]

    # ── Prediksi ─────────────────────────────────────
    prediksi = None
    if x_prediksi is not None:
        prediksi = {
            'x'  : x_prediksi,
            'y'  : round(float(a + b * x_prediksi), 6),
        }
        langkah.append(
            f"Prediksi: y({x_prediksi}) = {a:.4f} + {b:.4f}×{x_prediksi} = {prediksi['y']}"
        )

    # ── Grafik ───────────────────────────────────────
    grafik = buat_grafik_regresi(x, y, a, b, prediksi)

    return {
        'a'         : round(float(a), 6),
        'b'         : round(float(b), 6),
        'r2'        : round(float(r2), 6),
        'r'         : round(float(r), 6),
        'persamaan' : persamaan,
        'tabel'     : tabel,
        'langkah'   : langkah,
        'prediksi'  : prediksi,
        'grafik'    : grafik,
        'stat': {
            'n'     : n_pts,
            'sum_x' : round(float(sum_x), 4),
            'sum_y' : round(float(sum_y), 4),
            'sum_xy': round(float(sum_xy), 4),
            'sum_x2': round(float(sum_x2), 4),
            'mean_x': round(float(mean_x), 4),
            'mean_y': round(float(mean_y), 4),
        }
    }


def buat_grafik_regresi(x, y, a, b, prediksi=None) -> str:
    """Membuat scatter plot dengan garis regresi."""

    fig, ax = plt.subplots(figsize=(10, 5.5), facecolor='#0d1117')
    ax.set_facecolor('#0d1117')

    # Scatter data asli
    ax.scatter(x, y, color='#f59e0b', s=70, zorder=5,
               label='Data aktual', edgecolors='white', linewidth=0.7)

    # Garis regresi
    x_line = np.linspace(x.min() - 0.1*(x.max()-x.min()),
                          x.max() + 0.1*(x.max()-x.min()), 200)
    y_line = a + b * x_line
    ax.plot(x_line, y_line, color='#3b82f6', linewidth=2.5,
            label=f'Regresi: y = {a:.3f} {b:+.3f}x', zorder=3)

    # Garis residu (untuk visualisasi error)
    for xi, yi in zip(x, y):
        yi_pred = a + b * xi
        ax.plot([xi, xi], [yi, yi_pred],
                color='#6b7280', linewidth=0.8, linestyle='--', alpha=0.5)

    # Titik prediksi
    if prediksi:
        ax.scatter([prediksi['x']], [prediksi['y']],
                   color='#34d399', s=130, zorder=6,
                   marker='*', label=f"Prediksi y({prediksi['x']}) = {prediksi['y']:.4f}",
                   edgecolors='white', linewidth=0.8)
        ax.axvline(prediksi['x'], color='#34d399', linewidth=1,
                   linestyle=':', alpha=0.6)

    ax.axhline(0, color='#374151', linewidth=1)
    ax.set_xlabel('x', color='#9ca3af', fontsize=12)
    ax.set_ylabel('y', color='#9ca3af', fontsize=12)
    ax.set_title('Regresi Linier  y = a + bx',
                 color='#f3f4f6', fontsize=13, pad=12)
    ax.legend(facecolor='#1f2937', edgecolor='#374151',
              labelcolor='#d1d5db', fontsize=9)
    ax.tick_params(colors='#9ca3af')
    for sp_ in ax.spines.values():
        sp_.set_color('#374151')

    plt.tight_layout()
    buf = BytesIO()
    plt.savefig(buf, format='png', dpi=130, bbox_inches='tight',
                facecolor='#0d1117')
    plt.close(fig)
    buf.seek(0)
    return base64.b64encode(buf.read()).decode('utf-8')
