from flask import Flask, render_template, request, jsonify
from utils.trapezoid import hitung_trapezoid
from utils.quadratic import hitung_interpolasi_kuadratik
from utils.regression import hitung_regresi_linier

# Inisialisasi aplikasi Flask
app = Flask(__name__)
app.secret_key = 'numerical_methods_2024'

# ─────────────────────────────────────────────
# HALAMAN UTAMA
# ─────────────────────────────────────────────

@app.route('/')
def index():
    """Halaman utama dengan menu pilihan metode."""
    return render_template('index.html')

# ─────────────────────────────────────────────
# HALAMAN ABOUT
# ─────────────────────────────────────────────

@app.route('/about')
def about():
    """Halaman informasi tentang aplikasi."""
    return render_template('about.html')

# ─────────────────────────────────────────────
# INTEGRASI TRAPEZOIDA
# ─────────────────────────────────────────────

@app.route('/trapezoid', methods=['GET'])
def trapezoid_page():
    """Halaman form Integrasi Trapezoida."""
    return render_template('trapezoid.html')

@app.route('/api/trapezoid', methods=['POST'])
def trapezoid_api():
    """
    API endpoint untuk menghitung Integrasi Trapezoida.
    Input JSON: { fungsi, batas_bawah, batas_atas, n_interval }
    Output JSON: { hasil, tabel, grafik_b64, langkah }
    """
    data = request.get_json()
    try:
        hasil = hitung_trapezoid(
            fungsi    = data['fungsi'],
            a         = float(data['batas_bawah']),
            b         = float(data['batas_atas']),
            n         = int(data['n_interval'])
        )
        return jsonify({'status': 'ok', 'data': hasil})
    except Exception as e:
        return jsonify({'status': 'error', 'pesan': str(e)}), 400

# ─────────────────────────────────────────────
# INTERPOLASI KUADRATIK
# ─────────────────────────────────────────────

@app.route('/quadratic', methods=['GET'])
def quadratic_page():
    """Halaman form Interpolasi Kuadratik."""
    return render_template('quadratic.html')

@app.route('/api/quadratic', methods=['POST'])
def quadratic_api():
    """
    API endpoint untuk Interpolasi Kuadratik.
    Input JSON: { x0,y0, x1,y1, x2,y2, x_cari }
    Output JSON: { a, b, c, persamaan, hasil, grafik_b64, langkah }
    """
    data = request.get_json()
    try:
        hasil = hitung_interpolasi_kuadratik(
            x0     = float(data['x0']), y0 = float(data['y0']),
            x1     = float(data['x1']), y1 = float(data['y1']),
            x2     = float(data['x2']), y2 = float(data['y2']),
            x_cari = float(data['x_cari'])
        )
        return jsonify({'status': 'ok', 'data': hasil})
    except Exception as e:
        return jsonify({'status': 'error', 'pesan': str(e)}), 400

# ─────────────────────────────────────────────
# REGRESI LINIER
# ─────────────────────────────────────────────

@app.route('/regression', methods=['GET'])
def regression_page():
    """Halaman form Regresi Linier."""
    return render_template('regression.html')

@app.route('/api/regression', methods=['POST'])
def regression_api():
    """
    API endpoint untuk Regresi Linier.
    Input JSON: { data_x: [...], data_y: [...], x_prediksi }
    Output JSON: { a, b, persamaan, r2, grafik_b64, tabel }
    """
    data = request.get_json()
    try:
        hasil = hitung_regresi_linier(
            data_x     = [float(v) for v in data['data_x']],
            data_y     = [float(v) for v in data['data_y']],
            x_prediksi = float(data['x_prediksi']) if data.get('x_prediksi') else None
        )
        return jsonify({'status': 'ok', 'data': hasil})
    except Exception as e:
        return jsonify({'status': 'error', 'pesan': str(e)}), 400

# ─────────────────────────────────────────────
# JALANKAN SERVER
# ─────────────────────────────────────────────

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
