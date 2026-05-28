import numpy as np
import matplotlib
matplotlib.use('Agg')  # Backend non-interaktif untuk server
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from io import BytesIO
import base64
import sympy as sp


def evaluasi_fungsi(fungsi_str: str, x_val: float) -> float:
    """
    Mengevaluasi fungsi matematika string pada nilai x tertentu.
    Menggunakan sympy untuk parsing aman.
    """
    x = sp.Symbol('x')
    try:
        expr = sp.sympify(fungsi_str)
        return float(expr.subs(x, x_val))
    except Exception:
        raise ValueError(f"Fungsi tidak valid: '{fungsi_str}'. Contoh: x**2 + 2*x + 1")


def hitung_trapezoid(fungsi: str, a: float, b: float, n: int) -> dict:
    """
    Menghitung integral fungsi menggunakan metode Trapezoida Komposit.

    Parameter:
        fungsi : string fungsi, misal 'x**2 + 1'
        a      : batas bawah integral
        b      : batas atas integral
        n      : jumlah interval (subinterval)

    Return:
        dict berisi hasil integral, tabel, langkah, dan grafik base64
    """
    # Validasi input
    if n < 1:
        raise ValueError("Jumlah interval harus ≥ 1")
    if a >= b:
        raise ValueError("Batas bawah harus lebih kecil dari batas atas")
    if n > 1000:
        raise ValueError("Jumlah interval terlalu besar (maks 1000)")

    # ── Hitung nilai x dan f(x) ──────────────────────
    h = (b - a) / n
    x_vals = [a + i * h for i in range(n + 1)]
    f_vals = [evaluasi_fungsi(fungsi, xi) for xi in x_vals]

    # ── Terapkan rumus trapezoida ────────────────────
    # I ≈ (h/2) * [f(x0) + 2*Σf(xi) + f(xn)]
    sigma_tengah = sum(f_vals[1:-1])  # Jumlah f(xi) untuk i = 1..n-1
    integral = (h / 2) * (f_vals[0] + 2 * sigma_tengah + f_vals[-1])

    # ── Buat tabel data ──────────────────────────────
    tabel = []
    for i, (xi, fi) in enumerate(zip(x_vals, f_vals)):
        koef = 1 if (i == 0 or i == n) else 2
        tabel.append({
            'i'    : i,
            'x'    : round(xi, 6),
            'f_x'  : round(fi, 6),
            'koef' : koef,
            'koef_fx': round(koef * fi, 6)
        })

    # ── Susun langkah perhitungan ────────────────────
    langkah = [
        f"h = (b - a) / n = ({b} - {a}) / {n} = {round(h, 6)}",
        f"f(x₀) = f({round(x_vals[0],4)}) = {round(f_vals[0], 6)}",
        f"f(xₙ) = f({round(x_vals[-1],4)}) = {round(f_vals[-1], 6)}",
        f"Σ f(xᵢ) tengah (i=1..{n-1}) = {round(sigma_tengah, 6)}",
        f"I = (h/2) × [f(x₀) + 2×Σf(xᵢ) + f(xₙ)]",
        f"I = ({round(h,6)}/2) × [{round(f_vals[0],6)} + 2×{round(sigma_tengah,6)} + {round(f_vals[-1],6)}]",
        f"I ≈ {round(integral, 8)}"
    ]

    # ── Buat grafik ──────────────────────────────────
    grafik_b64 = buat_grafik_trapezoid(fungsi, a, b, n, x_vals, f_vals)

    return {
        'integral'      : round(integral, 8),
        'h'             : round(h, 6),
        'n'             : n,
        'tabel'         : tabel,
        'langkah'       : langkah,
        'grafik'        : grafik_b64,
        'fungsi'        : fungsi,
        'batas_bawah'   : a,
        'batas_atas'    : b,
    }


def buat_grafik_trapezoid(fungsi: str, a: float, b: float, n: int,
                           x_vals: list, f_vals: list) -> str:
    """Membuat grafik kurva dan trapezoida, dikembalikan sebagai string base64."""

    fig, ax = plt.subplots(figsize=(10, 5.5), facecolor='#0d1117')
    ax.set_facecolor('#0d1117')

    # Kurva halus untuk referensi
    x_halus = np.linspace(a - 0.05*(b-a), b + 0.05*(b-a), 500)
    y_halus = np.array([evaluasi_fungsi(fungsi, xi) for xi in x_halus])

    # Gambar area trapezoida
    for i in range(n):
        xs = [x_vals[i], x_vals[i], x_vals[i+1], x_vals[i+1]]
        ys = [0, f_vals[i], f_vals[i+1], 0]
        ax.fill(xs, ys, alpha=0.25, color='#3b82f6')
        ax.plot([x_vals[i], x_vals[i+1]], [f_vals[i], f_vals[i+1]],
                color='#60a5fa', linewidth=1.2, alpha=0.8)

    # Garis vertikal trapezoid
    for xi, fi in zip(x_vals, f_vals):
        ax.plot([xi, xi], [0, fi], color='#60a5fa', linewidth=0.8, alpha=0.5)

    # Kurva asli
    ax.plot(x_halus, y_halus, color='#f59e0b', linewidth=2.5,
            label=f'f(x) = {fungsi}', zorder=5)

    # Titik-titik sampel
    ax.scatter(x_vals, f_vals, color='#f59e0b', s=40, zorder=6)

    # Garis sumbu
    ax.axhline(0, color='#374151', linewidth=1)
    ax.axvline(a, color='#6b7280', linewidth=1, linestyle='--', alpha=0.7)
    ax.axvline(b, color='#6b7280', linewidth=1, linestyle='--', alpha=0.7)

    # Label
    ax.set_xlabel('x', color='#9ca3af', fontsize=12)
    ax.set_ylabel('f(x)', color='#9ca3af', fontsize=12)
    ax.set_title(f'Integrasi Trapezoida  |  n={n}  |  [a={a}, b={b}]',
                 color='#f3f4f6', fontsize=13, pad=12)
    ax.legend(facecolor='#1f2937', edgecolor='#374151',
              labelcolor='#d1d5db', fontsize=10)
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
