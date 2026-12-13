# Лабораторная работа № 4. Построение UML-диаграмм с использованием LLM (PlantUML)

Исполнитель: **Долгих Данил Алексеевич**, гр. `5040102/60201` (целевая папка: `topic-04/student-labs/Dolgikh_Danil/`).

## 1. Цель работы
Сравнить качество построения комплекта из четырёх взаимосвязанных UML-диаграмм (`Use Case`, `Class`, `Sequence`, `State Machine`) в PlantUML по требованиям `R1–R8` («Прокат фотокамер») между базовым промптом (`P0`) и строгим проверочным промптом (`P1`) на выбранной LLM (**1 модель × 2 чата** для одиночного выполнения по правилам курса; скрипты автоматически поддержат и 2–3 модели).

## 2. Файлы и запуск (из корня `labs-1-7`)
- Ответы сохранять в `answers/<model>/<P0|P1>/response.txt` + `screenshot.png`. Скрипт `process_uml.py` сам нарежет блоки `@startuml...@enduml`, отрендерит PNG через PlantUML и соберёт 2×2 коллажи `collage.png`.
```powershell
& ".\.venv\Scripts\python.exe" ".\lab-04\tools\process_uml.py"
& ".\.venv\Scripts\python.exe" ".\lab-04\tools\build_report.py"
```
