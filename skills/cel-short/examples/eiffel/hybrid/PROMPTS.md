# Гібрид: три шоти через генерацію

Три шоти, де код найслабший: ракурс знизу, хода на камеру, розворот до глядача. Решта фільму лишається намальованою кодом.

## Як це зробити (≈5 хвилин)

1. Відкрий ElevenLabs → **Image & Video** → вкладка **Video**.
2. Для кожного шота нижче:
   - **Start Frame**: завантаж файл `*_start.png` з цієї папки.
   - **Model**: Veo 3.1 Fast або Seedance 2.0 (обидві приймають стартовий кадр). Kling 3.0 теж підійде.
   - **Aspect ratio** 9:16, **Resolution** 1080p, **Duration** 4 s, **Sound** вимкнути (звук у фільмі свій, і без звуку дешевше).
   - Встав промпт. Перед запуском застосунок покаже ціну в кредитах: подивись на неї до натискання.
   - Згенеруй 1 варіант. Якщо стиль поплив у 3D чи фотореалізм, перегенеруй.
3. Скачай mp4 і поклади сюди з точним ім'ям: `sale.mp4`, `back.mp4`, `anyway.mp4`.
4. Напиши мені «кліпи в папці» або запусти сам:

```bash
uv run build.py render --only sale,back,anyway
```

Якщо файлу немає, шот автоматично лишається намальованим кодом, тож можна зробити один, два або всі три.

## Спільний блок стилю (вже вшитий у кожен промпт)

`Flat 2D hand-inked cartoon, clean even black outlines, flat colours with hard two-tone cel shadows, pink skin, cobalt blue shadows and peach sunlight, limited animation on twos. Keep the exact character design, clothes, colours and line weight of the first frame. No 3D render look, no photorealism, no gradients on skin, no extra characters, no text or captions, no camera cuts.`

## 1. `sale` — «A man is selling the Eiffel Tower.» (у фільмі 2,0 с)

Стартовий кадр: `sale_start.png`

```text
Low-angle hero shot. The camera starts near the paving stones looking up at the tall man in the pinstripe suit and top hat, then cranes up and pushes in as he sweeps his right arm up toward the Eiffel Tower like a salesman presenting it. The big paper price tag tied to the tower swings in the wind, a few pigeons take off behind him, his shadow stays on the terrace. Flat 2D hand-inked cartoon, clean even black outlines, flat colours with hard two-tone cel shadows, pink skin, cobalt blue shadows and peach sunlight, limited animation on twos. Keep the exact character design, clothes, colours and line weight of the first frame. No 3D render look, no photorealism, no gradients on skin, no extra characters, no text or captions, no camera cuts.
```

## 2. `back` — «So that same year, Lustig comes back.» (у фільмі 2,2 с)

Стартовий кадр: `back_start.png`

```text
The man in the pinstripe suit and top hat walks straight toward the camera along the stone terrace with a confident, jaunty stride, arms swinging, legs clearly stepping, growing larger in frame. In the last second he stops, lifts his top hat by the brim and gives a sly smile. The camera dollies back slowly in front of him; the Eiffel Tower and rooftops stay behind him with gentle parallax. Flat 2D hand-inked cartoon, clean even black outlines, flat colours with hard two-tone cel shadows, pink skin, cobalt blue shadows and peach sunlight, limited animation on twos. Keep the exact character design, clothes, colours and line weight of the first frame. No 3D render look, no photorealism, no gradients on skin, no extra characters, no text or captions, no camera cuts.
```

## 3. `anyway` — «He sold it anyway.» (у фільмі 2,7 с, останній шот)

Стартовий кадр: `anyway_start.png`

```text
Medium close-up on a ship's deck. The man in the top hat turns his head and shoulders from three-quarter view to face the camera, lifts his hat off his head with one hand, winks and grins, and fans a handful of banknotes with the other hand. Sea waves roll behind him and the horizon bobs gently. Slow push-in. Flat 2D hand-inked cartoon, clean even black outlines, flat colours with hard two-tone cel shadows, pink skin, cobalt blue shadows and peach sunlight, limited animation on twos. Keep the exact character design, clothes, colours and line weight of the first frame. No 3D render look, no photorealism, no gradients on skin, no extra characters, no text or captions, no camera cuts.
```

## Якщо хочеш справжній ракурс знизу в першому шоті

Модель відео від плаского кадру дасть наїзд і паралакс, але не завжди опустить камеру. Надійніше спершу зробити ключовий кадр:

1. Вкладка **Image**, модель Nano Banana (Gemini 3 Pro Image) або GPT Image 2, **Image Refs**: `sale_start.png` і `cast.jpg`.
2. Промпт:

```text
Redraw this exact scene from a dramatic low camera angle near the ground, looking up: the same tall man in the navy pinstripe suit and top hat towers in the foreground, the Eiffel Tower rises behind him against the sky, a big paper price tag hangs from the tower. Same flat 2D hand-inked cartoon style as the references: clean even black outlines, flat colours, hard two-tone cel shadows, pink skin, cobalt and peach palette. Vertical 9:16. No 3D render look, no photorealism, no text other than the tag.
```

3. Результат використай як Start Frame для промпта 1.

## Що з автоматизацією

Я перевірив твій ключ API (запитами, які нічого не генерують):

- ключу бракує дозволу `image_video_generation`: його вмикають у Settings → API Keys → редагування ключа → Image & Video;
- за документацією цей API працює лише з плану Pro, тож на Starter він, імовірно, відповість `402 paid_plan_required` навіть із дозволом.

Якщо дозвіл увімкнеш і API пустить, я зможу генерувати ці шоти сам і одразу вставляти у фільм.
