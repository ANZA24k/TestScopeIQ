import copy,hashlib,json
from pathlib import Path
import pytest
ROOT=Path(__file__).resolve().parents[1]
SOURCE=str(ROOT/'contracts/test_scope_iq.py')
canon=lambda x:json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True)
def fixture(n):return json.loads((ROOT/'fixtures'/f'{n}.json').read_text())
@pytest.fixture
def setup(direct_vm,direct_deploy,direct_owner):
 p=fixture('policy'); a='0x'+direct_owner.hex()
 for k in ['operator','attestor','reviewer']:p[k]=a
 direct_vm.check_pickling=True
 c=direct_deploy(SOURCE,sdk_version='v0.2.16')
 direct_vm.mock_llm('^TESTSCOPEIQ_REVIEW:',canon(fixture('review.mock')))
 direct_vm.mock_llm('^TESTSCOPEIQ_GROUNDING:','{"grounded":true}')
 return direct_vm,c,p,fixture('bundle')
def opened(s):s[1].lock_requirements('r1',canon(s[2]))
def submitted(s,attest=True):
 vm,c,p,b=s;raw=canon(b);h=hashlib.sha256(raw.encode()).hexdigest()
 c.submit_evidence('r1',raw,h,len(raw.encode()))
 if attest:c.attest_evidence('r1',h)
def assess(s,attest=True):
 opened(s);submitted(s,attest);return json.loads(s[1].assess('r1'))['data']['result']
def remock(s,review,audit=True):
 s[0].clear_mocks();s[0].mock_llm('^TESTSCOPEIQ_REVIEW:',review if isinstance(review,str) else canon(review));s[0].mock_llm('^TESTSCOPEIQ_GROUNDING:',canon({'grounded':audit}))
def test_lifecycle_consensus_and_hash_chain(setup):
 assert assess(setup)['outcome']=='VERIFIED';vm,c,p,b=setup
 assert vm.run_validator() is True
 c.challenge('r1','Check invalid input tests again.')
 assert json.loads(c.effective_result('r1'))['outcome']=='INCONCLUSIVE'
 assert json.loads(c.assess('r1'))['data']['result']['outcome']=='VERIFIED'
 assert vm.run_validator() is True
 with pytest.raises(Exception):c.assess('r1')
 prev='0'*64
 for i in range(1,json.loads(c.get_status())['events']+1):
  e=json.loads(c.get_event(i));h=e.pop('event_hash');assert hashlib.sha256(canon(e).encode()).hexdigest()==h and e['previous_hash']==prev;prev=h
 assert prev==json.loads(c.get_status())['head']
def test_unattested(setup):assert assess(setup,False)['outcome']=='INCONCLUSIVE'
@pytest.mark.parametrize('field,value',[('exit_code',1),('failed',1),('passed',0),('skipped',1)])
def test_ci_failure(setup,field,value):
 setup[3]['ci'][field]=value;assert assess(setup)['outcome']=='INSUFFICIENT'
@pytest.mark.parametrize('kind',['lines','branches'])
def test_coverage_below(setup,kind):
 setup[3]['coverage'][kind+'_hit']-=1;assert assess(setup)['outcome']=='INSUFFICIENT'
def test_weak_assertions(setup):
 r=fixture('review.mock');r['amount']['status']='WEAK';remock(setup,r)
 assert assess(setup)['outcome']=='INSUFFICIENT'
def test_unknown_overrides_partial(setup):
 r=fixture('review.mock');r['amount'].update(status='UNKNOWN',quotes=[]);remock(setup,r)
 assert assess(setup)['outcome']=='INCONCLUSIVE'
def test_partial(setup):
 setup[2]['requirements'].append({'id':'r2','criterion':'Reject float input.'});setup[3]['mapping']['r2']=['source','test']
 r=fixture('review.mock');r['r2']=copy.deepcopy(r['amount']);r['r2']['status']='WEAK';remock(setup,r)
 assert assess(setup)['outcome']=='PARTIAL'
@pytest.mark.parametrize('response',['not json','{}','{"amount":{"status":"VERIFIED"}}'])
def test_bad_llm_fails_closed(setup,response):
 remock(setup,response);assert assess(setup)['outcome']=='INCONCLUSIVE'
def test_fabricated_quote_fails_closed(setup):
 r=fixture('review.mock');r['amount']['quotes'][0]['quote']='nonexistent fake source quote';remock(setup,r)
 assert assess(setup)['outcome']=='INCONCLUSIVE'
def test_grounding_rejection(setup):
 assert assess(setup)['outcome']=='VERIFIED';remock(setup,fixture('review.mock'),False)
 assert setup[0].run_validator() is False

def test_independent_disagreement(setup):
 assert assess(setup)['outcome']=='VERIFIED'
 r=fixture('review.mock');r['amount']['status']='WEAK';remock(setup,r)
 assert setup[0].run_validator() is False
@pytest.mark.parametrize('mutation', ['commit','hash','bytes','mapping','duplicate','coverage','ci_bool','ref','empty','kind'])
def test_invalid_evidence(setup,mutation):
 opened(setup);b=setup[3]
 if mutation=='commit':b['commit']='b'*40
 if mutation=='hash':b['artifacts'][0]['sha256']='0'*64
 if mutation=='bytes':b['artifacts'][0]['bytes']+=1
 if mutation=='mapping':b['mapping']['unknown']=['source','test']
 if mutation=='duplicate':b['artifacts'][1]['id']='source'
 if mutation=='coverage':b['coverage']['lines_hit']=10000001
 if mutation=='ci_bool':b['ci']['passed']=True
 if mutation=='ref':b['ci']['log_id']='source'
 if mutation=='empty':b['artifacts'][0]['content']=''
 if mutation=='kind':b['artifacts'][0]['kind']='URL'
 with pytest.raises(Exception):submitted(setup)
def test_raw_hash_and_utf8_length(setup):
 opened(setup);raw=canon(setup[3])
 for h,n in [('0'*64,len(raw)),(hashlib.sha256(raw.encode()).hexdigest(),len(raw)+1)]:
  with pytest.raises(Exception):setup[1].submit_evidence('r1',raw,h,n)
def test_sealed_inputs(setup):
 opened(setup);submitted(setup)
 with pytest.raises(Exception):submitted(setup)
 with pytest.raises(Exception):opened(setup)
def test_challenge_rules(setup):
 opened(setup)
 with pytest.raises(Exception):setup[1].challenge('r1','early')
 submitted(setup);setup[1].assess('r1');setup[1].challenge('r1','review')
 with pytest.raises(Exception):setup[1].challenge('r1','again')
@pytest.mark.parametrize('field,value',[('commit','main'),('min_line_bps',True),('min_branch_bps',10001),('requirements',[]),('separate_duties',True)])
def test_bad_policy(setup,field,value):
 setup[2][field]=value
 with pytest.raises(Exception):opened(setup)
def test_unauthorized_roles(setup):
 for role in ['operator','attestor','reviewer']:
  s=list(setup);s[2]=copy.deepcopy(setup[2]);s[2][role]='0x'+'a'*40
  if role=='operator':
   with pytest.raises(Exception):opened(s)
  else:
   opened(s)
   if role=='attestor':
    submitted(s,False)
    with pytest.raises(Exception):s[1].attest_evidence('r1',hashlib.sha256(canon(s[3]).encode()).hexdigest())
   else:
    submitted(s);s[1].assess('r1')
    with pytest.raises(Exception):s[1].challenge('r1','unauthorized')
   break

def test_duplicate_json_rejected(setup):
 raw=canon(setup[2]);raw=raw[:-1]+',"min_line_bps":0}'
 with pytest.raises(Exception):setup[1].lock_requirements('r1',raw)
def test_size_bound(setup):
 with pytest.raises(Exception):setup[1].lock_requirements('r1',' '*14001)
def test_unknown_case(setup):
 with pytest.raises(Exception):setup[1].get_case('missing')
def test_receipt_bounds(setup):
 with pytest.raises(Exception):setup[1].get_receipt('r1',0)
