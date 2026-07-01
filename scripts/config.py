"""Shared configuration for the brain/CNS VSLY analysis pipeline."""

COUNTRIES = ['AT','BE','BG','CZ','HR','CY','DK','EE','FI','FR','DE','EL','HU','IS','IE',
             'IT','LV','LT','LU','MT','NL','NO','PL','PT','RO','RS','SI','SK','ES','SE','CH']
YEAR = '2023'

NAMES = {'AT':'Austria','BE':'Belgium','BG':'Bulgaria','CZ':'Czechia','HR':'Croatia','CY':'Cyprus',
 'DK':'Denmark','EE':'Estonia','FI':'Finland','FR':'France','DE':'Germany','EL':'Greece','HU':'Hungary',
 'IS':'Iceland','IE':'Ireland','IT':'Italy','LV':'Latvia','LT':'Lithuania','LU':'Luxembourg','MT':'Malta',
 'NL':'Netherlands','NO':'Norway','PL':'Poland','PT':'Portugal','RO':'Romania','RS':'Serbia','SI':'Slovenia',
 'SK':'Slovakia','ES':'Spain','SE':'Sweden','CH':'Switzerland'}

# Eurostat 1 January 2023 populations
POP = {'AT':9104772,'BE':11686140,'BG':6447710,'CZ':10827529,'HR':3850894,'CY':920701,'DK':5932654,
 'EE':1365884,'FI':5563970,'FR':68042591,'DE':84482267,'EL':10394055,'HU':9597085,'IS':383726,'IE':5194336,
 'IT':58850717,'LV':1883008,'LT':2857279,'LU':660809,'MT':542051,'NL':17811291,'NO':5488984,'PL':36753736,
 'PT':10467366,'RO':19051562,'RS':6641197,'SI':2116972,'SK':5428792,'ES':48059777,'SE':10521556,'CH':8815838}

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
CANCER_CODES = {'Pancreas':'C25','Lung':'C33_C34','Colorectal':'C18-C21','Stomach':'C16',
                'Breast':'C50','Prostate':'C61','Melanoma':'C43'}
# External reference: bladder as published by Bencina et al. (2026), Table 1 (32 countries incl. UK, 2024)
BENCINA_PUBLISHED_32 = {'deaths':44275,'yll':235720,'burden':28472904556}
