# Kylo Cel TikTok

Плагин Claude Code превращает историю в рисованный вертикальный ролик для TikTok. Цель по умолчанию — 75 секунд. После монтажа плагин проверяет, что и изображение, и готовый MP4 длятся от 61 до 90 секунд.

![Раскадровка мультфильма](docs/sheet.jpg)

## Запуск

Установи ffmpeg (включая ffprobe) и uv. Распакуй проект, затем добавь папку в Claude Code. Имя команды сохранено для совместимости.

```text
/plugin marketplace add /полный/путь/к/kylo-cel-tiktok
/plugin install kylo-cel-shorts@kylo-cel-shorts
```

```text
/kylo-cel-shorts:cel-short Сделай 75-секундный TikTok о продаже Эйфелевой башни на металлолом. Начни с момента, когда покупатель передаёт деньги. Голос я запишу сам.
```

Плагин готовит сценарий, рисует персонажей и декорации в Python + Skia, привязывает жесты и короткие титры к словам, затем сводит звук. Можно принести свою озвучку или подключить ElevenLabs. Для коммерческой публикации проверь права на выбранные голоса, музыку и эффекты.

## Пример на 62 секунды

Из корня проекта выполни команды ниже. Пример содержит 31 план и тайминги реплик. Без отдельной записи голоса он собирается с титрами и черновыми звуковыми эффектами.

```bash
cd skills/cel-short/examples/eiffel
uv run build.py stills
uv run build.py render
uv run ../../scripts/mix.py --video out/video.mp4 --events out/events.json --out out/final.mp4
python3 ../../scripts/check_tiktok.py out/final.mp4
```

Для быстрой пробы стиля в архиве есть [10-секундная сцена](docs/telegram-test.mp4). Для полного выпуска смотри [памятку по Creator Rewards](skills/cel-short/references/publish.md). Техническая проверка MP4 и решение TikTok о монетизации — отдельные этапы.

Исходный плагин — [@kyloai](https://t.me/kyloai), лицензия MIT. Шрифт Montserrat распространяется по SIL OFL.
