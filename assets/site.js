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

// Only contact YouTube after a play request. Ordinary links work without JavaScript.
const shortCard = document.querySelector('#short');
const preview = shortCard?.querySelector('.movie .play');
let mainFilm;
let mainFrame;

function makePlayer(link) {
  const player = document.createElement('iframe');
  const locale = document.documentElement.lang;
  const options = new URLSearchParams({
    autoplay: '1', playsinline: '1', rel: '0', hl: locale,
    cc_lang_pref: locale.split('-')[0]
  });
  if (locale !== 'en' && !link.dataset.captioned) options.set('cc_load_policy', '1');
  player.title = link.getAttribute('aria-label');
  player.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
  player.allowFullscreen = true;
  player.referrerPolicy = 'strict-origin-when-cross-origin';
  player.src = 'https://www.youtube-nocookie.com/embed/' + link.dataset.youtube + '?' + options;
  return player;
}

function intercept(event) {
  if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || event.button > 0) return false;
  event.preventDefault();
  for (const media of document.querySelectorAll('video, audio')) {
    if (!media.paused) media.pause();
  }
  return true;
}

for (const link of document.querySelectorAll('.movie-page .movie .play')) link.addEventListener('click', event => {
  if (!intercept(event)) return;
  if (mainFrame) {
    mainFrame.remove();
    mainFilm.hidden = false;
  }
  mainFilm = link;
  mainFrame = makePlayer(mainFilm);
  mainFilm.parentNode.append(mainFrame);
  mainFilm.hidden = true;
  mainFrame.focus({preventScroll:true});
});

// The Films menu is an ordinary link. Only a poster opens a dialog.
function enableScreen(screen, links) {
  if (!screen || typeof screen.showModal !== 'function') return;
  const heading = screen.querySelector('h2');
  const next = screen.querySelector('.watch-link');
  screen.addEventListener('click', event => {
    if (event.target === screen || event.target.closest('button')) screen.close();
  });
  screen.addEventListener('close', () => screen.querySelector('iframe')?.remove());
  for (const link of links) {
    link.setAttribute('aria-haspopup', 'dialog');
    link.addEventListener('click', event => {
      if (!intercept(event)) return;
      const frame = makePlayer(link);
      if (heading) {
        heading.textContent = link.closest('article').querySelector('h2').textContent;
        frame.title = heading.textContent;
      }
      screen.insertBefore(frame, next);
      screen.showModal();
    });
  }
}

if (preview) {
  const screen = shortCard.querySelector('.short-screen');
  screen.append(shortCard.querySelector('.watch-link').cloneNode(true));
  enableScreen(screen, [preview]);
}
enableScreen(document.querySelector('.trilogy-screen'), document.querySelectorAll('.trilogy .screening'));
