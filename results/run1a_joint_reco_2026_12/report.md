# Study run1a_joint_reco_2026_12: Run 1A: joint helix seeding / drift retry trigger and merged Offline selection (O. Beesley) vs defaults

Configurations: `nominal`, `omar_full`, `ks12`, `joint`, `joint_ks12`, `joint_retry`, `joint_ks12_retry`, `reco_joint`, `reco_merged`, `v02_prop`. Nominal reference: `nominal`.

## 1. Takeaway: Offline reconstruction and trigger efficiency

### CeM

Percent of MC-triggerable events ± binomial error; (x%) = fraction of the nominal configuration. Offline: highest-nactive fit of pdg 11 with p > 75 MeV/c, matched to the primary; reconstructable = >= 15 active hits. Trigger rows: each configuration's own re-digitized events (`trig` jobs); 'of those' and 'AND' use the trigger bits of the Offline-job events.

| quantity | nominal | omar_full | ks12 | joint | joint_ks12 | joint_retry | joint_ks12_retry | reco_joint | reco_merged | v02_prop |
|---|---|---|---|---|---|---|---|---|---|---|
| Offline track found | 77.3 ± 0.4 | 61.3 ± 0.5 (79%) | 77.3 ± 0.4 (100%) | 77.3 ± 0.4 (100%) | 77.3 ± 0.4 (100%) | 77.3 ± 0.4 (100%) | 77.3 ± 0.4 (100%) | 86.6 ± 0.3 (112%) | 61.3 ± 0.5 (79%) | 77.3 ± 0.4 (100%) |
| Offline reconstructable (>= 15 active hits) | 70.2 ± 0.5 | 59.8 ± 0.5 (85%) | 70.2 ± 0.5 (100%) | 70.2 ± 0.5 (100%) | 70.2 ± 0.5 (100%) | 70.2 ± 0.5 (100%) | 70.2 ± 0.5 (100%) | 76.0 ± 0.4 (108%) | 59.8 ± 0.5 (85%) | 70.2 ± 0.5 (100%) |
| Offline loose (>= 10 active hits) | 75.6 ± 0.4 | 61.3 ± 0.5 (81%) | 75.6 ± 0.4 (100%) | 75.6 ± 0.4 (100%) | 75.6 ± 0.4 (100%) | 75.6 ± 0.4 (100%) | 75.6 ± 0.4 (100%) | 84.6 ± 0.4 (112%) | 61.3 ± 0.5 (81%) | 75.6 ± 0.4 (100%) |
| Offline quality (TrkQual-input box cuts) | 49.6 ± 0.5 | 59.8 ± 0.5 (120%) | 49.6 ± 0.5 (100%) | 49.6 ± 0.5 (100%) | 49.6 ± 0.5 (100%) | 49.6 ± 0.5 (100%) | 49.6 ± 0.5 (100%) | 54.2 ± 0.5 (109%) | 59.8 ± 0.5 (120%) | 49.6 ± 0.5 (100%) |
| trigger cpr_TrkDe_80m70p | 60.4 ± 0.5 | 58.4 ± 0.5 (97%) | 58.4 ± 0.5 (97%) | 60.4 ± 0.5 (100%) | 58.4 ± 0.5 (97%) | 60.4 ± 0.5 (100%) | 58.4 ± 0.5 (97%) | 60.4 ± 0.5 (100%) | 60.4 ± 0.5 (100%) | 60.4 ± 0.5 (100%) |
| trigger cpr_TrkDe_80m70p_D0200 | 60.2 ± 0.5 | 58.3 ± 0.5 (97%) | 58.3 ± 0.5 (97%) | 60.2 ± 0.5 (100%) | 58.3 ± 0.5 (97%) | 60.2 ± 0.5 (100%) | 58.3 ± 0.5 (97%) | 60.2 ± 0.5 (100%) | 60.2 ± 0.5 (100%) | 60.2 ± 0.5 (100%) |
| trigger apr_TrkDe_80m70p | 61.0 ± 0.5 | 69.4 ± 0.5 (114%) | 58.4 ± 0.5 (96%) | 70.8 ± 0.5 (116%) | 69.1 ± 0.5 (113%) | 71.0 ± 0.5 (116%) | 69.4 ± 0.5 (114%) | 61.0 ± 0.5 (100%) | 61.0 ± 0.5 (100%) | 68.2 ± 0.5 (112%) |
| trigger apr_TrkDe_80m70p_D0200 | 58.6 ± 0.5 | 79.6 ± 0.4 (136%) | 56.5 ± 0.5 (96%) | 81.6 ± 0.4 (139%) | 79.2 ± 0.4 (135%) | 82.0 ± 0.4 (140%) | 79.6 ± 0.4 (136%) | 58.6 ± 0.5 (100%) | 58.6 ± 0.5 (100%) | 65.5 ± 0.5 (112%) |
| trigger cpr_TrkDe_80m70p OR apr_TrkDe_80m70p | 73.3 ± 0.4 | 77.1 ± 0.4 (105%) | 70.6 ± 0.5 (96%) | 78.9 ± 0.4 (108%) | 76.8 ± 0.4 (105%) | 79.1 ± 0.4 (108%) | 77.1 ± 0.4 (105%) | 73.3 ± 0.4 (100%) | 73.3 ± 0.4 (100%) | 76.0 ± 0.4 (104%) |
| trigger cpr_TrkDe_80m70p OR apr_TrkDe_80m70p_D0200 | 72.7 ± 0.4 | 80.8 ± 0.4 (111%) | 70.0 ± 0.5 (96%) | 82.9 ± 0.4 (114%) | 80.4 ± 0.4 (111%) | 83.4 ± 0.4 (115%) | 80.8 ± 0.4 (111%) | 72.7 ± 0.4 (100%) | 72.7 ± 0.4 (100%) | 75.0 ± 0.4 (103%) |
| trigger cpr_TrkDe_80m70p_D0200 OR apr_TrkDe_80m70p_D0200 | 72.6 ± 0.4 | 80.8 ± 0.4 (111%) | 70.0 ± 0.5 (96%) | 82.9 ± 0.4 (114%) | 80.4 ± 0.4 (111%) | 83.4 ± 0.4 (115%) | 80.8 ± 0.4 (111%) | 72.6 ± 0.4 (100%) | 72.6 ± 0.4 (100%) | 74.9 ± 0.4 (103%) |
| cpr_TrkDe_80m70p, of Offline reconstructable | 77.7 ± 0.5 | 82.0 ± 0.5 (105%) | 77.0 ± 0.5 (99%) | 77.7 ± 0.5 (100%) | 77.0 ± 0.5 (99%) | 77.7 ± 0.5 (100%) | 77.0 ± 0.5 (99%) | 74.7 ± 0.5 (96%) | 82.5 ± 0.5 (106%) | 77.7 ± 0.5 (100%) |
| cpr_TrkDe_80m70p_D0200, of Offline reconstructable | 77.6 ± 0.5 | 81.9 ± 0.5 (105%) | 76.9 ± 0.5 (99%) | 77.6 ± 0.5 (100%) | 76.9 ± 0.5 (99%) | 77.6 ± 0.5 (100%) | 76.9 ± 0.5 (99%) | 74.5 ± 0.5 (96%) | 82.4 ± 0.5 (106%) | 77.6 ± 0.5 (100%) |
| apr_TrkDe_80m70p, of Offline reconstructable | 80.8 ± 0.5 | 86.7 ± 0.4 (107%) | 78.9 ± 0.5 (98%) | 85.9 ± 0.4 (106%) | 85.8 ± 0.4 (106%) | 85.9 ± 0.4 (106%) | 85.8 ± 0.4 (106%) | 76.9 ± 0.5 (95%) | 80.7 ± 0.5 (100%) | 87.7 ± 0.4 (109%) |
| apr_TrkDe_80m70p_D0200, of Offline reconstructable | 78.1 ± 0.5 | 98.2 ± 0.2 (126%) | 76.6 ± 0.5 (98%) | 97.5 ± 0.2 (125%) | 97.4 ± 0.2 (125%) | 97.5 ± 0.2 (125%) | 97.4 ± 0.2 (125%) | 74.3 ± 0.5 (95%) | 78.1 ± 0.5 (100%) | 84.9 ± 0.4 (109%) |
| cpr_TrkDe_80m70p OR apr_TrkDe_80m70p, of Offline reconstructable | 93.2 ± 0.3 | 96.3 ± 0.2 (103%) | 92.2 ± 0.3 (99%) | 95.5 ± 0.2 (102%) | 95.3 ± 0.3 (102%) | 95.5 ± 0.2 (102%) | 95.3 ± 0.3 (102%) | 90.1 ± 0.3 (97%) | 93.7 ± 0.3 (101%) | 95.0 ± 0.3 (102%) |
| cpr_TrkDe_80m70p OR apr_TrkDe_80m70p_D0200, of Offline reconstructable | 92.5 ± 0.3 | 99.0 ± 0.1 (107%) | 91.6 ± 0.3 (99%) | 98.6 ± 0.1 (107%) | 98.5 ± 0.1 (106%) | 98.6 ± 0.1 (107%) | 98.5 ± 0.1 (106%) | 89.4 ± 0.4 (97%) | 93.3 ± 0.3 (101%) | 94.2 ± 0.3 (102%) |
| cpr_TrkDe_80m70p_D0200 OR apr_TrkDe_80m70p_D0200, of Offline reconstructable | 92.5 ± 0.3 | 99.0 ± 0.1 (107%) | 91.6 ± 0.3 (99%) | 98.6 ± 0.1 (107%) | 98.5 ± 0.1 (106%) | 98.6 ± 0.1 (107%) | 98.5 ± 0.1 (106%) | 89.4 ± 0.4 (97%) | 93.2 ± 0.3 (101%) | 94.2 ± 0.3 (102%) |
| **Offline reconstructable AND cpr_TrkDe_80m70p OR apr_TrkDe_80m70p_D0200** | 65.0 ± 0.5 | 59.2 ± 0.5 (91%) | 64.3 ± 0.5 (99%) | 69.2 ± 0.5 (107%) | 69.1 ± 0.5 (106%) | 69.3 ± 0.5 (107%) | 69.2 ± 0.5 (106%) | 67.9 ± 0.5 (105%) | 55.8 ± 0.5 (86%) | 66.2 ± 0.5 (102%) |
| **Offline reconstructable AND cpr_TrkDe_80m70p OR apr_TrkDe_80m70p** | 65.4 ± 0.5 | 57.6 ± 0.5 (88%) | 64.7 ± 0.5 (99%) | 67.0 ± 0.5 (102%) | 66.9 ± 0.5 (102%) | 67.1 ± 0.5 (102%) | 66.9 ± 0.5 (102%) | 68.5 ± 0.5 (105%) | 56.0 ± 0.5 (86%) | 66.7 ± 0.5 (102%) |
| **Offline reconstructable AND cpr_TrkDe_80m70p_D0200 OR apr_TrkDe_80m70p_D0200** | 65.0 ± 0.5 | 59.2 ± 0.5 (91%) | 64.3 ± 0.5 (99%) | 69.2 ± 0.5 (107%) | 69.1 ± 0.5 (106%) | 69.3 ± 0.5 (107%) | 69.1 ± 0.5 (106%) | 67.9 ± 0.5 (105%) | 55.8 ± 0.5 (86%) | 66.1 ± 0.5 (102%) |
| events (trigger jobs / Offline jobs) | 9997 / 9997 | 9997 / 9997 | 9997 / 9997 | 9997 / 9997 | 9997 / 9997 | 9997 / 9997 | 9997 / 9997 | 9997 / 9997 | 9997 / 9997 | 9997 / 9997 |


### CeP

Percent of MC-triggerable events ± binomial error; (x%) = fraction of the nominal configuration. Offline: highest-nactive fit of pdg -11 with p > 70 MeV/c, matched to the primary; reconstructable = >= 15 active hits. Trigger rows: each configuration's own re-digitized events (`trig` jobs); 'of those' and 'AND' use the trigger bits of the Offline-job events.

| quantity | nominal | omar_full | ks12 | joint | joint_ks12 | joint_retry | joint_ks12_retry | reco_joint | reco_merged | v02_prop |
|---|---|---|---|---|---|---|---|---|---|---|
| Offline track found | 57.9 ± 0.5 | 40.1 ± 0.5 (69%) | 57.9 ± 0.5 (100%) | 57.9 ± 0.5 (100%) | 57.9 ± 0.5 (100%) | 57.9 ± 0.5 (100%) | 57.9 ± 0.5 (100%) | 74.6 ± 0.4 (129%) | 40.1 ± 0.5 (69%) | 57.9 ± 0.5 (100%) |
| Offline reconstructable (>= 15 active hits) | 47.6 ± 0.5 | 39.0 ± 0.5 (82%) | 47.6 ± 0.5 (100%) | 47.6 ± 0.5 (100%) | 47.6 ± 0.5 (100%) | 47.6 ± 0.5 (100%) | 47.6 ± 0.5 (100%) | 56.7 ± 0.5 (119%) | 39.0 ± 0.5 (82%) | 47.6 ± 0.5 (100%) |
| Offline loose (>= 10 active hits) | 55.8 ± 0.5 | 40.1 ± 0.5 (72%) | 55.8 ± 0.5 (100%) | 55.8 ± 0.5 (100%) | 55.8 ± 0.5 (100%) | 55.8 ± 0.5 (100%) | 55.8 ± 0.5 (100%) | 70.6 ± 0.5 (127%) | 40.1 ± 0.5 (72%) | 55.8 ± 0.5 (100%) |
| Offline quality (TrkQual-input box cuts) | 30.2 ± 0.5 | 39.0 ± 0.5 (129%) | 30.2 ± 0.5 (100%) | 30.2 ± 0.5 (100%) | 30.2 ± 0.5 (100%) | 30.2 ± 0.5 (100%) | 30.2 ± 0.5 (100%) | 35.9 ± 0.5 (119%) | 39.0 ± 0.5 (129%) | 30.2 ± 0.5 (100%) |
| trigger cpr_TrkDe_80m70p | 42.6 ± 0.5 | 39.8 ± 0.5 (94%) | 39.8 ± 0.5 (94%) | 42.6 ± 0.5 (100%) | 39.8 ± 0.5 (94%) | 42.6 ± 0.5 (100%) | 39.8 ± 0.5 (94%) | 42.6 ± 0.5 (100%) | 42.6 ± 0.5 (100%) | 42.6 ± 0.5 (100%) |
| trigger cpr_TrkDe_80m70p_D0200 | 40.8 ± 0.5 | 38.3 ± 0.5 (94%) | 38.3 ± 0.5 (94%) | 40.8 ± 0.5 (100%) | 38.3 ± 0.5 (94%) | 40.8 ± 0.5 (100%) | 38.3 ± 0.5 (94%) | 40.8 ± 0.5 (100%) | 40.8 ± 0.5 (100%) | 40.8 ± 0.5 (100%) |
| trigger apr_TrkDe_80m70p | 37.1 ± 0.5 | 55.1 ± 0.5 (149%) | 34.8 ± 0.5 (94%) | 57.5 ± 0.5 (155%) | 54.4 ± 0.5 (147%) | 58.1 ± 0.5 (157%) | 55.1 ± 0.5 (149%) | 37.1 ± 0.5 (100%) | 37.1 ± 0.5 (100%) | 46.8 ± 0.5 (126%) |
| trigger apr_TrkDe_80m70p_D0200 | 35.4 ± 0.5 | 63.7 ± 0.5 (180%) | 33.5 ± 0.5 (95%) | 67.2 ± 0.5 (190%) | 62.8 ± 0.5 (177%) | 68.2 ± 0.5 (193%) | 63.7 ± 0.5 (180%) | 35.4 ± 0.5 (100%) | 35.4 ± 0.5 (100%) | 44.6 ± 0.5 (126%) |
| trigger cpr_TrkDe_80m70p OR apr_TrkDe_80m70p | 53.0 ± 0.5 | 60.9 ± 0.5 (115%) | 49.5 ± 0.5 (93%) | 64.2 ± 0.5 (121%) | 60.3 ± 0.5 (114%) | 64.7 ± 0.5 (122%) | 60.9 ± 0.5 (115%) | 53.0 ± 0.5 (100%) | 53.0 ± 0.5 (100%) | 57.2 ± 0.5 (108%) |
| trigger cpr_TrkDe_80m70p OR apr_TrkDe_80m70p_D0200 | 52.4 ± 0.5 | 65.0 ± 0.5 (124%) | 49.1 ± 0.5 (94%) | 68.8 ± 0.5 (131%) | 64.2 ± 0.5 (122%) | 69.9 ± 0.5 (133%) | 65.0 ± 0.5 (124%) | 52.4 ± 0.5 (100%) | 52.4 ± 0.5 (100%) | 56.1 ± 0.5 (107%) |
| trigger cpr_TrkDe_80m70p_D0200 OR apr_TrkDe_80m70p_D0200 | 51.3 ± 0.5 | 64.9 ± 0.5 (127%) | 48.1 ± 0.5 (94%) | 68.7 ± 0.5 (134%) | 64.0 ± 0.5 (125%) | 69.7 ± 0.5 (136%) | 64.9 ± 0.5 (127%) | 51.3 ± 0.5 (100%) | 51.3 ± 0.5 (100%) | 55.1 ± 0.5 (108%) |
| cpr_TrkDe_80m70p, of Offline reconstructable | 71.1 ± 0.7 | 74.5 ± 0.7 (105%) | 70.3 ± 0.7 (99%) | 71.1 ± 0.7 (100%) | 70.3 ± 0.7 (99%) | 71.1 ± 0.7 (100%) | 70.3 ± 0.7 (99%) | 64.6 ± 0.6 (91%) | 75.1 ± 0.7 (106%) | 71.1 ± 0.7 (100%) |
| cpr_TrkDe_80m70p_D0200, of Offline reconstructable | 68.8 ± 0.7 | 72.7 ± 0.7 (106%) | 68.1 ± 0.7 (99%) | 68.8 ± 0.7 (100%) | 68.1 ± 0.7 (99%) | 68.8 ± 0.7 (100%) | 68.1 ± 0.7 (99%) | 62.4 ± 0.6 (91%) | 73.2 ± 0.7 (106%) | 68.8 ± 0.7 (100%) |
| apr_TrkDe_80m70p, of Offline reconstructable | 67.2 ± 0.7 | 85.9 ± 0.6 (128%) | 65.3 ± 0.7 (97%) | 84.4 ± 0.5 (126%) | 84.3 ± 0.5 (125%) | 84.4 ± 0.5 (126%) | 84.3 ± 0.5 (126%) | 60.0 ± 0.7 (89%) | 66.5 ± 0.8 (99%) | 80.0 ± 0.6 (119%) |
| apr_TrkDe_80m70p_D0200, of Offline reconstructable | 64.6 ± 0.7 | 97.9 ± 0.2 (152%) | 63.2 ± 0.7 (98%) | 96.2 ± 0.3 (149%) | 96.0 ± 0.3 (149%) | 96.3 ± 0.3 (149%) | 96.1 ± 0.3 (149%) | 57.6 ± 0.7 (89%) | 64.3 ± 0.8 (100%) | 77.0 ± 0.6 (119%) |
| cpr_TrkDe_80m70p OR apr_TrkDe_80m70p, of Offline reconstructable | 87.8 ± 0.5 | 95.0 ± 0.3 (108%) | 86.7 ± 0.5 (99%) | 93.7 ± 0.4 (107%) | 93.5 ± 0.4 (106%) | 93.7 ± 0.4 (107%) | 93.5 ± 0.4 (106%) | 80.7 ± 0.5 (92%) | 87.3 ± 0.5 (99%) | 91.8 ± 0.4 (104%) |
| cpr_TrkDe_80m70p OR apr_TrkDe_80m70p_D0200, of Offline reconstructable | 87.1 ± 0.5 | 98.6 ± 0.2 (113%) | 86.1 ± 0.5 (99%) | 97.5 ± 0.2 (112%) | 97.4 ± 0.2 (112%) | 97.6 ± 0.2 (112%) | 97.4 ± 0.2 (112%) | 79.9 ± 0.5 (92%) | 86.7 ± 0.5 (100%) | 90.7 ± 0.4 (104%) |
| cpr_TrkDe_80m70p_D0200 OR apr_TrkDe_80m70p_D0200, of Offline reconstructable | 85.9 ± 0.5 | 98.6 ± 0.2 (115%) | 84.9 ± 0.5 (99%) | 97.5 ± 0.2 (113%) | 97.3 ± 0.2 (113%) | 97.5 ± 0.2 (114%) | 97.4 ± 0.2 (113%) | 78.6 ± 0.5 (92%) | 85.8 ± 0.6 (100%) | 89.7 ± 0.4 (104%) |
| **Offline reconstructable AND cpr_TrkDe_80m70p OR apr_TrkDe_80m70p_D0200** | 41.5 ± 0.5 | 38.5 ± 0.5 (93%) | 41.0 ± 0.5 (99%) | 46.4 ± 0.5 (112%) | 46.4 ± 0.5 (112%) | 46.5 ± 0.5 (112%) | 46.4 ± 0.5 (112%) | 45.3 ± 0.5 (109%) | 33.8 ± 0.5 (82%) | 43.2 ± 0.5 (104%) |
| **Offline reconstructable AND cpr_TrkDe_80m70p OR apr_TrkDe_80m70p** | 41.8 ± 0.5 | 37.1 ± 0.5 (89%) | 41.3 ± 0.5 (99%) | 44.6 ± 0.5 (107%) | 44.5 ± 0.5 (106%) | 44.6 ± 0.5 (107%) | 44.5 ± 0.5 (106%) | 45.7 ± 0.5 (109%) | 34.0 ± 0.5 (81%) | 43.7 ± 0.5 (104%) |
| **Offline reconstructable AND cpr_TrkDe_80m70p_D0200 OR apr_TrkDe_80m70p_D0200** | 40.9 ± 0.5 | 38.4 ± 0.5 (94%) | 40.4 ± 0.5 (99%) | 46.4 ± 0.5 (113%) | 46.3 ± 0.5 (113%) | 46.4 ± 0.5 (114%) | 46.4 ± 0.5 (113%) | 44.6 ± 0.5 (109%) | 33.5 ± 0.5 (82%) | 42.7 ± 0.5 (104%) |
| events (trigger jobs / Offline jobs) | 9985 / 9985 | 9985 / 9985 | 9985 / 9985 | 9985 / 9985 | 9985 / 9985 | 9985 / 9985 | 9985 / 9985 | 9985 / 9985 | 9985 / 9985 | 9985 / 9985 |


## 2. Background trigger rates

### NoPrimary

Rate = passing microbunches / events x 590.0 kHz x duty factor 0.323; no passes -> upper limit with 3 events (95% CL). Cells: rate [Hz] (events passing); x nominal = ratio of passing events.

| path | nominal | omar_full | ks12 | joint | joint_ks12 | joint_retry | joint_ks12_retry | reco_joint | reco_merged | v02_prop |
|---|---|---|---|---|---|---|---|---|---|---|
| cpr_TrkDe_80m70p | 6.7 Hz (7) | 5.7 Hz (6) x0.86 | 5.7 Hz (6) x0.86 | 6.7 Hz (7) x1.00 | 5.7 Hz (6) x0.86 | 6.7 Hz (7) x1.00 | 5.7 Hz (6) x0.86 | 6.7 Hz (7) x1.00 | 6.7 Hz (7) x1.00 | 6.7 Hz (7) x1.00 |
| cpr_TrkDe_80m70p_D0200 | 6.7 Hz (7) | 5.7 Hz (6) x0.86 | 5.7 Hz (6) x0.86 | 6.7 Hz (7) x1.00 | 5.7 Hz (6) x0.86 | 6.7 Hz (7) x1.00 | 5.7 Hz (6) x0.86 | 6.7 Hz (7) x1.00 | 6.7 Hz (7) x1.00 | 6.7 Hz (7) x1.00 |
| apr_TrkDe_80m70p | 132.4 Hz (139) | 8.6 Hz (9) x0.06 | 40.0 Hz (42) x0.30 | 13.3 Hz (14) x0.10 | 7.6 Hz (8) x0.06 | 15.2 Hz (16) x0.12 | 8.6 Hz (9) x0.06 | 132.4 Hz (139) x1.00 | 132.4 Hz (139) x1.00 | 160.1 Hz (168) x1.21 |
| apr_TrkDe_80m70p_D0200 | 42.9 Hz (45) | 24.8 Hz (26) x0.58 | 13.3 Hz (14) x0.31 | 55.3 Hz (58) x1.29 | 23.8 Hz (25) x0.56 | 57.2 Hz (60) x1.33 | 24.8 Hz (26) x0.58 | 42.9 Hz (45) x1.00 | 42.9 Hz (45) x1.00 | 36.2 Hz (38) x0.84 |
| cpr_TrkDe_80m70p OR apr_TrkDe_80m70p_D0200 | 46.7 Hz (49) | 26.7 Hz (28) x0.57 | 16.2 Hz (17) x0.35 | 58.1 Hz (61) x1.24 | 25.7 Hz (27) x0.55 | 60.0 Hz (63) x1.29 | 26.7 Hz (28) x0.57 | 46.7 Hz (49) x1.00 | 46.7 Hz (49) x1.00 | 40.0 Hz (42) x0.86 |
| microbunches | 200000 | 200000 | 200000 | 200000 | 200000 | 200000 | 200000 | 200000 | 200000 | 200000 |


## 3. Where the trigger loses Offline-reconstructable events

### CeM

Events with an Offline track of the same configuration (reconstructable level); each path classified by the last stage reached (stage jobs, debug output). Cells: events (percent).

| path: stage | nominal | omar_full | ks12 | joint | joint_ks12 | joint_retry | joint_ks12_retry | reco_joint | reco_merged | v02_prop |
|---|---|---|---|---|---|---|---|---|---|---|
| cpr_TrkDe_80m70p: pass | 5457 (77.7%) | 4901 (82.0%) | 5403 (77.0%) | 5457 (77.7%) | 5403 (77.0%) | 5457 (77.7%) | 5403 (77.0%) | 5672 (74.7%) | 4935 (82.5%) | 5457 (77.7%) |
| cpr_TrkDe_80m70p: TC | 882 (12.6%) | 405 (6.8%) | 882 (12.6%) | 882 (12.6%) | 882 (12.6%) | 882 (12.6%) | 882 (12.6%) | 1012 (13.3%) | 405 (6.8%) | 882 (12.6%) |
| cpr_TrkDe_80m70p: no helix | 87 (1.2%) | 78 (1.3%) | 87 (1.2%) | 87 (1.2%) | 87 (1.2%) | 87 (1.2%) | 87 (1.2%) | 134 (1.8%) | 78 (1.3%) | 87 (1.2%) |
| cpr_TrkDe_80m70p: HS cuts | 450 (6.4%) | 439 (7.3%) | 450 (6.4%) | 450 (6.4%) | 450 (6.4%) | 450 (6.4%) | 450 (6.4%) | 593 (7.8%) | 439 (7.3%) | 450 (6.4%) |
| cpr_TrkDe_80m70p: no fit | 82 (1.2%) | 72 (1.2%) | 82 (1.2%) | 82 (1.2%) | 82 (1.2%) | 82 (1.2%) | 82 (1.2%) | 103 (1.4%) | 72 (1.2%) | 82 (1.2%) |
| cpr_TrkDe_80m70p: KS cuts | 61 (0.9%) | 84 (1.4%) | 115 (1.6%) | 61 (0.9%) | 115 (1.6%) | 61 (0.9%) | 115 (1.6%) | 80 (1.1%) | 50 (0.8%) | 61 (0.9%) |
| apr_TrkDe_80m70p_D0200: pass | 5479 (78.1%) | 5874 (98.2%) | 5374 (76.6%) | 6842 (97.5%) | 6835 (97.4%) | 6846 (97.5%) | 6836 (97.4%) | 5639 (74.3%) | 4671 (78.1%) | 5956 (84.9%) |
| apr_TrkDe_80m70p_D0200: TC | 13 (0.2%) | 2 (0.0%) | 13 (0.2%) | 2 (0.0%) | 2 (0.0%) | 2 (0.0%) | 2 (0.0%) | 14 (0.2%) | 9 (0.2%) | 13 (0.2%) |
| apr_TrkDe_80m70p_D0200: no helix | 136 (1.9%) | 92 (1.5%) | 136 (1.9%) | 148 (2.1%) | 148 (2.1%) | 148 (2.1%) | 148 (2.1%) | 208 (2.7%) | 123 (2.1%) | 78 (1.1%) |
| apr_TrkDe_80m70p_D0200: HS cuts | 1239 (17.7%) | 0 (0.0%) | 1239 (17.7%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 1531 (20.2%) | 1065 (17.8%) | 845 (12.0%) |
| apr_TrkDe_80m70p_D0200: no fit | 57 (0.8%) | 0 (0.0%) | 57 (0.8%) | 3 (0.0%) | 3 (0.0%) | 3 (0.0%) | 3 (0.0%) | 81 (1.1%) | 41 (0.7%) | 46 (0.7%) |
| apr_TrkDe_80m70p_D0200: KS cuts | 95 (1.4%) | 11 (0.2%) | 200 (2.8%) | 24 (0.3%) | 31 (0.4%) | 20 (0.3%) | 30 (0.4%) | 121 (1.6%) | 70 (1.2%) | 81 (1.2%) |
| **cpr_TrkDe_80m70p OR apr_TrkDe_80m70p_D0200: lost** | 523 (7.5%) | 57 (1.0%) | 591 (8.4%) | 98 (1.4%) | 107 (1.5%) | 95 (1.4%) | 106 (1.5%) | 802 (10.6%) | 402 (6.7%) | 405 (5.8%) |
| Offline events in the stage log | 7019 | 5979 | 7019 | 7019 | 7019 | 7019 | 7019 | 7594 | 5979 | 7019 |

- nominal, cpr_TrkDe_80m70p OR apr_TrkDe_80m70p_D0200 lost, stages (path 1/path 2): TC/HS cuts 197, HS cuts/HS cuts 144, no helix/HS cuts 32, no fit/HS cuts 20, TC/no helix 19, HS cuts/no helix 17
- nominal, cpr_TrkDe_80m70p, HS cuts: chi2XY 174, hitRatio 94, p 56, p+hitRatio 25, nSH+hitRatio 24, chi2ZPhi 21
- nominal, cpr_TrkDe_80m70p, KS cuts: nactive 29, nactive+p 8, nactive+momErr 8, p 7, chi2dof 5, nactive+p+momErr 3
- nominal, apr_TrkDe_80m70p_D0200, HS cuts: lambda 213, hitRatio 153, d0 146, p 127, lambda+p 108, lambda+hitRatio 83
- nominal, apr_TrkDe_80m70p_D0200, KS cuts: nactive 53, nactive+momErr 17, nactive+momErr+d0 7, nactive+p+d0 6, p 2, chi2dof 2
- omar_full, cpr_TrkDe_80m70p OR apr_TrkDe_80m70p_D0200 lost, stages (path 1/path 2): TC/no helix 17, HS cuts/no helix 11, KS cuts/no helix 8, no helix/no helix 8, no fit/no helix 5, HS cuts/KS cuts 3
- omar_full, cpr_TrkDe_80m70p, HS cuts: chi2XY 157, hitRatio 82, p 58, p+hitRatio 28, nSH+hitRatio 25, chi2ZPhi 19
- omar_full, cpr_TrkDe_80m70p, KS cuts: nactive 60, nactive+p 7, nactive+momErr 5, p 4, nactive+p+momErr 3, nactive+chi2dof 3
- omar_full, apr_TrkDe_80m70p_D0200, KS cuts: d0 3, nactive+momErr 2, nactive+p 2, nactive 2, nactive+momErr+d0 2
- ks12, cpr_TrkDe_80m70p OR apr_TrkDe_80m70p_D0200 lost, stages (path 1/path 2): TC/HS cuts 197, HS cuts/HS cuts 144, KS cuts/HS cuts 34, no helix/HS cuts 32, TC/KS cuts 25, HS cuts/KS cuts 24
- ks12, cpr_TrkDe_80m70p, HS cuts: chi2XY 174, hitRatio 94, p 56, p+hitRatio 25, nSH+hitRatio 24, chi2ZPhi 21
- ks12, cpr_TrkDe_80m70p, KS cuts: nactive 83, nactive+p 8, nactive+momErr 8, p 7, chi2dof 3, nactive+p+momErr 3
- ks12, apr_TrkDe_80m70p_D0200, HS cuts: lambda 213, hitRatio 153, d0 146, p 127, lambda+p 108, lambda+hitRatio 83
- ks12, apr_TrkDe_80m70p_D0200, KS cuts: nactive 158, nactive+momErr 18, nactive+momErr+d0 8, nactive+p+d0 7, nactive+p 2, chi2dof 2
- joint, cpr_TrkDe_80m70p OR apr_TrkDe_80m70p_D0200 lost, stages (path 1/path 2): TC/no helix 35, HS cuts/no helix 21, KS cuts/no helix 12, no helix/no helix 8, TC/KS cuts 5, no fit/no helix 4
- joint, cpr_TrkDe_80m70p, HS cuts: chi2XY 174, hitRatio 94, p 56, p+hitRatio 25, nSH+hitRatio 24, chi2ZPhi 21
- joint, cpr_TrkDe_80m70p, KS cuts: nactive 29, nactive+p 8, nactive+momErr 8, p 7, chi2dof 5, nactive+p+momErr 3
- joint, apr_TrkDe_80m70p_D0200, KS cuts: nactive 6, d0 6, p 5, nactive+momErr+d0 3, nactive+momErr 2, momErr 1
- joint_ks12, cpr_TrkDe_80m70p OR apr_TrkDe_80m70p_D0200 lost, stages (path 1/path 2): TC/no helix 35, HS cuts/no helix 21, KS cuts/no helix 17, no helix/no helix 8, TC/KS cuts 7, HS cuts/KS cuts 5
- joint_ks12, cpr_TrkDe_80m70p, HS cuts: chi2XY 174, hitRatio 94, p 56, p+hitRatio 25, nSH+hitRatio 24, chi2ZPhi 21
- joint_ks12, cpr_TrkDe_80m70p, KS cuts: nactive 83, nactive+p 8, nactive+momErr 8, p 7, chi2dof 3, nactive+p+momErr 3
- joint_ks12, apr_TrkDe_80m70p_D0200, KS cuts: nactive 13, d0 4, nactive+momErr 3, nactive+momErr+d0 3, nactive+d0 3, p 3
- joint_retry, cpr_TrkDe_80m70p OR apr_TrkDe_80m70p_D0200 lost, stages (path 1/path 2): TC/no helix 35, HS cuts/no helix 21, KS cuts/no helix 12, no helix/no helix 8, no fit/no helix 4, TC/KS cuts 4
- joint_retry, cpr_TrkDe_80m70p, HS cuts: chi2XY 174, hitRatio 94, p 56, p+hitRatio 25, nSH+hitRatio 24, chi2ZPhi 21
- joint_retry, cpr_TrkDe_80m70p, KS cuts: nactive 29, nactive+p 8, nactive+momErr 8, p 7, chi2dof 5, nactive+p+momErr 3
- joint_retry, apr_TrkDe_80m70p_D0200, KS cuts: d0 5, p 4, nactive 4, nactive+momErr+d0 3, nactive+momErr 2, momErr 1
- joint_ks12_retry, cpr_TrkDe_80m70p OR apr_TrkDe_80m70p_D0200 lost, stages (path 1/path 2): TC/no helix 35, HS cuts/no helix 21, KS cuts/no helix 17, no helix/no helix 8, TC/KS cuts 7, HS cuts/KS cuts 5
- joint_ks12_retry, cpr_TrkDe_80m70p, HS cuts: chi2XY 174, hitRatio 94, p 56, p+hitRatio 25, nSH+hitRatio 24, chi2ZPhi 21
- joint_ks12_retry, cpr_TrkDe_80m70p, KS cuts: nactive 83, nactive+p 8, nactive+momErr 8, p 7, chi2dof 3, nactive+p+momErr 3
- joint_ks12_retry, apr_TrkDe_80m70p_D0200, KS cuts: nactive 12, d0 5, nactive+momErr 3, nactive+momErr+d0 3, p 3, nactive+p 2
- reco_joint, cpr_TrkDe_80m70p OR apr_TrkDe_80m70p_D0200 lost, stages (path 1/path 2): TC/HS cuts 272, HS cuts/HS cuts 228, no helix/HS cuts 57, HS cuts/no helix 37, TC/no helix 32, no fit/HS cuts 32
- reco_joint, cpr_TrkDe_80m70p, HS cuts: chi2XY 180, hitRatio 125, p 83, p+hitRatio 47, nSH+hitRatio 38, chi2ZPhi 24
- reco_joint, cpr_TrkDe_80m70p, KS cuts: nactive 40, nactive+momErr 12, nactive+p 9, p 8, chi2dof 5, nactive+p+momErr 4
- reco_joint, apr_TrkDe_80m70p_D0200, HS cuts: lambda 253, hitRatio 179, d0 161, lambda+p 152, p 144, lambda+hitRatio 99
- reco_joint, apr_TrkDe_80m70p_D0200, KS cuts: nactive 65, nactive+momErr 20, nactive+momErr+d0 8, nactive+p+d0 7, p 4, nactive+p 4
- reco_merged, cpr_TrkDe_80m70p OR apr_TrkDe_80m70p_D0200 lost, stages (path 1/path 2): HS cuts/HS cuts 161, TC/HS cuts 92, no helix/HS cuts 32, HS cuts/no helix 20, no fit/HS cuts 19, TC/no helix 14
- reco_merged, cpr_TrkDe_80m70p, HS cuts: chi2XY 157, hitRatio 82, p 58, p+hitRatio 28, nSH+hitRatio 25, chi2ZPhi 19
- reco_merged, cpr_TrkDe_80m70p, KS cuts: nactive 26, nactive+p 7, nactive+momErr 5, p 4, chi2dof 3, nactive+p+momErr 3
- reco_merged, apr_TrkDe_80m70p_D0200, HS cuts: lambda 184, hitRatio 124, d0 116, lambda+p 110, p 102, lambda+hitRatio 63
- reco_merged, apr_TrkDe_80m70p_D0200, KS cuts: nactive 39, nactive+momErr 12, nactive+momErr+d0 5, nactive+p+d0 4, p 2, momErr 1
- v02_prop, cpr_TrkDe_80m70p OR apr_TrkDe_80m70p_D0200 lost, stages (path 1/path 2): TC/HS cuts 142, HS cuts/HS cuts 106, no helix/HS cuts 29, KS cuts/HS cuts 15, HS cuts/KS cuts 14, HS cuts/no helix 12
- v02_prop, cpr_TrkDe_80m70p, HS cuts: chi2XY 174, hitRatio 94, p 56, p+hitRatio 25, nSH+hitRatio 24, chi2ZPhi 21
- v02_prop, cpr_TrkDe_80m70p, KS cuts: nactive 29, nactive+p 8, nactive+momErr 8, p 7, chi2dof 5, nactive+p+momErr 3
- v02_prop, apr_TrkDe_80m70p_D0200, HS cuts: d0 179, lambda 144, p 119, lambda+p 80, chi2XY 73, hitRatio 66
- v02_prop, apr_TrkDe_80m70p_D0200, KS cuts: nactive 45, nactive+momErr+d0 9, nactive+momErr 7, nactive+p+d0 5, nactive+d0 3, nactive+p+momErr+d0 3

### CeP

Events with an Offline track of the same configuration (reconstructable level); each path classified by the last stage reached (stage jobs, debug output). Cells: events (percent).

| path: stage | nominal | omar_full | ks12 | joint | joint_ks12 | joint_retry | joint_ks12_retry | reco_joint | reco_merged | v02_prop |
|---|---|---|---|---|---|---|---|---|---|---|
| cpr_TrkDe_80m70p: pass | 3380 (71.1%) | 2900 (74.5%) | 3344 (70.3%) | 3380 (71.1%) | 3344 (70.3%) | 3380 (71.1%) | 3344 (70.3%) | 3660 (64.6%) | 2922 (75.1%) | 3380 (71.1%) |
| cpr_TrkDe_80m70p: TC | 689 (14.5%) | 304 (7.8%) | 689 (14.5%) | 689 (14.5%) | 689 (14.5%) | 689 (14.5%) | 689 (14.5%) | 931 (16.4%) | 304 (7.8%) | 689 (14.5%) |
| cpr_TrkDe_80m70p: no helix | 99 (2.1%) | 87 (2.2%) | 99 (2.1%) | 99 (2.1%) | 99 (2.1%) | 99 (2.1%) | 99 (2.1%) | 186 (3.3%) | 87 (2.2%) | 99 (2.1%) |
| cpr_TrkDe_80m70p: HS cuts | 437 (9.2%) | 438 (11.3%) | 437 (9.2%) | 437 (9.2%) | 437 (9.2%) | 437 (9.2%) | 437 (9.2%) | 659 (11.6%) | 438 (11.3%) | 437 (9.2%) |
| cpr_TrkDe_80m70p: no fit | 86 (1.8%) | 88 (2.3%) | 86 (1.8%) | 86 (1.8%) | 86 (1.8%) | 86 (1.8%) | 86 (1.8%) | 130 (2.3%) | 88 (2.3%) | 86 (1.8%) |
| cpr_TrkDe_80m70p: KS cuts | 58 (1.2%) | 68 (1.7%) | 94 (2.0%) | 58 (1.2%) | 94 (2.0%) | 58 (1.2%) | 94 (2.0%) | 86 (1.5%) | 46 (1.2%) | 58 (1.2%) |
| cpr_TrkDe_80m70p: other | 7 (0.1%) | 8 (0.2%) | 7 (0.1%) | 7 (0.1%) | 7 (0.1%) | 7 (0.1%) | 7 (0.1%) | 11 (0.2%) | 8 (0.2%) | 7 (0.1%) |
| apr_TrkDe_80m70p_D0200: pass | 3073 (64.6%) | 3811 (97.9%) | 3004 (63.2%) | 4577 (96.2%) | 4567 (96.0%) | 4581 (96.3%) | 4572 (96.1%) | 3262 (57.6%) | 2503 (64.3%) | 3662 (77.0%) |
| apr_TrkDe_80m70p_D0200: TC | 21 (0.4%) | 1 (0.0%) | 21 (0.4%) | 3 (0.1%) | 3 (0.1%) | 3 (0.1%) | 3 (0.1%) | 25 (0.4%) | 10 (0.3%) | 21 (0.4%) |
| apr_TrkDe_80m70p_D0200: no helix | 230 (4.8%) | 69 (1.8%) | 230 (4.8%) | 151 (3.2%) | 151 (3.2%) | 151 (3.2%) | 151 (3.2%) | 373 (6.6%) | 185 (4.8%) | 142 (3.0%) |
| apr_TrkDe_80m70p_D0200: HS cuts | 1270 (26.7%) | 0 (0.0%) | 1270 (26.7%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 1785 (31.5%) | 1073 (27.6%) | 812 (17.1%) |
| apr_TrkDe_80m70p_D0200: no fit | 72 (1.5%) | 1 (0.0%) | 72 (1.5%) | 3 (0.1%) | 3 (0.1%) | 3 (0.1%) | 3 (0.1%) | 94 (1.7%) | 54 (1.4%) | 48 (1.0%) |
| apr_TrkDe_80m70p_D0200: KS cuts | 84 (1.8%) | 11 (0.3%) | 153 (3.2%) | 22 (0.5%) | 32 (0.7%) | 18 (0.4%) | 27 (0.6%) | 114 (2.0%) | 61 (1.6%) | 66 (1.4%) |
| apr_TrkDe_80m70p_D0200: other | 6 (0.1%) | 0 (0.0%) | 6 (0.1%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 10 (0.2%) | 7 (0.2%) | 5 (0.1%) |
| **cpr_TrkDe_80m70p OR apr_TrkDe_80m70p_D0200: lost** | 613 (12.9%) | 53 (1.4%) | 662 (13.9%) | 118 (2.5%) | 126 (2.6%) | 115 (2.4%) | 122 (2.6%) | 1138 (20.1%) | 516 (13.3%) | 441 (9.3%) |
| Offline events in the stage log | 4756 | 3893 | 4756 | 4756 | 4756 | 4756 | 4756 | 5663 | 3893 | 4756 |

- nominal, cpr_TrkDe_80m70p OR apr_TrkDe_80m70p_D0200 lost, stages (path 1/path 2): TC/HS cuts 205, HS cuts/HS cuts 164, no helix/HS cuts 34, HS cuts/no helix 34, TC/no helix 28, no fit/HS cuts 28
- nominal, cpr_TrkDe_80m70p, HS cuts: chi2XY 153, hitRatio 93, p 49, nSH+hitRatio 33, chi2ZPhi 22, p+hitRatio 21
- nominal, cpr_TrkDe_80m70p, KS cuts: nactive 26, nactive+momErr 19, nactive+p 5, nactive+p+momErr 3, p 3, momErr 2
- nominal, cpr_TrkDe_80m70p, other: helix passes listed cuts 7
- nominal, apr_TrkDe_80m70p_D0200, HS cuts: lambda 282, lambda+hitRatio 136, d0 121, lambda+p 111, hitRatio 97, p 79
- nominal, apr_TrkDe_80m70p_D0200, KS cuts: nactive 48, nactive+momErr 11, nactive+momErr+d0 7, nactive+p+d0 6, momErr 3, nactive+d0 3
- nominal, apr_TrkDe_80m70p_D0200, other: helix passes listed cuts 6
- omar_full, cpr_TrkDe_80m70p OR apr_TrkDe_80m70p_D0200 lost, stages (path 1/path 2): TC/no helix 18, HS cuts/no helix 17, no helix/no helix 6, TC/KS cuts 3, KS cuts/no helix 2, no fit/no helix 1
- omar_full, cpr_TrkDe_80m70p, HS cuts: chi2XY 137, hitRatio 85, p 54, nSH+hitRatio 37, p+hitRatio 32, chi2ZPhi 22
- omar_full, cpr_TrkDe_80m70p, KS cuts: nactive 48, nactive+momErr 12, nactive+p 5, nactive+p+momErr 2, p 1
- omar_full, cpr_TrkDe_80m70p, other: helix passes listed cuts 8
- omar_full, apr_TrkDe_80m70p_D0200, KS cuts: nactive 4, nactive+momErr+d0 2, nactive+momErr 2, nactive+d0 1, nactive+p 1, nactive+p+momErr 1
- ks12, cpr_TrkDe_80m70p OR apr_TrkDe_80m70p_D0200 lost, stages (path 1/path 2): TC/HS cuts 205, HS cuts/HS cuts 164, no helix/HS cuts 34, HS cuts/no helix 34, KS cuts/HS cuts 32, TC/no helix 28
- ks12, cpr_TrkDe_80m70p, HS cuts: chi2XY 153, hitRatio 93, p 49, nSH+hitRatio 33, chi2ZPhi 22, p+hitRatio 21
- ks12, cpr_TrkDe_80m70p, KS cuts: nactive 62, nactive+momErr 21, nactive+p 6, nactive+p+momErr 3, p 2
- ks12, cpr_TrkDe_80m70p, other: helix passes listed cuts 7
- ks12, apr_TrkDe_80m70p_D0200, HS cuts: lambda 282, lambda+hitRatio 136, d0 121, lambda+p 111, hitRatio 97, p 79
- ks12, apr_TrkDe_80m70p_D0200, KS cuts: nactive 117, nactive+momErr 14, nactive+momErr+d0 7, nactive+p+d0 6, nactive+d0 3, nactive+p+momErr+d0 2
- ks12, apr_TrkDe_80m70p_D0200, other: helix passes listed cuts 6
- joint, cpr_TrkDe_80m70p OR apr_TrkDe_80m70p_D0200 lost, stages (path 1/path 2): TC/no helix 58, HS cuts/no helix 21, no helix/no helix 10, TC/KS cuts 7, KS cuts/no helix 6, no fit/no helix 4
- joint, cpr_TrkDe_80m70p, HS cuts: chi2XY 153, hitRatio 93, p 49, nSH+hitRatio 33, chi2ZPhi 22, p+hitRatio 21
- joint, cpr_TrkDe_80m70p, KS cuts: nactive 26, nactive+momErr 19, nactive+p 5, nactive+p+momErr 3, p 3, momErr 2
- joint, cpr_TrkDe_80m70p, other: helix passes listed cuts 7
- joint, apr_TrkDe_80m70p_D0200, KS cuts: nactive 10, d0 4, nactive+d0 2, nactive+momErr+d0 2, nactive+momErr 2, p+d0 1
- joint_ks12, cpr_TrkDe_80m70p OR apr_TrkDe_80m70p_D0200 lost, stages (path 1/path 2): TC/no helix 58, HS cuts/no helix 21, no helix/no helix 10, TC/KS cuts 9, KS cuts/no helix 6, KS cuts/KS cuts 5
- joint_ks12, cpr_TrkDe_80m70p, HS cuts: chi2XY 153, hitRatio 93, p 49, nSH+hitRatio 33, chi2ZPhi 22, p+hitRatio 21
- joint_ks12, cpr_TrkDe_80m70p, KS cuts: nactive 62, nactive+momErr 21, nactive+p 6, nactive+p+momErr 3, p 2
- joint_ks12, cpr_TrkDe_80m70p, other: helix passes listed cuts 7
- joint_ks12, apr_TrkDe_80m70p_D0200, KS cuts: nactive 20, d0 3, nactive+d0 3, nactive+momErr+d0 2, nactive+momErr 2, p+d0 1
- joint_retry, cpr_TrkDe_80m70p OR apr_TrkDe_80m70p_D0200 lost, stages (path 1/path 2): TC/no helix 58, HS cuts/no helix 21, no helix/no helix 10, KS cuts/no helix 6, TC/KS cuts 5, no fit/no helix 4
- joint_retry, cpr_TrkDe_80m70p, HS cuts: chi2XY 153, hitRatio 93, p 49, nSH+hitRatio 33, chi2ZPhi 22, p+hitRatio 21
- joint_retry, cpr_TrkDe_80m70p, KS cuts: nactive 26, nactive+momErr 19, nactive+p 5, nactive+p+momErr 3, p 3, momErr 2
- joint_retry, cpr_TrkDe_80m70p, other: helix passes listed cuts 7
- joint_retry, apr_TrkDe_80m70p_D0200, KS cuts: nactive 7, d0 3, nactive+d0 2, nactive+momErr+d0 2, nactive+momErr 2, p+d0 1
- joint_ks12_retry, cpr_TrkDe_80m70p OR apr_TrkDe_80m70p_D0200 lost, stages (path 1/path 2): TC/no helix 58, HS cuts/no helix 21, no helix/no helix 10, TC/KS cuts 6, KS cuts/no helix 6, no fit/no helix 4
- joint_ks12_retry, cpr_TrkDe_80m70p, HS cuts: chi2XY 153, hitRatio 93, p 49, nSH+hitRatio 33, chi2ZPhi 22, p+hitRatio 21
- joint_ks12_retry, cpr_TrkDe_80m70p, KS cuts: nactive 62, nactive+momErr 21, nactive+p 6, nactive+p+momErr 3, p 2
- joint_ks12_retry, cpr_TrkDe_80m70p, other: helix passes listed cuts 7
- joint_ks12_retry, apr_TrkDe_80m70p_D0200, KS cuts: nactive 16, nactive+d0 3, d0 2, nactive+momErr+d0 2, nactive+momErr 2, p+d0 1
- reco_joint, cpr_TrkDe_80m70p OR apr_TrkDe_80m70p_D0200 lost, stages (path 1/path 2): TC/HS cuts 354, HS cuts/HS cuts 301, no helix/HS cuts 79, HS cuts/no helix 77, TC/no helix 62, no fit/HS cuts 56
- reco_joint, cpr_TrkDe_80m70p, HS cuts: chi2XY 182, hitRatio 145, p 77, nSH+hitRatio 55, p+hitRatio 54, chi2ZPhi+hitRatio 33
- reco_joint, cpr_TrkDe_80m70p, KS cuts: nactive 47, nactive+momErr 23, nactive+p 7, nactive+p+momErr 3, momErr 3, p 3
- reco_joint, cpr_TrkDe_80m70p, other: helix passes listed cuts 10, seed passes listed cuts 1
- reco_joint, apr_TrkDe_80m70p_D0200, HS cuts: lambda 378, lambda+p 186, lambda+hitRatio 179, d0 148, hitRatio 127, p 104
- reco_joint, apr_TrkDe_80m70p_D0200, KS cuts: nactive 61, nactive+momErr 15, nactive+momErr+d0 10, nactive+p+d0 10, nactive+d0 4, momErr 3
- reco_joint, apr_TrkDe_80m70p_D0200, other: helix passes listed cuts 10
- reco_merged, cpr_TrkDe_80m70p OR apr_TrkDe_80m70p_D0200 lost, stages (path 1/path 2): HS cuts/HS cuts 186, TC/HS cuts 107, HS cuts/no helix 40, no helix/HS cuts 36, no fit/HS cuts 35, KS cuts/HS cuts 25
- reco_merged, cpr_TrkDe_80m70p, HS cuts: chi2XY 137, hitRatio 85, p 54, nSH+hitRatio 37, p+hitRatio 32, chi2ZPhi 22
- reco_merged, cpr_TrkDe_80m70p, KS cuts: nactive 26, nactive+momErr 11, nactive+p 4, nactive+p+momErr 2, p 2, momErr 1
- reco_merged, cpr_TrkDe_80m70p, other: helix passes listed cuts 8
- reco_merged, apr_TrkDe_80m70p_D0200, HS cuts: lambda 238, lambda+hitRatio 115, lambda+p 102, hitRatio 85, d0 81, p 68
- reco_merged, apr_TrkDe_80m70p_D0200, KS cuts: nactive 28, nactive+p+d0 9, nactive+momErr 8, nactive+momErr+d0 5, nactive+d0 3, momErr 2
- reco_merged, apr_TrkDe_80m70p_D0200, other: helix passes listed cuts 7
- v02_prop, cpr_TrkDe_80m70p OR apr_TrkDe_80m70p_D0200 lost, stages (path 1/path 2): TC/HS cuts 144, HS cuts/HS cuts 128, no helix/HS cuts 26, no fit/HS cuts 21, HS cuts/no helix 20, TC/no helix 17
- v02_prop, cpr_TrkDe_80m70p, HS cuts: chi2XY 153, hitRatio 93, p 49, nSH+hitRatio 33, chi2ZPhi 22, p+hitRatio 21
- v02_prop, cpr_TrkDe_80m70p, KS cuts: nactive 26, nactive+momErr 19, nactive+p 5, nactive+p+momErr 3, p 3, momErr 2
- v02_prop, cpr_TrkDe_80m70p, other: helix passes listed cuts 7
- v02_prop, apr_TrkDe_80m70p_D0200, HS cuts: lambda 203, d0 133, p 79, lambda+p 73, hitRatio 49, lambda+hitRatio 45
- v02_prop, apr_TrkDe_80m70p_D0200, KS cuts: nactive 31, nactive+momErr 10, nactive+momErr+d0 7, nactive+d0 4, nactive+p+momErr+d0 4, nactive+p+d0 2
- v02_prop, apr_TrkDe_80m70p_D0200, other: helix passes listed cuts 5

## 4. Offline momentum resolution at the tracker entrance

### CeM

dp = p_fit - p_MC at TT_Front of the CE track; sigma68 = half the 16-84% range [MeV/c]; tail = fraction with |dp| > 1 MeV/c. Quality = nactive/nhits > 0.8, fitcon > 0.001, t0err < 0.9 ns, momerr < 0.5 MeV/c. Cells: sigma68 / tail (tracks).

| selection | nominal | omar_full | ks12 | joint | joint_ks12 | joint_retry | joint_ks12_retry | reco_joint | reco_merged | v02_prop |
|---|---|---|---|---|---|---|---|---|---|---|
| all | 0.36 / 11.4% (7723) | 0.28 / 5.2% (6126) | 0.36 / 11.4% (7723) | 0.36 / 11.4% (7723) | 0.36 / 11.4% (7723) | 0.36 / 11.4% (7723) | 0.36 / 11.4% (7723) | 0.38 / 12.2% (8658) | 0.28 / 5.2% (6126) | 0.36 / 11.4% (7723) |
| quality | 0.25 / 3.9% (5056) | 0.28 / 5.2% (6126) | 0.25 / 3.9% (5056) | 0.25 / 3.9% (5056) | 0.25 / 3.9% (5056) | 0.25 / 3.9% (5056) | 0.25 / 3.9% (5056) | 0.26 / 4.5% (5573) | 0.28 / 5.2% (6126) | 0.25 / 3.9% (5056) |
| quality: fraction kept | 65% | 100% | 65% | 65% | 65% | 65% | 65% | 64% | 100% | 65% |

By N(active) region, all tracks:

| region | nominal | omar_full | ks12 | joint | joint_ks12 | joint_retry | joint_ks12_retry | reco_joint | reco_merged | v02_prop |
|---|---|---|---|---|---|---|---|---|---|---|
| N(active) <15 | 1.70 / 45.5% (690) | 0.45 / 6.8% (147) | 1.70 / 45.5% (690) | 1.70 / 45.5% (690) | 1.70 / 45.5% (690) | 1.70 / 45.5% (690) | 1.70 / 45.5% (690) | 1.31 / 41.3% (1047) | 0.45 / 6.8% (147) | 1.70 / 45.5% (690) |
| N(active) 15-19 | 0.55 / 15.0% (1140) | 0.41 / 6.4% (769) | 0.55 / 15.0% (1140) | 0.55 / 15.0% (1140) | 0.55 / 15.0% (1140) | 0.55 / 15.0% (1140) | 0.55 / 15.0% (1140) | 0.53 / 14.4% (1338) | 0.41 / 6.4% (769) | 0.55 / 15.0% (1140) |
| N(active) 20-24 | 0.37 / 8.3% (1406) | 0.34 / 5.9% (1243) | 0.37 / 8.3% (1406) | 0.37 / 8.3% (1406) | 0.37 / 8.3% (1406) | 0.37 / 8.3% (1406) | 0.37 / 8.3% (1406) | 0.38 / 7.9% (1575) | 0.34 / 5.9% (1243) | 0.37 / 8.3% (1406) |
| N(active) 25-29 | 0.30 / 6.5% (1398) | 0.27 / 5.2% (1240) | 0.30 / 6.5% (1398) | 0.30 / 6.5% (1398) | 0.30 / 6.5% (1398) | 0.30 / 6.5% (1398) | 0.30 / 6.5% (1398) | 0.31 / 7.2% (1458) | 0.27 / 5.2% (1240) | 0.30 / 6.5% (1398) |
| N(active) 30-39 | 0.25 / 6.4% (2151) | 0.23 / 4.7% (1917) | 0.25 / 6.4% (2151) | 0.25 / 6.4% (2151) | 0.25 / 6.4% (2151) | 0.25 / 6.4% (2151) | 0.25 / 6.4% (2151) | 0.25 / 6.5% (2241) | 0.23 / 4.7% (1917) | 0.25 / 6.4% (2151) |
| N(active) >=40 | 0.24 / 5.2% (938) | 0.22 / 4.1% (810) | 0.24 / 5.2% (938) | 0.24 / 5.2% (938) | 0.24 / 5.2% (938) | 0.24 / 5.2% (938) | 0.24 / 5.2% (938) | 0.24 / 5.4% (999) | 0.22 / 4.1% (810) | 0.24 / 5.2% (938) |

By N(active) region, quality cuts:

| region | nominal | omar_full | ks12 | joint | joint_ks12 | joint_retry | joint_ks12_retry | reco_joint | reco_merged | v02_prop |
|---|---|---|---|---|---|---|---|---|---|---|
| N(active) <15 | 0.44 / 7.9% (89) [13% kept] | 0.45 / 6.8% (147) [100% kept] | 0.44 / 7.9% (89) [13% kept] | 0.44 / 7.9% (89) [13% kept] | 0.44 / 7.9% (89) [13% kept] | 0.44 / 7.9% (89) [13% kept] | 0.44 / 7.9% (89) [13% kept] | 0.43 / 7.9% (151) [14% kept] | 0.45 / 6.8% (147) [100% kept] | 0.44 / 7.9% (89) [13% kept] |
| N(active) 15-19 | 0.36 / 5.3% (563) [49% kept] | 0.41 / 6.4% (769) [100% kept] | 0.36 / 5.3% (563) [49% kept] | 0.36 / 5.3% (563) [49% kept] | 0.36 / 5.3% (563) [49% kept] | 0.36 / 5.3% (563) [49% kept] | 0.36 / 5.3% (563) [49% kept] | 0.38 / 6.1% (692) [52% kept] | 0.41 / 6.4% (769) [100% kept] | 0.36 / 5.3% (563) [49% kept] |
| N(active) 20-24 | 0.31 / 4.1% (972) [69% kept] | 0.34 / 5.9% (1243) [100% kept] | 0.31 / 4.1% (972) [69% kept] | 0.31 / 4.1% (972) [69% kept] | 0.31 / 4.1% (972) [69% kept] | 0.31 / 4.1% (972) [69% kept] | 0.31 / 4.1% (972) [69% kept] | 0.32 / 5.1% (1123) [71% kept] | 0.34 / 5.9% (1243) [100% kept] | 0.31 / 4.1% (972) [69% kept] |
| N(active) 25-29 | 0.25 / 3.6% (1052) [75% kept] | 0.27 / 5.2% (1240) [100% kept] | 0.25 / 3.6% (1052) [75% kept] | 0.25 / 3.6% (1052) [75% kept] | 0.25 / 3.6% (1052) [75% kept] | 0.25 / 3.6% (1052) [75% kept] | 0.25 / 3.6% (1052) [75% kept] | 0.26 / 4.1% (1112) [76% kept] | 0.27 / 5.2% (1240) [100% kept] | 0.25 / 3.6% (1052) [75% kept] |
| N(active) 30-39 | 0.22 / 3.7% (1675) [78% kept] | 0.23 / 4.7% (1917) [100% kept] | 0.22 / 3.7% (1675) [78% kept] | 0.22 / 3.7% (1675) [78% kept] | 0.22 / 3.7% (1675) [78% kept] | 0.22 / 3.7% (1675) [78% kept] | 0.22 / 3.7% (1675) [78% kept] | 0.22 / 3.8% (1754) [78% kept] | 0.23 / 4.7% (1917) [100% kept] | 0.22 / 3.7% (1675) [78% kept] |
| N(active) >=40 | 0.21 / 3.0% (705) [75% kept] | 0.22 / 4.1% (810) [100% kept] | 0.21 / 3.0% (705) [75% kept] | 0.21 / 3.0% (705) [75% kept] | 0.21 / 3.0% (705) [75% kept] | 0.21 / 3.0% (705) [75% kept] | 0.21 / 3.0% (705) [75% kept] | 0.21 / 3.4% (741) [74% kept] | 0.22 / 4.1% (810) [100% kept] | 0.21 / 3.0% (705) [75% kept] |

### CeP

dp = p_fit - p_MC at TT_Front of the CE track; sigma68 = half the 16-84% range [MeV/c]; tail = fraction with |dp| > 1 MeV/c. Quality = nactive/nhits > 0.8, fitcon > 0.001, t0err < 0.9 ns, momerr < 0.5 MeV/c. Cells: sigma68 / tail (tracks).

| selection | nominal | omar_full | ks12 | joint | joint_ks12 | joint_retry | joint_ks12_retry | reco_joint | reco_merged | v02_prop |
|---|---|---|---|---|---|---|---|---|---|---|
| all | 0.53 / 17.4% (5786) | 0.34 / 5.6% (4007) | 0.53 / 17.4% (5786) | 0.53 / 17.4% (5786) | 0.53 / 17.4% (5786) | 0.53 / 17.4% (5786) | 0.53 / 17.4% (5786) | 0.62 / 20.9% (7449) | 0.34 / 5.6% (4007) | 0.53 / 17.4% (5786) |
| quality | 0.31 / 4.3% (3080) | 0.34 / 5.6% (4007) | 0.31 / 4.3% (3080) | 0.31 / 4.3% (3080) | 0.31 / 4.3% (3080) | 0.31 / 4.3% (3080) | 0.31 / 4.3% (3080) | 0.33 / 5.0% (3695) | 0.34 / 5.6% (4007) | 0.31 / 4.3% (3080) |
| quality: fraction kept | 53% | 100% | 53% | 53% | 53% | 53% | 53% | 50% | 100% | 53% |

By N(active) region, all tracks:

| region | nominal | omar_full | ks12 | joint | joint_ks12 | joint_retry | joint_ks12_retry | reco_joint | reco_merged | v02_prop |
|---|---|---|---|---|---|---|---|---|---|---|
| N(active) <15 | 2.08 / 53.2% (1027) | 0.45 / 12.3% (114) | 2.08 / 53.2% (1027) | 2.08 / 53.2% (1027) | 2.08 / 53.2% (1027) | 2.08 / 53.2% (1027) | 2.08 / 53.2% (1027) | 2.00 / 52.9% (1781) | 0.45 / 12.3% (114) | 2.08 / 53.2% (1027) |
| N(active) 15-19 | 0.64 / 17.8% (1339) | 0.43 / 7.2% (775) | 0.64 / 17.8% (1339) | 0.64 / 17.8% (1339) | 0.64 / 17.8% (1339) | 0.64 / 17.8% (1339) | 0.64 / 17.8% (1339) | 0.68 / 19.6% (1742) | 0.43 / 7.2% (775) | 0.64 / 17.8% (1339) |
| N(active) 20-24 | 0.40 / 8.4% (1312) | 0.36 / 5.5% (1152) | 0.40 / 8.4% (1312) | 0.40 / 8.4% (1312) | 0.40 / 8.4% (1312) | 0.40 / 8.4% (1312) | 0.40 / 8.4% (1312) | 0.42 / 8.4% (1567) | 0.36 / 5.5% (1152) | 0.40 / 8.4% (1312) |
| N(active) 25-29 | 0.33 / 5.7% (1072) | 0.31 / 4.6% (994) | 0.33 / 5.7% (1072) | 0.33 / 5.7% (1072) | 0.33 / 5.7% (1072) | 0.33 / 5.7% (1072) | 0.33 / 5.7% (1072) | 0.35 / 6.5% (1212) | 0.31 / 4.6% (994) | 0.33 / 5.7% (1072) |
| N(active) 30-39 | 0.27 / 4.7% (942) | 0.26 / 4.7% (885) | 0.27 / 4.7% (942) | 0.27 / 4.7% (942) | 0.27 / 4.7% (942) | 0.27 / 4.7% (942) | 0.27 / 4.7% (942) | 0.28 / 5.2% (1043) | 0.26 / 4.7% (885) | 0.27 / 4.7% (942) |
| N(active) >=40 | 0.35 / 6.4% (94) | 0.22 / 4.6% (87) | 0.35 / 6.4% (94) | 0.35 / 6.4% (94) | 0.35 / 6.4% (94) | 0.35 / 6.4% (94) | 0.35 / 6.4% (94) | 0.34 / 6.7% (104) | 0.22 / 4.6% (87) | 0.35 / 6.4% (94) |

By N(active) region, quality cuts:

| region | nominal | omar_full | ks12 | joint | joint_ks12 | joint_retry | joint_ks12_retry | reco_joint | reco_merged | v02_prop |
|---|---|---|---|---|---|---|---|---|---|---|
| N(active) <15 | 0.49 / 10.3% (68) [7% kept] | 0.45 / 12.3% (114) [100% kept] | 0.49 / 10.3% (68) [7% kept] | 0.49 / 10.3% (68) [7% kept] | 0.49 / 10.3% (68) [7% kept] | 0.49 / 10.3% (68) [7% kept] | 0.49 / 10.3% (68) [7% kept] | 0.44 / 10.1% (109) [6% kept] | 0.45 / 12.3% (114) [100% kept] | 0.49 / 10.3% (68) [7% kept] |
| N(active) 15-19 | 0.42 / 5.6% (517) [39% kept] | 0.43 / 7.2% (775) [100% kept] | 0.42 / 5.6% (517) [39% kept] | 0.42 / 5.6% (517) [39% kept] | 0.42 / 5.6% (517) [39% kept] | 0.42 / 5.6% (517) [39% kept] | 0.42 / 5.6% (517) [39% kept] | 0.42 / 6.9% (700) [40% kept] | 0.43 / 7.2% (775) [100% kept] | 0.42 / 5.6% (517) [39% kept] |
| N(active) 20-24 | 0.33 / 4.6% (844) [64% kept] | 0.36 / 5.5% (1152) [100% kept] | 0.33 / 4.6% (844) [64% kept] | 0.33 / 4.6% (844) [64% kept] | 0.33 / 4.6% (844) [64% kept] | 0.33 / 4.6% (844) [64% kept] | 0.33 / 4.6% (844) [64% kept] | 0.35 / 4.6% (1057) [67% kept] | 0.36 / 5.5% (1152) [100% kept] | 0.33 / 4.6% (844) [64% kept] |
| N(active) 25-29 | 0.29 / 3.7% (814) [76% kept] | 0.31 / 4.6% (994) [100% kept] | 0.29 / 3.7% (814) [76% kept] | 0.29 / 3.7% (814) [76% kept] | 0.29 / 3.7% (814) [76% kept] | 0.29 / 3.7% (814) [76% kept] | 0.29 / 3.7% (814) [76% kept] | 0.31 / 4.4% (925) [76% kept] | 0.31 / 4.6% (994) [100% kept] | 0.29 / 3.7% (814) [76% kept] |
| N(active) 30-39 | 0.26 / 3.1% (763) [81% kept] | 0.26 / 4.7% (885) [100% kept] | 0.26 / 3.1% (763) [81% kept] | 0.26 / 3.1% (763) [81% kept] | 0.26 / 3.1% (763) [81% kept] | 0.26 / 3.1% (763) [81% kept] | 0.26 / 3.1% (763) [81% kept] | 0.26 / 3.6% (826) [79% kept] | 0.26 / 4.7% (885) [100% kept] | 0.26 / 3.1% (763) [81% kept] |
| N(active) >=40 | 0.23 / 4.1% (74) [79% kept] | 0.22 / 4.6% (87) [100% kept] | 0.23 / 4.1% (74) [79% kept] | 0.23 / 4.1% (74) [79% kept] | 0.23 / 4.1% (74) [79% kept] | 0.23 / 4.1% (74) [79% kept] | 0.23 / 4.1% (74) [79% kept] | 0.22 / 5.1% (78) [75% kept] | 0.22 / 4.6% (87) [100% kept] | 0.23 / 4.1% (74) [79% kept] |

## 5. Cosmic signal efficiency

### Cosmic

Signal particle p > 75 MeV/c; percent of the category's MC-triggerable events ± binomial error, (x%) = fraction of nominal.

| path | category | nominal | omar_full | ks12 | joint | joint_ks12 | joint_retry | joint_ks12_retry | reco_joint | reco_merged | v02_prop |
|---|---|---|---|---|---|---|---|---|---|---|---|
| cpr_TrkDe_80m70p | all | 11.5 ± 0.2 | 11.0 ± 0.2 (96%) | 11.0 ± 0.2 (96%) | 11.5 ± 0.2 (100%) | 11.0 ± 0.2 (96%) | 11.5 ± 0.2 (100%) | 11.0 ± 0.2 (96%) | 11.5 ± 0.2 (100%) | 11.5 ± 0.2 (100%) | 11.5 ± 0.2 (100%) |
| cpr_TrkDe_80m70p_D0200 | all | 5.1 ± 0.1 | 4.8 ± 0.1 (94%) | 4.8 ± 0.1 (94%) | 5.1 ± 0.1 (100%) | 4.8 ± 0.1 (94%) | 5.1 ± 0.1 (100%) | 4.8 ± 0.1 (94%) | 5.1 ± 0.1 (100%) | 5.1 ± 0.1 (100%) | 5.1 ± 0.1 (100%) |
| apr_TrkDe_80m70p | all | 34.4 ± 0.3 | 15.5 ± 0.2 (45%) | 32.2 ± 0.3 (93%) | 15.7 ± 0.2 (46%) | 15.4 ± 0.2 (45%) | 15.8 ± 0.2 (46%) | 15.5 ± 0.2 (45%) | 34.4 ± 0.3 (100%) | 34.4 ± 0.3 (100%) | 40.0 ± 0.3 (116%) |
| apr_TrkDe_80m70p_D0200 | all | 9.7 ± 0.2 | 11.8 ± 0.2 (122%) | 9.1 ± 0.2 (94%) | 12.6 ± 0.2 (130%) | 11.6 ± 0.2 (120%) | 12.8 ± 0.2 (132%) | 11.8 ± 0.2 (122%) | 9.7 ± 0.2 (100%) | 9.7 ± 0.2 (100%) | 10.5 ± 0.2 (108%) |
| cpr_TrkDe_80m70p OR apr_TrkDe_80m70p_D0200 | electron down | 37.6 ± 1.0 | 38.9 ± 1.0 (103%) | 36.2 ± 0.9 (96%) | 39.9 ± 1.0 (106%) | 38.6 ± 1.0 (103%) | 40.0 ± 1.0 (107%) | 38.9 ± 1.0 (103%) | 37.6 ± 1.0 (100%) | 37.6 ± 1.0 (100%) | 38.4 ± 1.0 (102%) |
| cpr_TrkDe_80m70p OR apr_TrkDe_80m70p_D0200 | electron up | 28.6 ± 1.3 | 29.4 ± 1.3 (103%) | 27.3 ± 1.2 (96%) | 30.8 ± 1.3 (108%) | 29.3 ± 1.3 (103%) | 30.9 ± 1.3 (108%) | 29.4 ± 1.3 (103%) | 28.6 ± 1.3 (100%) | 28.6 ± 1.3 (100%) | 29.9 ± 1.3 (105%) |
| cpr_TrkDe_80m70p OR apr_TrkDe_80m70p_D0200 | muon down | 13.9 ± 0.4 | 16.2 ± 0.4 (117%) | 13.2 ± 0.4 (95%) | 17.0 ± 0.4 (122%) | 16.0 ± 0.4 (115%) | 17.2 ± 0.4 (124%) | 16.2 ± 0.4 (117%) | 13.9 ± 0.4 (100%) | 13.9 ± 0.4 (100%) | 14.6 ± 0.4 (105%) |
| cpr_TrkDe_80m70p OR apr_TrkDe_80m70p_D0200 | muon up | 15.2 ± 0.3 | 16.2 ± 0.3 (106%) | 14.3 ± 0.3 (94%) | 17.2 ± 0.3 (113%) | 16.0 ± 0.3 (105%) | 17.4 ± 0.3 (114%) | 16.2 ± 0.3 (106%) | 15.2 ± 0.3 (100%) | 15.2 ± 0.3 (100%) | 15.8 ± 0.3 (104%) |
| events (all / MC-triggerable) |  | 26304 / 32956 | 26304 / 32956 | 26304 / 32956 | 26304 / 32956 | 26304 / 32956 | 26304 / 32956 | 26304 / 32956 | 26304 / 32956 | 26304 / 32956 | 26304 / 32956 |

## 6. Trigger CPU time

### NoPrimary

Per-event time summed over the modules of the studied trigger paths, without the data read (Prefetch), the re-digitization emulation (makeSD, TriggerableTrigger), art's own modules and outputs; first event of the job skipped. Single thread.

| quantity | nominal | omar_full | ks12 | joint | joint_ks12 | joint_retry | joint_ks12_retry | reco_joint | reco_merged | v02_prop |
|---|---|---|---|---|---|---|---|---|---|---|
| mean [ms] | 0.834 | 1.109 (x1.33) | 0.823 (x0.99) | 1.081 (x1.30) | 1.098 (x1.32) | 1.098 (x1.32) | 1.113 (x1.33) | 0.831 (x1.00) | 0.809 (x0.97) | 0.893 (x1.07) |
| median [ms] | 0.636 | 0.843 | 0.632 | 0.820 | 0.835 | 0.825 | 0.840 | 0.634 | 0.616 | 0.644 |
| p90 [ms] | 1.318 | 2.131 | 1.291 | 2.095 | 2.127 | 2.113 | 2.150 | 1.309 | 1.280 | 1.500 |
| p99 [ms] | 4.397 | 4.342 | 4.377 | 4.267 | 4.301 | 4.311 | 4.381 | 4.392 | 4.330 | 4.871 |
| max [ms] | 12.121 | 47.294 | 12.149 | 11.444 | 11.594 | 46.421 | 48.211 | 11.802 | 12.079 | 12.601 |
| events | 15999 | 15999 | 15999 | 15999 | 15999 | 15999 | 15999 | 15999 | 15999 | 15999 |

Largest modules, mean per event [ms]:

| module | nominal | omar_full | ks12 | joint | joint_ks12 | joint_retry | joint_ks12_retry | reco_joint | reco_merged | v02_prop |
|---|---|---|---|---|---|---|---|---|---|---|
| NewSeeds | 0.000 | 0.412 | 0.000 | 0.406 | 0.413 | 0.409 | 0.415 | 0.000 | 0.000 | 0.000 |
| TrigAprKSF | 0.126 | 0.000 | 0.125 | 0.000 | 0.000 | 0.000 | 0.000 | 0.126 | 0.124 | 0.163 |
| TrigMakeSH | 0.156 | 0.156 | 0.156 | 0.154 | 0.156 | 0.157 | 0.156 | 0.156 | 0.153 | 0.157 |
| TrigFlagPH | 0.148 | 0.148 | 0.144 | 0.144 | 0.147 | 0.145 | 0.149 | 0.147 | 0.143 | 0.144 |
| CaloHitMakerFast | 0.104 | 0.104 | 0.101 | 0.101 | 0.103 | 0.102 | 0.103 | 0.103 | 0.099 | 0.100 |
| TrigAprHelixFinder | 0.034 | 0.000 | 0.033 | 0.000 | 0.000 | 0.000 | 0.000 | 0.033 | 0.032 | 0.062 |
| TrigTZClusterFinder | 0.059 | 0.059 | 0.059 | 0.058 | 0.059 | 0.058 | 0.059 | 0.059 | 0.058 | 0.058 |
| TrigMakePH | 0.051 | 0.050 | 0.050 | 0.049 | 0.050 | 0.050 | 0.050 | 0.051 | 0.050 | 0.050 |

## 7. Provenance and configurations

8 provenance record(s); last: 2026-12-01T20:10:23Z on mu2esrv01.fnal.gov (user mmackenz), muse build `al9-prof-e29-p111`.

| repository | HEAD | branch | dirty | diff hash |
|---|---|---|---|---|
| Offline | 9da135fa7c | run1a-joint-reco | no |  |
| Production | d87850509e | run1a-joint-reco | no |  |
| mu2e-trig-config | 6d18d35c92 | run1a-joint-reco | no |  |
| EventNtuple | 03111a6355 | run1a-joint-reco | no |  |
| TrkCondTuning | 0483d8fdee | retrigger-reco-base | yes |  |


Configurations:

| configuration | condition | settings |
|---|---|---|
| nominal | run1a (Sim_best v2_0) | - |
| omar_full | run1a (Sim_best v2_0) | retry, ks12, std_path_ends, reco_merged |
| ks12 | run1a (Sim_best v2_0) | ks12 |
| joint | run1a (Sim_best v2_0) | joint, std_path_ends |
| joint_ks12 | run1a (Sim_best v2_0) | joint, ks12, std_path_ends |
| joint_retry | run1a (Sim_best v2_0) | retry, std_path_ends |
| joint_ks12_retry | run1a (Sim_best v2_0) | retry, ks12, std_path_ends |
| reco_joint | run1a (Sim_best v2_0) | reco_joint |
| reco_merged | run1a (Sim_best v2_0) | reco_merged |
| v02_prop | run1a (Sim_best v2_0) | calib_v02, offline_helix_loose, nsh10_cpr, cpr_finder_minhits7, apr_phiz2, nsh10_apr, apr_finder_minima, apr_cand3a20, apr_tgtrep100 |

Study `run1a_joint_reco_2026_12`: trigger paths cpr_TrkDe_80m70p, cpr_TrkDe_80m70p_D0200, apr_TrkDe_80m70p, apr_TrkDe_80m70p_D0200; objective cpr_TrkDe_80m70p OR apr_TrkDe_80m70p_D0200.
