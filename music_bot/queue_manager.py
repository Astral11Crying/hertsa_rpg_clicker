"""
Модуль для управления очередью треков и историей.
Хранит состояние очереди, позволяет добавлять/удалять треки.
"""

import asyncio
from collections import deque
import config


class TrackQueue:
    """
    Класс для управления очередью треков.
    Работает как список: можно добавлять треки в конец и брать из начала.
    """
    
    def __init__(self):
        self._queue = deque()
        self._lock = asyncio.Lock()
    
    async def add(self, track_info):
        """
        Добавляет трек в конец очереди.
        track_info: словарь с информацией о треке (title, artist, filepath и т.д.)
        """
        async with self._lock:
            self._queue.append(track_info)
            return len(self._queue)
    
    async def get_next(self):
        """
        Берет следующий трек из начала очереди.
        Возвращает None если очередь пуста.
        """
        async with self._lock:
            if self._queue:
                return self._queue.popleft()
            return None
    
    async def peek(self):
        """
        Смотрит следующий трек не удаляя его из очереди.
        """
        async with self._lock:
            if self._queue:
                return self._queue[0]
            return None
    
    async def remove(self, index):
        """
        Удаляет трек по индексу из очереди.
        """
        async with self._lock:
            if 0 <= index < len(self._queue):
                removed = self._queue[index]
                del self._queue[index]
                return removed
            return None
    
    async def clear(self):
        """
        Очищает всю очередь.
        """
        async with self._lock:
            self._queue.clear()
    
    async def get_all(self):
        """
        Возвращает все треки в очереди как список.
        """
        async with self._lock:
            return list(self._queue)
    
    async def size(self):
        """
        Возвращает количество треков в очереди.
        """
        async with self._lock:
            return len(self._queue)
    
    async def is_empty(self):
        """
        Проверяет пустая ли очередь.
        """
        async with self._lock:
            return len(self._queue) == 0


class HistoryManager:
    """
    Класс для управления историей прослушанных треков.
    Хранит последние N треков (настраивается в config).
    """
    
    def __init__(self, max_size=None):
        self._max_size = max_size or config.HISTORY_LIMIT
        self._history = deque(maxlen=self._max_size)
        self._lock = asyncio.Lock()
    
    async def add(self, track_info):
        """
        Добавляет трек в историю.
        Если история полная, самый старый трек автоматически удаляется.
        """
        async with self._lock:
            self._history.append({
                'title': track_info.get('title', 'Unknown'),
                'artist': track_info.get('artist', 'Unknown'),
                'timestamp': asyncio.get_event_loop().time(),
            })
    
    async def get_history(self, limit=None):
        """
        Возвращает историю треков.
        limit: сколько последних треков вернуть (None = все)
        """
        async with self._lock:
            if limit:
                return list(self._history)[-limit:]
            return list(self._history)
    
    async def clear(self):
        """
        Очищает всю историю.
        """
        async with self._lock:
            self._history.clear()
    
    async def get_last(self):
        """
        Возвращает последний добавленный трек.
        """
        async with self._lock:
            if self._history:
                return self._history[-1]
            return None


# Глобальные экземпляры (используются во всем боте)
queue_manager = TrackQueue()
history_manager = HistoryManager()


async def get_queue_status():
    """
    Возвращает статус очереди для отображения пользователю.
    """
    size = await queue_manager.size()
    next_track = await queue_manager.peek()
    
    status = {
        'total_tracks': size,
        'next_title': next_track['title'] if next_track else None,
        'next_artist': next_track['artist'] if next_track else None,
    }
    
    return status


async def add_to_queue(track_info):
    """
    Удобная функция для добавления трека в очередь.
    """
    position = await queue_manager.add(track_info)
    return position


async def add_to_history(track_info):
    """
    Удобная функция для добавления трека в историю.
    """
    await history_manager.add(track_info)
