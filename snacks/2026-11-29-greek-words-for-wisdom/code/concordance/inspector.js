(() => {
  const report = document.getElementById('kwic-inspector');
  const picker = document.getElementById('kwic-word-picker');
  const words = [...report.querySelectorAll('.kwic-word')];
  const originalOrder = new Map([...report.querySelectorAll('table')]
    .map(table => [table, [...table.querySelectorAll('tbody > tr')]]));
  const contextMeasure = document.createElement('canvas').getContext('2d');
  const measuredWidths = new WeakMap();
  const collators = {
    greek: new Intl.Collator('el', {sensitivity: 'base'}),
    english: new Intl.Collator('en', {sensitivity: 'base', numeric: true}),
  };

  function choose(key) {
    for (const word of words) {
      word.hidden = word.dataset.word !== key;
      if (!word.hidden) word.open = true;
    }
    picker.value = key;
  }

  function sort(table, key, direction) {
    const rows = originalOrder.get(table);
    const buttons = [...table.querySelectorAll('th button')];
    const button = buttons.find(item => item.dataset.kwicSort === key);
    const numeric = button?.dataset.numeric;
    const collator = collators[key] ?? collators.english;
    const sorted = key ? [...rows].sort((a, b) => {
      const aa = a.dataset[key] ?? '';
      const bb = b.dataset[key] ?? '';
      if ((numeric || key === 'english' || key === 'leftWord' || key === 'rightWord') && (!aa || !bb)) {
        return Number(!aa) - Number(!bb);
      }
      const diff = numeric ? Number(aa) - Number(bb) : collator.compare(aa, bb);
      return direction === 'descending' ? -diff : diff;
    }) : rows;
    table.querySelector('tbody').append(...sorted);
    for (const item of buttons) item.closest('th').removeAttribute('aria-sort');
    if (button) button.closest('th').setAttribute('aria-sort', direction);
  }

  function fitWindows(table, width) {
    if (!width || measuredWidths.get(table) === width) return;
    measuredWidths.set(table, width);
    let keywordWidth = 0;
    for (const mark of table.querySelectorAll('.kwic-centre mark')) {
      const style = getComputedStyle(mark);
      contextMeasure.font = `${style.fontStyle} ${style.fontWeight} ${style.fontSize} ${style.fontFamily}`;
      const padding = parseFloat(style.paddingLeft) + parseFloat(style.paddingRight);
      keywordWidth = Math.max(keywordWidth, contextMeasure.measureText(mark.textContent).width + padding);
    }
    table.style.setProperty('--kwic-keyword-width', Math.ceil(keywordWidth + 4) + 'px');
    for (const part of table.querySelectorAll('[data-kwic-window]')) {
      const {context, kwicWindow: side, limit} = part.dataset;
      if (!context) continue;
      const style = getComputedStyle(part);
      const available = style.whiteSpace === 'nowrap' ? part.getBoundingClientRect().width - 1 : Infinity;
      contextMeasure.font = `${style.fontStyle} ${style.fontWeight} ${style.fontSize} ${style.fontFamily}`;
      part.textContent = kwicWindow(context, side, candidate =>
        candidate.length <= Number(limit) && contextMeasure.measureText(candidate).width <= available);
    }
  }

  function showTarget() {
    const target = document.getElementById(location.hash.slice(1));
    if (!target || !report.contains(target)) return;
    const word = target.closest('.kwic-word');
    if (word) choose(word.dataset.word);
    for (let element = target; element !== report; element = element.parentElement) {
      if (element.localName === 'details') element.open = true;
    }
    const row = target.querySelector('.kwic-row');
    if (target.matches('.kwic-pairs tr') && row) row.open = true;
    target.scrollIntoView();
  }

  report.addEventListener('change', event => {
    if (event.target === picker) {
      choose(picker.value);
    } else if (event.target.matches('[data-kwic-order]')) {
      sort(document.getElementById(event.target.dataset.kwicOrder), event.target.value, 'ascending');
    } else if (event.target.matches('[data-kwic-details]')) {
      const table = document.getElementById(event.target.getAttribute('aria-controls'));
      for (const row of table.querySelectorAll('.kwic-row')) row.open = event.target.checked;
    }
  });
  report.addEventListener('toggle', event => {
    if (!event.target.matches('.kwic-row')) return;
    const table = event.target.closest('table');
    const control = table.closest('.kwic-group').querySelector('[data-kwic-details]');
    const all = table.querySelectorAll('.kwic-row').length;
    const open = table.querySelectorAll('.kwic-row[open]').length;
    control.checked = open === all;
    control.indeterminate = open > 0 && open < all;
  }, true);
  report.addEventListener('click', event => {
    const button = event.target.closest('button[data-kwic-sort]');
    if (!button) {
      const link = event.target.closest('a[data-kwic-jump]');
      if (link && link.hash === location.hash) showTarget();
      return;
    }
    const table = button.closest('table');
    const current = button.closest('th').getAttribute('aria-sort');
    sort(table, button.dataset.kwicSort, current === 'ascending' ? 'descending' : 'ascending');
    const order = report.querySelector(`[data-kwic-order="${table.id}"]`);
    if (order) order.value = button.dataset.kwicSort;
  });
  window.addEventListener('hashchange', showTarget);
  choose(picker.options[0].value);
  report.classList.add('kwic-js');
  if (contextMeasure && typeof ResizeObserver === 'function') {
    const observer = new ResizeObserver(entries => {
      for (const entry of entries) fitWindows(entry.target, entry.contentRect.width);
    });
    for (const table of report.querySelectorAll('.kwic-pairs')) observer.observe(table);
  }
  showTarget();
})();
