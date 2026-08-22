"""
Модуль для поиска и скачивания музыки через yt-dlp.
Поддерживает YouTube, SoundCloud и другие платформы.
"""

import yt_dlp
import os
import config


def download_audio(query, max_results=5):
    """
    Ищет и скачивает аудио по запросу.
    Возвращает список найденных треков с информацией.
    
    query: строка поиска (например "artist - title")
    max_results: максимальное количество результатов для поиска
    """
    
    # Создаем папку для загрузок если её нет
    if not os.path.exists(config.DOWNLOADS_DIR):
        os.makedirs(config.DOWNLOADS_DIR)
    
    # Настройки для yt-dlp
    ydl_opts = {
        'format': 'bestaudio/best',  # Лучшее качество аудио
        'extractaudio': True,  # Извлечь только аудио
        'audioformat': 'mp3',  # Конвертировать в MP3
        'outtmpl': os.path.join(config.DOWNLOADS_DIR, '%(title)s.%(ext)s'),  # Шаблон имени файла
        'noplaylist': True,  # Не скачивать плейлисты
        'quiet': True,  # Тихий режим
        'no_warnings': True,  # Не показывать предупреждения
        'default_search': 'ytsearch',  # Поиск по YouTube по умолчанию
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
    }
    
    results = []
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            # Ищем по запросу
            search_query = f"ytsearch{max_results}:{query}"
            info = ydl.extract_info(search_query, download=False)
            
            if info and 'entries' in info:
                entries = list(info['entries'])
                
                for entry in entries:
                    if entry:
                        track_info = {
                            'title': entry.get('title', 'Unknown'),
                            'artist': entry.get('uploader', 'Unknown'),
                            'duration': entry.get('duration', 0),
                            'url': entry.get('webpage_url', ''),
                            'thumbnail': entry.get('thumbnail', None),
                            'id': entry.get('id', ''),
                        }
                        results.append(track_info)
                        
    except Exception as e:
        print(f"Ошибка при поиске: {e}")
        return []
    
    return results


def download_track(url, output_filename=None):
    """
    Скачивает трек по прямой ссылке (YouTube, SoundCloud и т.д.)
    Возвращает путь к скачанному файлу и информацию о треке.
    """
    
    if not os.path.exists(config.DOWNLOADS_DIR):
        os.makedirs(config.DOWNLOADS_DIR)
    
    if output_filename is None:
        output_template = os.path.join(config.DOWNLOADS_DIR, '%(title)s.%(ext)s')
    else:
        output_template = os.path.join(config.DOWNLOADS_DIR, output_filename)
    
    ydl_opts = {
        'format': 'bestaudio/best',
        'extractaudio': True,
        'audioformat': 'mp3',
        'outtmpl': output_template,
        'noplaylist': True,
        'quiet': True,
        'no_warnings': True,
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            
            # Получаем путь к файлу
            filename = ydl.prepare_filename(info)
            # Меняем расширение на .mp3
            filename = os.path.splitext(filename)[0] + '.mp3'
            
            track_info = {
                'title': info.get('title', 'Unknown'),
                'artist': info.get('uploader', 'Unknown'),
                'duration': info.get('duration', 0),
                'thumbnail': info.get('thumbnail', None),
                'filepath': filename,
            }
            
            # Скачиваем обложку если есть
            if track_info['thumbnail']:
                cover_path = download_thumbnail(track_info['thumbnail'], track_info['title'])
                track_info['cover_path'] = cover_path
            
            return track_info
            
    except Exception as e:
        print(f"Ошибка при скачивании: {e}")
        return None


def download_thumbnail(thumbnail_url, title):
    """
    Скачивает обложку трека.
    Возвращает путь к изображению.
    """
    import requests
    
    if not thumbnail_url:
        return None
    
    try:
        response = requests.get(thumbnail_url, timeout=10)
        if response.status_code == 200:
            # Очищаем название для имени файла
            safe_title = "".join([c for c in title if c.isalnum() or c in ' -_']).strip()[:50]
            cover_path = os.path.join(config.DOWNLOADS_DIR, f"{safe_title}_cover.jpg")
            
            with open(cover_path, 'wb') as f:
                f.write(response.content)
            
            return cover_path
    except Exception as e:
        print(f"Ошибка при скачивании обложки: {e}")
    
    return None


def search_on_platform(query, platform="youtube", max_results=5):
    """
    Ищет музыку на конкретной платформе.
    platform: "youtube", "soundcloud", "yandex" и т.д.
    """
    
    search_queries = {
        'youtube': f"ytsearch{max_results}:{query}",
        'soundcloud': f"scsearch{max_results}:{query}",
        'yandex': f"yvsearch{max_results}:{query}",
    }
    
    search_query = search_queries.get(platform, f"ytsearch{max_results}:{query}")
    
    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
        'extract_flat': True,
    }
    
    results = []
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(search_query, download=False)
            
            if info and 'entries' in info:
                for entry in info['entries']:
                    if entry:
                        results.append({
                            'title': entry.get('title', 'Unknown'),
                            'artist': entry.get('uploader', 'Unknown'),
                            'url': entry.get('url', ''),
                            'duration': entry.get('duration', 0),
                            'platform': platform,
                        })
    except Exception as e:
        print(f"Ошибка поиска на {platform}: {e}")
    
    return results


def get_track_duration(filepath):
    """
    Получает длительность аудиофайла в секундах.
    """
    try:
        from mutagen.mp3 import MP3
        audio = MP3(filepath)
        return int(audio.info.length)
    except:
        return 0


def format_duration(seconds):
    """
    Форматирует длительность из секунд в MM:SS
    """
    minutes = seconds // 60
    secs = seconds % 60
    return f"{minutes}:{secs:02d}"
