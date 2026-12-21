# OpenPEData samples

Test projects for [OpenPEData](https://github.com/factorybyte64/OpenPEData).

- `<name>.zap21` / `.zal21` or a project folder: a TIA Portal project or library.
- `<name>_truth/`: the values TIA Portal Openness reports for it, used as expected results.
- `step7/`: STEP 7 V5 projects.
- `samples.json`: the list of all samples.

Each release holds the samples as `OpenPEData-samples-<version>.zip` with its SHA-256. OpenPEData names the
version it is tested with in `samples.lock.json` and loads it with `eng/Get-Samples.ps1`.

The projects contain material that TIA Portal and STEP 7 add to every project and that belongs to Siemens AG; see `NOTICE`.
