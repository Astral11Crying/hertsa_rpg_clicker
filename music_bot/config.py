"""
Конфигурация музыкального бота.
Заполните своими данными перед запуском!
"""

# Telegram API credentials
# Получить можно здесь: https://my.telegram.org/apps
API_ID = 12345678  # Замените на ваш API ID
API_HASH = "ваш_api_hash_здесь"  # Замените на ваш API HASH

# Телефон для авторизации (в формате без +)
PHONE_NUMBER = "79991234567"  # Замените на ваш номер

# Канал для мониторинга (username без @)
MONITOR_CHANNEL = "music_channel"  # Укажите канал, где искать музыку

# Чат/канал куда отправлять найденные треки (username без @ или ID)
DROP_CHAT = "my_music_drop"  # Укажите куда публиковать треки

# Настройки дизайна карточек
CARD_WIDTH = 600
CARD_HEIGHT = 400
CORNER_RADIUS = 20
FONT_SIZE_TITLE = 32
FONT_SIZE_ARTIST = 24

# Папка для скачанных файлов
DOWNLOADS_DIR = "downloads"

# Максимальное количество треков в истории
HISTORY_LIMIT = 10

# Таймауты (секунды)
SEARCH_TIMEOUT = 30
DOWNLOAD_TIMEOUT = 120
