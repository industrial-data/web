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

document.querySelectorAll('.visual-study').forEach(study => {
  const choices = study.querySelector('.view-choices');
  if (choices) {
    const buttons = [...choices.querySelectorAll('button')];
    function choose(selected) {
      buttons.forEach(button => {
        const active = button === selected;
        button.setAttribute('aria-pressed', String(active));
        document.getElementById(button.getAttribute('aria-controls')).hidden = !active;
      });
    }
    choices.addEventListener('click', event => {
      const button = event.target.closest('button');
      if (!button) return;
      choose(button);
      // A copied address or reload should reopen the diagram the reader selected.
      history.replaceState(history.state, '', '#' + button.getAttribute('aria-controls'));
    });
    function showLinkedDiagram() {
      const target = buttons.find(button => '#'+button.getAttribute('aria-controls')===location.hash);
      if (target) {
        choose(target);
        document.getElementById(target.getAttribute('aria-controls')).scrollIntoView();
      }
      return !!target;
    }
    if (!showLinkedDiagram()) choose(buttons[0]);
    window.addEventListener('hashchange', showLinkedDiagram);
    choices.hidden = false;
  }
  for (const inspector of study.querySelectorAll('.view-inspect')) {
    const select = inspector.querySelector('select');
    const marks = inspector.closest('figure').querySelectorAll('.view-mark');
    function inspect() {
      const option = select.selectedOptions[0];
      inspector.closest('figure').querySelector('.scene-surface').dispatchEvent(
        new CustomEvent('inspect-scene', {detail:Number(option.dataset.progress)})
      );
      inspector.querySelector('output').textContent = option.dataset.result;
      JSON.parse(option.dataset.marks).forEach(([x,y],i) => {
        marks[i].style.left = x + '%';
        marks[i].style.top = y + '%';
        marks[i].hidden = false;
      });
    }
    select.addEventListener('change', inspect);
    inspector.hidden = false;
  }
});
