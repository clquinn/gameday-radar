# Stadium guide data. One dict per stadium. Keys:
# slug, name, match (regex for ESPN venue name), teams, address, city, lat, lon,
# tip (top tip), parking [..], rideshare [..], transit [..], seats (str), food [..], favs [(emoji,name,kind,desc)],
# nearby [(emoji,name,kind,desc)], sources [(label,url)]
S = []

S.append(dict(
 slug="state-farm", key="ari", name="State Farm Stadium", match=r"state farm stadium",
 teams="Home of the Arizona Cardinals", address="1 Cardinals Dr, Glendale, AZ 85305",
 tip="Parking here is easier and cheaper than most NFL stadiums, but the lots empty slowly. Rideshare drops you in the Black Lot, a short walk south of the stadium.",
 parking=[
  "<b>A parking pass is required</b> for official lots on game day. Buy ahead online; passes are digital.",
  "Single-game parking has run about <b>$20 to $30</b>, more for premium lots and big games.",
  "<b>Cashless:</b> only credit cards are taken in the lots.",
  "Lots open <b>4 hours before kickoff</b>. Tailgating is allowed in many lots.",
  "Tip: search \"Red Lot - State Farm Stadium\" in Waze to be guided to the right entrance.",
 ],
 rideshare=[
  "<b>Drop-off and pick-up:</b> the Black Lot, south of the stadium across Bethany Home Rd (Cardinals Way). Enter \"State Farm Stadium\" and drivers are sent there.",
 ],
 transit=["Valley Metro Route 70 bus serves the area, and some events run shuttles from the light rail. Check Valley Metro before you go."],
 seats="The stadium has a retractable roof and air conditioning, so early-season games are comfortable. The field rolls outside between games to grow in the sun.",
 food=[
  "Local spots joined the concessions for 2025: Someburros, The Chicago Dawg House, Tarbell's, Humble Bistro and Chef Peter's Bistro.",
  "Express mobile ordering lets you order from your seat and pick up at the stand.",
 ],
 favs=[("🌯","Someburros","Sonoran-style Mexican","A local Arizona chain known for burros and chimichangas."),
       ("🌭","The Chicago Dawg House","Hot dogs","Chicago-style dogs with all the toppings.")],
 nearby=[("🍺","Yard House","Bar and grill · about half a mile","In the Westgate Entertainment District, walking distance north of the stadium. A huge beer list."),
         ("🌮","Salt Tacos y Tequila","Mexican","One of the first spots you reach walking into Westgate from the stadium. Over 150 tequilas."),
         ("🍻","State 48 Funk House Brewery","Craft beer","The craft beer stop at Westgate.")],
 sources=[("State Farm Stadium parking","https://www.statefarmstadium.com/directions-parking"),("Cardinals parking & directions","https://www.azcardinals.com/gameday/parking-and-directions")],
))

S.append(dict(
 slug="mercedes-benz", key="atl", name="Mercedes-Benz Stadium", match=r"mercedes-benz stadium",
 teams="Home of the Atlanta Falcons", address="1 AMB Dr NW, Atlanta, GA 30313",
 tip="Take MARTA. The train stops right at the stadium for $2.50 each way, and fans rate it the best way in. Downtown parking fills fast.",
 parking=[
  "<b>Buy parking ahead</b> at parking.mercedesbenzstadium.com. Spots near the stadium sell out on game day.",
  "Tailgating is allowed in designated lots.",
 ],
 rideshare=[
  "<b>Rideshare zone:</b> GWCC Bus Lane C, on Northside Drive in front of Georgia World Congress Center Building C. About a 10-minute walk.",
  "If the wait is long after the game, MARTA is right there.",
 ],
 transit=["<b>MARTA:</b> Blue or Green line to the SEC District station (formerly GWCC/CNN Center), right next to the stadium. $2.50 each way."],
 seats="The roof is usually closed. The round \"Halo\" video board hangs over the field, so replays are easy to see from any seat.",
 food=[
  "<b>\"Fan Friendly\" prices</b> are some of the lowest in the NFL: hot dogs, popcorn and refillable sodas cost just a few dollars, and a $20 Fan Friendly Box has seven items.",
  "Local favorites inside include Fox Bros. Bar-B-Q and Big Dave's Cheesesteaks.",
 ],
 favs=[("🍖","Fox Bros. Bar-B-Q","Barbecue","One of Atlanta's best-loved barbecue spots, with stands inside."),
       ("🥪","Big Dave's Cheesesteaks","Cheesesteaks","A local favorite that made The Infatuation's best cheesesteaks list."),
       ("🌭","Fan Friendly menu","Hot dogs, popcorn, soda","Classic stadium food at prices that don't hurt.")],
 nearby=[],
 sources=[("Mercedes-Benz Stadium parking & transportation","https://mercedesbenzstadium.com/parking-and-transportation"),("AJC: 2026 Falcons food preview","https://www.ajc.com/food-and-dining/2026/09/atlanta-falcons-food-preview-september-2026/")],
))

S.append(dict(
 slug="mt-bank", key="bal", name="M&T Bank Stadium", match=r"m&t bank stadium|m&amp;t bank stadium",
 teams="Home of the Baltimore Ravens", address="1101 Russell St, Baltimore, MD 21230",
 tip="Take the Light Rail to the Camden Yards or Hamburg Street stop, right by the stadium. Trains keep running for about an hour after the game.",
 parking=[
  "Stadium lots open <b>4½ hours before kickoff</b>. Lots are mostly for permit holders.",
  "<b>No permit?</b> Reserve a downtown garage ahead of time with ParkMobile. Many are a short walk away.",
  "Accessible parking is first come, first served in Lots B, C and R.",
 ],
 rideshare=[
  "There's no official rideshare lot. The Ravens suggest getting dropped off and picked up a few blocks away, for example on Warner St to the south, Hanover St to the east or Pratt St to the north. Walking a couple of blocks toward Light St beats the traffic.",
 ],
 transit=["<b>Light Rail</b> stops at Camden Yards and Hamburg Street, next to the stadium. On game days MTA adds express shuttle buses from Glen Burnie/Cromwell and Timonium Fairgrounds, and trains run for an hour after the game.",
          "MARC trains reach Camden Station and Penn Station."],
 seats="An open-air bowl. Upper-deck seats on the home side get afternoon shade first.",
 food=["Pregame, the Bud Light Talon stage and the Miller Lite Gatehouse roof deck are the gathering spots outside the gates.",
       "Baltimore favorites like crab cakes are on the menu."],
 favs=[],
 nearby=[],
 sources=[("Ravens directions & parking","https://baltimoreravens.com/stadium/directions-parking"),("Ravens rideshare info","https://www.baltimoreravens.com/stadium/rideshare/"),("Ravens game day","https://www.baltimoreravens.com/gameday")],
))

S.append(dict(
 slug="highmark", key="buf", name="Highmark Stadium", match=r"highmark stadium",
 teams="Home of the Buffalo Bills · opened 2026", address="10 Bills Plaza, Orchard Park, NY 14127",
 tip="The new stadium opened in 2026, and parking must be bought ahead. There's no paying at the gate, and Bills lots often sell out. Plan your ride before game day.",
 parking=[
  "<b>All lots need a pass bought in advance.</b> No cash or card sales on game day, except accessible parking.",
  "Prices went up more than 50% at the new stadium. Official lots run about <b>$35 to $90+</b>; one 2026 study put the average at $132, the NFL's highest.",
  "Private lots along the nearby roads still sell game-day spots, and tailgating is a big part of a Bills Sunday.",
  "Abbott Road closes to cars 6 hours before kickoff near the stadium.",
 ],
 rideshare=[
  "<b>Rideshare Lot:</b> the west end of Erie Community College's South Campus, on Southwestern Blvd. Walk through the ECC campus after the game.",
  "The Bills warn of <b>very long waits</b> for rides after the game. Have a backup plan.",
 ],
 transit=["<b>NFTA Game Day Express:</b> buses from downtown Buffalo, Niagara Falls, University Station and several malls to the stadium's new Transportation Hub. About $5 each way. Return buses leave about 30 minutes after the game."],
 seats="Open air, but a canopy covers most of the seats. It's still Buffalo in December: dress for the weather.",
 food=["It's a brand-new stadium, with new food and drink spots on every level. Check the Bills app on game day for what's where."],
 favs=[],
 nearby=[],
 sources=[("Bills game day","https://www.buffalobills.com/stadium/game-day"),("Bills parking","https://www.buffalobills.com/stadium/parking")],
))

S.append(dict(
 slug="bank-of-america", key="car", name="Bank of America Stadium", match=r"bank of america stadium",
 teams="Home of the Carolina Panthers", address="800 S Mint St, Charlotte, NC 28202",
 tip="The stadium is right in Uptown Charlotte, with over 30,000 parking spaces within a 10 to 15 minute walk. Reserve a spot ahead, or take the LYNX light rail.",
 parking=[
  "There are no team-run lots for the public: private operators sell spots in garages and lots around Uptown. <b>Reserve ahead</b> with SpotHero or ParkMobile.",
  "Use Waze or Google Maps on game day. They have the city's road closures.",
 ],
 rideshare=[
  "<b>Pick-up and drop-off:</b> the corner of Third and Church Streets, next to Romare Bearden Park, about a 5-minute walk.",
 ],
 transit=["<b>LYNX Blue Line</b> light rail: the Carson, Stonewall and Convention Center stops are a few blocks away. Park-and-ride lots line South Blvd.",
          "<b>CATS Game Day Express</b> buses run from suburban park-and-rides, starting 2½ hours before kickoff."],
 seats="Open air. The east side gets shade first on sunny afternoons.",
 food=["Uptown and South End have plenty of bars and restaurants within walking distance for before and after the game."],
 favs=[],
 nearby=[],
 sources=[("Panthers traffic & parking","https://www.panthers.com/traffic-parking"),("Panthers directions","https://www.panthers.com/stadium/directions"),("CATS Game Day Express","https://www.panthers.com/gameday/express")],
))

S.append(dict(
 slug="soldier-field", key="chi", name="Soldier Field", match=r"soldier field",
 teams="Home of the Chicago Bears", address="1410 S Museum Campus Dr, Chicago, IL 60605",
 tip="Parking by the stadium is extremely limited and can't be bought on game day. Take the CTA, Metra, or park downtown at Millennium Park and ride the free shuttle.",
 parking=[
  "<b>No single-game or cash parking</b> on the Museum Campus lots for Bears games. The lots next to the stadium are mostly for season-ticket holders.",
  "<b>Best bet:</b> park in the Millennium Park garages and take the free shuttle to the stadium. Shuttles run until 2 hours after the game.",
  "A limited number of single-game passes are sold ahead at SoldierFieldParking.com.",
  "Lots open about 4 hours before kickoff. Tailgating ends 2 hours after the game. Bears games are cashless.",
 ],
 rideshare=[
  "<b>Drop-off:</b> the 18th St turnaround west of Lake Shore Dr, or Balbo Dr between Columbus Dr and Lake Shore Dr.",
  "<b>Pick-up after the game:</b> Balbo Dr at Columbus Dr, north of the stadium. Rideshare cars can't get onto the Museum Campus during the game.",
 ],
 transit=["<b>CTA:</b> the 'L' to Roosevelt, then about a ¾-mile walk east. On game days the #128 Soldier Field Express bus runs from Union Station and Ogilvie for $5 round trip.",
          "<b>Metra</b> trains reach the Museum Campus/11th St station, a short walk away."],
 seats="An open-air bowl right on Lake Michigan. It gets windy and cold late in the season: dress warmer than you think.",
 food=["The stadium is cash-free, including every concession stand."],
 favs=[],
 nearby=[],
 sources=[("Bears parking & transit guide","https://www.chicagobears.com/game-day/parking-transit-guide"),("Bears gameday guide","https://www.chicagobears.com/gameday/")],
))

S.append(dict(
 slug="paycor", key="cin", name="Paycor Stadium", match=r"paycor stadium",
 teams="Home of the Cincinnati Bengals", address="1 Paul Brown Stadium, Cincinnati, OH 45202",
 tip="Buy parking ahead. Many lots near the stadium only take Bengals parking passes on game day, and the cheaper Hilltop lots are a mile west.",
 parking=[
  "Official lots run about <b>$25 to $50</b>: the closest surface lots around $30–$35, the garages $40–$50+, and the Hilltop lots about a mile west from about $25.",
  "<b>Buy ahead</b> on Ticketmaster. Prices go up on game day, and many lots next to the stadium need a Bengals pass.",
  "Main lots open 6 hours before kickoff. Tailgating at Longworth Hall is a favorite.",
 ],
 rideshare=[
  "<b>Drop-off and pick-up:</b> 2nd Street between Vine and Walnut, just east of the stadium.",
 ],
 transit=["<b>Connector streetcar</b> runs through downtown and Over-the-Rhine.",
          "<b>Southbank Shuttle</b> buses come from Newport and Covington, Kentucky, and stop at 2nd/3rd St and Race St."],
 seats="Open air on the Ohio River. The west side faces the afternoon sun.",
 food=["Skyline Chili coneys, a Cincinnati classic, are a stadium staple."],
 favs=[],
 nearby=[],
 sources=[("Bengals parking, directions & rideshare","https://www.bengals.com/stadium/parking-and-directions")],
))

S.append(dict(
 slug="huntington-bank-field", key="cle", name="Huntington Bank Field", match=r"huntington bank field|cleveland browns stadium",
 teams="Home of the Cleveland Browns", address="100 Alfred Lerner Way, Cleveland, OH 44114",
 tip="Take the RTA. Park free at any rail station, ride to Tower City, then the Waterfront Line to the W. 3rd St stop, right across from the stadium.",
 parking=[
  "Highway exits around the stadium close on game day, and only Browns pass holders can drive up close.",
  "Downtown garages and lots run about <b>$50 or more</b> on game days. Reserve ahead with SpotHero.",
  "The Muni Lot is Cleveland's famous tailgate scene, a short walk east.",
 ],
 rideshare=[
  "<b>Drop-off and pick-up:</b> Lakeside Ave between W. 3rd and E. 9th St works best, a short walk to the stadium.",
 ],
 transit=["<b>RTA:</b> any rail line to Tower City, then the Waterfront Line to W. 3rd St. Extra trains run on game days, until about an hour after the game. Parking at RTA stations is free."],
 seats="An open-air stadium on Lake Erie. Wind off the lake makes late-season games cold.",
 food=["Local favorites inside include Barrio tacos, Mabel's BBQ, pierogies and Great Lakes Brewing beer."],
 favs=[("🌮","Barrio","Tacos","Build-your-own tacos from a Cleveland favorite."),("🍖","Mabel's BBQ","Barbecue","Cleveland-style barbecue from Michael Symon's restaurant."),("🥟","Pierogies","Local classic","A Cleveland staple.")],
 nearby=[],
 sources=[("Huntington Bank Field directions & parking","https://huntingtonbankfield.com/?p=9468"),("RTA to Huntington Bank Field","https://www.riderta.com/sports")],
))

S.append(dict(
 slug="att", key="dal", name="AT&T Stadium", match=r"^at&t stadium(?= \||$)|^at&amp;t stadium(?= \||$)",
 teams="Home of the Dallas Cowboys", address="1 AT&T Way, Arlington, TX 76011",
 tip="Buy parking before game day. There's no same-day parking for big games, and lots near the stadium cost a lot more than the farther ones.",
 parking=[
  "Over 12,000 spaces in 15 numbered lots. Official lots run about <b>$25 to $40</b> for the farthest (Lot 15) up to <b>$45 to $60+</b> closer in. Big and playoff games have gone for $150 or more.",
  "<b>Buy online in advance</b> through the Cowboys. Private lots along Randol Mill Rd sell cheaper spots, often cash, a 12 to 18 minute walk away.",
  "Lots open about <b>5 hours before kickoff</b>. Tailgating is a big part of the day.",
 ],
 rideshare=[
  "<b>Drop-off and pick-up:</b> Lot 15, just west of the stadium on Randol Mill Rd (off Web St). Follow Randol Mill Rd west from the stadium after the game.",
  "Expect long waits and surge prices after the game. Waiting 30 minutes helps.",
 ],
 transit=["There's no train to the stadium. Arlington is between Dallas and Fort Worth, about 20 minutes' drive from either."],
 seats="The roof is retractable and the stadium is air-conditioned. The giant center-hung video board is one of the biggest anywhere, so every seat gets a great view of replays.",
 food=["Pregame, the Miller LiteHouse outside the stadium is the gathering spot."],
 favs=[],
 nearby=[],
 sources=[("AT&T Stadium parking","https://www.attstadium.com/parking"),("Arlington police: Cowboys game tips","https://www.arlingtontx.gov/News-Articles/2025/August/Arlington-Police-Share-Cowboys-Home-Game-Tips-for-Fans-at-ATT-Stadium")],
))

S.append(dict(
 slug="empower-field", key="den", name="Empower Field at Mile High", match=r"empower field|mile high",
 teams="Home of the Denver Broncos", address="1701 Bryant St, Denver, CO 80204",
 tip="Take RTD light rail. The E and W lines stop right at the stadium, and you skip the parking crush.",
 parking=[
  "Buy official stadium parking ahead online. Off-site lots near the stadium are not run by the stadium.",
  "Parking illegally on game day gets cars towed.",
 ],
 rideshare=[
  "<b>Drop-off:</b> the northeast corner of the stadium near Gate 5, on Mile High Stadium Circle.",
  "<b>Pick-up after the game:</b> the Ball Arena Rideshare Lot at 5th and Walnut St, about a 15-minute walk east.",
 ],
 transit=["<b>Light rail:</b> E and W lines to the Empower Field at Mile High station or Decatur-Federal station. From other lines, transfer at Union Station. In RTD's app, just type \"Broncos\" as your destination.",
          "Buses 30 and 31 run along Federal Blvd."],
 seats="Open air at 5,280 feet. The sun is strong at altitude: bring sunscreen even in fall, and layers for night games.",
 food=[],
 favs=[],
 nearby=[],
 sources=[("Empower Field: Broncos parking & rideshare","https://www.empowerfieldatmilehigh.com/plan-your-visit/directions-parking/broncos/"),("RTD service to Broncos games","https://www.rtd-denver.com/community/news/2026/rtd-provides-service-and-connections-to-broncos-game-on-friday")],
))

S.append(dict(
 slug="ford-field", key="det", name="Ford Field", match=r"ford field",
 teams="Home of the Detroit Lions", address="2000 Brush St, Detroit, MI 48226",
 tip="Park at Eastern Market for the classic Lions tailgate, then walk or ride in. Or take the QLine streetcar up Woodward Ave.",
 parking=[
  "Ford Field has no lots of its own for fans: you park in downtown garages and lots. Garages near the stadium run about <b>$40 to $60</b>. Reserve ahead with ParkWhiz.",
  "<b>Eastern Market</b>, about a mile north, is cheaper and is the famous tailgate spot.",
  "Watch out for parking scammers in vacant lots. Only pay at real, marked lots.",
 ],
 rideshare=[
  "Streets close around the stadium on game day, so drop-off and pick-up spots are limited. Check the Lions app for this game's spots, or walk a few blocks west toward Woodward Ave to meet your driver.",
 ],
 transit=["<b>QLine</b> streetcar runs up Woodward Ave. Get off at Grand Circus Park or Montcalm St, a few minutes' walk away. On game days there's a $5 park-and-ride at Wayne State Lot 12 by the Amsterdam stop.",
          "The <b>Detroit People Mover</b> loops downtown with a stop near the stadium."],
 seats="Indoors, under a fixed roof. The south side is built into an old Hudson's warehouse, and the place gets extremely loud.",
 food=["Use the Lions app's wayfinding to find food and drink stands."],
 favs=[],
 nearby=[],
 sources=[("Lions parking FAQ","https://detroitlions.com/about-us/faqs-parking"),("City of Detroit: Lions parking and tailgating","https://detroitmi.gov/node/83936")],
))

S.append(dict(
 slug="lambeau-field", key="gb", name="Lambeau Field", match=r"lambeau",
 teams="Home of the Green Bay Packers", address="1265 Lombardi Ave, Green Bay, WI 54304",
 tip="Park on a neighbor's lawn. Homes around Lambeau sell yard parking on game day, often cheaper than the lots and a short walk away. It's a Green Bay tradition.",
 parking=[
  "Most stadium lots are sold to <b>season parking pass</b> holders. A few single-game passes are sold for the Oneida St lot.",
  "Official and nearby lots run about <b>$20 to $100+</b>. Front-yard parking in the neighborhoods is the local favorite.",
  "Tailgating is huge here. Arrive early.",
 ],
 rideshare=[
  "<b>Pick-up:</b> the corner of Mike McCarthy Way and Holmgren Way, southeast of the stadium. Open from 2 hours before the game until 2 hours after. Exit through an east or south gate.",
  "The stadium drop-off zone is <b>not</b> a pick-up spot after the game.",
 ],
 transit=["<b>Green Bay Metro</b> runs free game-day bus routes (Lambeau Leap, QB Sneak, Quick Slant and Cheesehead). Buses start 5 hours before kickoff and run until 3 hours after the game."],
 seats="Open air, with metal bench seats in most of the bowl. December games are famously cold: bring a seat cushion, layers and hand warmers.",
 food=["Brats are the classic Lambeau food.",
       "The Lambeau Field Atrium, next to the stadium, has the Packers Hall of Fame, the Pro Shop and 1919 Kitchen & Tap."],
 favs=[("🌭","Bratwurst","Wisconsin classic","The game-day food at Lambeau."),("🍻","1919 Kitchen & Tap","Restaurant in the Atrium","Open year-round, right at the stadium.")],
 nearby=[],
 sources=[("Packers parking","https://www.packers.com/parking"),("Packers rideshare map (PDF)","https://static.clubs.nfl.com/image/upload/packers/x1xcujo3pe1optqqh40j")],
))

S.append(dict(
 slug="nrg", key="hou", name="NRG Stadium", match=r"nrg stadium",
 teams="Home of the Houston Texans", address="NRG Pkwy, Houston, TX 77054",
 tip="Ride METRORail's Red Line. It stops right at NRG Park, and there's no cash parking at the stadium.",
 parking=[
  "<b>No cash parking</b>: you need a parking pass bought ahead. Passes have run about <b>$60</b>.",
  "Lots open 4 hours before the game. Your entrance depends on your lot color: Main St for green, yellow and purple; Kirby Dr for blue, gold, platinum and red; Fannin St for maroon and orange.",
  "Tailgating is allowed, and continues for an hour after the game. Lots usually clear within about an hour.",
 ],
 rideshare=[
  "<b>Drop-off and pick-up:</b> Yellow Lot 35. Drivers enter at Gate 16B off Main St and head toward the large white tent.",
 ],
 transit=["<b>METRORail Red Line</b> runs from downtown to the NRG Park and Stadium Park/Astrodome stations, right by the stadium. Fare is $1.25."],
 seats="The roof is retractable and the stadium is air-conditioned, so early-season Houston heat isn't a problem.",
 food=[],
 favs=[],
 nearby=[],
 sources=[("Texans parking & tailgating","https://www.houstontexans.com/stadium/parking-tailgating/"),("Texans rideshare","https://www.houstontexans.com/stadium/parking-tailgating/rideshare")],
))

S.append(dict(
 slug="lucas-oil", key="ind", name="Lucas Oil Stadium", match=r"lucas oil stadium",
 teams="Home of the Indianapolis Colts", address="500 S Capitol Ave, Indianapolis, IN 46225",
 tip="If you stay downtown, just walk. The stadium is right there, and downtown garages are plentiful.",
 parking=[
  "The Colts don't run their own lots. Downtown lots and garages run about <b>$15 to $50</b>; the closest lots (South Lot, West Lot) run $40 to $60 and sell out.",
  "Reserve ahead on ParkWhiz, the Colts' parking partner.",
  "Victory Field's lots are a short walk and good for tailgating when the Indians aren't playing.",
 ],
 rideshare=[
  "<b>Drop-off and pick-up:</b> northbound Illinois St, one block east of the stadium. After the game, walk a few blocks away from the crowd before you request a ride.",
 ],
 transit=["IndyGo buses stop near the stadium, and some games get special park-and-ride shuttles. Check indygo.net."],
 seats="The roof and the big window wall both open in good weather. Indoors, it's comfortable all season.",
 food=[],
 favs=[],
 nearby=[],
 sources=[("Colts parking & transportation","https://www.colts.com/game-day/parking-transportation"),("Lucas Oil Stadium A-Z guide","https://www.lucasoilstadium.com/attending-an-event/a-z-guide/")],
))

S.append(dict(
 slug="everbank", key="jax", name="EverBank Stadium", match=r"everbank stadium|tiaa bank field",
 teams="Home of the Jacksonville Jaguars · under renovation", address="1 EverBank Stadium Dr, Jacksonville, FL 32202",
 tip="The stadium is mid-renovation in 2026, with about 43,000 seats and less parking. Stadium lots are sold out for the season, so plan on a shuttle lot or rideshare.",
 parking=[
  "<b>Stadium lots are season-pass only</b> and sold out for 2026. You need a mobile parking pass to get in.",
  "Passes have been available for the <b>Old Cypress lot</b> east of the stadium (1746 E Adams St).",
  "<b>Free Game Day Shuttle</b> from Lot S, Lot X, Lot Z, Met Park and Old Cypress, from 3 hours before kickoff until 1 hour after the game.",
  "Lots open 4 hours before kickoff and close 2 hours after the game.",
 ],
 rideshare=[
  "<b>Pick-up after the game:</b> Beaver Street near Lot Z, on the west side. Exit through Gate 1 or the Gallagher West Club gate and follow the pink rideshare signs.",
 ],
 transit=["Use the free Game Day Shuttle from the lots above. The last return bus leaves one hour after the game."],
 seats="Open air. Renovation work means some areas are closed in 2026. The two giant end-zone video boards are still up.",
 food=[],
 favs=[],
 nearby=[],
 sources=[("Jaguars parking","https://www.jaguars.com/stadium/parking"),("News4JAX: 2026 opener info","https://www.news4jax.com/sports/2026/09/11/headed-to-the-jaguars-season-opener-against-the-browns-on-sunday-read-this-important-info-first/")],
))

S.append(dict(
 slug="arrowhead", key="kc", name="GEHA Field at Arrowhead Stadium", match=r"arrowhead",
 teams="Home of the Kansas City Chiefs", address="1 Arrowhead Dr, Kansas City, MO 64129",
 tip="Get there early and tailgate. Arrowhead is famous for it, there's no train, and traffic into the lots backs up close to kickoff.",
 parking=[
  "<b>Buy a parking pass ahead.</b> General lots run about <b>$40 to $60</b> in advance and more on game day. Closer lots cost $70 to $100+.",
  "The lots are cashless, and there's <b>no re-entry</b>: once you leave, your pass is used.",
  "Lots open about 4½ hours before kickoff. When the Royals aren't playing, Kauffman Stadium's lots across the complex are used for overflow.",
 ],
 rideshare=[
  "Rideshare has a designated drop-off and pick-up area on the stadium grounds. Follow the signs.",
  "After the game, pick-ups are slow. Walking 10 to 15 minutes away from the stadium before you request a ride helps.",
 ],
 transit=["There's no rail to the stadium. Some local bars and hotels run game-day shuttles."],
 seats="Open air and famously loud. It gets cold in December.",
 food=["Kansas City barbecue is the local specialty."],
 favs=[],
 nearby=[],
 sources=[("Chiefs parking FAQ","https://chiefs.com/stadium/parking/faqs")],
))

S.append(dict(
 slug="allegiant", key="lv", name="Allegiant Stadium", match=r"allegiant stadium",
 teams="Home of the Las Vegas Raiders", address="3333 Al Davis Way, Las Vegas, NV 89118",
 tip="Stay on the Strip and walk. Cross Las Vegas Blvd on the Hacienda Bridge, which closes to cars on game day.",
 parking=[
  "<b>Buy parking ahead</b> on SpotHero. Game-day passes aren't sold at the lots.",
  "Lots open about 4 hours before kickoff. They're cashless, with <b>no re-entry</b>.",
  "MGM's Strip casinos next door also sell game-day parking.",
 ],
 rideshare=[
  "<b>Drop-off and pick-up:</b> Lot N, just north of the stadium on Dean Martin Dr (between Tropicana Ave and Hacienda Ave).",
 ],
 transit=["<b>The Deuce</b> bus runs up and down the Strip: a 24-hour pass is $8 on the RTC app. RTC also runs Game Day Express buses.",
          "From Mandalay Bay, follow the signs through the hotel to the stadium."],
 seats="Indoors, with a fixed roof and air conditioning. The giant Al Davis memorial torch is at the open north end.",
 food=["The stadium is cashless, including concessions."],
 favs=[],
 nearby=[],
 sources=[("Allegiant Stadium directions & parking","https://www.allegiantstadium.com/directions-parking"),("Allegiant Stadium parking & transportation","https://www.allegiantstadium.com/parking-transportation")],
))

S.append(dict(
 slug="hard-rock", key="mia", name="Hard Rock Stadium", match=r"hard rock stadium",
 teams="Home of the Miami Dolphins", address="347 Don Shula Dr, Miami Gardens, FL 33056",
 tip="Use the free GEICO HRS Express shuttle from Lot 70 or Lot 95. The shuttles use express lanes and drop you at the stadium's northwest gate.",
 parking=[
  "<b>Parking must be bought ahead.</b> There's no parking for sale at the stadium on Dolphins game days. Prepaid passes have been about $40 for regular-season games.",
  "The only passes sold on game day are for the shuttle lots, <b>Lot 70 and Lot 95</b>, while they last.",
  "Lots open about 4 hours before kickoff and close 1½ hours after the game.",
 ],
 rideshare=[
  "<b>Drop-off and pick-up:</b> Lot 22 on NW 27th Ave, south of the Walmart. Expect surge prices and long waits after the game.",
 ],
 transit=["<b>GEICO HRS Express:</b> free air-conditioned shuttles from Lot 70 and Lot 95 to the stadium's northwest corner.",
          "Miami-Dade bus 297 runs from the Brownsville and Dr. Martin Luther King Jr. Metrorail stations."],
 seats="Open air, but a big canopy shades most seats from the Miami sun and rain.",
 food=[],
 favs=[],
 nearby=[],
 sources=[("Dolphins prepaid parking","https://www.miamidolphins.com/tickets/parking/prepaid"),("Dolphins 2025 transportation options","https://www.miamidolphins.com/news/miami-dolphins-announce-hard-rock-stadium-transportation-options-for-2025-season"),("Dolphins member FAQ","https://miamidolphins.com/memberhq/faq")],
))

S.append(dict(
 slug="us-bank", key="min", name="U.S. Bank Stadium", match=r"u\.?s\.? bank stadium",
 teams="Home of the Minnesota Vikings", address="401 Chicago Ave, Minneapolis, MN 55415",
 tip="Take the light rail. The Blue and Green lines stop right outside, at U.S. Bank Stadium Station.",
 parking=[
  "The stadium doesn't run public parking, but there are about <b>20,000 spaces within a 20-minute walk</b>, between the stadium and Hennepin Ave.",
  "Buy single-game parking ahead on ParkWhiz, the Vikings' parking partner.",
  "Some ramps connect to the stadium by <b>skyway</b>, so you can stay warm in winter.",
 ],
 rideshare=[
  "<b>Pick-up and drop-off:</b> 9th Ave S between 6th and 7th St S, and on 3rd St between Park Ave and Portland Ave.",
 ],
 transit=["<b>METRO light rail:</b> Blue and Green lines to U.S. Bank Stadium Station, from Minneapolis, St. Paul and Bloomington (including the airport and Mall of America).",
          "Metro Transit buses run for every game, and Northstar trains come in from the northwest suburbs."],
 seats="Indoors, under a clear roof that lets in daylight. It's comfortable in any weather, and very loud.",
 food=[],
 favs=[],
 nearby=[],
 sources=[("Vikings pick-up & drop-off","https://vikings.com/stadium/pick-up-and-drop-off"),("U.S. Bank Stadium directions & parking","https://www.usbankstadium.com/guest-services/transportation/directions")],
))

S.append(dict(
 slug="gillette", key="ne", name="Gillette Stadium", match=r"gillette stadium",
 teams="Home of the New England Patriots", address="1 Patriot Pl, Foxborough, MA 02035",
 tip="General parking is free for Patriots games, across Route 1. Or take the special game-day commuter rail train from Boston or Providence, $20 round trip.",
 parking=[
  "<b>General parking is free</b>, across Route 1 from the stadium. No pass needed.",
  "<b>\"Be Paid to Park\":</b> reserve a spot in the 75-minute delayed-exit lot and get a $50 Visa gift card.",
  "Stadium-side lots need a prepaid pass, sold to season ticket members.",
  "Lots open 4 hours before kickoff. You can only drive in on <b>Route 1</b>. Tailgating is allowed, but no open fires.",
 ],
 rideshare=[
  "<b>Drop-off and pick-up:</b> Lot 15, next to Bass Pro Shops, closest to the CVS Health Gate.",
 ],
 transit=["<b>MBTA Commuter Rail</b> runs special game-day trains from South Station, Back Bay and Providence to Foxboro Station, a short walk from the stadium. Round trip is $20 on the mTicket app; tickets go on sale the Monday before and often sell out."],
 seats="Open air. Late-season games in Foxborough get cold.",
 food=["Patriot Place, right next to the stadium, has restaurants and bars open before and after games."],
 favs=[],
 nearby=[],
 sources=[("Gillette Stadium parking","https://www.gillettestadium.com/parking"),("Patriots parking options","https://www.gillettestadium.com/parking-enhancements")],
))

S.append(dict(
 slug="superdome", key="no", name="Caesars Superdome", match=r"superdome",
 teams="Home of the New Orleans Saints", address="1500 Sugar Bowl Dr, New Orleans, LA 70112",
 tip="Stay downtown or in the French Quarter and walk. The Superdome sits right in the city, and Champions Square next door is the pregame party.",
 parking=[
  "The main garages are mostly sold to season ticket holders ahead of time.",
  "<b>Garage 1A, Lot 3, Lot 3A and Champions Garage</b> sell spots first come, first served on game day. You can also book ahead through EventPass on the Superdome's site.",
  "Downtown garages fill the gap. Street parking near the dome is very limited, with tow-away zones.",
 ],
 rideshare=[
  "<b>Drop-off and pick-up:</b> Poydras St between Clara St and Loyola Ave. The pick-up zone is geo-fenced, so walk into it before you request your ride.",
 ],
 transit=["Streetcars run on Loyola Ave and Rampart St near the Superdome. From the French Quarter it's about a 15 to 20 minute walk."],
 seats="Indoors under the famous dome, and very loud.",
 food=["Champions Square, next to the stadium, is the big pregame tailgate party."],
 favs=[],
 nearby=[],
 sources=[("Caesars Superdome directions & parking","https://www.caesarssuperdome.com/parking"),("Saints parking","https://www.neworleanssaints.com/stadium/parking")],
))

S.append(dict(
 slug="metlife", key="nyg", name="MetLife Stadium", match=r"metlife stadium",
 teams="Home of the New York Giants and New York Jets", address="1 MetLife Stadium Dr, East Rutherford, NJ 07073",
 tip="Take NJ Transit. From New York Penn Station, ride any train to Secaucus Junction, then switch to the Meadowlands Rail Line, which stops steps from the gates.",
 parking=[
  "Buy parking ahead online. Stadium lots are big and tailgating is a tradition, but traffic out of the Meadowlands is slow.",
  "Lots for a game depend on the event. Check the stadium's parking map for your lot before you leave.",
 ],
 rideshare=[
  "<b>Drop-off and pick-up:</b> Lot E. After the game, leave through the Verizon Gate and head to Lot E; the app shows the way.",
  "Expect long waits and surge prices right after the game.",
 ],
 transit=["<b>NJ Transit:</b> any train to Secaucus Junction, then the Meadowlands Rail Line to Meadowlands Station. Trains run every 10 to 20 minutes around game time, and for hours before and after.",
          "<b>Coach USA 351</b> buses run from Port Authority Bus Terminal in Manhattan."],
 seats="Open air. Both the Giants and the Jets play here, so check which team is the home team when you buy.",
 food=[],
 favs=[],
 nearby=[],
 sources=[("NJ Transit: Meadowlands","https://njtransit.com/giants"),("Jets transportation FAQ","https://www.newyorkjets.com/faqs/transportation-faq"),("Uber at MetLife Stadium","https://www.uber.com/nyc-riders/sports/metlife-stadium/")],
))

S.append(dict(
 slug="lincoln-financial", key="phi", name="Lincoln Financial Field", match=r"lincoln financial field",
 teams="Home of the Philadelphia Eagles", address="1 Lincoln Financial Field Way, Philadelphia, PA 19148",
 tip="Take the Broad Street Line subway south to NRG Station, the last stop. It's the rare NFL stadium where the subway beats driving.",
 parking=[
  "Stadium lots run about <b>$50 for cars</b> and $100 for oversized vehicles for Eagles games, the same in every lettered lot. Closer spots go to whoever arrives first.",
  "Lots open about 4½ hours before kickoff. The stadium is cashless.",
  "Private lots around the sports complex set their own prices.",
 ],
 rideshare=[
  "<b>Drop-off:</b> Broad St and Pattison Ave. <b>Pick-up after the game:</b> the designated zones on 11th St near the arena.",
 ],
 transit=["<b>SEPTA Broad Street Line</b> to NRG Station, about a 10 to 15 minute walk. Sports Express trains run before games. Free transfer from the Market-Frankford Line at 15th St/City Hall; PATCO riders transfer at 12th/13th & Locust.",
          "Bus routes 4 and 17 also serve the stadium."],
 seats="Open air. The Eagles faithful are loud and proud. Late-season night games get cold.",
 food=["Cheesesteaks, of course."],
 favs=[("🥩","Philly cheesesteak","Local classic","You have to have one in Philadelphia.")],
 nearby=[],
 sources=[("Visit Philly: Lincoln Financial Field","https://visitphilly.com/sports/philadelphia/lincoln-financial-field"),("CBS Philadelphia: Linc parking guide","https://www.cbsnews.com/philadelphia/news/lincoln-financial-field-parking-map-eagles")],
))

S.append(dict(
 slug="acrisure", key="pit", name="Acrisure Stadium", match=r"acrisure stadium|heinz field",
 teams="Home of the Pittsburgh Steelers", address="100 Art Rooney Ave, Pittsburgh, PA 15212",
 tip="Park downtown for a fraction of the price and ride the T light rail across the river for free, or just walk over a bridge.",
 parking=[
  "Lots by the stadium run about <b>$60</b> and are mostly pre-sold. The Gold lots next to the stadium are for season permit holders.",
  "<b>Cheaper:</b> Downtown garages, many under $10 to $20, then walk across the river or ride the free T. Station Square is another option, with the Gateway Clipper boat across.",
  "Use Waze: the stadium gives it the game-day road closures.",
 ],
 rideshare=[
  "There are two dedicated rideshare pick-up spots on the North Shore after Steelers games. Follow the location in your app, and expect surge prices right after the game.",
 ],
 transit=["<b>The T</b> light rail is free between downtown and the North Shore, with stations steps from the stadium. Free parking at the South Hills light rail lots.",
          "<b>Gateway Clipper</b> riverboats shuttle fans from Station Square."],
 seats="Open air, at the point where the rivers meet. The open south end looks out at downtown Pittsburgh.",
 food=[],
 favs=[],
 nearby=[],
 sources=[("WPXI: Acrisure traffic & parking tips","https://www.wpxi.com/news/local/acrisure-releases-traffic-parking-tips-ahead-steelers-game-sunday/ZTCSP6IXPVGYBPY5NZOJCDTKFM/"),("Acrisure Stadium parking & traffic guide (PDF)","https://acrisurestadium.com/wp-content/uploads/guides/acrisure-stadium-parking-and-traffic-guide_online.pdf")],
))

S.append(dict(
 slug="levis", key="sf", name="Levi's Stadium", match=r"levi.?s stadium",
 teams="Home of the San Francisco 49ers", address="4900 Marie P DeBartolo Way, Santa Clara, CA 95054",
 tip="Take VTA light rail to Great America Station, right next to the stadium. From San Francisco, ride Caltrain to Mountain View and switch to VTA.",
 parking=[
  "Buy official parking ahead on the stadium's parking page or SpotHero.",
  "VTA charges for parking at some light-rail lots on event days.",
 ],
 rideshare=[
  "Rideshare uses a designated zone on the stadium grounds. Enter \"Levi's Stadium\" in your app and follow its directions. Expect surge prices after the game.",
 ],
 transit=["<b>VTA light rail</b> (Orange Line) to Great America Station. Light-rail lines enter on the Gate A side, facing Tasman Dr.",
          "<b>Caltrain</b> to Mountain View, or <b>BART</b> to Milpitas, then transfer to VTA. A joint Caltrain + VTA Day Pass covers both.",
          "<b>ACE</b> and <b>Capitol Corridor</b> trains also stop nearby."],
 seats="Open air. East-side seats bake in the afternoon sun at early-season day games. The west side, under the suite tower, gets more shade.",
 food=[],
 favs=[],
 nearby=[],
 sources=[("VTA to Levi's","https://www.vta.gov/go/event-service/levis"),("Caltrain to Levi's Stadium","https://caltrain.com/node/7157")],
))

S.append(dict(
 slug="lumen-field", key="sea", name="Lumen Field", match=r"lumen field",
 teams="Home of the Seattle Seahawks", address="800 Occidental Ave S, Seattle, WA 98134",
 tip="Take Link light rail to Stadium, International District/Chinatown or Pioneer Square station. All three are a short walk.",
 parking=[
  "The stadium's North Lot and Garage are <b>sold by the season</b>. No single-game parking there.",
  "Nearby garages run about <b>$35 to $50+</b>. Reserve ahead on SpotHero.",
  "No tailgating on stadium property.",
 ],
 rideshare=[
  "Rideshare is the easiest way home after the game. Walk a few blocks away from the stadium before you request a ride.",
 ],
 transit=["<b>Link light rail</b> (1 Line and 2 Line): Stadium, International District/Chinatown and Pioneer Square stations. Free parking at Angle Lake, Tukwila and Northgate stations.",
          "<b>Sounder Game Trains</b> run from Everett and Lakewood to King Street Station, about a 2-minute walk away. Return trains leave about 45 minutes after the game."],
 seats="Open air, but roofs cover most seats. Famous for the noise of the 12s.",
 food=[],
 favs=[],
 nearby=[],
 sources=[("Seahawks transportation guide","https://www.seahawks.com/game-day/transportation/"),("Seahawks parking","https://www.seahawks.com/parking"),("Sound Transit: Seahawks","https://www.soundtransit.org/Seahawks")],
))

S.append(dict(
 slug="raymond-james", key="tb", name="Raymond James Stadium", match=r"raymond james stadium",
 teams="Home of the Tampa Bay Buccaneers", address="4201 N Dale Mabry Hwy, Tampa, FL 33607",
 tip="Rideshare only works from Steinbrenner Field, across Dale Mabry Hwy. Cross the pedestrian bridge from Lot A and follow the signs.",
 parking=[
  "Stadium lots run about <b>$40 to $50</b>, and more on the day. Buy single-game parking early on Ticketmaster (linked from the Bucs site); spots are limited.",
  "Lots open 3½ hours before kickoff and take <b>credit cards only</b>. No re-entry.",
  "Private lots and yards nearby run about $30 to $50+.",
 ],
 rideshare=[
  "<b>All rideshare drop-offs and pick-ups are at Steinbrenner Field.</b> After the game, exit through Lot A, cross the pedestrian bridge over Dale Mabry Hwy, and follow the signs.",
  "You can't request a ride from the stadium itself.",
 ],
 transit=[],
 seats="Open air, and the Florida sun is strong at early-season day games. The famous pirate ship sits in the north end zone.",
 food=["Bucs Beach, on the south plaza, is the pregame party."],
 favs=[],
 nearby=[],
 sources=[("Buccaneers rideshare","https://www.buccaneers.com/stadium/rideshare"),("Buccaneers parking","https://www.buccaneers.com/stadium/parking")],
))

S.append(dict(
 slug="nissan", key="ten", name="Nissan Stadium", match=r"nissan stadium",
 teams="Home of the Tennessee Titans", address="1 Titans Way, Nashville, TN 37213",
 tip="Ride WeGo buses free on Titans game days, or park downtown and walk across the Cumberland River on the pedestrian bridge.",
 parking=[
  "The new stadium is being built in the old lots, so <b>on-site parking is sold out</b> and there are no game-day sales on campus.",
  "There are about 20,000 spaces within a mile. Downtown garages are a short walk across the Seigenthaler Pedestrian Bridge, Woodland Street Bridge or KVB Bridge.",
 ],
 rideshare=[
  "<b>Two zones:</b> Woodland St and S 1st St, next to Lot E (north), and the corner of S 2nd St and Crutcher St (south). Signs point the way after the game.",
 ],
 transit=["<b>WeGo buses are free</b> across Nashville on Titans home game days, with nine local and express routes to the stadium.",
          "The <b>Titans Express train</b> runs from Wilson County, and Gray Line runs a Game Day Shuttle."],
 seats="Open air on the east bank of the Cumberland River, across from downtown. The Titans move to a new domed stadium next door in 2027.",
 food=[],
 favs=[],
 nearby=[],
 sources=[("Nissan Stadium transportation","https://nissanstadium.com/transportation/"),("Titans rideshare","https://www.titansonline.com/stadium/rideshare-information"),("WeGo: free rides on Titans game days","https://www.wegotransit.com/titans/")],
))

S.append(dict(
 slug="northwest", key="wsh", name="Northwest Stadium", match=r"northwest stadium|fedexfield",
 teams="Home of the Washington Commanders", address="1600 FedEx Way, Landover, MD 20785",
 tip="Take Metro's Blue or Silver line to Morgan Blvd, then walk about a mile on the pedestrian walkway. Metro runs extended service after games.",
 parking=[
  "<b>A pre-bought parking pass is required</b> for stadium lots. Team passes often sell out, so buy early or through verified resale.",
  "Lots open 4 hours before kickoff. Enter your lot's name in your map app for the best route. The stadium is cashless.",
 ],
 rideshare=[
  "<b>Drop-off and pick-up:</b> the Red Zone Lot, about a 5-minute walk. After the game, exit at Gate A and follow the signs. The rideshare lot opens 5 hours before kickoff.",
 ],
 transit=["<b>Metro:</b> Blue or Silver line to Morgan Blvd, about 0.9 miles away, with a walkway to the stadium. After the game, only Morgan Blvd and Downtown Largo take riders in, and Metro holds trains so you can connect."],
 seats="Open air. The stadium is aging, and the team plans a new one in Washington, D.C.",
 food=["Legends Plaza is the pregame gathering spot, with music and games."],
 favs=[],
 nearby=[],
 sources=[("Commanders gameday transportation","https://www.commanders.com/stadium/gameday-transportation"),("WMATA: Northwest Stadium","https://www.wmata.com/ride/destinations/sports-arenas-and-venues/northwest-stadium.html")],
))

# Map points (Wikidata) and photos (Wikimedia Commons, free licenses)
COORDS = {"ari": [33.5275, -112.2625], "atl": [33.75528, -84.40083], "bal": [39.27806, -76.62278], "buf": [42.77297, -78.79219], "car": [35.22583, -80.85278], "chi": [41.8625, -87.61667], "cin": [39.09544, -84.51604], "cle": [41.50611, -81.69944], "dal": [32.74769, -97.09288], "den": [39.74389, -105.02], "det": [42.34, -83.04556], "gb": [44.50139, -88.06222], "hou": [29.68472, -95.41083], "ind": [39.76006, -86.16381], "jax": [30.32389, -81.6375], "kc": [39.04889, -94.48389], "lv": [36.09078, -115.183], "mia": [25.95806, -80.23889], "min": [44.97389, -93.25806], "ne": [42.09094, -71.26434], "no": [29.95083, -90.08111], "nyg": [40.81361, -74.07444], "phi": [39.90089, -75.16776], "pit": [40.44667, -80.01583], "sea": [47.59528, -122.33167], "sf": [37.4034, -121.97], "tb": [27.97583, -82.50333], "ten": [36.16639, -86.77139], "wsh": [38.90778, -76.86444]}
PHOTOS = {
 "ari": {
  "file": "State_Farm_Stadium_2022.jpg",
  "author": "Troutfarm27",
  "license": "CC BY-SA 4.0",
  "src": "https://upload.wikimedia.org/wikipedia/commons/thumb/d/d1/State_Farm_Stadium_2022.jpg/1280px-State_Farm_Stadium_2022.jpg",
  "page": "https://commons.wikimedia.org/wiki/File:State_Farm_Stadium_2022.jpg",
  "w": 1280,
  "h": 660
 },
 "atl": {
  "file": "Mercedes_Benz_Stadium_time_lapse_capture_2017-08-13.jpg",
  "author": "Atlanta Falcons",
  "license": "CC BY 3.0",
  "src": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/10/Mercedes_Benz_Stadium_time_lapse_capture_2017-08-13.jpg/1280px-Mercedes_Benz_Stadium_time_lapse_capture_2017-08-13.jpg",
  "page": "https://commons.wikimedia.org/wiki/File:Mercedes_Benz_Stadium_time_lapse_capture_2017-08-13.jpg",
  "w": 1280,
  "h": 720
 },
 "bal": {
  "file": "M&T_Bank_Stadium_in_Baltimore.jpg",
  "author": "Quintin Soloviev",
  "license": "CC BY 4.0",
  "src": "https://upload.wikimedia.org/wikipedia/commons/thumb/6/6a/M%26T_Bank_Stadium_in_Baltimore.jpg/1280px-M%26T_Bank_Stadium_in_Baltimore.jpg",
  "page": "https://commons.wikimedia.org/wiki/File:M%26T_Bank_Stadium_in_Baltimore.jpg",
  "w": 1280,
  "h": 960
 },
 "buf": {
  "file": "Bills_Stadium_May26.jpg",
  "author": "Dekema",
  "license": "CC0",
  "src": "https://upload.wikimedia.org/wikipedia/commons/thumb/e/e1/Bills_Stadium_May26.jpg/1280px-Bills_Stadium_May26.jpg",
  "page": "https://commons.wikimedia.org/wiki/File:Bills_Stadium_May26.jpg",
  "w": 1280,
  "h": 960
 },
 "car": {
  "file": "Aerial_view_of_Bank_of_America_Stadium_in_Charlotte.jpg",
  "author": "Quintin Soloviev",
  "license": "CC BY 4.0",
  "src": "https://upload.wikimedia.org/wikipedia/commons/thumb/b/b9/Aerial_view_of_Bank_of_America_Stadium_in_Charlotte.jpg/1280px-Aerial_view_of_Bank_of_America_Stadium_in_Charlotte.jpg",
  "page": "https://commons.wikimedia.org/wiki/File:Aerial_view_of_Bank_of_America_Stadium_in_Charlotte.jpg",
  "w": 1280,
  "h": 960
 },
 "chi": {
  "file": "Soldier_Field_S.jpg",
  "author": "Sea Cow",
  "license": "CC BY-SA 4.0",
  "src": "https://upload.wikimedia.org/wikipedia/commons/thumb/e/e5/Soldier_Field_S.jpg/1280px-Soldier_Field_S.jpg",
  "page": "https://commons.wikimedia.org/wiki/File:Soldier_Field_S.jpg",
  "w": 1280,
  "h": 720
 },
 "cin": {
  "file": "Paul_Brown_Stadium_interior_2017.jpg",
  "author": "JonRidinger",
  "license": "CC BY-SA 4.0",
  "src": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/9b/Paul_Brown_Stadium_interior_2017.jpg/1280px-Paul_Brown_Stadium_interior_2017.jpg",
  "page": "https://commons.wikimedia.org/wiki/File:Paul_Brown_Stadium_interior_2017.jpg",
  "w": 1280,
  "h": 744
 },
 "cle": {
  "file": "FirstEnergy_Stadium_50_yardline_panorama.png",
  "author": "Cards84664",
  "license": "CC BY-SA 4.0",
  "src": "https://upload.wikimedia.org/wikipedia/commons/thumb/2/23/FirstEnergy_Stadium_50_yardline_panorama.png/1280px-FirstEnergy_Stadium_50_yardline_panorama.png",
  "page": "https://commons.wikimedia.org/wiki/File:FirstEnergy_Stadium_50_yardline_panorama.png",
  "w": 1280,
  "h": 508
 },
 "dal": {
  "file": "Arlington_June_2020_4_(AT&T_Stadium).jpg",
  "author": "Michael Barera",
  "license": "CC BY-SA 4.0",
  "src": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/11/Arlington_June_2020_4_%28AT%26T_Stadium%29.jpg/1280px-Arlington_June_2020_4_%28AT%26T_Stadium%29.jpg",
  "page": "https://commons.wikimedia.org/wiki/File:Arlington_June_2020_4_%28AT%26T_Stadium%29.jpg",
  "w": 1280,
  "h": 853
 },
 "den": {
  "file": "Empower_Field_at_Mile_High_20241001.jpg",
  "author": "Pdubs.94",
  "license": "CC BY-SA 4.0",
  "src": "https://upload.wikimedia.org/wikipedia/commons/thumb/b/b0/Empower_Field_at_Mile_High_20241001.jpg/1280px-Empower_Field_at_Mile_High_20241001.jpg",
  "page": "https://commons.wikimedia.org/wiki/File:Empower_Field_at_Mile_High_20241001.jpg",
  "w": 1280,
  "h": 856
 },
 "det": {
  "file": "Detroit_December_2015_09_(Ford_Field).jpg",
  "author": "Michael Barera",
  "license": "CC BY-SA 4.0",
  "src": "https://upload.wikimedia.org/wikipedia/commons/thumb/0/05/Detroit_December_2015_09_%28Ford_Field%29.jpg/1280px-Detroit_December_2015_09_%28Ford_Field%29.jpg",
  "page": "https://commons.wikimedia.org/wiki/File:Detroit_December_2015_09_%28Ford_Field%29.jpg",
  "w": 1280,
  "h": 853
 },
 "gb": {
  "file": "Lambeau_Field_-_Green_Bay_Packers_Football_Stadium_-_Wisconsin.jpg",
  "author": "Tony Webster",
  "license": "CC BY 2.0",
  "src": "https://upload.wikimedia.org/wikipedia/commons/thumb/2/29/Lambeau_Field_-_Green_Bay_Packers_Football_Stadium_-_Wisconsin.jpg/1280px-Lambeau_Field_-_Green_Bay_Packers_Football_Stadium_-_Wisconsin.jpg",
  "page": "https://commons.wikimedia.org/wiki/File:Lambeau_Field_-_Green_Bay_Packers_Football_Stadium_-_Wisconsin.jpg",
  "w": 1280,
  "h": 861
 },
 "hou": {
  "file": "Nrg_stadium.jpg",
  "author": "Carlos.dkfi",
  "license": "CC0",
  "src": "https://upload.wikimedia.org/wikipedia/commons/thumb/3/3e/Nrg_stadium.jpg/1280px-Nrg_stadium.jpg",
  "page": "https://commons.wikimedia.org/wiki/File:Nrg_stadium.jpg",
  "w": 1280,
  "h": 853
 },
 "ind": {
  "file": "Aerial_view_of_Indianapolis,_Indiana,_with_a_focus_on_Lucas_Oil_Stadium,_highsm.40934.jpg",
  "author": "Carol M. Highsmith",
  "license": "Public domain",
  "src": "https://upload.wikimedia.org/wikipedia/commons/thumb/0/08/Aerial_view_of_Indianapolis%2C_Indiana%2C_with_a_focus_on_Lucas_Oil_Stadium%2C_highsm.40934.jpg/1280px-Aerial_view_of_Indianapolis%2C_Indiana%2C_with_a_focus_on_Lucas_Oil_Stadium%2C_highsm.40934.jpg",
  "page": "https://commons.wikimedia.org/wiki/File:Aerial_view_of_Indianapolis%2C_Indiana%2C_with_a_focus_on_Lucas_Oil_Stadium%2C_highsm.40934.jpg",
  "w": 1280,
  "h": 853
 },
 "jax": {
  "file": "EverBank_Stadium_aerial_view.jpg",
  "author": "Quintin Soloviev",
  "license": "CC BY 4.0",
  "src": "https://upload.wikimedia.org/wikipedia/commons/thumb/d/da/EverBank_Stadium_aerial_view.jpg/1280px-EverBank_Stadium_aerial_view.jpg",
  "page": "https://commons.wikimedia.org/wiki/File:EverBank_Stadium_aerial_view.jpg",
  "w": 1280,
  "h": 864
 },
 "kc": {
  "file": "Arrowhead_Stadium_(Kansas_City).jpg",
  "author": "Quintin Soloviev",
  "license": "CC BY 4.0",
  "src": "https://upload.wikimedia.org/wikipedia/commons/thumb/f/f1/Arrowhead_Stadium_%28Kansas_City%29.jpg/1280px-Arrowhead_Stadium_%28Kansas_City%29.jpg",
  "page": "https://commons.wikimedia.org/wiki/File:Arrowhead_Stadium_%28Kansas_City%29.jpg",
  "w": 1280,
  "h": 853
 },
 "lv": {
  "file": "Allegiant_Stadium_Street_View_on_Super_Bowl_LVIII.jpg",
  "author": "U.S. Customs and Border Protection",
  "license": "Public domain",
  "src": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/87/Allegiant_Stadium_Street_View_on_Super_Bowl_LVIII.jpg/1280px-Allegiant_Stadium_Street_View_on_Super_Bowl_LVIII.jpg",
  "page": "https://commons.wikimedia.org/wiki/File:Allegiant_Stadium_Street_View_on_Super_Bowl_LVIII.jpg",
  "w": 1280,
  "h": 853
 },
 "mia": {
  "file": "Hard_Rock_Stadium_for_Super_Bowl_LIV_(49606710103).jpg",
  "author": "elisfkc2",
  "license": "CC BY-SA 2.0",
  "src": "https://upload.wikimedia.org/wikipedia/commons/thumb/c/ce/Hard_Rock_Stadium_for_Super_Bowl_LIV_%2849606710103%29.jpg/1280px-Hard_Rock_Stadium_for_Super_Bowl_LIV_%2849606710103%29.jpg",
  "page": "https://commons.wikimedia.org/wiki/File:Hard_Rock_Stadium_for_Super_Bowl_LIV_%2849606710103%29.jpg",
  "w": 1280,
  "h": 960
 },
 "min": {
  "file": "U.S._Bank_Stadium_(cropped).jpg",
  "author": "Lectrician2",
  "license": "CC BY-SA 4.0",
  "src": "https://upload.wikimedia.org/wikipedia/commons/thumb/6/60/U.S._Bank_Stadium_%28cropped%29.jpg/1280px-U.S._Bank_Stadium_%28cropped%29.jpg",
  "page": "https://commons.wikimedia.org/wiki/File:U.S._Bank_Stadium_%28cropped%29.jpg",
  "w": 1280,
  "h": 960
 },
 "ne": {
  "file": "Gillette_Stadium_(Top_View).jpg",
  "author": "Art N.",
  "license": "CC BY 2.0",
  "src": "https://upload.wikimedia.org/wikipedia/commons/thumb/d/db/Gillette_Stadium_%28Top_View%29.jpg/1280px-Gillette_Stadium_%28Top_View%29.jpg",
  "page": "https://commons.wikimedia.org/wiki/File:Gillette_Stadium_%28Top_View%29.jpg",
  "w": 1280,
  "h": 960
 },
 "no": {
  "file": "DHS_Agencies_Support_Super_Bowl_LIX_Security_February_2025_-_108.jpg",
  "author": "U.S. Department of Homeland Security",
  "license": "Public domain",
  "src": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/8b/DHS_Agencies_Support_Super_Bowl_LIX_Security_February_2025_-_108.jpg/1280px-DHS_Agencies_Support_Super_Bowl_LIX_Security_February_2025_-_108.jpg",
  "page": "https://commons.wikimedia.org/wiki/File:DHS_Agencies_Support_Super_Bowl_LIX_Security_February_2025_-_108.jpg",
  "w": 1280,
  "h": 853
 },
 "nyg": {
  "file": "Metlife_stadium_(Aerial_view).jpg",
  "author": "Anthony Quintano",
  "license": "CC BY 2.0",
  "src": "https://upload.wikimedia.org/wikipedia/commons/thumb/0/04/Metlife_stadium_%28Aerial_view%29.jpg/1280px-Metlife_stadium_%28Aerial_view%29.jpg",
  "page": "https://commons.wikimedia.org/wiki/File:Metlife_stadium_%28Aerial_view%29.jpg",
  "w": 1280,
  "h": 785
 },
 "phi": {
  "file": "Lincoln_Financial_Field,_Philadelphia,_Pennsylvania,_United_States.jpg",
  "author": "Dough4872",
  "license": "CC BY-SA 4.0",
  "src": "https://upload.wikimedia.org/wikipedia/commons/thumb/d/d2/Lincoln_Financial_Field%2C_Philadelphia%2C_Pennsylvania%2C_United_States.jpg/1280px-Lincoln_Financial_Field%2C_Philadelphia%2C_Pennsylvania%2C_United_States.jpg",
  "page": "https://commons.wikimedia.org/wiki/File:Lincoln_Financial_Field%2C_Philadelphia%2C_Pennsylvania%2C_United_States.jpg",
  "w": 1280,
  "h": 960
 },
 "pit": {
  "file": "Acrisure_Stadium_2024.jpg",
  "author": "Cramerwiki",
  "license": "CC0",
  "src": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/1e/Acrisure_Stadium_2024.jpg/1280px-Acrisure_Stadium_2024.jpg",
  "page": "https://commons.wikimedia.org/wiki/File:Acrisure_Stadium_2024.jpg",
  "w": 1280,
  "h": 529
 },
 "sea": {
  "file": "Lumen_Field_exterior,_July_2023.jpg",
  "author": "PCN02WPS",
  "license": "CC BY-SA 4.0",
  "src": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/5d/Lumen_Field_exterior%2C_July_2023.jpg/1280px-Lumen_Field_exterior%2C_July_2023.jpg",
  "page": "https://commons.wikimedia.org/wiki/File:Lumen_Field_exterior%2C_July_2023.jpg",
  "w": 1280,
  "h": 960
 },
 "sf": {
  "file": "Levi's_Stadium_in_February_2016_prior_to_Super_Bowl_50_(24398261729).jpg",
  "author": "U.S. Customs and Border Protection",
  "license": "Public domain",
  "src": "https://upload.wikimedia.org/wikipedia/commons/thumb/a/a6/Levi%27s_Stadium_in_February_2016_prior_to_Super_Bowl_50_%2824398261729%29.jpg/1280px-Levi%27s_Stadium_in_February_2016_prior_to_Super_Bowl_50_%2824398261729%29.jpg",
  "page": "https://commons.wikimedia.org/wiki/File:Levi%27s_Stadium_in_February_2016_prior_to_Super_Bowl_50_%2824398261729%29.jpg",
  "w": 1280,
  "h": 720
 },
 "tb": {
  "file": "Raymond_James_Stadium_Aerial_(2).jpg",
  "author": "Devin Morris",
  "license": "CC BY-SA 4.0",
  "src": "https://upload.wikimedia.org/wikipedia/commons/thumb/f/ff/Raymond_James_Stadium_Aerial_%282%29.jpg/1280px-Raymond_James_Stadium_Aerial_%282%29.jpg",
  "page": "https://commons.wikimedia.org/wiki/File:Raymond_James_Stadium_Aerial_%282%29.jpg",
  "w": 1280,
  "h": 679
 },
 "ten": {
  "file": "Nissan_Stadium_2022.jpg",
  "author": "Antony-22",
  "license": "CC BY-SA 4.0",
  "src": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/97/Nissan_Stadium_2022.jpg/1280px-Nissan_Stadium_2022.jpg",
  "page": "https://commons.wikimedia.org/wiki/File:Nissan_Stadium_2022.jpg",
  "w": 1280,
  "h": 853
 },
 "wsh": {
  "file": "Commanders_vs_Giants_(53345178211).jpg",
  "author": "Maryland GovPics",
  "license": "CC BY 2.0",
  "src": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/40/Commanders_vs_Giants_%2853345178211%29.jpg/1280px-Commanders_vs_Giants_%2853345178211%29.jpg",
  "page": "https://commons.wikimedia.org/wiki/File:Commanders_vs_Giants_%2853345178211%29.jpg",
  "w": 1280,
  "h": 854
 }
}
