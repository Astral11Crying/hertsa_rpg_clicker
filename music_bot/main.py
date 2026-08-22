"""
Главный файл музыкального Telegram юзербота.
Использует Telethon для работы с Telegram API.

Что умеет бот:
- Поиск музыки по названию/артисту в указанном канале
- Поиск и скачивание музыки из YouTube/SoundCloud
- Отправка треков с красивыми карточками
- Управление очередью воспроизведения
- История прослушиваний
"""

import asyncio
import os
import re
from telethon import TelegramClient, events
from telethon.tl.types import MessageMediaDocument
import config
import music_search
import card_renderer
import queue_manager


# Создаем клиент Telethon
client = TelegramClient(
    'music_bot_session',  # Имя файла сессии
    config.API_ID,
    config.API_HASH
)

# Хранилище активных задач поиска
active_searches = {}

# Стиль карточек (можно поменять на "minimal")
CARD_STYLE = "neon"


def parse_query(message_text):
    """
    Разбирает сообщение пользователя на команду и аргументы.
    Поддерживает форматы:
    - /search artist - title
    - !search artist - title
    - search artist - title
    - просто текст (ищем в канале)
    """
    message_text = message_text.strip()
    
    # Удаляем слэш или восклицательный знак в начале
    if message_text.startswith('/') or message_text.startswith('!'):
        message_text = message_text[1:]
    
    # Разделяем на команду и запрос
    parts = message_text.split(None, 1)
    
    if len(parts) == 0:
        return None, ""
    
    command = parts[0].lower()
    query = parts[1] if len(parts) > 1 else ""
    
    return command, query


async def search_in_channel(query):
    """
    Ищет сообщения с музыкой в мониторинговом канале.
    Возвращает список найденных сообщений.
    """
    results = []
    
    try:
        # Получаем канал
        channel = await client.get_entity(config.MONITOR_CHANNEL)
        
        # Ищем по сообщениям канала
        async for message in client.iter_messages(channel, search=query, limit=20):
            # Проверяем есть ли в сообщении аудиофайл
            if message.media and isinstance(message.media, MessageMediaDocument):
                if message.media.document and hasattr(message.media.document, 'mime_type'):
                    if message.media.document.mime_type.startswith('audio/'):
                        results.append({
                            'message_id': message.id,
                            'title': getattr(message.media, 'title', 'Unknown'),
                            'sender': message.sender,
                            'date': message.date,
                            'message': message,
                        })
        
        return results
    
    except Exception as e:
        print(f"Ошибка поиска в канале: {e}")
        return []


async def create_track_message(track_info, caption=None):
    """
    Создает красивое сообщение с карточкой трека.
    Возвращает изображение (карточку) и текст описания.
    """
    title = track_info.get('title', 'Unknown Track')
    artist = track_info.get('artist', 'Unknown Artist')
    cover_path = track_info.get('cover_path')
    
    # Генерируем карточку
    card_buffer = card_renderer.generate_card(title, artist, cover_path, style=CARD_STYLE)
    
    # Формируем описание
    duration = track_info.get('duration', 0)
    if duration:
        duration_str = music_search.format_duration(duration)
    else:
        duration_str = "Unknown"
    
    description = f"""
🎵 **{title}**

👤 **Artist:** {artist}
⏱ **Duration:** {duration_str}

#music #track
"""
    
    if caption:
        description += f"\n{caption}"
    
    return card_buffer, description


@client.on(events.NewMessage(pattern=r'(?i)^[/!]?search\s+.+'))
async def handle_search(event):
    """
    Обработчик команды /search - поиск музыки по запросу.
    Пример использования: /search Daft Punk - Get Lucky
    """
    query = event.message.text
    _, search_query = parse_query(query)
    
    if not search_query:
        await event.respond("❌ Укажите что искать!\nПример: `/search Daft Punk - Get Lucky`", parse_mode='md')
        return
    
    # Отправляем сообщение о начале поиска
    status_msg = await event.respond(f"🔍 Ищу: **{search_query}**...", parse_mode='md')
    
    # Ищем музыку
    results = await asyncio.get_event_loop().run_in_executor(
        None, 
        music_search.download_audio, 
        search_query, 
        3  # Максимум 3 результата
    )
    
    if not results:
        await status_msg.edit(f"❌ Ничего не найдено по запросу: **{search_query}**", parse_mode='md')
        return
    
    # Показываем результаты
    response_text = f"✅ Найдено треков: {len(results)}\n\n"
    
    for i, track in enumerate(results, 1):
        duration = music_search.format_duration(track.get('duration', 0))
        response_text += f"{i}. **{track['title']}** - {track['artist']} ({duration})\n"
    
    response_text += "\nВыберите номер трека для скачивания:\n`/download 1`"
    
    await status_msg.edit(response_text, parse_mode='md')
    
    # Сохраняем результаты для последующей загрузки
    active_searches[event.sender_id] = results


@client.on(events.NewMessage(pattern=r'(?i)^[/!]?download\s+\d+'))
async def handle_download(event):
    """
    Обработчик команды /download - скачивание выбранного трека.
    Пример: /download 1 (скачает первый трек из последнего поиска)
    """
    query = event.message.text
    _, num_str = parse_query(query)
    
    try:
        track_index = int(num_str) - 1
    except ValueError:
        await event.respond("❌ Укажите номер трека цифрой", parse_mode='md')
        return
    
    # Получаем результаты предыдущего поиска
    results = active_searches.get(event.sender_id, [])
    
    if not results or track_index < 0 or track_index >= len(results):
        await event.respond("❌ Трек с таким номером не найден. Сначала выполните /search", parse_mode='md')
        return
    
    track = results[track_index]
    url = track.get('url')
    
    if not url:
        await event.respond("❌ Не удалось получить ссылку на трек", parse_mode='md')
        return
    
    status_msg = await event.respond(f"⬇️ Скачиваю: **{track['title']}**...", parse_mode='md')
    
    # Скачиваем трек
    track_info = await asyncio.get_event_loop().run_in_executor(
        None,
        music_search.download_track,
        url
    )
    
    if not track_info or not os.path.exists(track_info.get('filepath', '')):
        await status_msg.edit("❌ Ошибка при скачивании трека", parse_mode='md')
        return
    
    # Создаем карточку и отправляем
    card_buffer, description = await create_track_message(track_info)
    
    # Отправляем файл с карточкой
    await client.send_file(
        event.chat_id,
        file=track_info['filepath'],
        thumb=card_buffer,
        caption=description,
        parse_mode='md'
    )
    
    await status_msg.delete()
    
    # Добавляем в историю
    await queue_manager.add_to_history(track_info)
    
    # Очищаем файл после отправки
    try:
        os.remove(track_info['filepath'])
    except:
        pass


@client.on(events.NewMessage(pattern=r'(?i)^[/!]?play\s+.+'))
async def handle_play(event):
    """
    Обработчик команды /play - найти и сразу отправить трек.
    Комбинирует поиск и скачивание в одну команду.
    Пример: /play The Weeknd - Blinding Lights
    """
    query = event.message.text
    _, search_query = parse_query(query)
    
    if not search_query:
        await event.respond("❌ Укажите что играть!\nПример: `/play The Weeknd - Blinding Lights`", parse_mode='md')
        return
    
    status_msg = await event.respond(f"🎵 Ищу и загружаю: **{search_query}**...", parse_mode='md')
    
    # Ищем лучший трек
    results = await asyncio.get_event_loop().run_in_executor(
        None,
        music_search.download_audio,
        search_query,
        1  # Только лучший результат
    )
    
    if not results:
        await status_msg.edit(f"❌ Ничего не найдено: **{search_query}**", parse_mode='md')
        return
    
    track = results[0]
    url = track.get('url')
    
    # Скачиваем
    track_info = await asyncio.get_event_loop().run_in_executor(
        None,
        music_search.download_track,
        url
    )
    
    if not track_info or not os.path.exists(track_info.get('filepath', '')):
        await status_msg.edit("❌ Ошибка при загрузке трека", parse_mode='md')
        return
    
    # Создаем карточку и отправляем
    card_buffer, description = await create_track_message(track_info)
    
    await client.send_file(
        event.chat_id,
        file=track_info['filepath'],
        thumb=card_buffer,
        caption=description,
        parse_mode='md'
    )
    
    await status_msg.delete()
    
    # Добавляем в очередь и историю
    await queue_manager.add_to_queue(track_info)
    await queue_manager.add_to_history(track_info)
    
    # Очищаем файл
    try:
        os.remove(track_info['filepath'])
    except:
        pass


@client.on(events.NewMessage(pattern=r'(?i)^[/!]?channel\s+.+'))
async def handle_channel_search(event):
    """
    Обработчик команды /channel - поиск музыки в мониторинговом канале.
    Пример: /channel Daft Punk
    """
    query = event.message.text
    _, search_query = parse_query(query)
    
    if not search_query:
        await event.respond("❌ Укажите что искать в канале!", parse_mode='md')
        return
    
    status_msg = await event.respond(f"🔍 Ищу в канале: **{search_query}**...", parse_mode='md')
    
    # Ищем в канале
    results = await search_in_channel(search_query)
    
    if not results:
        await status_msg.edit(f"❌ В канале ничего не найдено: **{search_query}**", parse_mode='md')
        return
    
    response_text = f"✅ Найдено в канале: {len(results)}\n\n"
    
    for i, result in enumerate(results[:5], 1):  # Показываем максимум 5
        title = result.get('title', 'Unknown')
        response_text += f"{i}. `{title}`\n"
    
    response_text += "\nОтправьте номер чтобы получить трек"
    
    await status_msg.edit(response_text, parse_mode='md')


@client.on(events.NewMessage(pattern=r'(?i)^[/!]?queue'))
async def handle_queue(event):
    """
    Обработчик команды /queue - показать текущую очередь треков.
    """
    status = await queue_manager.get_queue_status()
    
    if status['total_tracks'] == 0:
        await event.respond("📭 Очередь пуста", parse_mode='md')
        return
    
    all_tracks = await queue_manager.queue_manager.get_all()
    
    response_text = f"📋 **Очередь** ({status['total_tracks']} треков)\n\n"
    
    for i, track in enumerate(all_tracks[:10], 1):  # Показываем первые 10
        title = track.get('title', 'Unknown')
        artist = track.get('artist', 'Unknown')
        response_text += f"{i}. **{title}** - {artist}\n"
    
    if len(all_tracks) > 10:
        response_text += f"\n... и ещё {len(all_tracks) - 10} треков"
    
    await event.respond(response_text, parse_mode='md')


@client.on(events.NewMessage(pattern=r'(?i)^[/!]?history'))
async def handle_history(event):
    """
    Обработчик команды /history - показать историю прослушиваний.
    """
    history = await queue_manager.history_manager.get_history(limit=10)
    
    if not history:
        await event.respond("📭 История пуста", parse_mode='md')
        return
    
    response_text = "📜 **История** (последние 10)\n\n"
    
    for i, track in enumerate(history[::-1], 1):  # Показываем от новых к старым
        title = track.get('title', 'Unknown')
        artist = track.get('artist', 'Unknown')
        response_text += f"{i}. **{title}** - {artist}\n"
    
    await event.respond(response_text, parse_mode='md')


@client.on(events.NewMessage(pattern=r'(?i)^[/!]?clearqueue'))
async def handle_clear_queue(event):
    """
    Обработчик команды /clearqueue - очистить очередь.
    """
    await queue_manager.queue_manager.clear()
    await event.respond("🗑 Очередь очищена", parse_mode='md')


@client.on(events.NewMessage(pattern=r'(?i)^[/!]?help'))
async def handle_help(event):
    """
    Обработчик команды /help - показать справку.
    """
    help_text = """
🎵 **Музыкальный Бот - Справка**

**Основные команды:**
/search <запрос> - Найти музыку (YouTube/SoundCloud)
/download <номер> - Скачать выбранный трек
/play <запрос> - Найти и сразу отправить трек
/channel <запрос> - Искать в мониторинговом канале

**Управление:**
/queue - Показать очередь треков
/clearqueue - Очистить очередь
/history - История прослушиваний

**Примеры:**
`/search Daft Punk - Get Lucky`
`/play The Weeknd`
`/channel electronic`

**Стили карточек:**
Сейчас используется: {style}
Можно изменить в main.py (CARD_STYLE = "minimal")
""".format(style=CARD_STYLE)
    
    await event.respond(help_text, parse_mode='md')


@client.on(events.NewMessage())
async def handle_all_messages(event):
    """
    Обработчик всех сообщений для реакции на простые текстовые запросы.
    Если сообщение похоже на поисковый запрос (не команда), ищем музыку.
    """
    # Пропускаем если это уже обработанная команда
    if event.message.text.startswith(('/', '!')):
        return
    
    # Пропускаем если сообщение слишком короткое
    if len(event.message.text) < 3:
        return
    
    # Пропускаем если это ответ на другое сообщение
    if event.message.is_reply:
        return
    
    # Здесь можно добавить логику автоматического поиска
    # Пока просто игнорируем обычные сообщения
    pass


async def main():
    """
    Основная функция запуска бота.
    """
    print("=" * 50)
    print("🎵 Музыкальный Telegram Юзербот")
    print("=" * 50)
    
    # Проверяем конфигурацию
    if config.API_ID == 12345678 or config.API_HASH == "ваш_api_hash_здесь":
        print("\n❌ ОШИБКА: Заполните config.py своими API ключами!")
        print("Получить ключи можно на https://my.telegram.org/apps")
        return
    
    # Создаем папку для загрузок
    if not os.path.exists(config.DOWNLOADS_DIR):
        os.makedirs(config.DOWNLOADS_DIR)
        print(f"✅ Создана папка для загрузок: {config.DOWNLOADS_DIR}")
    
    # Запускаем клиента
    print("\n📲 Подключение к Telegram...")
    
    try:
        await client.start(phone=config.PHONE_NUMBER)
        print("✅ Успешная авторизация!")
        
        me = await client.get_me()
        print(f"👤 Аккаунт: {me.first_name} (@{me.username or 'no_username'})")
        
        print("\n🤖 Бот запущен и готов к работе!")
        print("Используйте /help для списка команд")
        print("=" * 50)
        
        # Запускаем прослушивание событий
        await client.run_until_disconnected()
    
    except Exception as e:
        print(f"\n❌ Ошибка при запуске: {e}")
        print("\nВозможные причины:")
        print("1. Неверный API_ID или API_HASH")
        print("2. Проблемы с интернет-соединением")
        print("3. Требуется повторная авторизация (удалите файл сессии)")


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n👋 Бот остановлен пользователем")
    except Exception as e:
        print(f"\n❌ Критическая ошибка: {e}")
