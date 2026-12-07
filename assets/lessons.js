document.querySelectorAll('[data-check]').forEach(check => {
  const feedback = check.querySelector('.feedback');
  check.addEventListener('click', event => {
    const chosen = event.target.closest('[data-answer]');
    if (!chosen) return;
    check.querySelectorAll('button').forEach(button => button.setAttribute('aria-pressed', button === chosen));
    const reply = chosen.dataset.answer === 'yes' ? 'Correct. ' : 'Reconsider that choice. ';
    feedback.textContent = reply + feedback.dataset.explanation;
  });
  check.hidden = false;
});
