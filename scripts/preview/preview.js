// The bar of the preview: it remembers the choices and says that nothing is sent.
(() => {
  const apply = {
    scheme: (value) => {
      if (value) document.documentElement.dataset.scheme = value;
      else delete document.documentElement.dataset.scheme;
    },
    style: (value) => {
      const link = document.querySelector('link[href*="/css/"]');
      if (value) link.href = link.href.replace(/[^/]+\.css$/, `${value}.css`);
    },
  };
  const storage = {
    get: (name) => {
      try {
        return localStorage.getItem(`drf-tabler-${name}`) ?? '';
      } catch {
        return '';
      }
    },
    set: (name, value) => {
      try {
        localStorage.setItem(`drf-tabler-${name}`, value);
      } catch {
      }
    },
  };
  for (const select of document.querySelectorAll('[data-preview]')) {
    const { preview: name } = select.dataset;
    const saved = storage.get(name);
    if (saved) select.value = saved;
    apply[name](saved);
    select.addEventListener('change', () => {
      storage.set(name, select.value);
      apply[name](select.value);
    });
  }
  document.addEventListener(
    'submit',
    (event) => {
      event.preventDefault();
      document.querySelector('.preview-bar output').hidden = false;
    },
    true,
  );
})();
