import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from io import BytesIO
import base64


def hitung_interpolasi_kuadratik(
        x0: float, y0: float,
        x1: float, y1: float,
        x2: float, y2: float,
        x_cari: float) -> dict:
    """
    Menghitung interpolasi kuadratik P(x) = ax² + bx + c.

    Parameter:
        x0, y0 : Titik pertama
        x1, y1 : Titik kedua
        x2, y2 : Titik ketiga
        x_cari : Nilai x yang ingin diinterpolasi

    Return:
        dict berisi a, b, c, persamaan, hasil, langkah, grafik base64
    """
    # Validasi: x harus berbeda
    if len({x0, x1, x2}) < 3:
        raise ValueError("Ketiga nilai x harus berbeda satu sama lain")

    # ── Susun sistem persamaan A·[a,b,c]ᵀ = Y ───────
    # Dari 3 titik → 3 persamaan:
    #   ax0² + bx0 + c = y0
    #   ax1² + bx1 + c = y1
    #   ax2² + bx2 + c = y2

    A = np.array([
        [x0**2, x0, 1],
        [x1**2, x1, 1],
        [x2**2, x2, 1]
    ], dtype=float)

    Y = np.array([y0, y1, y2], dtype=float)

    # Cek apakah matriks bisa diselesaikan (tidak singular)
    if abs(np.linalg.det(A)) < 1e-12:
        raise ValueError("Titik-titik data menghasilkan matriks singular. "
                         "Pastikan ketiga titik tidak segaris horizontal.")

    # Selesaikan sistem persamaan → [a, b, c]
    koef = np.linalg.solve(A, Y)
    a, b, c = koef

    # Hitung nilai interpolasi Kuadratik
    hasil = a * x_cari**2 + b * x_cari + c

    # ── Susun persamaan sebagai string ───────────────
    def fmt(val):
        return f"{val:+.4f}".replace('+', '+').replace('+-', '-')

    persamaan = (
        f"P(x) = {a:.4f}x²"
        f" {'+' if b >= 0 else '-'} {abs(b):.4f}x"
        f" {'+' if c >= 0 else '-'} {abs(c):.4f}"
    )

    # ── Langkah-langkah perhitungan ──────────────────
    det_A = np.linalg.det(A)
    langkah = [
        "Susun sistem persamaan linear 3×3:",
        f"  ({x0})²a + ({x0})b + c = {y0}  →  {x0**2}a + {x0}b + c = {y0}",
        f"  ({x1})²a + ({x1})b + c = {y1}  →  {x1**2}a + {x1}b + c = {y1}",
        f"  ({x2})²a + ({x2})b + c = {y2}  →  {x2**2}a + {x2}b + c = {y2}",
        f"det(A) = {det_A:.4f}  → matriks invertible ✓",
        "Selesaikan dengan eliminasi Gauss / np.linalg.solve:",
        f"  a = {a:.6f}",
        f"  b = {b:.6f}",
        f"  c = {c:.6f}",
        f"Persamaan: {persamaan}",
        f"P({x_cari}) = {a:.4f}×({x_cari})² {fmt(b)}×({x_cari}) {fmt(c)}",
        f"P({x_cari}) ≈ {hasil:.6f}",
    ]

    # ── Buat grafik ──────────────────────────────────
    grafik = buat_grafik_kuadratik(
        x0, y0, x1, y1, x2, y2, x_cari, hasil, a, b, c)

    return {
        'a'          : round(float(a), 6),
        'b'          : round(float(b), 6),
        'c'          : round(float(c), 6),
        'persamaan'  : persamaan,
        'hasil'      : round(float(hasil), 6),
        'x_cari'     : x_cari,
        'langkah'    : langkah,
        'grafik'     : grafik,
        'titik'      : [
            {'x': x0, 'y': y0},
            {'x': x1, 'y': y1},
            {'x': x2, 'y': y2},
        ]
    }


def buat_grafik_kuadratik(x0, y0, x1, y1, x2, y2,
                           x_cari, y_hasil, a, b, c) -> str:
    """Membuat grafik parabola interpolasi."""

    xs = sorted([x0, x1, x2])
    margin = max((xs[-1] - xs[0]) * 0.4, 1.0)
    x_min = xs[0] - margin
    x_max = xs[-1] + margin

    x_plot = np.linspace(x_min, x_max, 400)
    y_plot = a * x_plot**2 + b * x_plot + c

    fig, ax = plt.subplots(figsize=(10, 5.5), facecolor='#0d1117')
    ax.set_facecolor('#0d1117')

    # Kurva parabola
    ax.plot(x_plot, y_plot, color='#a78bfa', linewidth=2.5,
            label=f'P(x) = {a:.3f}x² {b:+.3f}x {c:+.3f}', zorder=3)

    # Titik data
    ax.scatter([x0, x1, x2], [y0, y1, y2],
               color='#f59e0b', s=90, zorder=5, label='Titik data', edgecolors='white', linewidth=0.8)

    # Titik interpolasi
    ax.scatter([x_cari], [y_hasil], color='#34d399', s=120, zorder=6,
               marker='*', label=f'P({x_cari}) ≈ {y_hasil:.4f}', edgecolors='white', linewidth=0.8)

    # Garis putus ke titik hasil
    ax.plot([x_cari, x_cari], [min(y_plot.min(), 0), y_hasil],
            color='#34d399', linewidth=1.2, linestyle='--', alpha=0.6)

    # Label titik data
    for xi, yi, label in [(x0, y0, '(x₀,y₀)'), (x1, y1, '(x₁,y₁)'), (x2, y2, '(x₂,y₂)')]:
        ax.annotate(f'{label}\n({xi},{yi})', (xi, yi),
                    textcoords='offset points', xytext=(8, 8),
                    color='#fbbf24', fontsize=8, alpha=0.9)

    ax.axhline(0, color='#374151', linewidth=1)
    ax.set_xlabel('x', color='#9ca3af', fontsize=12)
    ax.set_ylabel('P(x)', color='#9ca3af', fontsize=12)
    ax.set_title('Interpolasi Kuadratik  P(x) = ax² + bx + c',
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
