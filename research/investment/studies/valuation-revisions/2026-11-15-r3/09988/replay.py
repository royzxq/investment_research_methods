#!/usr/bin/env python3
"""Portable offline historical evidence study; never writes production quotes."""
from pathlib import Path
from decimal import Decimal
import argparse,hashlib,json,sys,copy
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'engine'))
from research_valuation import evaluate_dcf,_scenario,solve_reverse_dcf,ReverseNoSolutionError
def cv(x):
    if isinstance(x,Decimal):return float(x)
    if isinstance(x,dict):return {k:cv(v) for k,v in x.items()}
    if isinstance(x,list):return [cv(v) for v in x]
    return x
def finish_model(m):
    for k,s in m['scenarios'].items():s['equity_value']=float(_scenario(s,k)['equity_value'])
    return m
def single(m,row):
    m=copy.deepcopy(m);m['scenarios']={k:copy.deepcopy(row) for k in ['low','base','high']};return finish_model(m)
def calc():
    d=json.loads((ROOT/'inputs.json').read_text());m=d['model'];manifest=json.loads((ROOT/d['source_manifest']).read_text())
    for f in manifest['files']:
        p=ROOT/f['path'];assert p.stat().st_size==f['bytes'];assert hashlib.sha256(p.read_bytes()).hexdigest()==f['sha256'],f['path']
        assert f.get('published_at','2026-11-09')<='2026-11-09'
    for label,capital in d['capital'].items():
        c=capital['inputs'];bri=capital['bridge']
        cash=474.505-266.530+79.7*.85712+(c['cfo']-c['capex'])*132/91-17.25-1.6+c['other']-c['op_cash']
        financial=100.594*c['listed']+130.447*c['private']+10.880*c['debt']+(431.148-(474.505-142.914-154.653)-4.017-241.921)*c['private']
        total=cash+financial+c['ant_profit']*c['ant_pe']+c['other_eq_profit']*c['other_eq_pe']-c['nci']-7.584
        assert abs(cash-bri['net_cash_after_reserve'])<1e-8
        assert abs(financial-bri['other_financial_assets'])<1e-8
        assert abs(total-bri['total'])<1e-8
        assert abs(total*10-sum(x['amount'] for x in m['scenarios'][label]['equity_adjustments']))<1e-7
        for x,y in zip(d['ai_decomposition_cny_billion'][label],m['scenarios'][label]['segments'][1]['years']):
            assert abs((x['cloud_revenue']+x['labs_revenue'])*10-y['revenue'])<1e-7
            assert abs((x['cloud_ebit']+x['labs_ebit'])*10-y['revenue']*y['ebit_margin'])<1e-7
    z=cv(evaluate_dcf(m));factor=1e8/m['shares']*m['fx_to_quote'];old=d['original'];old_v=old['revenue_100m']*old['margin']*old['pe']*factor
    summaries={}
    for k,r in z['details'].items():
        explicit=sum(x['explicit_pv'] for x in r['segments']);terminal=sum(x['terminal_pv'] for x in r['segments']);first=sum(s['years'][0]['nopat'] for s in r['segments'])/10
        revenue=sum(s['years'][0]['revenue'] for s in m['scenarios'][k]['segments'])/10
        summaries[k]=dict(v50_hkd=z['values'][k],conditional_p1_at_base_discount=z['values'][k]*.75,enterprise_cny_bn=r['enterprise_value']/10,capital_bridge_cny_bn=r['equity_adjustments']/10,explicit_pv_cny_bn=explicit/10,terminal_pv_cny_bn=terminal/10,terminal_share_of_ev=terminal/r['enterprise_value'],first_forward_revenue_cny_bn=revenue,first_forward_nopat_cny_bn=first)
    b=summaries['base'];brid=d['capital']['base']['bridge'];cp=d['capital']['base']['inputs']
    # A research decomposition, not a deterministic correction: remove matched net financial income,
    # add corresponding net financial assets. Remove NCI claim only when moving to consolidated FCFF.
    net_fin_income=18.806*.75-9.408*.75+6.252+1.774
    cap_common=brid['total']+cp['nci']
    cap_equity=(57.5-net_fin_income)*15+cap_common
    first_common_profit=b['first_forward_nopat_cny_bn']+net_fin_income-2
    pe_v=first_common_profit*15*10*factor
    operating_capitalized_v=((first_common_profit-net_fin_income)*15+cap_common)*10*factor
    economic_margin=first_common_profit/b['first_forward_revenue_cny_bn']
    waterfall=[dict(stage='original',v50=old_v,p1=old_v*.75),dict(stage='certain_definition_corrections',v50=old_v,p1=old_v*.75,delta_v50=0),dict(stage='capital_assumptions_fixed_old_profit_and_multiple',v50=cap_equity*10*factor,p1=cap_equity*10*factor*.75,net_financial_income_removed_cny_bn=net_fin_income,capital_common_scope_cny_bn=cap_common),dict(stage='new_operating_earnings_fixed_capital_bridge_and15_capitalization_not_equity_PE',v50=operating_capitalized_v,p1=operating_capitalized_v*.75),dict(stage='segment_DCF_operating_and_reinvestment_model_adopted',v50=b['v50_hkd'],p1=b['v50_hkd']*.75),dict(stage='residual_dbase_reassessed_retained25pct',v50=b['v50_hkd'],p1=b['v50_hkd']*.75)]
    for i in range(1,len(waterfall)):
        waterfall[i]['delta_v50_vs_previous']=waterfall[i]['v50']-waterfall[i-1]['v50'];waterfall[i]['delta_p1_vs_previous']=waterfall[i]['p1']-waterfall[i-1]['p1']
    sens=[];row=m['scenarios']['base']
    def test(name,mut):
        q=copy.deepcopy(row);mut(q);v=float(evaluate_dcf(single(m,q))['values']['base']);sens.append(dict(change=name,v50=v,p1_at25=v*.75,p1_at20=v*.8))
    for dr in [-.01,.01]:test(f'all_WACC_{dr:+.2%}',lambda q,dr=dr:[s.update(discount_rate=s['discount_rate']+dr) for s in q['segments']])
    for tm in [.16,.22]:test(f'AI_terminal_margin_{tm:.0%}',lambda q,tm=tm:q['segments'][1]['terminal'].update(margin=tm))
    for roi in [.12,.18]:test(f'AI_terminal_ROIC_{roi:.0%}',lambda q,roi=roi:q['segments'][1]['terminal'].update(roic=roi))
    for growth in [.02,.04]:test(f'AI_terminal_growth_{growth:.0%}',lambda q,growth=growth:q['segments'][1]['terminal'].update(growth=growth))
    for mul in [.8,1.2]:test(f'AI_first5_capex_x{mul}',lambda q,mul=mul:[y.update(capex=y['capex']*mul) for y in q['segments'][1]['years'][:5]])
    for margin in [.16,.20]:test(f'commerce_all_year_and_terminal_margin_{margin:.0%}',lambda q,margin=margin:([y.update(ebit_margin=margin) for y in q['segments'][0]['years']],q['segments'][0]['terminal'].update(margin=margin)))
    for ck in ['low','high']:test(f'capital_only_{ck}',lambda q,ck=ck:q.update(equity_adjustments=copy.deepcopy(m['scenarios'][ck]['equity_adjustments'])))
    def extra_maintenance(q):
        s=q['segments'][1]
        for y in s['years']:y['capex']+=200
        t=s['terminal'];nopat=s['years'][-1]['revenue']*(1+t['growth'])*t['margin']*(1-t['tax_rate']);required=nopat*t['growth']/t['roic']+200;t['roic']=nopat*t['growth']/required
    test('AI_annual_capex_extra20bn_with_matching_terminal_reinvestment',extra_maintenance)
    ppe=300;stock=[]
    for y in row['segments'][1]['years']:
        ppe+=(y['capex']-y['da'])/10;stock.append(dict(year=y['year'],closing_ppe_cny_bn=ppe,da_to_average_ppe=(y['da']/10)/(ppe-(y['capex']-y['da'])/20)))
    reverse={}
    for rate_shift in [-.01,0,.01]:
        q=copy.deepcopy(row)
        for s in q['segments']:s['discount_rate']+=rate_shift
        mm=single(m,q)
        try:reverse[str(rate_shift)]=cv(solve_reverse_dcf(mm,scenario='base',segment_id='cloud_and_ai_labs',variable='terminal_margin',target_price=104.9,lower=0,upper=.35))
        except ReverseNoSolutionError as e:reverse[str(rate_shift)]=dict(status='no_solution',reason=str(e))
    # Genuine ordinary equity PE cross-check: interest expense included, NCI allowance included,
    # complete financial income included, hence NO asset/debt NAV add-on.
    pe_cross=dict(first_forward_common_profit_cny_bn=first_common_profit,first_forward_common_margin=economic_margin,ordinary_PE15_v50=pe_v,pe_range={str(pe):first_common_profit*pe*10*factor for pe in [12,15,18]},asset_carveout_operating15_capitalization_v50=operating_capitalized_v,implied_first_year_PE_of_DCF=b['v50_hkd']/(first_common_profit*10*factor),net_financial_income_cny_bn=net_fin_income,nci_profit_allowance_cny_bn=2,warning='NCI profit allowance and cash yield are research assumptions; capital-only waterfall replaces matched net financial income with financial NAV, hence remaining15 is operating earnings capitalization NOT ordinary equity PE.')
    controls={}
    for g in ['codex','dsh']:
        controls[g]=json.loads((ROOT/f'frozen/inputs/investment-09988-2026-11-09-price-map-{g}.json').read_text())['research_controls']
    return dict(schema='isolated-valuation-evidence-results/v1',valuation_date=d['valuation_date'],batch_id=d['batch_id'],production_eligible=False,original_v50=old_v,original_p1=old_v*.75,new_research_v50=b['v50_hkd'],new_research_p1=b['v50_hkd']*.75,valuation_currency='HKD_per_ordinary_share',discount_range_p1={str(x):b['v50_hkd']*(1-x) for x in [.15,.20,.25]},scenario_summary=summaries,waterfall=waterfall,dcf_details=z,pe_crosscheck=pe_cross,ai_ppe_diagnostic=stock,same_model_sensitivity=sens,reverse_at_frozen_price=reverse,capital=d['capital'],old_controls_preserved=controls,controls_reassessed=False,source_files_verified=len(manifest['files']),unavailable=d['unavailable'])
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--check',action='store_true');a=ap.parse_args();out=calc();raw=json.dumps(out,ensure_ascii=False,indent=2,allow_nan=False)+'\n';path=ROOT/'results.json'
    if a.check:assert json.loads(path.read_text())==out;print('PASS frozen hashes, dates, model arithmetic, replay equality; no network')
    else:path.write_text(raw);print(json.dumps({k:out[k] for k in ['new_research_v50','new_research_p1','scenario_summary','pe_crosscheck']},ensure_ascii=False,indent=2))
