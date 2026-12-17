const get = id => document.getElementById(id);
const groups = document.querySelectorAll('[data-group]');
const figure = document.querySelector('figure[data-focus]');
const reading = get('reading');
const missed = reading.textContent;

for (const button of groups) {
  button.onclick = () => {
    for (const option of groups) option.setAttribute('aria-pressed', option === button);
    figure.dataset.focus = button.dataset.group;
    reading.textContent = button.dataset.group === 'heard'
      ? '这 20 人都说活动挺好。他们能说出自己为什么坚持，却无法替退出的人回答。'
      : missed;
  };
}

const guide = document.querySelector('dialog');
document.querySelectorAll('[data-start]').forEach(button => {
  button.onclick = () => guide.showModal();
});
for (const button of guide.querySelectorAll('[data-copy]')) {
  let reset;
  button.onclick = async () => {
    const source = get(button.dataset.copy);
    try {
      await navigator.clipboard.writeText(source.textContent.trim());
      button.textContent = '已复制';
    } catch {
      window.getSelection().selectAllChildren(source);
      button.textContent = '请手动复制';
    }
    clearTimeout(reset);
    reset = setTimeout(() => { button.textContent = '复制'; }, 1800);
  };
}
