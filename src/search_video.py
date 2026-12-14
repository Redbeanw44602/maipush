import time
from collections.abc import Callable
from dataclasses import dataclass

import yt_dlp

from config import Config

MAX_RETRY_TIMES = 10
RETRY_AFTER_SECONDS = 60
QUIET = False


@dataclass
class GenericVideo:
    id: str
    title: str
    description: str
    uploader: str
    thumbnail: str
    webpage_url: str


def _search_bilibili(keyword: str, limit: int) -> list[GenericVideo]:
    options = {
        'quiet': QUIET,
        'noplaylist': True,
        'cookiefile': Config.BILIBILI_COOKIES,
    }

    ret = []

    with yt_dlp.YoutubeDL(options) as ydl:
        results = ydl.extract_info(f'bilisearch{limit}:{keyword}', download=False)

        for video in results.get('entries', []):
            ret.append(
                GenericVideo(
                    video.get('id'),
                    video.get('title'),
                    video.get('description'),
                    video.get('uploader'),
                    video.get('thumbnail'),
                    video.get('webpage_url').replace('http://', 'https://'),
                )
            )

    return ret


def _search_youtube(keyword: str, limit: int = 10) -> list[GenericVideo]:
    options = {
        'quiet': QUIET,
    }

    ret = []

    with yt_dlp.YoutubeDL(options) as ydl:
        search_results = ydl.extract_info(f'ytsearch{limit}:{keyword}', download=False)
        assert search_results.get('entries'), 'no search result'

        for video in search_results.get('entries'):
            ret.append(
                GenericVideo(
                    video.get('id'),
                    video.get('title'),
                    video.get('description'),
                    video.get('uploader') or video.get('channel'),
                    video.get('thumbnail'),
                    video.get('webpage_url'),
                )
            )

    return ret


def _search(
    underlying: Callable[[str, int], list[GenericVideo]], keyword: str, limit: int
) -> list[GenericVideo]:
    retry = 0
    while True:
        try:
            return underlying(keyword, limit)
        except Exception as e:
            retry += 1
            if retry > MAX_RETRY_TIMES:
                raise
            print(f'{e}; retry after {RETRY_AFTER_SECONDS}s')
            time.sleep(RETRY_AFTER_SECONDS)


def search_bilibili(keyword: str, limit: int = 10) -> list[GenericVideo]:
    return _search(_search_bilibili, keyword, limit)


def search_youtube(keyword: str, limit: int = 10) -> list[GenericVideo]:
    return _search(_search_youtube, keyword, limit)
