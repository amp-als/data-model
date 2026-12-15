# AMPALS-514: GEO/SRA bulk RNA-seq audit

**Audit date:** 2026-12-12  
**Question:** whether GEO/SRA records presented in the portal as bulk RNA-seq accurately convey their biological resolution and input material. Upstream `bulk` labels can refer only to a multiplexed sequencing run and are misleading when surfaced as a portal modality.

## Method and interpretation

For each GEO accession, I reviewed the GEO series record (title, overall design, sample metadata, and linked PMID) and the linked publication/abstract. I also rechecked the files actually included in each Synapse Dataset. A **bulk-library** call below means that each sequencing library is an aggregate RNA library, not one library per cell/nucleus. That technical fact is distinct from the **portal-facing modality**: a FACS-enriched population of nuclei must be represented as *sorted-nuclei RNA-seq*, not as whole-tissue bulk RNA-seq. Portal labels must describe the files included in the portal Dataset, rather than every modality present in the parent GEO accession.

## Results: portal records

| Accession | Portal dataset | Evidence reviewed | Classification | Recommendation |
| --- | --- | --- | --- | --- |
| [GSE116622](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE116622) | `syn67729513` | GEO describes differential-splicing/RNA-seq analyses of postmortem ALS/FTD brains; sample sources include cerebellum. Publication: Fagegaltier *et al.*, eLife (2018), PMID [30003873](https://pubmed.ncbi.nlm.nih.gov/30003873/). | **True bulk RNA-seq of tissue.** | Retain as bulk RNA-seq. No single-cell correction. |
| [GSE124439](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE124439) | `syn67737779` | GEO specifies RNA-seq of ALS and neurologically normal samples; sample sources are frontal and motor cortex. Publication: Tam *et al.*, Cell Reports (2019), PMID [31665631](https://pubmed.ncbi.nlm.nih.gov/31665631/). | **True bulk RNA-seq of tissue.** | Retain as bulk RNA-seq. No single-cell correction. |
| [GSE153960](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE153960) | `syn67733559` | GEO says the release contains postmortem RNA-seq from the NYGC ALS Consortium (1,606 samples); the paper describes RNA-seq of human brain samples. Publication: Prudencio *et al.*, JCI (2020), PMID [32790644](https://pubmed.ncbi.nlm.nih.gov/32790644/). | **True bulk RNA-seq of tissue.** | Retain as bulk RNA-seq. No single-cell correction. |
| [GSE219278](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE219278) | `syn67743547` | GEO explicitly calls this “bulk RNA-seq”; its samples are FACS/FANS-isolated neuronal, oligodendrocyte-lineage, or other-glial **nuclei**. Linked publication: Li *et al.*, Nature Communications (2023), PMID [37714849](https://pubmed.ncbi.nlm.nih.gov/37714849/). | **Sorted-nuclei RNA-seq** (bulk libraries), not whole-tissue bulk and not snRNA-seq. | The current portal title “(bulk RNA-seq)” is misleading. Rename/reclassify it as sorted-nuclei RNA-seq and prevent it from appearing in a whole-tissue bulk filter. Do not relabel it `snRNA-seq`. |
| [GSE126542](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE126542) | `syn67754663` | GEO says neuronal nuclei were enriched by subcellular fractionation and FACS; samples are NeuN+/TDP-43+/- nuclei, with a small unsorted component. Publication: Liu *et al.*, Cell Reports (2019), PMID [31042469](https://pubmed.ncbi.nlm.nih.gov/31042469/). | **Sorted-nuclei RNA-seq** (bulk libraries), not whole-tissue bulk and not snRNA-seq. | Reclassify/display it as sorted-nuclei RNA-seq, rather than generic/bulk RNA-seq; do not mark it as single-cell. |

| [GSE163122](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE163122) | `syn67719824` | The GEO series includes both bulk RNA-seq of NEUN+/OLIG2+ nuclei and snRNA-seq of the NEUN-/OLIG2- fraction. However, recheck of the **141 files in `syn67719824`** found 132 annotated `RNA-seq`/`bulk`/`sorted nuclei` files and 9 supporting files with no modality annotation—no snRNA-seq files. Publication: Gerrits *et al.*, Nature Neuroscience (2022), PMID [35879464](https://pubmed.ncbi.nlm.nih.gov/35879464/). | **Sorted-nuclei RNA-seq** (bulk libraries) for the portal Dataset. The parent GEO series is mixed, but this Synapse Dataset does not contain its snRNA-seq component. | Rename/reclassify the portal Dataset as sorted-nuclei RNA-seq; do not label this Dataset snRNA-seq or mixed modality unless corresponding snRNA-seq files are added. |
| [SRP413231](https://www.ncbi.nlm.nih.gov/bioproject/PRJNA912644) | `syn68932658` | Recheck of all nine deposited runs (`SRR22750383`–`SRR22750391`) shows paired-end total-RNA libraries from HEK293T cell culture, with an inverse-rRNA library preparation. The associated paper includes a separate single-cell CRISPR/Cas9 perturbation screen, but that is not what these deposited runs contain (Barmada *et al.*, Molecular Cell 2023, PMID [36634675](https://pubmed.ncbi.nlm.nih.gov/36634675/)). | **True bulk RNA-seq of HEK293T cell culture.** It is not single-cell data and is not whole tissue. | Retain `RNA-seq` and set dataset-level `dataSubtype: bulk` to match the file annotations; retain the cell-culture/HEK293T context. |

### Scope exclusions supplied with the task

`GSE219278`, `GSE126542`, `GSE163122`, and `SRP413231` were excluded from the whole-tissue project review, but they are still relevant to portal accuracy. The first three portal Datasets contain sorted-nuclei bulk libraries and must not be displayed or faceted as whole-tissue bulk or snRNA-seq. Although parent series `GSE163122` is mixed, `syn67719824` contains only its sorted-nuclei bulk component. `SRP413231` is bulk HEK293T cell-culture RNA-seq, not the single-cell screen discussed in its publication. These distinctions must be made visible in portal annotations.

## Portal representation changes identified

The current portal templates use `assay: RNA-seq` for `syn67743547`, `syn67754663`, and `syn67719824`; the model describes that value as “Bulk RNA sequencing.” Although `biospecimenSubtype: sorted nuclei` is present, it does not resolve the misleading bulk interpretation in the dataset title/facet.

1. **`syn67743547` / GSE219278:** replace the portal-facing “bulk RNA-seq” label/title with **sorted-nuclei RNA-seq**; retain the FANS cell-population details.
2. **`syn67754663` / GSE126542:** represent as **sorted-neuronal-nuclei RNA-seq** and retain the NeuN/TDP-43 sorting strata.
3. **`syn67719824` / GSE163122:** represent the existing portal Dataset as **sorted-nuclei RNA-seq**. Add a separate snRNA-seq Dataset only if the NEUN-/OLIG2- snRNA-seq files are ingested.
4. **Facets/search:** do not include any of the above in a whole-tissue bulk RNA-seq result set solely because the upstream SRA/GEO run subtype is `bulk`.

## SuperSeries checks

### GSE137810

`GSE137810` contains six listed SubSeries:

* Already represented in the portal audit above: `GSE116622`, `GSE124439`, and `GSE153960` — all are true bulk tissue RNA-seq.
* Newer SubSeries associated with PMID [40067829](https://pubmed.ncbi.nlm.nih.gov/40067829/):
  * `GSE272624` — postmortem cortex; GEO calls it transcriptomic analysis of postmortem cortex. **True bulk tissue RNA-seq.**
  * `GSE272626` — postmortem spinal cord; GEO calls it transcriptomic analysis of postmortem spinal cord. **True bulk tissue RNA-seq.**
  * `GSE308462` — postmortem cortex; GEO calls it high-throughput RNA-seq of ALS samples. **True bulk RNA-seq**, but its public sample table contains several tissue sources (and CSF records), so any ingestion should subset or annotate by biospecimen rather than treat the accession as one homogeneous cortex cohort.

These three are not single-cell datasets. They need duplicate/participant accounting before they are added or counted with the existing NYGC records.

#### Public GEO subject-ID overlap for the three newer SubSeries

The GEO series-matrix `subject id` fields give the following (excluding `NA`):

| Dataset | Unique subject IDs |
| --- | ---: |
| GSE272624 | 177 |
| GSE272626 | 166 |
| GSE308462 | 159 |
| Union across these three | **291** |

Pairwise overlaps are 122 (`GSE272624`/`GSE272626`), 78 (`GSE272624`/`GSE308462`), and 68 (`GSE272626`/`GSE308462`); 57 IDs occur in all three. `GSE153960` does not expose per-sample subject IDs in its public GEO SOFT record (its metadata are available on request), so the overlap between it and these series cannot be established from public GEO metadata alone. Obtain the NYGC Consortium sample manifest before deriving a combined unique-participant count.

### GSE122650

Its three SubSeries are:

* `GSE122647`: shRNA knockdown in SH-SY5Y cells — exclude; it is not a whole-tissue study.
* `GSE122648`: TARDBP eCLIP in SH-SY5Y cells — exclude; it is not bulk RNA-seq of tissue.
* `GSE122649`: RNA-seq of sporadic ALS and control motor-cortex samples — **true bulk tissue RNA-seq** and the only SubSeries relevant to this scope.

## Conclusion

`GSE116622`, `GSE124439`, and `GSE153960` are accurately represented as whole-tissue bulk RNA-seq. The portal representation was misleading for `GSE219278`, `GSE126542`, and `syn67719824` because the latter three contain sorted-nuclei bulk libraries, not whole-tissue bulk or single-nucleus libraries. The correction is to distinguish **whole-tissue bulk RNA-seq**, **sorted-nuclei RNA-seq**, and (when files are actually included) **snRNA-seq** in portal-facing metadata and facets—not to treat every upstream SRA/GEO label or parent-series modality as the portal Dataset modality.
