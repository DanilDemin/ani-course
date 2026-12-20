# Лабораторная работа № 8. Исследование неизвестных систем с помощью LLM

Скрипкин Олег. Индивидуальная работа, модель `gpt-6-sol` через AITUNNEL, уровень рассуждений `high`.

- [Отчёт PDF](report.pdf) и [DOCX](report.docx)
- [Запросы P0 и P1](prompts) и [исходные ответы первой пары](answers/gpt-6-sol)
- [Ответы полной повторной пары](repeat/gpt-6-sol), [журнал запусков](run_log.csv), [прогнозы](predictions.json) и [вывод оценщика](metrics.md)

Первый ответ P1 оборвался на лимите в 10 000 токенов. Повторно отправлены оба запроса с лимитом в 20 000 токенов. Эталон открыт после получения ответов. Расчёт из корня репозитория выполняется командой:

```text
python topic-08/methodical-materials/tools/evaluate.py topic-08/student-labs/Skripkin_Oleg/predictions.json
```
