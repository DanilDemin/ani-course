# Лабораторная работа № 5. Генерация и анализ качества кода на Python

Исполнитель: **Долгих Данил Алексеевич**, гр. `5040102/60201` (целевая папка: `topic-05/student-labs/Dolgikh_Danil/`).

## 1. Цель работы
Оценить влияние промптов `P0`, `P1` и `P2` на функциональную корректность (`TPR` по 31 каноническому тесту `Exercism Python Bowling`), цикломатическую сложность (`Radon CC`), качество стиля (`Pylint`) и устойчивость к граничным типам на выбранной LLM (**1 модель × 3 промпта `P0`, `P1`, `P2`**, как в эталоне `Frolov_Ivan`; при желании можно прогнать 2–3 модели).

## 2. Файлы и запуск (из корня `labs-1-7`)
- Ответы сохранять в `answers/<model>/<P0|P1|P2>/response.txt` + `screenshot.png`.
```powershell
& ".\.venv\Scripts\python.exe" ".\lab-05\tools\extract_code.py"
& ".\.venv\Scripts\python.exe" ".\lab-05\tools\analyze.py"
& ".\.venv\Scripts\python.exe" ".\lab-05\tools\supplementary.py"
& ".\.venv\Scripts\python.exe" ".\lab-05\tools\build_report.py"
```
