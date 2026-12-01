import csv
from collections import defaultdict


def clean(row: dict) -> tuple:
    cleaned_row: dict = row.copy()
    contaminant_cleaned = row["contaminant"].strip().upper()
    if contaminant_cleaned != "PFOA":
        return ("skipped", None, "non-PFOA")
    cleaned_row["contaminant"] = contaminant_cleaned
    if not row["concentration"]:
        return ("reject", None, "Blank concentration")
    concentration_cleaned = row["concentration"].strip().upper()
    if concentration_cleaned == "ND":
        cleaned_row["concentration"] = None
        cleaned_row["qualifier"] = "non-detect"
    elif concentration_cleaned.startswith("<"):
        try:
            cleaned_row["concentration"] = float(concentration_cleaned.strip("<"))
            cleaned_row["qualifier"] = "less than"
        except ValueError:
            return ("reject", None, "Unparseable")
    else:
        try:
            cleaned_row["concentration"] = float(concentration_cleaned)
        except ValueError:
            return ("reject", None, "Unparseable")
        cleaned_row["qualifier"] = "measured"
    county_cleaned = row["county"].strip().title()
    cleaned_row["county"] = county_cleaned
    return ("cleaned", cleaned_row, None) 


# ND passed as "not flagged" by default, assuming the lab data is EPA compliant
# EPA requires labs to measure PFOA reliably down to 4.0 ppt
# A compliant lab’s reporting limit is at or below 4.0 ppt
# Which means its ND is below 4.0 ppt
def clean_list_filter(clean_list: list, threshold: float) -> tuple:
    flagged: list = []
    cant_tell: list = []
    for row in clean_list:
        if row["qualifier"] == "less than":
            if row["concentration"] > threshold:
                cant_tell.append(row)
        elif row["qualifier"] == "measured":
            if row["concentration"] > threshold:
                flagged.append(row)
    return (flagged, cant_tell)


def group_by_county(flagged: list) -> dict:
    county_dict = defaultdict(list)
    for row in flagged:
        county = row["county"]
        county_dict[county].append(row)
    return dict(county_dict)


def report(grouped_counties: dict, cant_tell: list, skipped: list, rejects: list, cleaned: list, row_count: int) -> None:
    ranked_counties = sorted(grouped_counties.items(), key=lambda pair: (len(pair[1]), max(row['concentration'] for row in pair[1])), reverse=True)

    # Headers
    print(f"{'County':<12}  {'Readings':>8}  {'Site':<10}  {'Date':<12}  {'Max (ppt)':>9}")

    # Separator
    print(f"{'':-<59}")
    
    # Prints one summary row per county. Then labels the line it’s attached to
    for county, rows in ranked_counties:
        worst = max(rows, key=lambda row: row["concentration"])
        print(f"{county:<12}  {len(rows):>8}  {worst['site']:<10}  {worst['date']:<12}  {worst['concentration']:>9.1f}")

    # Separator
    print(f"{'':-<59}")

    print(f"Total flagged readings: {sum(len(rows) for rows in grouped_counties.values())}\n")

    # Footer
    print(f"Can't tell: {len(cant_tell)}")
    for row in cant_tell:
        print(f"  {row['site']}, {row['county']}, <{row['concentration']}")
    print(f"Skipped (non-PFOA): {len(skipped)}")
    print(f"Rejects: {len(rejects)}")
    for row, reason in rejects:
        print(f"  {row['site']}, {row['county']}: {reason}")
    print(f"Rows read: {row_count} = {len(cleaned)} cleaned + {len(rejects)} rejects + {len(skipped)} skipped")


def load_and_sort_rows(filename: str) -> tuple:
    rejects: list = []
    skipped: list = []
    cleaned: list = []
    row_count = 0
    with open(filename, newline="") as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            row_count += 1
            label, cleaned_row, reason = clean(row)
            if label == "reject":
                rejects.append((row, reason))
            elif label == "skipped":
                skipped.append((row, reason))
            elif label == "cleaned":
                cleaned.append(cleaned_row)
    return (rejects, skipped, cleaned, row_count)


def main():
    filename = "data_samples.csv"
    threshold: float = 4.0

    rejects, skipped, cleaned, row_count = load_and_sort_rows(filename)
    flagged, cant_tell = clean_list_filter(cleaned, threshold)
    grouped_counties = group_by_county(flagged)
    report(grouped_counties, cant_tell, skipped, rejects, cleaned, row_count)

if __name__ == "__main__":
    main()