import math
import secrets
from io import BytesIO

from PIL import Image
from telethon import TelegramClient, functions, types, utils
from telethon.errors import (
    PackShortNameOccupiedError,
    ShortNameOccupiedError,
    ShortnameOccupyFailedError,
)

from config import Config
from dx_rating import generate_dx_rating_image

# fmt: off
# fallback emoji 🔠
PRISM_SSS_P = [4958536414632348218, 4961004921315921056, 4961254080958696151]
PRISM_SSS = [4958958189010749696, 4961212406891022273]
PRISM_SS_P = [4961008468958906496, 4961167911029836056]
PRISM_SS = [4960996546129692705, 4960769887820581551]
PRISM_S_P = [4958890070829435607, 4961087200004410238]
PRISM_S = [4960724481426328222]
PRISM_AAA = [4961216289541457791, 4958787794773215076]
PRISM_AA = [4960853674042591603, 4961187964232140796]
PRISM_A = [4961164238832798197]
PRISM_BBB = [4960858145103547885, 4961091198618962694]
PRISM_BB = [4960956323760966437, 4960824206271973974]
PRISM_B = [4958867526546098443]
PRISM_C = [4960929999906410138]
PRISM_D = [4961201252860955004]

# fallback emoji 🔠
CIRCLE_SSS_P = [4960855379144607800, 4961135179084072751, 4961039805040298365]
CIRCLE_SSS = [4958505508047685788, 4958708879044119101, 4961177987023113146]
CIRCLE_SS_P = [4961084867837168045, 4960988149468629558]
CIRCLE_SS = [4958468803257173873, 4958689105014688394]
CIRCLE_S_P = [4961275800608311323, 4960812519665961652]
CIRCLE_S = [4958541572888069795]
CIRCLE_AAA = [4958766281282029891, 4958523491075754456]
CIRCLE_AA = [4960873654230452364, 4961102666181642376]
CIRCLE_A = [4958917635929541055]
CIRCLE_BBB = [4958698038546663107, 4960935497464547020]
CIRCLE_BB = [4960896645190388410, 4960750856820492421]
CIRCLE_B = [4960985800121519755]
CIRCLE_D = [4960810178908784609]
CIRCLE_C = [4961215086950615965]

# fallback emoji: 💿
FC_P = [4960953514852354078]
FC = [4958839214121683422]
AP_P = [4958533824767068692]
AP = [4960818274922138399]

# fallback emoji: 💿
SYNC = [4958767947729341238]
FS = [4961077115421198709]
FS_P = [4961165076351456949]
FDX = [4960936897623886194]
FDX_P = [4960893466914588766]

# fallback emoji: 🧩
STANDARD = [4961203271495583835, 4960939152481716696, 4961181646335248814]
DX = [4958573806617626977, 4960789275302955565, 4960848069110270649]

# fallback emoji: 🧩
BASIC = [4961073722397034570, 4961045676260591806, 4961015396741154848]
ADVANCED = [4960792221650519911, 4961074882038205000, 4960969165713181252, 4960727393414154435, 4960989042821826446]
EXPERT = [4959021896260651767, 4960985628322826538, 4961108189509585162]
MASTER = [4961258719523375306, 4958785557095254783, 4961029711867152401, 4961206037454522419]
RE_MASTER = [4960910376200833888, 4960902086913951645, 4961124317111781713, 4960835600820209907, 4958736263755598052]

BILIBILI = [6253360348754092017]
# fmt: on

_mapping = {
    # ChartDifficulty
    'BASIC': (BASIC, '🧩'),
    'ADVANCED': (ADVANCED, '🧩'),
    'EXPERT': (EXPERT, '🧩'),
    'MASTER': (MASTER, '🧩'),
    'RE_MASTER': (RE_MASTER, '🧩'),
    # ChartKind
    'STANDARD': (STANDARD, '🧩'),
    'DX': (DX, '🧩'),
    # SingleplayerBonus
    'FULL_COMBO': (FC, '💿'),
    'FULL_COMBO_PLUS': (FC_P, '💿'),
    'ALL_PERFECT': (AP, '💿'),
    'ALL_PERFECT_PLUS': (AP_P, '💿'),
    # MultiplayerBonus
    'SYNC_PLAY': (SYNC, '💿'),
    'FULL_SYNC': (FS, '💿'),
    'FULL_SYNC_PLUS': (FS_P, '💿'),
    'FULL_SYNC_DX': (FDX, '💿'),
    'FULL_SYNC_DX_PLUS': (FDX_P, '💿'),
    # ScoreRank -- PRISM
    'PRISM_SSS_PLUS': (PRISM_SSS_P, '🔠'),
    'PRISM_SSS': (PRISM_SSS, '🔠'),
    'PRISM_SS_PLUS': (PRISM_SS_P, '🔠'),
    'PRISM_SS': (PRISM_SS, '🔠'),
    'PRISM_S_PLUS': (PRISM_S_P, '🔠'),
    'PRISM_S': (PRISM_S, '🔠'),
    'PRISM_AAA': (PRISM_AAA, '🔠'),
    'PRISM_AA': (PRISM_AA, '🔠'),
    'PRISM_A': (PRISM_A, '🔠'),
    'PRISM_BBB': (PRISM_BBB, '🔠'),
    'PRISM_BB': (PRISM_BB, '🔠'),
    'PRISM_B': (PRISM_B, '🔠'),
    'PRISM_C': (PRISM_C, '🔠'),
    'PRISM_D': (PRISM_D, '🔠'),
    # ScoreRank -- CIRCLE
    'CIRCLE_SSS_PLUS': (CIRCLE_SSS_P, '🔠'),
    'CIRCLE_SSS': (CIRCLE_SSS, '🔠'),
    'CIRCLE_SS_PLUS': (CIRCLE_SS_P, '🔠'),
    'CIRCLE_SS': (CIRCLE_SS, '🔠'),
    'CIRCLE_S_PLUS': (CIRCLE_S_P, '🔠'),
    'CIRCLE_S': (CIRCLE_S, '🔠'),
    'CIRCLE_AAA': (CIRCLE_AAA, '🔠'),
    'CIRCLE_AA': (CIRCLE_AA, '🔠'),
    'CIRCLE_A': (CIRCLE_A, '🔠'),
    'CIRCLE_BBB': (CIRCLE_BBB, '🔠'),
    'CIRCLE_BB': (CIRCLE_BB, '🔠'),
    'CIRCLE_B': (CIRCLE_B, '🔠'),
    'CIRCLE_C': (CIRCLE_C, '🔠'),
    'CIRCLE_D': (CIRCLE_D, '🔠'),
    # Other
    'BILIBILI': (BILIBILI, '🌟'),
}

_dx_rating_fallback_emoji = '💯'

_score_rank_emojis = [
    'SSS_PLUS',
    'SSS',
    'SS_PLUS',
    'SS',
    'S_PLUS',
    'S',
    'AAA',
    'AA',
    'A',
    'BBB',
    'BB',
    'B',
    'C',
    'D',
]


def _format_emojis(emoji_seq: list[int], fallback: str) -> str:
    return ''.join(f'<tg-emoji emoji-id="{emoji}">{fallback}</tg-emoji>' for emoji in emoji_seq)


def get_emoji(name: str) -> str:
    if name == 'NONE':
        return ''
    if name in _score_rank_emojis:
        name = f'{Config.TELEGRAM_SCORE_RANK_EMOJI_STYLE.upper()}_{name}'
    assert name in _mapping, 'unknown enum name'
    emoji_seq, fallback = _mapping[name]
    return _format_emojis(emoji_seq, fallback)


def _slice_to_emoji_tiles(img: Image.Image, tile_size: int = 100) -> list[Image.Image]:
    if bbox := img.getbbox():
        img = img.crop(bbox)

    scaled_w = max(1, round(img.width * tile_size / img.height))
    scaled = img.resize((scaled_w, tile_size), Image.Resampling.LANCZOS)

    num_tiles = math.ceil(scaled_w / tile_size)
    total_w = num_tiles * tile_size
    strip = Image.new('RGBA', (total_w, tile_size), (0, 0, 0, 0))
    strip.paste(scaled, (0, 0))

    return [
        strip.crop((i * tile_size, 0, (i + 1) * tile_size, tile_size)) for i in range(num_tiles)
    ]


async def get_dx_rating_emojis(
    client: TelegramClient,
    rating: int,
    up_arrow: bool,
    max_retries: int = 5,
) -> str:
    if max_retries < 1:
        raise ValueError(f'max_retries must be >= 1, got {max_retries}')

    img = generate_dx_rating_image(
        rating, up_arrow=up_arrow, style=Config.TELEGRAM_SCORE_RANK_EMOJI_STYLE
    )
    tiles = _slice_to_emoji_tiles(img)

    sticker_items: list[types.InputStickerSetItem] = []
    for i, tile in enumerate(tiles):
        buf = BytesIO()
        tile.save(buf, format='PNG')
        buf.seek(0)
        file_name = f'dx_rating_{i}.png'
        uploaded_file = await client.upload_file(buf, file_name=file_name)
        uploaded_media = await client(
            functions.messages.UploadMediaRequest(
                peer=types.InputPeerSelf(),
                media=types.InputMediaUploadedDocument(
                    file=uploaded_file,
                    mime_type='image/png',
                    attributes=[types.DocumentAttributeFilename(file_name)],
                    force_file=True,
                ),
            )
        )
        sticker_items.append(
            types.InputStickerSetItem(
                document=utils.get_input_document(uploaded_media),
                emoji=_dx_rating_fallback_emoji,
            )
        )

    up_prefix = 'up_' if up_arrow else ''
    title = f'MaiPush DXRating {rating} ⬆️' if up_arrow else f'MaiPush DXRating {rating}'

    for attempt in range(max_retries):
        short_name = f'maipush_dxrating_{up_prefix}{rating}_{secrets.token_hex(4)}'
        try:
            sticker_set = await client(
                functions.stickers.CreateStickerSetRequest(
                    user_id=types.InputUserSelf(),
                    title=title,
                    short_name=short_name,
                    stickers=sticker_items,
                    emojis=True,
                )
            )
            break
        except (PackShortNameOccupiedError, ShortNameOccupiedError, ShortnameOccupyFailedError):
            if attempt == max_retries - 1:
                raise
    else:
        raise RuntimeError('Failed to create DX rating custom emoji pack')

    await client(
        functions.messages.UninstallStickerSetRequest(
            stickerset=types.InputStickerSetID(
                id=sticker_set.set.id,
                access_hash=sticker_set.set.access_hash,
            )
        )
    )
    emoji_ids = [doc.id for doc in sticker_set.documents]
    return _format_emojis(emoji_ids, _dx_rating_fallback_emoji)
