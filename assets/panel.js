// Adds up the switched-on breakers and writes them into the sheet and the email.
const board = document.querySelector('.board');
if (board) {
  const list = board.querySelector('ul'), total = board.querySelector('output'), send = board.querySelector('.btn');
  const mail = send.dataset.mail;
  const update = () => {
    const on = [...board.querySelectorAll('input:checked')].map(i => [i.dataset.name, +i.value]);
    const sum = on.reduce((s, [, p]) => s + p, 0);
    list.replaceChildren(...on.map(([n, p]) => {
      const li = document.createElement('li'), a = document.createElement('span'), b = document.createElement('span');
      a.textContent = n; b.textContent = p + ' €'; li.append(a, b); return li;
    }));
    total.textContent = sum + ' €';
    const body = 'Labdien!\n\nMan vajadzīgs:\n' + on.map(([n]) => '- ' + n).join('\n') +
      '\n\nOrientējošā cena mājaslapā: ' + sum + ' €\nAdrese:\nTālrunis:\nVēlamais laiks:\n';
    send.href = 'mailto:' + mail + '?subject=' + encodeURIComponent('Elektroinstalācijas pārbaude') + '&body=' + encodeURIComponent(body);
  };
  board.addEventListener('change', update);
  update();
}
