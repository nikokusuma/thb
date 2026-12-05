"""render.py - foto cek model GLB dengan three.js di Chrome headless, digabung jadi satu JPG.
Pakai:  python3 render.py hasil.jpg '[{"file":"/thb/3Dmodel/models/hewan/x.glb","clip":"Diam","t":0.5,
                                       "cam":[2,1.5,3],"tgt":[0,1,0],"title":"..."}]' [kolom]
"file" = alamat relatif terhadap ROOT (default /home/claude, ganti dengan env RENDER_ROOT).
Butuh: npm install three (di folder ini), pip install playwright pillow, Chrome di /usr/bin/google-chrome.
Opsi shot: "wire": true untuk tampilan kawat (cek kepadatan segitiga)."""
import sys, os, json, io, subprocess, time, socket
ROOT = os.environ.get('RENDER_ROOT', '/home/claude')
HERE = os.path.dirname(os.path.abspath(__file__))
VIEW = '/' + os.path.relpath(os.path.join(HERE, 'view.html'), ROOT)
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

def ensure_server():
    s = socket.socket()
    try:
        s.connect(('127.0.0.1', 8765)); s.close(); return
    except OSError:
        pass
    subprocess.Popen(['python3', '-m', 'http.server', '8765', '--directory', ROOT],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.0)

def main():
    out, shots = sys.argv[1], json.loads(sys.argv[2])
    ensure_server()
    imgs = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome',
                              args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox'])
        pg = b.new_page(viewport={'width': 640, 'height': 640})
        errs = []
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'favicon' not in m.text and '404' not in m.text else None)
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto('http://127.0.0.1:8765' + VIEW)
        pg.wait_for_function('window.ready === true', timeout=30000)
        for s in shots:
            names = pg.evaluate('s => window.render(s)', s)
            png = pg.locator('canvas').screenshot()
            im = Image.open(io.BytesIO(png)).convert('RGB')
            if s.get('title'):
                d = ImageDraw.Draw(im)
                try:
                    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
                except OSError:
                    f = ImageFont.load_default()
                d.rectangle([0, 0, 640, 34], fill=(255, 255, 255))
                d.text((10, 6), s['title'], fill=(30, 40, 60), font=f)
            imgs.append(im)
        b.close()
    if errs:
        print('console errors:', errs[:5])
    print('clips:', names)
    cols = min(len(imgs), int(sys.argv[3]) if len(sys.argv) > 3 else 3)
    rows = (len(imgs) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * 640, rows * 640), (255, 255, 255))
    for i, im in enumerate(imgs):
        sheet.paste(im, ((i % cols) * 640, (i // cols) * 640))
    if sheet.width > 1920:
        sheet = sheet.resize((1920, int(sheet.height * 1920 / sheet.width)))
    sheet.save(out, quality=88)
    print('saved', out, sheet.size)

main()
