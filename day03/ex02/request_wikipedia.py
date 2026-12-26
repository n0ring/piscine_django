import sys
import requests
import dewiki


def wikipedia(**params):
	response = requests.get(
		'https://en.wikipedia.org/w/api.php',
		params={'format': 'json', 'formatversion': 2, **params},
		headers={'User-Agent': 'PiscineDjango/1.0 (https://github.com/n0ring/piscine_django)'},
		timeout=15
	)
	response.raise_for_status()
	data = response.json()
	if 'error' in data:
		raise ValueError(data['error']['info'])
	return data


def search(term: str):
	data = wikipedia(
		action='query', generator='search', gsrsearch=term, gsrlimit=1,
		gsrinfo='suggestion', redirects=1, prop='extracts',
		explaintext=1, exsectionformat='plain'
	)
	return data.get('query', {})


def get_text(term: str) -> str:
	result = search(term)
	suggestion = result.get('searchinfo', {}).get('suggestion')
	if not result.get('pages') and suggestion:
		result = search(suggestion)
	if not result.get('pages'):
		raise ValueError(f'No article found for "{term}".')

	page = result['pages'][0]
	text = page.get('extract', '').strip()
	if not text:
		data = wikipedia(action='parse', pageid=page['pageid'], prop='wikitext')
		text = dewiki.from_string(data['parse']['wikitext']).strip()
	if not text:
		raise ValueError('The article has no text.')
	return text


def main():
	if len(sys.argv) != 2 or not sys.argv[1].strip():
		sys.exit('Usage: python3 request_wikipedia.py "search term"')
	term = sys.argv[1].strip()
	if '/' in term or '\\' in term:
		sys.exit('The search term cannot contain a path separator.')
	filename = '_'.join(term.split()) + '.wiki'
	text = get_text(term)
	with open(filename, 'w', encoding='utf-8') as file:
		file.write(text + '\n')


if __name__ == '__main__':
	try:
		main()
	except (requests.RequestException, ValueError, OSError) as error:
		sys.exit(f'Error: {error}')
	except (KeyError, TypeError, AttributeError, IndexError):
		sys.exit('Invalid response from Wikipedia.')
