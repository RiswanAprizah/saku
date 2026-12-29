// Minta konfirmasi sebelum mengirim formulir yang punya atribut data-confirm (misalnya tombol hapus).
document.addEventListener("submit", (event) => {
  const message = event.target.dataset.confirm;
  if (message && !confirm(message)) event.preventDefault();
});
