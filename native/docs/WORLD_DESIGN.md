# World design: Careen

The town is called **Careen**. To careen a ship is to lay it on its side on the beach, scrape the hull and patch it. That is what the town did for two
hundred years, and what you do now with cars. The name appears on the water tower, the paper and the town hall and nowhere in code.

All positions are meters in Godot axes. **The origin is the garage floor at the shutters, in the middle of the front wall.** The building runs back toward -Z.
The shutters face +Z, toward Harbor Road and the sea. +Z is south, +X is east. Standing in the doorway looking out, east is on your *left*.
**The same plan for programs is `native/world/town/plan.json`.** This document explains it; both were written from one source, and a script compared the numbers in the tables below with that file. If you change one, change both.
The script also checked that no plot, building, road or parked car stands in another, that every place the player can visit touches a road or path, and that every line marked "clear" passes over the buildings and the ground. Trees, poles and parked cars were not part of the sight-line test.

## Six rules of the place
1. **The sea is always on the +Z side.** It is how you know where you are. Faces toward it are the rusty ones.
2. **What stands between you and the sea is Rico.** From your door you look straight over Rico's cars at the water. When Rico goes under, the view opens.
3. **Up is honest work, down is trade.** Harbor level: selling. Middle: living. Top: making and storing.
4. **The kind of house tells you who opens the door.** Boxes on a duplex step: leaving town. Tidy bungalow: just bought a newer one. Old house, shed garage: clearing out. Lock-up: put a lot of money into it.
5. **Every address belongs to somebody, for good.** `sellerName` picks the door. Go there twice and it is the same door.
6. **Nothing is there to fill space.** If a plot has no use, it has weeds and a view.

## Plan
One character is 5 m across and 8 m down. North (-Z) is up. The numbers are X along the top and Z on the left.
```
      -225      -175      -125      -75       -25       25        75        125       175
 -246                                                           YYYYYYYYYYYYY
 -238                                                           YYYYYYYYYYYYY
 -230                                                           YYYYYYYYYYYYY
 -222                                                           YYYYYY##YYYYY
 -214                                                                 ##
 -206 ----------------------------------------------------------------##------------------------
 -198         ########################################################################
 -190       ##        tttttBBBBBB=NNNNN CCCCCCC $$$$$$$$$$$$$ SSSSSSSSSSS IIIIIIIII ##
 -182      ##         tttttBBBBBB=NNNNN CCCCCCC $$$$$$$$$$$$$ SSSSSSSSSSS IIIIIIIII ##
 -174      #          tttttBBBBBB=NNNNN CCCCCCC $$$$$$$$$$$$$ SSSSSSSSSSS IIIIIIIII ##
 -166      #          tttttBBBBBB=NNNNN CCCCCCC               SSSSSSSSSSS IIIIIIIII ##
 -158      #          tttttBBBBBB=NNNNN CCCCCCC               SSSSSSSSSSS IIIIIIIII ##
 -150      #          ttttt      =hhhh                        SSSSSSSSSSS           ##
 -142      #                     =hhhh                                              ##
 -134      ##                    =hhhh                                              ##
 -126       ##              cccccc TTTTTTT           qqqqqqqqquuuuuuqqqq qqqq       ##
 -118         ###           cccccc TTTTTTT  gggggggggqqqqqqqqquuuuuuqqqq qqqq       ##
 -110            ###        cccccc TTTTTTT  gggggggggqqqqqqqqquuuuuuqqqq qqqq       ##
 -102              ##       cccccc TTTTTTT  gggggggggqqqqqqqqquuuuuuqqqq qqqq       ##
  -94               ##        ########################################################
  -86               ##          mmmmm # rrr oooooooooOOOOO =OOOOOuuuuuuOOOOOOOOOO   ## EEEEEEEEE
  -78               ##          mmmmm # rrr oooooooooOOOOO =OOOOOuuuuuuOOOOOOOOOO   ## EEEEEEEEE
  -70               ##          mmmmm # rrr oooooooooOOOOO =OOOOOuuuuuuOOOOOOOOOO   ## EEEEEEEEE
  -62              ##           mmmmm # rrr oooooooooOOOOO =OOOOOuuuuuuOOOOOOOOOO   ## EEEEEEEEE
  -54           ###              nnnn # lll                =                        ## EEEEEEEEE
  -46         ##  AAAAAAAAAAAAA  nnnn # lll                =                        ## EEEEEEEEE
  -38        #    AAAAAAAAAAAAA  dddd # sss                =                        ## EEEEEEEEE
  -30       ##    AAAAAAAAAAAAA  kkkk # sss     GGGGGGGGGG =                        ## EEEEEEEEE
  -22       ##    AAAAAAAAAAAAA  kkkk # ppp ....GGGGGGGGGG =WWWWWWWW FFFFFFFFFF     ## EEEEEEEEE
  -14       ##    AAAAAAAAAAAAA Pkkkk # ppp ....GGGGGGGGGG =WWWWWWWW FFFFFFFFFF LLLL## EEEEEEEEE
   -6       ##    AAAAAAAAAAAAA PPPPP # eee ....GGGGGGGGGG =WWWWWWWW FFFFFFFFFF LLLL## EEEEEEEEE
    2       ##    AAAAAAAAAAAAA PPPPP # eee ....GGGGGGGGGG =WWWWWWWW FFFFFFFFFF LLLL## EEEEEEEEE
   10       ##    AAAAAAAAAAAAA PPPPP # eee ....GGGGGGGGGG =WWWWWWWW FFFFFFFFFF LLLL##
   18 ##########################################################################################
   26        ##                ##~~~~~~~~~~~~~VVVVVVVVVV bb
   34          ################  ~~~~~~~~~~~~~VVVVVVVVVV bb                            HHHHHHH
   42 ~~~~ XXXXXXXXX JJJJJJJJJJJ ~~~~~~~~~~~~~VVVVVVVVVV~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~ HHHHHHH ~
   50 ~~~~ XXXXXXXXX JJJJJJJJJJJ ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~ HHHHHHH ~
   58 ~~~~ XXXXXXXXX JJJJJJJJJJJ ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~ HHHHHHH ~
   66 ~~~~ XXXXXXXXX JJJJJJJJJJJ ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~ HHHHHHH ~
   74 ~~~~ XXXXXXXXX JJJJJJJJJJJ ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~ HHHHHHH ~
   82 ~~~~~~~~~~~~~~~~~~~~~~~~~~:::~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
   90 ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~:::~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
   98 ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~:::*~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
```
`#` road, `=` footpath with steps, `-` railway, `~` sea, `:` breakwater, `*` harbor light, `.` vacant lot, blank is slope, grass and trees.
`G` garage, `V` Valdane Motors, `b` bait shop, `W` car wash, `F` gas, `L` landlord, `P` parts, `k` bakery, `d` driving school, `n` newspaper, `m` cinema, `e` diner,
`p` paint, `s` photo studio, `l` laundromat, `r` bar, `T` town hall, `c` cone yard, `A` auction, `J` junkyard, `X` cannery, `o` overlook, `g` lock-ups, `q` bungalow,
`u` duplex, `O` old house, `t` water tower, `B` body shop, `N` engine shop, `h` cottage, `C` courier, `$` trader pitches, `S` storage, `I` ice works, `Y` farm,
`E` new estates, `H` headland house.

## Roads
Right-hand traffic. Width is curb to curb. Elevation is the crown. Default crossfall is 2% from the crown to both gutters. Total 1.80 km. Corners at junctions have a curb radius of 4 m.

| Road | Center line (x, z, elevation) | Width | Sidewalks | Steepest | Surface |
|---|---|---|---|---|---|
| Harbor Road | (-225, 17, 0.4) (-190, 17, -0.25) (170, 17, -0.25) (225, 17, 0.6) | 8.0 | 2.0 both | 2% | Old asphalt, patched. New and smooth from x = 60 to 165 |
| Market Street | (-62, 17, -0.25) (-62, 8, -0.05) (-62, -88, 6) (-62, -95, 6.1) | 8.2, parking 2.2 on the west | 2.5 both | 6.3% | Stone setts showing through asphalt |
| Caulkers Row | (-104, -95, 6.2) (-62, -95, 6.1) (0, -95, 6.4) (100, -95, 6.2) (170, -95, 6.1) | 7.0, parking 2.0 on the north | 1.8 both | 0.5% | Asphalt, utility trenches |
| Railside | (-150, -200, 13) (170, -200, 13) | 8.0 | 1.8 south, gravel north | 0 | Coarse asphalt, two smooth tracks |
| Customs Hill | (170, 17, -0.25) (170, -25, 0.3) (170, -85, 6) (170, -105, 6.2) (170, -175, 12.6) (170, -200, 13) | 7.0 | 1.8 west, rail east | 9.5% for 60 m, 9.1% for 70 m | Ribbed concrete |
| Ropewalk Bends | corners below | 7.0 | none, guardrail outside | 5.6% | Asphalt, leaves in the gutters |
| Slip Lane | (-90, 17, -0.25) (-104, 35, -0.1) (-178, 35, -0.1) (-190, 17, -0.25) | 6.0 | none | 1% | Concrete slabs, broken |
| Farm track | (100, -200, 13) (100, -220, 13.6) | 3.5 | none | 3% | Two ruts, over a level crossing at z = -209 |

Ropewalk Bends, from the top: start (-150, -200, 13). Each corner is a point and the radius that rounds it. The elevation belongs to the middle of the arc.
| Corner | Radius | Elevation | Banking | Comfortable speed |
|---|---|---|---|---|
| (-198, -200) | 30 | 11.6 | 4% in | 37 km/h (23 mph) |
| (-198, -128) | 26 | 8 | 3% in | 34 km/h (21 mph) |
| (-150, -104) | 26 | 5.8 | **2% out** | 34 km/h (21 mph), and it feels wrong. Soft bushings and shocks show here |
| (-150, -62) | 24 | 3.9 | 3% in | 33 km/h (20 mph) |
| (-190, -44) | 30 | 2.2 | 3% in | 37 km/h (23 mph) |

End at (-190, 17, -0.25), a crossroads: Slip Lane is straight ahead.
Slip Lane rounds its two corners with 14 m.

Footpaths:
| Path | Center line (x, z, elevation) | Width | How it climbs |
|---|---|---|---|
| The Steps | (40.5, 11, -0.15) (40.5, -28, -0.1) (40.5, -30.24, 1.475) (40.5, -34, 1.5) (40.5, -36.24, 3.075) (40.5, -47, 3.15) (40.5, -49.24, 4.725) (40.5, -58, 4.75) (40.5, -60.24, 6.325) (40.5, -89.6, 6.4) | 4 | 36 risers of 175 mm in four flights of 9, treads 280 mm. Between flights nearly level |
| Back Lane | (-85, -100.3, 6.25) (-85, -141, 10.5) (-85, -146, 10.9) (-88, -151, 11.3) (-88, -194, 12.95) | 2.4 | 10% ramp to Halina's cottage, then 4%. Handrail |

Both are short cuts past corners a car has to drive round. Curbs 150 mm, dropped to 25 mm at every entrance.

**Caulkers Row now runs on west of Market Street** to x = -104. Before, the cone yard had no road and Back Lane started in the grass.

**Ground between roads.** Level with the road up to z = -32. Behind the garage a 2.5 m stone retaining wall (z = -32, x -14 to 36), then grass rising to the gardens at 6 to 6.6 along Caulkers Row.
From z = -127 a wooded bank climbs to between 10.4 and 12.9 at z = -151, then to Railside, one flat shelf at 13. All free ground is a lattice of 806 heights in `plan.json`. Inside a plot the ground is the plot's floor; under a road it is the road. Where two levels meet with more than 0.6 m between them, a stone wall stands on the edge of the higher one.
Sea level is -3.0. The quay edge is at z = 47 behind Rico, z = 38 at the bait shop, z = 24 round the harbor basin (x -90 to -25) and z = 80 at the cannery. From x = 44 to 176 the seawall at z = 24 drops to a shingle beach that meets the water at z = 36.
The breakwater runs (-92, 80), (-70, 92), (-42, 98), 6 m wide, top at 1.5. The harbor light stands on its end, 9 m tall. The railway lies at z = -209.

## Plots
Building size is width (X) by depth (Z) by height, then its center. "Faces" as `rotation.y`: -Z is 0, -X is 90, +Z is 180, +X is -90. Floor is elevation.
**In**: you can walk in. **Counter**: a door or hatch with a real room 3 m deep behind it. **Front**: full detail on the street sides only. **Open**: a yard. **Far**: seen, never reached.

| Id | Place | X | Z | Floor | Buildings | Faces | Entrance x, z | Build | Stage | Use |
|---|---|---|---|---|---|---|---|---|---|---|
| A1 | The garage (player) | -14..36 | -32..11 | 0 | garage 15.6 x 10 x 5.6 at (0, -5); annex for bay 4 6.2 x 10 x 4.6 at (-10.9, -5) | +Z | 0, 0 | In | 1 | Home. Three shutters and ground for an annex, your sales row on the east side, a yard with your scrap behind |
| A2 | Valdane Motors | -24..24 | 23..47 | -0.15 | office 8 x 6 x 3.4 at (16, 35) | -Z | 16, 32 | Counter | 1 | Rico's lot. Low on purpose: you look over it to the sea |
| A3 | Vacant lot | -36..-15 | -28..11 | -0.1 | none | +Z | -25, 11 | Open | 1 | Weeds and a billboard. Keeps the view from the road to the town hall clock |
| A4 | Bait shop | 28..40 | 23.5..36 | -0.15 | shop 7 x 6 x 3.2 at (33, 30) | -Z | 33, 27 | Counter | 1 | The kid who helps with bodywork (`HELPER_RATE`). Bait, ice, one bench |
| B1 | Low Tide Car Wash | 46..84 | -22..11 | 0 | three wash bays 16 x 7 x 4.2 at (66, -7) | +Z | 66, 11 | In | 3 | Pressure washer before you own a good one. Test for leaks |
| B2 | Tern Gas | 90..138 | -22..11 | 0 | canopy 14 x 8 x 5.2 at (108, 0); kiosk 9 x 7 x 3.6 at (126, -13) | +Z | 126, -9.5 | Counter | 2 | Price board follows the news. Drivers meet here after five |
| B3 | Old Customs House | 144..164 | -16..11 | 0 | house 12 x 10 x 9.5 at (154, -5) | +Z | 154, 0 | Front | 3 | The landlord. Upper window lit when rent is due tomorrow |
| C1 | Halyard Auto Parts | -96..-68.6 | -14..11 | 0.4 | shop 15 x 14 x 5.5 at (-77, -2) | +X | -69.5, 2 | Counter | 3 | Aftermarket and factory parts, over a counter |
| C2 | Osei Bakery | -92..-68.6 | -32..-14.5 | 2 | shop and flat 10 x 13 x 7.5 at (-74, -23.5) | +X | -69, -23 | Counter | 3 | Marguerite Osei. Lights on at 04:00 |
| C3 | Achterberg Driving School | -92..-68.6 | -46..-32.5 | 3 | shop and flat 10 x 11 x 7.5 at (-74, -39) | +X | -69, -39 | Front | 3 | Desmond Achterberg. School car at the curb |
| C4 | The Careen Tidings | -92..-68.6 | -62..-46.5 | 3.95 | office and press 10 x 13 x 7.5 at (-74, -54) | +X | -69, -54 | Front | 4 | Prints the paper on your mat. News board outside |
| C5 | Cormorant Cinema | -96..-68.6 | -88..-62.5 | 5.3 | hall 18 x 22 x 10 at (-78, -75) | +X | -69, -75 | Front | 4 | Marquee changes with the news |
| D1 | Leading Light Diner | -55.4..-38 | -8..11 | 0 | diner 12 x 10 x 4.2 at (-47, 2) | +Z | -51, 7 | Counter | 3 | Cleo Marsh works from the corner table. Uncles in the window |
| D2 | Brightwork Paint and Varnish | -55.4..-38 | -30..-8.5 | 1.75 | shop 13 x 16 x 5.5 at (-48, -19) | -X | -54.5, -19 | Counter | 3 | Primer, paint, filler. Color cards in the window |
| D3 | Tran Photo Studio | -55.4..-38 | -44..-30.5 | 2.9 | shop and flat 11 x 11 x 7.5 at (-49, -37) | -X | -54.5, -37 | Front | 4 | Solveig Tran works below and lives above |
| D4 | Laundromat and flats | -55.4..-38 | -60..-44.5 | 3.85 | two floors 11 x 13 x 7.2 at (-49, -52) | -X | -54.5, -52 | Front | 4 | Student flats above |
| D5 | The Bilge Pump (bar) | -55.4..-38 | -88..-60.5 | 5.15 | bar 13 x 16 x 7 at (-48, -73) | -X | -54.5, -73 | Front | 4 | Muffled bass, a side door, posters |
| E1 | Town hall | -82..-44 | -130..-100.4 | 6.4 | hall 22 x 13 x 9 at (-62, -113); clock tower 4.2 x 4.2 x 17.5 at (-62, -108.5) | +Z | -62, -106.3 | Front | 3 | Small claims court in the side door. The clock shows game time |
| E2 | Cone yard | -114..-87 | -126..-100.4 | 6.3 | none | +Z | -100, -100.4 | Open | 4 | Learners between cones |
| F1 | Sallow Quay Car Auctions | -165..-100 | -45..11 | 0 | old fish hall 36 x 18 x 8 at (-132, -32) | +Z | -132, 11 | In | 2 | Sold fish until 1987, sells cars now. Open front, the block just outside it |
| F2 | Hook and Chain Salvage (junkyard) | -152..-96 | 39..78 | -0.1 | cabin 6 x 2.5 x 2.6 at (-104, 43) | -Z | -124, 39 | Open | 3 | Used parts, scrapping your car, a crane |
| F3 | Cannery, empty | -200..-156 | 39..78 | -0.1 | shell 36 x 24 x 11 at (-178, 60) | -Z | -178, 39 | Front | 4 | Film crew parks here. One lit door into a set |
| H0 | Overlook | -36..8 | -89.6..-62 | 6.3 | none | -Z | -14, -89.6 | Open | 2 | A bench above your own roof, facing the sea |
| H1 | Lock-ups 1 to 8 | -36..8 | -122..-100.4 | 6.6 | row 25.6 x 5.5 x 2.7 at (-14, -116) | +Z | -14, -113 | In | 2 | Where the young sellers keep their projects. Doors 1, 3, 5, 7 |
| N1 | No. 1, bungalow | 12..33 | -126..-100.4 | 6.6 | house 11 x 8 x 4.6 at (20, -114) | +Z | 20, -110 | Front | 2 | Commuter: Carla Benning |
| N2 | No. 3, bungalow | 34..55 | -126..-100.4 | 6.6 | house 11 x 8 x 4.6 at (42, -114) | +Z | 42, -110 | Front | 2 | Commuter: Hugh Sato |
| N3 | Nos. 5 and 7, duplex | 56..85 | -126..-100.4 | 6.5 | house 14 x 9 x 7.8 at (70.5, -114) | +Z | 70.5, -109.5 | Front | 2 | Leaving town: Dana Okafor (5), Milo Petrescu (7) |
| N4 | No. 9, bungalow | 86..107 | -126..-100.4 | 6.4 | house 11 x 8 x 4.6 at (94, -114) | +Z | 94, -110 | Front | 2 | Commuter: Amira Nassar |
| N5 | No. 11, bungalow | 108..129 | -126..-100.4 | 6.4 | house 11 x 8 x 4.6 at (116, -114) | +Z | 116, -110 | Front | 2 | Commuter: Pat Lindqvist. The band rehearses in the carport |
| S1 | No. 2, old house and shed garage | 12..36 | -89.6..-61 | 6.2 | house 8 x 9 x 8.2 at (20, -78); garage 3.4 x 6 x 3 at (30, -78) | -Z | 20, -82.5 | Front | 1 | Clearing a garage: Ines Kowalczyk |
| S2 | No. 4, old house and shed garage | 44..68 | -89.6..-61 | 6.2 | house 8 x 9 x 8.2 at (52, -78); garage 3.4 x 6 x 3 at (62, -78) | -Z | 52, -82.5 | Front | 2 | Clearing a garage: Tomas Bright |
| S3 | Nos. 6 and 8, duplex | 69..98 | -89.6..-61 | 6.1 | house 14 x 9 x 7.8 at (83.5, -78) | -Z | 83.5, -82.5 | Front | 2 | Leaving town: Priya Raman (6), Jules Haddad (8) |
| S4 | No. 10, old house and shed garage | 99..123 | -89.6..-61 | 6 | house 8 x 9 x 8.2 at (107, -78); garage 3.4 x 6 x 3 at (117, -78) | -Z | 107, -82.5 | Front | 2 | Clearing a garage: Ruth Adeyemi |
| S5 | No. 12, old house and shed garage | 124..148 | -89.6..-61 | 6 | house 8 x 9 x 8.2 at (132, -78); garage 3.4 x 6 x 3 at (142, -78) | -Z | 132, -82.5 | Front | 2 | Clearing a garage: Oskar Lind |
| I1 | Water tower | -146..-122 | -194..-150 | 12.9 | tower 9 x 9 x 26 at (-134, -170) | -Z | -134, -194 | Front | 2 | The landmark you steer by. Town name painted on it, half gone |
| I2 | Pruitt Bodywork | -118..-90 | -194..-152 | 12.9 | shop 20 x 16 x 6 at (-104, -178) | -Z | -104, -186 | Counter | 3 | Walt Pruitt. Panels hung outside like washing |
| I3 | Brandt Engines | -86..-58 | -194..-152 | 12.9 | shop 18 x 14 x 5.5 at (-72, -178) | -Z | -72, -185 | Counter | 3 | Nadia Brandt. An engine always running on a stand |
| I4 | Halina's cottage | -83..-65 | -150..-133 | 10.5 | cottage 8 x 7 x 5 at (-74, -141) | -X | -78, -141 | Front | 4 | Halina Brandt, right behind that engine. Hence the wish for quiet |
| I5 | Reyes Courier depot | -54..-20 | -194..-152 | 12.9 | depot 24 x 16 x 6 at (-37, -174) | -Z | -37, -182 | Front | 4 | Tamsin Reyes. Vans in and out all day |
| I6 | Railside Pitches 1 to 4 | -16..48 | -194..-172 | 12.9 | cabin 1 4 x 2.4 x 2.6 at (-8, -176); cabin 2 4 x 2.4 x 2.6 at (8, -176); cabin 3 4 x 2.4 x 2.6 at (24, -176); cabin 4 4 x 2.4 x 2.6 at (40, -176) | -Z | 16, -194 | Open | 2 | The four traders, one pitch each, own name on each cabin |
| I7 | Railside Storage, units 1 to 24 | 54..110 | -194..-150 | 12.9 | units 1 to 8 48 x 6 x 2.8 at (82, -184); units 9 to 16 48 x 6 x 2.8 at (82, -172); units 17 to 24 48 x 6 x 2.8 at (82, -160) | -Z | 82, -194 | In | 3 | Teo Varga (unit 6), Kit Moreno (unit 2), flippers |
| I8 | Ice works, empty | 116..160 | -194..-152 | 12.9 | block 32 x 26 x 12 at (138, -174) | -Z | 138, -187 | Far | 4 | Big dead wall. Blocks the view and the wind |
| J1 | Top Farm | 66..132 | -250..-218 | 13.6 | barn A 12 x 16 x 8 at (84, -238); barn B 12 x 16 x 8 at (116, -238); goat shed 8 x 5 x 2.8 at (126, -224) | +Z | 100, -218 | In | 2 | Four barn doors for four farmers. Wren Halloran's goats |
| K1 | New estates | 178..225 | -85..4 | 2 | house frame 1 9 x 8 x 7 at (190, -70); house frame 2 9 x 8 x 7 at (190, -44); house frame 3 9 x 8 x 7 at (190, -18); house frame 4 9 x 8 x 7 at (210, -70); house frame 5 9 x 8 x 7 at (210, -44); house frame 6 9 x 8 x 7 at (210, -18) | -X | 178, 4 | Far | 4 | House frames that get finished as weeks pass |
| K2 | Headland house | 180..216 | 34..74 | 9 | house 16 x 12 x 6.5 at (198, 54) | -X | 190, 54 | Far | 4 | August Delacroix. One glass room with a lamp and a car in it |

**The garage** is 15.6 m wide (x -7.8 to 7.8) and 10 m deep (z -10 to 0), with three shutters centered at x = -4.4, 0 and 4.4, bays 4.4 m apart and at least 4.0 m clear above them. A two-post lift is 3.5 to 3.7 m wide, so it fits any bay.
Keep the ridge at or below 5.8 m: above that it hides Rico's sign from the overlook. If the model has its origin in the middle of the building, place it at (0, 0, -5).
Bay 4 is the annex, x -14.0 to -7.8, "and a showroom window" as the rules say: a lower building with a glass front that appears when `g.bay` is 3. Until then the strip is bare concrete and your scrap.
Cars reach the yard behind on the east side, between the building and your sales row (4.7 m wide). The paper on day one calls it "the corner garage": the corner is Harbor Road and the Steps.

**Where a seller's car stands** (ids in `plan.json` under `spots`; 2.0 by 4.9, at least 0.9 m clear on both sides, 1% slope or less, a **pale dry pad** so puddles read, and light on it from the south):
| Other spots | x | z | Car faces |
|---|---|---|---|
| Valdane Motors, up to five | -19, -14, -9, -4, 1 | 27.5 | -Z |
| Auction row | -147, -137, -127, -117 | -8 | +Z |
| The block | -132 | -19.5 | -X |
| Your own cars for sale | 13.5, 18.5, 23.5, 28.5 | 4 | +Z |

If two live ads share a name, the second car stands in the second spot, right beside the first. Every seller has one address, one door, and these two spots; `plan.json` lists them by `sellerName`.

| Seller | Address | Door x, z | Car x, z | Second car x, z |
|---|---|---|---|---|
| Carla Benning | No. 1 | 20, -110 | 29.2, -105.2 | 25.6, -105.2 |
| Hugh Sato | No. 3 | 42, -110 | 51.2, -105.2 | 47.6, -105.2 |
| Dana Okafor | No. 5 | 67, -109.5 | 59.7, -105.2 | 63.3, -105.2 |
| Milo Petrescu | No. 7 | 74, -109.5 | 81.2, -105.2 | 77.6, -105.2 |
| Amira Nassar | No. 9 | 94, -110 | 103.2, -105.2 | 99.6, -105.2 |
| Pat Lindqvist | No. 11 | 116, -110 | 125.2, -105.2 | 121.6, -105.2 |
| Ines Kowalczyk | No. 2 | 20, -82.5 | 30, -85.3 | 26.3, -85.3 |
| Tomas Bright | No. 4 | 52, -82.5 | 62, -85.3 | 58.3, -85.3 |
| Priya Raman | No. 6 | 80, -82.5 | 72.7, -85.3 | 76.3, -85.3 |
| Jules Haddad | No. 8 | 87, -82.5 | 94.2, -85.3 | 90.6, -85.3 |
| Ruth Adeyemi | No. 10 | 107, -82.5 | 117, -85.3 | 113.3, -85.3 |
| Oskar Lind | No. 12 | 132, -82.5 | 142, -85.3 | 138.3, -85.3 |
| Dex Moreau | Lock-up 1 | -25.2, -113.25 | -25.2, -107 | -22, -107 |
| Kiki Tanaka | Lock-up 3 | -18.8, -113.25 | -18.8, -107 | -15.6, -107 |
| Bram Solberg | Lock-up 5 | -12.4, -113.25 | -12.4, -107 | -9.2, -107 |
| Nico Ferrante | Lock-up 7 | -6, -113.25 | -6, -107 | -2.8, -107 |
| Rhea Stanton | Pitch 1 | -8, -177.2 | -8, -186 | -4.4, -186 |
| Bev Costigan | Pitch 2 | 8, -177.2 | 8, -186 | 11.6, -186 |
| Len Marchetti | Pitch 3 | 24, -177.2 | 24, -186 | 27.6, -186 |
| Sol Abramian | Pitch 4 | 40, -177.2 | 40, -186 | 43.6, -186 |
| Walt Hennigan | Barn door 1 | 81, -230 | 81, -236 | 75.5, -236 |
| Greta Moss | Barn door 2 | 87, -230 | 87, -236 | 92.5, -236 |
| Eli Yoder | Barn door 3 | 113, -230 | 113, -236 | 107.5, -236 |
| Svea Dahl | Barn door 4 | 119, -230 | 119, -236 | 124.5, -236 |
| Rico Valdane | Valdane Motors | 16, 32 | -19, 27.5 | -14, 27.5 |

## The test loop
Clockwise from the garage: **at every junction you turn right**, 1,190 m, about 95 seconds at 45 km/h. Each test in `CHECKS` has its stretch. The numbers are estimates from simple motion, not from the game's car.

| From start | Where | Test | Why it works |
|---|---|---|---|
| 0 to 90 | Harbor Road west | Warm up | Town speed, people about |
| 90 to 206 | Slip Lane (left fork, optional) | `potholes` | Slab joints every 5 m: at 25 km/h (16 mph) they hit 1.4 times a second, close to a car's own bounce, so dead shocks keep going. Eight holes, 0.4 to 0.9 m wide, 40 to 90 mm deep, right and left wheel in turn, to place a clonk: x = -115, -122, -129.5, -137, -144, -151.5, -158, -166 |
| 206 to 499 | Ropewalk Bends, uphill | `gears` | Second to third and back at each corner |
| 499 to 767 | Railside, x = -150 to 118 | `floorIt` | A 45 hp car needs about 180 m to 80 km/h (50 mph), a big V8 about 90. The ice works and storage walls throw the engine's sound back at you |
| 767 to 807 | Railside, x = 118 to the stop line at 158 | `brakeHard` | From 80 km/h a good car stops in 31 m. Straight on is a gravel bed (x 174 to 200) for cars that do not |
| 819 to 1036 | Customs Hill, down | Brakes again, engine braking | Turn round at the bottom for the hill start: 9.5% shows a slipping clutch |
| 1046 to 1146 | Harbor Road, x = 160 to 60 | `handsOff` | New asphalt with **0.5% crossfall**. Every other road falls 2% to the right and makes a healthy car drift. Learning to test on the flat piece is a small secret worth finding |
| 1146 to 1206 | Harbor Road | Home | Turn right into your own yard |

By Harbor Road instead of Slip Lane, take 16 m off. Between the stop line and the hill, and at the bottom of the hill, the missing 10 to 12 m are the junctions. From an address on Caulkers Row join at Customs Hill.

## What you see from the garage door
Straight out, 22 m away: Rico's front row, flags no higher than 3.5 m, then open water.
| From | To | Distance | Result |
|---|---|---|---|
| Any of the three shutters | Harbor light (-42, 98), 23° right of straight ahead | 106 m | Clear. Keep Rico's plot west of x = -5 below 3.5 m |
| Doorway | Rico's office and its sign (16, 32), 27° left | 35 m | Clear, 0.6 m letters |
| Apron | Headland house, far left | 197 m | Clear. Nothing taller than a railing on the beach side, x 44 to 176 |
| Apron | Gas canopy; landlord's upper window | 102; 150 m | Clear, over the canopy |
| Apron | Diner sign, far right | 42 m | Clear |
| Apron | Water tower | 227 m | **Blocked by your own roof.** You see it from Rico's side of the road |
| Road at x = -28 | Town hall clock | 128 m | Clear, with little to spare. The vacant lot stays empty, the shops on the east side of Market Street stay at the heights in the table, and the center of the clock is 15.5 m above the town hall floor |
| Overlook | Harbor light, Rico's sign over your roof | 163; 101 m | Clear |
| Top of Market Street, top of the Steps, Customs Hill | The sea | | Clear, over the quay and between the roofs |
| Auction gate | Your own sign | 131 m | Blocked by the diner |

**Landmarks, near to far:** Rico's sign, the diner sign, the harbor light, the clock, the water tower, the headland house. Aim for two from every street; only the lines above were tested.

## What each route shows
- **To Rico (22 m).** Eight seconds. You are seen coming. That is the point.
- **Up the Steps (180 m to No. 2).** Washing, back gardens, the roof of your own garage from above, then a quiet street with sea at the end of every gap.
- **Up Market Street (320 m to Nadia Brandt by Back Lane).** Shops step up the hill, the clock grows, the bar's side door, then trees and an engine on a stand getting louder.
- **West to the auction (145 m).** The basin with two boats that still work and five that do not. The fish hall, too grand for what it does.
- **East by car.** Beach on the right, the only place with nothing to buy. Drivers and lovers park here.
- **Farthest door:** Top Farm, about 510 m on foot, a bit over three minutes, or under a minute by car.

## Plants, poles and wires
Wind comes off the sea from the southwest, so every tree leans northeast and is bare on the seaward side.
| What | Where | Why |
|---|---|---|
| Beach grass, sea kale | Seawall foot, z 24 to 30 | Marks the edge without hiding water |
| Buddleia, brambles | Cannery, rail fence, gutters of the ice works | Grows where nobody works |
| Weeds in joints | Along walls and fences, never in wheel paths | Feet and tires kill it |
| Clipped hedges, 1.1 m | Bungalow fronts | You still see the car |
| Wind-bent pines | Bank z -128 to -150, inside the Bends | Hide the shelf above; close the view so the straight opens |
| Four street trees | East side of Market Street, above z = -40 | Low, so the clock stays visible |
| Nothing | Your apron, Rico's front, car marks | Puddles, reflections, sight lines |

Wood poles stand on the garage side of Harbor Road every 40 m, but **none between x = -15 and 36**; that span is 54 m and the wires sag across your roof line. They run up the west side of Market Street, the north side of Caulkers Row and Railside.
Every second pole has a sodium lamp at 7.5 m. Steel lamp posts at x = -26 and 27 on the sea side light Rico's corners. Each building in use has a wire to it. Dead ones have a cut stub.

## Traffic and people
- **Cars** are the thirteen models of the game, so players learn shapes on the street. At most 6 moving, 3 in view, 14 parked. One bus, one courier van, one garbage truck.
- Routes: through traffic along Harbor Road between both map edges; the loop, clockwise; Harbor Road, Market Street, Caulkers Row, Customs Hill and back. Speed 40 km/h, 25 in the Bends. They stop for you and use the horn after two seconds.
- **People**, at most 14 by day: Steps to bus shelter to diner; Market Street up one side, down the other; bait shop to quay railing; smokers behind the body shop. Nobody walks Slip Lane or Railside. That makes them good for shouting engines.
- A buyer is seen before they speak: arrives by their own route (table below), stops at the car first, then looks for you.

## Time, day and night
**The sun shows hours used.** 08:00 plus `g.used`. Walking and driving are free; the clock moves when you knock (2 h), cross to Rico (1 h), enter the auction (3 h), see a buyer or hand over an order (1 h), or work. Then the light glides for about four seconds.
This keeps the rule that nothing punishes you for thinking, and lets the town be walked for its own sake.

| Time | What changes |
|---|---|
| Before 08:00 | Bakery and newspaper lit, paper on your mat |
| 08:00 | School car out, vans at the parts store, Rico washes cars |
| 12:00 | Diner full, body shop quiet |
| 17:00 | Drivers at the gas station, light down the length of Harbor Road, last buyers |
| 18:00 on | Lamps come on one by one from the west. Shops dark but diner, bar, gas. Your open shutter is the brightest thing on the street |
| Night | From the apron, count: harbor light (one flash every 6 s), Rico's bulbs, gas canopy, landlord's window, the glass room on the headland. The rest is dark |

One day in four is overcast, one in eight it rains. Days 1 to 3 are clear, day 4 or 5 has the first rain. Rain fills the potholes and finds the screen seals.

`world/weather/weather.gd` works it out from the career's seed and the day, so no save holds it: rain comes and goes by the hour, the ground is wet after 25 minutes and dry again three hours after the last drop, from the high spots down, puddles last. For pictures and tests set `main.weather.held` (`{"cloud": 1.0, "dark": 0.85, "rain": 0.85, "wet": 1.0}`). `tests/play/weather.gd` takes them.

- **The garage's light grid** ("gi" in garage.tscn) reaches four meters out onto the apron and turns black there once the sun is off. The ground and the walls get the missing light from `out_light`. A town mesh that touches the box but lies outside of it goes black as well: keep it in pieces around the box, as town_import.gd does with the grass.
- **Roofs:** rays measure what lies highest around the eye. Whatever has a collision shape keeps the rain off; an awning without one lets it through.

## How places change
| When | What you see |
|---|---|
| `g.bay` 0, 1, 2, 3 | Shutters 2 and 3 open one by one. Closed ones have the last tenant's name under your paint. Bay 4 is the annex with the showroom window |
| `RANKS` | Your sign: none, chalk, hand-painted board, cut letters, light box. Cars for sale on gravel, then on swept concrete with lamps |
| `g.ownsLot` | Landlord's window dark for good, the brass plate gone from your wall. The whole front painted in one color, first time in the game |
| `g.rep` over 65 | Uncles nod from the diner, a bakery bag on your step. Under 20: people cross the road |
| `g.rival` not arrived | The lot is empty: chain, puddles, a faded sign of the last dealer |
| `heat` 20, 50 | Rico's flags face you, then a banner naming your prices |
| `ends`, `shut` | Prices on every windshield, then an empty lot, a chain, and open sea for a week |
| Orders done | Bakery van, school car or courier van on the street is **the one you sold**, in its color, with the rust you left |
| Weeks | The estates grow a roof every seven days |

The news line always shows somewhere: gas board up nine cents; contractors at the estates; a "School Monday" banner at the Steps; the film on the marquee; "Old metal wanted" at the auction; an insurance poster at the bus stop; a salt truck on Harbor Road; a line outside the town hall for tax refunds; on a day without news, somebody on a bench with the crossword.

## Who is where
Family links are ours, taken from surnames that already match in the rules. Pronouns stay "they" unless the lead decides otherwise.
| Who | Place |
|---|---|
| **Leaving town:** Dana Okafor, Milo Petrescu, Priya Raman, Jules Haddad | Caulkers Row 5, 7, 6, 8. Rental truck, boxes on the step |
| **Clearing out a garage:** Ines Kowalczyk, Tomas Bright, Ruth Adeyemi, Oskar Lind | Nos. 2, 4, 10, 12. The first car in the first paper is always at one of these four |
| **Bought a newer one:** Carla Benning, Hugh Sato, Amira Nassar, Pat Lindqvist | Nos. 1, 3, 9, 11. The beige new one is in the carport |
| **Put money into it:** Dex Moreau, Kiki Tanaka, Bram Solberg, Nico Ferrante | Lock-ups 1, 3, 5, 7. Music from the open door. The even doors stay shut |
| **Traders:** Rhea Stanton, Bev Costigan, Len Marchetti, Sol Abramian | Railside Pitches 1 to 4 |
| **In the barn:** Walt Hennigan, Greta Moss, Eli Yoder, Svea Dahl | Top Farm, doors 1 to 4. A dog, chickens |
| **Rico Valdane** | Valdane Motors. At the auction: front row, facing you. As a buyer: walks over |
| **Students:** Theo Marsh, Lina Farouk, Sam Oduya, Bea Novak | Flats over the laundromat. Come by bus or down the Steps |
| **Families:** Noor Bakker, Greg Tillman, Yusra Demir, Anneke Vos | New estates. Arrive in one tired car, everybody gets out |
| **With an uncle:** Marta and Joe, Dev and Raj, Hana and Emil, Chris and Stan | The uncles have the window table at the diner. They watch your yard all day |
| **Drivers:** Remy Laurent, Tess Okonkwo, Hiro Matsuda, Zane Whitlock | Gas station after five. Heard on Railside before they arrive |
| **Working people:** Bo Lindgren, Marisol Vega, Finn Gallagher, Abdi Warsame | Parts store at eight, the estates by day |
| **Flippers:** Jo Tremblay, Vic Sandoval, Cass Merriweather | Storage units 11, 14, 19, and the back row at every auction |
| **Collectors:** Augustin Vale, Philippa Thorne, Kenji Arakawa | From out of town, in a dark Kanzler with a driver. Guests at the headland house |
| **Bidders:** Nadia Brandt | Brandt Engines |
| Walt Pruitt | Pruitt Bodywork |
| Cleo Marsh | Corner table at the diner: phone, price list, no view of any car. Related to Theo |
| Teo Varga | Storage unit 6: four cars, none finished |
| **Orders:** Marguerite Osei | Bakery |
| Desmond Achterberg | Driving school, and the cone yard |
| Wren Halloran | Goat shed, Top Farm |
| Imre Falk | Cannery, two film trucks |
| Tamsin Reyes | Courier depot |
| Odd Lindqvist | Carport of No. 11, Pat's place |
| Halina Brandt | The cottage behind Nadia's running engine |
| Kit Moreno | Storage unit 2. Tire marks on the farm track |
| Solveig Tran | Photo studio. The wedding is on the town hall steps |
| August Delacroix | Headland house |
| **Without a name in the rules:** the kid | Bait shop |
| the landlord | Old Customs House |
| the auctioneer; the court clerk; the junkyard owner; counter staff for parts, paint, gas | Their own counters |

## Build order
**Stage 1: what the door sees.** Apron, Harbor Road x -60 to 60, Rico's lot, seawall and sea, harbor light, bait shop, vacant lot, the Steps, No. 2. Everything else as gray masses at the right height, so sight lines are true from day one.
Good enough when a picture from the workbench through the open shutter looks finished.

**Stage 2: the loop and all three kinds of seller.** All roads and ground, guardrails, poles. The first paper can already hold a house, a trader or a barn (`place` is `street`, `lot` or `barn`), so the game counts as playable only when all three exist. The seller is picked at random from all 24, so all ten houses are in this stage.
House types: bungalow, duplex, old house, once each, then repeated with changes: different paint, porch, garden and curtains. Lock-ups, pitches, Top Farm, gas station, water tower, overlook. The auction yard must be in before day 9.

**Stage 3: the working town.** Parts, paint, junkyard, car wash, body and engine shops, storage, diner, bakery, town hall, landlord. Traffic and people.

**Stage 4: life.** The rest of Market Street, courier, cannery, estates, headland house, night life, news signs, all the changes over time.

If time runs out, stop after stage 3 and leave stage 4 plots as closed shutters with old names on them. That still suits the story. Do not build all plots halfway.

## Building it cheaply
- One wall and window kit (block, brick, render, siding; three window types; two gutters), one roof kit, one road kit, one fence kit. Ten houses are three models with different paint, porch, garden and curtains.
- Budget (in the contract): 900k triangles and 900 draw calls from the apron, 1.4M triangles from Railside, inside the frame budget.
- Big dead buildings are placed to hide things: ice works, storage and fish hall as occluders, the pine bank between shelf and houses. From the garage you see south only, which is the cheapest view in the town and the one players see most.
- All of it can stay loaded. No loading screens between places.

## Not checked, and open
- None of this has been driven or walked in Godot. Speeds and distances are arithmetic.
- The ground was tested as numbers, not as a finished surface. Trees, poles, wires and parked cars can still get in the way of a view. Test with the stage 1 masses.
- The view of the clock from the road passes 0.35 m over the photo studio and 0.58 m over the laundromat. If those shops get taller, raise the tower.
- The invented names had one quick web search and no trademark check.
- Back Lane climbs at 10%, steep for a path. It has a handrail and ribbed concrete.
- Godot 4.8 opens `plan.json` and the front directions come out right, but nothing has been built from it yet.

# Appendix: what other games teach us
From reviews, guides and forums. Lines with a star rest on search summaries because the page would not open. Steam review texts could not be read at all.

| Game | Players like | Players complain | For us |
|---|---|---|---|
| Car Mechanic Simulator 2021 | Clear parts, collecting, convenient interface (1) | "The game of clicks" goes stale after about a dozen cars; a seized bolt is only one more click (1). In expert mode the helping highlight is off, so finding a part becomes screw in, check, unscrew (2). Faster bolts are a skill you buy: 10 to 75% (3*) | A bolt is a decision or it is quick. First bolt of a ring by hand, the rest in one sweep round the ring. A seized one asks: oil and wait, heat, longer bar, or risk rounding it. Speed comes from tools you hold and from knowing this engine. A part you have checked keeps a chalk mark |
| Wrench | True threads and torque, learning real assembly (4*, 5) | Sparse goals: the makers themselves call it a sandbox for now (4*). Cannot teach diagnosis (5) | Real sizes and torque, but every job starts from a symptom. When something will not come off, the thing holding it moves or glints, for example the fuel hose |
| My Summer Car | Pride in a car you built, loose parts everywhere, freedom (6*) | Constant changing of wrenches is the worst part; hidden bolts (7). Tight bolts found loose after loading (8*) | The right socket goes on by itself if you own it. The wrong size only happens when you do not. Save every turn of every bolt and test it |
| Mon Bazou | My Summer Car, but trying to be fun (9*) | Days repeat (9*) | Each morning changes one visible thing in town |
| Jalopy | "Wonderfully tactile" tires and fuel (10) | Carrying three things at a time and walking back is fiddly (10). Bugs, thin content (11*) | A tray and a trolley that hold a whole job. Tools come to the car |
| Pacific Drive | Things done in the world, not in menus; bond with the car; guessing causes from symptoms (12) | Constant repairs are busywork for some (13*) | Paper, phone, notebook and price tags are objects. Small care takes seconds; only interesting repairs take minutes |
| Motor Town | Believable driving, many jobs (14*) | The makers say the 24 by 16 km map has empty spots (14*) | 450 m where each door has a name |
| BeamNG.drive | Cars that behave like connected machines (15*) | No story or purpose of its own (15*) | From below, everything is attached to something. Each drive answers one question |
| Forza Horizon 5 | Car surfaces praised even without ray tracing (16*) | Menus overbearing, too many tiles and pop-ups (17*) | Good reflections from probes and paint, not from costly tricks. Two levels of menu at most. No pop-ups while hands are busy |
| Gran Turismo 7 | The menu is a place; calm, slick presentation (18) | Being sent back to the menu, long talks, feels like a phone app (19*) | Title and hub are your garage. Quiet type, big numbers, one voice line, always skippable |

1 [Gamepressure review](https://www.gamepressure.com/editorials/reviews/car-mechanic-simulator-2021-review/zf46e). 2 [Steam discussion](https://steamcommunity.com/app/1190000/discussions/0/4331979507649051338). 3 [Gamepressure skills guide](https://www.gamepressure.com/car-mechanic-simulator-2021/skills/z4ebf7).
4 [Steam page](https://store.steampowered.com/app/936720/Wrench/). 5 [Jalopnik](https://www.jalopnik.com/2289377/wrench-video-game-teach-how-cars-are-put-together/). 6 [Destructoid](https://www.destructoid.com/reviews/review-my-summer-car/), [SCMP](https://www.scmp.com/culture/arts-entertainment/article/2048901/game-review-my-summer-car-both-infuriating-and-liberating).
7 [Gamepressure guide](https://www.gamepressure.com/my-summer-car/the-basics/z1c80f). 8 Steam discussions. 9 [Wasdland](https://www.wasdland.com/game/mon-bazou-1520370), [PC Gamer](https://www.pcgamer.com/heres-a-game-about-selling-maple-syrup-to-soup-up-your-trashy-car-for-street-racing).
10 [bit-tech](https://bit-tech.net/reviews/gaming/pc/jalopy-review/1/). 11 [TechRaptor](https://techraptor.net/gaming/reviews/jalopy-review-communist-clunker). 12 [Game Developer](https://gamedeveloper.com/business/how-pacific-drive-uses-a-diegetic-ui-to-help-players-fall-in-love-with-a-car-), written from a 2023 demo.
13 [Gaming Age](https://gaming-age.com/2024/03/pacific-drive-review-for-pc-ps5/amp/), Backloggd. 14 [Steam page](https://store.steampowered.com/app/1369670). 15 [Epic Games Store](https://store.epicgames.com/news/beamng-drive-and-the-strange-satisfaction-of-simulated-destruction), BeamNG patch notes, GameGeeker.
16 [Tom's Hardware](https://www.tomshardware.com/features/forza-horizon-5-pc-performance-benchmarks-tested), [Shacknews](https://shacknews.com/article/127668/forza-horizon-5-pc-mod-offers-in-game-ray-tracing) and others in one search. 17 [Kritiqal](https://kritiqal.com/articles/paradise-lost), MobileSyrup, Kotaku. 18 [TechRadar](https://www.techradar.com/reviews/gran-turismo-7). 19 Several reviews quoted in one search, Gamepur, Digital Trends and Upcomer among them.
