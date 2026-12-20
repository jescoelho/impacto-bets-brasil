"""Gera docs/index.html: versão estática (HTML único) da página-resumo.
Uso: python3 -I src/build_site.py <resultados/pub> <src/site/template.html> <saida.html>
Lê as tabelas finais, embute os dados no HTML e usa d3 local (docs/vendor) para os gráficos, com CSP por hash."""
import sys, csv, json, hashlib, base64
from pathlib import Path
PUB, TPL, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
data = {n: list(csv.DictReader(open(PUB / f"{n}.csv", encoding="utf-8")))
        for n in ["pix_recreacao", "pix_setores", "pix_pf", "varejo", "credito"]}
data["resumo"] = json.load(open(PUB / "resumo.json", encoding="utf-8"))["rows"]

CSS = """
:root{color-scheme:light;
--font-anthropic-sans:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
--font-anthropic-serif:Georgia,"Times New Roman",serif;
--color-fg:#1b2430;--color-fg-muted:#5b6674;--color-panel:#fff;--color-border-line:#d9dee5;
--cds-gap-sm:8px;--cds-gap-md:16px;--cds-gap-lg:24px;--cds-gap-xl:36px;
--cds-pad-sm:8px;--cds-pad-md:16px;--cds-pad-lg:20px;--cds-radius:8px;
--cds-font-size-caption:12.5px;--cds-font-size-body:15px;--cds-font-size-heading:18px;--cds-font-weight-medium:600;
--cds-chart-grid:#e5e9ef;--cds-chart-reference:#7a8594;--cds-text-secondary:#5b6674;
--cds-surface-popover:#fff;--cds-border:#d9dee5;--cds-shadow-popover:0 2px 8px rgba(0,0,0,.12)}
html{background:#f5f7fa}
body{margin:0;padding:24px 16px 48px;font-family:var(--font-anthropic-sans);font-size:var(--cds-font-size-body);color:var(--color-fg)}
"""
SHIM = """
const __DATA = %s;
const dash = {
  colors: ['#2F6DB5', '#D9822B'],
  data: (id) => (__DATA[id] ? {status: 'ok', data: __DATA[id]} : {status: 'error', data: []}),
  _fns: {},
  draw(name, fn) { this._fns[name] = fn; this._run(name); },
  _run(name) { document.querySelectorAll('[data-draw="' + name + '"]').forEach(fn => this._fns[name](fn)); },
};
"""
tpl = TPL.read_text(encoding="utf-8")
head, script = tpl.split("<script>", 1)
script = script.rsplit("</script>", 1)[0]
# os gráficos precisam ser redesenhados se a largura mudar
script += "\nlet __t; addEventListener('resize', () => { clearTimeout(__t); __t = setTimeout(() => ['chart_r','chart_pf','spark'].forEach(n => dash._run(n)), 150); });\n"
inline = SHIM_AND_SCRIPT = f"""
{SHIM % json.dumps(data, ensure_ascii=False).replace("</", "<\\/")}
{script}
"""
digest = base64.b64encode(hashlib.sha256(inline.encode("utf-8")).digest()).decode()
# política de segurança: sem scripts externos, só o d3 local e este bloco (por hash)
CSP = ("default-src 'none'; script-src 'self' 'sha256-" + digest + "'; style-src 'unsafe-inline'; "
       "img-src data:; connect-src 'none'; base-uri 'none'; form-action 'none'")
page = f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta name="referrer" content="no-referrer">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Proibição das bets: o que os dados mostram até novembro de 2026</title>
<meta name="description" content="Análise com dados públicos do Banco Central e do IBGE sobre o efeito da proibição das bets (MP 1.394/2026).">
<style>{CSS}</style>
<script src="vendor/d3.v7.9.2.min.js"></script>
</head><body>
{head}
<script>{inline}</script>
</body></html>"""
OUT.write_text(page, encoding="utf-8")
print(f"{OUT} ({len(page)//1024} KB)")
