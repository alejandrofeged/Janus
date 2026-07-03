# Release + archival checklist (GitHub -> Zenodo)

1. Create a GitHub repo named `janus-validator` and push this project.
   Replace USERNAME in CITATION.cff (repository-code) with your GitHub handle.
2. Log in to https://zenodo.org with your GitHub account.
3. In Zenodo -> Account -> GitHub, flip the switch ON for `janus-validator`.
   (Zenodo now watches the repo for releases.)
4. Back on GitHub: Releases -> Draft a new release -> tag `v0.1.0` -> Publish.
5. Zenodo automatically archives that release and mints a DOI within a minute.
   Copy the DOI (form: 10.5281/zenodo.XXXXXXX).
6. Paste into the manuscript "Data and code availability" section:
   - Repository: https://github.com/USERNAME/janus-validator
   - Archived release: https://doi.org/10.5281/zenodo.XXXXXXX
7. Add the version DOI to CITATION.cff (optional) and re-tag if you wish.

Note: the .zenodo.json in this repo pre-fills Zenodo's metadata at archive time,
so title, author, ORCID, license, and keywords are set automatically.
