import importlib.util, json

def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

head = load('head_build_pr_evidence.py', 'head_mod')
base = load('base_build_pr_evidence.py', 'base_mod')

J = 'eyJhbGciOiJIUzI1NiJ9.SUPERSECRETPART'
cases = [
  {'id': 'C1', 'desc': 'Bearer credential in log string', 'value': 'Authorization: Bearer ' + J, 'secret': 'SUPERSECRETPART'},
  {'id': 'C2', 'desc': 'Basic scheme in log string', 'value': 'Authorization: Basic dXNlcjpwYXNzd29yZA==', 'secret': 'dXNlcjpwYXNzd29yZA=='},
  {'id': 'C3', 'desc': 'Token scheme in log string', 'value': 'authorization: Token abcdef1234567890xyz', 'secret': 'abcdef1234567890'},
  {'id': 'C4', 'desc': 'JSON-embedded authorization in log string', 'value': '{"authorization": "Bearer ' + J + '"}', 'secret': 'SUPERSECRETPART'},
  {'id': 'C5', 'desc': 'key=Bearer jwt in log string', 'value': 'token=Bearer ' + J, 'secret': 'SUPERSECRETPART'},
  {'id': 'C6', 'desc': 'proxy-authorization dict key', 'value': {'proxy-authorization': 'Bearer ' + J}, 'secret': 'SUPERSECRETPART'},
  {'id': 'C7', 'desc': 'x-api-key dict key', 'value': {'x-api-key': 'sk-abcdef1234567890xyz'}, 'secret': 'sk-abcdef1234567890'},
  {'id': 'C8', 'desc': 'nested dict under token key', 'value': {'token': {'value': 'opaque-secret-98765'}}, 'secret': 'opaque-secret-98765'},
  {'id': 'C9', 'desc': 'nested headers.Authorization dict key', 'value': {'headers': {'Authorization': 'Bearer ' + J}}, 'secret': 'SUPERSECRETPART'},
  {'id': 'C10', 'desc': 'top-level authorization dict key', 'value': {'authorization': 'Bearer ' + J}, 'secret': 'SUPERSECRETPART'},
  {'id': 'C11', 'desc': 'auth_token suffix key', 'value': {'auth_token': 'opaque-1234567890abc'}, 'secret': 'opaque-1234567890abc'},
  {'id': 'C12', 'desc': 'over-redaction: plain word authorization', 'value': 'authorization: required', 'secret': None},
  {'id': 'C13', 'desc': 'x-authorization header line', 'value': 'x-authorization: Bearer ' + J, 'secret': 'SUPERSECRETPART'},
  {'id': 'C14', 'desc': 'plain token value, short (<8 chars)', 'value': {'token': 'short'}, 'secret': 'short'},
  {'id': 'C15', 'desc': 'authorization key with dict value', 'value': {'authorization': {'scheme': 'Bearer', 'value': 'opaque-secret-98765'}}, 'secret': 'opaque-secret-98765'},
  {'id': 'C16', 'desc': 'no space after colon', 'value': 'Authorization:Bearer ' + J, 'secret': 'SUPERSECRETPART'},
  {'id': 'C17', 'desc': 'uppercase scheme and key', 'value': 'AUTHORIZATION: BEARER ' + J, 'secret': 'SUPERSECRETPART'},
  {'id': 'C18', 'desc': 'capitalized Token dict key', 'value': {'Token': 'opaque-secret-98765'}, 'secret': 'opaque-secret-98765'},
  {'id': 'C19', 'desc': 'api_key=value generic form', 'value': 'api_key=sk-abcdef1234567890xyz', 'secret': 'sk-abcdef1234567890'},
  {'id': 'C20', 'desc': 'token=value exactly 8 chars', 'value': 'token=abcdefgh', 'secret': 'abcdefgh'},
  {'id': 'C21', 'desc': 'token=value 7 chars (below length floor)', 'value': 'token=abcdefg', 'secret': 'abcdefg'},
  {'id': 'C22', 'desc': 'bearer token with padding', 'value': 'Authorization: Bearer eyJhbG==', 'secret': 'eyJhbG=='},
  {'id': 'C23', 'desc': 'bare secret with no key (expected leak both)', 'value': 'super-secret-value-98765', 'secret': 'super-secret-value-98765'},
]

def leaks(out, secret):
    if secret is None:
        return False
    return secret in json.dumps(out, ensure_ascii=False)

print('{:4} {:9} {:9} {}'.format('id', 'base', 'head', 'desc'))
print('-' * 78)
for c in cases:
    b_out = base.sanitize(c['value'])
    h_out = head.sanitize(c['value'])
    b_leak = 'LEAK' if leaks(b_out, c['secret']) else 'redacted'
    h_leak = 'LEAK' if leaks(h_out, c['secret']) else 'redacted'
    print('{:4} {:9} {:9} {}'.format(c['id'], b_leak, h_leak, c['desc']))
    if h_leak == 'LEAK':
        print('     head output: ' + json.dumps(h_out, ensure_ascii=False)[:170])
    elif c['id'] in ('C12', 'C20', 'C19'):
        print('     head output: ' + json.dumps(h_out, ensure_ascii=False)[:170])
