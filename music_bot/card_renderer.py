"""
Модуль для генерации красивых карточек треков с помощью Pillow.
Создает изображения с обложкой, названием, артистом и визуальными эффектами.
"""

from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os
import io
import config


def get_font(size):
    """
    Получает шрифт нужного размера.
    Пробует несколько вариантов, чтобы работать на разных системах.
    """
    # Список популярных шрифтов для проверки
    font_paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
        "C:\\Windows\\Fonts\\arialbd.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
    ]
    
    for font_path in font_paths:
        if os.path.exists(font_path):
            try:
                return ImageFont.truetype(font_path, size)
            except:
                continue
    
    # Если ни один шрифт не найден, используем стандартный
    try:
        return ImageFont.load_default()
    except:
        return None


def create_gradient_background(width, height, colors):
    """
    Создает градиентный фон для карточки.
    colors - список цветов для градиента (например, [(40, 40, 60), (20, 20, 40)])
    """
    base = Image.new('RGB', (width, height), colors[0])
    draw = ImageDraw.Draw(base)
    
    # Создаем вертикальный градиент
    for y in range(height):
        r = int(colors[0][0] + (colors[1][0] - colors[0][0]) * y / height)
        g = int(colors[0][1] + (colors[1][1] - colors[0][1]) * y / height)
        b = int(colors[0][2] + (colors[1][2] - colors[0][2]) * y / height)
        draw.line((0, y, width, y), fill=(r, g, b))
    
    return base


def round_corners(image, radius):
    """
    Закругляет углы изображения.
    """
    circle = Image.new('L', (radius * 2, radius * 2), 0)
    draw = ImageDraw.Draw(circle)
    draw.ellipse((0, 0, radius * 2, radius * 2), fill=255)
    
    alpha = Image.new('L', image.size, 255)
    w, h = image.size
    
    # Применяем закругления к каждому углу
    alpha.paste(circle.crop((0, 0, radius, radius)), (0, 0))
    alpha.paste(circle.crop((radius, 0, radius * 2, radius)), (w - radius, 0))
    alpha.paste(circle.crop((0, radius, radius, radius * 2)), (0, h - radius))
    alpha.paste(circle.crop((radius, radius, radius * 2, radius * 2)), (w - radius, h - radius))
    
    image.putalpha(alpha)
    return image


def add_shadow(image, offset=(5, 5), blur=10, color=(0, 0, 0, 100)):
    """
    Добавляет тень к изображению.
    """
    shadow = image.copy()
    shadow = shadow.filter(ImageFilter.GaussianBlur(blur))
    
    # Создаем слой с тенью
    shadow_layer = Image.new('RGBA', 
                             (image.width + offset[0] * 2, image.height + offset[1] * 2), 
                             (0, 0, 0, 0))
    
    shadow_layer.paste(shadow, offset)
    
    # Комбинируем с оригиналом
    result = Image.new('RGBA', 
                       (image.width + offset[0] * 2, image.height + offset[1] * 2), 
                       (0, 0, 0, 0))
    result.paste(shadow_layer, (0, 0))
    result.paste(image, (offset[0], offset[1]))
    
    return result


def create_track_card_neon(title, artist, cover_path=None):
    """
    Создает карточку трека в НЕОНОВОМ стиле.
    Яркие цвета, свечение, современный вид.
    
    Отличия от шаблонного дизайна:
    - Вместо скучного белого фона - темный градиент с неоновыми акцентами
    - Текст со свечением вместо обычного черного текста
    - Динамические элементы (линии, точки) для ощущения "живого" интерфейса
    - Обложка интегрирована в общий дизайн, а не просто вставлена квадратом
    """
    width = config.CARD_WIDTH
    height = config.CARD_HEIGHT
    
    # Создаем темный градиентный фон
    bg_colors = [(20, 10, 40), (50, 20, 80)]
    background = create_gradient_background(width, height, bg_colors)
    draw = ImageDraw.Draw(background)
    
    # Рисуем неоновые линии по краям
    neon_color = (0, 255, 255)
    line_width = 3
    
    # Верхняя линия
    draw.line([(20, 20), (width - 20, 20)], fill=neon_color, width=line_width)
    # Нижняя линия
    draw.line([(20, height - 20), (width - 20, height - 20)], fill=neon_color, width=line_width)
    # Левая линия
    draw.line([(20, 20), (20, height - 20)], fill=neon_color, width=line_width)
    # Правая линия
    draw.line([(width - 20, 20), (width - 20, height - 20)], fill=neon_color, width=line_width)
    
    # Добавляем декоративные точки
    dot_positions = [
        (30, 30), (width - 30, 30),
        (30, height - 30), (width - 30, height - 30)
    ]
    for pos in dot_positions:
        draw.ellipse([pos[0] - 4, pos[1] - 4, pos[0] + 4, pos[1] + 4], fill=neon_color)
    
    # Обработка обложки
    cover_size = 200
    cover_x = (width - cover_size) // 2
    cover_y = 80
    
    if cover_path and os.path.exists(cover_path):
        try:
            cover = Image.open(cover_path).convert('RGBA')
            cover = cover.resize((cover_size, cover_size), Image.Resampling.LANCZOS)
            
            # Добавляем неоновую рамку вокруг обложки
            border = Image.new('RGBA', (cover_size + 10, cover_size + 10), (0, 0, 0, 0))
            border_draw = ImageDraw.Draw(border)
            border_draw.rectangle([0, 0, cover_size + 9, cover_size + 9], outline=neon_color, width=2)
            
            # Размещаем обложку с рамкой
            background.paste(cover, (cover_x + 5, cover_y + 5))
            background.paste(border, (cover_x, cover_y), border)
        except Exception as e:
            print(f"Ошибка загрузки обложки: {e}")
            # Если обложка не загрузилась, рисуем заглушку
            draw.rectangle([cover_x, cover_y, cover_x + cover_size, cover_y + cover_size], 
                          fill=(40, 30, 60))
            draw.text((cover_x + cover_size // 2 - 20, cover_y + cover_size // 2 - 10), 
                     "♪", fill=neon_color, font=get_font(40))
    else:
        # Заглушка если нет обложки
        draw.rectangle([cover_x, cover_y, cover_x + cover_size, cover_y + cover_size], 
                      fill=(40, 30, 60))
        draw.text((cover_x + cover_size // 2 - 20, cover_y + cover_size // 2 - 10), 
                 "♪", fill=neon_color, font=get_font(40))
    
    # Получаем шрифты
    title_font = get_font(config.FONT_SIZE_TITLE)
    artist_font = get_font(config.FONT_SIZE_ARTIST)
    
    # Текст названия (с эффектом свечения через многократное рисование)
    text_y = cover_y + cover_size + 30
    title_bbox = draw.textbbox((0, 0), title, font=title_font)
    title_width = title_bbox[2] - title_bbox[0]
    title_x = (width - title_width) // 2
    
    # Свечение текста (несколько слоев с размытием)
    glow_color = (100, 255, 255)
    for offset in [-1, 1]:
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                if abs(dx) + abs(dy) > 1:
                    draw.text((title_x + dx, text_y + dy), title, fill=(30, 30, 50), font=title_font)
    
    # Основной текст названия
    draw.text((title_x, text_y), title[:25] + "..." if len(title) > 25 else title, 
             fill=(255, 255, 255), font=title_font)
    
    # Текст артиста
    artist_y = text_y + 45
    artist_bbox = draw.textbbox((0, 0), artist, font=artist_font)
    artist_width = artist_bbox[2] - artist_bbox[0]
    artist_x = (width - artist_width) // 2
    
    draw.text((artist_x, artist_y), artist[:30] + "..." if len(artist) > 30 else artist, 
             fill=(200, 200, 255), font=artist_font)
    
    # Декоративная линия под текстом
    line_y = artist_y + 35
    line_width_val = min(title_width, artist_width) + 40
    line_x = (width - line_width_val) // 2
    draw.line([(line_x, line_y), (line_x + line_width_val, line_y)], 
             fill=(100, 100, 150), width=2)
    
    # Конвертируем в RGBA для сохранения с прозрачностью
    background = background.convert('RGBA')
    
    # Сохраняем в буфер
    buffer = io.BytesIO()
    background.save(buffer, format='PNG')
    buffer.seek(0)
    
    return buffer


def create_track_card_minimal(title, artist, cover_path=None):
    """
    Создает карточку трека в МИНИМАЛИСТИЧНОМ стиле.
    Альтернативный контрастный дизайн: чистый, светлый, без излишеств.
    
    Отличия от неоновой версии:
    - Светлый фон вместо темного
    - Простая типографика без эффектов
    - Акцент на контенте, минимум декора
    - Пастельные тона вместо ярких
    """
    width = config.CARD_WIDTH
    height = config.CARD_HEIGHT
    
    # Создаем светлый фон
    background = Image.new('RGB', (width, height), (245, 245, 250))
    draw = ImageDraw.Draw(background)
    
    # Легкая тень по краям
    draw.rectangle([5, 5, width - 5, height - 5], fill=(250, 250, 255))
    
    # Обработка обложки
    cover_size = 180
    cover_x = (width - cover_size) // 2
    cover_y = 60
    
    if cover_path and os.path.exists(cover_path):
        try:
            cover = Image.open(cover_path).convert('RGBA')
            cover = cover.resize((cover_size, cover_size), Image.Resampling.LANCZOS)
            
            # Мягкая тень под обложкой
            shadow = cover.copy()
            shadow = shadow.filter(ImageFilter.GaussianBlur(10))
            background.paste(shadow, (cover_x + 5, cover_y + 5))
            
            # Размещаем обложку
            background.paste(cover, (cover_x, cover_y))
        except Exception as e:
            print(f"Ошибка загрузки обложки: {e}")
            # Заглушка
            draw.rounded_rectangle([cover_x, cover_y, cover_x + cover_size, cover_y + cover_size],
                                  radius=10, fill=(220, 220, 230))
            draw.text((cover_x + cover_size // 2 - 15, cover_y + cover_size // 2 - 15), 
                     "♪", fill=(150, 150, 170), font=get_font(40))
    else:
        # Заглушка если нет обложки
        draw.rounded_rectangle([cover_x, cover_y, cover_x + cover_size, cover_y + cover_size],
                              radius=10, fill=(220, 220, 230))
        draw.text((cover_x + cover_size // 2 - 15, cover_y + cover_size // 2 - 15), 
                 "♪", fill=(150, 150, 170), font=get_font(40))
    
    # Получаем шрифты
    title_font = get_font(config.FONT_SIZE_TITLE)
    artist_font = get_font(config.FONT_SIZE_ARTIST)
    
    # Текст названия
    text_y = cover_y + cover_size + 25
    title_bbox = draw.textbbox((0, 0), title, font=title_font)
    title_width = title_bbox[2] - title_bbox[0]
    title_x = (width - title_width) // 2
    
    draw.text((title_x, text_y), title[:25] + "..." if len(title) > 25 else title, 
             fill=(40, 40, 50), font=title_font)
    
    # Текст артиста
    artist_y = text_y + 40
    artist_bbox = draw.textbbox((0, 0), artist, font=artist_font)
    artist_width = artist_bbox[2] - artist_bbox[0]
    artist_x = (width - artist_width) // 2
    
    draw.text((artist_x, artist_y), artist[:30] + "..." if len(artist) > 30 else artist, 
             fill=(100, 100, 120), font=artist_font)
    
    # Тонкая разделительная линия
    line_y = artist_y + 35
    line_width_val = min(title_width, artist_width) + 40
    line_x = (width - line_width_val) // 2
    draw.line([(line_x, line_y), (line_x + line_width_val, line_y)], 
             fill=(200, 200, 210), width=1)
    
    # Сохраняем в буфер
    buffer = io.BytesIO()
    background.save(buffer, format='PNG')
    buffer.seek(0)
    
    return buffer


def generate_card(title, artist, cover_path=None, style="neon"):
    """
    Основная функция для генерации карточки.
    style: "neon" или "minimal"
    """
    if style == "minimal":
        return create_track_card_minimal(title, artist, cover_path)
    else:
        return create_track_card_neon(title, artist, cover_path)
