// What is particular to Tabler: where its rules go, its stylesheet and licence.
export const NOTICES = [
  { name: 'Tabler', dir: '@tabler/core', used: 'The stylesheet', file: 'licences/tabler.txt' },
  { name: 'Bootstrap', dir: 'bootstrap', used: 'A part of the stylesheet of Tabler' },
];

export const map = {
  light: ['[data-bs-theme=light]', '[data-theme=light]'],
  dark: ['[data-bs-theme=dark]', '[data-theme=dark]', '.theme-dark'],
  alias: { '.active > .page-link': '.x-current' },
  map: {
    '.btn': '.btn',
    '.btn-primary': '.btn-primary',
    '.btn-outline-secondary': '.-button',
    '.btn-danger': '.btn-danger',
    '.form-control': ['.-input', '.-textarea'],
    '.form-select': '.-select',
    '.form-check-input': '.-check',
    '.form-label': ['.-label', '.-side-label', 'form.form label'],
    '.is-invalid': '.-invalid',
    '.table': '.table',
    '.card': ['.-card', '.modal-content', '.tab-content'],
    '.alert': '.-login-error',
    '.alert-danger': '.-login-error',
    '.dropdown-menu': '.dropdown-menu',
    '.dropdown-item': '.-menu-item',
    '.pagination': ['.pagination', '.pager'],
    '.page-link': '.-page',
    '.x-current': '.-page-active',
    '.breadcrumb': '.breadcrumb',
  },
  // Parts that REST framework does not have, or arranges itself
  skip: /\.form-check |\.was-validated|\.input-group|\.btn-group|\.alert-dismissible|\.card >|\.card \.card|:first-child|:last-child/,
};

export function sheets(read) {
  const { version } = JSON.parse(read('@tabler/core/package.json'));
  return [{ name: 'tabler', title: `Tabler ${version}`, source: read('@tabler/core/dist/css/tabler.css') }];
}
