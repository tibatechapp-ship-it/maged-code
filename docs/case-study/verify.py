import importlib.util, json, sys

def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

head = load('head_build_pr_evidence.py', 'head_mod')
base = load('base_build_pr_evidence.py', 'base_mod')

def check(value, secret):
    out_h = head.sanitize(value)
    out_b = base.sanitize(value)
    def leak(out):
        return secret is not None and secret in json.dumps(out, ensure_ascii=False)
    return {'leak_head': leak(out_h), 'leak_base': leak(out_b), 'head_out': out_h}

if __name__ == '__main__':
    payload = json.loads(sys.stdin.read())
    for item in payload:
        res = check(item['value'], item.get('secret'))
        print(item['id'], '->', 'LEAK' if res['leak_head'] else 'redacted', '| base:', 'LEAK' if res['leak_base'] else 'redacted', '|', json.dumps(res['head_out'], ensure_ascii=False)[:150])
