// List of examples: open beside the page on wide screens, folded above it on narrow ones.
const side = document.getElementById('side');
if (side) {
  const wide = matchMedia('(min-width: 901px)');
  const fit = () => { side.open = wide.matches; };
  fit();
  wide.addEventListener('change', fit);
  const here = side.querySelector('[aria-current]');
  if (wide.matches) side.scrollTop = here.offsetTop - side.clientHeight / 3;
}

for (const button of document.querySelectorAll('.copy')) {
  button.addEventListener('click', async () => {
    const pre = button.parentElement.querySelector('pre');
    try {
      await navigator.clipboard.writeText(pre.textContent + '\n');
      button.textContent = 'Copied';
    } catch {
      getSelection().selectAllChildren(pre);
      button.textContent = 'Selected, press Ctrl+C';
    }
    setTimeout(() => { button.textContent = 'Copy'; }, 2000);
  });
}

const q = document.getElementById('q');
if (q) {
  const cards = [...document.querySelectorAll('.cards li')];
  const find = () => {
    const words = q.value.toLowerCase().split(/\s+/).filter(Boolean);
    let n = 0;
    for (const c of cards) {
      const text = (c.closest('section').querySelector('h2').textContent + ' ' + c.textContent).toLowerCase();
      c.hidden = !words.every(w => text.includes(w));
      if (!c.hidden) n++;
    }
    for (const s of document.querySelectorAll('main section:has(.cards)')) s.hidden = !s.querySelector('li:not([hidden])');
    document.getElementById('count').textContent = words.length ? `${n} of ${cards.length}` : '';
  };
  q.addEventListener('input', find);
  find();
}
