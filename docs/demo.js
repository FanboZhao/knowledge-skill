// The two public sample entries are the only data used by this walkthrough.
const entries = {
  first: {
    id: 'E0001',
    title: '验证集上的进步能延续到室外吗？',
    raw: '验证集准确率提高了两个百分点。我猜室外照片也会分得更准。',
    summary: '我观察到验证集准确率提高了两个百分点。对室外照片的效果还只是猜测。'
  },
  second: {
    id: 'E0002',
    title: '撤回对室外效果的猜测',
    raw: '我收回关于室外照片的猜测。室外数据还没测过。',
    summary: '室外数据尚未测试，我撤回此前对室外效果的判断。'
  }
};

const steps = [
  {
    prompt: '记下我的理解。' + entries.first.raw,
    result: '保存 1 条原话，新建 1 个主题。',
    heading: '这次收录了什么？',
    detail: '“我猜”保留在原话里。主题页把验证集上的观察和对室外效果的猜测分开写。',
    next: '下一步 · 更正'
  },
  {
    prompt: '请更正上次的记录。' + entries.second.raw,
    result: '追加 1 条更正，更新同一主题。原话保留。',
    heading: '理解演变',
    detail: '我曾猜测室外照片也会分得更准，后来撤回了这个猜测。验证集上的观察仍然保留。',
    next: '下一步 · 回查'
  },
  {
    prompt: '我最初怎么看室外效果？现在能确定什么？请给出两次原话。',
    result: '找到 2 条记录和 1 个主题。只读，未写入。',
    heading: '回查结果',
    detail: '能确定的提升仅限验证集。下面是两次原话的转录，未经独立核对。',
    next: '从头演示'
  }
];

const get = id => document.getElementById(id);
const buttons = document.querySelectorAll('.steps button');
let step = 0;
let playing;

function showNote(key) {
  const entry = entries[key];
  for (const node of document.querySelectorAll('.links button')) {
    node.setAttribute('aria-pressed', node.dataset.note === key);
  }
  get('page').textContent = entry ? entry.id : '主题页';
  get('entryView').hidden = !entry;
  get('topicView').hidden = !!entry;
  if (entry) {
    get('entryId').textContent = entry.id + (key === 'first' ? ' · 原始记录' : ' · 更正 E0001');
    get('entryTitle').textContent = entry.title;
    get('raw').textContent = entry.raw;
    get('summary').textContent = entry.summary;
  }
  // GitHub contains the final topic, including its revision.
  get('source').firstChild.textContent = !entry && step === 0 ? '最终示例' : '示例文件';
  const path = entry ? 'Entries/' + entry.id : 'Knowledge/K0001-室外泛化';
  get('source').href = 'https://github.com/FanboZhao/knowledge-skill/blob/main/examples/' + path + '.md';
}

function showStep(index) {
  step = index;
  const view = steps[index];
  document.querySelector('.stage').classList.toggle('initial', index === 0);
  buttons.forEach((button, i) => button.setAttribute('aria-pressed', i === index));
  get('request').textContent = view.prompt;
  get('result').textContent = view.result;
  get('label').textContent = index ? '未知' : '猜测';
  get('claim').textContent = index ? '室外数据还没测过，效果未知。' : '我猜室外照片也会分得更准。';
  get('cite').dataset.note = index ? 'second' : 'first';
  get('cite').textContent = entries[get('cite').dataset.note].id;
  get('detailTitle').textContent = view.heading;
  get('detailText').textContent = view.detail;
  get('viewFirst').hidden = index === 2;
  get('history').hidden = index !== 2;
  get('next').querySelector('span').textContent = view.next;
  showNote('topic');
}

function pause() {
  clearInterval(playing);
  playing = null;
  get('playback').querySelector('use').setAttribute('href', '#play');
  get('playback').querySelector('span').textContent = '自动播放';
}

get('playback').onclick = () => {
  if (playing) return pause();
  if (step === steps.length - 1) showStep(0);
  get('playback').querySelector('use').setAttribute('href', '#pause');
  get('playback').querySelector('span').textContent = '暂停播放';
  playing = setInterval(() => {
    showStep(step + 1);
    if (step === steps.length - 1) pause();
  }, 6500);
};

function selectStep(index) {
  pause();
  showStep(index);
}

buttons.forEach((button, index) => button.onclick = () => selectStep(index));
get('next').onclick = () => selectStep((step + 1) % steps.length);
for (const button of document.querySelectorAll('[data-note], #cite')) {
  if (button.closest('#history')) {
    button.querySelector('span').textContent = entries[button.dataset.note].raw;
  }
  button.onclick = () => {
    pause();
    showNote(button.dataset.note);
    if (get('paper').getBoundingClientRect().top > window.innerHeight * 0.7) {
      document.querySelector('article').scrollIntoView({block: 'start'});
    }
  };
}

get('guide').onclick = () => {
  pause();
  document.querySelector('dialog').showModal();
};
for (const button of document.querySelectorAll('[data-copy]')) {
  const label = button.querySelector('span');
  const original = label.textContent;
  let reset;
  button.onclick = async () => {
    pause();
    const source = get(button.dataset.copy);
    try {
      await navigator.clipboard.writeText(source.textContent.trim());
      label.textContent = '已复制';
    } catch {
      window.getSelection().selectAllChildren(source);
      label.textContent = '请手动复制';
    }
    clearTimeout(reset);
    reset = setTimeout(() => { label.textContent = original; }, 1800);
  };
}
showStep(0);
