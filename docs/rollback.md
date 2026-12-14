# Відкат v0.1.1 на v0.1.0

Репетицію виконано на Linux-ранері GitHub Actions 14 грудня 2026 року. Обидва образи завантажили з публічного GHCR без входу в реєстр перед початком вимірювання. [Прогін з логами](https://github.com/AlexKY44/engineering-culture-2026-template/actions/runs/49345565870).

## Що сталось

Контейнер `v0.1.1` запустили за інструкцією для `v0.1.0`, змінивши тег образу.

```bash
docker run --rm -p 8000:8000 ghcr.io/alexky44/engineering-culture-2026-template:v0.1.1
```

Контейнер завершився з кодом 3. Вивід запуску наведено нижче.

```text
Стартує Starter Service, оточення
INFO:     Started server process [1]
INFO:     Waiting for application startup.
ERROR:    Traceback (most recent call last):
  File "/usr/local/lib/python3.12/site-packages/starlette/routing.py", line 661, in lifespan
    async with self.lifespan_context(app) as maybe_state:
               ^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/contextlib.py", line 210, in __aenter__
    return await anext(self.gen)
           ^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/site-packages/fastapi/routing.py", line 265, in merged_lifespan
    async with nested_context(app) as maybe_nested_state:
               ^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/contextlib.py", line 210, in __aenter__
    return await anext(self.gen)
           ^^^^^^^^^^^^^^^^^^^^^
  File "/app/src/app/config.py", line 42, in lifespan
    raise RuntimeError(
RuntimeError: Змінна оточення APP_ENV не задана. Сервіс не стартує без неї: задайте APP_ENV в оточенні контейнера, наприклад APP_ENV=local.

ERROR:    Application startup failed. Exiting.
```

## Як зрозуміли

Через 2,457 с від початку запуску контейнер завершився. Рядок `RuntimeError: Змінна оточення APP_ENV не задана. Сервіс не стартує без неї: задайте APP_ENV в оточенні контейнера, наприклад APP_ENV=local.` вказав причину. Змінна `APP_ENV` стала обов’язковою, а попередня команда її не передавала.

## Що зробили

Запустили попередній образ і перевірили сервіс у другому терміналі.

```bash
docker run --rm -p 8000:8000 ghcr.io/alexky44/engineering-culture-2026-template:v0.1.0
```

```bash
curl -fsS http://127.0.0.1:8000/health
```

```json
{"status":"ok","version":"0.1.0"}
```

За київським часом запуск `v0.1.1` почався о 19:16:38, а `/health` на `v0.1.0` відповів о 19:16:41. Від початку запуску до успішної відповіді минуло 3,650 с, або **0,0608 хв**.

## Що далі

Після перевірки відкату зупинили контейнер `v0.1.0`, звільнили порт і запустили `v0.1.1` з явною конфігурацією.

```bash
docker run --rm -p 8000:8000 -e APP_ENV=production ghcr.io/alexky44/engineering-culture-2026-template:v0.1.1
```

`GET /health` повернув `{"status":"ok","version":"0.1.1"}`. У [README](../README.md#запуск-з-релізу) залишили перевірену команду з `v0.1.0`, яка запускається без додаткових змінних.

## Що зробили б інакше

Перед оновленням запускали б опублікований образ із тією самою командою та змінними, які використовує розгортання, і перевіряли б `/health`. Зміну вимог до `APP_ENV` винесли б окремим попередженням у примітки до релізу разом із командою запуску.
