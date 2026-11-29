import json, re, os, sys, subprocess, time
from playwright.sync_api import sync_playwright
srv = subprocess.Popen(['python3', '-m', 'http.server', '8765'], cwd='/home/claude/testsite', stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)
data = json.load(open('/home/claude/pilot/data_all.json'))
shots = set(sys.argv[1].split(',')) if len(sys.argv) > 1 else set()
os.makedirs('/home/claude/shots', exist_ok=True)
errs, missing = [], []
for u in data['units']:
    for e in u['examples']:
        for a in e['audio']:
            if a['ok'] and not os.path.exists(f"/home/claude/allaudio/{a['code']}.mp3"): missing.append(a['code'])
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream', '--autoplay-policy=no-user-gesture-required'])
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=1)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.on('console', lambda m: m.type == 'error' and errs.append(m.text[:200]))
    pg.goto('http://localhost:8765/index.html#home'); pg.wait_for_timeout(500)
    pg.screenshot(path='/home/claude/shots/home.png', full_page=True)
    for u in data['units']:
        uid = u['id']
        pg.goto(f'http://localhost:8765/index.html#u-{uid}'); pg.wait_for_timeout(150)
        snap = uid in shots
        if snap: pg.screenshot(path=f'/home/claude/shots/{uid}-0.png', full_page=True)
        pg.click('[data-next]')
        for i in range(len(u['examples'])):
            if snap and i < 2: pg.screenshot(path=f'/home/claude/shots/{uid}-1-{i}.png', full_page=True)
            pg.click('[data-exnext]'); pg.wait_for_timeout(30)
        if snap: pg.screenshot(path=f'/home/claude/shots/{uid}-2.png', full_page=True)
        pg.click('[data-next]'); pg.wait_for_timeout(50)
        if u['ayah']:
            for i in range(len(u['ayah'])):
                pg.click('[data-o="0"]'); pg.wait_for_timeout(30)
                if snap and i == 0: pg.screenshot(path=f'/home/claude/shots/{uid}-3.png', full_page=True)
                pg.click('[data-ainext]'); pg.wait_for_timeout(30)
        else:
            if snap: pg.screenshot(path=f'/home/claude/shots/{uid}-3.png', full_page=True)
            pg.click('[data-unitdone]')
        pg.wait_for_timeout(50)
        if not pg.url.endswith('#ch-' + u['chapter']): errs.append(f'{uid}: did not return to chapter ({pg.url})')
    for c in data['chapters']:
        pg.goto(f'http://localhost:8765/index.html#mix-{c["id"]}'); pg.wait_for_timeout(100)
        n = 0
        while pg.query_selector('[data-o="0"]') and n < 12:
            pg.click('[data-o="0"]'); pg.click('[data-mixnext]'); n += 1; pg.wait_for_timeout(20)
        if c['id'] in shots: pg.screenshot(path=f'/home/claude/shots/mix-{c["id"]}.png', full_page=True)
        pg.goto(f'http://localhost:8765/index.html#check-{c["id"]}'); pg.wait_for_timeout(100)
        if c['id'] in shots: pg.screenshot(path=f'/home/claude/shots/check-{c["id"]}.png', full_page=True)
    done = pg.evaluate("localStorage.getItem('tilawa-pilot-done')")
    b.close()
srv.terminate()
print('units', len(data['units']), 'marked done', len(json.loads(done or '{}')))
print('errors', len(errs)); [print('  ', e) for e in errs[:15]]
print('missing audio', missing)
