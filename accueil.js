const lightbox = document.getElementById('lightbox');
if (typeof lightbox?.showModal === 'function') {
  const largeImage = document.getElementById('lightbox-img');
  const caption = document.getElementById('lightbox-caption');
  for (const link of document.querySelectorAll('a.zoom')) {
    link.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      largeImage.src = link.href;
      largeImage.alt = link.querySelector('img').alt;
      caption.textContent = link.dataset.caption;
      lightbox.showModal();
      document.documentElement.classList.add('zoom-open');
    });
  }
  lightbox.addEventListener('close', () => {
    document.documentElement.classList.remove('zoom-open');
    largeImage.removeAttribute('src');
  });
  lightbox.querySelector('button').addEventListener('click', () => lightbox.close());
  lightbox.addEventListener('click', event => {
    if (event.target !== lightbox) return;
    const bounds = lightbox.getBoundingClientRect();
    if (event.clientX < bounds.left || event.clientX > bounds.right ||
        event.clientY < bounds.top || event.clientY > bounds.bottom) lightbox.close();
  });
}
