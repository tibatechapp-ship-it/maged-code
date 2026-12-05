import json, pathlib, subprocess, sys
repo, path, ref, out = sys.argv[1:5]
args = json.dumps({'owner': 'tibatechapp-ship-it', 'repo': repo, 'path': path, 'ref': ref})
res = subprocess.run(['mcode-tools', 'connector', 'call', 'connector__github__get_file_contents', '--args', args], capture_output=True, text=True)
raw = res.stdout.strip()
data = json.loads(raw)
if isinstance(data, str):
    data = json.loads(data)
text = None
for item in data:
    if isinstance(item, dict) and item.get('type') == 'resource':
        text = item['resource']['text']
if text is None:
    raise SystemExit('no text found: ' + raw[:400])
pathlib.Path(out).parent.mkdir(parents=True, exist_ok=True)
pathlib.Path(out).write_text(text, encoding='utf-8')
print('wrote', out, len(text), 'chars')
