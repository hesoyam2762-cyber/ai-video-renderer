# Инструменты Remotion и ловушки рендера

Прочитай целиком перед написанием первой сцены. Версии и API сверяй с документацией установленной версии Remotion.

## 1. Главная ловушка: рендер покадровый

Remotion рисует каждый кадр отдельно, и время в нём это только `useCurrentFrame()`. Поэтому **запрещено**: CSS transition, CSS animation и @keyframes, классы Tailwind `animate-*` и `transition-*`, framer-motion, `setTimeout`, `requestAnimationFrame`, `Date.now()`, `Math.random()` без seed (используй `random("seed")` из remotion).

Библиотеки, которые анимируют сами по реальному времени (Recharts, Magic UI, Aceternity UI, анимации React Flow), без переделки в рендере дают дёрганое или пустое видео. Их встроенные анимации выключай, а значения веди от `frame`. Tailwind используй только для раскладки и типографики. Иконки (lucide-react и подобные) в сценах запрещены: вместо них реальные вырезки и нарисованные объекты (docs/09).

## 2. Набор пакетов

| Пакет | Для чего |
|---|---|
| `@remotion/paths` | прорисовка линий и контуров (`evolvePath`), положение точки на пути (`getPointAtLength`, `getLength`), импульсы и пакеты данных по связям |
| `@remotion/shapes` | базовые формы, маски |
| `@remotion/transitions` | переходы между сценами (slide, wipe, flip, clockWipe, fade) и собственные presentation |
| `@remotion/motion-blur` | смазывание при быстрых движениях и whip-переходах (дорого по времени рендера) |
| `@remotion/noise` | медленный органичный дрейф фона, света, зерна (с seed) |
| `@remotion/three`, `three`, `@react-three/fiber` | 3D-сцены: чипы, устройства, стойки, глобус, камера, матовые материалы |
| `@remotion/lottie` | готовые векторные микро-анимации, только если подходят по стилю |
| `@remotion/layout-utils` | измерение текста, подгонка под рамки |
| `@remotion/google-fonts` | шрифты (подмножество cyrillic) |
| `@remotion/media-utils` | аудио-реактивность (`visualizeAudio`) |
| `d3-scale`, `d3-shape`, `d3-geo`, `d3-hierarchy`, `topojson-client`, `world-atlas` | геометрия графиков, карты, деревья, потоки |
| `d3-force` | раскладка графов: **предрасчитай** фиксированное число тиков, чтобы раскладка была одинаковой в каждом кадре |
| `roughjs` | эффект рисунка от руки, использовать только если подходит выбранному материалу (блокнот исследователя) |

В сцене разрешены импорты только из: react, remotion, three и react-three-fiber, d3-модулей, topojson, world-atlas, roughjs, пакетов `@remotion/*`, а из kit только tokens, words и атомы из docs/09, раздел 8.

Установка: `npm i @remotion/paths @remotion/shapes @remotion/transitions @remotion/motion-blur @remotion/noise @remotion/three three @react-three/fiber @remotion/lottie @remotion/layout-utils @remotion/google-fonts @remotion/media-utils d3-scale d3-shape d3-geo d3-hierarchy d3-force topojson-client world-atlas`. Версии пакетов Remotion должны совпадать с версией `remotion`.

## 3. Рисование линий и бегущие импульсы

```tsx
import {evolvePath, getLength, getPointAtLength} from "@remotion/paths";
import {interpolate, Easing} from "remotion";

const d = "M 100 400 C 300 100, 600 700, 900 300";
const progress = interpolate(frame, [at(IDX.signal), at(IDX.signal) + 40], [0, 1], {
  easing: Easing.bezier(0.4, 0, 0.2, 1), extrapolateLeft: "clamp", extrapolateRight: "clamp",
});
const {strokeDasharray, strokeDashoffset} = evolvePath(progress, d);
const pt = getPointAtLength(d, getLength(d) * progress); // положение импульса на линии

<path d={d} fill="none" stroke={P.accent} strokeWidth={LINE.regular}
      strokeDasharray={strokeDasharray} strokeDashoffset={strokeDashoffset} />
<circle cx={pt.x} cy={pt.y} r={8} fill={P.accent} />
```
Линия рисуется ровно в момент слова о ней (`at(word_idx)`). Импульсы бегут только по тем связям, о которых говорят.

## 4. Виртуальная камера

Мир сцены лежит в одном контейнере. Камера это его `translate` и `scale`, ведущие к нужному узлу:

```tsx
const cam = (x: number, y: number, s: number) =>
  `translate(${W / 2 - x * s}px, ${H / 2 - y * s}px) scale(${s})`;

<div style={{position: "absolute", transformOrigin: "0 0", transform: cam(cx, cy, zoom)}}>
  {/* вся схема в координатах мира */}
</div>
```
`cx`, `cy`, `zoom` интерполируй между ключевыми точками (по узлам, о которых говорят), с кривой из `CAMERA_CURVES`. Сначала общий план всей схемы, потом наезд на активный узел, потом отъезд. Кривые и пружины меняй от сцены к сцене.

## 5. Графики и данные

- Графики и диаграммы пиши как собственный SVG на d3-scale и d3-shape. Так они вписываются в дизайн-код (docs/07) и подчиняются покадровому времени.
- Recharts, xyflow и UI-наборы в сценах запрещены (валидатор): они дают шаблонные графики.
- Каждый график отвечает на вопрос, а не просто анимируется: выделена точка вывода, подписан смысл, указан источник (docs/03).

## 6. 3D

- Сцена в `ThreeCanvas` из `@remotion/three`. Движение объектов и камеры считай от `useCurrentFrame()`, не используй `useFrame` из react-three-fiber.
- Материалы матовые, свет мягкий студийный (документ docs/07, материал ceramic или metal). Никакого неона и глянца.
- Рендер 3D на сервере без GPU часто требует флага `--gl` (например `angle` или `swangle`): проверь в документации Remotion для своего окружения. Тяжёлые 3D-сцены выноси в отдельные задания рендера.

## 7. Органика и шум

`noise2D("seed", frame / 120, 0)` и `noise3D` дают медленный дрейф фона, света, зерна. Всегда с seed, масштаб мал и медленен. Шум не для заполнения пустоты, а чтобы кадр дышал.

## 8. Переходы

`TransitionSeries` с встроенными presentation (`slide`, `wipe`, `flip`, `clockWipe`, `fade`) подходит для базовых вещей. **Встроенные не более половины спроектированных переходов**, остальное собственные presentation (маска по форме объекта, пролёт сквозь экран, перелистывание, нарезка), придуманные под пару кадров (docs/02, раздел 9). Валидатор требует не менее 10 разных видов переходов.

## 9. Производительность и качество

- Большие `backdrop-filter`, массивные `filter: blur` и тени сильно замедляют рендер и дают артефакты. Фоны-картинки размывай заранее при подготовке, в кадре не более одного слоя с сильным размытием.
- Motion blur включай только на быстрых движениях и переходах.
- Шрифты загружай через `@remotion/google-fonts` с подмножеством cyrillic и дожидайся загрузки до первого кадра.
- Тяжёлые сцены рендерятся отдельными заданиями матрицы (docs/04).

## 10. Как использовать чужие списки «архетипов сцен»

Списки вида «14 типов сцен» это справочник приёмов, а не расписание. Нельзя гонять сцены по такому списку по кругу: каждая сцена придумывается под свой смысл (docs/03), а приёмы из списка берутся по необходимости. Метрики разнообразия проверяет tools/validate.py.
