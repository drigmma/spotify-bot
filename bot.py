"""
Telegram бот для скачивания музыки из Spotify
Использует spotdl для поиска и скачивания треков
"""

import os
import re
import asyncio
import logging
from pathlib import Path

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message, FSInputFile
from aiogram.enums import ParseMode

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Токен бота
BOT_TOKEN = os.getenv("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")

# Папка для скачивания
DOWNLOAD_DIR = Path("downloads")
DOWNLOAD_DIR.mkdir(exist_ok=True)

# Инициализация бота
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Регулярка для проверки Spotify ссылок
SPOTIFY_PATTERN = re.compile(
    r'https?://open\.spotify\.com/(track|album|playlist)/([a-zA-Z0-9]+)'
)


def is_spotify_url(text: str) -> bool:
    """Проверяет, является ли текст ссылкой на Spotify"""
    return bool(SPOTIFY_PATTERN.search(text))


def get_spotify_type(url: str) -> str | None:
    """Определяет тип ссылки: track, album или playlist"""
    match = SPOTIFY_PATTERN.search(url)
    if match:
        return match.group(1)
    return None


async def download_spotify(url: str, user_id: int) -> list[Path]:
    """
    Скачивает трек(и) по ссылке Spotify используя spotdl
    Возвращает список путей к скачанным файлам
    """
    # Создаём уникальную папку для пользователя
    user_dir = DOWNLOAD_DIR / str(user_id)
    user_dir.mkdir(exist_ok=True)
    
    # Очищаем папку от предыдущих скачиваний
    for file in user_dir.glob("*.mp3"):
        file.unlink()
    
    # Запускаем spotdl
    process = await asyncio.create_subprocess_exec(
        "spotdl",
        "--output", str(user_dir),
        "--format", "mp3",
        "--bitrate", "320k",
        url,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE
    )
    
    stdout, stderr = await process.communicate()
    
    if process.returncode != 0:
        logger.error(f"spotdl error: {stderr.decode()}")
        raise Exception(f"Ошибка скачивания: {stderr.decode()[:200]}")
    
    # Получаем список скачанных файлов
    downloaded_files = list(user_dir.glob("*.mp3"))
    
    return downloaded_files


@dp.message(CommandStart())
async def cmd_start(message: Message):
    """Обработчик команды /start"""
    await message.answer(
        "🎵 <b>Spotify Downloader Bot</b>\n\n"
        "Отправь мне ссылку на трек из Spotify, и я скачаю его для тебя!\n\n"
        "📌 <b>Поддерживаемые форматы ссылок:</b>\n"
        "• Трек: <code>https://open.spotify.com/track/...</code>\n"
        "• Альбом: <code>https://open.spotify.com/album/...</code>\n"
        "• Плейлист: <code>https://open.spotify.com/playlist/...</code>\n\n"
        "⚠️ Плейлисты и альбомы могут скачиваться долго!",
        parse_mode=ParseMode.HTML
    )


@dp.message(F.text)
async def handle_message(message: Message):
    """Обработчик текстовых сообщений"""
    text = message.text.strip()
    
    # Проверяем, является ли сообщение ссылкой на Spotify
    if not is_spotify_url(text):
        await message.answer(
            "❌ Это не похоже на ссылку Spotify.\n"
            "Отправь ссылку вида: <code>https://open.spotify.com/track/...</code>",
            parse_mode=ParseMode.HTML
        )
        return
    
    spotify_type = get_spotify_type(text)
    type_names = {
        "track": "трек",
        "album": "альбом",
        "playlist": "плейлист"
    }
    
    # Уведомляем о начале скачивания
    status_msg = await message.answer(
        f"⏳ Скачиваю {type_names.get(spotify_type, 'музыку')}...\n"
        "Это может занять некоторое время."
    )
    
    try:
        # Скачиваем
        downloaded_files = await download_spotify(text, message.from_user.id)
        
        if not downloaded_files:
            await status_msg.edit_text("❌ Не удалось скачать. Трек не найден.")
            return
        
        # Обновляем статус
        await status_msg.edit_text(
            f"✅ Скачано! Отправляю {len(downloaded_files)} файл(ов)..."
        )
        
        # Отправляем файлы
        for file_path in downloaded_files:
            try:
                audio = FSInputFile(file_path, filename=file_path.name)
                await message.answer_audio(
                    audio,
                    caption="🎵 Скачано через @YourBotUsername"
                )
            except Exception as e:
                logger.error(f"Error sending file {file_path}: {e}")
                await message.answer(f"❌ Ошибка отправки файла: {file_path.name}")
            finally:
                # Удаляем файл после отправки
                if file_path.exists():
                    file_path.unlink()
        
        # Удаляем статусное сообщение
        await status_msg.delete()
        
    except Exception as e:
        logger.error(f"Download error: {e}")
        await status_msg.edit_text(
            f"❌ Произошла ошибка при скачивании:\n<code>{str(e)[:200]}</code>",
            parse_mode=ParseMode.HTML
        )


async def main():
    """Запуск бота"""
    logger.info("Starting bot...")
    
    # Удаляем webhook если был
    await bot.delete_webhook(drop_pending_updates=True)
    
    # Запускаем polling
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
