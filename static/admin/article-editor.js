const articleField = '[aria-label="markdown field"]';

// Decap's switch handles mode changes, but its visible labels are separate spans.
document.addEventListener('click', (event) => {
  const label = event.target.closest('[class*="ToolbarToggleLabel"]');
  const toggle = label?.parentElement.querySelector('[role="switch"]');
  const field = label?.closest(articleField);
  if (!field || !toggle) return;

  const rawRequested = label === toggle.nextElementSibling;
  if (rawRequested !== Boolean(field.querySelector('.cms-editor-raw'))) toggle.click();
});

function normalizeArticleClipboard(html) {
  const doc = new DOMParser().parseFromString(html, 'text/html');
  const markTags = {
    B: 'strong', STRONG: 'strong', I: 'em', EM: 'em', U: 'u',
    S: 's', DEL: 'del', CODE: 'code',
  };

  // Slate's HTML importer expects marks on text leaves. Clipboard HTML can
  // apply them around links or entire blocks, which breaks serialization.
  for (const element of doc.body.querySelectorAll('b, strong, i, em, u, s, del, code, span[style]')) {
    const { fontWeight, fontStyle } = element.style;
    const tags = [element.tagName === 'B' && fontWeight === 'normal'
      ? null : markTags[element.tagName]];
    if (fontWeight === 'bold' || Number(fontWeight) >= 600) tags.push('strong');
    if (fontStyle === 'italic') tags.push('em');
    const marks = [...new Set(tags.filter(Boolean))];
    if (!marks.length || element.closest('pre')) continue;

    const walker = doc.createTreeWalker(element, NodeFilter.SHOW_TEXT);
    const textNodes = [];
    while (walker.nextNode()) textNodes.push(walker.currentNode);
    for (const text of textNodes) {
      if (!text.data.trim()) continue;
      let marked = doc.createTextNode(text.data);
      for (const tag of marks) {
        const wrapper = doc.createElement(tag);
        wrapper.append(marked);
        marked = wrapper;
      }
      text.replaceWith(marked);
    }
    element.replaceWith(...element.childNodes);
  }

  // Browser and document clipboards commonly use divs for paragraphs.
  const block = 'address, article, aside, blockquote, div, h1, h2, h3, h4, h5, h6, hr, ol, p, pre, section, table, ul';
  for (const div of doc.body.querySelectorAll('div')) {
    if (div.querySelector(block)) continue;
    const paragraph = doc.createElement('p');
    paragraph.append(...div.childNodes);
    div.replaceWith(paragraph);
  }
  return doc.body.innerHTML;
}

function normalizeArticlePaste(event) {
  if (!event.target.closest(`${articleField} .cms-editor-visual [data-slate-editor]`)) return;

  const property = event.type === 'paste' ? 'clipboardData' : 'dataTransfer';
  const clipboard = event[property];
  const html = clipboard?.getData('text/html');
  if (!html || clipboard.getData('application/x-slate-fragment')) return;

  const normalized = normalizeArticleClipboard(html);
  const data = new DataTransfer();
  data.setData('text/plain', clipboard.getData('text/plain'));
  if (normalized.trim()) data.setData('text/html', normalized);
  // Leave insertion, undo, sanitization and field updates to Decap.
  Object.defineProperty(event, property, { value: data });
}

document.addEventListener('paste', normalizeArticlePaste, true);
document.addEventListener('beforeinput', (event) => {
  if (event.inputType === 'insertFromPaste') normalizeArticlePaste(event);
}, true);
