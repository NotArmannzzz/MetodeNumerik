/**
 * NumeriX — main.js
 * Utilitas JavaScript global untuk semua halaman
 */

// ── Highlight sidebar item aktif berdasarkan URL ───────
document.addEventListener('DOMContentLoaded', () => {
  // Animasi masuk halaman
  document.body.style.opacity = '0';
  document.body.style.transition = 'opacity .3s ease';
  requestAnimationFrame(() => {
    document.body.style.opacity = '1';
  });

  // Tambahkan efek ripple pada tombol hitung
  document.querySelectorAll('.btn-hitung').forEach(btn => {
    btn.addEventListener('click', function(e) {
      const ripple = document.createElement('span');
      ripple.style.cssText = `
        position:absolute; border-radius:50%;
        background:rgba(255,255,255,.2);
        transform:scale(0); animation:ripple .5s linear;
        width:80px; height:80px;
        left:${e.offsetX - 40}px; top:${e.offsetY - 40}px;
      `;
      this.style.position = 'relative';
      this.style.overflow = 'hidden';
      this.appendChild(ripple);
      setTimeout(() => ripple.remove(), 600);
    });
  });

  // Tooltip Bootstrap
  const tooltipEls = document.querySelectorAll('[data-bs-toggle="tooltip"]');
  tooltipEls.forEach(el => new bootstrap.Tooltip(el));
});

// Tambahkan CSS animasi ripple secara dinamis
const style = document.createElement('style');
style.textContent = `@keyframes ripple { to { transform:scale(4); opacity:0; } }`;
document.head.appendChild(style);

/**
 * Format angka dengan koma ribuan dan desimal yang rapi
 */
function formatAngka(val, desimal = 6) {
  if (typeof val !== 'number') return val;
  return val.toLocaleString('id-ID', {
    minimumFractionDigits: 0,
    maximumFractionDigits: desimal
  });
}

/**
 * Salin teks ke clipboard (digunakan pada hasil)
 */
function salinTeks(teks) {
  navigator.clipboard.writeText(teks).then(() => {
    showToast('Disalin ke clipboard!');
  });
}

/**
 * Toast notification mini
 */
function showToast(pesan, tipe = 'success') {
  const toast = document.createElement('div');
  const warna = tipe === 'success' ? '#10b981' : '#ef4444';
  toast.style.cssText = `
    position:fixed; bottom:24px; right:24px;
    background:${warna}; color:#fff;
    padding:10px 20px; border-radius:8px;
    font-size:.88rem; font-weight:600;
    z-index:9999; animation:slideIn .3s ease;
    box-shadow: 0 8px 24px rgba(0,0,0,.4);
  `;
  toast.textContent = pesan;
  document.body.appendChild(toast);
  setTimeout(() => {
    toast.style.animation = 'slideOut .3s ease forwards';
    setTimeout(() => toast.remove(), 300);
  }, 2500);
}

// Animasi toast
const toastStyle = document.createElement('style');
toastStyle.textContent = `
  @keyframes slideIn  { from { transform:translateY(20px); opacity:0; } to { transform:translateY(0); opacity:1; } }
  @keyframes slideOut { to   { transform:translateY(20px); opacity:0; } }
`;
document.head.appendChild(toastStyle);
