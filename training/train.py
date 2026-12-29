"""Kuzushi supervised adapter training. Requires an NVIDIA CUDA GPU."""
import argparse, json
from pathlib import Path
import torch
from datasets import Dataset
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig, Trainer, TrainingArguments, set_seed

BASE = "Qwen/Qwen2.5-1.5B-Instruct"
ROOT = Path(__file__).resolve().parent
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="kuzushi-adapter")
    parser.add_argument("--epochs", type=float, default=2)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    if not torch.cuda.is_available():
        raise SystemExit("CUDA GPU required for this QLoRA training recipe.")
    set_seed(args.seed)
    dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
    tokenizer = AutoTokenizer.from_pretrained(BASE)
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token = tokenizer.eos_token
    rows = [json.loads(line) for line in (ROOT / "train.jsonl").read_text().splitlines() if line.strip()]
    items = []
    for row in rows:
        msg = row["messages"]
        full = tokenizer.apply_chat_template(msg, tokenize=True, add_generation_prompt=False)
        prefix = tokenizer.apply_chat_template(msg[:-1], tokenize=True, add_generation_prompt=True)
        if full[:len(prefix)] != prefix or len(full) <= len(prefix) or len(full) > 512:
            raise ValueError("Unexpected tokenization or sequence length: " + msg[-2]["content"])
        items.append({"input_ids": full, "attention_mask": [1]*len(full), "labels": [-100]*len(prefix)+full[len(prefix):]})
    data = Dataset.from_list(items)
    def collate(batch):
        def pad(key, value):
            return torch.nn.utils.rnn.pad_sequence([torch.tensor(row[key], dtype=torch.long) for row in batch], batch_first=True, padding_value=value)
        return {"input_ids": pad("input_ids",tokenizer.pad_token_id), "attention_mask": pad("attention_mask",0), "labels":pad("labels",-100)}
    quant = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=dtype)
    model = AutoModelForCausalLM.from_pretrained(BASE, quantization_config=quant, torch_dtype=dtype, device_map={"":0})
    model.config.use_cache = False
    model = prepare_model_for_kbit_training(model)
    model = get_peft_model(model, LoraConfig(r=8, lora_alpha=16, lora_dropout=0.05, target_modules="all-linear", bias="none", task_type="CAUSAL_LM"))
    model.print_trainable_parameters()
    options = TrainingArguments(output_dir=args.output, num_train_epochs=args.epochs, per_device_train_batch_size=1, gradient_accumulation_steps=4, learning_rate=1e-4, warmup_ratio=0.1, logging_steps=2, save_strategy="epoch", save_total_limit=1, fp16=dtype==torch.float16, bf16=dtype==torch.bfloat16, gradient_checkpointing=True, optim="paged_adamw_8bit", report_to="none", seed=args.seed)
    trainer = Trainer(model=model, args=options, train_dataset=data, data_collator=collate, processing_class=tokenizer)
    trainer.train()
    trainer.save_model(args.output)
    tokenizer.save_pretrained(args.output)
    print("Adapter saved:", args.output)
if __name__ == "__main__":
    main()
