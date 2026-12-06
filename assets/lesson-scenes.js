// Figures share one WebGL renderer, including when several diagrams are on screen.
(() => {
  const surfaces = document.querySelectorAll('.scene-surface');
  if (!surfaces.length) return;
  const filmData = document.querySelector('[data-film] script[type="application/json"]');
  const filmScenes = filmData && JSON.parse(filmData.textContent);
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  const visible = new Set();
  const figures = new Map();
  let renderer, camera, nextFrame, unavailable = false;
  const duration = 6000;

  function fail(surface) {
    surface.classList.add('scene-unavailable');
    surface.querySelector('.scene-error').hidden = false;
    surface.querySelector('.scene-toolbar').hidden = true;
  }

  function schedule() {
    if (!nextFrame && !document.hidden && !unavailable) nextFrame = requestAnimationFrame(paint);
  }

  function label(f) {
    f.play.textContent = f.playing ? 'Pause animation' : f.progress >= 1 ? 'Replay animation' : 'Play animation';
  }

  function paint(now) {
    nextFrame = 0;
    for (const f of visible) {
      if (!f.dirty && !f.playing) continue;
      const bounds = f.canvas.getBoundingClientRect();
      if (!bounds.width || !bounds.height) continue;
      try {
        if (!renderer) {
          renderer = new THREE.WebGLRenderer({antialias:true, alpha:false});
          renderer.outputColorSpace = THREE.SRGBColorSpace;
          camera = paperSceneCamera();
          renderer.domElement.addEventListener('webglcontextlost', () => {
            unavailable = true;
            surfaces.forEach(fail);
          });
        }
        if (!f.drawing) f.drawing = createPaperScene(f.surface.dataset.scenePaper, f.data);
        if (f.playing && f.previous !== null) {
          f.progress = Math.min(1, f.progress + (now-f.previous)/duration);
          if (f.progress === 1) { f.playing = false; label(f); }
        }
        f.previous = now;
        const ratio = Math.min(window.devicePixelRatio || 1, 2);
        const w = Math.max(1, Math.round(bounds.width*ratio));
        const h = Math.max(1, Math.round(bounds.height*ratio));
        if (f.canvas.width !== w || f.canvas.height !== h) {
          f.canvas.width = w;
          f.canvas.height = h;
        }
        const buffer = renderer.domElement;
        if (buffer.width !== w || buffer.height !== h) renderer.setSize(w,h,false);
        fitPaperCamera(camera,bounds.width,bounds.height);
        f.drawing.animate(f.progress,bounds.width);
        renderer.render(f.drawing.scene,camera);
        f.context.drawImage(buffer,0,0);
        f.dirty = false;
        f.surface.querySelector('.scene-toolbar').hidden = false;
        if (f.playing) schedule();
      } catch (error) {
        console.warn('Could not draw the lesson figure.', error);
        fail(f.surface);
        visible.delete(f);
        if (!renderer) { unavailable = true; surfaces.forEach(fail); break; }
      }
    }
  }

  const observer = new IntersectionObserver(entries => {
    for (const {target, isIntersecting} of entries) {
      const f = figures.get(target);
      f.previous = null;
      if (isIntersecting && !target.classList.contains('scene-unavailable')) {
        visible.add(f);
        f.dirty = true;
      } else {
        visible.delete(f);
        f.drawing?.dispose();
        f.drawing = null;
      }
    }
    schedule();
  });
  const sizes = new ResizeObserver(entries => {
    for (const {target} of entries) figures.get(target).dirty = true;
    schedule();
  });

  function enlarge(f, button) {
    const dialog = document.createElement('dialog');
    dialog.className = 'diagram-dialog';
    dialog.setAttribute('aria-label', f.data.title);
    const marker = document.createComment('inline diagram');
    f.surface.before(marker);
    document.body.append(dialog);
    dialog.append(f.surface);
    button.textContent = 'Close enlarged diagram';
    const viewport = f.surface.querySelector('.scene-viewport');
    viewport.tabIndex = 0;
    viewport.setAttribute('role','region');
    viewport.setAttribute('aria-label','Enlarged diagram. Scroll horizontally to explore its full width.');
    function restore() {
      viewport.removeAttribute('tabindex');
      viewport.removeAttribute('role');
      viewport.removeAttribute('aria-label');
      marker.replaceWith(f.surface);
      dialog.remove();
      button.textContent = 'Enlarge diagram';
      button.focus({preventScroll:true});
      f.dirty = true;
      schedule();
    }
    dialog.addEventListener('close', restore, {once:true});
    dialog.showModal();
    button.focus({preventScroll:true});
  }

  for (const surface of surfaces) {
    const canvas = surface.querySelector('canvas');
    const inspector = surface.closest('figure')?.querySelector('.view-inspect');
    const play = surface.querySelector('[data-scene-play]');
    const embedded = surface.querySelector('script[type="application/json"]');
    const data = embedded ? JSON.parse(embedded.textContent) : filmScenes[Number(surface.dataset.sceneIndex)-1];
    const f = {surface, canvas, context:canvas.getContext('2d',{alpha:false}), play, data,
      progress:reduce.matches ? 1 : 0, playing:!reduce.matches, previous:null, dirty:true};
    figures.set(surface,f);
    surface.classList.add('scene-enabled');
    label(f);
    play.addEventListener('click', () => {
      if (f.progress >= 1) f.progress = 0;
      f.playing = !f.playing;
      f.previous = null;
      f.dirty = true;
      if (f.playing) {
        surface.querySelectorAll('.view-mark').forEach(mark => { mark.hidden = true; });
        if (inspector) {
          inspector.querySelector('select').selectedIndex = 0;
          inspector.querySelector('output').textContent = '';
        }
      }
      label(f);
      schedule();
    });
    surface.querySelector('[data-scene-enlarge]').addEventListener('click', event => {
      const dialog = surface.closest('dialog');
      if (dialog) dialog.close();
      else enlarge(f, event.currentTarget);
    });
    surface.addEventListener('inspect-scene', event => {
      f.progress = event.detail;
      f.playing = false;
      f.previous = null;
      f.dirty = true;
      label(f);
      schedule();
    });
    sizes.observe(surface);
    observer.observe(surface);
  }
  reduce.addEventListener('change', () => {
    if (!reduce.matches) return;
    for (const f of figures.values()) {
      if (f.playing) {
        f.progress = 1;
        f.playing = false;
        f.dirty = true;
        label(f);
      }
    }
    schedule();
  });
  document.addEventListener('visibilitychange', () => {
    visible.forEach(f => { f.previous = null; });
    schedule();
  });
})();
