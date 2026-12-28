"""Bundle the actual Scout interface as a local, network-disabled sample."""
from base64 import b64encode
from pathlib import Path
import runpy

ROOT = Path(__file__).resolve().parents[1]
web = ROOT / "scout" / "web"
release = ROOT / "dist"
release.mkdir(exist_ok=True)
version = runpy.run_path(str(web.parent / "__init__.py"))["VERSION"]
html = (web / "index.html").read_text(encoding="utf8")
js = (web / "app.js").read_text(encoding="utf8")
css = (web / "app.css").read_text(encoding="utf8")
icon = b64encode((web / "mark.svg").read_bytes()).decode()
js = js[:js.index("const key =")] + js[js.index("const stages ="):]
js = js[:js.index("async function refresh()")] + """
state={version:"VERSION",container:true,busy:false};
demo=true;
sample=samples();
function resetDemo(){ sample=samples(); page=0; skills=[]; filter=fresh(); render() }
leave=resetDemo;
search=()=>notify('Install MC Scout to search live listings.');
render();
""".replace("VERSION", version)
js = js.replace("Exit demo", "Reset demo").replace("when you leave", "on reset")
js = js.replace("Leave the demo to export your own jobs.", "Install MC Scout to export jobs.")
js = js.replace("Reset demo to use real settings.", "Settings are available in the installed app.")
html = html.replace("/mark.svg", "data:image/svg+xml;base64," + icon)
html = html.replace('<link rel="stylesheet" href="/app.css" />', "<style>" + css + "</style>")
html = html.replace('<script src="/app.js"></script>', "<script>" + js + "</script>")
html = html.replace("<head>", """<head>
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src data:; form-action 'none'">""")
(release / "MC_Scout_Demo.html").write_text(html, encoding="utf8")
