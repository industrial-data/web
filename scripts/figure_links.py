"""Public links to the repository file and, for Excel workbooks, its contents."""
from html import escape
from urllib.parse import urlsplit


def source_anchors(url, label):
    href = escape(url, quote=True)
    link = f'<a href="{href}">{escape(label)}</a>'
    parts = urlsplit(url)
    if parts.netloc == 'github.com' and '/blob/' in parts.path and parts.path.endswith('.xlsx'):
        path = parts.path.replace('/blob/', '/', 1)
        download = escape('https://raw.githubusercontent.com'+path, quote=True)
        link += f' · <a href="{download}">Download workbook (.xlsx)</a>'
    return link
