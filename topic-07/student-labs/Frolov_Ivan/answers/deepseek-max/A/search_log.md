# Журнал поиска — ответ A (deepseek-max)

Дата и время работы: 14.12.2026, 11:49–11:53 МСК (UTC+3).

## Поисковые запросы (web_search)

1. `LoRA Low-Rank Adaptation of Large Language Models arXiv 2106.09685`
2. `QLoRA Efficient Finetuning of Quantized LLMs arXiv 2305.14314`
3. `Parameter-Efficient Transfer Learning for NLP Houlsby 2019 arXiv`
4. `BitFit tunes only 0.08% of parameters BERT`
5. `BitFit ACL 2022 aclanthology`

## Открытые URL (web_fetch)

| URL | Статус | Что использовано |
|---|---|---|
| https://arxiv.org/abs/2106.09685 | 200 OK | Аннотация и метаданные LoRA (Hu et al., 2021): 10 000× меньше обучаемых параметров, 3× меньше памяти GPU, отсутствие дополнительной задержки инференса. |
| https://arxiv.org/abs/2305.14314 | 200 OK | Аннотация и метаданные QLoRA (Dettmers et al., 2023): 65B на одной GPU 48 ГБ, NF4, двойное квантование, paged-оптимизаторы, сохранение качества 16-битного дообучения. |
| https://arxiv.org/abs/1902.00751 | ошибка fetching | Страница не открылась; использованы PMLR и ar5iv (ниже). |
| https://proceedings.mlr.press/v97/houlsby19a.html | 200 OK | Страница издателя (ICML 2019): авторы, год, аннотация (адаптеры, 3,6% параметров на задачу, BERT на 26 задачах). |
| https://ar5iv.labs.arxiv.org/html/1902.00751 | 200 OK | Полный текст Houlsby et al. (2019), Table 1: средний балл GLUE 80,0 у адаптеров против 80,4 у полного дообучения BERT-Large (0,4 пункта). |
| https://arxiv.org/abs/2106.10199 | 200 OK | Аннотация и метаданные BitFit (Ben-Zaken et al.; ACL 2022): обучение только bias-параметров, конкурентоспособность с полным дообучением BERT. |
| https://arxiv.org/html/2106.10199v5 | ошибка fetching | Не открылась. |
| https://ar5iv.labs.arxiv.org/html/2106.10199 | 200 OK | Полный текст BitFit, Table 1–2: 0,08% параметров для BERT-Large, средний балл GLUE dev 84,2 против 84,1 у полного дообучения. |
| https://aclanthology.org/2022.acl-short.1/ | ошибка fetching (дважды) | Страница издателя не открылась; метаданные (DOI 10.18653/v1/2022.acl-short.1) получены из результатов поиска. |
| https://doi.org/10.18653/v1/2022.acl-short.1 | редирект на https://aclanthology.org (не выполняется автоматически) | Подтверждена валидность DOI для ссылки на BitFit. |

## Какие страницы реально использованы в ответе

- **LoRA (Hu et al., 2021)** — https://arxiv.org/abs/2106.09685 (аннотация).
- **QLoRA (Dettmers et al., 2023)** — https://arxiv.org/abs/2305.14314 (аннотация).
- **Адаптеры (Houlsby et al., 2019)** — https://proceedings.mlr.press/v97/houlsby19a.html (аннотация, год, издатель) и https://ar5iv.labs.arxiv.org/html/1902.00751 (Table 1: 80,0 против 80,4; 3,6% параметров; 26 задач).
- **BitFit (Ben Zaken et al., 2022)** — https://arxiv.org/abs/2106.10199 (аннотация, метаданные) и https://ar5iv.labs.arxiv.org/html/2106.10199 (Table 1–2: 0,08%, 84,2 против 84,1); ссылка в списке литературы — DOI https://doi.org/10.18653/v1/2022.acl-short.1.

## Примечание о расхождении

В аннотации PMLR (ICML-версия Houlsby et al., 2019) указано «within 0.8%», тогда как в arXiv v2 и в Table 1 полного текста — 0,4 пункта (80,0 против 80,4). В ответе использовано значение 0,4 пункта по таблице arXiv v2.
