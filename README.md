# 🎵 Spotify Downloader Telegram Bot

Telegram бот для скачивания музыки из Spotify.

## Как работает бот

1. Ты отправляешь ссылку из Spotify (например: `https://open.spotify.com/track/4cOdK2wGLETKBW3PvgPWqT`)
2. Бот находит этот трек на YouTube
3. Скачивает и конвертирует в MP3 (320 kbps)
4. Отправляет тебе аудиофайл в чат
5. Ты нажимаешь на файл и сохраняешь куда хочешь

**Поддерживает:** треки, альбомы, плейлисты

---

## 📋 ИНСТРУКЦИЯ ПО УСТАНОВКЕ

### ШАГ 1: Создаём репозиторий на GitHub

1. Заходим на https://github.com
2. Нажимаем зелёную кнопку **"New"** (или **"+"** → **"New repository"**)
3. Вводим название: `spotify-bot`
4. Ставим **Private** (приватный)
5. Нажимаем **"Create repository"**

### ШАГ 2: Загружаем файлы в GitHub

1. На странице созданного репозитория нажимаем **"uploading an existing file"**
2. Перетаскиваем файлы: `bot.py`, `requirements.txt`
3. Нажимаем **"Commit changes"**

### ШАГ 3: Получаем токен бота

1. Открываем Telegram, ищем **@BotFather**
2. Отправляем `/newbot`
3. Вводим имя бота (например: `Spotify Downloader`)
4. Вводим username бота (например: `my_spotify_dl_bot`)
5. **Копируем токен** (строка вида `7123456789:AAHxxxxxxxxxxxxxxxxxxxxxxx`)

### ШАГ 4: Подключаемся к серверу через PuTTY

1. Открываем PuTTY
2. Вводим IP сервера
3. Нажимаем **Open**
4. Логин: `root`
5. Пароль: ваш пароль

### ШАГ 5: Устанавливаем бота на сервер

**Копируй и вставляй команды по очереди (правый клик в PuTTY = вставить):**

```bash
# 1. Обновляем систему и ставим нужное
apt update && apt install -y git ffmpeg python3-venv

# 2. Клонируем репозиторий (замени USERNAME на свой логин GitHub)
cd /root
git clone https://github.com/USERNAME/spotify-bot.git
cd spotify-bot

# 3. Создаём виртуальное окружение
python3 -m venv venv
source venv/bin/activate

# 4. Устанавливаем зависимости
pip install --upgrade pip
pip install -r requirements.txt
```

### ШАГ 6: Создаём файл сервиса

```bash
nano /etc/systemd/system/spotify_bot.service
```

**Вставляем (заменив YOUR_TOKEN на токен от BotFather):**

```ini
[Unit]
Description=Spotify Downloader Telegram Bot
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/root/spotify-bot
Environment=BOT_TOKEN=YOUR_TOKEN
ExecStart=/root/spotify-bot/venv/bin/python bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

**Сохраняем:** `Ctrl+X` → `Y` → `Enter`

### ШАГ 7: Запускаем бота

```bash
systemctl daemon-reload
systemctl enable spotify_bot
systemctl start spotify_bot
```

### ШАГ 8: Проверяем

```bash
systemctl status spotify_bot
```

Должно показать **active (running)** зелёным.

---

## 🔧 Полезные команды

```bash
# Посмотреть статус
systemctl status spotify_bot

# Перезапустить бота
systemctl restart spotify_bot

# Остановить бота
systemctl stop spotify_bot

# Смотреть логи в реальном времени
journalctl -u spotify_bot -f

# Посмотреть последние 50 строк логов
journalctl -u spotify_bot -n 50
```

---

## ❓ Возможные проблемы

### Бот не запускается
```bash
journalctl -u spotify_bot -n 50
```
Смотри ошибку в логах.

### "FFmpeg not found"
```bash
apt install ffmpeg
```

### Долго скачивает
Это нормально для плейлистов/альбомов. Один трек качается ~10-30 секунд.

### Файл больше 50MB
Telegram не пропускает файлы больше 50MB. Бот отправит ошибку.

### "Track not found"
Трек не нашёлся на YouTube. Попробуй другой.

---

## 📱 Как пользоваться ботом

1. Открываем своего бота в Telegram
2. Нажимаем `/start`
3. Копируем ссылку из Spotify:
   - Открываем трек в Spotify
   - Нажимаем **"..."** → **"Поделиться"** → **"Копировать ссылку"**
4. Вставляем ссылку боту
5. Ждём ~10-30 секунд
6. Получаем MP3 файл!
7. Нажимаем на файл → сохраняем
