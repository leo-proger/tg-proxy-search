# Telegram Proxy Search

[![Python 3.13+](https://img.shields.io/badge/Python-3.13%2B-306998?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/downloads/)
[![Список прокси](https://img.shields.io/badge/%D0%A1%D0%BF%D0%B8%D1%81%D0%BE%D0%BA_%D0%BF%D1%80%D0%BE%D0%BA%D1%81%D0%B8-proxies.txt-237A57?style=for-the-badge&logo=github&logoColor=white)](https://github.com/leo-proger/tg-proxy-search/blob/main/proxies.txt)
[![Связаться в Telegram](https://img.shields.io/badge/%D0%A1%D0%B2%D1%8F%D0%B7%D0%B0%D1%82%D1%8C%D1%81%D1%8F-Telegram-176C9B?style=for-the-badge&logo=telegram&logoColor=white)](https://t.me/leo_proger)

[![Обновление списка прокси](https://github.com/leo-proger/tg-proxy-search/actions/workflows/update-proxies.yml/badge.svg)](https://github.com/leo-proger/tg-proxy-search/actions/workflows/update-proxies.yml)

Программа для нахождения реально рабочих прокси Telegram. Без входов в аккаунт, смс и регистрации.

Можно напрямую из Telegram ([@ProxyMTProto](https://t.me/ProxyMTProto)) искать свежие прокси, если есть доступ, или же
использовать обновляемый список [proxies.txt](https://github.com/leo-proger/tg-proxy-search/blob/main/proxies.txt).

## Установка и запуск

### Windows

1. [Скачайте Python 3.13 или новее](https://www.python.org/downloads/windows/) и установите его. Если в установщике есть галочка **Add Python to PATH**, поставьте её перед установкой.
2. [Скачайте ZIP-архив программы](https://github.com/leo-proger/tg-proxy-search/releases/latest/download/tg-proxy-search.zip). В папке «Загрузки» нажмите на архив правой кнопкой мыши и выберите **Извлечь всё**.
3. Откройте распакованную папку `tg-proxy-search`, в которой виден файл `main.py`. Нажмите **Ctrl+L**, введите `cmd` в адресную строку Проводника и нажмите **Enter**. Командная строка откроется сразу в папке программы.
4. Вставляйте команды по одной и нажимайте **Enter** после каждой. Дождитесь окончания установки, прежде чем запускать программу.

   ```bat
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install .
   .\.venv\Scripts\python.exe main.py
   ```

При следующем запуске снова откройте `cmd` из папки программы и выполните только `.\.venv\Scripts\python.exe main.py`.

### macOS и Linux

1. Установите [Python 3.13 или новее](https://www.python.org/downloads/). На Linux установите его через менеджер пакетов вашей системы. Если создание окружения потребует пакет `venv`, установите его для вашей версии Python.
2. [Скачайте ZIP-архив программы](https://github.com/leo-proger/tg-proxy-search/releases/latest/download/tg-proxy-search.zip) и распакуйте его. Найдите папку `tg-proxy-search`, в которой виден файл `main.py`.
3. Откройте терминал в этой папке.
   - **macOS.** Нажмите **⌘+Пробел**, найдите и откройте **Терминал**. Введите `cd` и пробел, перетащите папку из Finder в окно терминала и нажмите **Enter**.
   - **Linux.** Откройте папку в файловом менеджере и выберите **Открыть в терминале** в контекстном меню. Если такого пункта нет, откройте **Терминал** из меню приложений, введите `cd "/путь/к/tg-proxy-search"` с полным путём к вашей папке и нажмите **Enter**.
4. Вставляйте команды по одной и нажимайте **Enter** после каждой. Дождитесь окончания установки, прежде чем запускать программу.

   ```bash
   python3 -m venv .venv
   .venv/bin/python -m pip install .
   .venv/bin/python main.py
   ```

При следующем запуске снова откройте терминал в папке программы и выполните только `.venv/bin/python main.py`.

## Найти рабочий прокси и подключить его

1. В первом меню выберите `2` — «Использовать список прокси proxies.txt».
2. Во втором меню введите `1` и укажите, сколько рабочих прокси нужно найти.
3. Когда программа попросит, выключите VPN и нажмите Enter. Так прокси будут проверены с вашего обычного подключения.
4. Скопируйте строку со ссылкой `tg://…`, вставьте её в адресную строку браузера и подтвердите подключение в Telegram.

Чтобы вернуться в меню, нажмите Enter. Чтобы выйти, введите `q` и нажмите Enter.

## Обновить список прокси

Выберите `2` в первом меню, затем `2` — «Обновить список прокси». Программа скачает свежий список с GitHub. Если загрузка не удастся, она
сохранит прежний список. Дата обновления вашей копии указана в меню.

[Список прокси](https://github.com/leo-proger/tg-proxy-search/blob/main/proxies.txt) пополняется из
канала [@ProxyMTProto](https://t.me/ProxyMTProto) каждые два часа. При обычном поиске программа проверяет прокси из уже
скачанной копии.

## Дополнительные возможности

При выборе источника `1` программа попросит номер телефона и код из Telegram, если сохранённой сессии ещё нет или она недействительна. Если включена двухэтапная аутентификация, также понадобится пароль. Сессия сохраняется для следующих запусков. За один поиск программа просматривает до 1000 сообщений и собирает до 1000 уникальных прокси.

<details>
<summary>Изменить настройки или проверить отдельный прокси</summary>

Чтобы настроить время ожидания, число одновременных проверок или автоматическое открытие ссылок в Telegram, скопируйте [
`.env.example`](.env.example) в `.env` и измените нужные значения.

Для диагностики одного прокси выключите VPN и подставьте полную ссылку между кавычками.

```bat
.\.venv\Scripts\python.exe diagnose.py "tg://proxy?server=...&port=...&secret=..."
```

На macOS и Linux замените `.\.venv\Scripts\python.exe` на `.venv/bin/python`.

</details>
