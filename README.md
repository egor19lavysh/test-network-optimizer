# Оптимизация сетевых потоков

Небольшой проект с тремя моделями оптимизации сетевых потоков:

- **NFP** — минимизация стоимости потока в сети.
- **DNFP** — динамический многопериодный поток.
- **MCFP** — максимальный совместный поток для нескольких товаров/потоков.

## Установка

Выполните команды из корня проекта:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## FastAPI-приложение

Запуск:

```powershell
uvicorn src.instances.app:app --reload
```

После запуска API доступно по адресу `http://127.0.0.1:8000`, интерактивная документация — по адресу `http://127.0.0.1:8000/docs`.

## Консольное приложение

Запуск решения по умолчанию (NFP, 6 узлов, с визуализацией):

```powershell
python -m src.instances.cli solve
```

Примеры запуска остальных моделей:

```powershell
python -m src.instances.cli solve --problem-type dnfp --n-nodes 8 --no-visualize
python -m src.instances.cli solve --problem-type mcfp --n-nodes 8 --no-visualize
```

Доступные типы модели: `nfp`, `dnfp`, `mcfp`.
