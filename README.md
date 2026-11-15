### 📦 Poetry <a name="poetry"></a>

**Poetry** — это инструмент для управления зависимостями и виртуальными окружениями Python. В проекте Poetry является **обязательным** для разработки.

<details>
<summary> 🔽 <strong> Установка и настройка Poetry </strong></summary>

1. Установить `pipx`:
```bash
sudo apt install pipx
```

2. Установить Poetry:
```bash
pipx install poetry
```

3. Добавить местоположение Poetry в переменную `PATH`:
```bash
pipx ensurepath
```

4. Указать версию Python, используемую в виртуальном окружении Poetry:
```bash
poetry env use $(which python3.14)
```

#### Проверка установки

```bash
poetry --version
```

#### Настройка Poetry для проекта

Настройка создания виртуального окружения в папке проекта:
   ```bash
   poetry config virtualenvs.in-project true
   ```
</details>

<details>
<summary><strong>🔽 Работа с Poetry</strong></summary>

#### Создание виртуального окружения и установка зависимостей проекта

```bash
poetry install --with dev
```

#### Запуск команд в виртуальном окружении

> ⚠️ **Примечание:** Поскольку poetry устанавливает пакеты в виртуальное окружение проекта, а не в систему, то для их запуска необходимо использовать один из вариантов:
1. Указывать префикс перед каждой командой:

```bash
poetry run <команда>
```

Примеры:
```bash
poetry run python src/main.py
poetry run pytest
poetry run ruff format
```

2. Активировать виртуальное окружение:

```bash
source .venv/bin/activate
```

Примеры:
```bash
python src/main.py
pytest
ruff format
```

#### Управление зависимостями

 - Добавление основной зависимости:
```bash
poetry add <имя_пакета>=<версия_пакета>
```
 - Удаление зависимости:
```bash
poetry remove <имя_пакета>
```

 - Добавление зависимости в группу зависимостей для разработки:
```bash
poetry add <имя_пакета> --dev
```

 - Обновление зависимостей:
```bash
poetry update
```
</details>


poetry run uvicorn app.main:app
