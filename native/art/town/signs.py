"""All lettering in town on one sheet. rect(name) gives the place on the sheet (no libraries needed); running this file paints it.
   python signs.py [preview dir]
Letters are drawn with typefaces installed on this machine (only the picture is shipped); without them Barlow Condensed from assets/ui/fonts is used."""
import math, os, random
W, H = 4096, 2048
CREAM, INK, RED, NAVY, GREEN, GOLD, PURPLE, RUST = '#EDE6D3', '#23262A', '#A5342B', '#24405C', '#2E5A48', '#D9A93A', '#4B2A66', '#7A4630'
C, B, S, R_, K, BR, IM, ST, G, SL, GI, FR, CO, BM, PX = 'coop', 'barlow', 'script', 'rock', 'rockx', 'broad', 'impact', 'stencil', 'gill', 'slab', 'gillx', 'frank', 'comic', 'bmed', 'plex'
# name: (width m, height m, pixels per m, ground, [(text, face, cap height as part of the height, x, y middle, color, anchor)], look, options)
# look: enamel (plate with chips), board (painted wood), vinyl (clean), light (plastic light box), wall (paint on a wall, no ground), paper
L = {
 'valdane': (7.6, 1.45, 170, PURPLE, [('VALDANE MOTORS', C, .44, .5, .42, '#F2C230', 'm'), ('If it runs, it is under oath.', S, .17, .5, .82, CREAM, 'm')], 'light', dict(border='#F2C230')),
 'valdane_pole': (2.2, 1.5, 170, '#F2C230', [('WE BUY', IM, .28, .5, .25, PURPLE, 'm'), ('ANYTHING', IM, .28, .5, .60, PURPLE, 'm'), ('555-0142', B, .13, .5, .88, INK, 'm')], 'board', {}),
 'valdane_banner': (5.0, .8, 130, CREAM, [('NO CREDIT? NO QUESTIONS.', IM, .5, .5, .5, PURPLE, 'm')], 'paper', {}),
 'bait': (4.4, .82, 190, '#2F6A78', [('BAIT', C, .56, .17, .5, CREAM, 'm', .27), ('TACKLE', C, .42, .52, .5, '#F0C24A', 'm', .36), ('ICE', C, .56, .86, .5, CREAM, 'm', .2)], 'board', {}),
 'ice': (1.1, .38, 260, '#E8EEF0', [('ICE', K, .62, .5, .52, '#1F6FA3', 'm')], 'vinyl', dict(border='#1F6FA3')),
 'worms': (.62, .78, 230, '#D8CDB0', [('WORMS', CO, .15, .5, .18, INK, 'm'), ('ALIVE', CO, .15, .5, .43, RED, 'm'), ('MUSSELS', CO, .11, .5, .67, INK, 'm'), ('ask', S, .13, .5, .88, INK, 'm')], 'board', {}),
 'billboard': (6.6, 3.1, 130, '#CFE0DA', [('BRIGHTWORK', GI, .20, .035, .17, '#8E2F27', 'l', .62), ('PAINT AND VARNISH', G, .085, .04, .35, INK, 'l', .5), ('It can be saved.', S, .17, .04, .62, '#24405C', 'l', .44), ('MARKET STREET, CAREEN', B, .06, .04, .90, INK, 'l')], 'paper', dict(art='boat')),
 'street_harbor': (1.25, .22, 330, '#2B4C45', [('HARBOR ROAD', B, .56, .5, .5, CREAM, 'm')], 'enamel', dict(border=CREAM)),
 'street_market': (1.25, .22, 330, '#2B4C45', [('MARKET STREET', B, .56, .5, .5, CREAM, 'm')], 'enamel', dict(border=CREAM)),
 'street_caulkers': (1.25, .22, 330, '#2B4C45', [('CAULKERS ROW', B, .56, .5, .5, CREAM, 'm')], 'enamel', dict(border=CREAM)),
 'street_railside': (1.0, .22, 330, '#2B4C45', [('RAILSIDE', B, .56, .5, .5, CREAM, 'm')], 'enamel', dict(border=CREAM)),
 'street_customs': (1.25, .22, 330, '#2B4C45', [('CUSTOMS HILL', B, .56, .5, .5, CREAM, 'm')], 'enamel', dict(border=CREAM)),
 'street_ropewalk': (1.4, .22, 330, '#2B4C45', [('ROPEWALK BENDS', B, .56, .5, .5, CREAM, 'm')], 'enamel', dict(border=CREAM)),
 'street_slip': (1.0, .22, 330, '#2B4C45', [('SLIP LANE', B, .56, .5, .5, CREAM, 'm')], 'enamel', dict(border=CREAM)),
 'stop': (.76, .76, 330, '#A82A24', [('STOP', B, .36, .5, .5, '#F2EEE4', 'm')], 'enamel', dict(shape='oct', border='#F2EEE4')),
 'speed': (.6, .76, 300, '#F0EDE2', [('SPEED', B, .13, .5, .16, INK, 'm'), ('LIMIT', B, .13, .5, .34, INK, 'm'), ('25', B, .38, .5, .68, INK, 'm')], 'enamel', dict(border=INK)),
 'curve': (.76, .76, 260, '#E3B32E', [], 'enamel', dict(shape='diamond', border=INK, art='curve')),
 'chevron': (.6, .76, 220, '#E3B32E', [], 'enamel', dict(art='chevron')),
 'hill': (.76, .76, 260, '#E3B32E', [('9.5%', B, .15, .5, .71, INK, 'm')], 'enamel', dict(shape='diamond', border=INK, art='hill')),
 'rough': (.9, .6, 260, '#E07B2A', [('ROUGH', B, .30, .5, .30, INK, 'm'), ('ROAD', B, .30, .5, .72, INK, 'm')], 'enamel', dict(border=INK)),
 'noparking': (.45, .6, 300, '#F0EDE2', [('NO', B, .24, .5, .2, RED, 'm'), ('PARKING', B, .17, .5, .48, RED, 'm'), ('BOATS TOO', B, .11, .5, .78, INK, 'm')], 'enamel', dict(border=RED)),
 'bus': (.5, .62, 300, '#24405C', [('BUS', B, .36, .5, .35, CREAM, 'm'), ('HARBOR LOOP', B, .12, .5, .75, '#D9A93A', 'm')], 'enamel', dict(border=CREAM)),
 'telephone': (.82, .17, 330, '#EDE6D3', [('TELEPHONE', B, .58, .5, .5, NAVY, 'm')], 'light', {}),
 'for_sale': (.68, .58, 330, '#F0EBDC', [('FOR SALE', B, .24, .5, .25, RED, 'm'), ('Moving south.', S, .15, .5, .56, INK, 'm'), ('555-0117', B, .15, .5, .84, INK, 'm')], 'vinyl', dict(border=RED)),
 'private': (.5, .3, 300, '#EDE6D3', [('PRIVATE', B, .32, .5, .34, INK, 'm'), ('That means you.', S, .18, .5, .74, INK, 'm')], 'board', {}),
 'lockups': (2.6, .5, 190, '#36506A', [('LOCK-UPS 1 TO 8', B, .46, .5, .40, CREAM, 'm'), ('TO LET   555-0163', B, .17, .5, .82, '#D9A93A', 'm')], 'board', {}),
 'stanton': (3.5, .62, 190, '#A5342B', [('STANTON CARS', C, .46, .5, .43, CREAM, 'm'), ('PITCH 1    555-0121', B, .16, .5, .84, '#F0C24A', 'm')], 'board', {}),
 'costigan': (3.5, .62, 190, '#F0EBDC', [('BEV COSTIGAN', K, .42, .5, .40, '#1F5A4A', 'm'), ('SOUND CARS  FAIR WORDS', B, .19, .5, .82, RED, 'm')], 'vinyl', dict(border='#1F5A4A')),
 'marchetti': (3.5, .62, 190, '#25364A', [('Marchetti & Son', S, .60, .5, .44, '#F0C24A', 'm'), ('SINCE 1961', B, .15, .5, .88, CREAM, 'm')], 'board', {}),
 'abramian': (3.5, .62, 190, '#D9A93A', [('SOL ABRAMIAN', IM, .48, .5, .42, INK, 'm'), ('I KNOW A GUY. IT IS ME.', B, .17, .5, .85, INK, 'm')], 'board', {}),
 'pitches': (3.2, 1.0, 150, '#EDE6D3', [('RAILSIDE', BR, .26, .5, .28, RUST, 'm'), ('PITCHES 1 TO 4', B, .22, .5, .62, INK, 'm'), ('BUY SELL SWAP', B, .13, .5, .87, RED, 'm')], 'board', {}),
 'auction': (13.0, 1.5, 100, '#24405C', [('SALLOW QUAY CAR AUCTIONS', B, .52, .5, .44, '#F2EEE4', 'm'), ('BIDDERS REGISTER INSIDE. SOLD AS SEEN, HEARD AND SMELLED.', B, .14, .5, .86, '#D9A93A', 'm')], 'board', {}),
 'fishhall': (12.0, 1.7, 60, None, [('SALLOW QUAY FISH HALL  1911', BR, .58, .5, .5, '#D5CDB6', 'm')], 'wall', {}),
 'tern': (6.0, .8, 120, '#F0EEE6', [('TERN', GI, .60, .16, .5, '#C5402F', 'm', .27), ('GAS', G, .55, .43, .5, NAVY, 'm', .2)], 'light', dict(art='tern')),
 'tern_board': (1.8, 3.0, 150, '#F0EEE6', [('TERN', GI, .10, .5, .10, '#C5402F', 'm'), ('REGULAR', B, .045, .06, .26, INK, 'l'), ('1.06.9', B, .095, .94, .36, INK, 'r'), ('SUPER', B, .045, .06, .50, INK, 'l'), ('1.18.9', B, .095, .94, .60, INK, 'r'), ('DIESEL', B, .045, .06, .74, INK, 'l'), ('1.01.9', B, .095, .94, .84, INK, 'r')], 'light', dict(border='#C5402F')),
 'carwash': (8.0, .95, 110, '#2C7A8C', [('LOW TIDE CAR WASH', C, .54, .5, .48, CREAM, 'm')], 'board', dict(border=CREAM)),
 'halyard': (9.0, 1.0, 110, '#B33A2C', [('HALYARD', GI, .56, .27, .5, CREAM, 'm', .46), ('AUTO PARTS', B, .50, .75, .5, '#F0C24A', 'm', .4)], 'light', {}),
 'osei': (4.6, .75, 160, '#5C3A2A', [('Osei Bakery', S, .70, .5, .48, '#F0DDB0', 'm')], 'board', dict(border='#F0DDB0')),
 'achterberg': (5.6, .75, 140, '#EDE6D3', [('ACHTERBERG', R_, .38, .5, .36, NAVY, 'm'), ('DRIVING SCHOOL   PATIENCE INCLUDED', B, .20, .5, .80, RED, 'm')], 'board', {}),
 'tidings': (6.0, .8, 130, None, [('The Careen Tidings', 'black', .74, .5, .5, '#22262A', 'm')], 'wall', dict(solid=1)),
 'cinema': (1.3, 7.0, 90, '#8E2A2A', [(c, BR, .085, .5, .07 + i * .107, '#F2D27A', 'm') for i, c in enumerate('CORMORANT')], 'light', dict(border='#F2D27A')),
 'marquee': (6.4, 1.3, 120, '#F2EFE4', [('THE LAST FERRY   7.30', B, .25, .5, .22, INK, 'm'), ('ALSO  A DOG NAMED FRIDAY', B, .25, .5, .51, INK, 'm'), ('HE TED OVER TONIGHT', B, .25, .5, .80, RED, 'm')], 'light', dict(rows=3)),
 'diner': (6.8, 1.15, 140, '#2B5F6B', [('Leading Light', S, .62, .32, .47, '#F4E3B4', 'm', .54), ('DINER', K, .50, .79, .5, '#E8634A', 'm', .33)], 'light', dict(border='#F4E3B4')),
 'brightwork': (8.0, .9, 120, '#8E2F27', [('BRIGHTWORK', GI, .50, .29, .5, CREAM, 'm', .5), ('PAINT AND VARNISH', G, .30, .77, .52, '#F0C24A', 'm', .38)], 'board', {}),
 'tran': (4.4, .7, 150, '#2A2D33', [('TRAN PHOTO', G, .44, .5, .42, CREAM, 'm'), ('PASSPORTS  WEDDINGS  PROOF', B, .17, .5, .82, '#D9A93A', 'm')], 'board', {}),
 'laundromat': (5.4, .75, 140, '#E9EEF0', [('SPIN CYCLE LAUNDROMAT', C, .46, .5, .5, '#2F7F9A', 'm')], 'light', dict(border='#2F7F9A')),
 'bilge': (4.6, .85, 150, '#1F2B2A', [('The Bilge Pump', 'black', .60, .5, .5, '#D9A93A', 'm')], 'board', dict(border='#D9A93A')),
 'townhall': (7.0, .55, 130, None, [('CAREEN TOWN HALL', 'roman', .74, .5, .5, '#3A3630', 'm')], 'wall', dict(solid=1)),
 'claims': (.9, .36, 260, '#2B2F2E', [('SMALL CLAIMS', B, .32, .5, .32, GOLD, 'm'), ('MIND THE STEP', B, .22, .5, .74, CREAM, 'm')], 'enamel', {}),
 'salvage': (5.6, 1.3, 120, '#C9B48A', [('HOOK AND CHAIN', K, .34, .5, .30, '#7A2A20', 'm'), ('SALVAGE  PARTS  SCRAP', B, .22, .5, .66, INK, 'm'), ('555-0171', B, .14, .5, .89, INK, 'm')], 'board', {}),
 'pruitt': (6.6, .95, 120, '#EDE6D3', [('PRUITT BODYWORK', K, .44, .5, .40, '#B5452E', 'm'), ('DENTS OUT.  QUESTIONS EXTRA.', B, .19, .5, .82, INK, 'm')], 'board', {}),
 'brandt': (6.0, .95, 120, '#2D3B36', [('BRANDT ENGINES', R_, .46, .5, .44, '#E3D9BE', 'm'), ('N. BRANDT   REBUILDS', B, .17, .5, .85, '#D9A93A', 'm')], 'board', {}),
 'reyes': (6.4, .9, 120, '#D9602C', [('REYES COURIER', 'framd', .52, .5, .5, '#F6F1E4', 'm')], 'vinyl', {}),
 'storage': (5.2, 1.0, 120, '#E3B32E', [('RAILSIDE STORAGE', B, .40, .5, .36, INK, 'm'), ('UNITS 1 TO 24    555-0188', B, .20, .5, .78, INK, 'm')], 'vinyl', dict(border=INK)),
 'icewall': (14.0, 3.2, 40, None, [('CAREEN ICE', BR, .72, .5, .5, '#C9D2D2', 'm')], 'wall', {}),
 'topfarm': (2.8, .7, 170, '#7B6A4E', [('TOP FARM', R_, .44, .5, .38, CREAM, 'm'), ('EGGS  GOATS  CARS', B, .20, .5, .80, '#F0C24A', 'm')], 'board', {}),
 'tower': (13.0, 3.6, 60, None, [('CAREEN', 'rockx', .72, .5, .5, '#26425A', 'm')], 'wall', dict(gone=.52)),
 'canneryw': (16.0, 2.6, 40, None, [('GULL BRAND SARDINES', BR, .60, .5, .5, '#D9CDAE', 'm')], 'wall', dict(gone=.5)),
 'dance': (.42, .6, 420, '#E5A33A', [('DANCE', IM, .20, .5, .2, RED, 'm'), ('BILGE PUMP', B, .13, .5, .45, INK, 'm'), ('SATURDAY', B, .13, .5, .62, INK, 'm'), ('bring shoes', S, .11, .5, .84, INK, 'm')], 'paper', {}),
 'lostcat': (.3, .42, 420, '#EFEBDF', [('LOST CAT', B, .16, .5, .15, INK, 'm'), ('answers to', S, .08, .5, .66, INK, 'm'), ('nothing', S, .10, .5, .78, INK, 'm'), ('555-0109', B, .08, .5, .91, INK, 'm')], 'paper', dict(art='cat')),
 'school': (.42, .6, 420, '#CFE0E6', [('SCHOOL', B, .17, .5, .2, NAVY, 'm'), ('MONDAY', B, .17, .5, .42, NAVY, 'm'), ('Slow down.', S, .15, .5, .74, RED, 'm')], 'paper', {}),
 'insure': (1.1, 1.5, 230, '#F0EBDC', [('INSURED?', K, .13, .5, .16, NAVY, 'm'), ('He was sure', S, .10, .5, .66, INK, 'm'), ('he was.', S, .10, .5, .78, INK, 'm'), ('MUTUAL OF CAREEN', B, .05, .5, .92, INK, 'm')], 'paper', dict(art='crash')),
 'open': (.5, .26, 330, '#F0EBDC', [('OPEN', B, .6, .5, .5, GREEN, 'm')], 'vinyl', dict(border=GREEN)),
 'steps': (.8, .42, 260, '#2B4C45', [('THE STEPS', B, .36, .5, .32, CREAM, 'm'), ('72 OF THEM. YOU COUNT.', B, .18, .5, .74, GOLD, 'm')], 'enamel', dict(border=CREAM)),
 'gravel': (1.1, .4, 220, '#E3B32E', [('RUNAWAY CARS', B, .38, .5, .5, INK, 'm')], 'enamel', dict(border=INK)),
 'tax': (1.0, .4, 220, '#F0EBDC', [('DO NOT FEED THE GULLS', B, .30, .5, .36, INK, 'm'), ('They have eaten.', S, .22, .5, .76, INK, 'm')], 'board', {}),
 # the five places a trader visits: written with the typefaces that ship with the game
 'auct_pole': (2.0, 2.0, 170, '#24405C', [('CAR', B, .24, .5, .19, '#F2EEE4', 'm'), ('AUCTION', B, .24, .5, .49, '#F0C24A', 'm'), ('SALLOW QUAY FISH HALL', BM, .075, .5, .72, '#F2EEE4', 'm'), ('NO FISH SINCE 1978', BM, .075, .5, .87, '#F2EEE4', 'm')], 'board', dict(border='#F2EEE4')),
 'rules': (1.15, 1.5, 230, '#262B2A', [('HOUSE RULES', B, .085, .5, .10, '#F0C24A', 'm'), ('1  A NOD IS A BID.', PX, .044, .08, .27, '#E9E4D6', 'l'), ('2  SO IS A SNEEZE.', PX, .044, .08, .39, '#E9E4D6', 'l'), ('3  YOU LOOKED FIRST.', PX, .044, .08, .51, '#E9E4D6', 'l'), ('4  THE HAMMER IS', PX, .044, .08, .63, '#E9E4D6', 'l'), ('   ALWAYS RIGHT.', PX, .044, .08, .71, '#E9E4D6', 'l'), ('5  PUSH IT HOME', PX, .044, .08, .83, '#E9E4D6', 'l'), ('   IF YOU MUST.', PX, .044, .08, .91, '#E9E4D6', 'l')], 'board', dict(border='#7A6A4E')),
 'register': (1.25, .42, 240, '#EDE6D3', [('BIDDERS REGISTER', B, .30, .5, .31, NAVY, 'm'), ('IN THE CABIN, WITH CASH', BM, .19, .5, .74, RED, 'm')], 'enamel', dict(border=NAVY)),
 'banner': (4.8, .56, 120, '#EDE6D3', [('NO REFUNDS.  NO REGRETS.  NO REVERSE GEAR.', B, .46, .5, .5, RED, 'm', .94)], 'paper', {}),
 'news': (.34, .34, 330, '#EFEBDF', [('TIDINGS', B, .20, .5, .18, INK, 'm'), ('GULL', B, .22, .5, .50, INK, 'm'), ('TAKES HAT', B, .20, .5, .78, INK, 'm')], 'paper', {}),
 'news2': (.34, .34, 330, '#F0D98A', [('WHEELS', B, .22, .5, .20, RED, 'm'), ('AND DEALS', B, .16, .5, .44, INK, 'm'), ('FREE', B, .28, .5, .76, INK, 'm')], 'paper', {}),
 'coffee': (.62, .80, 230, '#7A3B2A', [('COFFEE', B, .16, .5, .15, '#F4E3B4', 'm'), ('.59', B, .24, .5, .42, '#F0C24A', 'm'), ("YESTERDAY'S", B, .10, .5, .68, '#F4E3B4', 'm'), ('.29', B, .14, .5, .86, '#F0C24A', 'm')], 'paper', {}),
 'oilad': (.66, .90, 220, '#23292B', [('LOOK', B, .15, .5, .14, '#F0C24A', 'm'), ('UNDER THE', B, .10, .5, .33, CREAM, 'm'), ('HOOD', B, .15, .5, .50, '#F0C24A', 'm'), ('10W-40   4.99', PX, .06, .5, .72, CREAM, 'm'), ('CHEAPER THAN AN ENGINE', BM, .05, .5, .88, CREAM, 'm')], 'paper', {}),
 'propane': (.62, .26, 260, '#EDE6D3', [('PROPANE', B, .44, .5, .38, RED, 'm'), ('NO SMOKING. REALLY.', BM, .20, .5, .80, INK, 'm')], 'enamel', dict(border=RED)),
 'air': (.5, .36, 280, '#EDE6D3', [('AIR', B, .38, .5, .30, NAVY, 'm'), ('STILL FREE', B, .22, .5, .74, RED, 'm')], 'enamel', dict(border=NAVY)),
 'cash': (2.2, 1.1, 170, '#E0C04A', [('CASH FOR CARS', B, .30, .5, .26, INK, 'm'), ('ANY SHAPE.  ANY REASON.', B, .16, .5, .59, '#7A2A20', 'm'), ('BRING THE PAPERS OR A GOOD STORY', BM, .085, .5, .83, INK, 'm')], 'board', {}),
 'dog': (.5, .4, 280, '#EDE6D3', [('DOG BITES', B, .30, .5, .32, RED, 'm'), ('OWNER TOO', B, .22, .5, .72, INK, 'm')], 'enamel', dict(border=RED)),
 'prices': (1.15, 1.35, 220, '#262B2A', [('WE PAY', B, .11, .5, .11, '#F0C24A', 'm'), ('STEEL    .04 LB', PX, .058, .08, .30, '#E9E4D6', 'l'), ('ALLOY    .29 LB', PX, .058, .08, .43, '#E9E4D6', 'l'), ('COPPER   .89 LB', PX, .058, .08, .56, '#E9E4D6', 'l'), ('BATTERY 1.90 EA', PX, .058, .08, .69, '#E9E4D6', 'l'), ('ADVICE     FREE', PX, .058, .08, .86, '#F0C24A', 'l')], 'board', dict(border='#7A6A4E')),
 'batteries': (.78, .96, 210, '#F0C24A', [('BATTERIES', B, .13, .5, .14, RED, 'm'), ('39.90', B, .26, .5, .42, INK, 'm'), ('4.00 BACK FOR', BM, .08, .5, .69, INK, 'm'), ('YOUR DEAD ONE', BM, .08, .5, .84, INK, 'm')], 'paper', {}),
 'oldbatt': (.8, .32, 230, '#EDE6D3', [('OLD BATTERIES HERE', B, .30, .5, .32, INK, 'm'), ('NOT IN THE HARBOR', B, .26, .5, .72, RED, 'm')], 'enamel', dict(border=INK)),
 'exhausts': (1.75, .32, 210, '#B33A2C', [('EXHAUSTS', B, .52, .27, .5, CREAM, 'm', .46), ('BY EAR OR BY LENGTH', BM, .30, .74, .5, '#F0C24A', 'm', .44)], 'enamel', dict(border=CREAM)),
 'colors': (2.0, .5, 190, '#EDE6D3', [('1,042 COLORS', B, .38, .5, .33, NAVY, 'm'), ('BRING A CHIP. WE FIND THE OTHER ONE.', BM, .17, .5, .77, '#8E2F27', 'm')], 'board', {}),
 'wetpaint': (.36, .26, 300, '#F4F0E4', [('WET PAINT', B, .28, .5, .34, RED, 'm'), ('ALWAYS', B, .24, .5, .74, INK, 'm')], 'paper', {}),
}
L['steps'][4][1] = ('36 OF THEM', B, .20, .5, .74, GOLD, 'm')
L['marquee'][4][2] = ('HEATED OVERNIGHT', B, .25, .5, .80, RED, 'm')
for i in range(1, 13): L[f'no{i}'] = (.2, .16, 420, '#27466A' if i % 2 else '#EFEADC', [(str(i), R_, .60, .5, .5, CREAM if i % 2 else INK, 'm')], 'enamel', dict(border=CREAM if i % 2 else INK))
for i in range(1, 5): L[f'lot{i}'] = (.46, .52, 260, '#EDE6D3', [('LOT', B, .20, .5, .18, NAVY, 'm'), (str(i), B, .56, .5, .63, RED, 'm')], 'enamel', dict(border=NAVY))
for i in range(1, 9): L[f'unit{i}'] = (.45, .55, 200, None, [(str(i), ST, .8, .5, .5, '#E9E4D6', 'm')], 'wall', dict(solid=1))
def layout():
    out, x, y, row = {}, 4, 4, 0
    for n, s in sorted(L.items(), key=lambda q: -q[1][1] * q[1][2]):
        w, h = round(s[0] * s[2]), round(s[1] * s[2])
        if x + w + 4 > W: x, y, row = 4, y + row + 8, 0
        out[n] = (x, y, w, h); x += w + 8; row = max(row, h)
    assert y + row < H, ('sheet full', y + row); return out
AT = layout()
def rect(n):
    x, y, w, h = AT[n]; return x / W, (y + h) / H, (x + w) / W, y / H, L[n][0] / L[n][1]

def paint(preview=None):
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
    here = os.path.dirname(os.path.abspath(__file__)); ui = os.path.normpath(os.path.join(here, '..', '..', 'assets', 'ui', 'fonts')); win = 'C:/Windows/Fonts/'; back = os.path.join(ui, 'BarlowCondensed-SemiBold.ttf')
    F = dict(coop='COOPBL.TTF', script='BRUSHSCI.TTF', rock='ROCKB.TTF', rockx='ROCKEB.TTF', broad='BRITANIC.TTF', impact='impact.ttf', stencil='STENCIL.TTF', gill='GILB____.TTF', gillx='GILSANUB.TTF', slab='ROCK.TTF', frank='framd.ttf', framd='framdit.ttf', comic='segoeprb.ttf', black='OLDENGL.TTF', roman='GOUDOSB.TTF'); cache = {}
    def font(k, px):
        own = dict(bmed='BarlowCondensed-Medium.ttf', plex='IBMPlexMono-SemiBold.ttf').get(k); p = os.path.join(ui, own) if own else back if k == 'barlow' or not os.path.exists(win + F.get(k, '-')) else win + F[k]
        if (p, px) not in cache: cache[p, px] = ImageFont.truetype(p, px)
        return cache[p, px]
    rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)); rng = np.random.default_rng(7)
    def noise(w, h, s, k=3):
        a = np.zeros((h, w)); t = 0
        for i in range(k): q = max(2, s // 2 ** i); g = Image.fromarray((rng.random((max(2, h // q + 2), max(2, w // q + 2))) * 255).astype('uint8')).resize((w, h), Image.BICUBIC); a += np.asarray(g) / 255 * .6 ** i; t += .6 ** i
        return a / t
    sheet = Image.new('RGBA', (W, H), (128, 128, 128, 0)); Q = 3
    for n, (wm, hm, ppm, bg, lines, look, o) in L.items():
        x, y, w, h = AT[n]; r = random.Random(n); im = Image.new('RGBA', (w * Q, h * Q), rgb(bg) + (255,) if bg else (0, 0, 0, 0)); d = ImageDraw.Draw(im); Wq, Hq = w * Q, h * Q
        if o.get('border'): t = max(3, int(min(Wq, Hq) * .035)); m = t; d.rounded_rectangle((m, m, Wq - m, Hq - m), radius=t * 2, outline=rgb(o['border']), width=max(2, t // 2))
        if o.get('art'): art(o['art'], d, Wq, Hq, rgb)
        if o.get('rows'): [d.line((0, Hq * i / o['rows'], Wq, Hq * i / o['rows']), fill=(150, 148, 140, 255), width=Q * 2) for i in range(1, o['rows'])]
        for t, f, cap, tx, ty, col, an, *mx in lines:
            px = int(cap * Hq * 1.38); fnt = font(f, px); l, tp, rr, bt = d.textbbox((0, 0), t, font=fnt); lim = Wq * (mx[0] if mx else .90)
            if rr - l > lim: px = int(px * lim / (rr - l)); fnt = font(f, px); l, tp, rr, bt = d.textbbox((0, 0), t, font=fnt)
            cb = d.textbbox((0, 0), 'H' if f not in ('script', 'comic', 'black') else t, font=fnt); cy = (cb[1] + cb[3]) / 2; X = tx * Wq - ((l + rr) / 2 if an == 'm' else l if an == 'l' else rr); Y = ty * Hq - cy
            if look == 'board' and cap > .3: d.text((X + px * .035, Y + px * .035), t, font=fnt, fill=tuple(int(c * .45) for c in rgb(bg)) + (255,))
            d.text((X, Y), t, font=fnt, fill=rgb(col) + (255,))
        im = im.resize((w, h), Image.LANCZOS); a = np.asarray(im).astype(float) / 255; c, al = a[..., :3].copy(), a[..., 3].copy()
        big, mid, fine = noise(w, h, max(24, ppm)), noise(w, h, max(8, ppm // 6)), noise(w, h, 4, 2)
        lum = c @ [.3, .6, .1]; fade = {'enamel': .06, 'board': .20, 'vinyl': .08, 'light': .08, 'wall': .15, 'paper': .16}[look]; c = c * (1 - fade) + (lum[..., None] * .5 + .38) * fade; c *= (.93 + .14 * big)[..., None]
        if look in ('board', 'enamel'):  # chips, more at the edges and at the screws
            yy, xx = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)) / ppm; edge = np.exp(-e / (.025 if look == 'enamel' else .06)); scr = np.zeros((h, w)); S_ = []
            for sx in ([.06, .94] if wm < 2 else np.linspace(.03, .97, max(3, int(wm / 1.2)))): S_ += [(sx * w, .1 * h if hm > .3 else .5 * h)] + ([(sx * w, .9 * h)] if hm > .3 else [])
            for sx, sy in S_: q = np.hypot(xx - sx, yy - sy) / ppm; scr = np.maximum(scr, np.exp(-q / .02))
            k = .55 * mid + .45 * fine + .30 * edge + .28 * scr; th = .90 if look == 'enamel' else .84; m = np.clip((k - th) * 14, 0, 1)[..., None]; bare = np.array([.30, .15, .08]) * (.7 + .6 * fine[..., None]) if look == 'enamel' else np.array([.42, .36, .29]) * (.7 + .5 * fine[..., None]); halo = np.clip((k - th + .07) * 9, 0, 1)[..., None] * (1 - m); c = c * (1 - .35 * halo); c = c * (1 - m) + bare * m
            for sx, sy in S_: q = np.hypot(xx - sx, yy - sy) / ppm; s_ = (q < .008)[..., None]; c = np.where(s_, np.array([.42, .38, .34]) * (.8 + .4 * fine[..., None]), c); run = (np.abs(xx - sx) < .006 * ppm) & (yy > sy) & (yy < sy + ppm * .16); c = np.where(run[..., None], c * [.86, .72, .60], c)
            if look == 'board': g = noise(w, max(2, h // 1), 3, 1); lap = np.sin(yy / ppm / .19 * math.pi * 2)[..., None]; c *= 1 - .05 * (lap > .985); c *= (.97 + .06 * np.asarray(Image.fromarray((rng.random((h, max(2, w // 40))) * 255).astype('uint8')).resize((w, h), Image.BICUBIC)) / 255)[..., None]
        if look == 'paper': c *= (.95 + .08 * noise(w, h, max(10, ppm // 3)))[..., None]; seam = (np.arange(w) % max(40, int(1.1 * ppm)) < 2)[None, :, None]; c = np.where(seam & (w > 400), c * .86, c)
        if look == 'light': c *= 1.02
        if look == 'wall': gone = o.get('gone', .30 if not o.get('solid') else .10); k = .5 * mid + .3 * fine + .2 * big; al = al * np.clip((k - gone + .10) * 7, 0, 1) * (.95 if o.get('solid') else .80)
        if o.get('shape'):
            m = Image.new('L', (w * 4, h * 4), 0); t = .2929 if o['shape'] == 'oct' else .5; P_ = [(t, 0), (1 - t, 0), (1, t), (1, 1 - t), (1 - t, 1), (t, 1), (0, 1 - t), (0, t)]; ImageDraw.Draw(m).polygon([(p * w * 4, q * h * 4) for p, q in P_], fill=255); mm = np.asarray(m.resize((w, h), Image.LANCZOS)) / 255; al = al * mm; inner = np.asarray(m.resize((w, h)).filter(ImageFilter.GaussianBlur(h * .012))) / 255
            q = Image.new('L', (w * 4, h * 4), 0); ImageDraw.Draw(q).polygon([(w * 4 * (.5 + (p - .5) * .93), h * 4 * (.5 + (v - .5) * .93)) for p, v in P_], fill=255); ImageDraw.Draw(q).polygon([(w * 4 * (.5 + (p - .5) * .88), h * 4 * (.5 + (v - .5) * .88)) for p, v in P_], fill=0); ring = (np.asarray(q.resize((w, h), Image.LANCZOS)) / 255)[..., None]; c = c * (1 - ring) + np.array(rgb(o['border'])) / 255 * ring
        out = np.dstack([np.clip(c, 0.02, .97), al]); tile = Image.fromarray((out * 255 + .5).astype('uint8'), 'RGBA')
        pad = Image.new('RGBA', (w + 8, h + 8)); 
        for dx, dy in ((0, 0), (8, 8), (0, 8), (8, 0), (4, 0), (4, 8), (0, 4), (8, 4), (4, 4)): pad.paste(tile, (dx, dy))
        sheet.paste(pad, (x - 4, y - 4))
    t = os.path.normpath(os.path.join(here, '..', '..', 'assets', 'town', 'textures', 'signs.png')); a = np.asarray(sheet).copy(); low = a[..., 3] < 3; a[low, 3] = 0; Image.fromarray(a).save(t, optimize=False); print('signs', t, os.path.getsize(t) // 1024, 'KB')
    if preview: bgp = Image.new('RGBA', (W, H), (120, 110, 100, 255)); bgp.alpha_composite(sheet); bgp.convert('RGB').resize((1800, 900), Image.LANCZOS).save(os.path.join(preview, 'signs_view.png'))
def art(k, d, w, h, rgb):
    f = lambda pts, c: d.polygon([(x * w, y * h) for x, y in pts], fill=rgb(c) + (255,)); ln = lambda pts, c, t: d.line([(x * w, y * h) for x, y in pts], fill=rgb(c) + (255,), width=int(t * h), joint='curve')
    if k == 'boat':
        d.rectangle((0, h * .80, w, h), fill=rgb('#7FB0AE') + (255,)); f([(.52, .56), (.97, .50), (.90, .80), (.60, .80)], '#B5452E'); f([(.75, .53), (.965, .505), (.90, .80), (.75, .80)], '#C9BBA0'); f([(.60, .80), (.90, .80), (.885, .86), (.62, .86)], '#5A2A22'); f([(.66, .54), (.68, .36), (.82, .35), (.83, .525)], '#F2EEE2'); f([(.70, .48), (.71, .40), (.755, .40), (.755, .475)], '#24405C'); f([(.77, .47), (.77, .40), (.81, .395), (.812, .465)], '#24405C'); ln([(.75, .36), (.75, .08)], '#5C4632', .012); ln([(.75, .10), (.93, .49)], '#5C4632', .004); f([(.745, .16), (.80, .115), (.815, .125), (.76, .185)], '#8E2F27'); [ln([(.52 + i * .06, .88 + (i % 2) * .04), (.56 + i * .06, .88 + (i % 2) * .04)], '#CFE0DA', .008) for i in range(8)]; f([(0, .80), (.5, .80), (.5, .805), (0, .805)], '#7FB0AE')
        d.rectangle((0, h * .955, w, h), fill=rgb('#CFE0DA') + (255,)); d.rectangle((0, h * .80, w * .5, h), fill=rgb('#CFE0DA') + (255,))
    if k == 'curve': ln([(.42, .76), (.42, .56), (.44, .48), (.50, .43), (.56, .38), (.58, .30)], '#23262A', .085); f([(.58, .16), (.70, .34), (.46, .34)], '#23262A')
    if k == 'chevron': f([(.12, .05), (.48, .05), (.90, .5), (.48, .95), (.12, .95), (.54, .5)], '#23262A')
    if k == 'hill': f([(.22, .58), (.78, .58), (.22, .36)], '#23262A'); f([(.44, .30), (.66, .385), (.64, .455), (.42, .37)], '#23262A')
    if k == 'tern': ln([(.56, .55), (.68, .32), (.78, .48), (.90, .22)], '#24405C', .09); f([(.74, .40), (.82, .40), (.80, .72)], '#24405C'); f([(.555, .50), (.60, .55), (.54, .62)], '#C5402F')
    if k == 'cat': f([(.36, .36), (.38, .26), (.45, .31), (.55, .31), (.62, .26), (.64, .36), (.62, .52), (.50, .58), (.38, .52)], '#4A4A48'); [d.ellipse((w * (x - .025), h * .40, w * (x + .025), h * .43), fill=rgb('#D9A93A') + (255,)) for x in (.44, .56)]
    if k == 'crash': f([(.12, .50), (.18, .40), (.34, .39), (.42, .46), (.52, .47), (.54, .53), (.12, .54)], '#A5342B'); [d.ellipse((w * (x - .05), h * .505, w * (x + .05), h * .575), fill=rgb('#23262A') + (255,)) for x in (.22, .44)]; f([(.60, .26), (.64, .26), (.66, .57), (.61, .57)], '#5C4632'); ln([(.55, .44), (.60, .38), (.55, .36), (.62, .30)], '#D9A93A', .012)
if __name__ == '__main__':
    import sys; paint(sys.argv[1] if len(sys.argv) > 1 else None)
