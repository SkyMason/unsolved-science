"""Pinned public weights, CPU inference, no model-supplied executable code."""
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
def load_model(name, revision):
    torch.set_num_threads(3)
    torch.use_deterministic_algorithms(True)
    tok=AutoTokenizer.from_pretrained(name, revision=revision, trust_remote_code=False)
    model=AutoModelForCausalLM.from_pretrained(name,revision=revision,trust_remote_code=False,
        use_safetensors=True,torch_dtype=torch.float32,attn_implementation="eager")
    model.eval()
    return tok,model
def answer(pair, prompt, seed=None, limit=70):
    tok,model=pair
    msgs=[{"role":"system","content":"Follow the task and return only the requested answer."},{"role":"user","content":prompt}]
    templ=tok.apply_chat_template(msgs,tokenize=False,add_generation_prompt=True)
    data=tok(templ,return_tensors="pt")
    opts={"max_new_tokens":limit,"pad_token_id":tok.eos_token_id}
    if seed is not None:
        torch.manual_seed(seed)
        opts.update(do_sample=True,temperature=0.7,top_p=0.9,top_k=50)
    else:
        opts.update(do_sample=False)
    with torch.inference_mode():
        ids=model.generate(**data,**opts)
    return tok.decode(ids[0,data.input_ids.shape[1]:],skip_special_tokens=True)
