"""Recalculate the disclosed HKD per ordinary share and terminal diagnostics. Python 3, standard library only."""
import csv
from pathlib import Path
from decimal import Decimal as D, getcontext
getcontext().prec=32
def root(fn,lo=D('-0.5'),hi=D('1')):
    assert fn(lo)*fn(hi)<=0
    for _ in range(98):
        m=(lo+hi)/2
        if fn(m)*fn(lo)>0:lo=m
        else:hi=m
    return (lo+hi)/2

def calc(day,fx):
    shares=D('19916161114')/D('100000000') # hundred million ordinary shares
    rev=D('11100') # CNY 100 million
    margin=D('0.063')
    pe=D(15)
    r,g,q=D('.10'),D('.08'),D('.25')
    eps=rev*margin/(shares*fx)
    base=eps*pe
    def pv(discount=r,growth=g,exit_pe=pe,payout=q,spread=True):
        p=(1+growth)/(1+discount)
        div=sum((1+growth)**i/(1+discount)**(i if spread else 3) for i in (1,2,3))
        return eps*(exit_pe*p**3+payout*div)
    def irr(price):return root(lambda rate:pv(discount=rate)-price)
    def required_g(price):return root(lambda eg:pv(growth=eg)-price)
    cash=[D(x) for x in ['-822','-334.6','218.9','650.4','946.5','1132.6','1224.3']]
    def dcf(w):
        npv=sum(c/(1+w)**i for i,c in enumerate(cash,1))
        term=D('1429.1')/(w-D('.03'))/(1+w)**7
        return (npv+term+4879-2672-561-76)/(shares*fx),term/(npv+term)
    data=dict(fx_date=day,cny_per_hkd=fx,base_profit_cny_100m=rev*margin,normalized_eps_hkd=eps,
              low=D('6489.6')/(shares*fx),base=base,high=D('15930')/(shares*fx),p1=base*D('0.75'),
              total_cash_at_y3=pv(D('0')),t1_flat_dividend_timing=pv(spread=False),t1_annual_dividends=pv(),
              return_flat_at_base=(pv(D(0))/base)**(1/D(3))-1,irr_base=irr(base),irr_market=irr(82),
              implied_growth_market=required_g(82),implied_margin_market=D(82)*shares*fx/pe/rev,
              pv_eps_growth20=pv(growth=D('0.20')),pv_exit13=pv(exit_pe=13),pv_exit17=pv(exit_pe=17),pv_no_dividends=pv(payout=0),
              flash_dcf10=dcf(r)[0],flash_dcf_terminal_share=dcf(r)[1],
              flash_terminal_sales_cny_trn=(D(60973)*4*D('1.25')**7+D(197237)*4*D('1.05')**7)/1000000,
              terminal_needed_cny_trn=82*shares*fx*D('0.16')/D('0.10')/10000,
              q2_fcf_cny_m=15690-50463+301,h1_fcf_cny_m=38635-118123+346,
              q2_recurring_margin=D(19909-2864)/271519,h1_recurring_margin=D(40624-5826)/540472)
    return {k:(round(v,9) if isinstance(v,D) else v) for k,v in data.items()}

if __name__=='__main__':
    rows=[calc('2026-12-17',D('0.85635')),calc('2026-12-18',D('0.85591'))]
    with (Path(__file__).resolve().parent/'recalculation.csv').open('w',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
