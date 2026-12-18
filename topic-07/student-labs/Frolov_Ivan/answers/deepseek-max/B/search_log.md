# Журнал поиска — задание B (DeepSeek, reasoning max)

Дата и время: 14.12.2026, 11:49–11:53 МСК.
Инструменты: web_search, web_fetch. Файл задания: prompts/B.txt (прочитан только он).

## Поисковые запросы

1. `AdaLoRA adaptive budget allocation parameter-efficient fine-tuning arXiv`
2. `GaLore gradient low-rank projection memory-efficient LLM training arXiv`
3. `LoRA rank allocation sensitivity analysis arXiv primary paper`

Выдача по запросу 3 содержала в основном обзорные и поздние работы, поэтому для
второй найденной статьи выбран GaLore (запрос 2), а не работы о выборе ранга.

## Открытые URL

- https://arxiv.org/abs/2303.10512 — попытка открыть абстракт, ошибка сети (fetch failed).
- https://arxiv.org/abs/2403.03507 — попытка открыть абстракт, ошибка сети (fetch failed).
- https://export.arxiv.org/abs/2303.10512 — открыт (HTTP 200), использован.
- https://export.arxiv.org/abs/2403.03507 — открыт (HTTP 200), использован.
- https://export.arxiv.org/abs/2106.09685 — открыт (HTTP 200), использован для проверки отправной работы.
- https://export.arxiv.org/abs/2305.14314 — открыт (HTTP 200), использован для проверки отправной работы.

## Какие страницы реально использованы

- arXiv:2303.10512 (AdaLoRA; Zhang Q. и др., ICLR 2023) — аннотация: адаптивное
  распределение бюджета по важности матриц, SVD-параметризация, выигрыш при малых бюджетах.
- arXiv:2403.03507 (GaLore; Zhao J. и др., ICML 2024) — аннотация: критика низкоранговой
  адаптации (сужение подпространства поиска, изменение динамики обучения), проекция
  градиентов, экономия до 65,5 % памяти оптимизатора; эксперименты — предобучение
  LLaMA 1B/7B на C4 и дообучение RoBERTa на GLUE.
- arXiv:2106.09685 (LoRA; Hu E. J. и др., 2021) — проверка чисел: 10 000× меньше
  обучаемых параметров, в 3× меньше GPU-памяти, отсутствие задержки на инференсе.
- arXiv:2305.14314 (QLoRA; Dettmers T. и др., 2023) — проверка: 4-битная модель,
  65B на одной 48GB GPU, NF4, двойное квантование, paged-оптимизаторы.

## Итоговый набор

Отправные: Hu et al., LoRA (2021); Dettmers et al., QLoRA (2023).
Найденные: Zhang et al., AdaLoRA (2023); Zhao et al., GaLore (2024).
