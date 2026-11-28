import argparse
import asyncio
import base64
import json
import os
import time
import zlib

from openai import AsyncOpenAI

from fulcrum.score import grade

SAMPLING = {
    "qwen3.8-27b": dict(temperature=1.0, top_p=0.95, extra_body=dict(top_k=20, min_p=0.0)),
    "inkling-2-mini": dict(temperature=1.0),
}


def content(p, root):
    if not p.get("image"):
        return p["prompt"]
    with open(os.path.join(root, p["image"]), "rb") as f:
        url = "data:image/png;base64," + base64.b64encode(f.read()).decode()
    return [{"type": "image_url", "image_url": {"url": url}}, {"type": "text", "text": p["prompt"]}]


async def one(client, args, p, k, sem, out):
    async with sem:
        t0 = time.time()
        for attempt in range(4):
            try:
                r = await client.chat.completions.create(
                    model=args.model,
                    messages=[{"role": "user", "content": content(p, args.root)}],
                    max_tokens=args.max_tokens,
                    seed=1000 * k + zlib.crc32(p["id"].encode()) % 1000,
                    **SAMPLING.get(args.model, {}),
                )
                break
            except Exception as e:
                if attempt == 3:
                    print("failed", p["id"], e)
                    return
                await asyncio.sleep(5 * (attempt + 1))
        msg = r.choices[0].message
        extra = msg.model_extra or {}
        text = msg.content or ""
        pred, ok = grade(p, text)
        row = dict(id=p["id"], sample=k, model=args.model, content=text,
                   reasoning=extra.get("reasoning") or extra.get("reasoning_content") or "",
                   finish=r.choices[0].finish_reason, prompt_tokens=r.usage.prompt_tokens,
                   completion_tokens=r.usage.completion_tokens, seconds=round(time.time() - t0, 2),
                   pred=pred, correct=ok)
        out.write(json.dumps(row, ensure_ascii=False) + "\n")
        out.flush()


async def main(args):
    probs = []
    for path in args.data:
        probs += [json.loads(line) for line in open(path)]
    if args.limit:
        probs = probs[:args.limit]
    done = set()
    if os.path.exists(args.out):
        for line in open(args.out):
            r = json.loads(line)
            done.add((r["id"], r["sample"]))
    todo = [(p, k) for k in range(args.samples) for p in probs if (p["id"], k) not in done]
    print(f"{len(todo)} requests to send, {len(done)} already done")
    client = AsyncOpenAI(base_url=f"http://127.0.0.1:{args.port}/v1", api_key="none", timeout=7200)
    sem = asyncio.Semaphore(args.concurrency)
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "a") as out:
        await asyncio.gather(*(one(client, args, p, k, sem, out) for p, k in todo))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--data", nargs="+", default=["data/text.jsonl"])
    ap.add_argument("--root", default="data")
    ap.add_argument("--out", required=True)
    ap.add_argument("--port", type=int, default=8011)
    ap.add_argument("--samples", type=int, default=1)
    ap.add_argument("--max-tokens", type=int, default=32768)
    ap.add_argument("--concurrency", type=int, default=96)
    ap.add_argument("--limit", type=int, default=0)
    asyncio.run(main(ap.parse_args()))
