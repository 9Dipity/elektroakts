// Switched-on breakers become lines with a quantity. The total never goes below the smallest order.
const board = document.querySelector('.board');
if (board) {
  const list = board.querySelector('ul'), total = board.querySelector('output'), send = board.querySelectorAll('[data-send]');
  const min = +board.dataset.min, inputs = [...board.querySelectorAll('input')], count = new Map();
  const el = (tag, text) => Object.assign(document.createElement(tag), { textContent: text });
  const update = () => {
    let sum = 0;
    const lines = [];
    list.replaceChildren(...inputs.filter(i => i.checked).map(i => {
      const name = i.dataset.name, n = count.get(i) || 1, li = el('li', '');
      sum += n * i.value;
      lines.push('- ' + name + ': ' + n);
      const qty = el('span', ''), less = el('button', '−'), more = el('button', '+');
      qty.className = 'qty';
      less.type = more.type = 'button';
      less.ariaLabel = name + ': par vienu mazāk';
      more.ariaLabel = name + ': par vienu vairāk';
      const set = (to, which) => {
        if (to < 1) { i.checked = false; count.delete(i); } else count.set(i, to);
        update();
        // The list is rebuilt, so give the keyboard focus back.
        const at = inputs.filter(x => x.checked).indexOf(i);
        (at < 0 ? i : list.children[at].querySelectorAll('button')[which]).focus();
      };
      less.onclick = () => set(n - 1, 0);
      more.onclick = () => set(n + 1, 1);
      qty.append(less, el('b', n), more);
      li.append(el('span', name), qty, el('span', n * i.value + ' €'));
      return li;
    }));
    const when = board.querySelector('select');
    const price = lines.length ? Math.max(sum, min) + +when.value : 0;
    total.textContent = price + ' €';
    const body = 'Labdien!\n\nMan vajadzīgs:\n' + lines.join('\n') + '\n\nLaiks: ' + when.selectedOptions[0].textContent + '\nOrientējošā cena mājaslapā: ' + price +
      ' €\nAdrese:\nVēlamais datums:\n';
    send.forEach(link => { link.href = link.dataset.send + encodeURIComponent(body); });
  };
  board.addEventListener('change', e => { if (e.target.type === 'checkbox' && !e.target.checked) count.delete(e.target); update(); });
  update();
}
