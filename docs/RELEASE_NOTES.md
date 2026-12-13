# Release notes — OpenFreebuds fork 0.18.1

Suggested release title (EN): `OpenFreebuds 0.18.1 (fork) — connect popup with real HUAWEI animations`
Заголовок для GitHub (RU): `OpenFreebuds 0.18.1 (форк) — попап подключения с реальными анимациями HUAWEI`

Tag / тег: `v0.18.1-fork.1`

Всё, что ниже — готовое описание релиза: сначала русская версия, затем английская.

---

## Русский

### Что это

**Неофициальный бесплатный форк** [OpenFreebuds](https://github.com/melianmiko/OpenFreebuds)
от MelianMiko, на основе апстрима **0.18.1**. Вся заслуга за оригинальное
приложение, реализацию Bluetooth-протокола, драйверы и интерфейс принадлежит
оригинальному автору. Апстрим эту сборку не поддерживает.

### Что нового в этом форке

**Попап подключения с реальной анимацией HUAWEI**

- 39 анимаций для 10 моделей / всех расцветок (FreeBuds Pro 5 / 4 / 3 / 2 / Pro,
  FreeBuds 6i / 3, FreeBuds Studio, FreeLace Pro 2, FreeClip 2) и 67 статичных
  рендеров для моделей без видео в ресурсах HUAWEI;
- три варианта в Настройках → Интерфейс → *Попап подключения*:
  - **OpenFreebuds style** — оригинальный попап только с зарядом, без картинки;
  - **HUAWEI style** — большая карточка как в мобильном HUAWEI Audio: рендер
    устройства и индикаторы заряда под левым наушником, правым и кейсом;
  - **Dynamic Island** — чёрная «пилюля» у верхнего края экрана;
- позиция попапа: снизу или сверху экрана;
- автоматическое определение расцветки по TLV device-info `0x19` (submodel id),
  например FreeBuds Pro 5: `01` белый, `07` фиолетовый, `0e` тёмный,
  `14` специальный, `17` розово-золотой;
- анимации 30 fps, карточка висит ровно один полный цикл; старый попап низкого
  заряда подавляется на 20 секунд после попапа подключения.

**Дополнительно для FreeBuds Pro 5**

- жесты сжатия (pinch): одно / два / три сжатия, варианты во время звонка,
  удержание с отдельными действиями для левого и правого наушника;
- действия тройного тапа;
- действия «AI-клавиши» по долгому нажатию: циклическое переключение шума,
  голосовой помощник, быстрое аудио;
- исправленные пресеты эквалайзера (Bass / Balanced / Voice / Classical).

**Отображение заряда**

- фиксированные слоты под левым наушником, правым наушником и кейсом;
- показываются только реально полученные уровни, ничего не выдумывается;
- один индикатор по центру для устройств без TWS (Studio, FreeLace).

**Исправления Windows / драйверов**

- нормализация Bluetooth-адресов, поиск Bluetooth Command Line Tools в профиле
  пользователя, убран дублирующийся обработчик `StateInEar`, исправлено
  сопоставление модели и ассета.

### Файлы релиза

| Файл | Описание |
| --- | --- |
| `openfreebuds_0.18.1_x86_64_windows.exe` | установщик Windows x86_64 (нужны права администратора) |
| `openfreebuds_0.18.1_x86_64_windows_portable.exe` | портативная версия Windows x86_64 |
| `openfreebuds-0.18.1-py3-none-any.whl` | Python wheel — **без анимаций попапа** |
| `openfreebuds-0.18.1.tar.gz` | архив исходников — **без анимаций попапа** |
| `SHA256SUMS.txt` | SHA-256 для всех файлов выше |

Windows-сборки содержат анимации попапа. В исходниках репозитория медиа HUAWEI
нет, а wheel/sdist собраны без них — приложение работает, но карточка не
показывает рендер устройства; анимации можно сгенерировать скриптом
`scripts/fetch_popup_clips.py`.

### Уведомления

- **Неофициальная бесплатная фанатская сборка.** Не связана с HUAWEI или HONOR,
  не одобрена и не поддерживается ими. Все торговые марки принадлежат владельцам;
- рендеры и анимации устройств — **собственность HUAWEI**, взяты с публичного CDN
  HUAWEI, используются только для иллюстрации и **не покрываются GPL-3.0**.
  По требованию правообладателя будут убраны из будущих сборок;
- само приложение распространяется под **GPL-3.0**. Исходники:
  <https://github.com/MrRedFoxxx/OpenFreebuds>;
- оригинальный проект: <https://github.com/melianmiko/OpenFreebuds>.
  Если нравится приложение — поддержи оригинального автора.

### Проверено

- Windows 11 x86_64;
- HUAWEI FreeBuds Pro 5 (HarmonyOS 7.0.0.350), тёмная расцветка;
- заряд, шумоподавление, эквалайзер, жесты, попап подключения.

### Поддержка

Баги: <https://github.com/MrRedFoxxx/OpenFreebuds/issues>
Только по этому форку — баги, которые есть и в апстриме, лучше писать туда:
<https://github.com/melianmiko/OpenFreebuds/issues>.

---

## English

### What this is

An **unofficial, non-commercial fork** of
[OpenFreebuds](https://github.com/melianmiko/OpenFreebuds) by MelianMiko,
based on upstream **0.18.1**. All credit for the original application,
Bluetooth protocol implementation, drivers and UI belongs to the original
author. This build is not supported by upstream.

### What's new in this fork

**Connect popup with the real HUAWEI product animation**

- 39 animation clips for 10 models / all colourways (FreeBuds Pro 5 / 4 / 3 / 2 /
  Pro, FreeBuds 6i / 3, FreeBuds Studio, FreeLace Pro 2, FreeClip 2) and
  67 static renders for models without video in HUAWEI's resources;
- three appearances in Settings → Interface → *Connect popup card*:
  - **OpenFreebuds style** — the original battery popup, no product image;
  - **HUAWEI style** — big card like the HUAWEI Audio mobile app, with battery
    gauges under the left earbud, right earbud and the case;
  - **Dynamic Island** — black notch attached to the top edge of the screen;
- popup position: bottom or top of the screen;
- automatic colourway detection via the device-info TLV `0x19` (submodel id),
  e.g. FreeBuds Pro 5: `01` white, `07` purple, `0e` dark, `14` special,
  `17` rose-gold;
- animations play at 30 fps and the card stays on screen for exactly one full
  loop; the legacy low-battery popup is suppressed for 20 s afterwards.

**FreeBuds Pro 5 extras**

- pinch (light press) gestures: once / twice / three times, in-call variants,
  press-and-hold with separate left/right actions;
- triple tap actions;
- "AI key" long-press actions: noise control cycle, voice assistant, quick audio;
- corrected equalizer presets (Bass / Balanced / Voice / Classical).

**Battery display**

- fixed slots under the left earbud, right earbud and case;
- only levels actually reported by the device are drawn, no invented values;
- one centred gauge for non-TWS devices (Studio, FreeLace).

**Windows / driver fixes**

- Bluetooth address normalisation, Bluetooth Command Line Tools discovery in the
  user profile, duplicate `StateInEar` handler fix, correct model-name → asset
  matching.

### Assets in this release

| File | Description |
| --- | --- |
| `openfreebuds_0.18.1_x86_64_windows.exe` | Windows x86_64 installer (administrator required) |
| `openfreebuds_0.18.1_x86_64_windows_portable.exe` | Windows x86_64 portable |
| `openfreebuds-0.18.1-py3-none-any.whl` | Python wheel — **no popup animations inside** |
| `openfreebuds-0.18.1.tar.gz` | Source distribution — **no popup animations inside** |
| `SHA256SUMS.txt` | SHA-256 of every file above |

Windows binaries include the popup animation assets. The source repository
does **not**: HUAWEI's device renders are not distributed there, and the
wheel/sdist are built without them. From the wheel/sdist the app still works,
the popup just shows no product render; the animations can be regenerated with
`scripts/fetch_popup_clips.py`.

### Notices

- **Unofficial, non-commercial fan build.** Not affiliated with, endorsed by or
  supported by HUAWEI or HONOR. All trademarks belong to their owners;
- device renders and animation clips are **copyright HUAWEI**, obtained from
  HUAWEI's publicly accessible device resource CDN, used for illustrative
  purposes only and are **not covered by GPL-3.0**. They will be removed from
  future builds on request of the rights holder;
- the application itself is licensed under **GPL-3.0**. Source code:
  <https://github.com/MrRedFoxxx/OpenFreebuds>;
- original project and author: <https://github.com/melianmiko/OpenFreebuds>.
  If you like this app, support the original author.

### Tested

- Windows 11 x86_64;
- HUAWEI FreeBuds Pro 5 (HarmonyOS 7.0.0.350), dark colourway;
- battery display, noise control, equalizer, gestures, connect popup.

### Support

Issues: <https://github.com/MrRedFoxxx/OpenFreebuds/issues>
Fork-specific bugs only — bugs that also exist in upstream should go to
<https://github.com/melianmiko/OpenFreebuds/issues>.
