# Builds the offline single-file version of the site (Bible + أجبيتي) and the PC folder:
#   ArabicBible.html (everything inside) + ArabicBible.ico + "Create Desktop Shortcut.bat" + README.txt
#   python3 make_html.py <site folder> <output folder>
import base64, json, os, re, sys
from PIL import Image
d, o = sys.argv[1].rstrip('/') + '/', sys.argv[2].rstrip('/') + '/'
os.makedirs(o, exist_ok=True)
r = lambda f: open(d + f, encoding='utf-8').read()
b64 = lambda f: base64.b64encode(open(d + f, 'rb').read()).decode()
def js(f): return r(f).replace('</script', '<\\/script')
css = re.sub(r'url\((fonts/[^)]+)\)', lambda m: 'url(data:font/woff2;base64,' + b64(m.group(1)) + ')', r('app.css'))
i192 = 'data:image/png;base64,' + b64('icon-192.png')
h = r('index.html')
h = re.sub(r'<link rel="stylesheet" href="app\.css[^"]*">', lambda m: '<style>' + css + '</style>', h)
h = h.replace('<link rel="icon" type="image/png" href="favicon.png">',
    '<link rel="icon" type="image/png" sizes="64x64" href="data:image/png;base64,' + b64('favicon.png') + '">\n<link rel="icon" type="image/png" sizes="192x192" href="' + i192 + '">')
h = h.replace('<link rel="apple-touch-icon" href="icon-192.png">', '<link rel="apple-touch-icon" href="' + i192 + '">')
h = h.replace('src="app-icon.png"', 'src="data:image/png;base64,' + b64('app-icon.png') + '"')
h = re.sub(r'<script src="bible\.js[^"]*"></script>', lambda m: '<script>' + js('bible.js') + '</script>', h)
h = re.sub(r'<script src="app\.js[^"]*"></script>', lambda m: '<script>' + js('app.js') + '</script>', h)
if os.path.exists(d + 'agpeya.js'):   # أجبيتي: viewer, icons, parts list, pdf.js and the book itself
    h = h.replace('src="agpeya-icon.png"', 'src="data:image/png;base64,' + b64('agpeya-icon.png') + '"')
    icons = {f[:-4]: 'data:image/png;base64,' + b64('agp-icons/' + f) for f in sorted(os.listdir(d + 'agp-icons'))}
    emb = ('<script type="text/plain" id="agp-lib">' + js('lib/pdf.min.js') + '</script>\n'
           '<script type="text/plain" id="agp-worker">' + js('lib/pdf.worker.min.js') + '</script>\n'
           '<script type="application/octet-stream" id="agp-pdf">' + b64('agpeya.pdf') + '</script>\n'
           '<script>window.AGP_ICONS=' + json.dumps(icons) + ';window.AGP_SECTIONS=' + r('agpeya-sections.json') + ';</script>\n')
    h = re.sub(r'<script src="agpeya\.js[^"]*"></script>', lambda m: emb + '<script>' + js('agpeya.js') + '</script>', h)
assert not re.search(r'(src|href)="(?!data:|#|http)[\w./%-]+\.(png|jpg|js|css|pdf|json)"', h), 'a file was not embedded'
open(o + 'ArabicBible.html', 'w', encoding='utf-8').write(h)
Image.open(d + 'icon-512.png').convert('RGBA').save(o + 'ArabicBible.ico', sizes=[(16,16),(24,24),(32,32),(48,48),(64,64),(128,128),(256,256)])
bat = ['@echo off', 'chcp 65001 >nul',
       'rem Creates a desktop shortcut "Arabic Bible" that opens this offline copy.',
       'set "DIR=%~dp0"',
       "powershell -NoProfile -ExecutionPolicy Bypass -Command \"$d=[Environment]::GetFolderPath('Desktop'); "
       "$s=(New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path $d 'Arabic Bible.lnk')); "
       "$s.TargetPath='%DIR%ArabicBible.html'; $s.IconLocation='%DIR%ArabicBible.ico'; $s.WorkingDirectory='%DIR%'; "
       "$s.Description='Arabic Bible + Agpeya - offline'; $s.Save()\"",
       'echo.', 'echo  The "Arabic Bible" shortcut is now on your Desktop.',
       'echo  Keep this folder where it is - the shortcut opens it from here.', 'echo.', 'pause']
open(o + 'Create Desktop Shortcut.bat', 'w', newline='').write('\r\n'.join(bat) + '\r\n')
open(o + 'README.txt', 'w', encoding='utf-8-sig', newline='').write('\r\n'.join([
    'الكتاب المقدس + أجبيتي – إعداد الأب أخنوخ المقاري', '',
    '1. ضع مجلد ArabicBible-HTML في مكان ثابت (مثل المستندات).',
    '2. اضغط مرتين على "Create Desktop Shortcut.bat" مرة واحدة',
    '   فيظهر على سطح المكتب اختصار بأيقونة الشمعة والكتاب.',
    '3. ArabicBible.html يعمل وحده بدون إنترنت في Chrome أو Edge.', '']) + '\r\n')
print('ArabicBible.html', round(os.path.getsize(o + 'ArabicBible.html') / 1048576, 1), 'MB')
