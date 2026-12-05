FIGURES := figures/fig_rq2_cold_act.pdf figures/fig_rq1_slo.pdf figures/fig_rq4_rq5_perf.pdf figures/fig_rq3_ablation.pdf

all: main.pdf

figures: $(FIGURES)

$(FIGURES): scripts/plot_figures.py
	python scripts/plot_figures.py

main.pdf: main.tex refs.bib usenix-2020-09.sty $(wildcard sections/*.tex) $(FIGURES)
	pdflatex -interaction=nonstopmode main.tex
	bibtex main
	pdflatex -interaction=nonstopmode main.tex
	pdflatex -interaction=nonstopmode main.tex

clean:
	rm -f main.aux main.bbl main.blg main.log main.out main.pdf

.PHONY: all figures clean
