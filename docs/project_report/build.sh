#!/bin/sh
# Build the report PDFs. Outputs (PDF + aux files) are gitignored.
# final.tex and paper.tex use biblatex+biber; if those are missing (e.g. on the
# cluster's system TeX Live), build from a temp copy that swaps biblatex for plain bibtex.
set -e
cd "$(dirname "$0")"

latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex

for doc in final paper; do
    if kpsewhich biblatex.sty >/dev/null 2>&1 && command -v biber >/dev/null 2>&1; then
        # --output-safechars: older biber (2.17) emits combining accents pdflatex rejects
        latexmk -pdf -interaction=nonstopmode -halt-on-error -e '$biber="biber --output-safechars %O %S"' "$doc.tex"
    else
        echo "biblatex/biber not found: building $doc.tex with bibtex fallback"
        sed -e 's/^\\usepackage\[backend=biber.*\]{biblatex}/\\usepackage[numbers,sort]{natbib}/' \
            -e 's/^\\addbibresource{ref.bib}//' \
            -e 's/^\\printbibliography/\\bibliographystyle{plainnat}\\bibliography{ref}/' \
            "$doc.tex" > "_${doc}_bibtex.tex"
        latexmk -pdf -interaction=nonstopmode -halt-on-error -jobname="$doc" "_${doc}_bibtex.tex"
        rm -f "_${doc}_bibtex.tex"
    fi
done

latexmk -c main.tex final.tex paper.tex >/dev/null 2>&1 || true
