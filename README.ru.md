<div align="center">
<img src="docs/logo.png" width="192px" alt="" />
<h1>OpenFreebuds <small>(форк)</small></h1>
<p>Десктопное приложение для управления беспроводными наушниками HUAWEI/Honor<br/>
с более информативным попапом подключения и поддержкой новых моделей</p>
<p>
<img src="https://img.shields.io/github/v/release/MrRedFoxxx/OpenFreebuds" alt="Релиз форка"/>
<img src="https://img.shields.io/badge/license-GPL--3.0-blue" alt="Лицензия"/>
<a href="https://github.com/MrRedFoxxx/OpenFreebuds/actions/workflows/on_push.yml">
<img src="https://github.com/MrRedFoxxx/OpenFreebuds/actions/workflows/on_push.yml/badge.svg" alt="Статус сборки"/>
</a>
</p>
<p>
<a href="https://github.com/MrRedFoxxx/OpenFreebuds/releases"><b>💿 Скачать</b></a>
| <a href="https://github.com/melianmiko/OpenFreebuds"><b>Оригинальный проект</b></a>
</p>
<p>
<b>🇷🇺 Русский</b> | <a href="./README.md">🇬🇧 English</a> | <a href="./README_zh-CN.md">🇨🇳 中文</a>
</p>
</div>

## Что это

Это **личный форк** замечательного приложения
[OpenFreebuds](https://github.com/melianmiko/OpenFreebuds) от
[MelianMiko](https://mmk.pw/en/).

- **Основа:** релиз апстрима **0.18.1** (исходники на этом теге);
- **Автор оригинала:** MelianMiko — вся заслуга за основное приложение,
  реализацию Bluetooth-протокола, драйверы и интерфейс принадлежит ему;
- **Лицензия:** GPL-3.0, как и у апстрима;
- **Статус:** личный/экспериментальный форк. Это не официальный релиз
  OpenFreebuds, апстрим его не поддерживает, баги форка — мои.

Форк сохраняет все возможности апстрима и добавляет то, что описано ниже,
в основном вокруг попапа подключения и FreeBuds Pro 5.

## Что добавлено в форке

### 1. Попап подключения с реальными анимациями HUAWEI

При подключении наушников приложение может показывать попап с реальным
рендером устройства из ресурсов HUAWEI — анимированным и в цвете твоих наушников.

- **39 анимаций** для 10 моделей / всех расцветок (FreeBuds Pro 5 / 4 / 3 / 2 / Pro,
  FreeBuds 6i / 3, FreeBuds Studio, FreeLace Pro 2, FreeClip 2) плюс
  **67 статичных рендеров** для моделей без видео в ресурсах HUAWEI.
- **Три варианта отображения** (Настройки → Интерфейс → *Попап подключения*):
  - **OpenFreebuds style** — оригинальный попап только с зарядом, без картинки;
  - **HUAWEI style** — большая карточка как в мобильном приложении HUAWEI Audio:
    рендер устройства и индикаторы заряда под каждым объектом;
  - **Dynamic Island** — чёрная «пилюля» у верхнего края экрана;
- Позиция попапа: **снизу** или **сверху** экрана;
- Расцветка определяется автоматически из TLV device-info;
- Все анимации — WebP 30 fps, воспроизводятся через `QMovie`;

> **Анимации не распространяются с этим репозиторием** — это медиа HUAWEI,
> защищённое авторским правом. Сгенерируй их локально с публичного CDN HUAWEI:
> `python scripts/fetch_popup_clips.py --all` (см. ниже). Без них приложение
> тоже работает — карточка просто не показывает рендер устройства.

### 2. Дополнительные возможности FreeBuds Pro 5

- **Жесты сжатия (pinch):** одно / два / три сжатия, варианты во время звонка,
  а также удержание с отдельными действиями для левого и правого наушника;
- **Тройной тап**;
- **Действия «AI-клавиши» по долгому нажатию:** циклическое переключение шума,
  голосовой помощник, быстрое аудио (`0x2B 0x92 / 0x93` и `0x2B 0x16`,
  проверено на живом устройстве);
- **Исправленные пресеты эквалайзера:** Bass, Balanced, Voice, Classical
  (раньше часть id была сопоставлена неверно);
- Детали протокола — в
  [docs/devices/HUAWEI_FreeBuds_Pro_5.md](./docs/devices/HUAWEI_FreeBuds_Pro_5.md).


### 3. Исправления для Windows и драйверов

- Убран дублирующийся обработчик `StateInEar` в драйвере FreeBuds Pro;

### 4. Инструменты для пересборки ассетов

Арт попапа не нарисован руками — всё можно пересобрать с публичного CDN HUAWEI:

| Скрипт | Назначение |
| --- | --- |
| `scripts/fetch_popup_clips.py` | скачать паки всех расцветок, найти границы контента, конвертировать в WebP |
| `scripts/video_to_webp.py` | обрезать, вырезать фон и конвертировать один MP4 в анимированный WebP |
| `scripts/lottie_to_webp.py` | отрендерить Lottie JSON в анимированный WebP |

```bash
# все модели, все расцветки (нужны ffmpeg, Pillow, numpy)
python scripts/fetch_popup_clips.py --all --jobs 8
```

## Возможности, унаследованные от апстрима

- Динамическая иконка в трее: текущий режим шумоподавления и уровень заряда;
- Меню трея с уровнями заряда и настройками шумоподавления;
- Отдельные числовые иконки для левого наушника, правого и кейса;
- Диалог настроек устройства: эквалайзер, жесты, автопауза, dual connect,
  режим низкой задержки, язык голосовых подсказок, качество звука;
- Встроенный HTTP-сервер для удалённого управления и скриптов;
- Глобальные горячие клавиши (Windows и Xorg-Linux).

![Превью настроек](docs/preview_1.png)

## Совместимость устройств

Та же, что и в апстриме 0.18.1. Точный список функций — на страницах устройств;
если твоей модели нет в списке, попробуй профиль похожей.

- [HUAWEI FreeBuds 3](./docs/devices/HUAWEI_FreeBuds_3.md)
- [HUAWEI FreeBuds 4i](./docs/devices/HUAWEI_FreeBuds_4i.md)
  - **HONOR Earbuds 2 / 2 SE / 2 Lite** — то же самое
- [HUAWEI FreeBuds 5i](./docs/devices/HUAWEI_FreeBuds_5i.md)
- [HUAWEI FreeBuds 6i](./docs/devices/HUAWEI_FreeBuds_6i.md)
- [HUAWEI FreeBuds Pro](./docs/devices/HUAWEI_FreeBuds_Pro.md)
- [HUAWEI FreeBuds Pro 2](./docs/devices/HUAWEI_FreeBuds_Pro_2.md)
- [HUAWEI FreeBuds Pro 3](./docs/devices/HUAWEI_FreeBuds_Pro_3.md)
  - **HUAWEI FreeBuds Pro 4** — то же самое
- [HUAWEI FreeBuds Pro 5](./docs/devices/HUAWEI_FreeBuds_Pro_5.md)
- [HUAWEI FreeBuds SE](./docs/devices/HUAWEI_FreeBuds_SE.md)
- [HUAWEI FreeBuds SE 2](./docs/devices/HUAWEI_FreeBuds_SE_2.md)
- [HUAWEI FreeBuds SE 4 ANC](./docs/devices/HUAWEI_FreeBuds_SE_4.md)
- [HUAWEI FreeBuds Studio](./docs/devices/HUAWEI_FreeBuds_Studio.md)
- [HUAWEI FreeClip](./docs/devices/HUAWEI_FreeClip.md)
- [HUAWEI FreeClip 2](./docs/devices/HUAWEI_FreeClip_2.md)
- [HUAWEI FreeLace Pro](./docs/devices/HUAWEI_FreeLace_Pro.md)
- [HUAWEI FreeLace Pro 2](./docs/devices/HUAWEI_FreeLace_Pro_2.md)

## Скачивание и установка

Собрано в этом форке, доступно на странице релизов:

| Файл | Описание |
| --- | --- |
| `openfreebuds_<версия>_x86_64_windows.exe` | установщик для Windows x86_64 (нужны права администратора) |
| `openfreebuds_<версия>_x86_64_windows_portable.exe` | портативная версия Windows x86_64, установка не нужна |
| `openfreebuds-<версия>-py3-none-any.whl` | wheel для `pip install`, любая ОС |
| `openfreebuds-<версия>.tar.gz` | архив исходников |

Исходники репозитория **не содержат медиа HUAWEI**. Архивы релиза, собранные
владельцем форка, могут включать анимации попапа, если он сгенерировал их
локально; ответственность за это несёт тот, кто собирает и публикует сборку.

## Сборка из исходников

Стандартные инструкции апстрима работают:

1. Установи Python 3.13+, [PDM](https://pdm-project.org/en/latest/) и
   [Just](https://github.com/casey/just);
2. `pdm install`;
3. `just start` — запуск, `just win32` — сборка Windows-инсталлера и портатива.

Замечания по форку:

- Анимации попапа **не лежат в репозитории** (это медиа HUAWEI). Перед сборкой
  релиза с анимациями сгенерируй их:
  `python scripts/fetch_popup_clips.py --all --jobs 8` (нужны `ffmpeg` в PATH,
  `Pillow`, `numpy`). Приложение собирается и работает и без них;
- Форк также собирался в обычном виртуальном окружении:
  `python -m venv .venv`, установка зависимостей, затем
  `python -m pip install pyinstaller`, затем
  `pyinstaller scripts/windows/openfreebuds_portable.spec` (портатив) или
  `pyinstaller scripts/windows/openfreebuds.spec` + `makensis` для инсталлера;
- Тесты: `python -m pytest openfreebuds/test openfreebuds/driver/huawei/test openfreebuds_qt/tray/test_battery.py`.

## Лицензия и благодарности

- Приложение распространяется под **GPL-3.0**, см. [LICENSE](./LICENSE).
  Форк сохраняет ту же лицензию, что и апстрим.
- **Оригинальный проект:** <https://github.com/melianmiko/OpenFreebuds>,
  автор MelianMiko. Если нравится приложение — поддержи оригинального автора.
- **Автор форка:** [MrRedFoxxx](https://github.com/MrRedFoxxx).

### Использование изменений форка

Автор форка **не заявляет** каких-либо дополнительных прав на сделанные здесь
изменения. MelianMiko (автор оригинала) — и кто угодно другой — может
использовать, копировать, изменять, объединять, публиковать и распространять
любую часть этого форка на условиях GPL-3.0 без отдельного разрешения.
Указание авторства приветствуется, но не требуется сверх того, что говорит лицензия.
