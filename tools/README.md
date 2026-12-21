# Capacity China — автоматический контент

- Генератор каруселей: `python3 tools/make_carousel.py specs.json` (нужен `pip install cairocffi`, шрифт Inter). Типы слайдов: cover, items, table, big, cta. Формат 1080x1350. Китайские иероглифы шрифт не рисует — только латиница/кириллица.
- Готовые слайды кладутся в `carousels/<YYYY-MM-DD>_<slug>/slide_XX.jpg` (JPEG q95) и пушатся в main.
- Публичный адрес: https://raw.githubusercontent.com/ikhalmurzaev-lab/capacity-china-media/main/carousels/<папка>/slide_XX.jpg
- Публикация: Metricool, brand id 9101452, Instagram, тип POST, время 10:05 Asia/Almaty.
- Правила контента: аудитория — бизнес Казахстана с закупками в Китае от $50 000; придуманные примеры — «типичная ситуация», цифры помечать «условно»; не обещать цены и проценты экономии; у каждого поста кодовое слово для Direct (ЗАВОД, РАСЧЁТ, ВОПРОСЫ, ДОКУМЕНТЫ, ОПЛАТА, СРОКИ, ДОГОВОР, ЦЕНА, ПРОВЕРКА).
- Контент-план на 30 дней: https://claude.ai/artifact/KUPRQH7mm3Kv1uxPBJocLu
- Журнал опубликованного: `log.md`.
