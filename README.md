# DNSSEC Under Interference: A Large-Scale Study of DNS Record Dropping

This repository contains the **artifact** for the paper:

- **Title**: DNSSEC Under Interference: A Large-Scale Study of DNS Record Dropping  
- **Authors**: [Hyeonmin Lee (Hanyang University)](https://hyeonmin-lee.com/), Shumon Huque (Salesforce), and [Yixin Sun (University of Virginia)](https://www.cs.virginia.edu/~ys3kz/)

- **Venue**: Network and Distributed System Security Symposium (NDSS 2027)

The artifact provides Jupyter notebooks and datasets for reproducing the analyses in the paper.
Run the notebooks from the repository root; all data paths are relative to that directory.

## 1. Artifact Overview
- **Required tools**: Jupyter Notebook, Python 3  
- **Dataset format**: JSON, PKL (pickle), CSV  
- **Dataset size**: about 6.5GB  


### 1.1. Downloading the artifact
Please download this repository into a separate directory. For example:
1. Create a directory (e.g., `dns_dropping_artifact/`).  
2. Download the repository (.zip archive) into that directory.  
3. Unzip the zip archive to extract the repository files.  

After that, please follow the instructions below to set up the environment and run the notebooks.

### 1.2. Running the artifact

From the artifact directory, install the dependencies and start Jupyter:

```bash
python3 -m venv venv
source venv/bin/activate
pip install . jupyter
jupyter notebook
```

The notebooks expect the three DNS JSON datasets in `output/`. If they are not already present, request them from the first author, Hyeonmin Lee, as described in Section 2.1. The full execution order is in Section 4 of this README: local and public analysis first, then AS/localized and robustness analysis. DoH and query-path analysis have independent inputs.

### 1.3. Repository structure
```
|- analysis_local.ipynb   # For local resolver analysis
|- analysis_public.ipynb   # For public resolver analysis
|- analysis_as_exit.ipynb   # For AS-level and localized interference analysis
|- analysis_doh.ipynb   # For public DoH resolver analysis (mitigation)
|- analysis_robustness.ipynb   # non-response bounds and baseline sensitivity
|- analysis_query_paths.ipynb   # historical AS paths and network characterization
|- config.py 
|- country_codes.py
|- asn_mapper.py   # Generate IP-ASN mapping
|- routing-data/
|  |- generate_asn_map.py   # Generate IP-ASN mapping
|  |- generate_pubdns_ips.py   # Map public DNS services to outbound resolver IPs
|  |- googledns_ip_list.txt   # Google DNS resolvers’ official IP address range
|  |- bgp-path-analysis/
|     |- local/   # Historical local-resolver path observations and coverage
|     |- public/   # Historical public-resolver path observations and coverage
|     |- inference/   # BGPy inferred paths and validation
|     |- metadata/   # Historical PeeringDB and CAIDA AS-to-organization snapshots
|- ripe-atlas/   # Preprocessed RIPE Atlas data
|  |- pub_resolver_mapper.py 
|  |- ripe_a_local.pkl
|  |- ripe_dnskey_local.pkl
|  |- ripe_tlsa_local.pkl
|  |- ripe_a_brk_rrsig_local.pkl
|  |- ripe_a_google.pkl
|- output/
|  |- loc_resolver_merged_log.json (available upon request)   # Raw DNS dataset
|  |- pub_resolver_merged_log.json (available upon request)   # Raw DNS dataset
|  |- doh_resolver_merged_log.json (available upon request)   # Raw DNS dataset
|  |- resolver_asn_map.json    # Precomputed IP-ASN mapping
|  |- other intermediary files   # Generated while running the notebooks
```
---

## 2. Dataset

### 2.1. DNS dataset
We provide three raw datasets containing collected DNS records in JSON format:

- **loc_resolver_merged_log.json**  
  Each line contains:
  - Exit node information  
  - DNS messages (or error messages) collected using the exit node’s *default resolver*  
  - The `"target_resolver_ip"` key indicates the default resolver(s) used, with nested results for A/DNSKEY/TLSA/HTTPS queries.  

- **pub_resolver_merged_log.json**  
  Each line contains:
  - Exit node information (IP address, city/country, scan date)  
  - DNS messages (or error messages if DNS lookup fails)  
  - Results are grouped by target resolver IP, with scan results for four record types: **A, DNSKEY, TLSA, HTTPS** (including cd/do bit usage and raw DNS responses). 
    - Target public resolvers: Google, Cloudflare, OpenDNS, Level3, Neustar, Verisign, Yandex

- **doh_resolver_merged_log.json**  
  Each line contains:
  - Exit node information  
  - DNS messages (or error messages if DNS lookup fails)  
  - Results are grouped by target resolver name, with scan results for four record types: **A, DNSKEY, TLSA, HTTPS** (including cd/do bit usage and raw DNS responses). 
    - Target public DoH resolvers: Google, Cloudflare

The three raw DNS datasets (about 6GB) are available upon request. Please contact the first author, [Hyeonmin Lee](https://hyeonmin-lee.com/), to obtain them, then place the files in `output/` before executing the local, public, or DoH analysis.

### 2.2. RIPE Atlas dataset
We provide preprocessed measurement data obtained using RIPE Atlas.  
The preprocessing step converts the raw JSON results into dataframes suitable for analysis with the Python Pandas package.
The measurements are provided as preprocessed pickle files.

The preprocessed measurement data are stored in pickle format:
- `ripe_a_local.pkl`: A record measurements using probe’s default resolvers  
- `ripe_dnskey_local.pkl`: DNSKEY measurements using default resolvers  
- `ripe_tlsa_local.pkl`: TLSA measurements using default resolvers  
- `ripe_a_brk_rrsig_local.pkl`: A record measurements against domains with intentionally broken RRSIGs (default resolvers)  
- `ripe_a_google.pkl`: A record measurements using Google Public DNS (8.8.8.8) 

These preprocessed datasets are used for the local resolver analysis.


### 2.3. ASN Data
As described in our paper (in Section III-C), we utilize CAIDA’s AS datasets:

- RouteViews Prefix to AS Mappings Dataset ([https://www.caida.org/catalog/datasets/routeviews-prefix2as/](https://www.caida.org/catalog/datasets/routeviews-prefix2as/))  
- Inferred AS to Organization Mapping Dataset ([https://www.caida.org/catalog/datasets/as-organizations/](https://www.caida.org/catalog/datasets/as-organizations/))  

We infer the ASN and organization of each exit node and resolver’s outbound IP address based on these datasets.  
This process is implemented in `asn_mapper.py` and `routing-data/generate_asn_map.py`, which produce the mapping file `resolver_asn_map.json`.  

For convenience, we provide the pre-generated mapping file at `output/resolver_asn_map.json`, **so you do not need to regenerate it unless desired.**  

If you prefer to build the mapping from scratch (`resolver_asn_map.json`):  
1. Download the RouteViews Prefix dataset and the Inferred AS-to-Organization Mapping dataset for the period **2024-10-25 to 2025-09-18**.  
2. Place the downloaded data into the `routing-data/caida/` directory.
3. Run the generator script (e.g., python3 routing-data/generate_asn_map.py)


### 2.4. Public resolver and their outbound IP address mapping
We classify each resolver’s outbound IP address (observed from our authoritative nameserver) to its corresponding public DNS service, using the associated ASNs.

As described in our paper (in Section III-C):
- Google DNS: we use the officially published IP address ranges ([https://developers.google.com/speed/public-dns/faq](https://developers.google.com/speed/public-dns/faq)), stored in `routing-data/googledns_ip_list.txt`.
- Other DNS services: we precompute the ASNs associated with each service and use them for classification.

The script `routing-data/generate_pubdns_ips.py`is used for this purpose.

---

## 3. Prerequisites
### 3.1. Jupyter Notebook environment
The analysis scripts are provided in Jupyter Notebook (`.ipynb`) format.
You will need an environment capable of running Jupyter Notebooks.

Options include:
- Local installation (recommended): Install Jupyter ([https://docs.jupyter.org/en/latest/install.html](https://docs.jupyter.org/en/latest/install.html))
- Online environment: e.g., CoLab ([https://colab.research.google.com/](https://colab.research.google.com/))

We recommend using a local installation with a virtual environment. For example, you can create a virtual environment using `venv` ([https://docs.python.org/3/library/venv.html](https://docs.python.org/3/library/venv.html)) and then install Jupyter:
```bash
python3 -m venv venv
source venv/bin/activate
pip3 install jupyter
```

### 3.2. Python dependencies
The following Python packages are required:
```
pandas matplotlib numpy dnspython pycountry pycountry-convert seaborn
```
You can install them manually, or simply run:
```bash
pip3 install .
```
which uses `setup.py` to install all dependencies.

---

## 4. Reproducing the Numbers, Figures, and Tables in the Paper

Start Jupyter from the repository root and execute each notebook from top to bottom with a fresh kernel. Use this order:

1. `analysis_local.ipynb` and `analysis_public.ipynb` (the public notebook can run independently; its optional vantage-point overlap cell requires the local output).
2. `analysis_as_exit.ipynb`, after both notebooks in step 1.
3. `analysis_robustness.ipynb`, after the local notebook.
4. `analysis_doh.ipynb` and `analysis_query_paths.ipynb` have separate inputs and do not depend on steps 1-3. Query-path metadata requirements are described in Section 4.6 of this README below.

| Paper result | Notebook / analysis |
| --- | --- |
| Table I; Section IV vantage-point counts | Local and public dataset overview; public overlap cell |
| Figure 2; Tables XI and XV; Section V-A AS consistency | `analysis_local.ipynb` |
| Figure 3; Tables II, III, X and XIV | `analysis_public.ipynb` |
| Figure 4; Tables IV and V | `analysis_as_exit.ipynb`, AS-associated analysis |
| Tables VII and XVIII; Section VI-B2 | `analysis_as_exit.ipynb`, updated localized analysis |
| Tables XII and XIII; Appendix B1-B2 | `analysis_robustness.ipynb` |
| Tables XVI and XVII; Section VI-A3-2 and Appendix D | `analysis_query_paths.ipynb` |
| Table IX; Section VIII | `analysis_doh.ipynb` |

This mapping covers the automated measurement analyses supplied here. The resolver-software and email-software experiments (Tables VI and VIII) are not automated by these notebooks. A reproduction cell for Figure 5 is not included.

This requires an environment capable of running Jupyter Notebook files.  
For example, if you run Jupyter locally (e.g., `jupyter notebook`), you can open each `.ipynb` file in the notebook interface.

### 4.1. Local resolver analysis

To reproduce the results for local resolvers (Sections IV and V-A), open `analysis_local.ipynb` and execute each cell.

- This notebook reads the `loc_resolver_merged_log.json` dataset.  
- The cells corresponding to specific sections, tables, and figures are grouped together and annotated with titles/comments, so it is clear which cell produces which result.  
- Running these cells will generate the corresponding numbers, tables, and figures.  

In addition, some cells will produce intermediate outputs that are required for the AS-level and localized interference analyses (i.e., `analysis_as_exit.ipynb`). 
These outputs are automatically saved in the `output/` directory, for example:
```
local_resolved_asn_df.pkl
local_by_as_A_cd.csv, local_by_as_A_cd_do.csv, local_by_as_A_do.csv,
local_by_as_DNSKEY_cd.csv, local_by_as_DNSKEY_cd_do.csv, local_by_as_DNSKEY_do.csv,
local_by_as_TLSA_cd.csv, local_by_as_TLSA_cd_do.csv, local_by_as_TLSA_do.csv,
local_by_as_HTTPS_cd.csv, local_by_as_HTTPS_cd_do.csv, local_by_as_HTTPS_do.csv
local_unfiltered_resolved.pkl, local_unfiltered_unresolved.pkl
local_responded_exits.csv
```
Since these intermediate files are necessary for subsequent analyses, **please make sure to execute all cells** in the notebook.


### 4.2. Public resolver analysis
To reproduce the results for public resolvers (Sections IV and V-B), open `analysis_public.ipynb` and execute each cell.

- This notebook reads the `pub_resolver_merged_log.json` dataset.  
- The execution process is the same as for the local resolver analysis.
- This notebook also generates intermediate outputs such as:
```
public_resolved_asn_df.pkl,
by_as_A_cd.csv, by_as_A_cd_do.csv, by_as_A_do.csv,
by_as_DNSKEY_cd.csv, by_as_DNSKEY_cd_do.csv, by_as_DNSKEY_do.csv,
by_as_TLSA_cd.csv, by_as_TLSA_cd_do.csv, by_as_TLSA_do.csv,
by_as_HTTPS_cd.csv, by_as_HTTPS_cd_do.csv, by_as_HTTPS_do.csv

```
Since these intermediate files are necessary for subsequent analyses, **please make sure to execute all cells** in the notebook.


### 4.3. AS-level and localized interference analysis

To reproduce the AS-associated analysis (Section VI-A, directional evidence) and localized interference analysis (Section VI-B2), open `analysis_as_exit.ipynb` and execute each cell. Routing-based AS-path characterization is separate (Section 4.6 of this README).

- This notebook reads the intermediate outputs generated from the local and public resolver analyses.  
- The localized section also reads the provided RIPE Atlas pickles. It compares valid/invalid RRSIG results under DO and CD+DO, excludes intercepted Google controls, and reports the five conditions in Table VII.
- Table XVIII uses **non-exclusive exit-node categories**: one exit can appear in multiple outcome combinations. A timeout or NOTIMP response is not counted as evidence of DNSSEC validation. The expected focused population is 194 exits.
- The outcome table is saved to `output/table_XVIII_localized_outcomes.csv`.

### 4.4. Public DoH resolver analysis
To reproduce the results for public DoH resolvers (Section VIII, Table IX), open `analysis_doh.ipynb` and execute each cell.

- This notebook reads the `doh_resolver_merged_log.json` dataset.  
- The execution process is the same as for the public resolver analysis.


Executing all cells will produce the corresponding figures and tables for these sections.

### 4.5. Local resolver robustness

Run `analysis_robustness.ipynb` after `analysis_local.ipynb`. It reads the two unfiltered local pickle files exported by that notebook.

- **Table XII:** exit-level non-response bounds. With target-delivered exits T, RRSIG-loss exits D, and exclusively non-responding exits U, the bounds are D/(T+U) and (D+U)/(T+U). Mixed responding/non-responding exits are not counted twice. Results are saved to `output/table_XII_nonresponse_bounds.csv`.
- **Table XIII:** reruns the original aggregation without a baseline, with A/CD, and with TLSA/CD. Use the printed exit-level rows for the paper comparison.

### 4.6. Query-path analysis

Run `analysis_query_paths.ipynb` from the repository root. Its first section uses the included files under `routing-data/bgp-path-analysis/`:

- `local/` and `public/`: `path_coverage.csv` and `candidate_paths.csv`.
- `inference/`: `bgpy_inferred_paths.csv` and `bgpy_validation.csv`.

The expected Table XVII totals are **181 targets, 42 historically observed paths, and 139 successful inferred paths**. There are 21 unique paths, of which 16 contain intermediate ASes; the validation file contains 42 exact matches. The notebook saves `output/table_XVII_path_coverage.csv` and `output/query_path_patterns.csv`.

The AS characterization section (Table XVI and network-type summaries) requires the bundled historical metadata snapshots at:

```
routing-data/bgp-path-analysis/metadata/peeringdb_2_dump_2025_04_17.json
routing-data/bgp-path-analysis/metadata/as2org.txt
```

The PeeringDB snapshot is dated April 17, 2025. The CAIDA AS-to-organization file header identifies the April 2025 dataset (`20250401.as-org2info.txt`), created on April 8, 2025. Use these historical files for the paper results.
Table XVII does not depend on metadata. Results are saved to `output/table_XVI_exit_as_characterization.csv` and `output/query_path_as_roles.csv`.

This notebook reproduces aggregation from precomputed path data. Raw BGP RIB collection, BGPy simulation, and the same-AS/cross-AS target-selection pipeline are not rerun by this notebook.
