import base64
import mimetypes
from io import BytesIO
from pathlib import Path

import httpx
from google import genai
from PIL import Image
from pydantic import BaseModel, Field

from config import Config
from search_video import GenericVideo


class FilterResult(BaseModel):
    id: list[str] = Field(description='Video ID')


def read_image(path: str) -> str:
    mime_type, _ = mimetypes.guess_type(path)
    assert mime_type and mime_type.startswith('image/'), 'input is not a image'
    return base64.b64encode(Path(path).read_bytes()).decode('utf-8'), mime_type


def filter(
    name: str, difficulty: str, level: str, cover: str, videos: list[GenericVideo]
) -> tuple[list[GenericVideo], tuple[int, int, int]]:
    cache_dir = Config.CACHE_DIR
    thumbnail_save_ext = Config.THUMBNAIL_SAVE_EXT
    thumbnail_max_height = Config.THUMBNAIL_MAX_HEIGHT

    for video in videos:
        assert video.id, 'video id should not be empty'

        thumbnail_path = Path(f'{cache_dir}/{video.id}.{thumbnail_save_ext}')
        if not thumbnail_path.exists():
            thumbnail = httpx.get(video.thumbnail)
            thumbnail.raise_for_status()
            img = Image.open(BytesIO(thumbnail.content))
            width, height = img.size
            if height > thumbnail_max_height:
                new_width = int(width * thumbnail_max_height / height)
                img = img.resize((new_width, thumbnail_max_height), Image.Resampling.LANCZOS)
            img.save(thumbnail_path)

        assert thumbnail_path.is_file(), 'thumbnail is not a file?'

    client = genai.Client(enterprise=Config.GEMINI_ENTERPRISE == 1, api_key=Config.GEMINI_API_KEY)
    input = []

    data, mime_type = read_image(cover)
    input.append(
        {
            'type': 'text',
            'text': (
                '您需要执行搜索结果过滤工作, 搜索结果并不可靠, 请滤除符合以下条件的视频, 最终输出保留的视频列表:\n'
                '- 非舞萌DX个人的游玩视频, 如教学类视频\n'
                "- 谱面确认类视频, 有时标记为 '外部输出'\n"
                f"- **游玩曲目并非 '{name}'**\n"
                f"- 游玩难度并非 '{difficulty.upper()}'; '{level}' 定数仅作为辅助判断, 不同版本可能调整定数\n"
                '- 结合歌曲实际封面作为辅助判断:\n'
            ),
        }
    )
    input.append(
        {
            'type': 'image',
            'data': data,
            'mime_type': mime_type,
        }
    )
    input.append(
        {
            'type': 'text',
            'text': f'以下为搜索结果 ({len(videos)})',
        }
    )

    for video in videos:
        data, mime_type = read_image(f'{cache_dir}/{video.id}.{thumbnail_save_ext}')
        input.append(
            {
                'type': 'text',
                'text': (
                    f"id: '{video.id}'\n"
                    f"title: '{video.title}'\n"
                    f"description: '{video.description}'\n"
                    'cover:\n'
                ),
            }
        )
        input.append(
            {
                'type': 'image',
                'data': data,
                'mime_type': mime_type,
            }
        )

    interaction = client.interactions.create(
        model=Config.GEMINI_MODEL,
        input=input,
        generation_config={
            'thinking_level': Config.GEMINI_THINKING_EFFORT,
        },
        response_format=[
            {
                'type': 'text',
                'mime_type': 'application/json',
                'schema': FilterResult.model_json_schema(),
            }
        ],
    )

    result = FilterResult.model_validate_json(interaction.output_text)

    return [x for x in videos if x.id in result.id], (
        interaction.usage.total_thought_tokens,
        interaction.usage.total_input_tokens,
        interaction.usage.total_output_tokens,
    )
