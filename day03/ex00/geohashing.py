import sys


def valid_date(date: str) -> bool:
	if len(date) != 10 or date[4] != '-' or date[7] != '-':
		return False
	if not date.isascii() or not (date[:4] + date[5:7] + date[8:]).isdigit():
		return False
	year, month, day = map(int, date.split('-'))
	leap = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
	days = [31, 29 if leap else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
	return year > 0 and 1 <= month <= 12 and 1 <= day <= days[month - 1]


def main():
	if len(sys.argv) not in (4, 5):
		sys.exit('Usage: python3 geohashing.py latitude longitude YYYY-MM-DD DJIA')
	try:
		latitude = float(sys.argv[1])
		longitude = float(sys.argv[2])
	except ValueError:
		sys.exit('Latitude and longitude must be numbers.')
	if not -90 <= latitude <= 90 or not -180 <= longitude <= 180:
		sys.exit('Latitude must be in [-90, 90] and longitude in [-180, 180].')

	if len(sys.argv) == 5:
		date, dow = sys.argv[3:]
	else:
		date, _, dow = sys.argv[3].rpartition('-')
	if not valid_date(date):
		sys.exit('Invalid date. Use YYYY-MM-DD.')
	whole, _, cents = dow.partition('.')
	if not dow.isascii() or not whole.isdigit() or len(cents) != 2 or not cents.isdigit():
		sys.exit('Invalid Dow opening value. Use two decimal places, e.g. 10458.68.')

	import antigravity
	antigravity.geohash(latitude, longitude, f'{date}-{dow}'.encode())


if __name__ == '__main__':
	main()
