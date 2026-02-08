import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from .settings import MODEL_ID, MAX_NEW_TOKENS

DTYPE = torch.bfloat16 if (torch.cuda.is_available() and torch.cuda.is_bf16_supported()) else torch.float16

tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
model = AutoModelForCausalLM.from_pretrained(
    MODEL_ID,
    device_map="auto",
    torch_dtype=DTYPE,
)
model.eval()

def generate_reply_from_messages(messages: list[dict]) -> str:
    input_ids = tokenizer.apply_chat_template(
        messages, add_generation_prompt=True, return_tensors="pt"
    ).to(model.device)

    with torch.no_grad():
        out = model.generate(
            input_ids,
            max_new_tokens=MAX_NEW_TOKENS,
            do_sample=False,
        )

    gen_ids = out[0, input_ids.shape[-1]:]
    reply = tokenizer.decode(gen_ids, skip_special_tokens=True).strip()
    return reply or "（出力が空でした．もう一度入力してください．）"

def generate_reply(user_text: str) -> str:
    return generate_reply_from_messages([{"role": "user", "content": user_text}])

