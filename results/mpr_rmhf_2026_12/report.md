# Study mpr_rmhf_2026_12: Run 1A: RobustMultiHelixFinder rewrite (Offline#2242 + trig-config#213) on mpr_TrkDe_80m70p_D0200 vs main

Configurations: `nominal`, `pr`, `pr_oldtc`, `pr_notc`. Nominal reference: `nominal`.

Notes (missing inputs / errors):

- `nominal`: offline/resolution CeM: no offline jobs
- `nominal`: stage CeM: no stage and/or offline jobs
- `nominal`: offline/resolution CeP: no offline jobs
- `nominal`: stage CeP: no stage and/or offline jobs
- `nominal`: offline/resolution FlatEm: no offline jobs
- `nominal`: stage FlatEm: no stage and/or offline jobs
- `nominal`: offline/resolution FlatEp: no offline jobs
- `nominal`: stage FlatEp: no stage and/or offline jobs
- `pr`: offline/resolution CeM: no offline jobs
- `pr`: stage CeM: no stage and/or offline jobs
- `pr`: offline/resolution CeP: no offline jobs
- `pr`: stage CeP: no stage and/or offline jobs
- `pr`: offline/resolution FlatEm: no offline jobs
- `pr`: stage FlatEm: no stage and/or offline jobs
- `pr`: offline/resolution FlatEp: no offline jobs
- `pr`: stage FlatEp: no stage and/or offline jobs
- `pr_oldtc`: offline/resolution CeM: no offline jobs
- `pr_oldtc`: stage CeM: no stage and/or offline jobs
- `pr_oldtc`: offline/resolution CeP: no offline jobs
- `pr_oldtc`: stage CeP: no stage and/or offline jobs
- `pr_oldtc`: offline/resolution FlatEm: no offline jobs
- `pr_oldtc`: stage FlatEm: no stage and/or offline jobs
- `pr_oldtc`: offline/resolution FlatEp: no offline jobs
- `pr_oldtc`: stage FlatEp: no stage and/or offline jobs
- `pr_notc`: offline/resolution CeM: no offline jobs
- `pr_notc`: stage CeM: no stage and/or offline jobs
- `pr_notc`: offline/resolution CeP: no offline jobs
- `pr_notc`: stage CeP: no stage and/or offline jobs
- `pr_notc`: offline/resolution FlatEm: no offline jobs
- `pr_notc`: stage FlatEm: no stage and/or offline jobs
- `pr_notc`: offline/resolution FlatEp: no offline jobs
- `pr_notc`: stage FlatEp: no stage and/or offline jobs

## 1. Takeaway: Offline reconstruction and trigger efficiency

### CeM

Percent of MC-triggerable events ± binomial error; (x%) = fraction of the nominal configuration. Offline: highest-nactive fit of pdg 11 with p > 75 MeV/c, matched to the primary; reconstructable = >= 15 active hits. Trigger rows: each configuration's own re-digitized events (`trig` jobs); 'of those' and 'AND' use the trigger bits of the Offline-job events.

| quantity | nominal | pr | pr_oldtc | pr_notc |
|---|---|---|---|---|
| Offline track found | - | - | - | - |
| Offline reconstructable (>= 15 active hits) | - | - | - | - |
| Offline loose (>= 10 active hits) | - | - | - | - |
| Offline quality (TrkQual-input box cuts) | - | - | - | - |
| trigger mpr_TrkDe_80m70p_D0200 | 14.0 ± 0.3 | 60.9 ± 0.5 (434%) | 61.4 ± 0.5 (438%) | 62.5 ± 0.5 (445%) |
| trigger apr_TrkDe_80m70p_D0200 | 65.5 ± 0.5 | 65.5 ± 0.5 (100%) | 65.5 ± 0.5 (100%) | 65.5 ± 0.5 (100%) |
| trigger cpr_TrkDe_80m70p_D0200 | 60.2 ± 0.5 | 60.2 ± 0.5 (100%) | 60.2 ± 0.5 (100%) | 60.2 ± 0.5 (100%) |
| trigger cpr_TrkDe_80m70p_D0200 OR mpr_TrkDe_80m70p_D0200 | 66.8 ± 0.5 | 74.0 ± 0.4 (111%) | 74.2 ± 0.4 (111%) | 74.3 ± 0.4 (111%) |
| trigger cpr_TrkDe_80m70p_D0200 OR apr_TrkDe_80m70p_D0200 | 74.9 ± 0.4 | 74.9 ± 0.4 (100%) | 74.9 ± 0.4 (100%) | 74.9 ± 0.4 (100%) |
| trigger apr_TrkDe_80m70p_D0200 OR mpr_TrkDe_80m70p_D0200 | 67.1 ± 0.5 | 73.8 ± 0.4 (110%) | 73.9 ± 0.4 (110%) | 74.0 ± 0.4 (110%) |
| mpr_TrkDe_80m70p_D0200, of Offline reconstructable | - | - | - | - |
| apr_TrkDe_80m70p_D0200, of Offline reconstructable | - | - | - | - |
| cpr_TrkDe_80m70p_D0200, of Offline reconstructable | - | - | - | - |
| cpr_TrkDe_80m70p_D0200 OR mpr_TrkDe_80m70p_D0200, of Offline reconstructable | - | - | - | - |
| cpr_TrkDe_80m70p_D0200 OR apr_TrkDe_80m70p_D0200, of Offline reconstructable | - | - | - | - |
| apr_TrkDe_80m70p_D0200 OR mpr_TrkDe_80m70p_D0200, of Offline reconstructable | - | - | - | - |
| **Offline reconstructable AND mpr_TrkDe_80m70p_D0200** | - | - | - | - |
| **Offline reconstructable AND cpr_TrkDe_80m70p_D0200 OR mpr_TrkDe_80m70p_D0200** | - | - | - | - |
| **Offline reconstructable AND cpr_TrkDe_80m70p_D0200 OR apr_TrkDe_80m70p_D0200** | - | - | - | - |
| **Offline reconstructable AND apr_TrkDe_80m70p_D0200 OR mpr_TrkDe_80m70p_D0200** | - | - | - | - |
| events (trigger jobs / Offline jobs) | 9997 / - | 9997 / - | 9997 / - | 9997 / - |


### CeP

Percent of MC-triggerable events ± binomial error; (x%) = fraction of the nominal configuration. Offline: highest-nactive fit of pdg -11 with p > 70 MeV/c, matched to the primary; reconstructable = >= 15 active hits. Trigger rows: each configuration's own re-digitized events (`trig` jobs); 'of those' and 'AND' use the trigger bits of the Offline-job events.

| quantity | nominal | pr | pr_oldtc | pr_notc |
|---|---|---|---|---|
| Offline track found | - | - | - | - |
| Offline reconstructable (>= 15 active hits) | - | - | - | - |
| Offline loose (>= 10 active hits) | - | - | - | - |
| Offline quality (TrkQual-input box cuts) | - | - | - | - |
| trigger mpr_TrkDe_80m70p_D0200 | 10.1 ± 0.3 | 42.7 ± 0.5 (422%) | 43.0 ± 0.5 (426%) | 43.8 ± 0.5 (434%) |
| trigger apr_TrkDe_80m70p_D0200 | 44.6 ± 0.5 | 44.6 ± 0.5 (100%) | 44.6 ± 0.5 (100%) | 44.6 ± 0.5 (100%) |
| trigger cpr_TrkDe_80m70p_D0200 | 40.8 ± 0.5 | 40.8 ± 0.5 (100%) | 40.8 ± 0.5 (100%) | 40.8 ± 0.5 (100%) |
| trigger cpr_TrkDe_80m70p_D0200 OR mpr_TrkDe_80m70p_D0200 | 46.3 ± 0.5 | 55.2 ± 0.5 (119%) | 55.3 ± 0.5 (120%) | 55.5 ± 0.5 (120%) |
| trigger cpr_TrkDe_80m70p_D0200 OR apr_TrkDe_80m70p_D0200 | 55.1 ± 0.5 | 55.1 ± 0.5 (100%) | 55.1 ± 0.5 (100%) | 55.1 ± 0.5 (100%) |
| trigger apr_TrkDe_80m70p_D0200 OR mpr_TrkDe_80m70p_D0200 | 46.5 ± 0.5 | 54.3 ± 0.5 (117%) | 54.4 ± 0.5 (117%) | 54.6 ± 0.5 (117%) |
| mpr_TrkDe_80m70p_D0200, of Offline reconstructable | - | - | - | - |
| apr_TrkDe_80m70p_D0200, of Offline reconstructable | - | - | - | - |
| cpr_TrkDe_80m70p_D0200, of Offline reconstructable | - | - | - | - |
| cpr_TrkDe_80m70p_D0200 OR mpr_TrkDe_80m70p_D0200, of Offline reconstructable | - | - | - | - |
| cpr_TrkDe_80m70p_D0200 OR apr_TrkDe_80m70p_D0200, of Offline reconstructable | - | - | - | - |
| apr_TrkDe_80m70p_D0200 OR mpr_TrkDe_80m70p_D0200, of Offline reconstructable | - | - | - | - |
| **Offline reconstructable AND mpr_TrkDe_80m70p_D0200** | - | - | - | - |
| **Offline reconstructable AND cpr_TrkDe_80m70p_D0200 OR mpr_TrkDe_80m70p_D0200** | - | - | - | - |
| **Offline reconstructable AND cpr_TrkDe_80m70p_D0200 OR apr_TrkDe_80m70p_D0200** | - | - | - | - |
| **Offline reconstructable AND apr_TrkDe_80m70p_D0200 OR mpr_TrkDe_80m70p_D0200** | - | - | - | - |
| events (trigger jobs / Offline jobs) | 9985 / - | 9985 / - | 9985 / - | 9985 / - |


### FlatEm

Percent of MC-triggerable events ± binomial error; (x%) = fraction of the nominal configuration. Offline: highest-nactive fit of pdg 11 with p > 70 MeV/c, matched to the primary; reconstructable = >= 15 active hits. Trigger rows: each configuration's own re-digitized events (`trig` jobs); 'of those' and 'AND' use the trigger bits of the Offline-job events.

| quantity | nominal | pr | pr_oldtc | pr_notc |
|---|---|---|---|---|
| Offline track found | - | - | - | - |
| Offline reconstructable (>= 15 active hits) | - | - | - | - |
| Offline loose (>= 10 active hits) | - | - | - | - |
| Offline quality (TrkQual-input box cuts) | - | - | - | - |
| trigger mpr_TrkDe_80m70p_D0200 | 11.2 ± 0.4 | 51.8 ± 0.6 (464%) | 52.4 ± 0.6 (469%) | 53.2 ± 0.6 (477%) |
| trigger apr_TrkDe_80m70p_D0200 | 53.3 ± 0.6 | 53.3 ± 0.6 (100%) | 53.3 ± 0.6 (100%) | 53.3 ± 0.6 (100%) |
| trigger cpr_TrkDe_80m70p_D0200 | 49.8 ± 0.6 | 49.8 ± 0.6 (100%) | 49.8 ± 0.6 (100%) | 49.8 ± 0.6 (100%) |
| trigger cpr_TrkDe_80m70p_D0200 OR mpr_TrkDe_80m70p_D0200 | 55.3 ± 0.6 | 63.1 ± 0.6 (114%) | 63.3 ± 0.6 (114%) | 63.5 ± 0.6 (115%) |
| trigger cpr_TrkDe_80m70p_D0200 OR apr_TrkDe_80m70p_D0200 | 62.3 ± 0.6 | 62.3 ± 0.6 (100%) | 62.3 ± 0.6 (100%) | 62.3 ± 0.6 (100%) |
| trigger apr_TrkDe_80m70p_D0200 OR mpr_TrkDe_80m70p_D0200 | 54.9 ± 0.6 | 62.0 ± 0.6 (113%) | 62.1 ± 0.6 (113%) | 62.3 ± 0.6 (113%) |
| mpr_TrkDe_80m70p_D0200, of Offline reconstructable | - | - | - | - |
| apr_TrkDe_80m70p_D0200, of Offline reconstructable | - | - | - | - |
| cpr_TrkDe_80m70p_D0200, of Offline reconstructable | - | - | - | - |
| cpr_TrkDe_80m70p_D0200 OR mpr_TrkDe_80m70p_D0200, of Offline reconstructable | - | - | - | - |
| cpr_TrkDe_80m70p_D0200 OR apr_TrkDe_80m70p_D0200, of Offline reconstructable | - | - | - | - |
| apr_TrkDe_80m70p_D0200 OR mpr_TrkDe_80m70p_D0200, of Offline reconstructable | - | - | - | - |
| **Offline reconstructable AND mpr_TrkDe_80m70p_D0200** | - | - | - | - |
| **Offline reconstructable AND cpr_TrkDe_80m70p_D0200 OR mpr_TrkDe_80m70p_D0200** | - | - | - | - |
| **Offline reconstructable AND cpr_TrkDe_80m70p_D0200 OR apr_TrkDe_80m70p_D0200** | - | - | - | - |
| **Offline reconstructable AND apr_TrkDe_80m70p_D0200 OR mpr_TrkDe_80m70p_D0200** | - | - | - | - |
| events (trigger jobs / Offline jobs) | 7476 / - | 7476 / - | 7476 / - | 7476 / - |


Trigger efficiency mpr_TrkDe_80m70p_D0200 of FlatEm vs `p` (percent ± binomial error; n = events per bin in nominal):

| p | n | nominal | pr | pr_oldtc | pr_notc |
|---|---|---|---|---|---|
| 70-75 | 140 | 0.0 ± 0.7 | 0.0 ± 0.7 | 0.0 ± 0.7 | 0.0 ± 0.7 |
| 75-80 | 304 | 0.0 ± 0.3 | 0.3 ± 0.3 | 0.3 ± 0.3 | 0.7 ± 0.5 |
| 80-85 | 530 | 4.9 ± 0.9 | 28.3 ± 2.0 | 28.5 ± 2.0 | 29.1 ± 2.0 |
| 85-90 | 693 | 6.9 ± 1.0 | 36.5 ± 1.8 | 36.7 ± 1.8 | 37.1 ± 1.8 |
| 90-95 | 842 | 11.8 ± 1.1 | 48.3 ± 1.7 | 49.0 ± 1.7 | 49.8 ± 1.7 |
| 95-100 | 908 | 13.4 ± 1.1 | 55.8 ± 1.6 | 55.9 ± 1.6 | 57.5 ± 1.6 |
| 100-105 | 953 | 13.3 ± 1.1 | 62.0 ± 1.6 | 63.0 ± 1.6 | 63.9 ± 1.6 |
| 105-110 | 989 | 14.9 ± 1.1 | 71.1 ± 1.4 | 71.8 ± 1.4 | 73.1 ± 1.4 |
| 110-115 | 990 | 16.7 ± 1.2 | 73.8 ± 1.4 | 74.6 ± 1.4 | 75.8 ± 1.4 |
| 115-120 | 739 | 13.7 ± 1.3 | 71.9 ± 1.7 | 72.9 ± 1.6 | 73.6 ± 1.6 |

Trigger efficiency cpr_TrkDe_80m70p_D0200 OR mpr_TrkDe_80m70p_D0200 of FlatEm vs `p` (percent ± binomial error; n = events per bin in nominal):

| p | n | nominal | pr | pr_oldtc | pr_notc |
|---|---|---|---|---|---|
| 70-75 | 140 | 0.0 ± 0.7 | 0.0 ± 0.7 | 0.0 ± 0.7 | 0.0 ± 0.7 |
| 75-80 | 304 | 1.3 ± 0.7 | 1.6 ± 0.7 | 1.6 ± 0.7 | 2.0 ± 0.8 |
| 80-85 | 530 | 29.6 ± 2.0 | 39.2 ± 2.1 | 39.2 ± 2.1 | 39.4 ± 2.1 |
| 85-90 | 693 | 38.2 ± 1.8 | 50.4 ± 1.9 | 50.4 ± 1.9 | 50.5 ± 1.9 |
| 90-95 | 842 | 52.7 ± 1.7 | 62.8 ± 1.7 | 63.1 ± 1.7 | 63.2 ± 1.7 |
| 95-100 | 908 | 61.9 ± 1.6 | 70.0 ± 1.5 | 70.2 ± 1.5 | 70.5 ± 1.5 |
| 100-105 | 953 | 69.8 ± 1.5 | 77.0 ± 1.4 | 77.2 ± 1.4 | 77.3 ± 1.4 |
| 105-110 | 989 | 74.2 ± 1.4 | 82.7 ± 1.2 | 83.1 ± 1.2 | 83.2 ± 1.2 |
| 110-115 | 990 | 76.0 ± 1.4 | 84.2 ± 1.2 | 84.6 ± 1.1 | 84.6 ± 1.1 |
| 115-120 | 739 | 75.0 ± 1.6 | 82.3 ± 1.4 | 82.4 ± 1.4 | 82.4 ± 1.4 |

Events outside all `p` bins: nominal 388, pr 388, pr_oldtc 388, pr_notc 388.

Trigger efficiency mpr_TrkDe_80m70p_D0200 of FlatEm vs `nsh` (percent ± binomial error; n = events per bin in nominal):

| nsh | n | nominal | pr | pr_oldtc | pr_notc |
|---|---|---|---|---|---|
| 0-10 | 333 | 0.0 ± 0.3 | 0.0 ± 0.3 | 0.0 ± 0.3 | 0.0 ± 0.3 |
| 10-13 | 215 | 0.0 ± 0.5 | 0.0 ± 0.5 | 0.0 ± 0.5 | 0.0 ± 0.5 |
| 13-16 | 313 | 0.0 ± 0.3 | 0.0 ± 0.3 | 0.0 ± 0.3 | 0.0 ± 0.3 |
| 16-20 | 755 | 0.1 ± 0.1 | 2.5 ± 0.6 | 2.6 ± 0.6 | 2.8 ± 0.6 |
| 20-25 | 934 | 1.4 ± 0.4 | 21.0 ± 1.3 | 21.1 ± 1.3 | 21.5 ± 1.3 |
| 25-30 | 880 | 4.9 ± 0.7 | 49.4 ± 1.7 | 50.0 ± 1.7 | 51.4 ± 1.7 |
| 30-40 | 1618 | 11.8 ± 0.8 | 74.0 ± 1.1 | 74.5 ± 1.1 | 75.9 ± 1.1 |
| 40-60 | 2023 | 23.4 ± 0.9 | 86.3 ± 0.8 | 87.4 ± 0.7 | 88.6 ± 0.7 |
| 60-1000 | 405 | 27.9 ± 2.2 | 69.4 ± 2.3 | 69.9 ± 2.3 | 70.4 ± 2.3 |

Trigger efficiency cpr_TrkDe_80m70p_D0200 OR mpr_TrkDe_80m70p_D0200 of FlatEm vs `nsh` (percent ± binomial error; n = events per bin in nominal):

| nsh | n | nominal | pr | pr_oldtc | pr_notc |
|---|---|---|---|---|---|
| 0-10 | 333 | 0.0 ± 0.3 | 0.0 ± 0.3 | 0.0 ± 0.3 | 0.0 ± 0.3 |
| 10-13 | 215 | 0.9 ± 0.7 | 0.9 ± 0.7 | 0.9 ± 0.7 | 0.9 ± 0.7 |
| 13-16 | 313 | 6.1 ± 1.3 | 6.1 ± 1.3 | 6.1 ± 1.3 | 6.1 ± 1.3 |
| 16-20 | 755 | 15.9 ± 1.3 | 17.2 ± 1.4 | 17.4 ± 1.4 | 17.5 ± 1.4 |
| 20-25 | 934 | 34.4 ± 1.6 | 42.3 ± 1.6 | 42.3 ± 1.6 | 42.4 ± 1.6 |
| 25-30 | 880 | 51.5 ± 1.7 | 65.8 ± 1.6 | 65.9 ± 1.6 | 66.2 ± 1.6 |
| 30-40 | 1618 | 72.5 ± 1.1 | 86.1 ± 0.9 | 86.3 ± 0.9 | 86.5 ± 0.9 |
| 40-60 | 2023 | 87.5 ± 0.7 | 93.9 ± 0.5 | 94.2 ± 0.5 | 94.3 ± 0.5 |
| 60-1000 | 405 | 68.9 ± 2.3 | 75.1 ± 2.1 | 75.6 ± 2.1 | 75.6 ± 2.1 |

### FlatEp

Percent of MC-triggerable events ± binomial error; (x%) = fraction of the nominal configuration. Offline: highest-nactive fit of pdg -11 with p > 70 MeV/c, matched to the primary; reconstructable = >= 15 active hits. Trigger rows: each configuration's own re-digitized events (`trig` jobs); 'of those' and 'AND' use the trigger bits of the Offline-job events.

| quantity | nominal | pr | pr_oldtc | pr_notc |
|---|---|---|---|---|
| Offline track found | - | - | - | - |
| Offline reconstructable (>= 15 active hits) | - | - | - | - |
| Offline loose (>= 10 active hits) | - | - | - | - |
| Offline quality (TrkQual-input box cuts) | - | - | - | - |
| trigger mpr_TrkDe_80m70p_D0200 | 11.4 ± 0.4 | 53.3 ± 0.6 (468%) | 53.8 ± 0.6 (473%) | 54.7 ± 0.6 (481%) |
| trigger apr_TrkDe_80m70p_D0200 | 56.4 ± 0.6 | 56.4 ± 0.6 (100%) | 56.4 ± 0.6 (100%) | 56.4 ± 0.6 (100%) |
| trigger cpr_TrkDe_80m70p_D0200 | 51.4 ± 0.6 | 51.4 ± 0.6 (100%) | 51.4 ± 0.6 (100%) | 51.4 ± 0.6 (100%) |
| trigger cpr_TrkDe_80m70p_D0200 OR mpr_TrkDe_80m70p_D0200 | 57.3 ± 0.6 | 64.8 ± 0.6 (113%) | 65.0 ± 0.6 (114%) | 65.1 ± 0.6 (114%) |
| trigger cpr_TrkDe_80m70p_D0200 OR apr_TrkDe_80m70p_D0200 | 65.2 ± 0.6 | 65.2 ± 0.6 (100%) | 65.2 ± 0.6 (100%) | 65.2 ± 0.6 (100%) |
| trigger apr_TrkDe_80m70p_D0200 OR mpr_TrkDe_80m70p_D0200 | 58.2 ± 0.6 | 64.9 ± 0.6 (112%) | 65.0 ± 0.6 (112%) | 65.1 ± 0.6 (112%) |
| mpr_TrkDe_80m70p_D0200, of Offline reconstructable | - | - | - | - |
| apr_TrkDe_80m70p_D0200, of Offline reconstructable | - | - | - | - |
| cpr_TrkDe_80m70p_D0200, of Offline reconstructable | - | - | - | - |
| cpr_TrkDe_80m70p_D0200 OR mpr_TrkDe_80m70p_D0200, of Offline reconstructable | - | - | - | - |
| cpr_TrkDe_80m70p_D0200 OR apr_TrkDe_80m70p_D0200, of Offline reconstructable | - | - | - | - |
| apr_TrkDe_80m70p_D0200 OR mpr_TrkDe_80m70p_D0200, of Offline reconstructable | - | - | - | - |
| **Offline reconstructable AND mpr_TrkDe_80m70p_D0200** | - | - | - | - |
| **Offline reconstructable AND cpr_TrkDe_80m70p_D0200 OR mpr_TrkDe_80m70p_D0200** | - | - | - | - |
| **Offline reconstructable AND cpr_TrkDe_80m70p_D0200 OR apr_TrkDe_80m70p_D0200** | - | - | - | - |
| **Offline reconstructable AND apr_TrkDe_80m70p_D0200 OR mpr_TrkDe_80m70p_D0200** | - | - | - | - |
| events (trigger jobs / Offline jobs) | 7473 / - | 7473 / - | 7473 / - | 7473 / - |


Trigger efficiency mpr_TrkDe_80m70p_D0200 of FlatEp vs `p` (percent ± binomial error; n = events per bin in nominal):

| p | n | nominal | pr | pr_oldtc | pr_notc |
|---|---|---|---|---|---|
| 70-75 | 159 | 1.9 ± 1.1 | 15.1 ± 2.8 | 15.1 ± 2.8 | 15.7 ± 2.9 |
| 75-80 | 293 | 5.5 ± 1.3 | 24.9 ± 2.5 | 25.3 ± 2.5 | 25.9 ± 2.6 |
| 80-85 | 498 | 5.2 ± 1.0 | 27.1 ± 2.0 | 27.3 ± 2.0 | 27.5 ± 2.0 |
| 85-90 | 707 | 9.6 ± 1.1 | 43.3 ± 1.9 | 43.7 ± 1.9 | 44.1 ± 1.9 |
| 90-95 | 843 | 11.2 ± 1.1 | 49.0 ± 1.7 | 49.5 ± 1.7 | 50.3 ± 1.7 |
| 95-100 | 865 | 12.7 ± 1.1 | 56.8 ± 1.7 | 57.2 ± 1.7 | 57.6 ± 1.7 |
| 100-105 | 956 | 14.5 ± 1.1 | 65.0 ± 1.5 | 65.5 ± 1.5 | 66.5 ± 1.5 |
| 105-110 | 1019 | 14.7 ± 1.1 | 65.1 ± 1.5 | 65.5 ± 1.5 | 66.6 ± 1.5 |
| 110-115 | 978 | 13.8 ± 1.1 | 72.5 ± 1.4 | 73.2 ± 1.4 | 75.1 ± 1.4 |
| 115-120 | 752 | 14.5 ± 1.3 | 72.7 ± 1.6 | 73.7 ± 1.6 | 75.7 ± 1.6 |

Trigger efficiency cpr_TrkDe_80m70p_D0200 OR mpr_TrkDe_80m70p_D0200 of FlatEp vs `p` (percent ± binomial error; n = events per bin in nominal):

| p | n | nominal | pr | pr_oldtc | pr_notc |
|---|---|---|---|---|---|
| 70-75 | 159 | 7.5 ± 2.1 | 18.2 ± 3.1 | 18.2 ± 3.1 | 18.2 ± 3.1 |
| 75-80 | 293 | 24.9 ± 2.5 | 33.1 ± 2.7 | 33.4 ± 2.8 | 33.4 ± 2.8 |
| 80-85 | 498 | 31.1 ± 2.1 | 38.6 ± 2.2 | 38.6 ± 2.2 | 38.6 ± 2.2 |
| 85-90 | 707 | 44.0 ± 1.9 | 55.6 ± 1.9 | 55.9 ± 1.9 | 56.0 ± 1.9 |
| 90-95 | 843 | 55.5 ± 1.7 | 62.8 ± 1.7 | 63.1 ± 1.7 | 63.3 ± 1.7 |
| 95-100 | 865 | 63.0 ± 1.6 | 69.9 ± 1.6 | 70.3 ± 1.6 | 70.3 ± 1.6 |
| 100-105 | 956 | 70.5 ± 1.5 | 77.4 ± 1.4 | 77.6 ± 1.3 | 77.7 ± 1.3 |
| 105-110 | 1019 | 70.9 ± 1.4 | 78.0 ± 1.3 | 78.1 ± 1.3 | 78.1 ± 1.3 |
| 110-115 | 978 | 76.3 ± 1.4 | 84.5 ± 1.2 | 84.8 ± 1.1 | 84.9 ± 1.1 |
| 115-120 | 752 | 76.2 ± 1.6 | 84.6 ± 1.3 | 85.0 ± 1.3 | 85.4 ± 1.3 |

Events outside all `p` bins: nominal 403, pr 403, pr_oldtc 403, pr_notc 403.

Trigger efficiency mpr_TrkDe_80m70p_D0200 of FlatEp vs `nsh` (percent ± binomial error; n = events per bin in nominal):

| nsh | n | nominal | pr | pr_oldtc | pr_notc |
|---|---|---|---|---|---|
| 0-10 | 363 | 0.0 ± 0.3 | 0.0 ± 0.3 | 0.0 ± 0.3 | 0.0 ± 0.3 |
| 10-13 | 213 | 0.0 ± 0.5 | 0.0 ± 0.5 | 0.0 ± 0.5 | 0.0 ± 0.5 |
| 13-16 | 313 | 0.0 ± 0.3 | 0.3 ± 0.3 | 0.3 ± 0.3 | 0.3 ± 0.3 |
| 16-20 | 712 | 0.1 ± 0.1 | 3.1 ± 0.6 | 3.1 ± 0.6 | 3.2 ± 0.7 |
| 20-25 | 884 | 2.6 ± 0.5 | 22.3 ± 1.4 | 22.5 ± 1.4 | 23.2 ± 1.4 |
| 25-30 | 850 | 4.2 ± 0.7 | 50.4 ± 1.7 | 50.7 ± 1.7 | 52.0 ± 1.7 |
| 30-40 | 1792 | 12.6 ± 0.8 | 75.1 ± 1.0 | 75.8 ± 1.0 | 77.0 ± 1.0 |
| 40-60 | 2023 | 23.6 ± 0.9 | 86.5 ± 0.8 | 87.2 ± 0.7 | 88.7 ± 0.7 |
| 60-1000 | 323 | 27.2 ± 2.5 | 74.3 ± 2.4 | 74.9 ± 2.4 | 76.2 ± 2.4 |

Trigger efficiency cpr_TrkDe_80m70p_D0200 OR mpr_TrkDe_80m70p_D0200 of FlatEp vs `nsh` (percent ± binomial error; n = events per bin in nominal):

| nsh | n | nominal | pr | pr_oldtc | pr_notc |
|---|---|---|---|---|---|
| 0-10 | 363 | 0.0 ± 0.3 | 0.0 ± 0.3 | 0.0 ± 0.3 | 0.0 ± 0.3 |
| 10-13 | 213 | 1.4 ± 0.8 | 1.4 ± 0.8 | 1.4 ± 0.8 | 1.4 ± 0.8 |
| 13-16 | 313 | 5.8 ± 1.3 | 6.1 ± 1.3 | 6.1 ± 1.3 | 6.1 ± 1.3 |
| 16-20 | 712 | 15.9 ± 1.4 | 17.4 ± 1.4 | 17.4 ± 1.4 | 17.6 ± 1.4 |
| 20-25 | 884 | 34.8 ± 1.6 | 43.9 ± 1.7 | 44.1 ± 1.7 | 44.2 ± 1.7 |
| 25-30 | 850 | 52.9 ± 1.7 | 67.8 ± 1.6 | 68.0 ± 1.6 | 68.4 ± 1.6 |
| 30-40 | 1792 | 76.2 ± 1.0 | 88.0 ± 0.8 | 88.2 ± 0.8 | 88.3 ± 0.8 |
| 40-60 | 2023 | 88.3 ± 0.7 | 93.8 ± 0.5 | 94.2 ± 0.5 | 94.2 ± 0.5 |
| 60-1000 | 323 | 72.8 ± 2.5 | 79.6 ± 2.2 | 80.2 ± 2.2 | 80.5 ± 2.2 |

## 2. Background trigger rates

### NoPrimary

Rate = passing microbunches / events x 590.0 kHz x duty factor 0.323; no passes -> upper limit with 3 events (95% CL). Cells: rate [Hz] (events passing); x nominal = ratio of passing events.

| path | nominal | pr | pr_oldtc | pr_notc |
|---|---|---|---|---|
| mpr_TrkDe_80m70p_D0200 | 31.4 Hz (33) | 13.3 Hz (14) x0.42 | 13.3 Hz (14) x0.42 | 13.3 Hz (14) x0.42 |
| apr_TrkDe_80m70p_D0200 | 36.2 Hz (38) | 36.2 Hz (38) x1.00 | 36.2 Hz (38) x1.00 | 36.2 Hz (38) x1.00 |
| cpr_TrkDe_80m70p_D0200 | 6.7 Hz (7) | 6.7 Hz (7) x1.00 | 6.7 Hz (7) x1.00 | 6.7 Hz (7) x1.00 |
| cpr_TrkDe_80m70p_D0200 OR mpr_TrkDe_80m70p_D0200 | 38.1 Hz (40) | 17.2 Hz (18) x0.45 | 17.2 Hz (18) x0.45 | 17.2 Hz (18) x0.45 |
| cpr_TrkDe_80m70p_D0200 OR apr_TrkDe_80m70p_D0200 | 40.0 Hz (42) | 40.0 Hz (42) x1.00 | 40.0 Hz (42) x1.00 | 40.0 Hz (42) x1.00 |
| apr_TrkDe_80m70p_D0200 OR mpr_TrkDe_80m70p_D0200 | 67.6 Hz (71) | 47.6 Hz (50) x0.70 | 47.6 Hz (50) x0.70 | 47.6 Hz (50) x0.70 |
| microbunches | 200000 | 200000 | 200000 | 200000 |


## 3. Where the trigger loses Offline-reconstructable events

### CeM

no stage jobs.

### CeP

no stage jobs.

### FlatEm

no stage jobs.

### FlatEp

no stage jobs.

## 4. Offline momentum resolution at the tracker entrance

### CeM

no offline jobs.

### CeP

no offline jobs.

### FlatEm

no offline jobs.

### FlatEp

no offline jobs.

## 5. Cosmic signal efficiency

### Cosmic

Signal particle p > 75 MeV/c; percent of the category's MC-triggerable events ± binomial error, (x%) = fraction of nominal.

| path | category | nominal | pr | pr_oldtc | pr_notc |
|---|---|---|---|---|---|
| mpr_TrkDe_80m70p_D0200 | all | 3.6 ± 0.1 | 10.3 ± 0.2 (290%) | 10.4 ± 0.2 (293%) | 10.6 ± 0.2 (297%) |
| apr_TrkDe_80m70p_D0200 | all | 10.5 ± 0.2 | 10.5 ± 0.2 (100%) | 10.5 ± 0.2 (100%) | 10.5 ± 0.2 (100%) |
| cpr_TrkDe_80m70p_D0200 | all | 5.1 ± 0.1 | 5.1 ± 0.1 (100%) | 5.1 ± 0.1 (100%) | 5.1 ± 0.1 (100%) |
| cpr_TrkDe_80m70p_D0200 OR mpr_TrkDe_80m70p_D0200 | all | 7.9 ± 0.2 | 12.1 ± 0.2 (153%) | 12.2 ± 0.2 (155%) | 12.3 ± 0.2 (156%) |
| cpr_TrkDe_80m70p_D0200 OR apr_TrkDe_80m70p_D0200 | all | 12.2 ± 0.2 | 12.2 ± 0.2 (100%) | 12.2 ± 0.2 (100%) | 12.2 ± 0.2 (100%) |
| apr_TrkDe_80m70p_D0200 OR mpr_TrkDe_80m70p_D0200 | all | 11.3 ± 0.2 | 13.4 ± 0.2 (119%) | 13.5 ± 0.2 (119%) | 13.5 ± 0.2 (119%) |
| mpr_TrkDe_80m70p_D0200 | electron down | 3.3 ± 0.3 | 16.5 ± 0.7 (504%) | 16.6 ± 0.7 (507%) | 17.3 ± 0.7 (526%) |
| mpr_TrkDe_80m70p_D0200 | electron up | 7.0 ± 0.7 | 22.3 ± 1.2 (319%) | 22.3 ± 1.2 (319%) | 22.4 ± 1.2 (320%) |
| mpr_TrkDe_80m70p_D0200 | muon down | 3.0 ± 0.2 | 7.4 ± 0.3 (248%) | 7.6 ± 0.3 (254%) | 7.7 ± 0.3 (259%) |
| mpr_TrkDe_80m70p_D0200 | muon up | 3.7 ± 0.2 | 9.9 ± 0.3 (270%) | 10.0 ± 0.3 (272%) | 10.0 ± 0.3 (275%) |
| cpr_TrkDe_80m70p_D0200 OR mpr_TrkDe_80m70p_D0200 | electron down | 17.6 ± 0.7 | 22.0 ± 0.8 (125%) | 22.0 ± 0.8 (125%) | 22.2 ± 0.8 (126%) |
| cpr_TrkDe_80m70p_D0200 OR mpr_TrkDe_80m70p_D0200 | electron up | 15.4 ± 1.0 | 25.4 ± 1.2 (165%) | 25.4 ± 1.2 (165%) | 25.5 ± 1.2 (165%) |
| cpr_TrkDe_80m70p_D0200 OR mpr_TrkDe_80m70p_D0200 | muon down | 5.1 ± 0.2 | 8.6 ± 0.3 (168%) | 8.7 ± 0.3 (172%) | 8.8 ± 0.3 (173%) |
| cpr_TrkDe_80m70p_D0200 OR mpr_TrkDe_80m70p_D0200 | muon up | 7.1 ± 0.2 | 11.2 ± 0.3 (158%) | 11.3 ± 0.3 (159%) | 11.4 ± 0.3 (159%) |
| events (all / MC-triggerable) |  | 26304 / 32956 | 26304 / 32956 | 26304 / 32956 | 26304 / 32956 |

## 6. Trigger CPU time

### NoPrimary

Per-event time summed over the modules of the studied trigger paths, without the data read (Prefetch), the re-digitization emulation (makeSD, TriggerableTrigger), art's own modules and outputs; first event of the job skipped. Single thread.

| quantity | nominal | pr | pr_oldtc | pr_notc |
|---|---|---|---|---|
| mean [ms] | 2.631 | 1.623 (x0.62) | 1.663 (x0.63) | 0.873 (x0.33) |
| median [ms] | 1.694 | 1.321 | 1.357 | 0.678 |
| p90 [ms] | 5.718 | 2.941 | 3.010 | 1.480 |
| p99 [ms] | 14.536 | 6.105 | 6.294 | 3.834 |
| max [ms] | 32.930 | 15.605 | 15.343 | 12.280 |
| events | 15999 | 15999 | 15999 | 15999 |

Largest modules, mean per event [ms]:

| module | nominal | pr | pr_oldtc | pr_notc |
|---|---|---|---|---|
| TrigTimeClusterFinder | 0.650 | 0.672 | 0.716 | 0.000 |
| TrigRobustMultiHelixFinder | 0.705 | 0.149 | 0.151 | 0.149 |
| TrigMprKSFDe | 0.543 | 0.005 | 0.005 | 0.005 |
| TrigMakeSH | 0.133 | 0.157 | 0.156 | 0.132 |
| TrigFlagPH | 0.133 | 0.148 | 0.146 | 0.135 |
| CaloHitMakerFast | 0.091 | 0.103 | 0.102 | 0.092 |
| TrigAprHelixFinder | 0.059 | 0.064 | 0.063 | 0.060 |
| TrigTZClusterFinder | 0.053 | 0.056 | 0.056 | 0.054 |

## 7. Provenance and configurations

2 work areas (Config.musework); each is compared only with its own earlier records.

### Work area `/scratch/mu2e/users/mmackenz/mpr_rmhf/main_area` (configurations: nominal)

4 provenance record(s); last: 2026-12-17T17:48:46Z on mu2esrv01.fnal.gov (user mmackenz), muse build `al9-prof-e29-p112`.

Release backing chain of the work area: `/cvmfs/mu2e-development.opensciencegrid.org/museCIBuild/main/565b1f37_a92235be_09f14b58`

| repository | HEAD | branch | dirty | diff hash |
|---|---|---|---|---|
| TrkCondTuning | ba05208091 | pr-builds | no |  |


### Work area `/scratch/mu2e/users/mmackenz/mpr_rmhf/pr_area` (configurations: pr, pr_oldtc, pr_notc)

4 provenance record(s); last: 2026-12-17T17:48:46Z on mu2esrv01.fnal.gov (user mmackenz), muse build `al9-prof-e29-p112`.

Release backing chain of the work area: `/cvmfs/mu2e-development.opensciencegrid.org/museCIBuild/main/565b1f37_a92235be_09f14b58`

| repository | HEAD | branch | dirty | diff hash |
|---|---|---|---|---|
| Offline | 3190b29dbe | pr2242 | no |  |
| mu2e-trig-config | 3303a8a287 | pr213 | no |  |
| TrkCondTuning | ba05208091 | pr-builds | no |  |


Configurations:

| configuration | condition | settings | work area |
|---|---|---|---|
| nominal | run1a (Sim_best v2_0) | - | /scratch/mu2e/users/mmackenz/mpr_rmhf/main_area |
| pr | run1a (Sim_best v2_0) | - | /scratch/mu2e/users/mmackenz/mpr_rmhf/pr_area |
| pr_oldtc | run1a (Sim_best v2_0) | old_tc_defaults | /scratch/mu2e/users/mmackenz/mpr_rmhf/pr_area |
| pr_notc | run1a (Sim_best v2_0) | mpr_no_tc | /scratch/mu2e/users/mmackenz/mpr_rmhf/pr_area |

Study `mpr_rmhf_2026_12`: trigger paths mpr_TrkDe_80m70p_D0200, apr_TrkDe_80m70p_D0200, cpr_TrkDe_80m70p_D0200; objective mpr_TrkDe_80m70p_D0200, cpr_TrkDe_80m70p_D0200 OR mpr_TrkDe_80m70p_D0200.
