"""Company-specific audit for the guided re-run. Run with the verified comparison JSON.
Reproduce price and ratio statements. The counterfactuals are not alternative official quotes.
"""
from pathlib import Path
from datetime import date
import json, sys, runpy
from hashlib import sha256

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0,str(ROOT))
from scripts.research_consistency import extract_audit

# Data returned by Tushare daily_basic for 600036.SH. Share units: 10,000.
DAILY = [{"ts_code":"600036.SH","trade_date":"20260930","close":41.26,"total_share":2521984.5601,"float_share":2062894.4429,"free_share":1171836.1832},{"ts_code":"600036.SH","trade_date":"20261211","close":42.51,"total_share":2521984.5601,"float_share":2062894.4429,"free_share":1171836.1832}]


def xiaomi_dsh(report, record):
    assert all(x in report for x in ['140.25','2.01','22.6','190 亿元','10.6%','18.93','21.821'])
    reverse=record['reverse']
    model=extract_audit(report)['valuation']
    mult=reverse['multiple']
    base=reverse['base_profit']
    cash=reverse['net_assets']
    market=reverse['market_price']
    scale=float(model['fx_to_quote'])*1e8/float(model['shares'])
    assert mult==15 and base==140.25 and market==24.10
    t=21.821
    def value(p,m=mult):
        return (p*m+cash)*scale
    def needed(price):
        return (price/scale-cash)/mult
    expected=value(base*1.106)
    assert round(value(base),3)==record['current']['v50']['base']
    assert abs(needed(market)-reverse['required_profit'])<1e-7
    return dict(market_profit=needed(market),required_ratio=needed(market)/base,
                after_tax_mult=needed(market)*mult/base,pre_tax_mult=needed(market)*mult/187,
                market_from_276=value(276),price_at_18x_nopat=value(base,18),
                price_at_18x_parent=value(171.75,18),reported_190_basis_terminal=value(190),
                conditional_2028_nopat=base*1.106,terminal_price=expected,cagr_from_t1=(expected/t)**.5-1,
                cagr_from_market=(expected/market)**.5-1,entry_at_10pct=expected/1.21,
                t1_break_even=needed(t),t1_profit_for_10pct=needed(t*1.21),
                portfolio_printed=905.96+15.27+123.22+66.61,
                portfolio_notes=905.95675+152.69608+123.21762+66.61096,
                coverage_report_operands=424.3/428.5,coverage_currency=(1486.1-1062.8)/(41396.7/30.7-40873.5/43.3))


def cmb_dsh(report,record):
    assert all(x in report for x in ['14.39%', '11,718,361,832', '2.047', '8.11%', '49.14', '40.7'])
    assert record['current']['v50']['base']==43.87
    # Annual end-of-year approximation to the DDM cross-check in rows 268-274.
    book=46.87
    explicit=0
    for i in range(8):
        eps=book*(.13-.01*i/7)
        div=eps*(.35+.35*i/7)
        explicit+=div/1.128**(i+1)
        book+=eps-div
    factor=1/(.128-.025)/1.128**8
    base=explicit+div*1.025*factor
    assert round(base,1)==40.7
    # Conditional scenario: terminal ROE stays at 12%, growth 2.5%, surplus paid out.
    stable_payout=1-.025/.12
    alt=explicit+book*.12*stable_payout*factor
    # Implicit terminal prices assuming continued multiple vs return to the baseline.
    t1=49.14
    d=2.047
    fund=36216830
    return dict(crosscheck=base,stable_growth_at_70pct_payout=.12*.30,consistent_payout=stable_payout,
                crosscheck_with_surplus_distributed=alt,
                gross_implied_if_premium_persists=d/t1+.0811,terminal_if_premium_persists=t1*1.0811,
                gross_if_baseline_multiple=(43.87*1.0811+d)/t1-1,terminal_if_baseline_multiple=43.87*1.0811,
                advanced_cet1_unchanged_numerator_rwa_up_10pct_twice=.1439/1.1**2,
                weighted_cet1_unchanged_numerator_rwa_up_10pct_twice=.1208/1.1**2,
                daily_basic=DAILY,fund_over_floating=fund/(DAILY[0]['float_share']*1e4),
                fund_over_free=fund/(DAILY[0]['free_share']*1e4))


def cmb_codex(report, record):
    model=runpy.run_path(str(HERE/'investment-2026-12-13-fixed-inputs.py'))
    ddm,solve=model['dividend'],model['solve']
    assert all(x in report for x in ['50.94432912','14.9972%', '69.957975','11.868'])
    low=ddm(.11,.09,first=(.115,.11,.105,.1025,.1))
    mid=ddm()
    high=ddm(.10,.12,first=(.13,)*5)
    levels=dict(low=low['value'],base=mid['value'],high=high['value'])
    assert {k:round(x,2) for k,x in levels.items()}==record['current']['v50']
    assert abs(mid['value']-50.94432912)<1e-7
    rows=mid['rows'][:5]
    residual=rows[-1]['end']
    def five_year(k):
        pv=residual/(1+k)**(5+18/365)
        for n,row in enumerate(rows):
            cash=row['paid']
            payments=[(5,1.043),(191,cash-1.043)] if not n else [(31,cash/2),(191,cash/2)]
            pv+=sum(x/(1+k)**(n+(18+t)/365) for t,x in payments)
        return pv
    assert abs(five_year(.105)-mid['value'])<1e-7
    return dict(ddm=levels, first_five_dividends=sum(r['paid'] for r in rows),ex_div_2031=residual,
                t1_check=five_year(.105),fixed_residual_irr=solve(five_year,42.51,.02,.30),
                implied_ke=solve(lambda k:ddm(ke=k)['value'],42.51,.07,.15),
                implied_mature_roe=solve(lambda r:ddm(mature=r)['value'],42.51,.05,.17))


def xiaomi_codex(report, record):
    assert all(x in report for x in ('383/365','15.068','17.3773%', '1.26135%','2.784'))
    model=extract_audit(report)['valuation']
    assert model['kind']=='dcf_fcff'
    factor=float(model['fx_to_quote'])*1e8/float(model['shares'])
    offset=float(model['year_end_offset'])
    hold=1+offset
    def price(scenario='base',margin=None):
        s=model['scenarios'][scenario]
        assets=sum(float(a['amount']) for a in s['equity_adjustments'])
        ev=end=0
        for segment in s['segments']:
            w=float(segment['discount_rate'])
            pv=0
            for yr in segment['years']:
                fcff=float(yr['revenue']*yr['ebit_margin']-yr['cash_tax']+yr['da']-yr['capex']-yr['delta_nwc'])
                pv+=fcff/(1+w)**(yr['year']+offset)
            t=segment['terminal']
            g=float(t['growth'])
            m=float(t['margin']) if margin is None or segment['id']=='CORE' else margin
            cash=float(yr['revenue'])*(1+g)*m*(1-float(t['tax_rate']))-g*float(t['invested_capital'])
            pv+=cash/(w-g)/(1+w)**(yr['year']+offset)
            ev+=pv
            end+=pv*(1+w)**hold
        return (ev+assets)*factor,(end+assets+27.84)*factor
    values={s:price(s)[0] for s in ('low','base','high')}
    assert {s:round(v,3) for s,v in values.items()}==record['current']['v50']
    solve=runpy.run_path(str(HERE/'investment-2026-12-13-fixed-inputs.py'))['solve']
    market=solve(lambda m:price(margin=m)[0],24.1,0,.4)
    hurdle=1.106416**hold
    required=solve(lambda m:price(margin=m)[1],24.1*hurdle,0,.4)
    hurdle_margin=786.0713610292239*.025/(1900*1.025*.8)
    t1=price(margin=hurdle_margin)[1]/hurdle
    assert round(t1,3)==15.068
    old=(165.388511-1.4622335/1.1**offset+(4.759955+(11.748-.1784)*18)/1.1**hold)/(26.302590958*.85653)
    assert round(old,3)==record['prior']['v50']['base']
    return dict(original_price=old,fcff=values,change=values['base']-old,implied_nev_ai_margin=market,
                price_check=price(margin=market)[0],required_nev_ai_margin_to_hold=required,
                holding_price_check=price(margin=required)[1]/hurdle,endpoint_baseline=price()[1],
                threshold_margin=hurdle_margin,t1=t1,
                incremental_coverage_using_implied_volume=423.3/(1486.1*41396735/45578632-1062.8*40873540/45969027),
                if_full_cash_difference_unavailable_once=values['base']-82.64732*factor)


def cmb_grok(report, record):
    assert all(x in report for x in ('35.99039656','7.057%', '38.3552','3.115%'))
    solve=runpy.run_path(str(HERE/'investment-2026-12-13-fixed-inputs.py'))['solve']
    def value(k=.08,g=.02,near=.025,payout=.35,q=1,initial=None,fixed=None):
        div=(4.57+(5.70-4.57/1.0316)*q)*payout if initial is None else initial
        v=0
        for i in range(5):
            early=div*.51 if i else 1.043
            for m,d,c in [(1,5,early),(7,10,div-early)]:
                t=(date(2027+i,m,d)-date(2026,12,13)).days/365.25
                v+=c/(1+k)**t
            if i<4:div*=1+near
        terminal=div*(1+g)/(k-g) if fixed is None else fixed
        return v+terminal/(1+k)**t,terminal
    base,end=value()
    prices=dict(low=value(.09,.01,0,.32,.9)[0],base=base,high=value(.07,.03,.04,.36,1.08)[0])
    assert {s:round(v,2) for s,v in prices.items()}==record['current']['v50']
    old_dps=(4.57+(1438.74/252.19845601-4.57/1.0316)*1.02)*.35
    implicit=solve(lambda k:value(k)[0],42.51,.03,.15)
    growth=solve(lambda g:value(g=g)[0],42.51,0,.07)
    holding=solve(lambda k:value(k,fixed=end)[0],42.51,0,.15)
    return dict(ddm=prices,p1=base*.94*.98*.95*.98*.96,
                old_dps_new_schedule_ke_085=value(.085,initial=old_dps)[0],
                new_dps_new_schedule_ke_085=value(.085)[0],implied_ke=implicit,
                implied_g=growth,terminal_at_8pct=end,terminal_at_implied_ke=value(implicit)[1],
                irr_fixed_end=holding,fixed_end_at_report_rate=value(.07057,fixed=end)[0],
                price_check_fixed_end=value(holding,fixed=end)[0])


def xiaomi_grok(report, record):
    assert all(x in report for x in ('2,385.81239','225.2134', '16.240','82.64732'))
    a=record['reverse']
    m=extract_audit(report)['valuation']
    scale=float(m['fx_to_quote'])*1e8/float(m['shares'])
    assets=a['net_assets']
    prior_assets=record['old_reverse']['net_assets']
    assert abs(assets-(1969-454.53711-34.60725+905.95675))<1e-6
    assert abs(prior_assets-(2051.64732-454.53711-34.60725+905.95675-197.87068))<1e-6
    base=a['base_profit']
    def scenario(net):
        price=(base*13+net)*scale
        required=(24.1/scale-net)/13
        return dict(value=price,p1=price*.85*.96*.97*.95,required=required,ratio=required/base)
    assert round(scenario(assets)['value'],3)==record['current']['v50']['base']
    return dict(reported=scenario(assets),prior_method_current_profit=scenario(prior_assets),
                net_difference=assets-prior_assets,exact_duplicate=None,
                cash_effect_hkd_if_rolled_alone=-1278586957.06/float(m['shares']),
                terminal_if_1y_9pct=16.24*1.09,
                nopat_if_1y_9pct_fixed_financial_assets=(16.24*1.09/scale-assets)/13)


def main(path):
    rows=json.loads(path.read_bytes())['reports']
    checks={('SH-600036','dsh'):cmb_dsh,('HK-01810','dsh'):xiaomi_dsh,
            ('SH-600036','codex'):cmb_codex,('HK-01810','codex'):xiaomi_codex,
            ('SH-600036','grok'):cmb_grok,('HK-01810','grok'):xiaomi_grok}
    results={}
    for row in rows:
        key=(row['security'],row['generator'])
        if key not in checks:continue
        assert row['status']=='verified'
        f=ROOT/row['isolated_root']/row['report']['path']
        data=f.read_bytes()
        assert sha256(data).hexdigest()==row['report']['sha256']
        results['/'.join(key)]=checks[key](data.decode(),row)
    assert len(results)==len(checks)
    print(json.dumps(results,ensure_ascii=False,indent=2,allow_nan=False))


if __name__=='__main__':
    assert __debug__
    main(Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'investment-2026-12-13-guided-comparison.json')
