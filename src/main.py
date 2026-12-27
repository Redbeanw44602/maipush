import asyncio
import time
from datetime import datetime
from pathlib import Path

import httpx
from telethon import TelegramClient, functions

from config import Config
from custom_emoji import get_dx_rating_emojis, get_emoji
from html_parser import HtmlParser
from llm_filter import filter as llm_filter
from search_video import search_bilibili

TIME_FORMAT = '%Y/%m/%d %H:%M'


def get_recent_play_records(api: str) -> list:
    ret = http_get(f'{api}/api/v1/maimai-dx/player/recent', timeout=30).json()
    assert ret['code'] == 0, ret['message']
    return ret['data']['records']


def get_recent_play_record_detail(api: str, id: str) -> dict:
    ret = http_get(f'{api}/api/v1/maimai-dx/player/recent/detail?id={id}', timeout=30).json()
    assert ret['code'] == 0, ret['message']
    return ret['data']


def get_last_play_time(file: str) -> datetime:
    ret = datetime(1970, 1, 1)
    if not Path(file).exists():
        return ret

    with open(file) as f:
        return datetime.strptime(f.read().strip(), TIME_FORMAT)


def set_last_play_time(file: str, time: str):
    assert datetime.strptime(time, TIME_FORMAT), 'timestr does not match the format'
    with open(file, 'w') as f:
        f.write(time)


def http_get(url, max_retries=5, **kwargs):
    print(f'http get {url} with max_retries={max_retries}')
    for attempt in range(max_retries + 1):
        try:
            response = httpx.get(url, **kwargs)
            response.raise_for_status()
            return response
        except httpx.HTTPError as e:
            if attempt == max_retries:
                raise
            seconds = 2**attempt
            print(f'{e}; retry after {seconds}s')
            time.sleep(seconds)


async def main():
    print('MaiPush is running...')

    maiserver_api = Config.MAISERVER_API
    last_play_time_file = Config.LAST_PLAY_TIME_FILE
    cache_dir = Config.CACHE_DIR
    api_id = Config.TELEGRAM_API_ID
    api_hash = Config.TELEGRAM_API_HASH
    channel = Config.TELEGRAM_CHANNEL
    user_session = Config.TELEGRAM_USER_SESSION_FILE.removesuffix('.session')
    bot_session = Config.TELEGRAM_BOT_SESSION_FILE.removesuffix('.session')

    Path(cache_dir).mkdir(parents=True, exist_ok=True)

    last_play_time = get_last_play_time(last_play_time_file)
    pending_records = []

    print('-> maiserver: get_recent_play_records')
    recent_play_records = get_recent_play_records(maiserver_api)
    print(f'<- maiserver: got {len(recent_play_records)} record(s)')

    for record in recent_play_records:
        play_time = datetime.strptime(record['play_time'], TIME_FORMAT)
        if play_time > last_play_time and record['new_record']['score']:
            pending_records.append(record)

    print(f'local state: last_play_time = {last_play_time.strftime(TIME_FORMAT)}')
    print(f'filtered {len(pending_records)} record(s)')

    pending_records.reverse()

    if not pending_records:
        return

    print('starting telethon client')

    user_client = TelegramClient(user_session, api_id, api_hash)
    user_client.parse_mode = HtmlParser()

    bot_client = TelegramClient(bot_session, api_id, api_hash)
    bot_client.parse_mode = HtmlParser()

    await user_client.start()  # pyrefly: ignore[not-async]
    await bot_client.start(bot_token=Config.TELEGRAM_BOT_TOKEN)  # pyrefly: ignore[not-async]

    try:
        for i, record in enumerate(pending_records):
            print(
                f'--- processing record ({i + 1}/{len(pending_records)}): "{record["name"]}", {record["level"]}, {record["difficulty"]}'
            )
            set_last_play_time(last_play_time_file, record['play_time'])
            kind = get_emoji(record['kind'])
            difficulty = get_emoji(record['difficulty'])
            level = record['level']
            name = record['name']
            sp_bonus = get_emoji(record['singleplayer_bonus'])
            mp_bonus = get_emoji(record['multiplayer_bonus'])
            score_rank = get_emoji(record['score_rank'])
            score_int, score_fra = f'{record["score"]:.4f}'.split('.')
            delimiter = '| ' if len(sp_bonus + mp_bonus) > 0 else ''
            message = (
                f'<blockquote>{kind}{difficulty} {level}「{name}」</blockquote>\n'
                f'{sp_bonus}{mp_bonus}{delimiter}RANK{score_rank}| <u><strong>{score_int}</strong>.{score_fra}%</u>'
            )
            post = await user_client.send_message(channel, message)
            print('main message sent')

            if Config.DX_RATING_RISING:
                detail = get_recent_play_record_detail(maiserver_api, record['id'])
                if detail['dx_rating_growth_value'] > 0:
                    message = (
                        f'<blockquote>DX Rating Rising <strong>(+{detail["dx_rating_growth_value"]})</strong></blockquote>\n'
                        f'{await get_dx_rating_emojis(user_client, detail["dx_rating"], True)}'
                    )
                    await user_client.send_message(channel, message)
                    print('dx rating rising message sent')

            peer_thread = await user_client(
                functions.messages.GetDiscussionMessageRequest(peer=channel, msg_id=post.id)
            )
            thread = peer_thread.messages[-1]
            print(f'try get post_id={post.id}, thread_id={thread.id}')
            discussion_group = await bot_client.get_input_entity(thread.peer_id)

            cover_url = record['cover_url']
            cover_img_file_name = cover_url[cover_url.rfind('/') + 1 :]
            cover_img_path = f'{cache_dir}/{cover_img_file_name}'
            if not Path(cover_img_path).exists():
                print('downloading cover img...')
                cover_img = http_get(cover_url)
                with open(cover_img_path, 'wb') as f:
                    f.write(cover_img.content)
            assert Path(cover_img_path).is_file(), 'cover img is not a file?'
            await bot_client.send_file(
                discussion_group, cover_img_path, caption='#ChartCover', reply_to=thread.id
            )
            print('cover img sent')

            if Config.BILIBILI:
                search_result = search_bilibili(
                    f'{record["name"]} {record["difficulty"]} {record["level"]}',
                    Config.BILIBILI_SEARCH_LIMIT,
                )
                if Config.GEMINI:
                    search_result, (thought_tokens, input_tokens, output_tokens) = llm_filter(
                        name, difficulty, level, cover_img_path, search_result
                    )
                    print(
                        f'thought_tokens={thought_tokens}, input_tokens={input_tokens}, output_tokens={output_tokens}'
                    )
                if not search_result:
                    await bot_client.send_message(
                        discussion_group, '🤡 No related videos were found.', reply_to=thread.id
                    )
                    continue
                print(f'got {len(search_result)} related videos')
                if Config.BILIBILI_RESULT_LIMIT:
                    search_result = search_result[: Config.BILIBILI_RESULT_LIMIT]

                message = (
                    f'<blockquote>{get_emoji("BILIBILI")} Related Videos (Bilibili)</blockquote>'
                )
                for video in search_result:
                    message += (
                        f'\n<a href="{video.webpage_url}">{video.title}</a> [by: {video.uploader}]'
                    )
                await bot_client.send_message(
                    discussion_group, message, link_preview=False, reply_to=thread.id
                )
                print('related video sent')
    finally:
        await user_client.disconnect()
        await bot_client.disconnect()


async def start_polling():
    while True:
        try:
            await main()
        except Exception as e:
            print(f'Uncaught exception ignored: {e}')
        print('sleeping...')
        time.sleep(Config.POLLING_INTERVAL_SECONDS)


if __name__ == '__main__':
    asyncio.run(start_polling())
