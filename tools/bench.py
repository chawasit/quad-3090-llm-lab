#!/usr/bin/env python3
"""bench.py — universal streaming benchmark client for the 2026-12-21 NVIDIA Ampere
4x3090 fair comparison (llama.cpp / vLLM / Strata arms).

Stdlib only. One engine-agnostic client, re-run per arm.

Output: one JSON line per (shape, rep) attempt on stdout.
  success: {arm, shape, rep, ok:true, clients, wall_s,
            streams:[{prompt_tokens, completion_tokens, ttft_s, visible_s,
                       decode_s, offset_s}],
            e2e_tps, decode_sum_tps, cold_est_tps}
  failure: {arm, shape, rep, ok:false, error}
Invalid attempts stay visible; reps are never assumed to all pass.

Definitions (shared contract):
  ttft_s       = first reasoning-or-content delta - send
  visible_s    = first visible content delta - send (null if none)
  decode_s     = last token - first token (seconds)
  offset_s     = send time - burst start
  e2e_tps      = sum completion_tokens / wall_s
  decode_sum_tps = sum of per-stream decode rates
  cold_est_tps = sum prompt_tokens / (LAST stream's first token arrival
                 - burst start) (aggregate prefill estimate, NOT a sum of
                 per-stream rates)

Networking: connects to 127.0.0.1 only, binds source address 127.0.0.1,
uses http.client directly so no *_proxy environment variables are honored.
Only --auth reads BENCH_KEY. The self-test never sends credentials.

Local wire proof (loopback fake server, positive + negative cases):
  python bench.py --selftest
"""

import argparse
import http.client
import json
import os
import sys
import threading
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ENDPOINT = "/v1/chat/completions"
# ignore_eos support per engine (strata: unknown surface -> do not send it)
CAPS_IGNORE_EOS = {"llama": True, "vllm": True, "strata": False}
STRATA_ALIAS = "qwen3.8-flash-next-ud-iq4_xs"
SHORT_TARGET = 128        # decode-shape input target tokens
DECODE_OUT = 256          # decode-shape output (exact when pinned)
COLD_OUT = 32             # cold-shape output (exact when pinned)
MIX_QUESTION = "What is 6 times 7? Reply with only the number."
MIX_ANSWER = "42"
BASE = ("The following passage is neutral public filler text used only to "
        "measure token throughput. ")
# Pinned requests ask for very long output in the prompt text (fair across
# engines), so a natural early stop is a real failure, not a model choice.
CONTINUE = (" Continue writing about blue for as long as you can until you "
            "reach the maximum length. Do not stop early.")
STREAM_FIELDS = ("prompt_tokens", "completion_tokens", "ttft_s", "visible_s",
                 "decode_s", "offset_s")


def rnd(x):
    return round(x, 4)


class StreamError(Exception):
    pass


def make_prompt(target_tokens, nonce):
    """Neutral public text, identical across models; ' blue' repeats ~1 token."""
    head = ("[%s] " % uuid.uuid4().hex) if nonce else ""
    n = max(1, target_tokens - 24)
    return head + BASE + " blue" * n


def generation_options(engine, model):
    if engine == "strata":
        return {"chat_template_kwargs": {"enable_thinking": False}, "strata_checkpoint": False}
    if model == "nemochonk-nano":
        # Mistral's tokenizer rejects all chat template overrides.
        return {"reasoning_effort": "low"}
    return {"chat_template_kwargs": {"reasoning_effort": "low"}}


def build_body(engine, model, content, max_tokens, pin, priority=None):
    body = {
        "model": model,
        "messages": [{"role": "user", "content": content}],
        "stream": True,
        "stream_options": {"include_usage": True},
        "temperature": 0,
        "max_tokens": max_tokens,
    }
    body.update(generation_options(engine, model))
    if engine == "llama":
        body["cache_prompt"] = False
    if pin and CAPS_IGNORE_EOS[engine]:
        body["ignore_eos"] = True
    if priority is not None:
        body["priority"] = priority
    return body


def run_stream(port, engine, model, content, max_tokens, pin, timeout,
               burst_t0, delay, allowed, long_target=None, priority=None, key=None):
    """One streaming chat request. Returns stream dict (+_end/_text). Raises
    StreamError on any contract violation (non-terminal, truncation, missing
    tokens, model mismatch, declared length mismatch, prompt range)."""
    body = build_body(engine, model, content, max_tokens, pin, priority)
    data = json.dumps(body).encode("utf-8")
    headers = {"Content-Type": "application/json"}
    if key:
        headers["Authorization"] = "Bearer " + key
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=timeout,
                                      source_address=("127.0.0.1", 0))
    try:
        if delay:
            while True:
                left = burst_t0 + delay - time.monotonic()
                if left <= 0:
                    break
                time.sleep(left)
        t_send = time.monotonic()
        conn.request("POST", ENDPOINT, body=data, headers=headers)
        resp = conn.getresponse()
        if resp.status != 200:
            raise StreamError("http %d" % resp.status)
        first_t = last_t = vis_t = None
        usage = None
        got_finish = got_done = got_model = False
        finish = None
        text = []
        for raw in resp:
            line = raw.decode("utf-8", "replace").strip()
            if not line.startswith("data:"):
                continue
            payload = line[5:].strip()
            if payload == "[DONE]":
                got_done = True
                break
            try:
                chunk = json.loads(payload)
            except ValueError:
                raise StreamError("malformed chunk json")
            m = chunk.get("model")
            got_model |= bool(m)
            if m is not None and m not in allowed:
                raise StreamError("model mismatch")
            if chunk.get("error"):
                raise StreamError("stream error")
            if chunk.get("usage"):
                usage = chunk["usage"]
            for ch in chunk.get("choices") or []:
                delta = ch.get("delta") or {}
                piece = delta.get("content")
                rc = delta.get("reasoning_content") or delta.get("reasoning")
                if piece or rc:
                    now = time.monotonic()
                    if first_t is None:
                        first_t = now
                    last_t = now
                    if piece:
                        text.append(piece)
                        if vis_t is None and piece.strip():
                            vis_t = now
                if ch.get("finish_reason"):
                    got_finish = True
                    finish = ch["finish_reason"]
        if not got_model:
            raise StreamError("missing model identity")
        if not got_done:
            raise StreamError("non-terminal stream (no [DONE])")
        if not got_finish:
            raise StreamError("non-terminal stream (no finish_reason)")
        if finish not in ("length", "stop"):
            raise StreamError("unexpected finish reason")
        if usage is None:
            raise StreamError("missing usage")
        pt = usage.get("prompt_tokens")
        ct = usage.get("completion_tokens")
        if not all(type(n) is int and n > 0 for n in (pt, ct)):
            raise StreamError("missing token counts in usage")
        cached = (usage.get("prompt_tokens_details") or {}).get("cached_tokens", 0)
        if long_target and cached > 0.05 * pt:
            raise StreamError("cold prompt reused %s tokens" % cached)
        if long_target is not None and not (
                0.8 * long_target <= pt <= 1.25 * long_target):
            raise StreamError(
                "prompt_tokens %d outside [80%%,125%%] of %d" % (pt, long_target))
        pinned = pin
        if finish == "length" and not pinned:
            raise StreamError("truncated (finish_reason=length)")
        if pinned and ct != max_tokens:
            raise StreamError(
                "declared length mismatch: completion_tokens %d != requested %d"
                % (ct, max_tokens))
        if first_t is None:
            raise StreamError("no tokens received")
        if pin and rnd(last_t - first_t) <= 0:
            raise StreamError("no measurable decode interval")
        return {
            "prompt_tokens": pt,
            "completion_tokens": ct,
            "ttft_s": rnd(first_t - t_send),
            "visible_s": rnd(vis_t - t_send) if vis_t is not None else None,
            "decode_s": rnd(last_t - first_t),
            "offset_s": rnd(t_send - burst_t0),
            "_end": rnd(time.monotonic() - burst_t0),
            "_text": "".join(text),
        }
    except StreamError:
        raise
    except Exception as exc:
        raise StreamError(type(exc).__name__) from None
    finally:
        conn.close()


def shape_kinds(shape):
    if shape in ("decode1", "decode4", "decode8", "cold1", "cold8"):
        return [(shape[:-1], 0.0)] * int(shape[-1])
    if shape == "mix":
        return [("long", 0.0)] * 6 + [("ask", 1.0)]
    raise StreamError("unknown shape %s" % shape)


def stream_spec(kind, depth, engine):
    """Returns (content_target, nonce, out, pin, long_target)."""
    if kind == "decode":
        return (SHORT_TARGET, False, DECODE_OUT, True, None)
    if kind in ("cold", "long"):
        return (depth, True, COLD_OUT, True, depth)
    if kind == "ask":
        return (None, False, DECODE_OUT, False, None)
    raise StreamError("bad kind %s" % kind)


def run_burst(engine, arm, model, ports, shape, rep, depth, timeout,
              priority=False, key=None):
    rec = {"arm": arm, "shape": shape, "rep": rep, "engine": engine,
           "model": model, "depth": depth, "priority": priority}
    try:
        kinds = shape_kinds(shape)
    except Exception as exc:
        rec.update(ok=False, error=str(exc))
        return rec
    allowed = {model}
    if engine == "strata":
        allowed.add(STRATA_ALIAS)
    n_sync = sum(1 for _, d in kinds if d == 0.0)
    bar = threading.Barrier(n_sync)
    start = threading.Event()
    lock = threading.Lock()
    burst = [0.0]
    results = [None] * len(kinds)
    errors = [None] * len(kinds)

    def sync_wait():
        bar.wait(timeout=timeout)
        with lock:
            if burst[0] == 0.0:
                burst[0] = time.monotonic()
                start.set()
        start.wait()

    def work(i, kind, delay):
        try:
            if delay == 0.0:
                sync_wait()
            else:
                start.wait(timeout=timeout)
            target, nonce, out, pin, long_target = stream_spec(kind, depth, engine)
            content = (MIX_QUESTION if kind == "ask"
                       else make_prompt(target, nonce))
            if pin:
                content += CONTINUE
            results[i] = run_stream(
                ports[i % len(ports)], engine, model, content, out, pin,
                timeout, burst[0], delay, allowed, long_target, key=key,
                priority=(-1 if (priority and engine == "vllm"
                                 and kind == "ask") else None))
        except Exception as exc:
            errors[i] = str(exc) if isinstance(exc, StreamError) else type(exc).__name__

    threads = [threading.Thread(target=work, args=(i, k, d), daemon=True)
               for i, (k, d) in enumerate(kinds)]
    for t in threads:
        t.start()
    deadline = time.monotonic() + timeout + 30
    for t in threads:
        t.join(timeout=max(0, deadline - time.monotonic()))
    for i in range(len(kinds)):
        if results[i] is None and errors[i] is None:
            errors[i] = "stream %d unfinished" % i
    errs = [e for e in errors if e]
    if errs:
        rec.update(ok=False, error="; ".join(errs)[:400])
        return rec
    wall_s = max(s["_end"] for s in results)
    if shape == "mix":
        long_end = max(results[i]["_end"] for i in range(6))
        ask = results[6]
        if ask["offset_s"] >= long_end:
            rec.update(ok=False,
                       error="no overlap: question sent after all long streams ended")
            return rec
        ans = ask["_text"].strip()
        if ans.endswith("."):
            ans = ans[:-1].strip()
        if ans != MIX_ANSWER:
            rec.update(ok=False, error="mix answer incorrect")
            return rec
    streams = [{k: s[k] for k in STREAM_FIELDS} for s in results]
    total_c = sum(s["completion_tokens"] for s in results)
    total_p = sum(s["prompt_tokens"] for s in results)
    first_arrival = max(s["offset_s"] + s["ttft_s"] for s in results)
    rec.update(
        ok=True,
        clients=len(kinds),
        wall_s=rnd(wall_s),
        streams=streams,
        e2e_tps=rnd(total_c / wall_s) if wall_s > 0 else None,
        decode_sum_tps=rnd(sum(
            (s["completion_tokens"] - 1) / s["decode_s"]
            for s in results if s["decode_s"] > 0)),
        cold_est_tps=rnd(total_p / first_arrival) if first_arrival > 0 else None,
    )
    return rec


# --------------------------------------------------------------------------
# Loopback selftest: controlled fake OpenAI-compatible SSE server proving the
# client accepts valid streams and rejects each contract violation.
# --------------------------------------------------------------------------

def _sse_chunk(model, delta=None, finish=None, usage=None):
    c = {"model": model,
         "choices": [{"index": 0, "delta": delta or {},
                      "finish_reason": finish}]}
    if usage is not None:
        c["usage"] = usage
    return ("data: " + json.dumps(c) + "\n\n").encode("utf-8")


DONE = b"data: [DONE]\n\n"


class FakeHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        req = json.loads(self.rfile.read(n))
        self.server.last_req = req
        self.server.auth_sent = "Authorization" in self.headers
        sc = self.server.scenario
        if sc == "http500":
            self.send_response(500)
            self.end_headers()
            self.wfile.write(b"private error body")
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        model = req["model"] if sc != "model_bad" else "some-other-model"
        is_ask = req["messages"][0]["content"] == MIX_QUESTION
        pt = 100 if sc == "prompt_low" else (
            8192 if sc in ("mix_slow", "mix_wrong", "faststop") and not is_ask
            else 128)
        if sc == "ct_mismatch":
            ct = 999
        elif sc == "natural":
            ct = 100
        else:
            ct = req.get("max_tokens", 256)
        fin = "length" if sc in ("trunc", "ok", "ct_mismatch", "prompt_low") \
            else "stop"
        try:
            if sc in ("mix_slow", "mix_wrong") and not is_ask:
                for i in range(5):
                    self.wfile.write(_sse_chunk(model, {"content": " x"}))
                    time.sleep(0.35)
                self.wfile.write(_sse_chunk(model, usage={
                    "prompt_tokens": 8192, "completion_tokens": 32}))
                self.wfile.write(_sse_chunk(model, finish="stop"))
                self.wfile.write(DONE)
                return
            if sc in ("mix_slow", "mix_wrong") and is_ask:
                ans = "142" if sc == "mix_wrong" else " 42"
                self.wfile.write(_sse_chunk(model, {"content": ans}))
                self.wfile.write(_sse_chunk(model, usage={
                    "prompt_tokens": 16, "completion_tokens": 6}))
                self.wfile.write(_sse_chunk(model, finish="stop"))
                self.wfile.write(DONE)
                return
            self.wfile.write(_sse_chunk(model, {"reasoning": " think"}))
            time.sleep(0.005)
            if sc != "no_content":
                self.wfile.write(_sse_chunk(model, {"content": " visible"}))
            if sc != "no_usage":
                self.wfile.write(_sse_chunk(model, usage={
                    "prompt_tokens": pt, "completion_tokens": ct}))
            if sc != "no_finish":
                self.wfile.write(_sse_chunk(model, finish=fin))
            if sc != "no_done":
                self.wfile.write(DONE)
        except Exception:
            pass

    def log_message(self, *args):
        pass


def selftest():
    srv = ThreadingHTTPServer(("127.0.0.1", 0), FakeHandler)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    checks = []

    def check(name, cond, detail=""):
        checks.append((name, bool(cond), detail))
        print("%s %s %s" % ("PASS" if cond else "FAIL", name, detail))

    def run(scenario, engine="vllm", shape="decode1", depth=8192,
            priority=False):
        srv.scenario = scenario
        return run_burst(engine, "selftest", "m", [port], shape, 1, depth, 10,
                         priority)

    nano = build_body("vllm", "nemochonk-nano", MIX_QUESTION, 256, True, -1)
    check("Mistral low effort without template overrides",
          nano.get("reasoning_effort") == "low" and "chat_template_kwargs" not in nano
          and nano["priority"] == -1 and nano["ignore_eos"])
    muse = build_body("vllm", "muse-vllm", MIX_QUESTION, 256, True)
    check("Muse still requests low effort in the template",
          muse.get("chat_template_kwargs") == {"reasoning_effort": "low"})

    r = run("ok")
    check("positive decode1", r.get("ok") is True, str(r.get("error", "")))
    check("no implicit bearer", not srv.auth_sent)
    s0 = r["streams"][0] if r.get("ok") else {}
    check("visible_s set", s0.get("visible_s") is not None)
    check("aggregates present", r.get("ok") and all(
        r.get(k) is not None
        for k in ("wall_s", "e2e_tps", "decode_sum_tps", "cold_est_tps")))
    body = srv.last_req
    check("vllm body", body.get("temperature") == 0
          and body.get("ignore_eos") is True
          and body.get("chat_template_kwargs") == {"reasoning_effort": "low"}
          and body.get("stream_options") == {"include_usage": True}
          and "cache_prompt" not in body)

    r = run("model_bad")
    check("reject model mismatch", not r["ok"] and "model mismatch" in r["error"])
    r = run("no_usage")
    check("reject missing usage", not r["ok"] and "usage" in r["error"])
    r = run("no_done")
    check("reject non-terminal (no DONE)",
          not r["ok"] and "non-terminal" in r["error"])
    r = run("no_finish")
    check("reject non-terminal (no finish)",
          not r["ok"] and "non-terminal" in r["error"])
    r = run("prompt_low", shape="cold1")
    check("reject prompt out of range",
          not r["ok"] and "prompt_tokens" in r["error"])
    r = run("ct_mismatch")
    check("reject declared length mismatch",
          not r["ok"] and "declared length mismatch" in r["error"])
    r = run("http500")
    check("http errors omit the server body", not r["ok"] and r["error"] == "http 500")

    # strata: no ignore_eos flag; prompt asks for very long output, cap is
    # still pinned, finish_reason=length accepted, natural early stop fails
    r = run("trunc", engine="strata")
    check("strata pinned length accepted", r.get("ok") is True,
          str(r.get("error", "")))
    body = srv.last_req
    check("strata body", body.get("ignore_eos") is None
          and body.get("strata_checkpoint") is False
          and body.get("chat_template_kwargs") == {"enable_thinking": False}
          and body.get("max_tokens") == DECODE_OUT
          and "Do not stop early" in body["messages"][0]["content"])
    r = run("natural", engine="strata")
    check("reject natural early stop",
          not r["ok"] and "declared length mismatch" in r["error"])

    # llama body flags
    run("ok", engine="llama")
    body = srv.last_req
    check("llama body", body.get("cache_prompt") is False
          and body.get("ignore_eos") is True
          and body.get("chat_template_kwargs") == {"reasoning_effort": "low"})

    # mix: 6 slow long streams + question at +1s overlapping, answer checked
    r = run("mix_slow", shape="mix")
    check("mix positive (overlap + answer)", r.get("ok") is True
          and r.get("clients") == 7, str(r.get("error", "")))
    if r.get("ok"):
        check("mix seventh recorded separately",
              r["streams"][6]["offset_s"] >= 1.0
              and r["streams"][6]["completion_tokens"] == 6)
    r = run("faststop", shape="mix")
    check("mix negative (no overlap)",
          not r["ok"] and "no overlap" in r["error"])
    r = run("mix_wrong", shape="mix")
    check("mix rejects wrong answer 142",
          not r["ok"] and "answer incorrect" in r["error"])

    # vllm mix seventh request carries priority=-1 only when --priority given
    r = run("mix_slow", shape="mix")
    check("mix default has no priority",
          r.get("ok") is True and "priority" not in srv.last_req)
    r = run("mix_slow", shape="mix", priority=True)
    check("mix priority -1 on seventh (vllm)",
          r.get("ok") is True and srv.last_req.get("priority") == -1)

    srv.shutdown()
    failed = [n for n, ok, _ in checks if not ok]
    print("SELFTEST %s (%d/%d)" % ("FAIL" if failed else "PASS",
                                   len(checks) - len(failed), len(checks)))
    return 1 if failed else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--engine", choices=["strata", "vllm", "llama"])
    ap.add_argument("--arm")
    ap.add_argument("--model")
    ap.add_argument("--ports", default="18032")
    ap.add_argument("--shapes",
                    default="decode1,decode4,decode8,cold1,cold8,mix")
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--timeout", type=float, default=480)
    ap.add_argument("--depth", type=int, default=8192)
    ap.add_argument("--priority", action="store_true",
                    help="vllm only: priority=-1 on the short 7th mix request")
    ap.add_argument("--auth", action="store_true", help="send BENCH_KEY to the selected loopback server")
    ap.add_argument("--selftest", action="store_true",
                    help="loopback wire proof only; makes no live calls")
    args = ap.parse_args()

    if args.selftest:
        sys.exit(selftest())
    if not (args.engine and args.arm and args.model):
        ap.error("--engine, --arm and --model are required (except --selftest)")
    key = os.environ.get("BENCH_KEY") if args.auth else None
    if args.auth and (not key or not key.isascii() or not key.isprintable() or " " in key):
        ap.error("--auth needs a nonempty printable BENCH_KEY without spaces")

    ports = [int(p) for p in args.ports.split(",") if p.strip()]
    shapes = [s.strip() for s in args.shapes.split(",") if s.strip()]
    if not ports or any(not 1 <= p <= 65535 for p in ports):
        ap.error("provide at least one valid TCP port")
    if not shapes or any(s not in ("decode1", "decode4", "decode8", "cold1", "cold8", "mix") for s in shapes):
        ap.error("supported shapes: decode1, decode4, decode8, cold1, cold8, mix")
    for shape in shapes:
        for rep in range(1, args.reps + 1):
            rec = run_burst(args.engine, args.arm, args.model, ports, shape,
                            rep, args.depth, args.timeout, args.priority, key=key)
            print(json.dumps(rec), flush=True)


if __name__ == "__main__":
    main()
