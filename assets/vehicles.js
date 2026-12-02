/* Vehicle list for the price lookup.
   Size: 0 = Small car, 1 = Mid-size SUV, 2 = 3rd-row SUV / truck, 3 = Minivan, 9 = quoted individually.
   Format per line: "Make|Model|extra search words" (extra words are optional, comma separated).
   To move a vehicle to a different price, cut its line into another group. */
const VEHICLE_GROUPS = {
0: `Acura|ILX
Acura|Integra
Acura|TLX
Acura|RLX
Acura|NSX
Alfa Romeo|Giulia
Aston Martin|Vantage
Aston Martin|DB11
Aston Martin|DB12
Audi|A3|s3,rs3
Audi|A4|s4,allroad
Audi|A5|s5,rs5
Audi|A6|s6,rs6
Audi|A7|s7,rs7
Audi|A8|s8
Audi|e-tron GT|rs etron gt
Audi|R8
Audi|TT|tts,ttrs
Bentley|Continental GT|gtc
Bentley|Flying Spur
BMW|2 Series|228i,230i,m235i,m240i
BMW|3 Series|328i,330i,330e,340i,m340i
BMW|4 Series|430i,440i,m440i,gran coupe
BMW|5 Series|530i,540i,530e,m550i
BMW|7 Series|740i,750i,760i
BMW|8 Series|840i,m850i
BMW|M2
BMW|M3
BMW|M4
BMW|M5
BMW|M8
BMW|i4
BMW|i5
BMW|i7
BMW|Z4
Buick|LaCrosse
Buick|Regal
Cadillac|ATS
Cadillac|CTS
Cadillac|CT4
Cadillac|CT5|blackwing
Cadillac|CT6
Cadillac|XTS
Chevrolet|Malibu
Chevrolet|Camaro|zl1,ss
Chevrolet|Corvette|stingray,z06,c8,c7
Chevrolet|Cruze
Chevrolet|Impala
Chevrolet|Sonic
Chevrolet|Spark
Chevrolet|Bolt
Chrysler|300|300c,300s
Dodge|Charger|hellcat,scat pack
Dodge|Challenger|hellcat,scat pack
Dodge|Dart
Ferrari|Ferrari|296,f8,roma,sf90,812,488,portofino
Fiat|500
Ford|Mustang|gt,shelby
Ford|Fusion
Ford|Focus
Ford|Fiesta
Ford|GT
Genesis|G70
Genesis|G80
Genesis|G90
Honda|Civic|type r,si
Honda|Accord
Honda|Insight
Honda|Fit
Hyundai|Elantra|n
Hyundai|Sonata
Hyundai|Accent
Hyundai|Veloster
Hyundai|Ioniq 6
Hyundai|Ioniq
Infiniti|Q50
Infiniti|Q60
Jaguar|XE
Jaguar|XF
Jaguar|F-Type
Kia|Forte
Kia|K5
Kia|Optima
Kia|Rio
Kia|Stinger
Kia|Soul
Lamborghini|Huracan|huracán,evo,sto,tecnica
Lamborghini|Aventador
Lamborghini|Revuelto
Lexus|IS|is250,is300,is350,is500
Lexus|ES|es300h,es350
Lexus|GS
Lexus|LS|ls460,ls500
Lexus|RC|rcf
Lexus|LC|lc500
Lincoln|MKZ
Lincoln|Continental
Maserati|Ghibli
Maserati|Quattroporte
Maserati|GranTurismo
Maserati|MC20
Mazda|Mazda3|3
Mazda|Mazda6|6
Mazda|MX-5 Miata|miata
McLaren|McLaren|720s,750s,765lt,570s,artura,gt
Mercedes-Benz|A-Class|a220
Mercedes-Benz|C-Class|c300,c43,c63
Mercedes-Benz|E-Class|e350,e450,e53,e63
Mercedes-Benz|S-Class|s500,s580,s63,maybach
Mercedes-Benz|CLA|cla250,cla35,cla45
Mercedes-Benz|CLS
Mercedes-Benz|AMG GT
Mercedes-Benz|SL
Mercedes-Benz|EQE Sedan
Mercedes-Benz|EQS Sedan
Mini|Cooper|hardtop,clubman
Mitsubishi|Mirage
Mitsubishi|Lancer
Nissan|Altima
Nissan|Sentra
Nissan|Maxima
Nissan|Versa
Nissan|Leaf
Nissan|Z|370z,350z
Nissan|GT-R
Polestar|2
Porsche|911|carrera,turbo,gt3
Porsche|718|boxster,cayman
Porsche|Panamera
Porsche|Taycan
Rolls-Royce|Ghost
Rolls-Royce|Wraith
Rolls-Royce|Dawn
Rolls-Royce|Phantom
Rolls-Royce|Spectre
Subaru|Impreza
Subaru|Legacy
Subaru|WRX|sti
Subaru|BRZ
Tesla|Model 3
Tesla|Model S
Toyota|Camry
Toyota|Corolla
Toyota|Prius
Toyota|Avalon
Toyota|Crown
Toyota|Supra
Toyota|GR86|86
Toyota|Mirai
Volkswagen|Jetta|gli
Volkswagen|Passat
Volkswagen|Golf|gti,golf r
Volkswagen|Arteon
Volkswagen|Beetle
Volvo|S60
Volvo|S90
Volvo|V60
Volvo|V90`,
1: `Acura|RDX
Acura|ZDX
Alfa Romeo|Stelvio
Alfa Romeo|Tonale
Aston Martin|DBX
Audi|Q3
Audi|Q4 e-tron
Audi|Q5|sq5
Audi|Q8|sq8,rsq8
Audi|e-tron|q8 etron
Bentley|Bentayga
BMW|X1
BMW|X2
BMW|X3|x3m
BMW|X4|x4m
BMW|X5|x5m
BMW|X6|x6m
BMW|iX
BMW|XM
Buick|Encore|encore gx
Buick|Envista
Buick|Envision
Cadillac|XT4
Cadillac|XT5
Cadillac|Lyriq
Chevrolet|Trax
Chevrolet|Trailblazer
Chevrolet|Equinox
Chevrolet|Blazer|blazer ev
Dodge|Hornet
Ferrari|Purosangue
Ford|EcoSport
Ford|Escape
Ford|Bronco Sport
Ford|Bronco
Ford|Edge
Ford|Mustang Mach-E|mach e
Genesis|GV60
Genesis|GV70
GMC|Terrain
Honda|HR-V
Honda|CR-V
Honda|Passport
Honda|Prologue
Hyundai|Venue
Hyundai|Kona
Hyundai|Tucson
Hyundai|Santa Fe
Hyundai|Ioniq 5
Infiniti|QX50
Infiniti|QX55
Jaguar|E-Pace
Jaguar|F-Pace
Jaguar|I-Pace
Jeep|Renegade
Jeep|Compass
Jeep|Cherokee
Jeep|Wrangler|unlimited,rubicon
Jeep|Grand Cherokee|trackhawk,srt
Kia|Seltos
Kia|Niro
Kia|Sportage
Kia|EV6
Lamborghini|Urus
Land Rover|Discovery Sport
Land Rover|Range Rover Evoque|evoque
Land Rover|Range Rover Velar|velar
Land Rover|Range Rover Sport
Land Rover|Range Rover
Land Rover|Defender
Lexus|UX
Lexus|NX|nx300,nx350
Lexus|RX|rx350,rx450h,rx500h
Lexus|RZ
Lincoln|Corsair
Lincoln|Nautilus|mkx
Maserati|Levante
Maserati|Grecale
Mazda|CX-3
Mazda|CX-30
Mazda|CX-5
Mazda|CX-50
Mazda|CX-70
Mercedes-Benz|GLA
Mercedes-Benz|GLB
Mercedes-Benz|GLC|glc300,glc43,glc63
Mercedes-Benz|GLE|gle350,gle450,gle53,gle63
Mercedes-Benz|G-Class|g wagon,gwagon,g550,g63
Mercedes-Benz|EQB
Mercedes-Benz|EQE SUV
Mini|Countryman
Mitsubishi|Outlander Sport
Mitsubishi|Eclipse Cross
Nissan|Kicks
Nissan|Rogue
Nissan|Murano
Nissan|Ariya
Porsche|Macan
Porsche|Cayenne
Rolls-Royce|Cullinan
Subaru|Crosstrek
Subaru|Forester
Subaru|Outback
Subaru|Solterra
Tesla|Model Y
Toyota|C-HR
Toyota|Corolla Cross
Toyota|RAV4
Toyota|Venza
Toyota|4Runner
Toyota|bZ4X
Toyota|FJ Cruiser
Volkswagen|Taos
Volkswagen|Tiguan
Volkswagen|ID.4
Volkswagen|Atlas Cross Sport
Volvo|XC40
Volvo|XC60
Volvo|C40`,
2: `Acura|MDX
Audi|Q7|sq7
BMW|X7|alpina xb7
Buick|Enclave
Cadillac|Escalade|esv,escalade iq
Cadillac|XT6
Chevrolet|Tahoe
Chevrolet|Suburban
Chevrolet|Traverse
Chevrolet|Silverado|1500,2500,3500,hd
Chevrolet|Colorado
Chevrolet|Avalanche
Dodge|Durango
Ford|Explorer
Ford|Expedition|max
Ford|Flex
Ford|F-150|raptor,lightning,f150
Ford|F-250|super duty,f250
Ford|F-350|super duty,dually,f350
Ford|Ranger
Ford|Maverick
GMC|Acadia
GMC|Yukon|denali,yukon xl
GMC|Sierra|1500,2500,3500,hd,denali
GMC|Canyon
GMC|Hummer EV
Honda|Pilot
Honda|Ridgeline
Hyundai|Palisade
Hyundai|Santa Cruz
Infiniti|QX60
Infiniti|QX80
Jeep|Grand Cherokee L
Jeep|Wagoneer
Jeep|Grand Wagoneer
Jeep|Gladiator
Kia|Telluride
Kia|Sorento
Kia|EV9
Land Rover|Discovery
Lexus|GX|gx460,gx550
Lexus|LX|lx570,lx600
Lexus|TX
Lincoln|Aviator
Lincoln|Navigator
Mazda|CX-9
Mazda|CX-90
Mercedes-Benz|GLS|gls450,gls580,maybach gls
Mitsubishi|Outlander
Nissan|Pathfinder
Nissan|Armada
Nissan|Frontier
Nissan|Titan
Ram|1500|dodge ram,trx
Ram|2500|dodge ram,heavy duty
Ram|3500|dodge ram,dually
Rivian|R1S
Rivian|R1T
Subaru|Ascent
Tesla|Model X
Tesla|Cybertruck
Toyota|Highlander
Toyota|Grand Highlander
Toyota|Sequoia
Toyota|Land Cruiser
Toyota|Tacoma
Toyota|Tundra
Volkswagen|Atlas
Volvo|XC90`,
3: `Chrysler|Pacifica
Chrysler|Voyager
Chrysler|Town & Country|town and country
Dodge|Grand Caravan|caravan
Honda|Odyssey
Kia|Carnival
Kia|Sedona
Nissan|Quest
Toyota|Sienna
Volkswagen|ID. Buzz|buzz`,
9: `Mercedes-Benz|Sprinter|van
Ford|Transit|van
Ram|ProMaster|van
Chevrolet|Express|van
GMC|Savana|van
Nissan|NV|van`
};
const MAKE_ALIASES = {"Chevrolet":"chevy","Volkswagen":"vw","Mercedes-Benz":"mercedes benz","Land Rover":"landrover","Rolls-Royce":"rolls royce","Ram":"dodge"};
