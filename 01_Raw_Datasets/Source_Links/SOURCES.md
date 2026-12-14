# Source links (checked 2026-12-14)

| ID | Source page | File URL pattern |
|---|---|---|
| DS01 | https://wwwn.cdc.gov/nchs/nhanes/continuousnhanes/default.aspx?BeginYear=2013 | https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2013/DataFiles/<NAME>_H.xpt |
| DS02 | https://wwwn.cdc.gov/nchs/nhanes/continuousnhanes/default.aspx?BeginYear=2011 | https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2011/DataFiles/<NAME>_G.xpt |
| DS03 | https://physionet.org/content/minute-level-step-count-nhanes/1.0.2/ | as listed on the page |
| DS04 | https://www.cdc.gov/nchs/data-linkage/mortality-public.htm | NHANES_<CYCLE>_MORT_2019_PUBLIC.dat |
| DS05 | https://zenodo.org/records/53894 | as listed on the record |
| DS06 | https://fdc.nal.usda.gov/download-datasets | as listed on the page |
| DS07 | https://www.physionet.org/content/big-ideas-glycemic-wearable/ | as listed on the page |

The old CDC pattern `/Nchs/Nhanes/2011-2012/<NAME>.XPT` now returns an HTML page, not the file. Use the new pattern.

## Pending download (DS02), sizes from the server headers on 2026-12-14

| File | Bytes | Needed for |
|---|---|---|
| DR1TOT_G.xpt | 12,424,880 | food block F (sensitivity) |
| ALB_CR_G.xpt | 377,040 | urine ACR, part of the CKD outcome (H1) |
| KIQ_U_G.xpt | 714,640 | "told kidney disease" (hidden-case analysis) |
