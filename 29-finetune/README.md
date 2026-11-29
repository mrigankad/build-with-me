# Day 30 · Echo gets its own small model
**Framework:** Unsloth (LoRA fine-tuning) + TRL on a free Google Colab T4 GPU

Echo gets a model of its own, trained on 32 Echo-style answers, and exported as a GGUF file you can keep and run elsewhere.

**You'll learn:** what LoRA is and why it is cheap, chat templates, 4-bit loading, and exporting to GGUF with a quantization level.

**Status:** the notebook was written and its JSON, Python cells and dataset were validated with `check_files.py`. Training itself was not run in this repo, because it needs a Colab T4 GPU.

**Run it on Colab (free T4):**

1. Open [Google Colab](https://colab.research.google.com) and choose File > Upload notebook, then pick `29-finetune/echo_finetune.ipynb`.
2. Runtime > Change runtime type > **T4 GPU** > Save.
3. Run the cells top to bottom (Runtime > Run all). Cell 2 downloads the dataset from GitHub. If you changed the dataset, upload your own `echo_style.jsonl` to `/content/` instead.
4. The last cell downloads `echo_gguf/*q4_k_m.gguf` to your computer.

Training 60 steps on a T4 should take a few minutes. This was not timed, because no GPU was available here. The notebook uses `unsloth/Llama-3.2-1B-Instruct`, which is small enough for the free tier.

**Check the files on your own machine (no GPU needed):**

```bash
uv run 29-finetune/check_files.py
```

**Try this:** add five more examples to `dataset/echo_style.jsonl` in the same format, run `check_files.py`, then retrain and compare the answers from cell 7.
