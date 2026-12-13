// Self-contained Three.js films. Only the paper hubs load this classic-script build
// so playback also works when opening the site directly from a local checkout.
(() => {
  const es = document.documentElement.lang === 'es';
  const tr = window.SiteLanguage?.label ?? (text => text);
  const film = document.querySelector('[data-film]');
  if (!film) return;
  const scenes = JSON.parse(film.querySelector('script[type="application/json"]').textContent);
  const canvas = film.querySelector('canvas'), still = film.querySelector('.film-still');
  const stillPrefix = still.getAttribute('src').split('-1.webp')[0];
  const stillVersion = new URL(still.src).search;
  const controls = film.querySelector('.film-controls'), chapters = film.querySelector('.film-chapters');
  const play = controls.querySelector('button'), seek = controls.querySelector('input'), clock = controls.querySelector('time');
  const buttons = [...chapters.querySelectorAll('button')];
  const player = film.querySelector('.film-player'), visual = film.querySelector('.film-visual');
  const expand = player.querySelector('[data-fullscreen]');
  const narration = player.querySelector('[data-voice-track]');
  const sound = player.querySelector('[data-sound]');
  const coverLink = player.querySelector('.film-cover-link');
  const readMore = player.querySelector('.film-read-more');
  const duration = Number(seek.max);
  const sceneSeconds = duration/scenes.length;
  const formatTime = time => Math.floor(time/60) + ':' + String(Math.floor(time%60)).padStart(2,'0');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  let renderer, camera, drawing, current = -1, time = 0, started = 0, frame = 0, playing = false;
  let audioAvailable = true;
  let playAttempt = 0;

  function loadScene(i) {
    const s=scenes[i]; current=i;
    film.querySelector('.film-scene span').textContent=(i+1)+' / '+scenes.length;
    film.querySelector('.film-scene h3').textContent=s.title;
    readMore.hidden=i!==scenes.length-1;
    if(coverLink){
      coverLink.hidden=i!==0;
      still.alt=i===0?s.captions[0]+' '+s.description:'';
    }
    still.src=stillPrefix+'-'+(i+1)+'.webp'+stillVersion;
    buttons.forEach((b,j)=>b.setAttribute('aria-current',j===i?'step':'false'));
    if(!renderer)return;
    drawing?.dispose();
    drawing=createPaperScene(film.dataset.film,s);

  }

  function paint() {
    const i=Math.min(scenes.length-1,Math.floor(time/sceneSeconds)),local=(time-i*sceneSeconds)/sceneSeconds;
    if(i!==current)loadScene(i);
    const cues=scenes[i].captions;
    const caption=cues[Math.min(cues.length-1,Math.floor(local*cues.length))],node=film.querySelector('.film-caption');
    if(node.textContent!==caption)node.textContent=caption;
    seek.value=time;seek.setAttribute('aria-valuetext',formatTime(time)+(es?' de ':window.SiteLanguage?' / ':' of ')+formatTime(duration));
    clock.textContent=formatTime(time)+' / '+formatTime(duration);
    if(renderer){
      drawing.animate(reduce.matches ? .8 : local);
      renderer.render(drawing.scene,camera);
    }
  }
  function playbackTime(now) {
    // The recording is the clock, so buffering also holds the matching caption.
    if (audioAvailable) return narration.seeking || !narration.readyState ? time : narration.currentTime;
    return Math.max(0, (now - started) / 1000);
  }
  function pause(atEnd = false) {
    if (playing) time = Math.min(duration, playbackTime(performance.now()));
    if (atEnd) time = duration;
    playing = false;
    playAttempt++;
    narration.pause();
    cancelAnimationFrame(frame);paint();
    play.textContent=es ? (time>=duration?'Repetir resumen':time===0?'Reproducir resumen':'Continuar')
      : tr(time>=duration?'Replay summary':time===0?'Play summary':'Resume');
  }
  function tick(now) {
    if(!playing)return;
    time=Math.min(duration,playbackTime(now));paint();
    if(time>=duration){pause(true);return;}
    frame=requestAnimationFrame(tick);
  }
  function jump(seconds) {
    time=seconds;started=performance.now()-seconds*1000;
    if (audioAvailable) narration.currentTime = seconds;
    if (time>=duration) { pause(true); return; }
    if (!playing) { pause(); return; }
    paint();
  }
  function resize(){
    if(!renderer)return;
    const bounds=visual.getBoundingClientRect();
    if (!bounds.width || !bounds.height) return;
    fitPaperCamera(camera,bounds.width,bounds.height);
    renderer.setSize(Math.round(bounds.width),Math.round(bounds.height),false);paint();
  }
  try{
    renderer=new THREE.WebGLRenderer({canvas,antialias:true,alpha:false});
    renderer.setPixelRatio(Math.min(devicePixelRatio,2));renderer.outputColorSpace=THREE.SRGBColorSpace;
    camera=paperSceneCamera();
    canvas.hidden=false;resize();still.hidden=true;
  }catch(error){
    console.warn('Using the illustrated summary fallback.', error);
    renderer?.dispose();
    renderer=null;canvas.hidden=true;still.hidden=false;
  }
  canvas.addEventListener('webglcontextlost',event=>{
    event.preventDefault();renderer=null;canvas.hidden=true;still.hidden=false;
  });
  function continueWithoutAudio() {
    if (!audioAvailable) return;
    audioAvailable = false;
    narration.pause();
    started = performance.now() - time*1000;
    sound.disabled = true;
    sound.setAttribute('aria-pressed', 'false');
    sound.title = es ? 'Narración no disponible' : tr('Narration unavailable');
    sound.setAttribute('aria-label', sound.title);
  }
  narration.addEventListener('error', continueWithoutAudio);
  if (narration.error) continueWithoutAudio();
  narration.addEventListener('pause', () => {
    if (playing && audioAvailable && narration.paused && !narration.ended) pause();
  });
  narration.addEventListener('ended', () => { if (playing && narration.ended) pause(true); });
  sound.addEventListener('click', () => {
    narration.muted = !narration.muted;
    sound.setAttribute('aria-pressed', String(!narration.muted));
    sound.title = es ? (narration.muted ? 'Activar narración' : 'Silenciar narración') : tr(narration.muted ? 'Unmute narration' : 'Mute narration');
  });
  play.addEventListener('click',()=>{
    if(playing){pause();return;}
    if(time>=duration)time=0;
    started=performance.now()-time*1000;playing=true;play.textContent=es?'Pausa':tr('Pause');
    if (audioAvailable) {
      const attempt = ++playAttempt;
      narration.currentTime = time;
      narration.play().catch(() => {
        if (playing && attempt === playAttempt) continueWithoutAudio();
      });
    }
    frame=requestAnimationFrame(tick);
  });
  seek.addEventListener('input',()=>jump(Number(seek.value)));
  buttons.forEach(b=>b.addEventListener('click',()=>jump(Number(b.dataset.jump))));
  document.addEventListener('visibilitychange',()=>{if(document.hidden && playing)pause();});
  // Keep the entire player, including the native text captions, in fullscreen.
  // Some mobile browsers only offer native fullscreen for a video element.
  const nativeFullscreen = () => document.fullscreenElement || document.webkitFullscreenElement;
  let usingViewport = false;
  function setExpanded(active) {
    player.classList.toggle('is-expanded', active);
    document.body.classList.toggle('film-expanded', active);
    expand.setAttribute('aria-label', es ? (active ? 'Salir de pantalla completa' : 'Pantalla completa') : tr(active ? 'Exit fullscreen' : 'Enter fullscreen'));
    expand.title = expand.getAttribute('aria-label');
    expand.querySelector('path').setAttribute('d', active
      ? 'M9 3v6H3m12-6v6h6m-6 12v-6h6M9 21v-6H3'
      : 'M3 9V3h6m6 0h6v6m0 6v6h-6m-6 0H3v-6');
    if (!active) expand.focus({preventScroll:true});
  }
  function viewportMode(active) {
    usingViewport = active;
    player.setAttribute('role', active ? 'dialog' : 'group');
    if (active) player.setAttribute('aria-modal','true');
    else player.removeAttribute('aria-modal');
    setExpanded(active);
  }
  expand.addEventListener('click', async () => {
    if (usingViewport) { viewportMode(false); return; }
    if (nativeFullscreen() === player) {
      await (document.exitFullscreen || document.webkitExitFullscreen).call(document);
      return;
    }
    const request = player.requestFullscreen || player.webkitRequestFullscreen;
    if (request) {
      try { await request.call(player); return; } catch { /* use the viewport when the host declines fullscreen */ }
    }
    viewportMode(true);
  });
  const syncFullscreen = () => { if (!usingViewport) setExpanded(nativeFullscreen() === player); };
  document.addEventListener('fullscreenchange', syncFullscreen);
  document.addEventListener('webkitfullscreenchange', syncFullscreen);
  document.addEventListener('keydown', event => {
    if (!usingViewport) return;
    if (event.key === 'Escape') { event.preventDefault(); viewportMode(false); }
    const firstControl = player.querySelector('.film-cover-link:not([hidden]) a, .film-read-more:not([hidden]) a') || play;
    if (event.key === 'Tab' && event.shiftKey && document.activeElement === firstControl) {
      event.preventDefault(); expand.focus();
    } else if (event.key === 'Tab' && !event.shiftKey && document.activeElement === expand) {
      event.preventDefault(); firstControl.focus();
    }
  });
  new ResizeObserver(resize).observe(visual);
  narration.hidden=true;controls.hidden=false;chapters.hidden=false;paint();
})();
