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
const languages = document.querySelector('.languages');
if (languages) {
  const matchSection = () => {
    languages.querySelectorAll('a').forEach(link => { link.hash = location.hash; });
  };
  document.addEventListener('click', event => {
    if (!languages.contains(event.target)) languages.open = false;
  });
  languages.addEventListener('keydown', event => {
    if (event.key === 'Escape') {
      languages.open = false;
      languages.querySelector('summary').focus();
    }
  });
  matchSection();
  window.addEventListener('hashchange', matchSection);
}

// The header and homepage thumbnail share one player and one playback position.
const filmsLink = document.querySelector('.navlinks .films');
const shortTemplate = document.querySelector('#short-player');
const shortCard = document.querySelector('#short');

function playMovie(video) {
  video.controls = true;
  video.focus({preventScroll:true});
  video.play().catch(() => { /* Keep native controls if autoplay is restricted. */ });
}

function enableShort() {
  const preview = shortCard?.querySelector('.movie');
  const start = preview?.querySelector('button');
  let screen = shortCard?.querySelector('.short-screen');
  let video = preview?.querySelector('video');
  let opener;
  if (!filmsLink || !(video || shortTemplate?.content.querySelector('video'))?.canPlayType('video/mp4')) return;
  if (typeof HTMLDialogElement === 'undefined' || !HTMLDialogElement.prototype.showModal) return;

  function openShort(event) {
    if (event.currentTarget === filmsLink && (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey)) return;
    event.preventDefault();
    opener = event.currentTarget;
    for (const media of document.querySelectorAll('video, audio')) {
      if (media !== video && !media.paused) media.pause();
    }
    if (!screen) {
      // Import on first use so pages with articles or full films have no extra media requests.
      screen = document.importNode(shortTemplate.content.querySelector('dialog'), true);
      video = screen.querySelector('video');
      document.body.append(screen);
    }
    if (preview) screen.insertBefore(video, screen.querySelector('a'));
    screen.addEventListener('click', dismiss);
    screen.addEventListener('close', restore, {once:true});
    screen.showModal();
    playMovie(video);
  }
  function dismiss(event) {
    if (event.target === screen || event.target.closest('button')) screen.close();
  }
  function restore() {
    screen.removeEventListener('click', dismiss);
    video.pause();
    if (preview) {
      video.controls = false;
      preview.prepend(video);
    }
    opener.focus({preventScroll:true});
  }
  filmsLink.setAttribute('aria-haspopup', 'dialog');
  filmsLink.addEventListener('click', openShort);
  if (start) {
    screen.append(shortCard.querySelector('.watch-link').cloneNode(true));
    video.controls = false;
    start.hidden = false;
    start.addEventListener('click', openShort);
  }
}
enableShort();

// Full films retain their inline controls. With no dialog support the short
// also plays inline, and the header link points to its homepage thumbnail.
for (const player of document.querySelectorAll('.movie')) {
  const video = player.querySelector('video');
  const start = player.querySelector('button');
  if (!start.hidden || !video.canPlayType('video/mp4')) continue;
  video.controls = false;
  start.hidden = false;
  start.addEventListener('click', () => {
    start.hidden = true;
    playMovie(video);
  });
  video.addEventListener('play', () => {
    start.hidden = true;
    video.controls = true;
  });
}
