"""Download the site's Google Fonts (latin, cyrillic, cyrillic-ext subsets) and write a local fonts.css."""
import re, sys, os, urllib.request

out_dir = sys.argv[1]
os.makedirs(os.path.join(out_dir, "fonts"), exist_ok=True)
URL = ("https://fonts.googleapis.com/css2?family=Oswald:wght@300;500;700"
       "&family=Inter:wght@300;400;600;700&family=Montserrat:wght@200;300"
       "&family=Playfair+Display:wght@900&family=Great+Vibes&family=Pacifico&display=swap")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
css = urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": UA})).read().decode()
blocks = re.findall(r"/\*\s*([\w-]+)\s*\*/\s*(@font-face\s*\{[^}]*\})", css)
keep = {"latin", "cyrillic", "cyrillic-ext"}
out = []
n = 0
for subset, block in blocks:
    if subset not in keep:
        continue
    fam = re.search(r"font-family:\s*'([^']+)'", block).group(1).replace(" ", "")
    wt = re.search(r"font-weight:\s*(\d+)", block).group(1)
    url = re.search(r"url\((https://[^)]+)\)", block).group(1)
    name = f"{fam}-{wt}-{subset}.woff2"
    path = os.path.join(out_dir, "fonts", name)
    if not os.path.exists(path):
        data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA})).read()
        with open(path, "wb") as f:
            f.write(data)
    out.append(block.replace(url, "fonts/" + name))
    n += 1
with open(os.path.join(out_dir, "fonts.css"), "w", encoding="utf-8") as f:
    f.write("\n".join(out))
print(n, "faces")
