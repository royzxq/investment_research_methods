"""Reconcile fixed assumptions. No model calls, research completion or price publishing."""
import math
import json
from datetime import datetime

def solve(func, target, low, high):
    low_value, high_value = func(low), func(high)
    assert min(low_value, high_value) <= target <= max(low_value, high_value)
    for _ in range(100):
        mid = (low + high) / 2
        if (func(mid) < target) == (high_value > low_value):
            low = mid
        else:
            high = mid
    assert abs(func(mid) - target) < 1e-7
    return mid

def dividend(ke=.105, mature=.105, growth=.02, days=18, first=(.125,.1225,.12,.1175,.115)):
    """CMB. Ordinary shareholders only. CNY per share. Cash timings from the original model."""
    shares = 252.19845601
    previous_q4 = 1438.74 / shares - 4.43
    initial_eps = 4.57 + previous_q4
    interim = 1.043
    capital = 11819.97 / shares + previous_q4 - interim
    eps = initial_eps
    def carry(rate):
        return sum((1+rate)**(1-d/365) for d in (31,191)) / 2
    assert ke > growth and mature >= growth
    schedule = []
    pv_extra = interim / (1+ke)**(5/365)
    rim = capital + pv_extra
    for i, rate in enumerate((*first, *([mature]*5))):
        z = max(0, i-4)/5
        cash = (1-z)*.35*eps + z*(mature-growth)*capital/carry(mature)
        times = [(191,cash-interim)] if not i else [(31,cash/2),(191,cash/2)]
        cash_used = sum(d for t,d in times)
        eps = capital * rate - sum(d*((1+rate)**(1-t/365)-1) for t,d in times)
        end = capital + eps - cash_used
        pv = sum(d/(1+ke)**(i+t/365) for t,d in times)
        adjusted = end + sum(d*(1+ke)**(1-t/365) for t,d in times) - capital*(1+ke)
        rim += adjusted / (1+ke)**(1+i)
        schedule.append(dict(year=2027+i,initial=capital,eps=eps,paid=cash,end=end,pv=(pv+(pv_extra if i==0 else 0))/(1+ke)**(days/365)))
        capital = end
    terminal = capital*(mature-growth)/carry(mature)*carry(ke)/(ke-growth)
    rim = (rim + (terminal-capital)/(1+ke)**10)/(1+ke)**(days/365)
    tail = terminal/(1+ke)**(10+days/365)
    value = tail + sum(r['pv'] for r in schedule)
    assert math.isclose(value,rim,abs_tol=1e-9)
    return dict(value=value,terminal_fraction=tail/value,remaining_income_identity=rim,
                next_dividend=initial_eps*.35,eps=initial_eps,rows=schedule)

def cmb():
    mid = dividend()
    assert abs(dividend(days=20)['value']-50.91646522)<1e-7
    # Maintaining 14.39% here is a stress assumption, not a regulatory minimum.
    rwa, capital, shares = 79904.32, 11498.67, 252.19845601
    profit = mid['eps']*shares
    def dps_cap(g):
        return (capital+profit-rwa*(1+g)*.1439)/shares
    close = 42.51
    pe_value = 1475.136216 / shares * 7.5
    loss = (124185.18*.001+73555.15*.002)*.8/shares
    value_effect=(dividend(days=20)['value']-pe_value)*(.731768+.783275)/2
    haircut_effect=(.731768-.783275)*(dividend(days=20)['value']+pe_value)/2
    assert abs(value_effect+haircut_effect-(dividend(days=20)['value']*.731768-pe_value*.783275))<1e-9
    # Fix the ex-dividend value at 2031 year end for a finite holding period.
    remainder=(mid['value']-sum(row['pv'] for row in mid['rows'][:5]))*1.105**(5+18/365)
    def finite_value(rate):
        total=1.043/(1+rate)**(5/365)
        for i,row in enumerate(mid['rows'][:5]):
            times=(191,) if i==0 else (31,191)
            remaining_cash=row['paid']-(1.043 if i==0 else 0)
            total+=sum(remaining_cash/len(times)/(1+rate)**(i+day/365) for day in times)
        return (total+remainder/(1+rate)**5)/(1+rate)**(18/365)
    assert abs(finite_value(.105)-mid['value'])<1e-7
    return dict(unit='CNY per ordinary share',close=close,ddm=mid,
        scenarios=[dividend(ke=.11,mature=.09,first=(.115,.11,.105,.1025,.10))['value'],
                   mid['value'],dividend(ke=.10,mature=.12,first=(.13,)*5)['value']],
        v_at_ke={k:dividend(ke=k)['value'] for k in [.10,.105,.11,.115,.12,.1278]},
        implied_ke=solve(lambda k:dividend(ke=k)['value'],close,.07,.16),
        remaining_2031=remainder,holding_irr=solve(finite_value,close,.05,.25),
        implied_mature_roe=solve(lambda r:dividend(mature=r)['value'],close,.03,.18),
        implied_pe=close/(1475.136216/shares),pe_check=pe_value,
        old_p1_components=dict(value=value_effect,haircut=haircut_effect),
        mechanical_pe_p1=pe_value*.783275,
        annual_interest_sensitivity_fraction=50.42/2215.30,equity_sensitivity_fraction=151.15/13533.01,
        payout_stress=dict(limit_for_35pct=solve(dps_cap,mid['next_dividend'],0,.15),
                           at_9_5pct=dps_cap(.095),at_8pct=dps_cap(.08),
                           stressed_eps=mid['eps']-loss,stressed_dps=.35*(mid['eps']-loss),
                           stressed_at_8pct=dps_cap(.08)-loss,
                           stressed_limit_for_35pct=solve(lambda g:dps_cap(g)-loss,.35*(mid['eps']-loss),0,.15)),
        mechanical_p1=mid['value']*.82*.97*.92,
        independent_earnings_shock_per_share=loss)

def multiple(g, cost=.10, roic=.25, years=5):
    """PV beginning one period after the 2027 reference period. No free growth."""
    terminal_g = .025
    assert cost > terminal_g and roic > 0
    high = sum(((1+g)/(1+cost))**t*(1-g/roic) for t in range(1,years+1))
    tail = ((1+g)/(1+cost))**years*(1+terminal_g)*(1-terminal_g/.15)/(cost-terminal_g)
    return high+tail

def xiaomi():
    old_fx, fx, old_shares = .85597,.85653,26.306581863
    issued=25.741161557
    payment=(48605816+48197328)/1e9
    # Assume the exercised rights were in the prior pool. Reprice only this increment.
    # Shares issued on exercise replace those rights. Proceeds have a matching treasury-share offset.
    received=(800*2.69+8000*.67+11800*2.69+4000*2.69+8000*1.51+58400*2.69)/1e9
    diluted=issued-.032323+.593834306-.000091+received/24.10
    net_change=-(payment-received)*fx
    close=24.10
    rows=[]
    for target,op,base_equity,pe in [(8.164798862758907,3.98,183.852041,16),
                                    (15.3543181663969,11.796,345.743084,18),
                                    (29.204857286177965,26.768,657.624605,20)]:
        assert abs(base_equity/old_shares/old_fx-target)<1e-6
        anchor=target*old_fx*old_shares
        rows.append(dict(old=target,fx_only=anchor/old_shares/fx,adjusted=(anchor+net_change)/diluted/fx,
                         old_profits=op,old_multiple=pe))
    bridge=rows[1]['old']*old_fx*old_shares-(11.796-.1784)*18/1.1+net_change
    def value(margin=-.06,pe=18,cost=.10):
        operating=23.795*.80-.040+120*margin-max(0,120*margin)*.20
        return (bridge+(operating-.1784)*pe/(1+cost))/diluted/fx
    assert abs(value()-rows[1]['adjusted'])<1e-7
    required=solve(lambda margin:value(margin),close,-.15,.15)
    implied_pe=solve(lambda pe:value(pe=pe),close,8,50)
    # Extra sensitivity. The old report scaled the award with the multiple.
    implied_fixed_awards=(close*diluted*fx-bridge+.1784*18/1.1)*1.1/11.796
    needed_growth=solve(multiple,18,0,.4)
    stress={}
    for cost in [.08,.10,.1025,.11,.12]:
        factor=multiple(needed_growth,cost)
        stress[cost]=dict(multiplier=factor,value=value(pe=factor,cost=cost),
                          required_nopat_to_preserve_base=(11.796-.1784)*18/1.1*(1+cost)/factor+.1784)
    # Keep the old issued-share convention from the other two reports for the matched test.
    # The repurchases reduce cash now, the shares are still pending cancellation.
    matched={}
    for method,earnings,cap,assets,haircut in [
        ('dsh_basis',14.025,15,108.098441,.744581215),
        ('grok_basis',9.19032,13,238.58124,.751944),
        ('grok_disjoint_scenario',9.19032,13,226.285486,.751944)]:
        total=earnings*cap+assets
        old=total/25.741070557/old_fx
        adj=(total+net_change)/issued/fx
        target_profit=(close*issued*fx-assets-net_change)/cap
        assert abs((target_profit*cap+assets+net_change)/issued/fx-close)<1e-9
        matched[method]=dict(old=old,adjusted=adj,mechanical_p1=adj*haircut,
                             required_earnings=target_profit,required_ratio=target_profit/earnings)
    assert abs(matched['grok_basis']['old']-16.25043826)<1e-6
    assert abs(matched['dsh_basis']['old']-14.454)<.00051
    assert abs(value(required)-close)<1e-7
    assert abs(value(pe=implied_pe)-close)<1e-7
    boundary_2027=(bridge+((23.795*.8-.04)+120*.192-32-.1784)*18)/diluted/fx
    needed_for_hold=(close*1.106*diluted*fx-bridge)/18+.1784
    assert needed_for_hold>23.795*.80-.040
    required_hold_margin=(needed_for_hold-23.795*.80+.040)/(.8*120)
    assert math.isclose(value(required_hold_margin,cost=0),close*1.106)
    return dict(unit='CNY billion, billion shares, HKD per share',close=close,scenarios=rows,other_bases=matched,
                incremental_hkd_cash=-payment+received,updated_equity_bridge=bridge,diluted=diluted,
                full_year_nopat=11.796,implied_new_segment_ebit_margin=required,
                price_at_1pct=value(.01),price_at_break_even=value(0),implied_multiple=implied_pe,
                implied_multiple_if_award_value_fixed=implied_fixed_awards,
                implied_five_year_growth=needed_growth,discount_rate_stress=stress,
                mechanical_p1=value()*.70*.97,v5=(62.86465353206075+net_change)/diluted/fx,
                one_point_phone_margin_change=175*.01*.80*18/1.1/diluted/fx,
                boundary_2027=boundary_2027,required_hold_margin=required_hold_margin,
                holding_test=boundary_2027/1.106)

if __name__=='__main__':
    hours=(datetime.fromisoformat('2026-12-15T10:00:00+08:00')-
           datetime.fromisoformat('2026-12-13T15:47:46.711475+08:00')).total_seconds()/3600
    print(json.dumps(dict(as_of='2026-12-13',calendar_hours=hours,SH600036=cmb(),HK01810=xiaomi()),
                     indent=2,ensure_ascii=False,allow_nan=False))
