# appred
Snakemake pipeline to perform consensus antimicrobial prediction on a set of proteins in fasta format using three tools based on machine learning.
## Usage
Put the target files in the directory samples as a fasta file with the extension ".faa" and run:

`snakemake -s workflow/Snakefile --use-conda -j <cores>`

The results for each input file are written to `results/<sample>.csv`, together
with a pair plot of the individual scores.
## Requirements
- Conda (or Mamba)
- Snakemake, with pandas, seaborn and scipy available in the environment it runs from

Everything else is installed by Snakemake from `workflow/envs` when run with
`--use-conda`:
- [Ampep](https://github.com/tlawrence3/amPEPpy)
- [AmpGram](https://github.com/michbur/AmpGram)
- [AMP scanner v2](https://github.com/dan-veltri/amp-scanner-v2)

The AMP Scanner v2 model (`020419_FULL_MODEL.h5`, GPLv3, by Dan Veltri) is not
redistributed here. The pipeline downloads it into `resources/` from the
[AMP Scanner v2 repository](https://github.com/dan-veltri/amp-scanner-v2); point
it at a local copy instead with `--config ampscan_model=<path>`. The model was
saved with Keras 2, so it is loaded through the `tf-keras` compatibility
package; the predictions are identical to the ones in `results/candidates.csv`.

The AmpGram environment installs R and the tidyverse, but `AmpGram` and
`AmpGramModel` themselves are not on CRAN and have to be installed from GitHub:

```r
devtools::install_github("michbur/AmpGram")
devtools::install_github("michbur/AmpGramModel")
```
## Model references
- *Burdukiewicz, M. et al. Proteomic Screening for Prediction and Design of Antimicrobial Peptides with AmpGram. Int J Mol Sci 21, 4310 (2020).*
- *Lawrence, T. J. et al. amPEPpy 1.0: A portable and accurate antimicrobial peptide prediction tool. Bioinformatics btaa917- (2020) doi:10.1093/bioinformatics/btaa917.*
- *Daniel Veltri, Uday Kamath, Amarda Shehu, Deep learning improves antimicrobial peptide recognition, Bioinformatics, Volume 34, Issue 16, 15 August 2018, Pages 2740–2747, https://doi.org/10.1093/bioinformatics/bty179*