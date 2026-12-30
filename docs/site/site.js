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
