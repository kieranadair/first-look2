from pathlib import Path
import json
import pandas as pd
root=Path(__file__).resolve().parents[2]
d=pd.read_csv(root/'data/samples/flat/tableau_superstore__orders.csv',keep_default_na=False,na_values=[''])
profiles=[{'name':c,'distinct':int(d[c].nunique()),'missing':int(d[c].isna().sum())} for c in d.columns]
cols=['Row ID','Order ID','Order Date','Ship Date','Customer ID','Segment','Country/Region','State','Region','Product ID','Category','Sub-Category','Sales','Quantity','Discount','Profit']
d=d[cols].copy()
for c in ['Order Date','Ship Date']: d[c]=pd.to_datetime(d[c]).dt.strftime('%Y-%m-%d')
path=Path(__file__).with_name('sample-data.json')
path.write_text(json.dumps({'profiles':profiles,'columns':cols,'rows':d.where(d.notna(),None).values.tolist(),'source':'Tableau Sample Superstore — Orders, official WoW archive','semantics':'Manually prepared prototype interpretations; no automated inference run.'},separators=(',',':')))
print(f'{len(d)} source rows prepared')
