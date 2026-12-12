const filters = document.querySelector('.filters');
if (filters) {
  filters.hidden = false;
  filters.addEventListener('click', event => {
    const button = event.target.closest('[data-filter]');
    if (!button) return;
    filters.querySelectorAll('button').forEach(item => item.setAttribute('aria-pressed', item === button));
    document.querySelectorAll('.card').forEach(card => {
      card.hidden = button.dataset.filter !== 'all' && card.dataset.year !== button.dataset.filter;
    });
  });
}

const topicButtons = document.querySelector('.pathbuttons');
if (topicButtons) {
  function chooseTopic(topic) {
    document.querySelectorAll('[data-topic-panel]').forEach(panel => {
      panel.hidden = panel.dataset.topicPanel !== topic;
    });
    topicButtons.querySelectorAll('button').forEach(button => {
      button.setAttribute('aria-pressed', button.dataset.topic === topic);
    });
  }
  chooseTopic('review');
  topicButtons.hidden = false;
  topicButtons.addEventListener('click', event => {
    const button = event.target.closest('[data-topic]');
    if (button) chooseTopic(button.dataset.topic);
  });
}

const hero = document.querySelector('.pathfinder');
if (hero && 'IntersectionObserver' in window) {
  new IntersectionObserver(([entry]) => hero.classList.toggle('offscreen', !entry.isIntersecting)).observe(hero);
}

// Keep the same section when changing languages, including direct links into a guide.
const language = document.querySelector('.language');
if (language) {
  const matchSection = () => { language.hash = location.hash; };
  matchSection();
  window.addEventListener('hashchange', matchSection);
}

// The vertical edit needs room for its captions and controls. Without JS both
// films still offer native inline playback.
for (const player of document.querySelectorAll('.movie')) {
  const video = player.querySelector('video');
  const start = player.querySelector('button');
  if (!video.canPlayType('video/mp4')) continue;
  const screen = player.parentElement.querySelector('.short-screen');
  const expand = screen && typeof screen.showModal === 'function';
  function preview() {
    video.controls = false;
    start.hidden = false;
  }
  function showControls() {
    start.hidden = true;
    video.controls = true;
  }
  preview();
  if (expand) {
    const link = player.parentElement.querySelector('.watch-link').cloneNode(true);
    screen.append(link);
    screen.querySelector('button').addEventListener('click', () => screen.close());
    screen.addEventListener('click', event => {
      if (event.target === screen) screen.close();
    });
    screen.addEventListener('close', () => {
      video.pause();
      player.prepend(video);
      preview();
      start.focus({preventScroll:true});
    });
  }
  start.addEventListener('click', () => {
    if (expand) {
      screen.insertBefore(video, screen.querySelector('a'));
      screen.showModal();
    }
    showControls();
    video.focus({preventScroll:true});
    video.play().catch(showControls);
  });
  video.addEventListener('play', showControls);
}
