"""Shared configuration for the brain/CNS VSLY analysis pipeline."""

COUNTRIES = ['AT','BE','BG','CZ','HR','CY','DK','EE','FI','FR','DE','EL','HU','IS','IE',
             'IT','LV','LT','LU','MT','NL','NO','PL','PT','RO','RS','SI','SK','ES','SE','CH']
YEAR = '2023'

NAMES = {'AT':'Austria','BE':'Belgium','BG':'Bulgaria','CZ':'Czechia','HR':'Croatia','CY':'Cyprus',
 'DK':'Denmark','EE':'Estonia','FI':'Finland','FR':'France','DE':'Germany','EL':'Greece','HU':'Hungary',
 'IS':'Iceland','IE':'Ireland','IT':'Italy','LV':'Latvia','LT':'Lithuania','LU':'Luxembourg','MT':'Malta',
 'NL':'Netherlands','NO':'Norway','PL':'Poland','PT':'Portugal','RO':'Romania','RS':'Serbia','SI':'Slovenia',
 'SK':'Slovakia','ES':'Spain','SE':'Sweden','CH':'Switzerland'}

# Population on 1 January 2023 (Eurostat demo_pjan, extracted 29 October 2026; includes census revisions)
import os as _os, csv as _csv
_P = _os.path.join(_os.path.dirname(__file__), '..', 'data', 'raw', 'raw_population_2023.csv')
POP = {r['geo']: int(r['population']) for r in _csv.DictReader(open(_P))}

AGE_BANDS = ['Y_LT1','Y1-4','Y5-9','Y10-14','Y15-19','Y20-24','Y25-29','Y30-34','Y35-39','Y40-44','Y45-49',
 'Y50-54','Y55-59','Y60-64','Y65-69','Y70-74','Y75-79','Y80-84','Y85-89','Y90-94','Y_GE95']

# Base case: standard five-year band midpoints; the open 95+ band uses 97 (contributes <0.06% of YLL)
MIDPOINTS_STANDARD = {'Y_LT1':0.5,'Y1-4':3.0,'Y5-9':7.5,'Y10-14':12.5,'Y15-19':17.5,'Y20-24':22.5,
 'Y25-29':27.5,'Y30-34':32.5,'Y35-39':37.5,'Y40-44':42.5,'Y45-49':47.5,'Y50-54':52.5,'Y55-59':57.5,
 'Y60-64':62.5,'Y65-69':67.5,'Y70-74':72.5,'Y75-79':77.5,'Y80-84':82.5,'Y85-89':87.5,'Y90-94':92.5,'Y_GE95':97}
MIDPOINTS_INTEGER = {'Y_LT1':0.5,'Y1-4':2.5,'Y5-9':7,'Y10-14':12,'Y15-19':17,'Y20-24':22,'Y25-29':27,
 'Y30-34':32,'Y35-39':37,'Y40-44':42,'Y45-49':47,'Y50-54':52,'Y55-59':57,'Y60-64':62,'Y65-69':67,
 'Y70-74':72,'Y75-79':77,'Y80-84':82,'Y85-89':87,'Y90-94':92,'Y_GE95':97}

DISCOUNT_RATE = 0.03
# External reference: bladder as published by Bencina et al. (2026), Table 1 (32 countries incl. UK, 2024)
BENCINA_PUBLISHED_32 = {'deaths':44275,'yll':235720,'burden':28472904556}

# All site-specific malignant-neoplasm categories of the Eurostat
# shortlist available in hlth_cd_aro. Inclusion: every mutually exclusive site-specific category
# whose union with the residual category equals C00-C97. Excluded: the residual category
# 'other malignant neoplasms' (C_OTH, remainder of C00-C97) and aggregate/overlapping codes.
ALL_SITES = {
 'C00-C14':'Lip, oral cavity and pharynx', 'C15':'Oesophagus', 'C16':'Stomach',
 'C18-C21':'Colorectum and anus', 'C22':'Liver and intrahepatic bile ducts', 'C25':'Pancreas',
 'C32':'Larynx', 'C33_C34':'Trachea, bronchus and lung', 'C43':'Melanoma of skin', 'C50':'Breast',
 'C53':'Cervix uteri', 'C54_C55':'Other parts of uterus', 'C56':'Ovary', 'C61':'Prostate',
 'C64':'Kidney, except renal pelvis', 'C67':'Bladder', 'C70-C72':'Brain and other CNS',
 'C73':'Thyroid', 'C81-C86':'Hodgkin disease and lymphomas',
 'C88_C90_C96':'Other lymphoid, haematopoietic and related tissue', 'C91-C95':'Leukaemia'}
RESIDUAL_CODE = 'C_OTH'
SHORT = {'C00-C14':'Lip, oral cavity, pharynx','C15':'Oesophagus','C16':'Stomach','C18-C21':'Colorectum',
 'C22':'Liver','C25':'Pancreas','C32':'Larynx','C33_C34':'Lung','C43':'Melanoma','C50':'Breast',
 'C53':'Cervix uteri','C54_C55':'Uterus, other parts','C56':'Ovary','C61':'Prostate','C64':'Kidney',
 'C67':'Bladder','C70-C72':'Brain and other CNS','C73':'Thyroid','C81-C86':'Lymphomas',
 'C88_C90_C96':'Myeloma and other lymphoid','C91-C95':'Leukaemia','C_OTH':'Other malignant neoplasms'}

# Display form of Eurostat codes
CODE_DISPLAY = {'C33_C34':'C33-C34','C54_C55':'C54-C55','C88_C90_C96':'C88, C90, C96','C_OTH':'Other C00-C97'}
