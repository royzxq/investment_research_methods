"""Verify completed position exits using the adjacent AI repository's read-only ledger."""
from __future__ import annotations

from collections import Counter
from datetime import date, datetime, timedelta
from functools import cache
import json
from pathlib import Path
import re
import subprocess
import sys


def confirmed_exit(task_id, now, fills, formal, live, unsettled, previous):
    """Only a covered sell exhausting a known balance can retire a holding alert."""
    if not re.fullmatch(r'(SH-6[0-9]{5}|SZ-[03][0-9]{5}|HK-[0-9]{5})', task_id):
        return None
    exchange, code = task_id.split('-')
    market = 'HK' if exchange == 'HK' else 'CN'
    if (market, code) in unsettled:
        return None
    rows = [r for r in fills if (r['market'], r['code']) == (market, code)]
    if not rows:
        return None
    last = max(r['date'] for r in rows)
    sold_on = datetime.strptime(last, '%Y%m%d').date()
    if sold_on > now.date():
        return None
    # A later purchase or a mixed day cannot establish that this position ended.
    sold = Counter()
    statements = set()
    for row in rows:
        if row['date'] != last:
            continue
        digest = row.get('raw_sha256')
        if (row['action'] != 'sell' or row['quantity'] >= 0
                or not isinstance(digest, str) or not re.fullmatch('[0-9a-f]{64}', digest)):
            return None
        sold[row['account'], row['currency']] -= row['quantity']
        statements.add(digest)

    def quantity(p):
        return sum(h['quantity'] for h in p['holdings'] if h['code'] == code)

    # Current shares in any account, even provisional, veto the exit. Only
    # the formal book can prove it. Missing or incomplete accounts are unknown.
    def flat_accounts(book, *, official):
        checked = set()
        for p in book:
            if p['market'] != market:
                continue
            key = p['account'], p['currency']
            if not p.get('complete', True) or key in checked or quantity(p):
                return None
            checked.add(key)
            if key in sold:
                as_of = date.fromisoformat(p['as_of'])
                if not sold_on <= as_of <= now.date():
                    return None
                # A same-day intraday print cannot be ordered against a date-only fill.
                if official and (not p['source'].startswith('statement:') or
                                 (as_of == sold_on and not p.get('replay_eligible', True))):
                    return None
        return checked

    accounts = flat_accounts(formal, official=True)
    if not accounts or not sold.keys() <= accounts or flat_accounts(live, official=False) != accounts:
        return None

    # Reconcile every positive opening balance. A second account disappearing
    # without a covered sell is not evidence that the listing was liquidated.
    balances = {}
    previous_day = sold_on - timedelta(days=1)
    for p in previous(previous_day):
        if p['market'] != market:
            continue
        key = p['account'], p['currency']
        if key not in accounts or not p.get('complete', True):
            return None
        shares = quantity(p)
        if not shares:
            continue
        if (key in balances or not p.get('replay_eligible', True) or not p['source'].startswith('statement:')
                or date.fromisoformat(p['as_of']) != previous_day):
            return None
        balances[key] = shares
    if balances != sold:
        return None
    return dict(closed_on=sold_on.isoformat(), statement_sha256=sorted(statements))


def _read_book(directory, now, tasks):
    # Keep the producer's packages out of the scheduler process. Import code
    # only from the installed sibling, never from a user-supplied exchange.
    sibling = Path(__file__).resolve().parents[2]/'ai_investment'
    if not (sibling/'src/decision/execution_evidence.py').is_file():
        return {}
    sys.path.insert(0, str(sibling))
    from src.analysis.portfolio_positions import day, load_statements, portfolio_lock
    from src.analysis.provisional_holdings import load_state
    from src.analysis.statement_coverage import receipt_coverage_verified
    from src.data.services.feishu_holdings_sync import read_positions
    from src.decision.execution_evidence import covered_trade_quantity, read_trade_ledger

    with portfolio_lock(directory, exclusive=False):
        formal, _ = read_positions(directory, include_provisional=False, as_of=now.date(), receipt_evidence=True)
        statements = load_statements(directory)

        @cache
        def positions(as_of):
            book, _ = read_positions(directory, include_provisional=False, as_of=as_of, receipt_evidence=True)
            # The portfolio reader can also reconstruct backwards from a future
            # statement. Require an independent broker anchor before this sale.
            known = {(s['account'], s['market'], s['currency'], s['source'])
                     for s in statements if day(s['as_of']) <= as_of and s.get('replay_eligible', True)
                     and re.fullmatch('[0-9a-f]{64}', s.get('raw_sha256') or '')}
            # Keep every row so an unexplained balance vetoes the exit.
            for p in book:
                key = (p['account'], p['market'], p['currency'], p.get('source', '').split(' @ ')[0])
                if key not in known:
                    p['replay_eligible'] = False
            return book

        live, _ = read_positions(directory, as_of=now.date())
        unsettled = {(c['market'], c['code']) for c in load_state(directory)['changes']
                     if c['status'] == 'pending'}
        rows, covers = read_trade_ledger(directory)
        sources = {(c['account'], c['source']): c for c in covers}
        codes = {t.split('-')[1] for t in tasks}
        fills = []
        for row in rows:
            if row['code'] not in codes:
                continue
            cover = sources[row['account'], row['source']]
            qty = covered_trade_quantity(row, day(row['date']), cover)
            fills.append(dict(row, quantity=qty, raw_sha256=cover['raw_sha256']
                              if receipt_coverage_verified(cover) else None))
        result = {}
        for task in tasks:
            proof = confirmed_exit(task, now, fills, formal, live, unsettled, positions)
            if proof:
                result[task] = proof
        return result


def read_exits(ai, now, tasks):
    directory = ai/'data/portfolio'
    if not directory.is_dir() or not tasks:
        return {}
    try:
        result = subprocess.run([sys.executable, '-I', '-B', str(Path(__file__).resolve()),
                                 str(directory), now.isoformat()], input=json.dumps(tasks),
                                capture_output=True, text=True, timeout=15, check=True)
        proofs = json.loads(result.stdout)
        return proofs if isinstance(proofs, dict) else {}
    except (OSError, ValueError, subprocess.SubprocessError):
        # Treat an unavailable or inconsistent ledger as a lack of proof.
        return {}


if __name__ == '__main__':
    print(json.dumps(_read_book(Path(sys.argv[1]), datetime.fromisoformat(sys.argv[2]), json.load(sys.stdin))))
