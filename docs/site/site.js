// Install tabs
const tabs = [...document.querySelectorAll('.lg-tab')];
function pick(i, focus) {
  tabs.forEach((tab, n) => {
    tab.setAttribute('aria-selected', n === i);
    tab.tabIndex = n === i ? 0 : -1;
    document.getElementById(tab.getAttribute('aria-controls')).hidden = n !== i;
  });
  if (focus) tabs[i].focus();
}
tabs.forEach((tab, i) => {
  tab.onclick = () => pick(i);
  tab.onkeydown = (e) => {
    const step = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
    if (step) pick((i + step + tabs.length) % tabs.length, true);
  };
});

// Copy buttons
document.querySelectorAll('.lg-copy').forEach((button) => {
  button.onclick = async () => {
    const code = button.previousElementSibling;
    try {
      await navigator.clipboard.writeText(code.textContent);
      button.textContent = 'Copied';
      setTimeout(() => { button.textContent = 'Copy'; }, 1600);
    } catch {
      getSelection().selectAllChildren(code); // no clipboard access: select it for the visitor
    }
  };
});

// Emoji Duel demo. Fixed puzzles, no AI behind it.
const puzzles = [
  ['🏠🎈👴👦', 'Up', ['up']],
  ['🚢🧊💔', 'Titanic', ['titanic']],
  ['🐟🔍🌊', 'Finding Nemo', ['findingnemo', 'nemo']],
  ['🦖🏝️🚙', 'Jurassic Park', ['jurassicpark', 'jurassicworld', 'jurassic']],
  ['🧙💍🌋', 'The Lord of the Rings', ['lordoftherings', 'lotr', 'fellowshipofthering', 'returnoftheking']],
];
const wins = ['First you, then the world. Respect.', 'Correct. I hate this.', 'Yes! Were you peeking?', 'Right again. Suspicious.', 'Correct! I demand a rematch.'];
const chat = document.getElementById('chat');
const form = document.getElementById('demo');
const guess = document.getElementById('guess');
let round = 0, misses = 0, score = 0, over = false;

function say(text, kind = '', state = '') {
  const bubble = document.createElement('p');
  bubble.className = 'lg-bubble pop' + (kind && ' lg-bubble--' + kind);
  bubble.dir = 'auto';
  bubble.textContent = text;
  if (state) {
    const line = document.createElement('span');
    line.className = 'lg-bubble__state';
    line.textContent = state;
    bubble.append(line);
  }
  chat.append(bubble);
  chat.scrollTop = chat.scrollHeight;
}
const plain = (text) => text.toLowerCase().replace(/^\s*(the|a)\s+/, '').replace(/[^a-z0-9]/g, '');

function deal() {
  say('Guess the movie.', '', `Round ${round + 1}/${puzzles.length}, you ${score}`);
  say(puzzles[round][0], 'emoji');
}
function next() {
  round += 1;
  misses = 0;
  if (round < puzzles.length) return deal();
  over = true;
  say(`Game over: ${score} out of ${puzzles.length * 3}. In the real game you send emojis too, and the AI has to guess. Type anything to play again.`);
}
form.onsubmit = (e) => {
  e.preventDefault();
  const text = guess.value.trim();
  if (!text) return guess.focus();
  guess.value = '';
  say(text, 'you');
  if (over) {
    round = score = misses = 0;
    over = false;
    return deal();
  }
  const [, title, answers] = puzzles[round];
  if (answers.includes(plain(text))) {
    score += 3 - misses;
    say(wins[round]);
    return next();
  }
  misses += 1;
  if (misses === 1) say(`Nope. Hint: it starts with ${title.replace(/^The /, '')[0]}.`);
  else if (misses === 2) say(`Still no. It has ${title.split(' ').length === 1 ? 'one word and ' + title.length + ' letters' : title.split(' ').length + ' words'}.`);
  else { say(`It was ${title}. I'm enjoying this.`); next(); }
};
deal();
