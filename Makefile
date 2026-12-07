FIGS = figures/fig_motivation.pdf figures/fig_rq1_cold.pdf figures/fig_rq1_switch.pdf figures/fig_rq2_slo.pdf figures/fig_rq2_ttft_lending.pdf figures/fig_rq3_ablation.pdf figures/fig_rq4_tpot.pdf figures/fig_rq4_flash_sweep.pdf figures/fig_rq4_footprint.pdf

all: main.pdf

figures: $(FIGS)

$(FIGS): scripts/plot_figures.py data/results.json
	python scripts/plot_figures.py

main.pdf: main.tex sections/*.tex refs.bib $(FIGS)
	pdflatex -interaction=nonstopmode main.tex
	bibtex main
	pdflatex -interaction=nonstopmode main.tex
	pdflatex -interaction=nonstopmode main.tex

check:
	python scripts/check_style.py

clean:
	rm -f main.aux main.bbl main.blg main.log main.out main.toc main.pdf

.PHONY: all figures check clean
