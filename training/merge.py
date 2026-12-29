"""Merge the LoRA adapter into the original weights for later MLC conversion."""
import argparse
import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer
BASE = "Qwen/Qwen2.5-1.5B-Instruct"
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--adapter",default="kuzushi-adapter")
    p.add_argument("--output",default="kuzushi-merged")
    a=p.parse_args()
    base=AutoModelForCausalLM.from_pretrained(BASE,torch_dtype=torch.float16,device_map={"":"cpu"},low_cpu_mem_usage=True)
    model=PeftModel.from_pretrained(base,a.adapter).merge_and_unload()
    model.save_pretrained(a.output,safe_serialization=True)
    AutoTokenizer.from_pretrained(BASE).save_pretrained(a.output)
if __name__ == "__main__":
    main()
