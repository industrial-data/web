document.querySelectorAll('[data-check]').forEach(check => {
  const feedback = check.querySelector('.feedback');
  check.addEventListener('click', event => {
    const chosen = event.target.closest('[data-answer]');
    if (!chosen) return;
    check.querySelectorAll('button').forEach(button => button.setAttribute('aria-pressed', button === chosen));
    const correct = chosen.dataset.answer === 'yes';
    const reply = document.documentElement.lang === 'es'
      ? (correct ? 'Correcto. ' : 'Revisa tu respuesta. ')
      : correct ? 'Correct. ' : 'Reconsider that choice. ';
    const result = window.SiteLanguage ? window.SiteLanguage.label(reply.trim())+' ' : reply;
    feedback.textContent = result + feedback.dataset.explanation;
  });
  check.hidden = false;
});
