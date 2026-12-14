"""Build each East Quay listing and page from the same release decision."""
from html import escape
import json
from pathlib import Path

SOURCE = Path(__file__).parent / 'films'
SUBSCRIBE = ('<a class="film-subscribe" href="https://www.youtube.com/@Industrial_Data?sub_confirmation=1" '
             'rel="noreferrer">Subscribe on YouTube ↗</a>')


def releases():
    catalog = json.loads((SOURCE/'release.json').read_text())
    films, released = catalog['films'], catalog['released']
    if type(released) is not int or not 1 <= released <= len(films):
        raise ValueError('Set released to the number of available East Quay films')
    videos = json.loads((SOURCE.parent/'i18n/youtube.json').read_text())['en']
    for number, film in enumerate(films, 1):
        slug, title = film['slug'], escape(film['title'])
        summary, duration = escape(film['summary']), film['duration']
        back = '<a class="back" href="../index.html">← Films</a>'
        if number > released:
            poster = f'<div class="film-preview"><img src="../films/{slug}/watch/cover.webp" alt=""><span>Coming soon</span></div>'
            action = SUBSCRIBE
            description = f'Coming soon · {summary}'
            episode = f'''{back}
<section class="film-announcement">
<img src="watch/cover.webp" alt="">
<div><small><i class="dash"></i> Coming soon</small>
<h1>{title}</h1>
<p class="lead">{summary}</p>
{SUBSCRIBE}</div>
</section>'''
        else:
            video = videos[slug]
            url = f'https://www.youtube.com/watch?v={video}'
            minutes, seconds = duration.split(':')
            poster = f'''<a class="screening" href="{url}" aria-describedby="video-privacy" data-youtube="{video}" aria-labelledby="watch-{number} film-{number}">
<img src="../films/{slug}/watch/cover.webp" alt="">
<span id="watch-{number}">Watch the full film</span><time datetime="PT{minutes}M{seconds}S">{duration}</time>
</a>'''
            action = (f'<a class="film-info" href="{slug}/index.html" aria-labelledby="info-{number} film-{number}">'
                      f'<span id="info-{number}">Film details and Short</span> →</a>')
            description = escape(film['description'])
            if number > 1:
                prev = films[number-2]
                label = 'First film' if number == 2 else 'Second film'
                back = f'<a class="back" href="../{prev["slug"]}/index.html">← {label} · {escape(prev["title"])}</a>'
            next_link = ''
            if number < len(films):
                following = films[number]
                name = escape(following['title'])
                if number < released:
                    next_link = (f'<a class="watch-link" href="../{following["slug"]}/index.html">Continue with '
                                 f'<span>{name} · {following["duration"]} →</span></a>')
                else:
                    next_link = f'<div class="next-release"><strong>Coming soon · {name}</strong>{SUBSCRIBE}</div>'
            details = (SOURCE/f'{slug}.html').read_text().strip()
            episode = f'''{back}
<h1>{title}</h1>
<div class="movie">
<a class="play" aria-describedby="video-privacy" data-youtube="{video}" aria-label="Play the full film" href="{url}"><img src="watch/widescreen.webp" alt=""></a>
</div>
<div class="movie-meta"><span>{duration}</span><a href="{url}">YouTube ↗</a></div>
<p class="video-privacy" id="video-privacy">YouTube may record which videos you watch. <a href="../../privacy.html">Privacy</a></p>
{next_link}
{details}'''
        card = f'''<li><article>
{poster}
<h2 id="film-{number}">{title}</h2>
<p>{summary}</p>
{action}
</article></li>'''
        yield slug, card, episode, description
