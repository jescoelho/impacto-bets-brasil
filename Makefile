PY = python3 -I
RAW = data/raw
OUT = resultados/out
PUB = resultados/pub

.PHONY: all fetch analyze publish site clean
all: fetch analyze publish

fetch:      ## baixa as séries públicas (BC e IBGE)
	$(PY) src/fetch.py $(RAW)
	$(PY) src/fetch_cnae.py $(RAW)

analyze:    ## roda a análise e grava resultados em resultados/out
	$(PY) src/analysis.py $(RAW) $(OUT)

publish:    ## gera as tabelas finais usadas na página-resumo
	$(PY) src/prep_pub.py $(OUT) $(PUB) src/analysis.py

site:       ## gera a página estática docs/index.html (GitHub Pages)
	$(PY) src/build_site.py $(PUB) src/site/template.html docs/index.html

clean:
	rm -rf $(OUT)/* $(PUB)/*
