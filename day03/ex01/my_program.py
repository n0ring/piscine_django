from path import Path


def main():
	folder = Path('output').mkdir_p()
	file = folder / 'hello.txt'
	file.write_text('Hello from path!\n', encoding='utf-8')
	print(file.read_text(encoding='utf-8'), end='')


if __name__ == '__main__':
	try:
		main()
	except OSError as error:
		raise SystemExit(f'File error: {error}')
