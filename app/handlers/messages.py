import re
from re import search

from aiogram import Router, F
from aiogram.types import Message, ReactionTypeEmoji

from app.config import SETTINGS
from app.dao.dao import ChatDAO, UserDAO
from app.utils.analyze_toxicity import analyze_toxicity

router = Router()


@router.message(F.text | F.caption)
async def msg_text(message: Message) -> None:
    text = message.text or message.caption
    toxicity_percent = await analyze_toxicity(text)
    if toxicity_percent > SETTINGS.TOXICITY_ANALYZER.THRESHOLD and message.forward_from is None:
        await message.react([ReactionTypeEmoji(emoji=SETTINGS.TOXICITY_ANALYZER.REACTION)])
        if message.chat.type != 'private':
            await ChatDAO.update_data(message.chat)
            await UserDAO.update_data(message.from_user, toxicity_percent, text)
    if search(r'\bсбу\b', text, re.IGNORECASE):
        await message.reply_sticker(SETTINGS.STICKERS.SBU_FILE_ID)
    elif search(r'\bпоро[хш]', text, re.IGNORECASE) or search(r'\bрошен', text, re.IGNORECASE):
        await message.reply_sticker(SETTINGS.STICKERS.POROHOBOT_FILE_ID)
    elif search(r'\bзеленс', text, re.IGNORECASE) or search(r'\bзелебоб', text, re.IGNORECASE):
        await message.reply_sticker(SETTINGS.STICKERS.ZELEBOT_FILE_ID)
