# Water Quality Analyzer

Command-line tool that flags water samples exceeding the EPA's 4.0 ppt PFOA limit and summarizes them by county.

## Features

- Flags data and sorts them based on number of readings.
- Outputs summary table of affected counties, number of readings that surpass the limit, site and date of where the data came from, and highest value of contamination detected.

## Requirements

- Python 3.10+
- No external dependencies

## How to Run

```bash
git clone https://github.com/colbyglass/Water-Quality-Analyzer.git
cd Water-Quality-Analyzer
python analyzer.py
```

## Example

```
County        Readings  Site        Date          Max (ppt)
-----------------------------------------------------------
Wake                 3  Well 3      2026-01-14          6.2
New Hanover          1  Plant B     2026-01-28         47.5
Brunswick            1  Plant C     2026-02-11         12.4
Chatham              1  Well 12     June 2026           8.9
-----------------------------------------------------------
Total flagged readings: 6

Can't tell: 1             # <5.0 means the lab's detection limit was above 4.0 ppt
  Well 7, Johnston, <5.0  # so the program can't tell whether the sample passed
Skipped (non-PFOA): 1
Rejects: 2
  Plant B, New Hanover: Blank concentration
  Well 9, Harnett: Blank concentration
Rows read: 15 = 12 cleaned + 2 rejects + 1 skipped
```

## Sample Data

The included `data_samples.csv` is synthetic test data made for this project, not real water-quality results.
Replace with your own data in the same schema. Columns: site, county, date, contaminant, concentration.

## Project Structure

```
Water-Quality-Analyzer/
├── analyzer.py       # Main program
├── data_samples.csv  # Synthetic test results
└── README.md
```

## What I Learned

- Reading CSV files and parsing the data.
- Error handling to catch unparsable data.
- Accounting for every row so no data disappears silently.
- Creating a summary table to cleanly present data in the command-line

## Status

In progress. Planned features to add:
- A dict of thresholds per contaminant
- Mixed units: add a units column with ppt and ppb, and convert everything to ppt
- argparse for filename and threshold from the command line
- Save the report as a CSV
- Format and find the latest sample for each site
- Detail view in the report: list every flagged reading under its county
