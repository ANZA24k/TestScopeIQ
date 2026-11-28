import hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
canon=lambda x:json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True)
commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
account='0xcD72fA5B6A496d84B4A10bCFF31D3B7c12346a9e'
p={'repository':'ANZA24k/TestScopeIQ','commit':commit,'operator':account,'attestor':account,'reviewer':account,'separate_duties':False,'min_line_bps':10000,'min_branch_bps':10000,'requirements':[{'id':'amount','criterion':'Accept integer amounts 1 through 100 inclusive unchanged. Reject values below 1 or above 100, booleans and strings with ValueError.'}]}
artifacts=[]
for aid,kind,path in [('source','SOURCE','examples/limits.py'),('test','TEST','examples/test_limits.py'),('ci','CI_LOG','evidence/fixture-ci.txt'),('coverage','COVERAGE','evidence/fixture-coverage.json')]:
 raw=(ROOT/path).read_text()
 if kind=='COVERAGE':
  report=json.loads(raw); entry=report['files']['examples/limits.py']; raw=json.dumps({'format':'coverage.py-normalized-excerpt-v1','file':'examples/limits.py','raw_report_sha256':hashlib.sha256(raw.encode()).hexdigest(),'executed_lines':entry['executed_lines'],'executed_branches':entry['executed_branches'],'summary':entry['summary']},sort_keys=True)
 artifacts.append({'id':aid,'kind':kind,'path':path,'content':raw,'sha256':hashlib.sha256(raw.encode()).hexdigest(),'bytes':len(raw.encode())})
cv=json.loads((ROOT/'evidence/fixture-coverage.json').read_text())['totals']
b={'repository':p['repository'],'commit':commit,'ci':{'run_id':'local-executable-fixture','command':'PYTHONPATH=examples coverage run --branch --source=limits -m pytest examples -q','exit_code':0,'passed':8,'failed':0,'skipped':0,'log_id':'ci'},'coverage':{'lines_hit':cv['covered_lines'],'lines_total':cv['num_statements'],'branches_hit':cv['covered_branches'],'branches_total':cv['num_branches'],'report_id':'coverage'},'artifacts':artifacts,'mapping':{'amount':['source','test']}}
review={'amount':{'status':'MEANINGFUL','reason':'Boundary and invalid-type assertions exercise production validation; CI and coverage corroborate execution.','quotes':[{'artifact_id':'source','quote':"if type(amount) is not int or amount < 1 or amount > 100:"},{'artifact_id':'test','quote':"with pytest.raises(ValueError, match='amount outside'):"},{'artifact_id':'ci','quote':'8 passed'},{'artifact_id':'coverage','quote':'"covered_branches": 2'}]}}
for name,obj in [('policy',p),('bundle',b),('review.mock',review)]: (ROOT/'fixtures'/f'{name}.json').write_text(canon(obj)+'\n')
raw=canon(b)
calls=[{'method':'lock_requirements','args':['testscope-1',canon(p)]},{'method':'submit_evidence','args':['testscope-1',raw,hashlib.sha256(raw.encode()).hexdigest(),len(raw.encode())]},{'method':'attest_evidence','args':['testscope-1',hashlib.sha256(raw.encode()).hexdigest()]},{'method':'assess','args':['testscope-1']},{'method':'challenge','args':['testscope-1','Recheck that boolean and string rejection paths are genuinely exercised, rather than inferred from line coverage.']},{'method':'assess','args':['testscope-1']}]
(ROOT/'fixtures/calls.json').write_text(json.dumps(calls,indent=2)+'\n')
