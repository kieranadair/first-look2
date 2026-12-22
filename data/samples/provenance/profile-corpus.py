from pathlib import Path
import pandas as pd,json,hashlib,re,shutil,datetime
base=Path(__file__).resolve().parents[1];manifest=json.loads((base/'manifest.json').read_text())
configs={
'rwfd_call_center':('one recorded contact/call (candidate; id unique check below)',None,['categorical comparisons','wait/duration distributions','missing satisfaction scores','date roles vs physical timestamp name','geography']),
'rwfd_hospital_er':('one emergency-room attendance (candidate)',None,['hour/day cycle and heatmap candidates','age and wait distributions','missing satisfaction/referral','categorical combinations']),
'rwfd_human_resources':('one personnel record (candidate)',None,['multiple date roles','null termination date semantics','categorical counts','geography']),
'rwfd_financials':('financial observation by company/date/cost centre; exact grain requires interpretation',None,['stock versus flow','balance/time nonadditivity','missing dimension values','multiple aligned measures']),
'rwfd_social_media':('one post/tweet (candidate)',None,['ratio vs additive counts','UTC timestamps','numeric identifier','sparse/zero measures','quantitative relationships']),
'rwfd_supply_chain':('one order-list record (candidate)','OrderList',['numeric identifier','single-date coverage','quantity/weight comparability','categorical combinations']),
'wow_stocks':('one company/month price record (candidate)',None,['price nonadditivity','multi-series time comparisons','indexing','redundant measures']),
'wow_mortgage_rates':('one dated rate observation','Mortgage Rates',['rates not sums','weekly cadence','multiple series','time comparison']),
'wow_bike_sharing':('one free-bike status record','free_bike_status',['coordinates','snapshot not event flow','binary flags','physical units','numeric and mixed identifiers']),
'wow_denver_weather':('one date with daily high/low observation','Temps',['short temporal coverage','nonadditive temperature','high-low pairing']),
 'tableau_superstore':('one order line; repeated order/customer/product entities','Orders',['signed profit','discount ratio','hierarchy and overlap','multiple date roles','geography','concentration','all broad Few sections'])}
for d in manifest['datasets']:
 id=d['id'];grain,primary,coverage=configs[id];path=base.parent.parent/d['raw_file'];d.update({'candidate_observation_grain':grain,'framework_cases':coverage,'primary_sheet':primary,'tables':[]})
 tables={}
 if path.suffix=='.csv':
  encoding='utf-8'
  try:df=pd.read_csv(path,keep_default_na=False,na_values=[''])
  except UnicodeDecodeError:encoding='cp1252';df=pd.read_csv(path,encoding=encoding,keep_default_na=False,na_values=[''])
  tables={'data':df};d['source_encoding']=encoding
 else:
  x=pd.ExcelFile(path);tables={s:x.parse(s,keep_default_na=False,na_values=['']) for s in x.sheet_names};d['source_format']=path.suffix.lstrip('.')
 for sheet,df in tables.items():
  slug=re.sub('[^a-z0-9]+','_',sheet.lower()).strip('_');dest=base/'flat'/(id+('__'+slug if sheet!='data' else '')+'.csv')
  if path.suffix=='.csv':shutil.copyfile(path,dest);trans='Byte-for-byte copy of source CSV; source encoding recorded.'
  else:df.to_csv(dest,index=False,date_format='%Y-%m-%dT%H:%M:%S');trans='One source worksheet exported with pandas/xlrd or openpyxl to UTF-8 CSV; headers/rows preserved; datetimes ISO formatted; no joins, imputations, dropped rows or deduplication. Numeric Excel cells retain numeric semantics/storage; identifiers are not reclassified.'
  fields=[]
  for c in df.columns:
   s=df[c];entry={'name':str(c),'read_dtype':str(s.dtype),'missing_count':int(s.isna().sum()),'distinct_nonmissing':int(s.nunique(dropna=True))}
   if pd.api.types.is_numeric_dtype(s):entry.update({'min':None if not s.notna().any() else float(s.min()),'max':None if not s.notna().any() else float(s.max()),'negative_count':int((s<0).sum()),'zero_count':int((s==0).sum())})
   if pd.api.types.is_datetime64_any_dtype(s):entry.update({'min':str(s.min()),'max':str(s.max())})
   fields.append(entry)
  d['tables'].append({'source_sheet':None if sheet=='data' else sheet,'role':'primary_input' if primary is None or sheet==primary else 'auxiliary_separate_table','flat_file':str(dest.relative_to(base.parent.parent)),'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'rows':len(df),'columns':len(df.columns),'duplicate_rows':int(df.duplicated().sum()),'missing_cells':int(df.isna().sum().sum()),'fields':fields,'transformation':trans})
  print(id,sheet,len(df),len(df.columns),'missing',int(df.isna().sum().sum()))
manifest['profile_missingness_policy']='Only empty values are treated as missing by the profiler (keep_default_na=False, na_values=[empty string]); tokens such as None and NA remain observed values. Their semantic meaning remains to determine.'
manifest['notes']=['All primary inputs are individual existing flat source tables, never joins.','Auxiliary sheets are preserved separately for provenance and possible independent tests; they are not app input joins.','Candidate grains and framework cases are researcher interpretations, not source-declared ground truth.','CSV files are exact source copies; Excel extracts use installed readers without executing macros or source code.','Raw and flat file SHA256 values verify byte identity; not a security analysis.','Sources are publicly accessible but no redistribution licence was established. Do not assume permission to republish or commercially redistribute.','Personal-looking names/IDs exist in RWFD synthetic examples; publisher identifies the project as fake data. Data content is not independently verified as anonymised real data.']
(base/'manifest.json').write_text(json.dumps(manifest,indent=2,allow_nan=False))
# Concrete observations used to challenge metadata, not to choose architecture.
s=pd.read_excel(base/'raw/tableau_superstore.xls',sheet_name='Orders')
def overlap(entity,group):
 n=s.groupby(group)[entity].nunique();return {'global_distinct':int(s[entity].nunique()),'sum_of_group_distinct':int(n.sum()),'entities_in_multiple_groups':int((s.groupby(entity)[group].nunique()>1).sum())}
sm={'rows':len(s),'distinct_orders':int(s['Order ID'].nunique()),'distinct_customers':int(s['Customer ID'].nunique()),'distinct_products':int(s['Product ID'].nunique()),'unique_row_ids':bool(s['Row ID'].is_unique),'negative_profit_rows':int((s.Profit<0).sum()),'discount_range':[float(s.Discount.min()),float(s.Discount.max())],'missing_postal_codes':int(s['Postal Code'].isna().sum()),'date_coverage':{'Order Date':[str(s['Order Date'].min()),str(s['Order Date'].max())],'Ship Date':[str(s['Ship Date'].min()),str(s['Ship Date'].max())]},'order_category_overlap':overlap('Order ID','Category'),'customer_category_overlap':overlap('Customer ID','Category'),'order_region_overlap':overlap('Order ID','Region'),'subcategory_maps_to_one_category':bool((s.groupby('Sub-Category')['Category'].nunique()<=1).all())}
(base/'superstore-observations.json').write_text(json.dumps(sm,indent=2));print(json.dumps(sm,indent=2))
