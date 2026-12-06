"""Download the latest nflverse schedule/results file (public) into data/raw/."""
import urllib.request
from paths import RAW
URL='https://raw.githubusercontent.com/nflverse/nfldata/master/data/games.csv'
urllib.request.urlretrieve(URL, RAW/'nflverse_games.csv'); print('saved', RAW/'nflverse_games.csv')
