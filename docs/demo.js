// The coffee example is also available in the page without JavaScript.
const get = id => document.getElementById(id);
const fields = ['when', 'question', 'lead', 'focus', 'rest', 'one', 'prefix', 'two', 'conclusion'];
const choices = [...document.querySelectorAll('.choices button')];
const examples = [
  {
    key: 'coffee',
    title: get('topic').textContent,
    ...Object.fromEntries(fields.map(id => [id, get(id).textContent]))
  },
  {
    key: 'book',
    title: '怎么知道自己读懂了',
    when: '下次读书时',
    question: '我上次是怎么发现自己没读懂的？',
    lead: '你试着',
    focus: '合上书，用自己的话讲一遍',
    rest: '。读的时候觉得句句都懂，一讲却卡住了，才发现自己没弄懂那一段。',
    one: '我一直觉得，读一段话能看懂每一句，就算读懂了。',
    two: '今天合上书想给朋友讲一遍，刚讲两句就卡住了。能看懂每句，不代表我真懂了。',
    prefix: '更正我上次对“读懂”的看法。',
    conclusion: '我原以为看懂每句就算读懂了。直到合上书给朋友讲时卡住了，我才发现自己还没读懂。'
  },
  {
    key: 'camera',
    title: '窗边怎么拍人像',
    when: '下次拍照时',
    question: '上次在家拍人像，我是怎么把脸拍亮的？',
    lead: '你让朋友',
    focus: '转过身，侧对着窗户',
    rest: '。之前他背对窗户，脸很暗。换了方向以后，你觉得亮多了。',
    one: '今天在家给朋友拍照，他背对着窗户，窗外很亮，脸却很暗。',
    two: '后来我让他转过身，侧对窗户，照片里的脸亮多了。',
    prefix: '记下这次窗边拍照的办法。',
    conclusion: '在家给朋友拍照时，背对窗户会让脸显得很暗。这次让他侧对窗户，脸就亮多了。'
  }
];

function selectExample(index) {
  const example = examples[index];
  choices.forEach((button, i) => button.setAttribute('aria-pressed', index === i));
  for (const field of fields) {
    const text = example[field];
    get(field).textContent = field === 'question' ? text.replace('，', '，\n') : text;
  }
  document.querySelector('.sketch use').setAttribute('href', '#' + example.key);
  get('topic').textContent = example.title;
  get('quote1').textContent = example.one;
  get('quote2').textContent = example.two;
  get('ask').textContent = example.question;
  get('reply').textContent = example.lead + example.focus + example.rest;
  get('captureText').textContent = '$knowledge 帮我记下，' + example.one;
  document.querySelector('.entry details').open = false;
  const next = (index + 1) % examples.length;
  get('another').firstChild.textContent = '换个例子 · ' + choices[next].textContent + ' ';
  get('another').onclick = () => selectExample(next);
}

choices.forEach((button, index) => button.onclick = () => selectExample(index));
selectExample(0);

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
