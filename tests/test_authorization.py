from test_contract import setup, opened, submitted, canon, hashlib, pytest

@pytest.mark.parametrize('role',['operator','attestor','reviewer'])
def test_all_role_guards(setup,role):
 vm,c,p,b=setup
 p[role]='0x'+'a'*40
 if role=='operator':
  with pytest.raises(Exception):opened(setup)
 else:
  opened(setup);submitted(setup,False)
  if role=='attestor':
   with pytest.raises(Exception):c.attest_evidence('r1',hashlib.sha256(canon(b).encode()).hexdigest())
  else:
   c.attest_evidence('r1',hashlib.sha256(canon(b).encode()).hexdigest());c.assess('r1')
   with pytest.raises(Exception):c.challenge('r1','review')
