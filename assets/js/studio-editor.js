(function () {
  'use strict';

  const body = document.querySelector('textarea[name="body"]');
  const toolbar = document.querySelector('.editor-tools');
  if (!body || !toolbar) return;

  const headline = document.querySelector('input[name="title"]');
  const slug = document.querySelector('input[name="slug"]');
  if (slug && headline && !slug.value && !slug.readOnly) {
    let automatic = true;
    slug.addEventListener('input', () => { automatic = slug.value === ''; });
    headline.addEventListener('input', () => {
      if (!automatic) return;
      slug.value = headline.value.normalize('NFKD').toLowerCase().replace(/[\u0300-\u036f]/g, '')
        .replace(/[^a-z0-9]+/g, '-').replace(/^-/, '').slice(0, slug.maxLength).replace(/-$/, '');
    });
  }

  const formatting = {
    heading: text => '\n\n## ' + (text || 'Heading') + '\n\n',
    bold: text => '**' + (text || 'bold text') + '**',
    italic: text => '*' + (text || 'italic text') + '*',
    list: text => '\n\n' + (text || 'List item').split('\n').map(line => '- ' + line).join('\n') + '\n\n',
    ordered: text => '\n\n' + (text || 'List item').split('\n').map((line, index) => (index + 1) + '. ' + line).join('\n') + '\n\n',
    link: text => '[' + (text || 'Link label') + '](https://example.com/)',
    image: text => '![' + (text || 'Describe the image') + '](https://example.com/image.webp)',
    quote: text => '\n\n' + (text || 'Quotation').split('\n').map(line => '> ' + line).join('\n') + '\n\n',
    code: text => '\n\n```\n' + (text || 'Code') + '\n```\n\n',
    table: () => '\n\n| Heading | Heading |\n| --- | --- |\n| Cell | Cell |\n\n'
  };

  toolbar.hidden = false;
  toolbar.addEventListener('click', event => {
    const format = event.target.dataset.format;
    if (!Object.hasOwn(formatting, format)) return;
    const start = body.selectionStart;
    const end = body.selectionEnd;
    const replacement = formatting[format](body.value.slice(start, end));
    body.focus();
    if (body.value.length - (end - start) + replacement.length <= body.maxLength) {
      body.setRangeText(replacement, start, end, 'select');
      body.dispatchEvent(new Event('input', {bubbles: true}));
    }
  });
}());
