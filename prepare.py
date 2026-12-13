import os, re, shutil, sys, urllib.request

UA = "Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Mobile Safari/537.36"
os.makedirs("www/assets", exist_ok=True)

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()

html = open("index.html", encoding="utf-8").read()

# 1) JS libraries -> local files (works offline)
libs = {
    "https://cdnjs.cloudflare.com/ajax/libs/xlsx/0.18.5/xlsx.full.min.js": "xlsx.full.min.js",
    "https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js": "jspdf.umd.min.js",
    "https://cdnjs.cloudflare.com/ajax/libs/jspdf-autotable/3.5.31/jspdf.plugin.autotable.min.js": "jspdf.plugin.autotable.min.js",
    "https://cdnjs.cloudflare.com/ajax/libs/html5-qrcode/2.3.8/html5-qrcode.min.js": "html5-qrcode.min.js",
}
for url, name in libs.items():
    try:
        data = get(url)
        open("www/assets/" + name, "wb").write(data)
        html = html.replace(url, "assets/" + name)
        print("OK lib", name, len(data))
    except Exception as e:
        print("WARN could not download", url, e)

# 2) Google Fonts -> local files
font_urls = sorted(set(re.findall(r'https://fonts\.googleapis\.com/css2\?[^"\'\\\s<>)]+', html)))
for i, furl in enumerate(font_urls):
    try:
        css = get(furl).decode("utf-8")
        def fix(m):
            u = m.group(1)
            fn = "font_%d_%s" % (i, re.sub(r"[^A-Za-z0-9._-]", "_", u.split("/")[-1]))
            open("www/assets/" + fn, "wb").write(get(u))
            return "url(" + fn + ")"
        css = re.sub(r"url\((https://fonts\.gstatic\.com[^)]+)\)", fix, css)
        cname = "fonts_%d.css" % i
        open("www/assets/" + cname, "w", encoding="utf-8").write(css)
        html = html.replace(furl, "assets/" + cname)
        print("OK font css", cname)
    except Exception as e:
        print("WARN could not download", furl, e)

# 3) inject native helper as the very first script
shim = '<script src="native-shim.js"></script>'
if "<head>" in html:
    html = html.replace("<head>", "<head>" + shim, 1)
else:
    html = shim + html

open("www/index.html", "w", encoding="utf-8").write(html)
shutil.copy("native-shim.js", "www/native-shim.js")
print("DONE www/index.html", len(html))
