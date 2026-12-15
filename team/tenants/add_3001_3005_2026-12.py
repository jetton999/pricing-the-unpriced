"""Add 3001 and 3005 Greenmount Ave to the tenant list.

The sponsor asked on 7 December 2026 for both parcels to join the study area. They are on block side 68 with
3009 to 3031, just outside the boundary traced in week 1 (team/week1/focus_area.py). What is there today is taken
from the sponsor's storefront assessment of 7 October 2026 (storefront_assessments.csv); nobody on the team has
seen either address yet, and the rows say so. Standard library only.

    python3 team/tenants/add_3001_3005_2026-12.py

Rows already in the list are left alone, so it can be run again.
"""
import csv
import os

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
TEN = os.path.join(REPO, 'team/tenants/current_tenants_2026-10.csv')
SOURCE = "Sponsor's storefront assessment, 7 October 2026 (storefront_assessments.csv)"
BY = "Team, from the sponsor's storefront assessment (AI-assisted entry)"
WHY = "Added to the study area at the sponsor's request, 7 December 2026."

ROWS = [
    # A lot with no building is not a storefront: status "lot" keeps it out of every count of storefronts.
    dict(property_id='716', address='3001 Greenmount Ave', block_side_id='68', status='lot', tenant_name='',
         business_type='', confidence='high', needs_street_view_check='no',
         notes=WHY + " A parking lot and lawn beside the laundromat at 3005, not a shop, on the sponsor's assessment."),
    dict(property_id='717', address='3005 Greenmount Ave', block_side_id='68', status='occupied',
         tenant_name='Sudsville Laundry', business_type='personal services', confidence='medium',
         needs_street_view_check='yes',
         notes=WHY + " The sponsor's assessment lists a laundromat open with posted hours. Not yet seen by the team."),
]


def main():
    with open(TEN, encoding='utf-8', newline='') as fh:
        rd = csv.DictReader(fh)
        fields, rows = rd.fieldnames, list(rd)
    have = {r['property_id'] for r in rows}
    added = 0
    for new in ROWS:
        if new['property_id'] in have:
            continue
        row = dict.fromkeys(fields, '')
        row.update(new, evidence_date='2026-10', source_title=SOURCE, source_type='sponsor assessment',
                   accessed_on='2026-12-14', entered_by=BY)
        rows.append(row)
        added += 1
    with open(TEN, 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    print(f'added {added} rows; the list has {len(rows)}')


if __name__ == '__main__':
    main()
