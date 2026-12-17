"""Context accounting for the pinned, text-only Flash 1017 deployment."""
from functools import lru_cache
import hashlib
import importlib.util
import json
import sys
from front_end.paths import OPS_RUNTIME_ROOT

CONTEXT = 262144
MARGIN = 4096
FORECAST = 24576
AUDIT = 16384
GRADE = 32768
REVISION = 'flash1017-context-v1'
ASSETS = OPS_RUNTIME_ROOT / 'flash1017-tokenizer'
HASHES = {'tokenizer.json':'c90dfa01249db1be4245780a052ede752e1361c612ac6d08e2bdada7d599476b',
          'flash1017_encoding.py':'13231c592e958fb39e2af6001dae69d90e7a36b265702b9b390236fb387599e2'}


@lru_cache(maxsize=1)
def _codec():
    # Use the official text encoding and vocabulary from the deployed revision.
    for name, expected in HASHES.items():
        if hashlib.sha256((ASSETS / name).read_bytes()).hexdigest() != expected:
            raise RuntimeError('flash1017_tokenizer_mismatch')
    sys.path.insert(0, str(ASSETS / 'python'))
    try:
        from tokenizers import Tokenizer
    finally:
        sys.path.remove(str(ASSETS / 'python'))
    spec = importlib.util.spec_from_file_location('flash1017_encoding', ASSETS / 'flash1017_encoding.py')
    encoder = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(encoder)
    tokenizer = Tokenizer.from_file(str(ASSETS / 'tokenizer.json'))
    tokenizer.no_truncation()
    tokenizer.no_padding()
    return tokenizer, encoder


def count(payload):
    tokenizer, encoder = _codec()
    messages = payload['messages']
    if payload.get('tools'):
        messages = [dict(role='system', content='', tools=payload['tools'])] + messages
    text = encoder.encode_messages(messages, thinking_mode='thinking')
    return len(tokenizer.encode(text, add_special_tokens=False).ids)


def _compact_tools(payload):
    from env.env_v9.agents.data_eval import _compact_result
    from env.env_v9.agents.memory_leakage import TABLE_EXPLANATION
    from front_end.indicator_archive import canonical
    messages = []
    seen = {}
    for msg in payload['messages']:
        if msg['role'] == 'tool' and len(msg.get('content') or '') > 2048:
            body = msg['content']
            if body in seen:
                msg = dict(msg, content=canonical(dict(identical_tool_result_ref=seen[body])))
            else:
                seen[body] = msg['tool_call_id']
                value = json.loads(body)
                if isinstance(value, dict) and value.get('rows'):
                    msg = dict(msg, content=canonical(_compact_result(value)))
        messages.append(msg)
    note = ('\nLossless tool transport: identical_tool_result_ref points to the complete response of '
            'the earlier tool call with the given ID. For grouped row tables, indices are the original '
            'zero-based row positions. ' + TABLE_EXPLANATION)
    messages[0] = dict(messages[0], content=messages[0]['content'] + note)
    return dict(payload, messages=messages)


def fit(payload, *, flexible=False):
    output = payload['max_tokens']
    limit = CONTEXT - MARGIN - output
    original = n = count(payload)
    if n > limit and payload.get('tools'):
        candidate = _compact_tools(payload)
        reduced = count(candidate)
        if reduced < n:
            payload, n = candidate, reduced
    if n > limit and flexible and CONTEXT - MARGIN - n >= 16384:
        # Keep the complete input when the requested expansion cannot fit.
        payload = dict(payload, max_tokens=CONTEXT - MARGIN - n)
        limit = n
    if n > limit:
        raise ValueError('flash1017_input_exceeds_budget_%d_of_%d' % (n, limit))
    return payload, dict(budget_revision=REVISION, context_window=CONTEXT, input_limit=limit,
                         input_tokens_estimated=n, original_input_tokens=original,
                         reserved_tokens=MARGIN, compacted=n < original)
