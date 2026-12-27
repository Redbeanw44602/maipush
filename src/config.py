import os

from dotenv import load_dotenv

load_dotenv()


class Config:
    MAISERVER_API = os.getenv('MAISERVER_API', 'http://127.0.0.1:8080')
    POLLING_INTERVAL_SECONDS = int(os.getenv('POLLING_INTERVAL_SECONDS', 300))
    THUMBNAIL_MAX_HEIGHT = int(os.getenv('THUMBNAIL_MAX_HEIGHT', 300))
    THUMBNAIL_SAVE_EXT = os.getenv('THUMBNAIL_SAVE_EXT', 'png')
    LAST_PLAY_TIME_FILE = os.getenv('LAST_PLAY_TIME_FILE', 'last_play_time.state')
    CACHE_DIR = os.getenv('CACHE_DIR', 'cache')
    ASSETS_DIR = os.getenv('ASSETS_DIR', 'assets')

    TELEGRAM_API_ID = os.getenv('TELEGRAM_API_ID')
    TELEGRAM_API_HASH = os.getenv('TELEGRAM_API_HASH')
    TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
    TELEGRAM_USER_SESSION_FILE = os.getenv('TELEGRAM_USER_SESSION_FILE', 'user.session')
    TELEGRAM_BOT_SESSION_FILE = os.getenv('TELEGRAM_BOT_SESSION_FILE', 'bot.session')
    TELEGRAM_CHANNEL = os.getenv('TELEGRAM_CHANNEL')
    TELEGRAM_SCORE_RANK_EMOJI_STYLE = os.getenv('TELEGRAM_SCORE_RANK_EMOJI_STYLE', 'circle')

    DX_RATING_RISING = int(os.getenv('DX_RATING_RISING', 0))
    DX_RATING_RISING_DEFAULT_FONT_PATH = os.getenv(
        'DX_RATING_RISING_DEFAULT_FONT_PATH', '/usr/share/fonts/TTF/OpenSans-Bold.ttf'
    )

    BILIBILI = int(os.getenv('BILIBILI', 0))
    BILIBILI_COOKIES = os.getenv('BILIBILI_COOKIES', 'bilibili_cookies.state')
    BILIBILI_SEARCH_LIMIT = int(os.getenv('BILIBILI_SEARCH_LIMIT', 20))
    BILIBILI_RESULT_LIMIT = int(os.getenv('BILIBILI_RESULT_LIMIT', 8))

    GEMINI = int(os.getenv('GEMINI', 0))
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
    GEMINI_ENTERPRISE = int(os.getenv('GEMINI_ENTERPRISE', 0))
    GEMINI_MODEL = os.getenv('GEMINI_MODEL', 'gemini-3.1-flash-lite')
    GEMINI_THINKING_EFFORT = os.getenv('GEMINI_THINKING_EFFORT', 'minimal')
