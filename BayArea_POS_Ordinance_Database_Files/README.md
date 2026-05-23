# BayArea POS Ordinance Database — Downloaded Files

Generated: May 22, 2026 — last updated after full verification audit (same day).
Source spreadsheet: `../BayArea_POS_Ordinance_Database.xlsx` (v2.0 Citation-Verified Edition)

**See `VERIFICATION_REPORT.md` in this folder for the full audit of all 116 source URLs and 62 citation rows.**

## How sources were captured

- **`.pdf`** — direct PDF download from the source URL
- **`.html`** — full HTML page captured via `curl`
- **`.md`** — readable text extracted via WebFetch (used when the source site is JS-rendered or Cloudflare-blocks `curl`, or when the original URL 404'd and a canonical URL was found). The original spreadsheet URL is preserved in the file header.

Audit logs live in `_download_results.tsv` (initial pass) and `_retry_results.tsv` (browser-header retry).

## A. Statewide (statutory baseline) — 10 files

The 5 originally listed statutes (CIV 1101.4, CIV 1102.6f, GOV 51182, RTC 11911, HSC 13113.8) plus 3 more identified during audit from the Statewide Baselines tab (CIV 1102.19, HSC 19211, HSC 17926) — all leginfo.legislature.ca.gov.

| Item | File |
|---|---|
| Civil Code 1101.4 — water-conserving fixtures | `A_Statewide/CA_Civil_1101.4_Water_Conserving_Fixtures.html` |
| Civil Code 1102.6f — Wildfire / AB-38 | `A_Statewide/CA_Civil_1102.6f_Wildfire_AB38.html` |
| **Civil Code 1102.19 — Wildfire compliance docs at sale** *(added in audit)* | `A_Statewide/CA_Civil_1102.19_Wildfire_Compliance_Doc.html` |
| Gov Code 51182 — Defensible space | `A_Statewide/CA_Gov_51182_Defensible_Space.html` |
| Rev & Tax 11911 — Transfer tax authority | `A_Statewide/CA_RT_11911_Transfer_Tax.html` |
| H&S 13113.8 — Smoke alarm at transfer | `A_Statewide/CA_HS_13113.8_Smoke_Alarm_Water_Heater.html` |
| **H&S 19211 — Water-heater bracing at transfer** *(added)* | `A_Statewide/CA_HS_19211_Water_Heater_Bracing.html` |
| **H&S 17926 — CO detector (clarification)** *(added)* | `A_Statewide/CA_HS_17926_CO_Detector.html` |
| CAL FIRE FHSZ parcel lookup | `A_Statewide/CAL_FIRE_FHSZ_Parcel_Lookup.md` (interactive map — link only) |
| Transfer-tax rate table (all cities) | `A_Statewide/CityFinance_Transfer_Tax_Rates.pdf` |

## B. POS Sewer Lateral

| Jurisdiction | File |
|---|---|
| EBMUD Regional ordinance | `B_Sewer_Lateral/EBMUD_Regional_PSL_Ordinance.pdf` |
| EBMUD forms portal | `B_Sewer_Lateral/EBMUD_Forms_Portal.html` |
| Castro Valley (CVSan) | `B_Sewer_Lateral/CVSan_Castro_Valley_PSL.html` |
| Richmond (MC 12.17) | `B_Sewer_Lateral/Richmond_PSL_MC_Ch_12.17.md` (Municode JS) |
| West County Wastewater | `B_Sewer_Lateral/WCWD_Code_3.20.html` |
| Pinole | `B_Sewer_Lateral/Pinole_SSL.html` |
| Hercules | `B_Sewer_Lateral/Hercules_MC_Title_5_Ch_10.html` |
| Rodeo Sanitary | `B_Sewer_Lateral/Rodeo_Sanitary_PSL.html` |
| Crockett CSD | `B_Sewer_Lateral/Crockett_CSD_PSL.html` |
| Ironhouse SD (Oakley + Bethel Island) | `B_Sewer_Lateral/Ironhouse_SD_PSL.md` (canonical URL changed) |
| Ross Valley SD | `B_Sewer_Lateral/Ross_Valley_SD_Compliance.html` |
| Las Gallinas Valley SD — application | `B_Sewer_Lateral/LGVSD_Lateral_Inspection_Application.pdf` |
| Sausalito-Marin City SD | `B_Sewer_Lateral/Sausalito_Marin_City_PSL_Cert.md` |
| Sanitary District No. 5 | `B_Sewer_Lateral/Sani5_Belvedere_Tiburon_PSL.html` |
| Sanitary District No. 2 (Corte Madera) | `B_Sewer_Lateral/Corte_Madera_SD2_PSL.html` |
| Mill Valley / Tam Valley (SASM) | `B_Sewer_Lateral/Mill_Valley_SASM_PSL.html` |
| Burlingame (MC 15.12.110) | `B_Sewer_Lateral/Burlingame_MC_15.12.110.md` (eCode360 blocks bots) |
| Hillsborough ordinance | `B_Sewer_Lateral/Hillsborough_PSL_Ordinance.pdf` |
| Millbrae | `B_Sewer_Lateral/Millbrae_PSL_8.20.450.html` |
| Pacifica | `B_Sewer_Lateral/Pacifica_PSL_Cert.md` (city site blocks bots) |
| San Bruno | `B_Sewer_Lateral/San_Bruno_POS_PSL.html` |
| San Mateo | `B_Sewer_Lateral/San_Mateo_PSL.html` |
| South San Francisco — application | `B_Sewer_Lateral/South_SF_Sewer_Lateral_Application.pdf` |
| Morgan Hill | `B_Sewer_Lateral/Morgan_Hill_Utility_Inspections.md` (host unreachable) |

## C. Building / Resale Record Reports

| Jurisdiction | File |
|---|---|
| San Francisco 3R Report | `C_Building_Resale_Record/SF_3R_Report.html` |
| Daly City 3R Report | `C_Building_Resale_Record/Daly_City_3R_Report.html` |
| Sausalito Resale Requirements | `C_Building_Resale_Record/Sausalito_Resale_Requirements.md` (city site blocks bots) |
| Saratoga Occupancy Inspection | `C_Building_Resale_Record/Saratoga_Occupancy_Inspection.md` (Municode JS) |

## D. Local Fire Resale Inspections

| Jurisdiction | File |
|---|---|
| Larkspur / Greenbrae | `D_Fire_Resale/Larkspur_Resale_Inspection.html` |
| Corte Madera (Central Marin Fire) | `D_Fire_Resale/Corte_Madera_Central_Marin_Fire.html` |
| Fairfax / Ross / San Anselmo (Ross Valley Fire) | `D_Fire_Resale/Ross_Valley_Fire_Resale.md` (canonical URL changed) |
| Moraga & Orinda (MOFD) | `D_Fire_Resale/MOFD_Moraga_Orinda.md` (site blocks bots) |
| Woodside FPD | `D_Fire_Resale/Woodside_FPD_AB38_Inspection.md` (site blocks bots) |

## E. Energy / Water Conservation

| Jurisdiction | File |
|---|---|
| San Francisco RECO | `E_Energy_Water/SF_RECO.html` |
| Berkeley BESO (program summary) | `E_Energy_Water/Berkeley_BESO.md` |
| Berkeley BESO Compliance Guide 2026 | `E_Energy_Water/Berkeley_BESO_Compliance_Guide_2026.pdf` |
| Berkeley BESO HES Listing Guide | `E_Energy_Water/Berkeley_BESO_HES_Listing_Guide.pdf` |
| Morgan Hill Water Conservation Ordinance | `E_Energy_Water/Morgan_Hill_Water_Conservation.md` (host unreachable) |

## F. Code Publishers (reference indexes)

| Publisher | File |
|---|---|
| Municode | `F_Code_Publishers/Municode.md` (SPA — browse in browser) |
| American Legal | `F_Code_Publishers/AmericanLegal.md` (site blocks bots) |
| Code Publishing | `F_Code_Publishers/CodePublishing.html` |
| eCode360 | `F_Code_Publishers/eCode360.md` (site blocks bots) |
| municipal.codes (Larkspur) | `F_Code_Publishers/Municipal_Codes_Larkspur.md` (site blocks bots) |
| State Controller — special districts | `F_Code_Publishers/State_Controller_Special_Districts.html` |

## G. Source Notes — primary-code extracts cited by the Citations & Quotes tab

These files back the `./BayArea_POS_Ordinance_Database_Files/G_Source_Notes/...` paths in the spreadsheet's "Local file" column. Each `.md` contains the source URL, the exact code section number, and the operative text (or the conclusion if the citation is a "NOT POS" finding). PDFs hold the adopting ordinance or the ballot-measure text where one exists.

### Pre-populated `.md` source notes (11)

| File | Backs which row in Citations & Quotes |
|---|---|
| `Berkeley_PSL_17.24.130.md` | R3 — BMC 17.24.130 (Berkeley Sewer Lateral Certificate of Compliance) |
| `Oakland_Sidewalk_12.04.380.md` | R5 — OMC 12.04.380 (sidewalk POS cert) |
| `Central_San_No_POS.md` | R16 — Central San FAQ confirms NO POS |
| `Saratoga_Septic_7-10.070.md` | R39 — Saratoga septic-to-sewer at close |
| `Vallejo_VFWD_Ord_2025-73.md` | R45 — Vallejo VFWD Ord 2025-73 s.6 |
| `Petaluma_15.40.080_NOT_POS.md` | R47 — Petaluma 15.40.080 (NOT POS) |
| `Healdsburg_13.20.465_NOT_POS.md` | R49 — Healdsburg 13.20.465 (permit-triggered, NOT POS) |
| `Santa_Rosa_Title15_NOT_POS.md` | R50 — Santa Rosa Title 15 (no POS section) |
| `SVCSD_Age_Based_NOT_POS.md` | R52 — Sonoma Valley CSD (age-based 30-yr, NOT POS) |
| `Sonoma_County_OPR_Septic.md` | R53 — Sonoma County OWTS OPR program (NOT sale-triggered) |
| `Napa_County_Septic_NOT_POS.md` | R54 — Napa County Title 13 (NOT POS) |

### Source PDFs added during verification audit (6)

| File | Backs citation |
|---|---|
| `Oakland_Sidewalk_POS_Ordinance.pdf` | R5 — adopting ordinance text for OMC 12.04.380 |
| `Oakland_Measure_X_Transfer_Tax.pdf` | R7 — OMC 4.20.020 Measure X tiered tax |
| `Richmond_Measure_H_Transfer_Tax.pdf` | R10 — RMC 13.40.020 Measure H |
| `El_Cerrito_Transfer_Tax_Ord_2018-03.pdf` | R11 — ECMC 4.64.050 (Ord 2018-03) |
| `Vallejo_VFWD_Ord_2025-73.pdf` | R45 — VFWD Ord 2025-73 (verified word-for-word against R45 quote) |
| `Healdsburg_Sewer_Lateral_Ord.pdf` | R49 — HMC 13.20.465 (full ordinance PDF for the NOT POS finding) |

## What couldn't be captured automatically

The following sources block non-browser clients (Cloudflare / WAF) or are JS-rendered SPAs that don't deliver content to `curl`/WebFetch. Each has a placeholder `.md` containing the original URL — open in a browser to view:

- CAL FIRE FHSZ map (interactive — has to be queried by address)
- Richmond / Saratoga / Municode library (Municode SPA)
- Burlingame / eCode360 / municipal.codes (eCode hosts)
- Pacifica / Sausalito / MOFD / Woodside FPD / American Legal (Cloudflare-blocked)
- Morgan Hill (city domain was unreachable from this environment — likely transient or geo-fenced)

## URL corrections discovered during audit

Four URLs in the spreadsheet itself need to be updated (canonical replacements have been used in this folder):

| Spreadsheet URL | Status | Canonical replacement |
|---|---|---|
| `https://rossvalleyfire.org/prevention/resale-inspections` | 404 (redirects to .gov) | `https://www.rossvalleyfire.gov/resale-inspections` |
| `https://www.ironhousesanitarydistrict.com/287/Private-Sewer-Regulations-and-Replacemen` | 404 (typo — missing "t") | `https://www.ironhousesanitarydistrict.com/sewer-lateral-program` |
| `https://berkeleyca.gov/construction-development/building-energy-saving-ordinance-beso` | 404 (path moved) | `https://berkeleyca.gov/construction-development/green-building/building-emissions-saving-ordinance-beso` |
| `https://data.ca.gov/dataset/special-districts-listing` (Code Source Directory R24) | 404 | `https://lab.data.ca.gov/dataset/special-districts-listing` or `https://districts.bythenumbers.sco.ca.gov` |
