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
const { released, films: catalog } = require('./films/release.json');
assert.deepEqual(catalog.map(film=>film.slug), trilogy);
assert(Number.isInteger(released) && released >= 1 && released <= trilogy.length);
const originals = ['index.html', 'credits.html', 'privacy.html', 'films/index.html', ...trilogy.map(slug=>'films/'+slug+'/index.html'), ...fs.readdirSync(path.join(root, 'publications'), {recursive:true})
  .filter(name => name.endsWith('.html')).map(name => 'publications/' + name)];
const editions = {'':'en', es:'es', fr:'fr', it:'it', 'pt-br':'pt-BR', ja:'ja', zh:'zh-Hans', hi:'hi', de:'de'};
const repositories = {
  review: 'https://github.com/industrial-data/predictor-explainer/blob/main/code/python-only/Dist_column_SHAP.ipynb',
  batch: 'https://github.com/industrial-data/predictor-explainer',
  noise: 'https://github.com/industrial-data/all-you-need-is-noise'
};
const videos = require('./i18n/youtube.json');
const withheld = Object.values(videos).flatMap(ids => trilogy.slice(released)
  .flatMap(slug => [ids[slug], ids[slug+'-short']])).filter(Boolean);
const pages = Object.keys(editions).flatMap(code => originals.map(name => code ? code+'/'+name : name));
const base = process.argv[2];
const ids = new Map(), links = [], observations = new Map();
let surveyUrl;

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
    if (path.dirname(target) === path.join(root, 'assets') && /\.(js|css|svg)$/.test(target)) {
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
    const rows = fs.readFileSync(readme,'utf8').split('\n').filter(line => line.startsWith('| ') && line.includes('](https://industrialdata.org/') && line.includes('/films/'));
    assert.equal(rows.length,Object.keys(editions).length, readme);
    const row = rows[Object.keys(editions).indexOf(code)];
    assert(row.includes(']('+film+')'), readme+' missing '+film);
    if (!code) assert.match(row,/English \(original\)/);
    return row;
  };
  const index = guideRow(root);
  if (short) {
    assert(index.includes(']('+site+'#short)') && index.includes(']('+site+')'), site);
  } else {
    const player = '['+doc.querySelector('h1').textContent+']('+film+')';
    assert(index.includes(player), player);
  }
  assert(fs.readFileSync(path.join(folder,'README.md'),'utf8').includes('../blender/'+slug+'/'));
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
  const comma = ['es','fr','it','pt-br','de'].includes(code);
  const original = code ? file.slice(code.length+1) : file;
  const collection = original === 'films/index.html';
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
  // jsdom lacks the native dialog lifecycle used by the Short.
  w.HTMLDialogElement.prototype.showModal ??= function () { this.open = true; };
  w.HTMLDialogElement.prototype.close ??= function () {
    this.open = false;
    this.dispatchEvent(new w.Event('close'));
  };
  w.matchMedia = () => ({matches:false, addEventListener() {}});
  w.Element.prototype.getBoundingClientRect = () => ({width, height:245, left:0, top:0});
  Object.defineProperty(w.Element.prototype, 'clientWidth', {get:() => width});

  function check(element) {
    assert(element?.textContent.trim(), file + ' empty visual or feedback');
    const invalid = element.innerHTML.match(/.{0,30}(?:NaN|undefined|Infinity).{0,30}/);
    assert(!invalid, file + ' invalid output ' + invalid?.[0]);
  }
  function checkPlayer(link, slug, kind) {
    const notice = d.getElementById(link.getAttribute('aria-describedby'));
    assert(notice?.matches('.video-privacy') && notice.textContent.includes('YouTube'), file);
    assert.equal(one('a', notice).href, one('footer a[href$="privacy.html"]').href, file);
    const id = link.dataset.youtube;
    assert.match(id, /^[a-zA-Z0-9_-]{11}$/);
    const key=slug+(kind==='short'?'-short':'');
    assert.equal(id,videos[code]?.[key] || videos.en[key]);
    assert.equal(Boolean(link.dataset.captioned),Boolean(videos[code]?.[key]));
    assert.equal(link.getAttribute('href'), 'https://www.youtube.com/watch?v='+id);
    if (link.hasAttribute('aria-labelledby')) {
      for (const id of link.getAttribute('aria-labelledby').split(' ')) check(d.getElementById(id));
    } else assert(link.getAttribute('aria-label'));
    const url = new URL(link.querySelector('img').getAttribute('src'),d.URL);
    const poster = collection && !code ? 'cover.webp' : kind+(code?'-'+code:'')+'.webp';
    assert.equal(fileURLToPath(url),path.join(root,'films',slug,'watch',poster));
    assert.equal(url.searchParams.get('v'),createHash('sha256').update(fs.readFileSync(fileURLToPath(url))).digest('hex').slice(0,12));
  }
  function checkPreview(container, slug) {
    assert(!one('.screening, .play, .movie-meta, .episode-short, iframe, video, time, [data-youtube]', container), file);
    check(one('.film-subscribe',container));
    const cover = new URL(one('img',container).src);
    const poster = code ? 'widescreen-'+code+'.webp' : 'cover.webp';
    assert.equal(fileURLToPath(cover), path.join(root,'films',slug,'watch',poster));
    assert.equal(cover.searchParams.get('v'),createHash('sha256').update(fs.readFileSync(cover)).digest('hex').slice(0,12));
    const label = one('.film-preview span, .film-announcement small', container);
    check(label);
    assert.equal(label.textContent.trim()==='Coming soon', !code, file);
  }
  try {
    if (width === 275) {
      checkLinks(d, filename);
      const icons = all('link[rel="icon"]');
      assert.equal(icons.length, 1, file);
      assert.equal(fileURLToPath(icons[0].href), path.join(root, 'assets', 'signal-id.svg'), file);
      for (const section of ['header', 'footer']) {
        const logo = one(section + ' .brand img.mark');
        assert.equal(logo.src, icons[0].href, file);
        assert.equal(logo.getAttribute('alt'), '', file);
      }
      const downloads = '.short-transcript, a[href*="captions/"], a[href*=".srt"]';
      assert(!one(downloads), file + ' exposes a transcript or SRT link');
      assert.equal(d.documentElement.lang, editions[code]);
      const privacy = one('footer a[href$="privacy.html"]');
      assert.equal(fileURLToPath(privacy.href), path.join(root,code,'privacy.html'), file);
      const subscriptions = all('footer .subscribe-links a[rel~="noreferrer"]');
      assert.deepEqual(subscriptions.map(a => a.href), [
        'https://industrialdata.substack.com/subscribe',
        'https://www.youtube.com/@Industrial_Data?sub_confirmation=1'
      ], file);
      assert(!one('[src*="substack.com"], footer iframe, footer form'), file);
      for (const id of withheld) assert(!html.includes(id), file+' exposes '+id);
      for (const link of all('.film-subscribe')) {
        assert.equal(link.href, subscriptions[1].href, file);
        assert.equal(link.textContent, subscriptions[1].textContent, file);
      }
      const hasSurvey = original === 'index.html' || original.startsWith('films/') ||
        /^publications\/[^/]+\.html$/.test(original);
      const forms = all('[href*="forms.cloud.microsoft"], [src*="forms.cloud.microsoft"]');
      assert.equal(forms.length, original === 'index.html' ? 2 : hasSurvey ? 1 : 0, file);
      if (hasSurvey) {
        const link = one('#survey a.btn');
        assert(link.matches('#survey a.btn[hreflang="en"][rel~="noreferrer"]'), file);
        assert.match(link.href, /^https:\/\/forms\.cloud\.microsoft\/Pages\/ResponsePage\.aspx\?id=[\w.-]+$/, file);
        surveyUrl ??= link.href;
        assert.equal(link.href, surveyUrl, file);
        assert.equal(one('#survey .survey-privacy a').href, privacy.href+'#survey', file);
        assert(one('link[href*="assets/survey.css"]'), file);
        if (original === 'index.html') {
          const top = one('.intro .actions a.btn[hreflang="en"][rel~="noreferrer"]');
          assert.equal(top.href, surveyUrl, file);
          assert.equal(top.title, one('#survey small').textContent.trim(), file);
        }
      }
      if (original === 'privacy.html') {
        assert.equal(one('h1').textContent, privacy.textContent);
        assert.match(one('main').textContent, /Google Analytics/);
        assert.match(one('main').textContent, /YouTube/);
        assert.match(one('main').textContent, /Microsoft Forms/);
        assert.match(one('#subscriptions + p').textContent, /Substack/);
        const language = code === 'zh' ? 'zh-CN' : editions[code];
        assert.equal(one('main a[rel="noreferrer"]').href, 'https://policies.google.com/privacy?hl='+language);
      }
      assert.equal(all('a.language').length, Object.keys(editions).length-1);
      const films = one('.navlinks .films');
      check(films);
      if (!extra) assert.equal(films.textContent, spanish ? 'Películas' : 'Films');
      assert.equal(films.previousElementSibling.hash, '#publications');
      assert.equal(films.nextElementSibling.hash, '#authors');
      assert(!one('#software, [href$="#software"], .navlinks [href*="github.com"], [href*="JMP-MES-connector"]'), file);
      if (original === 'index.html') {
        assert.equal(all('.card .repo-link').length, Object.keys(repositories).length, file);
        for (const [paper, repo] of Object.entries(repositories)) {
          const card = one(`.card a[href="publications/${paper}.html"]`).closest('.card');
          assert.equal(one('.repo-link', card).href, repo, file);
        }
      } else if (original.startsWith('publications/')) {
        const [, paper, lesson] = original.match(/^publications\/(\w+)(\/.*)?\.html$/);
        const link = one(lesson ? '.lesson .source .repo-link' : '.guide-links .repo-link');
        const repo = repositories[paper];
        assert(link && repo, file);
        if (lesson && paper === 'noise') {
          assert(link.href === repo || link.href.startsWith(repo+'/tree/main/'), file);
        } else assert.equal(link.href, repo, file);
      }
      assert.equal(films.hash, '');
      assert.equal(fileURLToPath(films.href), path.join(root,code,'films/index.html'));
      assert.equal(films.getAttribute('aria-current'), collection ? 'page' : null);
      assert(!one('#short-player'));
      assert.equal(one('link[rel=canonical]').href, 'https://industrialdata.org/'+file.replace(/index\.html$/, ''));
      for (const [dir,language] of Object.entries(editions)) {
        const alt = one('link[hreflang="'+language+'"]');
        assert.equal(alt.href, 'https://industrialdata.org/'+(dir ? dir+'/' : '')+original.replace(/index\.html$/, ''));
        if (dir !== code) {
          const link = one('a.language[hreflang="'+language+'"]');
          assert.equal(fileURLToPath(link.href),path.join(root,dir,original));
        }
      }
      if (collection) {
        const items = all('.film-list article');
        assert.equal(items.length, trilogy.length);
        for (const [i,slug] of trilogy.entries()) {
          const article = items[i];
          const target = path.join(root,code,'films',slug,'index.html');
          const detail = fs.readFileSync(target, 'utf8');
          assert.equal(one('h2', article).textContent, detail.match(/<h1>(.*?)<\/h1>/)[1]);
          if (i >= released) {
            checkPreview(article, slug);
            assert(!one('.film-info',article));
            continue;
          }
          assert.equal(fileURLToPath(one('.film-info', article).href),target);
          assert.equal(one('time', article).textContent, detail.match(/class="movie-meta"><span>(.*?)<\/span>/)[1]);
          checkPlayer(one('.screening',article),slug,'widescreen');
        }
      } else if (original==='index.html' || original.startsWith('films/')) {
        const short = original==='index.html';
        const slug = short ? 'three-points' : original.split('/')[1];
        const kind = short ? 'short' : 'widescreen';
        checkFilmGuides(d,code,slug,short);
        const episode = trilogy.indexOf(slug);
        if (episode < released) checkPlayer(one('.movie .play'),slug,kind);
        assert(!one('.movie video, .movie iframe'));
        const filmPage = name => path.join(root,code,'films',name,'index.html');
        if (short) {
          assert.equal(fileURLToPath(one('.watch-link').href),filmPage('three-points'));
          for(const later of trilogy.slice(1)) assert(!one('a[href*="films/'+later+'/"]'));
        } else if (episode >= released) {
          checkPreview(one('main'),slug);
          assert(!one('.watch-link, a[href*="youtube.com/watch"]'), file);
          assert.equal(one('.back').href,films.href);
        } else {
          if (!code || videos[code]?.[slug+'-short']) checkPlayer(one('.episode-short .play'),slug,'short');
          const metadata = all('.movie-meta');
          const players = all('.movie .play');
          assert.equal(metadata.length, players.length);
          metadata.forEach((row, i) => {
            assert.deepEqual(all('a', row).map(a => a.href), [players[i].href], file);
          });
          if (episode < released-1) {
            assert.equal(fileURLToPath(one('.watch-link').href),filmPage(trilogy[episode+1]));
            assert(one('link[href*="assets/movie.css"]'));
          } else assert(!one('.watch-link'));
          assert.equal(Boolean(one('.next-release .film-subscribe')), episode === released-1 && released < trilogy.length);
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
        const translatedText = 'h1, .lesson > .lead, .evidence .caption, .film-transcript li p:first-of-type, ' +
          '.intro .actions a[hreflang], .survey h2, .survey a, .survey small, .survey p, .lesson #survey ~ p, ' +
          '.subscriptions h2, .subscriptions p, .subscribe-links a';
        for (const tag of all(translatedText)) {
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
    assert(!one('.navlinks .films').hasAttribute('aria-haspopup'));
    if (collection) {
      for (const link of all('.screening')) {
        assert(!one('iframe'));
        link.click();
        const dialog = one('.trilogy-screen[open]');
        const frame = one('iframe', dialog);
        assert.equal(frame.title, one('h2', link.closest('article')).textContent);
        const url = new URL(frame.src);
        assert.equal(url.origin,'https://www.youtube-nocookie.com');
        assert.equal(url.pathname, '/embed/'+link.dataset.youtube);
        assert.equal(url.searchParams.get('hl'),editions[code]);
        assert(!url.searchParams.has('cc_load_policy'));
        one('button',dialog).click();
        assert(!one('dialog[open],iframe'));
      }
    }
    if (one('.movie .play')) {
      const link = one('.movie .play');
      const isShort = original === 'index.html';
      assert(!one('iframe'));
      link.click();
      const player = one(isShort ? 'dialog[open] iframe' : '.movie iframe');
      assert(player && player.title, file+' missing player');
      const url = new URL(player.src);
      assert.equal(url.origin,'https://www.youtube-nocookie.com');
      assert.equal(url.pathname, '/embed/'+link.dataset.youtube);
      assert.equal(url.searchParams.get('cc_lang_pref'),editions[code].split('-')[0]);
      assert.equal(url.searchParams.get('cc_load_policy'),code && !link.dataset.captioned ? '1' : null);
      if (!isShort) {
        const short = one('.episode-short .play');
        if (short) {
          short.click();
          const frame = one('.episode-short iframe');
          assert(frame && !link.hidden && short.hidden);
          assert.equal(new URL(frame.src).pathname, '/embed/'+short.dataset.youtube);
          assert.equal(all('.movie iframe').length,1);
        }
        assert(!one('dialog[open]'));
      } else {
        const dialog = one('dialog[open]');
        assert.equal(fileURLToPath(one('.watch-link',dialog).href), path.join(root,code,'films/three-points/index.html'));
        one('button',dialog).click();
        assert(!one('dialog[open],iframe'));
      }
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

async function checkPages() {
  for (const width of [275, 760]) {
    const counts = {pages:pages.length, figures:0, switches:0, scenarios:0, scenes:0, answers:0};
    for (const [i,file] of pages.entries()) {
      inspect(file, width, counts);
      // Let jsdom release closed windows and their pending events between batches.
      if ((i+1)%12 === 0) await new Promise(resolve=>setImmediate(resolve));
    }
    console.log(width + 'px', counts);
  }
  for (const [from, to, fragment] of links) {
    assert(ids.get(to)?.has(fragment), from + ' links to missing ' + to + '#' + fragment);
  }
}
checkPages().catch(error=>{ console.error(error); process.exitCode = 1; });
