"""Recognize terminal account quota errors in native provider diagnostics."""
import json
import re

_QUOTA_CODE = re.compile(r'\b(?:insufficient_quota|insufficient_credits?|credit_balance_exhausted|'
                         r'quota_exhausted|billing_hard_limit_reached|spending_limit_reached|'
                         r'usage_limit_reached|usage_pool_exhausted|free[-_]usage[-_]exhausted|out_of_credits)\b', re.I)
_QUOTA_TEXT = re.compile(
    r"\b(?:insufficient (?:funds|credits?|balance)|usage balance exhausted|(?:out of|no remaining|no more) (?:usage )?credits?|"
    r"no credits? (?:remaining|left)|(?:used (?:up )?all|exhausted) (?:of )?(?:your |its |the )?(?:available )?credits?|"
    r"(?:billing|spending|spend|usage|weekly usage|monthly usage|subscription usage|plan usage) (?:cap|limit|quota)"
    r"(?: (?:is|has been|was))? (?:exceeded|reached|exhausted)|"
    r"(?:hit|exceeded|reached) (?:your |its |the )?(?:monthly |weekly |plan |subscription |free )?"
    r"(?:spending limit|usage limit|usage cap)|quota (?:is |has been )?exhausted)\b", re.I)


def quota_message(value):
    if isinstance(value, dict):
        return any(quota_message(value.get(k)) for k in ('code', 'type', 'message', 'error', 'detail'))
    if isinstance(value, list):
        return any(quota_message(item) for item in value)
    if not isinstance(value, str):
        return False
    if _QUOTA_CODE.search(value):
        return True
    if re.search(r'(?:per[ -](?:second|minute)|tokens?/min|requests?/min)', value, re.I):
        return False
    return bool(_QUOTA_TEXT.search(value))


def log_tail(path):
    try:
        with path.open('rb') as stream:
            stream.seek(max(0, stream.seek(0, 2) - 65536))
            return stream.read().decode('utf-8', errors='replace')
    except OSError:
        return ''


class CodexQuotaExhausted(ValueError):
    pass


def codex_quota_reason(folder, exit_code):
    if exit_code in (None, 0):
        return None
    details = []
    for line in reversed(log_tail(folder/'events.jsonl').splitlines()):
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if not isinstance(event, dict):
            continue
        kind = event.get('type')
        if kind == 'turn.completed':
            return None
        if kind in ('turn.started', 'thread.started'):
            break
        if kind in ('turn.failed', 'error'):
            details.append(event.get('error', event))
    # Some CLI builds print a terminal ERROR instead of a JSON failure envelope.
    # Ignore tool output, transcripts and incidental warnings on stderr.
    for line in reversed(log_tail(folder/'stderr.log').splitlines()):
        native = re.fullmatch(r"(?:ERROR:\s*(?:Codex error:\s*)?|(?=You[’']ve hit your usage limit))(.*)", line.strip(), re.I)
        if native:
            details.append(native[1])
            break
    for detail in details:
        if quota_message(detail):
            message = detail.get('message', '') if isinstance(detail, dict) else str(detail)
            reset = re.search(r'\btry again (?:at|after|on|in) ([0-9][\w :/+,-]{0,45})', str(message), re.I)
            reason = 'codex_quota_exhausted: Codex reported exhausted account quota'
            return reason + ('; ' + reset.group().rstrip() if reset else '')
    return None
