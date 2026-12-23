"""Engine-neutral agent load probe. Both engines get byte-identical text built from public source files.

agentload.py <vllm|strata> <port> <corpus dir> <mode> [mode ...]
modes: natural | agent1 | agent4 | agent8 | cold
One JSON line per request. Client-side times in seconds; token counts come from the server's usage field.
"""
import concurrent.futures as cf
import json
import random
import sys
import threading
import time
from pathlib import Path

import httpx

ENGINE, PORT, CORPUS, MODES = sys.argv[1], int(sys.argv[2]), Path(sys.argv[3]), sys.argv[4:]
MODEL = {"vllm": "muse-vllm", "strata": "qwen3.8-flash-next-ud-iq4_xs"}[ENGINE]
http = httpx.Client(base_url=f"http://127.0.0.1:{PORT}", timeout=1500, trust_env=False,
                    limits=httpx.Limits(max_connections=64))
lock = threading.Lock()
FILES = sorted((p for p in CORPUS.rglob("*.py") if 6000 < p.stat().st_size < 60000), key=str)
assert len(FILES) > 400, len(FILES)
SESSION_CHARS = 370_000   # 92K tokens for Muse and 100K for Flash-Next
TURN_CHARS = 9_000        # about 2K tokens, one tool result


def pool(seed):
    files = FILES[:]
    random.Random(seed).shuffle(files)
    for p in files:
        yield f"\n### {p.relative_to(CORPUS).as_posix()}\n" + p.read_text(encoding="utf-8", errors="replace")


def take(source, chars):
    out = ""
    while len(out) < chars:
        out += next(source)
    return out[:chars]


def ask(messages, tag, max_tokens=1024, seed=1, effort="medium"):
    body = dict(model=MODEL, messages=messages, max_tokens=max_tokens, stream=True, temperature=1.0, top_p=0.5,
                seed=seed, stream_options={"include_usage": True})
    if ENGINE == "vllm":
        body["reasoning_effort"] = effort
    else:
        body["chat_template_kwargs"] = {"enable_thinking": True, "reasoning_effort": effort}
    start = time.monotonic()
    first = visible = None
    answer, reasoning, usage, finish, done = [], 0, {}, None, False
    with http.stream("POST", "/v1/chat/completions", json=body) as r:
        if r.status_code != 200:
            raise RuntimeError(f"HTTP {r.status_code} {r.read()[:300]!r}")
        for line in r.iter_lines():
            if not line.startswith("data:"):
                continue
            data = line[5:].strip()
            if data == "[DONE]":
                done = True
                break
            event = json.loads(data)
            if event.get("error"):
                raise RuntimeError(str(event["error"])[:300])
            usage = event.get("usage") or usage
            for choice in event.get("choices") or []:
                delta = choice.get("delta") or {}
                thought = delta.get("reasoning_content") or delta.get("reasoning") or ""
                text = delta.get("content") or ""
                now = time.monotonic() - start
                if (thought or text) and first is None:
                    first = now
                if text.strip() and visible is None:
                    visible = now
                reasoning += len(thought)
                answer.append(text)
                finish = choice.get("finish_reason") or finish
    total = time.monotonic() - start
    if not (done and usage and finish and first is not None):
        raise RuntimeError(f"incomplete stream done={done} finish={finish} usage={bool(usage)}")
    out = usage["completion_tokens"]
    row = dict(tag, engine=ENGINE, prompt=usage["prompt_tokens"],
               cached=(usage.get("prompt_tokens_details") or {}).get("cached_tokens"), output=out, finish=finish,
               first=round(first, 3), visible=visible and round(visible, 3), total=round(total, 3),
               decode_tps=round((out - 1) / max(total - first, 1e-6), 1), reasoning_chars=reasoning,
               answer_chars=len("".join(answer)), start=round(start, 3))
    with lock:
        print(json.dumps(row), flush=True)
    return "".join(answer), row


NATURAL = {
    "code": "Write a complete Python module that parses cron expressions and returns the next 5 run times. Include type hints and tests.",
    "english": "Explain to a new cafe manager how to plan weekly stock orders, with one worked example.",
    "thai": "อธิบายวิธีวางแผนสั่งซื้อวัตถุดิบรายสัปดาห์ของร้านกาแฟให้ผู้จัดการใหม่ พร้อมตัวอย่างหนึ่งตัวอย่าง",
}


def natural():
    for level in (1, 4, 8):
        for kind, text in NATURAL.items():
            for rep in range(3):
                with cf.ThreadPoolExecutor(level) as ex:
                    list(ex.map(lambda i: ask([dict(role="user", content=f"[{rep}-{i}] {text}")],
                                              dict(mode="natural", kind=kind, level=level, rep=rep, i=i),
                                              seed=100 * rep + i), range(level)))


def session(seed, tag, turns, barrier=None):
    source = pool(seed)
    messages = [dict(role="system", content="You are a coding agent. Answer in at most 120 words."),
                dict(role="user", content=take(source, SESSION_CHARS) + "\n\nName the three most important files above and say why.")]
    for turn in range(turns):
        if barrier:
            barrier.wait(1500)
        answer, _ = ask(messages, dict(tag, turn=turn), max_tokens=6144, seed=seed * 10 + turn)
        messages += [dict(role="assistant", content=answer or "(no answer)"),
                     dict(role="user", content="Tool result:\n" + take(source, TURN_CHARS) + "\n\nSummarize what this code does and name one risk.")]


def agent(level):
    for rep in range({1: 3, 4: 2, 8: 1}[level]):
        barrier = threading.Barrier(level)
        with cf.ThreadPoolExecutor(level) as ex:
            for f in [ex.submit(session, 1000 * level + 100 * rep + i, dict(mode="agent", level=level, rep=rep, i=i), 5, barrier)
                      for i in range(level)]:
                f.result()


def cold():
    for chars in (130_000, 520_000, 880_000):
        for rep in range(1):
            text = take(pool(90_000 + chars + rep), chars)
            ask([dict(role="user", content=text + "\n\nWhat is the name of the first file above? Answer with the path only.")],
                dict(mode="cold", chars=chars, rep=rep), max_tokens=1024)


for mode in MODES:
    begin = time.monotonic()
    {"natural": natural, "cold": cold}.get(mode, lambda: agent(int(mode[5:])))()
    print(json.dumps(dict(mode_done=mode, seconds=round(time.monotonic() - begin, 1))), flush=True)
