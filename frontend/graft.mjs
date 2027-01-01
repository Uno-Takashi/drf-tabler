// Moves the rules of a component library to the class names of Django REST framework, with the map in kit.mjs:
// `.btn[data-variant="outline"]:hover` becomes `.btn-outline-secondary:hover`.
import { Features, transform } from 'lightningcss';
import postcss from 'postcss';
import parser from 'postcss-selector-parser';
import { NAMES } from './names.mjs';

const scheme = (content) => `:where(:has(> head > meta[name="color-scheme"][content="${content}"]))`;
const DARK = `:root${scheme('dark')}`;
const SYSTEM = `:root${scheme('light dark')}`;
const LIGHT = ':root';

// Elements that REST framework writes, or a description, a renderer or a project
const ELEMENTS = new Set(
  ('html head body a abbr b br button caption code dd div dl dt em fieldset footer form h1 h2 h3 h4 h5 h6 header hr i ' +
    'img input kbd label legend li nav ol optgroup option p path pre samp select small span strong sub sup svg table ' +
    'tbody td textarea tfoot th thead tr ul').split(' '),
);
const NATIVE_ATTRIBUTES =
  /^(type|disabled|readonly|required|multiple|size|open|checked|hidden|dir|href|class|role|title|aria-[a-z]+)$/;

// `[data-x='a']` and `[data-x="a"]` are the same.
function keyOf(node) {
  if (node.type === 'class') return `.${node.value}`;
  if (node.type === 'tag') return node.value.toLowerCase();
  if (node.type === 'attribute')
    return node.operator ? `[${node.attribute}${node.operator}${node.value}]` : `[${node.attribute}]`;
  return node.toString().trim();
}

const readMap = (map) =>
  new Map(Object.entries(map).map(([from, to]) => [keyOf(parser().astSync(from).first.first), [to].flat()]));

// What takes the place of a class, an attribute or an element, with the same weight.
function replacement(targets, isElement) {
  if (targets.length === 1 && !isElement && /^\.[\w-]+$/.test(targets[0])) return targets[0];
  return `:where(${targets.join(', ')})${isElement ? ':not(_)' : ':not(._)'}`;
}

// The new text of a selector, or undefined.
function rewrite(selector, map, seen) {
  let text = '';
  for (const node of selector.nodes) {
    const key = keyOf(node);
    if (map.has(key)) {
      const targets = map.get(key);
      seen.add(key);
      if (!targets.length) return undefined;
      // An element name has to be the first in a compound, where `:where()` may stand as well.
      text += replacement(targets, node.type === 'tag');
    } else if (node.type === 'class') return undefined;
    else if (node.type === 'tag') {
      if (!ELEMENTS.has(key)) return undefined;
      text += key;
    } else if (node.type === 'attribute') {
      if (!NATIVE_ATTRIBUTES.test(node.attribute)) return undefined;
      text += node.toString().trim();
    } else if (node.type === 'pseudo' && [DARK, SYSTEM].includes(`:root${node}`)) text += node;
    else if (node.type === 'pseudo' && node.nodes.length && !/^:(:|nth-|dir|lang)/.test(node.value)) {
      const kept = node.nodes.map((inner) => rewrite(inner, map, seen)).filter((inner) => inner !== undefined);
      if (kept.length) text += `${node.value}(${kept.join(', ')})`;
      // `:not(something that no page has)` is always true.
      else if (node.value !== ':not') return undefined;
      else if (/(^|[\s>+~])$/.test(text)) text += '*';
    } else if (node.type === 'pseudo' && node.value === ':host') return undefined;
    else if (node.type === 'combinator') text += node.value.trim() ? ` ${node.value.trim()} ` : ' ';
    else if (node.type !== 'comment') text += node.toString().trim();
  }
  return text.trim();
}

const isKeyframe = (rule) => rule.parent.type === 'atrule' && rule.parent.name.endsWith('keyframes');

function removeEmpty(sheet) {
  for (let found = true; found; ) {
    found = false;
    sheet.walk((node) => {
      if (node.nodes && !node.nodes.some(({ type }) => type !== 'comment')) found = Boolean(node.remove());
    });
  }
}

// `.dark .card` for a page that is dark, and once more for a dark system.
function followScheme(sheet, dark, light) {
  sheet.walkAtRules('media', (media) => {
    if (/^\(prefers-color-scheme:\s*(light|dark)\)$/.test(media.params)) media.remove();
  });
  const swap = (text, names, to) => names.reduce((result, name) => result.replaceAll(name, to), text);
  sheet.walkRules((rule) => {
    if (isKeyframe(rule)) return;
    rule.selector = swap(rule.selector, light, LIGHT);
    const isDark = (selector) => dark.some((name) => selector.includes(name));
    const only = rule.selectors.filter(isDark);
    if (!only.length) return;
    const both = rule.selectors.filter((selector) => !isDark(selector));
    const system = postcss.atRule({ name: 'media', params: '(prefers-color-scheme: dark)' });
    system.append(rule.clone({ selectors: only.map((selector) => swap(selector, dark, SYSTEM)) }));
    rule.after(system);
    if (both.length) rule.before(rule.clone({ selectors: both }));
    rule.selectors = only.map((selector) => swap(selector, dark, DARK));
  });
}

// `alias`: selectors with a combinator, such as `.dialog > *`, that get a name for the map.
export function graft({ source, map: entries, alias = {}, dark = [], light = [], skip }) {
  const flat = transform({
    filename: 'library.css',
    code: Buffer.from(source),
    include: Features.Nesting,
    errorRecovery: true,
  }).code.toString();
  const sheet = postcss.parse(flat);
  const map = readMap(entries);
  const seen = new Set();
  sheet.walkComments((node) => node.remove());
  sheet.walkAtRules(/^(font-face|charset|import)$/, (node) => node.remove());
  sheet.walkRules((rule) => {
    if (isKeyframe(rule)) return;
    for (const [from, to] of Object.entries(alias)) rule.selector = rule.selector.replaceAll(from, to);
  });
  followScheme(sheet, dark, light);
  // Rules for bare elements, such as a reset, stand below the frame, and those for components above it.
  const base = sheet.clone();
  const keep = (tree, isWanted) => {
    tree.walkRules((rule) => {
      if (isKeyframe(rule)) return;
      const selectors = parser()
        .astSync(rule.selector)
        .nodes.filter((selector) => !skip?.test(selector.toString().trim()))
        .map((selector) => {
          const used = new Set();
          const text = rewrite(selector, map, used);
          if (text !== undefined) used.forEach((key) => seen.add(key));
          return text !== undefined && isWanted(used.size > 0) ? text : undefined;
        })
        .filter((text) => text !== undefined);
      if (selectors.length) rule.selectors = [...new Set(selectors)];
      else rule.remove();
    });
    removeEmpty(tree);
    return tree.toString();
  };
  const components = keep(sheet, (isMapped) => isMapped);
  base.walkAtRules(/^(keyframes|property|-webkit-keyframes)$/, (node) => node.remove());
  const elements = keep(base, (isMapped) => !isMapped);
  return { base: elements, css: components, unused: [...map].filter(([key, to]) => to.length && !seen.has(key)).map(([key]) => key) };
}

// Rules for a dark page in the theme's own files are written as `@dark { ... }`.
export function own(css) {
  const sheet = postcss.parse(css);
  sheet.walkAtRules('dark', (block) => {
    const rules = (root) =>
      block.nodes.filter(({ type }) => type === 'rule').map((rule) =>
        rule.clone({
          selectors: rule.selectors.map((selector) => (selector === ':root' ? root : `${root} ${selector}`)),
        }),
      );
    const system = postcss.atRule({ name: 'media', params: '(prefers-color-scheme: dark)' });
    system.append(rules(SYSTEM));
    block.replaceWith(...rules(DARK), system);
  });
  return sheet.toString();
}

// The names of names.mjs become the class names of REST framework.
function expandNames(sheet) {
  sheet.walkRules((rule) => {
    if (isKeyframe(rule) || !/\.-[a-z]/.test(rule.selector)) return;
    rule.selector = parser((root) => {
      root.walkClasses((node) => {
        if (!node.value.startsWith('-')) return;
        if (!NAMES[node.value]) throw new Error(`names.mjs does not have ${node.value}, for ${rule.selector}`);
        node.replaceWith(parser().astSync(replacement(NAMES[node.value], false)).first.clone());
      });
    }).processSync(rule.selector);
  });
}

// Variables, properties and animations that nothing reads
function dropUnread(sheet) {
  for (let found = true; found; ) {
    found = false;
    const names = new Set();
    sheet.walkDecls(({ value }) => (value.match(/--[\w-]+/g) ?? []).forEach((name) => names.add(name)));
    sheet.walkDecls(/^--/, (node) => {
      if (!names.has(node.prop)) found = Boolean(node.remove());
    });
    sheet.walkAtRules('property', (node) => {
      if (!names.has(node.params)) found = Boolean(node.remove());
    });
    removeEmpty(sheet);
  }
  let animated = '';
  sheet.walkDecls(/^(animation|animation-name|--.*)$/, ({ value }) => (animated += ` ${value}`));
  sheet.walkAtRules(/keyframes$/, (node) => {
    if (!animated.includes(node.params)) node.remove();
  });
}

// The library's elements, the frame, its components and the theme in layers of this order
export function assemble({ base, frame, library, theme, fonts = '' }) {
  const sheet = postcss.parse(
    `@layer base, frame, kit, theme;\n${fonts}\n@layer base {\n${base}\n}\n@layer frame {\n${own(frame)}\n}\n@layer kit {\n${library}\n}\n@layer theme {\n${own(theme)}\n}`,
  );
  sheet.walkAtRules('property', (node) => {
    if (node.parent !== sheet) sheet.append(node);
  });
  expandNames(sheet);
  dropUnread(sheet);
  return transform({ filename: 'theme.css', code: Buffer.from(sheet.toString()), minify: true }).code.toString();
}
