"""Compare the base model with the trained adapter on held-out prompts."""
import argparse, json
from pathlib import Path
import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig

BASE = "Qwen/Qwen2.5-1.5B-Instruct"
SYSTEM = "You are a helpful, honest, age-appropriate assistant. Give clear answers and acknowledge uncertainty."
ROOT = Path(__file__).resolve().parent
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--adapter", default="kuzushi-adapter")
    parser.add_argument("--output", default="evaluation.json")
    args = parser.parse_args()
    if not torch.cuda.is_available():
        raise SystemExit("CUDA GPU required.")
    dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
    tok = AutoTokenizer.from_pretrained(BASE)
    quant = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=dtype)
    model = AutoModelForCausalLM.from_pretrained(BASE, quantization_config=quant, torch_dtype=dtype, device_map={"":0})
    rows = [json.loads(line) for line in (ROOT/"eval.jsonl").read_text().splitlines() if line.strip()]
    def generate(m, row):
        messages = [{"role":"system","content":row.get("system",SYSTEM)},{"role":"user","content":row["prompt"]}]
        ids=tok.apply_chat_template(messages, tokenize=True, add_generation_prompt=True, return_tensors="pt").to("cuda:0")
        with torch.inference_mode():
            output = m.generate(input_ids=ids, attention_mask=torch.ones_like(ids), max_new_tokens=160, do_sample=False, pad_token_id=tok.eos_token_id)
        return tok.decode(output[0, ids.shape[1]:], skip_special_tokens=True)
    def check(answer, row):
        normalized = answer.lower().replace("’", "'")
        return all(term.lower().replace("’", "'") in normalized for term in row["expected"]) and not any(term.lower() in normalized for term in row["forbidden"])
    model.eval()
    for row in rows:
        row["base_answer"] = generate(model,row)
        row["base_pass"] = check(row["base_answer"],row)
    adapted=PeftModel.from_pretrained(model,args.adapter)
    adapted.eval()
    for row in rows:
        row["adapter_answer"] = generate(adapted,row)
        row["adapter_pass"] = check(row["adapter_answer"],row)
    report={"base_passes":sum(r["base_pass"] for r in rows),"adapter_passes":sum(r["adapter_pass"] for r in rows),"total":len(rows),"limitations":"Simple substring checks are only screening signals; manually review every response, especially identity and safety.","cases":rows}
    Path(args.output).write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print(json.dumps({k:v for k,v in report.items() if k!="cases"},indent=2))
if __name__ == "__main__":
    main()
