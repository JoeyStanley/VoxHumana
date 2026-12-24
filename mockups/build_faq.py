"""Builds mockups/faq-layouts.html (self-contained) from the live faq.md, style.css and index.html."""
import json, re
from pathlib import Path
R = Path(__file__).resolve().parent.parent
S = R / "web/static"
index = (S / "index.html").read_text()
header = re.search(r'<div class="header">.*?</nav>\s*</div>', index, re.S).group(0)
beta = re.search(r'<div class="beta-notice">.*?</div>', index, re.S).group(0)
footer = re.search(r'<div class="footer">.*?</div>\s*</div>\s*(?=<!-- ─── Slide)', index, re.S).group(0).replace("v__VERSION__", "mockup")
chrome = re.sub(r'onclick="[^"]*"', 'onclick="return false"', header + beta)
page = (Path(__file__).parent / "faq-template.html").read_text()
for k, v in {
    "/*SITE_CSS*/": (S / "style.css").read_text(),
    "/*MARKED*/": (S / "marked.min.js").read_text().replace("</script", "<\\/script"),
    "<!--CHROME-->": chrome, "<!--FOOTER-->": footer,
    '"__FAQ__"': json.dumps((S / "content/faq.md").read_text()).replace("</", "<\\/"),
}.items():
    page = page.replace(k, v)
(Path(__file__).parent / "faq-layouts.html").write_text(page)
