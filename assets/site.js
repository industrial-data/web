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

const motion = document.querySelector('.motion');
if (motion) {
  const panel = motion.closest('.pathfinder');
  const media = matchMedia('(prefers-reduced-motion: reduce)');
  function setMotion(paused) {
    panel.classList.toggle('paused', paused);
    motion.textContent = paused ? 'Play motion' : 'Pause motion';
  }
  setMotion(media.matches);
  media.addEventListener('change', () => setMotion(media.matches));
  motion.addEventListener('click', () => setMotion(!panel.classList.contains('paused')));
  motion.hidden = false;
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(([entry]) => panel.classList.toggle('offscreen', !entry.isIntersecting)).observe(panel);
  }
}
