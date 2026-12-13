// Dev-only smoke tests for the static pages. See README for the isolated jsdom setup.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const { createHash } = require('node:crypto');
const path = require('node:path');
const vm = require('node:vm');
const { execFileSync } = require('node:child_process');
const { pathToFileURL, fileURLToPath } = require('node:url');
const { JSDOM } = require('jsdom');

const root = path.resolve(__dirname, '..');
const trilogy = ['three-points', 'ten-high', 'the-fourth-point'];
const originals = ['index.html', 'credits.html', ...trilogy.map(slug=>'films/'+slug+'/index.html'), ...fs.readdirSync(path.join(root, 'publications'), {recursive:true})
  .filter(name => name.endsWith('.html')).map(name => 'publications/' + name)];
const editions = {'':'en', es:'es', fr:'fr', it:'it', 'pt-br':'pt-BR', ja:'ja', zh:'zh-Hans', hi:'hi'};
const pages = Object.keys(editions).flatMap(code => originals.map(name => code ? code+'/'+name : name));
const base = process.argv[2];
const ids = new Map(), links = [], observations = new Map();

function fromGit(file) {
  return execFileSync('git', ['show', base + ':' + file], {cwd:root, maxBuffer:16 * 1024 * 1024});
}

function verifyNarration(file, html, film, scenes) {
  const previous = fromGit(file).toString();
  const transcript = source => source.match(/<details class="film-transcript">[\s\S]*?<\/details>/)?.[0];
  assert(transcript(html), file);
  assert.equal(transcript(html), transcript(previous), file + ' transcript changed');
  const old = JSON.parse(previous.match(/<script type="application\/json">([\s\S]*?)<\/script>/)[1]);
  const cues = data => data.map(s => [s.title, s.captions]);
  assert.deepEqual(cues(scenes), cues(old), file + ' captions changed');
  const recording = 'assets/narration/' + film.dataset.film + '.mp3';
  assert.equal(fileURLToPath(film.querySelector('audio').src), path.join(root, recording));
  assert(fs.readFileSync(path.join(root, recording)).equals(fromGit(recording)), recording + ' changed');
}

function checkLinks(doc, filename) {
  ids.set(filename, new Set([...doc.querySelectorAll('[id]')].map(e => e.id)));
  for (const tag of doc.querySelectorAll('[href], [src]')) {
    const url = new URL(tag.getAttribute('href') ?? tag.getAttribute('src'), doc.URL);
    if (url.protocol !== 'file:') continue;
    const target = fileURLToPath(url);
    assert(fs.existsSync(target), filename + ' links to missing ' + target);
    if (path.dirname(target) === path.join(root, 'assets') && /\.(js|css)$/.test(target)) {
      const version = createHash('sha256').update(fs.readFileSync(target)).digest('hex').slice(0, 12);
      assert.equal(url.searchParams.get('v'), version, filename + ' stale ' + target);
    }
    if (url.hash && target.endsWith('.html')) links.push([filename, target, decodeURIComponent(url.hash.slice(1))]);
  }
}

// Keep the GitHub language tables in sync with the published film pages and files.
function checkFilmGuides(doc, code, slug, short) {
  const site = 'https://industrialdata.org/' + (code ? code+'/' : '');
  const film = site+'films/'+slug+'/';
  const folder = path.join(root,'films',slug);
  const guideRow = directory => {
    const readme = path.join(directory,'README.md');
    const rows = fs.readFileSync(readme,'utf8').split('\n').filter(line => line.startsWith('| ') && line.includes('](https://industrialdata.org/'));
    assert.equal(rows.length,Object.keys(editions).length, readme);
    const row = rows[Object.keys(editions).indexOf(code)];
    assert(row.includes(']('+film+')'), readme+' missing '+film);
    if (!code) assert.match(row,/English \(original\)/);
    return row;
  };
  const index = guideRow(root), production = guideRow(folder);
  if (short) {
    assert(index.includes(']('+site+'#short)') && index.includes(']('+site+')'), site);
  } else {
    const player = '['+doc.querySelector('h1').textContent+']('+film+')';
    assert(index.includes(player) && production.includes(player), player);
  }
  const links = short ? '.short-transcript a' : '.movie-meta a';
  for (const element of doc.querySelectorAll('video, '+links)) {
    const target = path.relative(folder,fileURLToPath(element.src || element.href)).split(path.sep).join('/');
    assert(production.includes(']('+target+')'), slug+' guide missing '+target);
  }
}

// Exercise the real Three.js scene builders after the fallback-player test.
// No GPU is needed to inspect the strings passed to the texture canvases.
function checkSceneLabels(dom, film, scenes, file) {
  const w = dom.window;
  const vendor = w.document.querySelector('script[src*="/vendor/three-"]');
  const gradient = () => ({addColorStop() {}});
  const painted = [];
  w.HTMLCanvasElement.prototype.getContext = () => ({
    measureText: text => ({width:String(text).length*32}),
    fillText: value => painted.push(value),
    createLinearGradient:gradient, createRadialGradient:gradient, fillRect() {}
  });
  const warn = w.console.warn;
  w.console.warn = () => {};
  try {
    vm.runInContext(fs.readFileSync(fileURLToPath(vendor.src),'utf8'),dom.getInternalVMContext());
  } finally { w.console.warn = warn; }
  const lookup = w.SiteLanguage.label;
  const unchanged = /^(?:ID|F?PC\d|ΔₜP \(bar\)|\d+ min|VapourPressure|(?:TempC?|FlowC|ΔPressureC)\d+.*|DOI .+)$/;
  w.SiteLanguage.label = value => {
    const key = value.trim().replace(/\s+/g,' ');
    const result = lookup(key);
    // Names, citations, physical units and source tags survive translation.
    if (result === key && /[a-z]{2}/i.test(key) && !unchanged.test(key) &&
        !Object.hasOwn(w.SiteLabels,key) && !/(?:Imanol|Mattia|Perez-Galvan|Chanona|Navarro-Brull|Engineering \/ 20)/.test(key)) {
      assert.fail(file+' missing Three.js translation for '+key);
    }
    return result;
  };
  for (const scene of scenes) {
    const count = painted.length;
    const drawing = w.createPaperScene(film.dataset.film,scene);
    for (const t of [0,.5,.8,1]) drawing.animate(t);
    drawing.dispose();
    assert(painted.length>count,file+' empty scene '+scene.title);
  }
  w.SiteLanguage.label = lookup;
}

function inspect(file, width, counts) {
  const first = file.split('/')[0];
  const code = Object.hasOwn(editions, first) ? first : '';
  const spanish = code === 'es', extra = !!code && !spanish;
  const comma = ['es','fr','it','pt-br'].includes(code);
  const original = code ? file.slice(code.length+1) : file;
  const suffix = code ? '-'+code : '';
  const filename = path.resolve(root, file);
  const html = fs.readFileSync(filename, 'utf8');
  const dom = new JSDOM(html, {runScripts:'outside-only', pretendToBeVisual:true, url:pathToFileURL(filename).href});
  const w = dom.window, d = w.document;
  const one = (selector, parent=d) => parent.querySelector(selector);
  const all = (selector, parent=d) => [...parent.querySelectorAll(selector)];
  const errors = [];
  let fallback = false;
  w.console.warn = (message, error) => {
    if (message === 'Using the illustrated summary fallback.' && error?.message === 'THREE is not defined') fallback = true;
    else console.warn(message, error);
  };
  w.addEventListener('error', event => errors.push(event.error));
  w.ResizeObserver = class { observe() {} };
  w.matchMedia = () => ({matches:false, addEventListener() {}});
  w.Element.prototype.getBoundingClientRect = () => ({width, height:245, left:0, top:0});
  Object.defineProperty(w.Element.prototype, 'clientWidth', {get:() => width});

  function check(element) {
    assert(element?.textContent.trim(), file + ' empty visual or feedback');
    const invalid = element.innerHTML.match(/.{0,30}(?:NaN|undefined|Infinity).{0,30}/);
    assert(!invalid, file + ' invalid output ' + invalid?.[0]);
  }
  function checkSubtitles(video, slug, kind) {
    const tracks = all('track', video);
    // Dubs have open captions. Only the original offers switchable translations.
    const languages = code ? [] : Object.entries(editions).filter(([dir]) => dir);
    assert.deepEqual(tracks.map(track => track.srclang), languages.map(([,tag]) => tag), file);
    for (const [i,track] of tracks.entries()) {
      const [dir,tag] = languages[i];
      assert.equal(track.label,one('a.language[hreflang="'+tag+'"]').textContent);
      assert.equal(track.kind,'subtitles');
      assert(!track.default);
      const spanishTrack = {'ten-high':'Ten-High.es.vtt', 'the-fourth-point':'The-Fourth-Point.es.vtt'};
      const name = dir==='es' && spanishTrack[slug] ? spanishTrack[slug] : kind+'-'+dir+'.vtt';
      // The short in the header lives in an inert template until first playback.
      const url = new URL(track.getAttribute('src'), d.URL);
      assert.equal(fileURLToPath(url),path.join(root,'films',slug,'captions',name));
      const vtt = fs.readFileSync(fileURLToPath(url),'utf8');
      assert(vtt.startsWith('WEBVTT\n\n') && vtt.includes(' --> '), name);
      for (const timing of vtt.split('\n').filter(line => line.includes(' --> '))) {
        assert(timing.includes(' line:3%'), name+' overlaps the English captions');
      }
      assert.equal(url.searchParams.get('v'),createHash('sha256').update(vtt).digest('hex').slice(0,12));
    }
  }
  try {
    if (width === 275) {
      checkLinks(d, filename);
      assert.equal(d.documentElement.lang, editions[code]);
      assert.equal(all('a.language').length, Object.keys(editions).length-1);
      const films = one('.navlinks .films');
      check(films);
      if (!extra) assert.equal(films.textContent, spanish ? 'Películas' : 'Films');
      assert.equal(films.previousElementSibling.hash, '#publications');
      assert.equal(films.nextElementSibling.hash, '#software');
      assert.equal(films.hash, '#short');
      assert.equal(fileURLToPath(films.href), path.join(root,code,'index.html'));
      if (original !== 'index.html') {
        const dialog = one('#short-player').content.querySelector('dialog.short-screen');
        const target = selector => fileURLToPath(new URL(dialog.querySelector(selector).getAttribute(
          selector==='video'?'src':'href'),d.URL));
        assert.equal(target('video'),path.join(root,'films/three-points/watch','short'+suffix+'.mp4'));
        const poster = new URL(dialog.querySelector('video').getAttribute('poster'),d.URL);
        assert.equal(fileURLToPath(poster),path.join(root,'films/three-points/watch','short'+(extra?suffix:'')+'.webp'));
        checkSubtitles(one('video',dialog),'three-points','short');
        assert.equal(target('.watch-link'),path.join(root,code,'films/three-points/index.html'));
        assert(dialog.querySelector('button').getAttribute('aria-label'));
        if (!extra) assert.equal(dialog.querySelector('button').getAttribute('aria-label'),spanish?'Cerrar vídeo':'Close video');
      }
      assert.equal(one('link[rel=canonical]').href, 'https://industrialdata.org/'+file.replace(/index\.html$/, ''));
      for (const [dir,language] of Object.entries(editions)) {
        const alt = one('link[hreflang="'+language+'"]');
        assert.equal(alt.href, 'https://industrialdata.org/'+(dir ? dir+'/' : '')+original.replace(/index\.html$/, ''));
        if (dir !== code) {
          const link = one('a.language[hreflang="'+language+'"]');
          assert.equal(fileURLToPath(link.href),path.join(root,dir,original));
        }
      }
      if (original==='index.html' || original.startsWith('films/')) {
        const short = original==='index.html';
        const video = one('video');
        const slug = short ? 'three-points' : original.split('/')[1];
        const name = (short?'short':'widescreen')+suffix;
        checkFilmGuides(d,code,slug,short);
        checkSubtitles(video,slug,short?'short':'widescreen');
        assert.equal(fileURLToPath(video.src),path.join(root,'films',slug,'watch',name+'.mp4'));
        assert(fs.existsSync(fileURLToPath(video.poster)));
        const poster = spanish && slug==='three-points' ? name.slice(0,-3) : name;
        assert.equal(fileURLToPath(video.poster),path.join(root,'films',slug,'watch',poster+'.webp'));
        assert(video.controls && video.playsInline && !video.autoplay);
        assert.equal(video.preload,'none');
        const filmPage = name => path.join(root,code,'films',name,'index.html');
        if (short) {
          const files = extra ? [name+'.txt', name+'.vtt'] : spanish
            ? ['Guion-Short-es.txt', 'Tres-puntos-menos-Short.es.srt']
            : ['Short-recording-script.txt', 'Three-Points-Short-Credits.en.srt'];
          assert.deepEqual(all('.short-transcript a').map(link=>fileURLToPath(link.href)),
            files.map(item=>path.join(root,'films',slug,'captions',item)));
          assert.equal(fileURLToPath(one('.watch-link').href),filmPage('three-points'));
          for(const later of trilogy.slice(1)) assert(!one('a[href*="films/'+later+'/"]'));
        } else {
          assert.equal(one('.movie-meta a[download]').href,video.src);
          for (const media of new Set([video.src,video.poster,one('.movie-meta a:not([download])').href,
                                       ...all('video track').map(track=>track.src)])) {
            const url = new URL(media);
            const digest = createHash('sha256').update(fs.readFileSync(fileURLToPath(url))).digest('hex');
            assert.equal(url.searchParams.get('v'),digest.slice(0,12),file+' stale media '+url.pathname);
          }
          assert.equal(fileURLToPath(one('.movie-meta a:not([download])').href),
            path.join(root,'films',slug,'captions',extra?name+'.txt':spanish?'Guion-es.txt':'Recording-script.txt'));
          const captions = one('.movie-meta a[href*=".vtt"], .movie-meta a[href*=".srt"]');
          const subtitle = extra ? name+'.vtt' : (slug==='three-points'
            ? (spanish ? 'Tres-puntos-menos' : 'Three-Points-3D')
            : (slug==='ten-high' ? 'Ten-High' : 'The-Fourth-Point'))+'.'+editions[code]+'.srt';
          assert.equal(fileURLToPath(captions.href),path.join(root,'films',slug,'captions',subtitle));
          assert(captions.hasAttribute('download'));
          if (!code) assert.match(one('.movie-meta span').textContent,/English original/);
          const episode = trilogy.indexOf(slug);
          if (episode < trilogy.length-1) {
            assert.equal(fileURLToPath(one('.watch-link').href),filmPage(trilogy[episode+1]));
            assert(one('link[href*="assets/movie.css"]'));
          } else assert(!one('.watch-link'));
          if (episode > 0) {
            assert.equal(fileURLToPath(one('.back').href),filmPage(trilogy[episode-1]));
          }
        }
      }
      if (code) {
        const source = fs.readFileSync(path.join(root, original),'utf8');
        for (const script of all('[data-explorer] script')) {
          assert(source.includes(script.textContent), file+' changed embedded scenario data');
        }
        for (const tag of all('h1, .lesson > .lead, .evidence .caption, .film-transcript li p:first-of-type')) {
          if (extra && tag.matches('h1')) continue; // Short titles may be cognates.
          assert(!source.includes('>'+tag.innerHTML+'<'), file+' missing translation of '+tag.textContent);
        }
        for (const link of all('a[href]')) {
          if (link.protocol!=='file:' || !link.pathname.endsWith('.html') || link.matches('.language')) continue;
          assert(fileURLToPath(link.href).startsWith(path.join(root,code) + path.sep), file+' leaves edition at '+link.href);
        }
      }
    }
    // Omit Three.js to exercise the still-image fallback in a DOM without WebGL.
    for (const script of all('script[src]')) {
      const src = fileURLToPath(script.src);
      if (src.includes('/vendor/')) continue;
      vm.runInContext(fs.readFileSync(src, 'utf8'), dom.getInternalVMContext(), {filename:src});
    }
    const film = one('[data-film]');
    if (film) {
      const scenes = JSON.parse(one('script[type="application/json"]', film).textContent);
      assert(fallback && !one('.film-still', film).hidden, file + ' did not load the illustrated fallback');
      assert.equal(scenes.length, 12);
      if (code) {
        const recording = (extra ? code+'-' : '')+film.dataset.film+'.mp3';
        assert.equal(fileURLToPath(one('audio',film).src),path.join(root,'assets/narration',recording));
        const transcript = all('.film-transcript li p:first-of-type', film);
        assert.deepEqual(transcript.map(p=>p.textContent), scenes.map(s=>s.captions.join(' ')), file+' transcript and subtitles differ');
      }
      if (base && !code && width === 275) verifyNarration(file, html, film, scenes);
      const slider = one('input[type="range"]', film);
      const stillVersion = new URL(one('.film-still', film).src).search;
      assert.match(stillVersion, /^\?v=[0-9a-f]{12}$/);
      assert.equal(slider.max, '120');
      one('audio', film).pause = () => {};
      for (const [i, scene] of scenes.entries()) {
        one('[data-jump="' + i * 10 + '"]', film).click();
        assert.equal(one('.film-caption', film).textContent, scene.captions[0]);
        slider.value = i * 10 + 8;
        slider.dispatchEvent(new w.Event('input'));
        assert.equal(one('.film-caption', film).textContent, scene.captions.at(-1));
        const still = one('.film-still', film);
        assert.equal(still.getAttribute('src'), (code?'../':'')+'../assets/film-stills/' + (code?code+'-':'') + film.dataset.film + '-' + (i+1) + '.webp' + stillVersion);
        assert.equal(fs.readFileSync(fileURLToPath(still.src)).toString('ascii', 8, 12), 'WEBP');
        counts.scenes++;
      }
      if (extra && width===275) checkSceneLabels(dom,film,scenes,file);
    }
    for (const button of all('[data-topic]')) {
      button.click();
      assert(!one('[data-topic-panel="' + button.dataset.topic + '"]').hidden);
    }
    if (original === 'index.html') {
      const tower = one('[data-topic-panel="review"]'), dryer = one('[data-topic-panel="batch"]');
      const select = one('select', tower), run = one('select', dryer);
      assert.equal(select.length, 23);
      assert.equal(run.length, 71);
      assert.equal(all('[data-tag]', tower).length, select.length);
      const ranks = new Set();
      for (const option of select.options) {
        select.value = option.value;
        select.dispatchEvent(new w.Event('change'));
        assert.equal(one('.probe.active', tower).dataset.tag, option.value);
        const rank = one('[data-rank]', tower).textContent.match(extra ? /(\d+)\/23/ : spanish ? /Puesto (\d+) de 23/ : /Rank (\d+) of 23/);
        ranks.add(Number(rank[1]));
        check(one('[data-trend=sensor]', tower));
      }
      assert.equal(ranks.size, 23);
      one('[data-tag=FlowC1]', tower).dispatchEvent(new w.MouseEvent('click', {bubbles:true}));
      one('[data-trend=sensor] svg', tower).dispatchEvent(new w.KeyboardEvent('keydown', {key:'Home'}));
      assert.equal(one('time', tower).dateTime, '2016-08-21');
      assert.equal(one('[data-value=yield]', tower).textContent, comma ? '69,40%' : '69.40%');
      assert.equal(one('[data-value=sensor]', tower).textContent, comma ? '509,78 std m³/h' : '509.78 std m³/h');
      assert.equal(one('[data-trend=yield] svg', tower).getAttribute('aria-valuenow'), '1');
      assert.equal(one('[data-value=solvent]', dryer).textContent, comma ? '4,30%' : '4.30%');
      one('[data-trend=charge] svg', dryer).dispatchEvent(new w.KeyboardEvent('keydown', {key:'Home'}));
      assert.equal(one('[data-value=solvent]', dryer).textContent, comma ? '4,98%' : '4.98%');
      for (const button of all('.scale button', dryer)) {
        button.click();
        check(one('[data-trend=dryer]', dryer));
        assert.equal(button.getAttribute('aria-pressed'), 'true');
      }
      all('.figure-choices button', tower).at(-1).click();
      const search = one('.article-plot input[type=range]', tower);
      search.value = search.max;
      search.dispatchEvent(new w.Event('input'));
      assert.match(one('.article-plot', tower).textContent, extra ? /100/ : spanish ? /Ensayo 100/ : /Trial 100/);
    }
    for (const button of all('[data-filter]')) {
      button.click();
      const year = button.dataset.filter;
      assert.equal(all('.card:not([hidden])').length, all('.card').filter(c => year === 'all' || c.dataset.year === year).length);
    }
    for (const figure of all('.article-graphic')) {
      const plot = one('.article-plot', figure);
      check(plot);
      for (const button of all('button', figure)) {
        button.click();
        check(plot);
        counts.switches++;
      }
      counts.figures++;
    }
    for (const explorer of all('[data-explorer]')) {
      const data = JSON.parse(one('script', explorer).textContent), plot = one('.evidence-plot', explorer);
      const names = explorer.dataset.explorer === 'design'
        ? data[0].points.filter(p => p[0].startsWith('X')).map(p => p[0])
        : data.map(v => v.name);
      for (const name of names) {
        const fields = all('fieldset', explorer);
        for (const [i, choice] of name.split(' · ').entries()) {
          const input = all('input', fields[i]).find(r => r.value === choice);
          assert(input, file + ' missing ' + choice);
          input.checked = true;
        }
        one('.scenario-controls', explorer).dispatchEvent(new w.Event('change', {bubbles:true}));
        check(plot);
        const takeaway = one('.interpretation', explorer);
        check(takeaway);
        if (explorer.dataset.explorer !== 'design') {
          const key = JSON.stringify([original, explorer.dataset.explorer, name]);
          if (!code) observations.set(key,takeaway.textContent);
          if (extra) {
            const source = observations.get(key);
            assert(source && Object.hasOwn(w.SiteLabels,source), file+' missing observation '+source);
            assert.equal(takeaway.textContent,w.SiteLabels[source],file+' stale observation '+name);
          }
        }
        const svg = one('svg', plot);
        if (svg) {
          svg.dispatchEvent(new w.KeyboardEvent('keydown', {key:'End'}));
          svg.dispatchEvent(new w.MouseEvent('pointerdown', {clientX:80, clientY:100}));
          check(one('output', plot));
        }
        counts.scenarios++;
      }
    }
    for (const button of all('[data-answer]')) {
      button.click();
      check(one('.feedback'));
      counts.answers++;
    }
    if (errors.length) throw errors[0];
  } finally {
    w.close();
  }
}

for (const width of [275, 760]) {
  const counts = {pages:pages.length, figures:0, switches:0, scenarios:0, scenes:0, answers:0};
  for (const file of pages) inspect(file, width, counts);
  console.log(width + 'px', counts);
}
for (const [from, to, fragment] of links) {
  assert(ids.get(to)?.has(fragment), from + ' links to missing ' + to + '#' + fragment);
}
