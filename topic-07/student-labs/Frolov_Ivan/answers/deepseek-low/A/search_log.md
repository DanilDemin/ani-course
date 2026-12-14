# Журнал поиска — задание A (deepseek-low)

Дата и время: 2026-12-14, 11:49–11:52 МСК.

## Поисковые запросы
1. `LoRA: Low-Rank Adaptation of Large Language Models arXiv`
2. `QLoRA efficient finetuning quantized LLMs arXiv`
3. `prefix-tuning optimization method for generation arXiv`
4. `parameter-efficient fine-tuning methods survey primary paper`
5. `Houlsby adapter modules parameter efficient transfer learning arXiv`

## Открытые URL и статус
- https://arxiv.org/abs/2106.09685 — открыта (HTTP 200), использована: название, авторы, 2021, аннотация (10 000× меньше параметров, 3× память GPU, GPT-3 175B, отсутствие задержки вывода).
- https://arxiv.org/abs/2305.14314 — открыта (HTTP 200), использована: название, авторы, 2023, аннотация (65B на одном 48-ГБ GPU, NF4, двойное квантование, paged optimizers, качество 16-bit).
- https://arxiv.org/abs/2101.00190 — первая попытка не удалась (fetch failed); открыта через https://ar5iv.labs.arxiv.org/html/2101.00190, использована: 0,1 % параметров, сопоставимое качество, выигрыш при малых данных, небольшое падение на суммаризации, ссылка в ответе — канонический arXiv abs.
- https://arxiv.org/abs/1902.00751 — первая попытка не удалась; открыта через https://ar5iv.labs.arxiv.org/html/1902.00751, использована: 3,6 % параметров, отставание 0,4 пункта на GLUE, 26 задач, BERT-base.
- https://arxiv.org/abs/2101.00190v2, https://arxiv.org/abs/1902.00751v2 — повторные попытки, fetch failed; не использованы.
- Результаты поисковой выдачи (dblp, IEEE, ACM, Springer) — только для навигации, в ответ не включались.

## Отбор
Четыре первичные работы: адаптеры (Houlsby, 2019), prefix-tuning (Li & Liang, 2021), LoRA (Hu, 2021), QLoRA (Dettmers, 2023). Обзоры и блоги из выдачи отклонены по правилу «только первичные статьи».
