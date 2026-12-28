#!/usr/bin/env python3
"""Reproducible Unsloth QLoRA Fine-Tuning & GGUF Export Recipe for Schoolopedia.

Why Fine-Tune vs RAG?
- Use RAG (GET https://schoolopedia.com/api/v1/query & /llms-full.txt) for daily changing
  news sentiment deltas, monthly re-rankings, and newly approved schools.
- Use Unsloth QLoRA fine-tuning for consistent structured JSON school-advising responses,
  campus disambiguation reasoning, curriculum taxonomy mastery, or private offline inference.

Environment Rule:
- ALWAYS run on a local NVIDIA CUDA GPU or Google Colab / RunPod with caches stored on
  FAST LOCAL SSD (e.g. HF_HOME=/tmp/hf_cache) — NEVER inside Google Drive synced folders.
- Training has NOT been executed locally on this CPU/Windows host; run on Colab/GPU and
  compare held-out eval accuracy (base vs fine-tuned) before deploying any adapter/GGUF.

Usage (on CUDA GPU / Colab):
  pip install "unsloth[colab-new]" datasets trl transformers accelerate
  python scripts/unsloth_schoolopedia_finetune.py --model unsloth/Qwen2.5-3B-Instruct-bnb-4bit --export-gguf
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path


def validate_jsonl(path: Path) -> int:
    count = 0
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        obj = json.loads(line)
        msgs = obj.get("messages")
        assert isinstance(msgs, list) and len(msgs) >= 3, f"Invalid messages at line {count + 1}"
        assert {m.get("role") for m in msgs}.issuperset({"user", "assistant"})
        count += 1
    return count


def main() -> int:
    parser = argparse.ArgumentParser(description="Fine-tune a Schoolopedia assistant with Unsloth QLoRA.")
    parser.add_argument("--train", type=Path, default=Path("dist/api/v1/training/schoolopedia-instruct.jsonl"))
    parser.add_argument("--eval", type=Path, default=Path("dist/api/v1/training/schoolopedia-eval.jsonl"))
    parser.add_argument("--model", default="unsloth/Qwen2.5-3B-Instruct-bnb-4bit")
    parser.add_argument("--out-dir", type=Path, default=Path("/tmp/schoolopedia-unsloth-out"))
    parser.add_argument("--epochs", type=int, default=2)
    parser.add_argument("--lr", type=float, default=2e-4)
    parser.add_argument("--export-gguf", action="store_true")
    parser.add_argument("--validate-only", action="store_true")
    args = parser.parse_args()

    train_n = validate_jsonl(args.train)
    eval_n = validate_jsonl(args.eval)
    print(f"Validated JSONL splits: train={train_n} rows | held-out eval={eval_n} rows")
    if args.validate_only:
        return 0

    os.environ.setdefault("HF_HOME", "/tmp/hf_cache")
    from datasets import load_dataset
    from trl import SFTConfig, SFTTrainer
    from unsloth import FastLanguageModel

    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=args.model,
        max_seq_length=2048,
        dtype=None,
        load_in_4bit=True,
    )
    model = FastLanguageModel.get_peft_model(
        model,
        r=16,
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
        lora_alpha=16,
        lora_dropout=0.0,
        bias="none",
        use_gradient_checkpointing="unsloth",
        random_state=42,
    )

    def format_row(example: dict) -> dict:
        text = tokenizer.apply_chat_template(
            example["messages"],
            tokenize=False,
            add_generation_prompt=False,
        )
        return {"text": text}

    ds = load_dataset(
        "json",
        data_files={"train": str(args.train), "validation": str(args.eval)},
    )
    train_ds = ds["train"].map(format_row)
    eval_ds = ds["validation"].map(format_row)

    trainer = SFTTrainer(
        model=model,
        tokenizer=tokenizer,
        train_dataset=train_ds,
        eval_dataset=eval_ds,
        args=SFTConfig(
            output_dir=str(args.out_dir),
            dataset_text_field="text",
            max_seq_length=2048,
            per_device_train_batch_size=2,
            gradient_accumulation_steps=4,
            num_train_epochs=args.epochs,
            learning_rate=args.lr,
            logging_steps=10,
            eval_strategy="epoch",
            save_strategy="epoch",
            bf16=True,
            report_to="none",
        ),
    )
    trainer.train()
    metrics = trainer.evaluate()
    print("Held-out evaluation metrics:", metrics)

    adapter_dir = args.out_dir / "lora_adapter"
    model.save_pretrained(str(adapter_dir))
    tokenizer.save_pretrained(str(adapter_dir))
    print(f"Saved LoRA adapter to {adapter_dir}")

    if args.export_gguf:
        gguf_dir = args.out_dir / "gguf"
        model.save_pretrained_gguf(str(gguf_dir), tokenizer, quantization_method="q4_k_m")
        print(f"Exported quantized GGUF (q4_k_m) to {gguf_dir}")
        print("Serve privately behind an authenticated API (e.g. Ollama + rate limits, never expose raw port publicly).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
