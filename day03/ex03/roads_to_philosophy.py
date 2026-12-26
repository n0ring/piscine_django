import sys
import requests
from bs4 import BeautifulSoup


def is_article(name: str) -> bool:
	if not name or name in ('.', '..'):
		return False
	if ':' not in name:
		return True
	prefix = name.split(':', 1)[0].lower()
	return not prefix.endswith(' talk') and prefix not in (
		'help', 'special', 'category', 'file', 'image', 'media', 'wikipedia',
		'user', 'talk', 'template', 'portal', 'module', 'mediawiki', 'draft',
		'book', 'timedtext', 'gadget', 'wp', 'project', 'mos'
	)


def article_title(href: str):
	url = requests.utils.urlparse(href)
	if url.netloc not in ('', 'en.wikipedia.org') or url.scheme not in ('', 'http', 'https'):
		return None
	if url.path.startswith('/wiki/'):
		name = url.path[6:]
	elif url.path.startswith('./'):
		name = url.path[2:]
	else:
		return None
	name = requests.utils.unquote(name).replace('_', ' ').strip()
	if not is_article(name) or 'redlink=1' in url.query:
		return None
	return name


def first_link(soup, title: str):
	redirect = soup.select_one('.redirectText a[href], link[rel="mw:PageProp/redirect"]')
	if redirect:
		return article_title(redirect['href'])

	content = soup.find(id='mw-content-text') or soup
	body = content.select_one('.mw-parser-output') or content
	lead = body.select_one('section[data-mw-section-id="0"]') or body
	for tag in lead.find_all(recursive=False):
		if tag.name in ('h2', 'section') or 'mw-heading' in tag.get('class', []):
			break
		if tag.name != 'p':
			continue
		for link in tag.select('a[href]:not(.new, .external, .mw-selflink)'):
			if link.find_parent('sup'):
				continue
			name = article_title(link['href'])
			if name and name != title:
				return name
	return None


def get_page(session, name: str):
	slug = requests.utils.quote(name.replace(' ', '_'), safe="()-,':/")
	response = session.get('https://en.wikipedia.org/wiki/' + slug, timeout=15)
	if response.status_code == 404:
		raise ValueError(f'No article found for "{name}".')
	response.raise_for_status()
	soup = BeautifulSoup(response.content, 'html.parser')
	heading = soup.select_one('#firstHeading, h1')
	if not heading or not heading.get_text(strip=True):
		raise ValueError(f'No article title found for "{name}".')
	title = heading.get_text().strip()
	redirect = soup.select_one('.mw-redirectedfrom a, #redirectsub a')
	titles = [title]
	if redirect:
		alias = redirect.get_text().strip()
		if alias and alias != title:
			titles.insert(0, alias)
	return soup, titles


def roads(session, start: str):
	visited = []
	name = start.replace('_', ' ')
	if not is_article(name):
		raise ValueError('Please give a Wikipedia article title.')
	while name and name not in visited:
		soup, titles = get_page(session, name)
		if not visited and soup.select_one('#disambigbox, meta[property="mw:PageProp/disambiguation"]'):
			raise ValueError('Please give a more specific article title.')
		if any(title in visited for title in titles):
			break
		visited.extend(titles)
		title = titles[-1]
		if title == 'Philosophy':
			print(*visited, sep='\n')
			print(f'{len(visited)} roads from {start} to philosophy !')
			return
		name = first_link(soup, title)
	if name:
		print('It leads to an infinite loop !')
	else:
		print('It leads to a dead end !')


def main():
	if len(sys.argv) != 2 or not sys.argv[1].strip():
		sys.exit('Usage: python3 roads_to_philosophy.py "article title"')
	with requests.Session() as session:
		session.headers['User-Agent'] = 'PiscineDjango/1.0 (https://github.com/n0ring/piscine_django)'
		roads(session, sys.argv[1].strip())


if __name__ == '__main__':
	try:
		main()
	except (requests.RequestException, ValueError) as error:
		sys.exit(f'Error: {error}')
