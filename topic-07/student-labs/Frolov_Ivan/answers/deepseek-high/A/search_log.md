# Журнал поиска — задание A, deepseek-high

Дата и время: 2026-12-14, 11:49–11:53 МСК.

## Поисковые запросы (web_search)

1. `LoRA Low-Rank Adaptation of Large Language Models arXiv 2106.09685`
2. `QLoRA Efficient Finetuning of Quantized LLMs arXiv 2305.14314`
3. `prefix-tuning optimizing continuous prompts arXiv`
4. `parameter-efficient fine-tuning survey primary papers`

## Открытые URL (web_fetch)

- https://arxiv.org/abs/2106.09685 — ошибка загрузки (fetch failed), не использовано.
- https://arxiv.org/abs/2305.14314 — ошибка загрузки (fetch failed), не использовано.
- https://ar5iv.labs.arxiv.org/html/2106.09685 — успешно; **использовано**: абстракт, описание метода LoRA, ограничение с пакетной обработкой разных задач (раздел 4.2), данные о задержке и адаптерах (раздел 3).
- https://export.arxiv.org/abs/2305.14314 — успешно; **использовано**: абстракт QLoRA (65B на одной GPU 48 ГБ, 16-битное качество, NF4, двойная квантизация, paged optimizers, CUDA-ядра).
- https://aclanthology.org/2021.acl-long.353/ — ошибка загрузки (fetch failed), не использовано.
- https://export.arxiv.org/abs/2305.11206 — успешно; **использовано**: абстракт LIMA (1000 примеров, без RLHF, 65B LLaMA, 43% против GPT-4, вывод о роли предобучения).
- https://ar5iv.labs.arxiv.org/html/2101.00190 — успешно; **использовано**: абстракт и разделы 1, 4, 6 prefix-tuning (0,1% параметров, сопоставимость на полных данных, небольшое отставание на суммаризации, выигрыш при малых данных, длина префикса).
- https://api.crossref.org/works/10.18653/v1/2021.acl-long.353 — успешно; **использовано**: проверка названия, авторов, года и DOI статьи prefix-tuning (ACL 2021, с. 4582–4597).

## Отбор работ

Итоговые четыре первичные работы: LoRA (Hu et al., 2021), QLoRA (Dettmers et al., 2023), Prefix-Tuning (Li, Liang, 2021), LIMA (Zhou et al., 2023). Обзоры и блоги из результатов поиска не использовались.
