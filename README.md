Как запустить

1. Создай проект, положи файлы как выше.

2. Установи зависимости:

Создаем виртуальное окружение:
python3 -m venv .venv      # Windows: python -m venv .venv

Активируем виртуальное окружение:
source .venv/bin/activate  # Windows: .venv\Scripts\activate

Устанавливаем зависимости:
pip install -r requirements.txt

3. Скопируй .env.example в .env и заполни токены/модель. 
Скопируй promts_example.py в файл promts.py вставь в него свой prompt

4. Запусти бота:

python3 -m app.bot         # Windows: python -m app.bot


5. В Telegram найди своего бота, отправь /start, потом — фото лица девушки.