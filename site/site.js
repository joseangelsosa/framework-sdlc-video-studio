const viewer = document.querySelector('#viewer');
if (viewer) {
  document.querySelectorAll('[data-image]').forEach(button => button.addEventListener('click', () => {
    const image = document.querySelector('#viewer-image');
    image.src = button.dataset.image;
    image.alt = button.dataset.caption;
    document.querySelector('#viewer-caption').textContent = button.dataset.caption;
    viewer.showModal();
  }));
  document.querySelector('#close-viewer').addEventListener('click', () => viewer.close());
  viewer.addEventListener('click', event => { if (event.target === viewer) viewer.close(); });
}
document.querySelectorAll('.copy').forEach(button => button.addEventListener('click', async () => {
  const text = button.parentElement.querySelector('code').textContent;
  try {
    await navigator.clipboard.writeText(text);
    button.textContent = 'Copiado';
  } catch {
    const range = document.createRange();
    range.selectNodeContents(button.parentElement.querySelector('code'));
    const selection = window.getSelection();
    selection.removeAllRanges(); selection.addRange(range);
    button.textContent = 'Texto seleccionado';
  }
  setTimeout(() => { button.textContent = 'Copiar comando'; }, 2500);
}));
