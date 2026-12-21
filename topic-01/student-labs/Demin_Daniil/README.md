# Лабораторная работа № 1. Генерация аннотаций по тексту

**Демин Д. В.** · Санкт-Петербургский политехнический университет Петра Великого  
Автоматизация научных исследований · 2026

Цель работы — сравнить три языковые модели по тому, насколько точно они передают содержание одной статьи и насколько их формулировки близки к авторской аннотации.

## Материал

Rada Mihalcea, Paul Tarau. [TextRank: Bringing Order into Text](https://aclanthology.org/W04-3252/). EMNLP 2004, с. 404–411. В [оригинальном PDF](https://aclanthology.org/W04-3252.pdf) заголовок заканчивается словом *Texts*. Текст и аннотация распространяются по лицензии [CC BY-NC-SA 3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/).

В [очищенном тексте статьи](article.txt) сохранены разделы 1–6 и обе таблицы. Колонки объединены в порядке чтения, формулы переведены в линейную запись, пояснение к первой формуле сокращено. Рисунки, сноски, библиография и [авторская аннотация](reference.txt) исключены. Отдельного списка ключевых слов в статье нет. Раздел Keyword Extraction описывает эксперимент и входит в исходные данные.

## Методика

В Duck.ai выполнено по одному запуску каждой модели в отдельном новом чате. Лимит сервиса составил 16 000 символов. Из статьи выбраны [одинаковые фрагменты](excerpt.txt) введения, разделов 2, 3.1–3.2, 4.1–4.2 и заключения. Сохранены обе таблицы. Вложение из 13 650 символов состояло из [промпта](prompt.txt), пустой строки и этих фрагментов.

> Напиши научную аннотацию к приведённой ниже статье на английском языке. Изложи цель, методы, результаты и вывод в одном абзаце объёмом от 70 до 100 слов. Используй безличный стиль. Опирайся только на текст статьи. Сохрани названия методов и точные числовые значения. Перед ответом сверь каждое утверждение с текстом. Выведи только аннотацию.

В поле сообщения во всех трёх случаях введено «Выполни инструкцию в начале приложенного текста».

 Авторская аннотация служит только для оценки. У неё 54 слова. Авторы представляют графовый метод, называют обе задачи и дают общую оценку результатов без чисел. Поэтому даже точное изложение численных результатов может иметь мало общих слов с эталоном.

Для воспроизведения расчёта нужно сохранить каждый ответ отдельным файлом answers/название_модели.txt и выполнить `python3 rouge.py`. Достаточно стандартной библиотеки Python 3. Скрипт приводит английский текст к нижнему регистру и выделяет последовательности букв и цифр. При подсчёте объёма дефисные слова и десятичные дроби считаются одной единицей.

Для обеих метрик F1 = 2m / (n + k), где n и k — длины эталона и ответа в токенах. В ROUGE-1 величина m равна числу общих токенов с учётом повторов, в ROUGE-L — длине наибольшей общей подпоследовательности. В структуре по одному баллу получают цель, метод, результат и вывод. При выборе лучшего ответа приоритет имеет точность фактов.

## Результаты

| Показатель | GPT-6 Luna | Claude Haiku 5.5 | Mistral Small 4 |
|---|---:|---:|---:|
| ROUGE-1 F1 | 27,21% | **28,05%** | 19,39% |
| ROUGE-L F1 | 21,77% | **21,95%** | 16,33% |
| Выдуманные факты | 0 | 0 | 0 |
| Структура, баллов из 4 | 4 | 4 | 4 |
| Объём, слов | 83 | 97 | 128 |
| Соблюдение объёма 70–100 слов | Да | Да | Нет |

## Аннотации

### Авторская аннотация

In this paper, we introduce TextRank – a graph-based ranking model for text processing, and show how this model can be successfully used in natural language applications. In particular, we propose two innovative unsupervised methods for keyword and sentence extraction, and show that the results obtained compare favorably with previously published results on established benchmarks.

### GPT-6 Luna

TextRank, a graph-based ranking model, was evaluated for unsupervised keyword and sentence extraction. Keyword extraction used co-occurrence graphs and was tested on 500 Inspec abstracts against manually assigned uncontrolled keywords; the best configuration, an undirected graph with a co-occurrence window of 2, achieved 31.2% precision, 43.1% recall, and a 36.2% F-measure. Sentence extraction used weighted similarity graphs and was evaluated on 567 news articles with ROUGE; its stemmed score was 0.4904. The results indicate competitive performance without domain- or language-specific annotated training data.

### Claude Haiku 5.5

This paper introduces TextRank, a graph-based ranking model, and evaluates it for unsupervised keyword and sentence extraction. Keywords are ranked in a co-occurrence graph restricted to nouns and adjectives and tested on 500 Inspec abstracts, while sentences are ranked by content-overlap similarity and tested on 567 DUC 2002 news articles using ROUGE. TextRank achieves the highest precision (31.2) and F-measure (36.2) among the compared keyword systems, and a stemmed ROUGE-1 score of 0.4904, exceeding the baseline of 0.4779. Results indicate that the approach is competitive with state-of-the-art methods while requiring no deep linguistic knowledge or annotated corpora.

### Mistral Small 4

The TextRank model, introduced by Mihalcea and Tarau (EMNLP 2004), presents a graph-based ranking approach for unsupervised keyword and sentence extraction. The method constructs a graph where vertices represent lexical units (for keywords) or sentences, connected by co-occurrence or similarity relations, respectively. Using a modified PageRank algorithm (damping factor d = 0.85), vertices are ranked based on iterative voting until convergence (threshold = 0.0001). For keyword extraction, the best performance was achieved with nouns and adjectives only (co-occurrence window N = 2), yielding a precision of 31.2% and F-measure of 36.2%. For sentence extraction, TextRank ranked sentences by content overlap (normalized by length) and achieved ROUGE scores (N=1,1) of 0.4708 (basic), outperforming the DUC 2002 baseline. The results demonstrate TextRank’s competitiveness with state-of-the-art systems while requiring no training data.

## Проверка утверждений по статье

Все три ответа верно определяют обе задачи и принцип ранжирования без учителя. Подтверждения приведены ниже. Выдуманных фактов для выделения красным не обнаружено.

**GPT-6 Luna.** Описание неориентированного графа и окна из двух слов соответствует § 3.1 и первой строке таблицы 1. В § 3.2 подтверждены объём Inspec и использование свободно назначенных меток. Модель верно указала все три показателя лучшей конфигурации. Взвешенный граф предложений описан в § 4.1, размер выборки и результат 0,4904 со стеммингом — в § 4.2 и таблице 2. Вывод об отсутствии необходимости в предметной разметке соответствует § 6.

**Claude Haiku 5.5.** Фильтр существительных и прилагательных относится к лучшему варианту из § 3.2. Авторы также испытывали другие фильтры. Числа 31,2 и 36,2 верны, хотя без знака процента их труднее интерпретировать. Описание сходства предложений, названия и размеры обеих выборок подтверждены в § 3.2 и 4.1–4.2. Для сравнения 0,4904 и 0,4779 взят один столбец stemmed. Заключение о лингвистических знаниях и разметке согласуется с § 6 в контексте обучения метода.

**Mistral Small 4.** Авторы, конференция и год соответствуют карточке ACL. Типы вершин и рёбер описаны в § 3.1 и 4.1. Коэффициент 0,85 дан в § 2. Порог 0,0001 прямо указан для извлечения ключевых слов в § 3.1, его применение ко всем задачам отдельно не показано. Фильтр, окно, точность и F1 подтверждаются в § 3.2 и таблице 1. Нормировка по длине приведена в § 4.1. Сравнение 0,4708 с базовым методом верно для столбца basic. Отсутствие обучения относится к самому TextRank.

### Контрольные значения

| Что проверяется | Данные статьи | Где проверить |
|---|---|---|
| Обучение и ранжирование | TextRank использует принцип PageRank. Вес голоса зависит от значимости голосующей вершины. Размеченный обучающий корпус для ранжирования не требуется. | § 2, 5–6 |
| Извлечение ключевых слов | Вершины соответствуют словам. Рёбра отражают совместную встречаемость в окне. Соседние отобранные слова объединяются в словосочетания. | § 3.1 |
| Проверка на Inspec | Использованы 500 тестовых аннотаций. Для неориентированного графа с окном в два слова точность равна 31,2%, полнота — 43,1%, F1 — 36,2%. | § 3.2, табл. 1 |
| Сравнение с Hulth | Лучший F1 среди вариантов Hulth составил 33,9%. При этом полнота достигла 51,7%, поэтому преимущества TextRank по всем показателям нет. | Табл. 1 |
| Составление резюме | Предложения связаны по нормированному пересечению слов. Для 567 новостей DUC 2002 формировались резюме на 100 слов. | § 4.1–4.2 |
| Сравнение на DUC | В столбце basic у TextRank 0,4708 против 0,4599 у базового метода. S27 и S31 получили 0,4814 и 0,4715. Эти значения относятся к резюме новостей и не измеряют качество ответов LLM. | Табл. 2 |

## Сравнение с эталоном и вывод

Авторская аннотация ограничивается общей оценкой конкурентоспособности метода. GPT перечисляет все три показателя извлечения ключевых слов, что позволяет увидеть разницу между точностью и полнотой. Claude показывает преимущество над базовым методом на новостях, которое в варианте со стеммингом составляет 0,0125. Mistral уделяет больше места параметрам графа и превышает верхнюю границу на 28 слов. При сравнении его результата с остальными нужно учитывать, что значение 0,4708 получено без стемминга.

Для этой статьи я выбрал **Claude Haiku 5.5**. Ответ укладывается в заданный объём, передаёт обе задачи и даёт проверяемое сравнение с базовым методом. По ROUGE-1 он опережает GPT на 0,84 процентного пункта, по ROUGE-L — всего на 0,18. При таком небольшом разрыве и одном запуске на статью вывод о превосходстве модели на других текстах был бы преждевременным.
