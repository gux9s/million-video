# MILLION VIDEO — Storyworld

Оригинальная рисованная анимация 2D/2.5D для массовой аудитории: удивительные реальные истории, исторические события, легенды и явно обозначенные what-if.

- [Мастер-скилл](skills/million-story/SKILL.md) · [Стиль](skills/million-story/STYLE.md) · [Редактор историй](skills/million-story/STORY.md)
- Skia для рисованной актёрской игры, Three.js для многослойной анимации и параллакса. **Без Blender, GLB и внешних 3D-моделей.**
- [Опциональный Three.js renderer](skills/million-story/three/README.md): рисованные SVG/PNG на плоских слоях, программная камера и движение.
- Исходный cel-short сохранён. Лицензия MIT и исходное авторство сохранены.

## Новый режим

```text
/kylo-cel-shorts:million-story Сделай историю на 70 секунд о том, как человек продал Эйфелеву башню. Стиль MILLION, английская озвучка.
```

```bash
python3 skills/million-story/pipeline.py init shorts/my-story
# Подготовить story.json, FACTS.md, сценарий, озвучку и планы.
python3 skills/million-story/story_check.py shorts/my-story/story.json
python3 skills/million-story/pipeline.py check shorts/my-story/manifest.json --media
python3 skills/million-story/pipeline.py assemble shorts/my-story/manifest.json --audio shorts/my-story/mix.wav --out shorts/my-story/final.mp4
```

Python 3.10+, FFmpeg/ffprobe с libx264 и libass. Three.js необязателен: установка в его каталоге через npm install и npx playwright install chromium. Движок собирает сцены, но не рисует автоматически без агента. Проверка структуры истории не заменяет проверку фактов и качества. Финал 1080×1920, 30 fps, 61–90 секунд.

---

## Оригинальный режим Kylo Cel TikTok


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

Для исторических героев плагин использует портреты и фотографии как источники внешности. У каждого героя свой силуэт, костюм и манера движения в общем стиле с исходным светом и цветокоррекцией. [Сравнить оригинал со стилистическими этюдами Репортёра и Виолетты](skills/cel-short/assets/cast-design-studies.jpg).

## Монтаж и просмотр

Монтаж чередует крупные планы, детали и реакции. Команда `pace` показывает затянутые планы и секунды для возможной перебивки. `animatic` собирает быстрый черновик с точными таймингами субтитров. Для него можно добавить `--voice voice.wav`. Субтитры группируются по смыслу и времени чтения, короткие фразы освобождают экран к следующей реплике.

[Демо начала в 1080 × 1920](docs/tiktok-opening-hd.mp4) длится 5,9 секунды. Субтитры стоят на одной линии и сохраняют размер при смене фразы.

Проверь начало командами `uv run build.py contact --first 3` и `uv run build.py animatic --first 6`. В примере первая фраза видна целиком с первого кадра. После публикации используй [памятку по удержанию](skills/cel-short/references/publish.md#как-понять-помог-ли-монтаж), чтобы выбрать следующую правку по графику просмотра.

## Пример на 62 секунды

Из корня проекта выполни команды ниже. Пример содержит 38 планов за 62,27 секунды, медианный план длится 1,65 секунды. Первая перебивка происходит через 0,87 секунды. Без отдельной записи голоса он собирается с титрами и черновыми звуковыми эффектами.

```bash
cd skills/cel-short/examples/eiffel
uv run build.py pace
uv run build.py animatic
uv run build.py stills
uv run build.py render
uv run ../../scripts/mix.py --video out/video.mp4 --events out/events.json --out out/final.mp4
python3 ../../scripts/check_tiktok.py out/final.mp4
```

Для быстрой пробы стиля в архиве есть [10-секундная сцена](docs/telegram-test.mp4). Для полного выпуска смотри [памятку по Creator Rewards](skills/cel-short/references/publish.md). Техническая проверка MP4 и решение TikTok о монетизации — отдельные этапы.

Исходный плагин — [@kyloai](https://t.me/kyloai), лицензия MIT. Шрифт Montserrat распространяется по SIL OFL.
