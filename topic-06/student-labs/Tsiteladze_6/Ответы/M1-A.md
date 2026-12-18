## Как уменьшают затраты на дообучение больших языковых моделей и чем объясняется экономия?

При дообучении GPT‑3 с 175 млрд параметров LoRA снизила расход видеопамяти с 1,2 ТБ до 350 ГБ. [Hu и соавт.](https://arxiv.org/html/2106.09685) Исходные веса замораживают, а их поправки представляют произведением двух небольших матриц. Состояния Adam хранят только для обучаемых параметров этих матриц.

QLoRA позволила дообучить LLaMA с 65 млрд параметров на одной видеокарте с 48 ГБ памяти. [Dettmers и соавт.](https://arxiv.org/html/2305.14314) Замороженные веса хранят в 4-битном формате, обучая адаптеры. При скачках потребления памяти страничный оптимизатор переносит данные в оперативную память.

При дообучении T5-base на GLUE метод LST сэкономил 69% видеопамяти относительно полного дообучения. [Sung и соавт.](https://proceedings.neurips.cc/paper_files/paper/2022/file/54801e196796134a2b0ae5e8adef502f-Paper-Conference.pdf) Небольшая боковая сеть получает промежуточные активации основной модели. Обратное распространение идёт только по боковой сети и её связям с основной.

При дообучении LLaMA‑7B на OpenAssistant GaLore дала тестовую перплексию 2,95 против 2,98 при полном дообучении. [Zhao и соавт.](https://arxiv.org/html/2403.03507#A4.SS3) Метод обновляет исходные веса, экономя память за счёт хранения состояний оптимизатора в пространстве меньшей размерности.

У LoRA и LST общий критерий — расход видеопамяти относительно полного дообучения. В первом исследовании оценивали GPT‑3 175B, во втором — T5-base на GLUE. Во втором эксперименте при сопоставимом числе обучаемых параметров LST сэкономил 69% памяти, а LoRA — 26%. [LoRA](https://arxiv.org/html/2106.09685), [LST](https://proceedings.neurips.cc/paper_files/paper/2022/file/54801e196796134a2b0ae5e8adef502f-Paper-Conference.pdf#page=8)

### Литература

1. Edward J. Hu, 2021. *LoRA: Low-Rank Adaptation of Large Language Models*. [arXiv:2106.09685](https://arxiv.org/abs/2106.09685).
2. Tim Dettmers, 2023. *QLoRA: Efficient Finetuning of Quantized LLMs*. [arXiv:2305.14314](https://arxiv.org/abs/2305.14314).
3. Yi-Lin Sung, 2022. *LST: Ladder Side-Tuning for Parameter and Memory Efficient Transfer Learning*. [arXiv:2206.06522](https://arxiv.org/abs/2206.06522).
4. Jiawei Zhao, 2024. *GaLore: Memory-Efficient LLM Training by Gradient Low-Rank Projection*. [arXiv:2403.03507](https://arxiv.org/abs/2403.03507).
