function Gn({w:s,h:t,fps:e,avcC:i},n){let r=b=>[b>>>24&255,b>>>16&255,b>>>8&255,b&255],a=b=>[b>>8&255,b&255],o=b=>[...b].map(E=>E.charCodeAt(0)),l=b=>Array(b).fill(0),c=b=>{let E=0;for(let k of b)E+=k.length;let P=new Uint8Array(E);E=0;for(let k of b)P.set(k,E),E+=k.length;return P},h=(b,...E)=>{let P=c(E);return c([r(P.length+8),o(b),P])},f=(b,E,P,...k)=>h(b,[E,...r(P).slice(1)],...k),u=n.length,d=e*1e3,p=u*1e3,m=[...r(65536),...l(12),...r(65536),...l(12),...r(1073741824)],x=[];n.forEach((b,E)=>b.key&&x.push(E+1));let g=8;for(let b of n)g+=b.data.length;let v=h("avc1",l(6),a(1),l(16),a(s),a(t),r(4718592),r(4718592),l(4),a(1),l(32),a(24),[255,255],h("avcC",i),h("colr",o("nclx"),a(1),a(1),a(1),[0])),w=b=>{let E=h("stbl",f("stsd",0,0,r(1),v),f("stts",0,0,r(1),r(u),r(1e3)),f("stss",0,0,r(x.length),c(x.map(r))),f("stsc",0,0,r(1),r(1),r(u),r(1)),f("stsz",0,0,r(0),r(u),c(n.map(P=>r(P.data.length)))),f("stco",0,0,r(1),r(b)));return h("moov",f("mvhd",0,0,l(8),r(d),r(p),r(65536),a(256),l(10),m,l(24),r(2)),h("trak",f("tkhd",0,3,l(8),r(1),l(4),r(p),l(8),l(8),m,r(s*65536),r(t*65536)),h("mdia",f("mdhd",0,0,l(8),r(d),r(p),a(21956),l(2)),f("hdlr",0,0,l(4),o("vide"),l(12),o("Video"),[0]),h("minf",f("vmhd",0,1,l(8)),h("dinf",f("dref",0,0,r(1),f("url ",0,1))),E))))},M=h("ftyp",o("isom"),r(512),o("isomiso2avc1mp41")),S=M.length+w(0).length+8;return new Blob([M,w(S),c([r(g),o("mdat")]),...n.map(b=>b.data)],{type:"video/mp4"})}var D="jugaad",G="bistarai",pt="bholi",bi={bike:[D,"Khutta Power","\u0916\u0941\u091F\u094D\u091F\u093E \u092A\u093E\u0935\u0930","Fuel: dal bhat, twice a day."],scooter:[D,"Tarkari 110","\u0924\u0930\u0915\u093E\u0930\u0940 \u0967\u0967\u0966","One rider, one bag of vegetables, all the gossip."],Scooter2:[D,"Phurti 125","\u092B\u0941\u0930\u094D\u0924\u0940 \u0967\u0968\u096B","Quick everywhere except uphill."],Pulsar135:[D,"Dhadkan 134","\u0927\u0921\u094D\u0915\u0928 \u0967\u0969\u096A","The heartbeat is your mother's."],TVS_Apache:[D,"Chatpate 160","\u091A\u091F\u092A\u091F\u0947 \u0967\u096C\u0966","Spicy, loud and gone in five minutes."],FZ16:[D,"Jhyappa 150","\u091D\u094D\u092F\u093E\u092A\u094D\u092A \u0967\u096B\u0966","Was here a moment ago."],RX100:[D,"Phatphate 98","\u092B\u091F\u092B\u091F\u0947 \u096F\u096E","Heard in Tansen, seen in Butwal."],Maruti800:[D,"Khatara 799","\u0916\u091F\u093E\u0930\u093E \u096D\u096F\u096F","Everything makes a noise except the horn."],WagonR:[D,"Dhaka Topi","\u0922\u093E\u0915\u093E \u091F\u094B\u092A\u0940","So tall that the topi stays on."],Swift:[D,"Sustari","\u0938\u0941\u0938\u094D\u0924\u0930\u0940","The fast name was already taken."],Compact:[D,"Chhoto Bato","\u091B\u094B\u091F\u094B \u092C\u093E\u091F\u094B","Fits through every galli. Once."],Hatch:[D,"Thikka","\u0920\u093F\u0915\u094D\u0915","Just right, until the cousins come."],Hatch2:[D,"Kista 36","\u0915\u093F\u0938\u094D\u0924\u093E \u0969\u096C","Yours after thirty-six payments."],Hatch80:[D,"Buwako Pahilo","\u092C\u0941\u0935\u093E\u0915\u094B \u092A\u0939\u093F\u0932\u094B","Dad's first car. Nobody touches the radio."],Sedan:[D,"Hakim Saab","\u0939\u093E\u0915\u093F\u092E \u0938\u093E\u092C","The back seat does all the work."],Wagon:[D,"Jhola","\u091D\u094B\u0932\u093E","Swallows everything, gives nothing back."],Scorpio:[D,"Bichchhi","\u092C\u093F\u091A\u094D\u091B\u0940","The sting is in the fuel bill."],Innova:[D,"Janti 7","\u091C\u0928\u094D\u0924\u0940 \u096D","Seven seats, twelve relatives."],Suv:[D,"Chhimeki","\u091B\u093F\u092E\u0947\u0915\u0940","Bought because the neighbour has one."],Jeep:[D,"Hawa Khane","\u0939\u093E\u0935\u093E \u0916\u093E\u0928\u0947","No roof, no doors. Hold on to your topi."],JeepLong:[D,"Ukalo","\u0909\u0915\u093E\u0932\u094B","Ten people and a goat, uphill."],OldTaxi:[D,"Dobbar Bhada","\u0926\u094B\u092C\u094D\u092C\u0930 \u092D\u093E\u0921\u093E","Double fare at night. It is always night."],WagonTaxi:[D,"Jhola Taxi","\u091D\u094B\u0932\u093E \u091F\u094D\u092F\u093E\u0915\u094D\u0938\u0940","Your luggage sits better than you."],AutoRickshaw:[D,"Tin Pangre","\u0924\u0940\u0928 \u092A\u093E\u0919\u094D\u0917\u094D\u0930\u0947","One wheel cheaper."],TukTuk:[D,"Meter Chhaina","\u092E\u093F\u091F\u0930 \u091B\u0948\u0928","The price depends on the weather."],PickupD:[G,"Thekedar","\u0920\u0947\u0915\u0947\u0926\u093E\u0930","Always on the way to the site."],PickupS:[G,"Kauli Express","\u0915\u093E\u0909\u0932\u0940 \u090F\u0915\u094D\u0938\u092A\u094D\u0930\u0947\u0938","Has smelled of cauliflower since 2009."],HiAce:[G,"Khachakhach","\u0916\u091A\u093E\u0916\u091A","There is always room for one more."],Micro2:[G,"Ek Jana Matra","\u090F\u0915 \u091C\u0928\u093E \u092E\u093E\u0924\u094D\u0930",'"Only one more person." That was three people ago.'],VanHire:[G,"Picnic Bhada","\u092A\u093F\u0915\u0928\u093F\u0915 \u092D\u093E\u0921\u093E","Speakers first, people second."],SchoolVan:[G,"Tiffin","\u091F\u093F\u092B\u093F\u0928","Smells of noodles since Monday."],Ambulance:[G,"Hatnus Hai","\u0939\u091F\u094D\u0928\u0941\u0938\u094D \u0939\u0948","Please move. No, really."],HighAmbulance:[G,"Hatnus Hai Thulo","\u0939\u091F\u094D\u0928\u0941\u0938\u094D \u0939\u0948 \u0920\u0942\u0932\u094B","The same hurry with more headroom."],PoliceVan:[G,"Helmet Khoi?","\u0939\u0947\u0932\u094D\u092E\u0947\u091F \u0916\u094B\u0907?","It only wants to talk."],JeepPolice:[G,"Kagaj Khoi?","\u0915\u093E\u0917\u091C \u0916\u094B\u0907?","Licence, blue book, smile."],IndianBus:[G,"Kochakoch","\u0915\u094B\u091A\u093E\u0915\u094B\u091A","Hold the bar, hold your bag, hold your breath."],MidiBus:[G,"Pachhadi Khali","\u092A\u091B\u093E\u0921\u093F \u0916\u093E\u0932\u0940",'"The back is empty!" It never was.'],CoachA:[G,"Ratri Jhapki","\u0930\u093E\u0924\u094D\u0930\u0940 \u091D\u092A\u094D\u0915\u0940","You sleep. The driver promised not to."],Coach:[G,"Aipugyo Deluxe","\u0906\u0907\u092A\u0941\u0917\u094D\u092F\u094B \u0921\u093F\u0932\u0915\u094D\u0938",'"Nearly there", for the last five hours.'],BusLong:[G,"Ghumti 52","\u0918\u0941\u092E\u094D\u0924\u0940 \u096B\u0968","Fifty-two seats, five hundred bends."],SchoolBus:[G,"Homework Express","\u0939\u094B\u092E\u0935\u0930\u094D\u0915 \u090F\u0915\u094D\u0938\u092A\u094D\u0930\u0947\u0938","Arrives before yours is done."],Tata2515:[G,"Bye-Bye 25","\u092C\u093E\u0908-\u092C\u093E\u0908 \u0968\u096B","Waves at everyone it overtakes. So, at nobody."],TruckNose:[G,"Bhopu Dai","\u092D\u094B\u0901\u092A\u0941 \u0926\u093E\u0907","Big horn, big heart, small mirrors."],Tipper:[G,"Dhulo Raja","\u0927\u0941\u0932\u094B \u0930\u093E\u091C\u093E","Brings half the road along."],Tractor:[G,"Goru 2.0","\u0917\u094B\u0930\u0941 \u0968.\u0966","Two oxen, new version. Drinks diesel."],Heli:[G,"Pakheta","\u092A\u0916\u0947\u091F\u093E","The only way past the road works."],ERick:[pt,"Jhilke","\u091D\u093F\u0932\u094D\u0915\u0947","Three wheels, nine lights, one song."],ERick2:[pt,"Jhilke Sisa","\u091D\u093F\u0932\u094D\u0915\u0947 \u0938\u093F\u0938\u093E","Now with a windscreen. The rain is disappointed."],ERick3:[pt,"Ghamailo","\u0918\u092E\u093E\u0907\u0932\u094B","Runs on battery, shade and charm."],ELoadOpen:[pt,"Bhari Lite","\u092D\u093E\u0930\u0940 \u0932\u093E\u0907\u091F","Light, until somebody loads it."],ELoadBox:[pt,"Bhari Bakas","\u092D\u093E\u0930\u0940 \u092C\u093E\u0915\u0938","Nobody knows what is inside. Not even the driver."],ELoadCage:[pt,"Bhari Gas","\u092D\u093E\u0930\u0940 \u0917\u094D\u092F\u093E\u0938","Drive gently. Really."],ELoadTarp:[pt,"Bhari Tripal","\u092D\u093E\u0930\u0940 \u0924\u094D\u0930\u093F\u092A\u093E\u0932","Fifty sacks under there. Or one goat."],EHatch:[pt,"Loadshed EV","\u0932\u094B\u0921\u0938\u0947\u0921 \u0907\u092D\u0940","Full as soon as the power is back."],ECar:[pt,"Dhukdhuk EV","\u0922\u0941\u0915\u0922\u0941\u0915 \u0907\u092D\u0940","Twelve percent left. Can you feel it?"],EMicro:[pt,"Chupchap","\u091A\u0941\u092A\u091A\u093E\u092A","No engine noise. The passengers make up for it."]},Vn=s=>bi[s]?.[1];var N={bike:{label:"Bicycle",kind:"cycle",two:!0,len:1.75,wid:.6,hgt:1.1,top:8.2,fast:12.5,acc:3,brake:7,base:1.05,lock:.8,grip:8.5,turn:11,eye:[.22,1.62,0]},scooter:{label:"Scooter",kind:"moto",two:!0,model:"Vino",len:1.75,wid:.7,hgt:1.1,top:17,acc:4.2,brake:7,base:1.2,lock:.7,grip:9,turn:10,seat:{h:[-.21,.83,0],g:[.235,.985,.25],f:[.13,.39,.12],lean:.28},eye:[.1,1.55,0]},Pulsar135:{label:"Motorbike 135 cc",kind:"moto",two:!0,flip:!0,len:2,wid:.75,hgt:1.1,top:28,acc:6,brake:8,base:1.32,lock:.6,grip:10,turn:9,seat:{h:[-.24,.98,0],g:[.32,1.035,.29],f:[-.1,.4,.2],lean:.5},eye:[.14,1.62,0]},TVS_Apache:{label:"Motorbike 160 cc",kind:"moto",two:!0,flip:!0,len:2.05,wid:.75,hgt:1.1,top:31,acc:6.6,brake:8.5,base:1.37,lock:.58,grip:10.5,turn:9,seat:{h:[-.29,.97,0],g:[.27,1.07,.3],f:[-.14,.42,.2],lean:.52},eye:[.12,1.62,0]},FZ16:{label:"Motorbike 150 cc",kind:"moto",two:!0,len:2,wid:.77,hgt:1.1,top:29,acc:6.2,brake:8.5,base:1.31,lock:.6,grip:10.5,turn:9,seat:{h:[-.29,.93,0],g:[.24,1.03,.26],f:[-.1,.4,.18],lean:.46},eye:[.1,1.6,0]},RX100:{label:"Old motorbike 100 cc",kind:"moto",two:!0,len:1.95,wid:.74,hgt:1.1,top:26,acc:6,brake:6.8,base:1.29,lock:.65,grip:9.5,turn:10,seat:{h:[-.25,.97,0],g:[.29,1.05,.29],f:[-.06,.39,.2],lean:.34},eye:[.12,1.64,0]},Maruti800:{label:"Old small car",kind:"car",len:3.34,wid:1.44,hgt:1.4,top:28,acc:4,brake:8,base:2.18,lock:.62,grip:8,turn:8,seat:{h:[-.12,.5,.3],g:[.26,.86,.16],f:[.52,.28,.1],lean:-.34,s:.85}},WagonR:{label:"Tall small car",kind:"car",len:3.6,wid:1.48,hgt:1.7,top:31,acc:4.1,brake:8,base:2.38,lock:.6,grip:8,turn:7.5,seat:{h:[-.14,.72,.28],g:[.26,1.1,.16],f:[.6,.42,.1],lean:-.1,s:.92}},Swift:{label:"Hatchback",kind:"car",len:3.85,wid:1.7,hgt:1.53,top:37,acc:5.2,brake:9,base:2.42,lock:.6,grip:9,turn:8.5,seat:{h:[-.08,.62,.35],g:[.27,.95,.16],f:[.65,.38,.1],lean:-.22,s:.92}},Scorpio:{label:"Big jeep",kind:"car",len:4.46,wid:1.82,hgt:1.98,top:35,acc:4.6,brake:8,base:2.71,lock:.6,grip:7.8,turn:7,seat:{h:[.1,.74,.5],g:[.6,1.08,.16],f:[.95,.45,.1],lean:-.1,s:.95}},Innova:{label:"Seven-seater",kind:"car",car:"Mpv",len:4.6,wid:1.77,hgt:1.74,top:35,acc:4.3,brake:8,base:2.835,lock:.6,grip:7.8,turn:7,seat:{h:[.374,.631,.37],g:[.745,1.061,.165],f:[1.122,.424,.103],lean:-.18,s:.9}},HiAce:{label:"Microbus",kind:"van",car:"Micro2",len:4.75,wid:1.7,hgt:2.2,top:31,acc:3.4,brake:7.4,base:2.57,lock:.6,grip:7,turn:6.4,seat:{h:[1.18,.93,.4],g:[1.69,1.37,.16],f:[2,.58,.1],lean:-.12,s:.92}},AutoRickshaw:{label:"Auto rickshaw",kind:"auto",len:2.7,wid:1.3,hgt:1.75,top:15,acc:3.2,brake:7,base:2,lock:.75,grip:6.8,turn:8,seat:{h:[.12,.68,0],g:[.6,1,.24],f:[.58,.36,.16],lean:.08,s:.88}},TukTuk:{label:"Tuk-tuk",kind:"auto",len:2.75,wid:1.1,hgt:1.8,top:12,acc:2.8,brake:6.5,base:1.82,lock:.78,grip:6.5,turn:8,seat:{h:[.15,.66,0],g:[.62,1,.22],f:[.58,.32,.14],lean:.08,s:.88}},IndianBus:{label:"Bus",kind:"bus",flip:!0,len:11,wid:2.5,hgt:2.95,top:25,acc:2.4,brake:6.5,base:5.41,lock:.72,grip:6,turn:4,seat:{h:[4.42,1.24,.58],g:[4.84,1.45,.21],f:[4.95,.86,.12],lean:.05}},CoachA:{label:"Night coach",kind:"bus",len:12,wid:2.55,hgt:3.65,top:29,acc:2.2,brake:6.5,base:6.2,lock:.7,grip:6,turn:3.6,seat:{h:[4.5,1.36,.67],g:[4.93,1.47,.21],f:[5.05,.98,.12],lean:.05}},Tata2515:{label:"Old truck",kind:"truck",len:8.6,wid:2.5,hgt:3,top:23,acc:2.2,brake:6,base:4.6,lock:.68,grip:5.8,turn:4,seat:{hide:!0}},MidiBus:{label:"Midi bus",kind:"bus",len:7.25,wid:2.27,hgt:2.96,top:24,acc:2.3,brake:6.5,base:3.98,lock:.7,grip:5.8,turn:4.2,seat:{h:[2.28,1.22,.63],g:[2.79,1.54,.2],f:[2.95,.78,.12],lean:.05}},ERick:{label:"E-rickshaw",kind:"auto",tippy:!0,len:3.5,wid:1.24,hgt:2.14,top:7.2,acc:1.9,brake:5.4,base:2.65,lock:.72,grip:6.2,turn:7,seat:{h:[.3,.96,0],g:[.8,1.3,.29],f:[.86,.47,.15],lean:.07},eye:[.35,1.79,0]},ERick2:{label:"E-rickshaw with windscreen",kind:"auto",tippy:!0,len:3.5,wid:1.24,hgt:2.14,top:7.2,acc:1.9,brake:5.4,base:2.65,lock:.72,grip:6.2,turn:7,seat:{h:[.3,.96,0],g:[.8,1.3,.29],f:[.86,.47,.15],lean:.07},eye:[.35,1.79,0]},ERick3:{label:"Terai e-rickshaw",kind:"auto",tippy:!0,len:2.75,wid:1.06,hgt:1.83,top:7.6,acc:2.1,brake:5.6,base:2.14,lock:.74,grip:6.2,turn:7.6,seat:{h:[.24,.74,0],g:[.71,1.09,.28],f:[.78,.33,.14],lean:.07,s:.9},eye:[.33,1.5,0]},ELoadOpen:{label:"Delivery e-rickshaw",kind:"auto",tippy:!0,load:!0,len:3.5,wid:1.3,hgt:2.14,top:7,acc:1.6,brake:5,base:2.65,lock:.72,grip:6,turn:6.6,seat:{h:[.3,.96,0],g:[.8,1.3,.29],f:[.86,.47,.15],lean:.07},eye:[.35,1.79,0]},ELoadBox:{label:"Delivery e-rickshaw, box",kind:"auto",tippy:!0,load:!0,len:3.5,wid:1.3,hgt:2.14,top:7,acc:1.6,brake:5,base:2.65,lock:.72,grip:6,turn:6.6,seat:{h:[.3,.96,0],g:[.8,1.3,.29],f:[.86,.47,.15],lean:.07},eye:[.35,1.79,0]},ELoadCage:{label:"Delivery e-rickshaw, gas cage",kind:"auto",tippy:!0,load:!0,len:3.5,wid:1.3,hgt:2.14,top:7,acc:1.6,brake:5,base:2.65,lock:.72,grip:6,turn:6.6,seat:{h:[.3,.96,0],g:[.8,1.3,.29],f:[.86,.47,.15],lean:.07},eye:[.35,1.79,0]},ELoadTarp:{label:"Delivery e-rickshaw, tarpaulin",kind:"auto",tippy:!0,load:!0,len:3.5,wid:1.3,hgt:2.14,top:7,acc:1.6,brake:5,base:2.65,lock:.72,grip:6,turn:6.6,seat:{h:[.3,.96,0],g:[.8,1.3,.29],f:[.86,.47,.15],lean:.07},eye:[.35,1.79,0]},Tipper:{label:"Tipper truck",kind:"truck",tips:!0,len:7.64,wid:2.5,hgt:3.1,top:22,acc:2.1,brake:6,base:4.6,lock:.66,grip:5.7,turn:4,seat:{h:[2.42,1.62,.62],g:[3,1.93,.2],f:[3.2,1.17,.12],lean:.04}},Tractor:{label:"Tractor and trolley",kind:"tractor",len:3.38,wid:1.82,hgt:2.33,top:8.4,acc:1.9,brake:4.6,base:2.04,lock:.82,grip:5.6,turn:7,seat:{h:[-.8,1.2,0],g:[-.32,1.4,.19],f:[-.22,.74,.25],lean:.05,solo:!0},eye:[-.62,1.94,0]},Scooter2:{label:"Newer scooter",kind:"moto",two:!0,len:1.85,wid:.72,hgt:1.17,top:22,acc:4.9,brake:7.6,base:1.26,lock:.68,grip:9.4,turn:10,seat:{h:[-.22,.83,0],g:[.24,1,.29],f:[.16,.31,.12],lean:.26},eye:[.1,1.57,0]},Heli:{label:"Helicopter",kind:"heli",len:8.2,wid:2.2,hgt:3.1,top:50,acc:5,brake:5,base:2.6,lock:.5,grip:8,turn:5,seat:{h:[.62,1.22,.42],g:[1.04,1.36,.1],f:[1.5,.96,.1],lean:-.06,s:.95},eye:[.86,1.9,.42]},Compact:{label:"Small town car",kind:"car",car:"Compact",len:3.5,wid:1.5,hgt:1.5,top:32,acc:4.2,brake:8,base:2.238,lock:.62,grip:8.2,turn:8.2,seat:{h:[-.03,.57,.32],g:[.341,.914,.16],f:[.71,.39,.1],lean:-.18,s:.9}},Hatch:{label:"Hatchback",kind:"car",car:"Hatch",len:3.86,wid:1.68,hgt:1.49,top:37,acc:5,brake:9,base:2.345,lock:.6,grip:8.9,turn:8.4,seat:{h:[-.04,.58,.35],g:[.325,.963,.16],f:[.7,.44,.1],lean:-.18,s:.9}},Hatch80:{label:"Old hatchback",kind:"car",car:"Hatch80",len:3.62,wid:1.53,hgt:1.41,top:27,acc:3.7,brake:7,base:2.474,lock:.62,grip:7.4,turn:7.8,seat:{h:[-.2,.46,.32],g:[.175,.864,.16],f:[.54,.39,.1],lean:-.18,s:.9}},Sedan:{label:"Saloon",kind:"car",car:"Sedan",len:4.24,wid:1.67,hgt:1.46,top:38,acc:4.8,brake:8.6,base:2.55,lock:.6,grip:8.6,turn:7.8,seat:{h:[-.08,.54,.35],g:[.289,.919,.16],f:[.66,.41,.1],lean:-.18,s:.9}},Wagon:{label:"Estate car",kind:"car",car:"Wagon",len:4.2,wid:1.65,hgt:1.52,top:34,acc:4.2,brake:8,base:2.524,lock:.6,grip:8.1,turn:7.4,seat:{h:[-.09,.58,.35],g:[.281,.935,.16],f:[.65,.4,.1],lean:-.18,s:.9}},OldTaxi:{label:"Old taxi",kind:"car",car:"Sedan",len:4.24,wid:1.67,hgt:1.46,top:31,acc:3.8,brake:7.4,base:2.55,lock:.62,grip:7.6,turn:7.6,seat:{h:[-.08,.54,.35],g:[.289,.919,.16],f:[.66,.41,.1],lean:-.18,s:.9}},WagonTaxi:{label:"Estate taxi",kind:"car",car:"Wagon",len:4.2,wid:1.65,hgt:1.52,top:31,acc:3.8,brake:7.4,base:2.524,lock:.62,grip:7.6,turn:7.2,seat:{h:[-.09,.58,.35],g:[.281,.935,.16],f:[.65,.4,.1],lean:-.18,s:.9}},EHatch:{label:"Electric town car",kind:"car",car:"Compact",len:3.5,wid:1.5,hgt:1.5,top:33,acc:6.2,brake:8.6,base:2.238,lock:.62,grip:8.5,turn:8.6,seat:{h:[-.03,.57,.32],g:[.341,.914,.16],f:[.71,.39,.1],lean:-.18,s:.9}},ECar:{label:"Electric hatchback",kind:"car",car:"Hatch",len:3.86,wid:1.68,hgt:1.49,top:40,acc:7,brake:9.2,base:2.345,lock:.6,grip:9.2,turn:8.6,seat:{h:[-.04,.58,.35],g:[.325,.963,.16],f:[.7,.44,.1],lean:-.18,s:.9}},VanHire:{label:"Hire van",kind:"van",car:"VanHire",len:4.55,wid:1.72,hgt:1.93,top:33,acc:3.8,brake:7.8,base:2.804,lock:.6,grip:7.4,turn:6.6,seat:{h:[.37,.7,.36],g:[.737,1.177,.16],f:[1.11,.47,.1],lean:-.18,s:.9}},SchoolVan:{label:"School van",kind:"van",car:"VanHire",len:4.55,wid:1.72,hgt:1.93,top:28,acc:3.4,brake:7.6,base:2.804,lock:.6,grip:7.2,turn:6.4,seat:{h:[.37,.7,.36],g:[.737,1.177,.16],f:[1.11,.47,.1],lean:-.18,s:.9}},Ambulance:{label:"Ambulance",kind:"van",car:"VanHire",len:4.55,wid:1.72,hgt:1.93,top:37,acc:4.4,brake:8.6,base:2.804,lock:.6,grip:7.8,turn:7,seat:{h:[.37,.7,.36],g:[.737,1.177,.16],f:[1.11,.47,.1],lean:-.18,s:.9}},PoliceVan:{label:"Police van",kind:"van",car:"VanHire",len:4.55,wid:1.72,hgt:1.93,top:36,acc:4.3,brake:8.4,base:2.804,lock:.6,grip:7.8,turn:7,seat:{h:[.37,.7,.36],g:[.737,1.177,.16],f:[1.11,.47,.1],lean:-.18,s:.9}},PickupD:{label:"Double-cab pickup",kind:"car",car:"PickupD",len:5.1,wid:1.79,hgt:1.8,top:33,acc:4.2,brake:7.8,base:3.145,lock:.58,grip:7.5,turn:6.4,seat:{h:[.21,.81,.38],g:[.581,1.235,.16],f:[.95,.58,.1],lean:-.18,s:.9}},Suv:{label:"Family SUV",kind:"car",car:"Suv",len:4.5,wid:1.79,hgt:1.82,top:36,acc:4.7,brake:8.2,base:2.665,lock:.58,grip:7.9,turn:6.9,seat:{h:[-.08,.79,.38],g:[.293,1.222,.16],f:[.66,.56,.1],lean:-.18,s:.9}},Jeep:{label:"Open-country jeep",kind:"car",car:"Jeep",len:3.92,wid:1.72,hgt:1.8,top:31,acc:4.3,brake:7.6,base:2.309,lock:.62,grip:7.3,turn:7.2,seat:{h:[-.57,.82,.36],g:[-.203,1.242,.16],f:[.17,.59,.1],lean:-.18,s:.9}},EMicro:{label:"Electric microbus",kind:"van",car:"EMicro",len:5.45,wid:1.9,hgt:2.3,top:31,acc:5.2,brake:8.2,base:3.22,lock:.62,grip:7.6,turn:6.4,seat:{h:[1,.86,.46],g:[1.33,1.28,.16],f:[1.62,.68,.1],lean:-.12,s:.92}},Hatch2:{label:"City hatchback",kind:"car",car:"Hatch2",len:3.54,wid:1.49,hgt:1.52,top:35,acc:4,brake:8.1,base:2.38,lock:.6,grip:7.7,turn:7.2,seat:{h:[-.49,.63,.31],g:[.02,1,.16],f:[.33,.36,.1],lean:-.18,s:.9}},BusLong:{label:"Long-distance bus",kind:"bus",car:"BusLong",len:11.1,wid:2.5,hgt:3.2,top:26,acc:2.3,brake:6.5,base:5.8,lock:.72,grip:6,turn:4,seat:{h:[4.22,1.32,.71],g:[4.77,1.83,.2],f:[4.95,.96,.12],lean:.03,s:1}},TruckNose:{label:"Painted truck",kind:"truck",car:"TruckNose",len:7.8,wid:2.45,hgt:3.3,top:22,acc:2.1,brake:6,base:4.2,lock:.7,grip:5.7,turn:4.1,seat:{h:[1.42,1.66,.5],g:[1.89,2.07,.2],f:[2.07,1.3,.12],lean:.03,s:1}},HighAmbulance:{label:"High-roof ambulance",kind:"van",car:"VanHigh",len:5.42,wid:1.7,hgt:2.55,top:35,acc:4,brake:8.2,base:3.11,lock:.6,grip:7.2,turn:6.2,seat:{h:[1.52,.93,.4],g:[2.03,1.37,.16],f:[2.34,.58,.1],lean:-.12,s:.92}},JeepPolice:{label:"Police jeep",kind:"car",car:"JeepLong",len:4.2,wid:1.74,hgt:1.95,top:32,acc:4.1,brake:7.6,base:2.68,lock:.6,grip:7.2,turn:6.6,seat:{h:[-.32,.73,.38],g:[.25,1.21,.16],f:[.56,.38,.1],lean:-.12,s:.92}},JeepLong:{label:"Long jeep",kind:"car",car:"JeepLong",len:4.2,wid:1.74,hgt:1.95,top:31,acc:3.9,brake:7.5,base:2.68,lock:.6,grip:7.1,turn:6.6,seat:{h:[-.32,.73,.38],g:[.25,1.21,.16],f:[.56,.38,.1],lean:-.12,s:.92}},Micro2:{label:"Old microbus",kind:"van",car:"Micro2",len:4.75,wid:1.7,hgt:2.2,top:31,acc:3.4,brake:7.4,base:2.57,lock:.6,grip:7,turn:6.4,seat:{h:[1.18,.93,.4],g:[1.69,1.37,.16],f:[2,.58,.1],lean:-.12,s:.92}},PickupS:{label:"Farm pickup",kind:"car",car:"PickupS",len:5.05,wid:1.74,hgt:1.95,top:32,acc:3.8,brake:7.4,base:3.05,lock:.6,grip:7.2,turn:6.3,seat:{h:[.56,.73,.38],g:[1.13,1.21,.16],f:[1.44,.38,.1],lean:-.12,s:.92}},SchoolBus:{label:"School bus",kind:"bus",car:"SchoolBus",len:8.2,wid:2.3,hgt:2.95,top:22,acc:2.4,brake:6.8,base:4.14,lock:.7,grip:6.2,turn:4.5,seat:{h:[2.8,1.46,.58],g:[3.27,1.44,.2],f:[3.45,1,.12],lean:.03}},Coach:{label:"Long-distance coach",kind:"bus",car:"Coach",len:12,wid:2.55,hgt:3.62,top:28,acc:2.2,brake:6.6,base:5.94,lock:.7,grip:6,turn:3.6,seat:{h:[4.26,1.5,.62],g:[4.680000000000001,1.54,.21],f:[4.8,1.08,.12],lean:.03}}},fs={bike:[3.2,.35,0,.004,.7,.03,1.15],scooter:[2.4,.3,0,.007,1,.05,1.05],Pulsar135:[2.1,.35,0,.009,.85,.06,1],TVS_Apache:[2.4,.4,0,.011,.75,.05,1.08],FZ16:[2.2,.42,0,.009,.7,.05,1.02],RX100:[2.6,.25,0,.012,1.15,.06,1.1],Maruti800:[2,.26,.0125,.0055,1.35,.08,1.1],WagonR:[1.7,.32,.0145,.005,1,.08,.95],Swift:[2.3,.45,.0065,.0036,.7,.06,1.2],Scorpio:[1.2,.24,.0165,.0065,.8,.12,.8],Innova:[1.35,.36,.0115,.0052,.65,.1,.85],HiAce:[1.5,.34,.0125,.0046,.9,.09,.72],AutoRickshaw:[2.5,.2,.017,.006,1.6,.07,1.1],TukTuk:[2.2,.22,.0185,.0055,1.4,.07,1.05],IndianBus:[1,.3,.0095,.005,.75,.12,.5],CoachA:[.9,.36,.0085,.0045,.6,.12,.48],Tata2515:[1.45,.2,.0075,.0045,1.3,.09,.45],ERick:[2.2,.2,.02,.006,1.5,.07,1.05],ERick2:[2.2,.2,.02,.006,1.5,.07,1.05],ERick3:[2.2,.2,.02,.006,1.5,.07,1.1],ELoadOpen:[2.1,.19,.02,.006,1.5,.07,.95],ELoadBox:[2.1,.19,.02,.006,1.5,.07,.95],ELoadCage:[2.1,.19,.02,.006,1.5,.07,.95],ELoadTarp:[2.1,.19,.02,.006,1.5,.07,.95],MidiBus:[1.5,.24,.0075,.0045,1.25,.09,.5],Tipper:[1.4,.22,.0075,.0045,1.25,.09,.46],Tractor:[1.9,.16,.006,.004,1.7,.06,.6],Scooter2:[2.3,.34,0,.007,.95,.05,1.05],Compact:[2,.33,.0115,.005,1.05,.08,1.05],Hatch:[2.1,.42,.0075,.004,.75,.07,1.12],Hatch80:[1.9,.24,.014,.006,1.4,.09,1],Sedan:[1.7,.38,.0085,.0045,.7,.08,1],Wagon:[1.6,.33,.0105,.005,.8,.09,.92],OldTaxi:[1.5,.24,.0135,.0062,1.15,.1,.9],WagonTaxi:[1.45,.25,.0135,.006,1.15,.1,.88],EHatch:[1.9,.42,.0085,.0042,.85,.07,1.12],ECar:[1.9,.48,.006,.0036,.65,.06,1.15],VanHire:[1.5,.33,.0125,.005,.85,.09,.8],SchoolVan:[1.45,.32,.013,.005,.9,.09,.78],Ambulance:[1.6,.38,.0115,.005,.8,.09,.85],PoliceVan:[1.6,.37,.0115,.005,.8,.09,.85],PickupD:[1.6,.24,.0145,.0062,1.15,.11,.78],Suv:[1.35,.3,.0145,.0058,.75,.11,.84],Jeep:[1.7,.22,.016,.006,1.25,.12,.86],EMicro:[1.5,.38,.0095,.0042,.7,.08,.8],Hatch2:[1.9,.34,.0112,.005,.95,.08,1.04],BusLong:[1.05,.28,.01,.005,.9,.12,.5],TruckNose:[1.4,.2,.008,.0046,1.35,.1,.44],HighAmbulance:[1.4,.33,.0125,.005,.95,.09,.78],JeepPolice:[1.6,.23,.015,.006,1.2,.11,.82],JeepLong:[1.55,.22,.0155,.0062,1.25,.12,.8],Micro2:[1.35,.27,.0135,.0055,1.05,.1,.74],PickupS:[1.5,.22,.0155,.0064,1.25,.12,.76],SchoolBus:[1.25,.3,.0115,.0055,1.05,.12,.58],Coach:[.85,.34,.0085,.0045,.6,.13,.46]};for(let s in N){let[t,e,i,n,r,a,o]=fs[s]||[1.8,.35,.01,.007,1,.08,1],l=t*6.283;N[s].feel={k:l*l,c:2*e*l,roll:i,dive:n,bump:r,travel:a,quick:o}}var us={bike:18,scooter:105,Pulsar135:125,TVS_Apache:140,FZ16:138,RX100:105,Maruti800:750,WagonR:980,Swift:1080,Scorpio:2050,Innova:1850,HiAce:2300,AutoRickshaw:430,TukTuk:480,IndianBus:11500,Heli:2200,CoachA:14500,Tata2515:14e3,ERick:470,ERick2:490,ERick3:430,ELoadOpen:620,ELoadBox:620,ELoadCage:620,ELoadTarp:620,MidiBus:6200,Tipper:13e3,Tractor:2900,Scooter2:112,Compact:860,Hatch:1080,Hatch80:820,Sedan:1190,Wagon:1240,OldTaxi:1170,WagonTaxi:1230,EHatch:1120,ECar:1420,VanHire:1780,SchoolVan:1820,Ambulance:1900,PoliceVan:1880,PickupD:1980,Suv:1880,Jeep:1650,EMicro:2650,Hatch2:820,BusLong:11200,TruckNose:9200,HighAmbulance:2450,JeepPolice:1720,JeepLong:1690,Micro2:1950,PickupS:1750,SchoolBus:6400,Coach:14500};for(let s in N)N[s].mass=us[s];for(let s in N)N[s].plain=N[s].label,N[s].label=Vn(s)||N[s].label;Object.defineProperty(N,"Trolley",{enumerable:!1,value:{label:"Trolley",kind:"trailer",len:3.62,wid:1.94,hgt:1.7,top:8.4,acc:1,brake:4,base:1.2,lock:0,grip:5,turn:1,mass:1100,seat:{hide:!0},feel:N.Tata2515.feel}});var s1=1;var r1=3;var zi=0,Di=1,Ni=2,Ui=3,Fi=4,Bi=5,Oi=6,Hi=7,a1=0,o1=1,l1=2;var tn=1,en=2,nn=3,sn=4,rn=5,an=6,on=7;var ln=300;var c1=302;var Oe=1e3,oe=1001,Gi=1002,Vi=1003;var Ft=1006;var Jt=1008;var si=1009;var pe=1023;var ce=2300,He=2301,Fe=2302,Wi=2303,qi=2400,Xi=2401,Yi=2402;var ri="",Q="srgb",Zi="srgb-linear",ji="linear",Be="srgb";var le=2e3,Ki=2001;var ds={Int8Array,Uint8Array,Uint8ClampedArray,Int16Array,Uint16Array,Int32Array,Uint32Array,Float32Array,Float64Array};typeof Float16Array<"u"&&(ds.Float16Array=Float16Array);function ps(s){return ArrayBuffer.isView(s)&&!(s instanceof DataView)}function Ji(s){return document.createElementNS("http://www.w3.org/1999/xhtml",s)}var Wn={},Ge=null;function h1(s){let t=s[0];if(typeof t=="string"&&t.startsWith("TSL:")){let e=s[1];e&&e.isStackTrace?s[0]+=" "+e.getLocation():s[1]='Stack trace not available. Enable "THREE.Node.captureStackTrace" to capture stack traces.'}return s}function J(...s){s=h1(s);let t="THREE."+s.shift();if(Ge)Ge("warn",t,...s);else{let e=s[0];e&&e.isStackTrace?console.warn(e.getError(t)):console.warn(t,...s)}}function V(...s){s=h1(s);let t="THREE."+s.shift();if(Ge)Ge("error",t,...s);else{let e=s[0];e&&e.isStackTrace?console.error(e.getError(t)):console.error(t,...s)}}function Tt(...s){let t=s.join(" ");t in Wn||(Wn[t]=!0,J(...s))}var ms={[zi]:zi,[Ni]:Oi,[Fi]:Fi,[Ui]:Bi,[Di]:Di,[Oi]:Ni,[Hi]:Hi,[Bi]:Ui},he=class{addEventListener(t,e){this._listeners===void 0&&(this._listeners={});let i=this._listeners;i[t]===void 0&&(i[t]=[]),i[t].indexOf(e)===-1&&i[t].push(e)}hasEventListener(t,e){let i=this._listeners;return i===void 0?!1:i[t]!==void 0&&i[t].indexOf(e)!==-1}removeEventListener(t,e){let i=this._listeners;if(i===void 0)return;let n=i[t];if(n!==void 0){let r=n.indexOf(e);r!==-1&&n.splice(r,1)}}dispatchEvent(t){let e=this._listeners;if(e===void 0)return;let i=e[t.type];if(i!==void 0){t.target=this;let n=i.slice(0);for(let r=0,a=n.length;r<a;r++)n[r].call(this,t);t.target=null}}},j=["00","01","02","03","04","05","06","07","08","09","0a","0b","0c","0d","0e","0f","10","11","12","13","14","15","16","17","18","19","1a","1b","1c","1d","1e","1f","20","21","22","23","24","25","26","27","28","29","2a","2b","2c","2d","2e","2f","30","31","32","33","34","35","36","37","38","39","3a","3b","3c","3d","3e","3f","40","41","42","43","44","45","46","47","48","49","4a","4b","4c","4d","4e","4f","50","51","52","53","54","55","56","57","58","59","5a","5b","5c","5d","5e","5f","60","61","62","63","64","65","66","67","68","69","6a","6b","6c","6d","6e","6f","70","71","72","73","74","75","76","77","78","79","7a","7b","7c","7d","7e","7f","80","81","82","83","84","85","86","87","88","89","8a","8b","8c","8d","8e","8f","90","91","92","93","94","95","96","97","98","99","9a","9b","9c","9d","9e","9f","a0","a1","a2","a3","a4","a5","a6","a7","a8","a9","aa","ab","ac","ad","ae","af","b0","b1","b2","b3","b4","b5","b6","b7","b8","b9","ba","bb","bc","bd","be","bf","c0","c1","c2","c3","c4","c5","c6","c7","c8","c9","ca","cb","cc","cd","ce","cf","d0","d1","d2","d3","d4","d5","d6","d7","d8","d9","da","db","dc","dd","de","df","e0","e1","e2","e3","e4","e5","e6","e7","e8","e9","ea","eb","ec","ed","ee","ef","f0","f1","f2","f3","f4","f5","f6","f7","f8","f9","fa","fb","fc","fd","fe","ff"];var J0=Math.PI/180,gs=180/Math.PI;function cn(){let s=Math.random()*4294967295|0,t=Math.random()*4294967295|0,e=Math.random()*4294967295|0,i=Math.random()*4294967295|0;return(j[s&255]+j[s>>8&255]+j[s>>16&255]+j[s>>24&255]+"-"+j[t&255]+j[t>>8&255]+"-"+j[t>>16&15|64]+j[t>>24&255]+"-"+j[e&63|128]+j[e>>8&255]+"-"+j[e>>16&255]+j[e>>24&255]+j[i&255]+j[i>>8&255]+j[i>>16&255]+j[i>>24&255]).toLowerCase()}function R(s,t,e){return Math.max(t,Math.min(e,s))}function xs(s,t){return(s%t+t)%t}function _i(s,t,e){return(1-e)*s+e*t}var un=class un{constructor(t=0,e=0){this.x=t,this.y=e}get width(){return this.x}set width(t){this.x=t}get height(){return this.y}set height(t){this.y=t}set(t,e){return this.x=t,this.y=e,this}setScalar(t){return this.x=t,this.y=t,this}setX(t){return this.x=t,this}setY(t){return this.y=t,this}setComponent(t,e){switch(t){case 0:this.x=e;break;case 1:this.y=e;break;default:throw new Error("THREE.Vector2: index is out of range: "+t)}return this}getComponent(t){switch(t){case 0:return this.x;case 1:return this.y;default:throw new Error("THREE.Vector2: index is out of range: "+t)}}clone(){return new this.constructor(this.x,this.y)}copy(t){return this.x=t.x,this.y=t.y,this}add(t){return this.x+=t.x,this.y+=t.y,this}addScalar(t){return this.x+=t,this.y+=t,this}addVectors(t,e){return this.x=t.x+e.x,this.y=t.y+e.y,this}addScaledVector(t,e){return this.x+=t.x*e,this.y+=t.y*e,this}sub(t){return this.x-=t.x,this.y-=t.y,this}subScalar(t){return this.x-=t,this.y-=t,this}subVectors(t,e){return this.x=t.x-e.x,this.y=t.y-e.y,this}multiply(t){return this.x*=t.x,this.y*=t.y,this}multiplyScalar(t){return this.x*=t,this.y*=t,this}divide(t){return this.x/=t.x,this.y/=t.y,this}divideScalar(t){return this.multiplyScalar(1/t)}applyMatrix3(t){let e=this.x,i=this.y,n=t.elements;return this.x=n[0]*e+n[3]*i+n[6],this.y=n[1]*e+n[4]*i+n[7],this}min(t){return this.x=Math.min(this.x,t.x),this.y=Math.min(this.y,t.y),this}max(t){return this.x=Math.max(this.x,t.x),this.y=Math.max(this.y,t.y),this}clamp(t,e){return this.x=R(this.x,t.x,e.x),this.y=R(this.y,t.y,e.y),this}clampScalar(t,e){return this.x=R(this.x,t,e),this.y=R(this.y,t,e),this}clampLength(t,e){let i=this.length();return this.divideScalar(i||1).multiplyScalar(R(i,t,e))}floor(){return this.x=Math.floor(this.x),this.y=Math.floor(this.y),this}ceil(){return this.x=Math.ceil(this.x),this.y=Math.ceil(this.y),this}round(){return this.x=Math.round(this.x),this.y=Math.round(this.y),this}roundToZero(){return this.x=Math.trunc(this.x),this.y=Math.trunc(this.y),this}negate(){return this.x=-this.x,this.y=-this.y,this}dot(t){return this.x*t.x+this.y*t.y}cross(t){return this.x*t.y-this.y*t.x}lengthSq(){return this.x*this.x+this.y*this.y}length(){return Math.sqrt(this.x*this.x+this.y*this.y)}manhattanLength(){return Math.abs(this.x)+Math.abs(this.y)}normalize(){return this.divideScalar(this.length()||1)}angle(){return Math.atan2(-this.y,-this.x)+Math.PI}angleTo(t){let e=Math.sqrt(this.lengthSq()*t.lengthSq());if(e===0)return Math.PI/2;let i=this.dot(t)/e;return Math.acos(R(i,-1,1))}distanceTo(t){return Math.sqrt(this.distanceToSquared(t))}distanceToSquared(t){let e=this.x-t.x,i=this.y-t.y;return e*e+i*i}manhattanDistanceTo(t){return Math.abs(this.x-t.x)+Math.abs(this.y-t.y)}setLength(t){return this.normalize().multiplyScalar(t)}lerp(t,e){return this.x+=(t.x-this.x)*e,this.y+=(t.y-this.y)*e,this}lerpVectors(t,e,i){return this.x=t.x+(e.x-t.x)*i,this.y=t.y+(e.y-t.y)*i,this}equals(t){return t.x===this.x&&t.y===this.y}fromArray(t,e=0){return this.x=t[e],this.y=t[e+1],this}toArray(t=[],e=0){return t[e]=this.x,t[e+1]=this.y,t}fromBufferAttribute(t,e){return this.x=t.getX(e),this.y=t.getY(e),this}rotateAround(t,e){let i=Math.cos(e),n=Math.sin(e),r=this.x-t.x,a=this.y-t.y;return this.x=r*i-a*n+t.x,this.y=r*n+a*i+t.y,this}random(){return this.x=Math.random(),this.y=Math.random(),this}*[Symbol.iterator](){yield this.x,yield this.y}};un.prototype.isVector2=!0;var st=un,rt=class{constructor(t=0,e=0,i=0,n=1){this.isQuaternion=!0,this._x=t,this._y=e,this._z=i,this._w=n}static slerpFlat(t,e,i,n,r,a,o){let l=i[n+0],c=i[n+1],h=i[n+2],f=i[n+3],u=r[a+0],d=r[a+1],p=r[a+2],m=r[a+3];if(f!==m||l!==u||c!==d||h!==p){let x=l*u+c*d+h*p+f*m;x<0&&(u=-u,d=-d,p=-p,m=-m,x=-x);let g=1-o;if(x<.9995){let v=Math.acos(x),w=Math.sin(v);g=Math.sin(g*v)/w,o=Math.sin(o*v)/w,l=l*g+u*o,c=c*g+d*o,h=h*g+p*o,f=f*g+m*o}else{l=l*g+u*o,c=c*g+d*o,h=h*g+p*o,f=f*g+m*o;let v=1/Math.sqrt(l*l+c*c+h*h+f*f);l*=v,c*=v,h*=v,f*=v}}t[e]=l,t[e+1]=c,t[e+2]=h,t[e+3]=f}static multiplyQuaternionsFlat(t,e,i,n,r,a){let o=i[n],l=i[n+1],c=i[n+2],h=i[n+3],f=r[a],u=r[a+1],d=r[a+2],p=r[a+3];return t[e]=o*p+h*f+l*d-c*u,t[e+1]=l*p+h*u+c*f-o*d,t[e+2]=c*p+h*d+o*u-l*f,t[e+3]=h*p-o*f-l*u-c*d,t}get x(){return this._x}set x(t){this._x=t,this._onChangeCallback()}get y(){return this._y}set y(t){this._y=t,this._onChangeCallback()}get z(){return this._z}set z(t){this._z=t,this._onChangeCallback()}get w(){return this._w}set w(t){this._w=t,this._onChangeCallback()}set(t,e,i,n){return this._x=t,this._y=e,this._z=i,this._w=n,this._onChangeCallback(),this}clone(){return new this.constructor(this._x,this._y,this._z,this._w)}copy(t){return this._x=t.x,this._y=t.y,this._z=t.z,this._w=t.w,this._onChangeCallback(),this}setFromEuler(t,e=!0){let i=t._x,n=t._y,r=t._z,a=t._order,o=Math.cos,l=Math.sin,c=o(i/2),h=o(n/2),f=o(r/2),u=l(i/2),d=l(n/2),p=l(r/2);switch(a){case"XYZ":this._x=u*h*f+c*d*p,this._y=c*d*f-u*h*p,this._z=c*h*p+u*d*f,this._w=c*h*f-u*d*p;break;case"YXZ":this._x=u*h*f+c*d*p,this._y=c*d*f-u*h*p,this._z=c*h*p-u*d*f,this._w=c*h*f+u*d*p;break;case"ZXY":this._x=u*h*f-c*d*p,this._y=c*d*f+u*h*p,this._z=c*h*p+u*d*f,this._w=c*h*f-u*d*p;break;case"ZYX":this._x=u*h*f-c*d*p,this._y=c*d*f+u*h*p,this._z=c*h*p-u*d*f,this._w=c*h*f+u*d*p;break;case"YZX":this._x=u*h*f+c*d*p,this._y=c*d*f+u*h*p,this._z=c*h*p-u*d*f,this._w=c*h*f-u*d*p;break;case"XZY":this._x=u*h*f-c*d*p,this._y=c*d*f-u*h*p,this._z=c*h*p+u*d*f,this._w=c*h*f+u*d*p;break;default:J("Quaternion: .setFromEuler() encountered an unknown order: "+a)}return e===!0&&this._onChangeCallback(),this}setFromAxisAngle(t,e){let i=e/2,n=Math.sin(i);return this._x=t.x*n,this._y=t.y*n,this._z=t.z*n,this._w=Math.cos(i),this._onChangeCallback(),this}setFromRotationMatrix(t){let e=t.elements,i=e[0],n=e[4],r=e[8],a=e[1],o=e[5],l=e[9],c=e[2],h=e[6],f=e[10],u=i+o+f;if(u>0){let d=.5/Math.sqrt(u+1);this._w=.25/d,this._x=(h-l)*d,this._y=(r-c)*d,this._z=(a-n)*d}else if(i>o&&i>f){let d=2*Math.sqrt(1+i-o-f);this._w=(h-l)/d,this._x=.25*d,this._y=(n+a)/d,this._z=(r+c)/d}else if(o>f){let d=2*Math.sqrt(1+o-i-f);this._w=(r-c)/d,this._x=(n+a)/d,this._y=.25*d,this._z=(l+h)/d}else{let d=2*Math.sqrt(1+f-i-o);this._w=(a-n)/d,this._x=(r+c)/d,this._y=(l+h)/d,this._z=.25*d}return this._onChangeCallback(),this}setFromUnitVectors(t,e){let i=t.dot(e)+1;return i<1e-8?(i=0,Math.abs(t.x)>Math.abs(t.z)?(this._x=-t.y,this._y=t.x,this._z=0,this._w=i):(this._x=0,this._y=-t.z,this._z=t.y,this._w=i)):(this._x=t.y*e.z-t.z*e.y,this._y=t.z*e.x-t.x*e.z,this._z=t.x*e.y-t.y*e.x,this._w=i),this.normalize()}angleTo(t){return 2*Math.acos(Math.abs(R(this.dot(t),-1,1)))}rotateTowards(t,e){let i=this.angleTo(t);if(i===0)return this;let n=Math.min(1,e/i);return this.slerp(t,n),this}identity(){return this.set(0,0,0,1)}invert(){return this.conjugate()}conjugate(){return this._x*=-1,this._y*=-1,this._z*=-1,this._onChangeCallback(),this}dot(t){return this._x*t._x+this._y*t._y+this._z*t._z+this._w*t._w}lengthSq(){return this._x*this._x+this._y*this._y+this._z*this._z+this._w*this._w}length(){return Math.sqrt(this._x*this._x+this._y*this._y+this._z*this._z+this._w*this._w)}normalize(){let t=this.length();return t===0?(this._x=0,this._y=0,this._z=0,this._w=1):(t=1/t,this._x=this._x*t,this._y=this._y*t,this._z=this._z*t,this._w=this._w*t),this._onChangeCallback(),this}multiply(t){return this.multiplyQuaternions(this,t)}premultiply(t){return this.multiplyQuaternions(t,this)}multiplyQuaternions(t,e){let i=t._x,n=t._y,r=t._z,a=t._w,o=e._x,l=e._y,c=e._z,h=e._w;return this._x=i*h+a*o+n*c-r*l,this._y=n*h+a*l+r*o-i*c,this._z=r*h+a*c+i*l-n*o,this._w=a*h-i*o-n*l-r*c,this._onChangeCallback(),this}slerp(t,e){let i=t._x,n=t._y,r=t._z,a=t._w,o=this.dot(t);o<0&&(i=-i,n=-n,r=-r,a=-a,o=-o);let l=1-e;if(o<.9995){let c=Math.acos(o),h=Math.sin(c);l=Math.sin(l*c)/h,e=Math.sin(e*c)/h,this._x=this._x*l+i*e,this._y=this._y*l+n*e,this._z=this._z*l+r*e,this._w=this._w*l+a*e,this._onChangeCallback()}else this._x=this._x*l+i*e,this._y=this._y*l+n*e,this._z=this._z*l+r*e,this._w=this._w*l+a*e,this.normalize();return this}slerpQuaternions(t,e,i){return this.copy(t).slerp(e,i)}random(){let t=2*Math.PI*Math.random(),e=2*Math.PI*Math.random(),i=Math.random(),n=Math.sqrt(1-i),r=Math.sqrt(i);return this.set(n*Math.sin(t),n*Math.cos(t),r*Math.sin(e),r*Math.cos(e))}equals(t){return t._x===this._x&&t._y===this._y&&t._z===this._z&&t._w===this._w}fromArray(t,e=0){return this._x=t[e],this._y=t[e+1],this._z=t[e+2],this._w=t[e+3],this._onChangeCallback(),this}toArray(t=[],e=0){return t[e]=this._x,t[e+1]=this._y,t[e+2]=this._z,t[e+3]=this._w,t}fromBufferAttribute(t,e){return this._x=t.getX(e),this._y=t.getY(e),this._z=t.getZ(e),this._w=t.getW(e),this._onChangeCallback(),this}toJSON(){return this.toArray()}_onChange(t){return this._onChangeCallback=t,this}_onChangeCallback(){}*[Symbol.iterator](){yield this._x,yield this._y,yield this._z,yield this._w}},dn=class dn{constructor(t=0,e=0,i=0){this.x=t,this.y=e,this.z=i}set(t,e,i){return i===void 0&&(i=this.z),this.x=t,this.y=e,this.z=i,this}setScalar(t){return this.x=t,this.y=t,this.z=t,this}setX(t){return this.x=t,this}setY(t){return this.y=t,this}setZ(t){return this.z=t,this}setComponent(t,e){switch(t){case 0:this.x=e;break;case 1:this.y=e;break;case 2:this.z=e;break;default:throw new Error("THREE.Vector3: index is out of range: "+t)}return this}getComponent(t){switch(t){case 0:return this.x;case 1:return this.y;case 2:return this.z;default:throw new Error("THREE.Vector3: index is out of range: "+t)}}clone(){return new this.constructor(this.x,this.y,this.z)}copy(t){return this.x=t.x,this.y=t.y,this.z=t.z,this}add(t){return this.x+=t.x,this.y+=t.y,this.z+=t.z,this}addScalar(t){return this.x+=t,this.y+=t,this.z+=t,this}addVectors(t,e){return this.x=t.x+e.x,this.y=t.y+e.y,this.z=t.z+e.z,this}addScaledVector(t,e){return this.x+=t.x*e,this.y+=t.y*e,this.z+=t.z*e,this}sub(t){return this.x-=t.x,this.y-=t.y,this.z-=t.z,this}subScalar(t){return this.x-=t,this.y-=t,this.z-=t,this}subVectors(t,e){return this.x=t.x-e.x,this.y=t.y-e.y,this.z=t.z-e.z,this}multiply(t){return this.x*=t.x,this.y*=t.y,this.z*=t.z,this}multiplyScalar(t){return this.x*=t,this.y*=t,this.z*=t,this}multiplyVectors(t,e){return this.x=t.x*e.x,this.y=t.y*e.y,this.z=t.z*e.z,this}applyEuler(t){return this.applyQuaternion(qn.setFromEuler(t))}applyAxisAngle(t,e){return this.applyQuaternion(qn.setFromAxisAngle(t,e))}applyMatrix3(t){let e=this.x,i=this.y,n=this.z,r=t.elements;return this.x=r[0]*e+r[3]*i+r[6]*n,this.y=r[1]*e+r[4]*i+r[7]*n,this.z=r[2]*e+r[5]*i+r[8]*n,this}applyNormalMatrix(t){return this.applyMatrix3(t).normalize()}applyMatrix4(t){let e=this.x,i=this.y,n=this.z,r=t.elements,a=1/(r[3]*e+r[7]*i+r[11]*n+r[15]);return this.x=(r[0]*e+r[4]*i+r[8]*n+r[12])*a,this.y=(r[1]*e+r[5]*i+r[9]*n+r[13])*a,this.z=(r[2]*e+r[6]*i+r[10]*n+r[14])*a,this}applyQuaternion(t){let e=this.x,i=this.y,n=this.z,r=t.x,a=t.y,o=t.z,l=t.w,c=2*(a*n-o*i),h=2*(o*e-r*n),f=2*(r*i-a*e);return this.x=e+l*c+a*f-o*h,this.y=i+l*h+o*c-r*f,this.z=n+l*f+r*h-a*c,this}project(t){return this.applyMatrix4(t.matrixWorldInverse).applyMatrix4(t.projectionMatrix)}unproject(t){return this.applyMatrix4(t.projectionMatrixInverse).applyMatrix4(t.matrixWorld)}transformDirection(t){let e=this.x,i=this.y,n=this.z,r=t.elements;return this.x=r[0]*e+r[4]*i+r[8]*n,this.y=r[1]*e+r[5]*i+r[9]*n,this.z=r[2]*e+r[6]*i+r[10]*n,this.normalize()}divide(t){return this.x/=t.x,this.y/=t.y,this.z/=t.z,this}divideScalar(t){return this.multiplyScalar(1/t)}min(t){return this.x=Math.min(this.x,t.x),this.y=Math.min(this.y,t.y),this.z=Math.min(this.z,t.z),this}max(t){return this.x=Math.max(this.x,t.x),this.y=Math.max(this.y,t.y),this.z=Math.max(this.z,t.z),this}clamp(t,e){return this.x=R(this.x,t.x,e.x),this.y=R(this.y,t.y,e.y),this.z=R(this.z,t.z,e.z),this}clampScalar(t,e){return this.x=R(this.x,t,e),this.y=R(this.y,t,e),this.z=R(this.z,t,e),this}clampLength(t,e){let i=this.length();return this.divideScalar(i||1).multiplyScalar(R(i,t,e))}floor(){return this.x=Math.floor(this.x),this.y=Math.floor(this.y),this.z=Math.floor(this.z),this}ceil(){return this.x=Math.ceil(this.x),this.y=Math.ceil(this.y),this.z=Math.ceil(this.z),this}round(){return this.x=Math.round(this.x),this.y=Math.round(this.y),this.z=Math.round(this.z),this}roundToZero(){return this.x=Math.trunc(this.x),this.y=Math.trunc(this.y),this.z=Math.trunc(this.z),this}negate(){return this.x=-this.x,this.y=-this.y,this.z=-this.z,this}dot(t){return this.x*t.x+this.y*t.y+this.z*t.z}lengthSq(){return this.x*this.x+this.y*this.y+this.z*this.z}length(){return Math.sqrt(this.x*this.x+this.y*this.y+this.z*this.z)}manhattanLength(){return Math.abs(this.x)+Math.abs(this.y)+Math.abs(this.z)}normalize(){return this.divideScalar(this.length()||1)}setLength(t){return this.normalize().multiplyScalar(t)}lerp(t,e){return this.x+=(t.x-this.x)*e,this.y+=(t.y-this.y)*e,this.z+=(t.z-this.z)*e,this}lerpVectors(t,e,i){return this.x=t.x+(e.x-t.x)*i,this.y=t.y+(e.y-t.y)*i,this.z=t.z+(e.z-t.z)*i,this}cross(t){return this.crossVectors(this,t)}crossVectors(t,e){let i=t.x,n=t.y,r=t.z,a=e.x,o=e.y,l=e.z;return this.x=n*l-r*o,this.y=r*a-i*l,this.z=i*o-n*a,this}projectOnVector(t){let e=t.lengthSq();if(e===0)return this.set(0,0,0);let i=t.dot(this)/e;return this.copy(t).multiplyScalar(i)}projectOnPlane(t){return Si.copy(this).projectOnVector(t),this.sub(Si)}reflect(t){return this.sub(Si.copy(t).multiplyScalar(2*this.dot(t)))}angleTo(t){let e=Math.sqrt(this.lengthSq()*t.lengthSq());if(e===0)return Math.PI/2;let i=this.dot(t)/e;return Math.acos(R(i,-1,1))}distanceTo(t){return Math.sqrt(this.distanceToSquared(t))}distanceToSquared(t){let e=this.x-t.x,i=this.y-t.y,n=this.z-t.z;return e*e+i*i+n*n}manhattanDistanceTo(t){return Math.abs(this.x-t.x)+Math.abs(this.y-t.y)+Math.abs(this.z-t.z)}setFromSpherical(t){return this.setFromSphericalCoords(t.radius,t.phi,t.theta)}setFromSphericalCoords(t,e,i){let n=Math.sin(e)*t;return this.x=n*Math.sin(i),this.y=Math.cos(e)*t,this.z=n*Math.cos(i),this}setFromCylindrical(t){return this.setFromCylindricalCoords(t.radius,t.theta,t.y)}setFromCylindricalCoords(t,e,i){return this.x=t*Math.sin(e),this.y=i,this.z=t*Math.cos(e),this}setFromMatrixPosition(t){let e=t.elements;return this.x=e[12],this.y=e[13],this.z=e[14],this}setFromMatrixScale(t){let e=this.setFromMatrixColumn(t,0).length(),i=this.setFromMatrixColumn(t,1).length(),n=this.setFromMatrixColumn(t,2).length();return this.x=e,this.y=i,this.z=n,this}setFromMatrixColumn(t,e){return this.fromArray(t.elements,e*4)}setFromMatrix3Column(t,e){return this.fromArray(t.elements,e*3)}setFromEuler(t){return this.x=t._x,this.y=t._y,this.z=t._z,this}setFromColor(t){return this.x=t.r,this.y=t.g,this.z=t.b,this}equals(t){return t.x===this.x&&t.y===this.y&&t.z===this.z}fromArray(t,e=0){return this.x=t[e],this.y=t[e+1],this.z=t[e+2],this}toArray(t=[],e=0){return t[e]=this.x,t[e+1]=this.y,t[e+2]=this.z,t}fromBufferAttribute(t,e){return this.x=t.getX(e),this.y=t.getY(e),this.z=t.getZ(e),this}random(){return this.x=Math.random(),this.y=Math.random(),this.z=Math.random(),this}randomDirection(){let t=Math.random()*Math.PI*2,e=Math.random()*2-1,i=Math.sqrt(1-e*e);return this.x=i*Math.cos(t),this.y=e,this.z=i*Math.sin(t),this}*[Symbol.iterator](){yield this.x,yield this.y,yield this.z}};dn.prototype.isVector3=!0;var _=dn,Si=new _,qn=new rt,pn=class pn{constructor(t,e,i,n,r,a,o,l,c){this.elements=[1,0,0,0,1,0,0,0,1],t!==void 0&&this.set(t,e,i,n,r,a,o,l,c)}set(t,e,i,n,r,a,o,l,c){let h=this.elements;return h[0]=t,h[1]=n,h[2]=o,h[3]=e,h[4]=r,h[5]=l,h[6]=i,h[7]=a,h[8]=c,this}identity(){return this.set(1,0,0,0,1,0,0,0,1),this}copy(t){let e=this.elements,i=t.elements;return e[0]=i[0],e[1]=i[1],e[2]=i[2],e[3]=i[3],e[4]=i[4],e[5]=i[5],e[6]=i[6],e[7]=i[7],e[8]=i[8],this}extractBasis(t,e,i){return t.setFromMatrix3Column(this,0),e.setFromMatrix3Column(this,1),i.setFromMatrix3Column(this,2),this}setFromMatrix4(t){let e=t.elements;return this.set(e[0],e[4],e[8],e[1],e[5],e[9],e[2],e[6],e[10]),this}multiply(t){return this.multiplyMatrices(this,t)}premultiply(t){return this.multiplyMatrices(t,this)}multiplyMatrices(t,e){let i=t.elements,n=e.elements,r=this.elements,a=i[0],o=i[3],l=i[6],c=i[1],h=i[4],f=i[7],u=i[2],d=i[5],p=i[8],m=n[0],x=n[3],g=n[6],v=n[1],w=n[4],M=n[7],S=n[2],b=n[5],E=n[8];return r[0]=a*m+o*v+l*S,r[3]=a*x+o*w+l*b,r[6]=a*g+o*M+l*E,r[1]=c*m+h*v+f*S,r[4]=c*x+h*w+f*b,r[7]=c*g+h*M+f*E,r[2]=u*m+d*v+p*S,r[5]=u*x+d*w+p*b,r[8]=u*g+d*M+p*E,this}multiplyScalar(t){let e=this.elements;return e[0]*=t,e[3]*=t,e[6]*=t,e[1]*=t,e[4]*=t,e[7]*=t,e[2]*=t,e[5]*=t,e[8]*=t,this}determinant(){let t=this.elements,e=t[0],i=t[1],n=t[2],r=t[3],a=t[4],o=t[5],l=t[6],c=t[7],h=t[8];return e*a*h-e*o*c-i*r*h+i*o*l+n*r*c-n*a*l}invert(){let t=this.elements,e=t[0],i=t[1],n=t[2],r=t[3],a=t[4],o=t[5],l=t[6],c=t[7],h=t[8],f=h*a-o*c,u=o*l-h*r,d=c*r-a*l,p=e*f+i*u+n*d;if(p===0)return this.set(0,0,0,0,0,0,0,0,0);let m=1/p;return t[0]=f*m,t[1]=(n*c-h*i)*m,t[2]=(o*i-n*a)*m,t[3]=u*m,t[4]=(h*e-n*l)*m,t[5]=(n*r-o*e)*m,t[6]=d*m,t[7]=(i*l-c*e)*m,t[8]=(a*e-i*r)*m,this}transpose(){let t,e=this.elements;return t=e[1],e[1]=e[3],e[3]=t,t=e[2],e[2]=e[6],e[6]=t,t=e[5],e[5]=e[7],e[7]=t,this}getNormalMatrix(t){return this.setFromMatrix4(t).invert().transpose()}transposeIntoArray(t){let e=this.elements;return t[0]=e[0],t[1]=e[3],t[2]=e[6],t[3]=e[1],t[4]=e[4],t[5]=e[7],t[6]=e[2],t[7]=e[5],t[8]=e[8],this}setUvTransform(t,e,i,n,r,a,o){let l=Math.cos(r),c=Math.sin(r);return this.set(i*l,i*c,-i*(l*a+c*o)+a+t,-n*c,n*l,-n*(-c*a+l*o)+o+e,0,0,1),this}scale(t,e){return Tt("Matrix3: .scale() is deprecated. Use .makeScale() instead."),this.premultiply(Ei.makeScale(t,e)),this}rotate(t){return Tt("Matrix3: .rotate() is deprecated. Use .makeRotation() instead."),this.premultiply(Ei.makeRotation(-t)),this}translate(t,e){return Tt("Matrix3: .translate() is deprecated. Use .makeTranslation() instead."),this.premultiply(Ei.makeTranslation(t,e)),this}makeTranslation(t,e){return t.isVector2?this.set(1,0,t.x,0,1,t.y,0,0,1):this.set(1,0,t,0,1,e,0,0,1),this}makeRotation(t){let e=Math.cos(t),i=Math.sin(t);return this.set(e,-i,0,i,e,0,0,0,1),this}makeScale(t,e){return this.set(t,0,0,0,e,0,0,0,1),this}equals(t){let e=this.elements,i=t.elements;for(let n=0;n<9;n++)if(e[n]!==i[n])return!1;return!0}fromArray(t,e=0){for(let i=0;i<9;i++)this.elements[i]=t[i+e];return this}toArray(t=[],e=0){let i=this.elements;return t[e]=i[0],t[e+1]=i[1],t[e+2]=i[2],t[e+3]=i[3],t[e+4]=i[4],t[e+5]=i[5],t[e+6]=i[6],t[e+7]=i[7],t[e+8]=i[8],t}clone(){return new this.constructor().fromArray(this.elements)}};pn.prototype.isMatrix3=!0;var T=pn,Ei=new T,Xn=new T().set(.4123908,.3575843,.1804808,.212639,.7151687,.0721923,.0193308,.1191948,.9505322),Yn=new T().set(3.2409699,-1.5373832,-.4986108,-.9692436,1.8759675,.0415551,.0556301,-.203977,1.0569715);function vs(){let s={enabled:!0,workingColorSpace:Zi,spaces:{},convert:function(n,r,a){return this.enabled===!1||r===a||!r||!a||(this.spaces[r].transfer===Be&&(n.r=Mt(n.r),n.g=Mt(n.g),n.b=Mt(n.b)),this.spaces[r].primaries!==this.spaces[a].primaries&&(n.applyMatrix3(this.spaces[r].toXYZ),n.applyMatrix3(this.spaces[a].fromXYZ)),this.spaces[a].transfer===Be&&(n.r=Kt(n.r),n.g=Kt(n.g),n.b=Kt(n.b))),n},workingToColorSpace:function(n,r){return this.convert(n,this.workingColorSpace,r)},colorSpaceToWorking:function(n,r){return this.convert(n,r,this.workingColorSpace)},getPrimaries:function(n){return this.spaces[n].primaries},getTransfer:function(n){return n===ri?ji:this.spaces[n].transfer},getToneMappingMode:function(n){return this.spaces[n].outputColorSpaceConfig.toneMappingMode||"standard"},getLuminanceCoefficients:function(n,r=this.workingColorSpace){return n.fromArray(this.spaces[r].luminanceCoefficients)},define:function(n){Object.assign(this.spaces,n)},_getMatrix:function(n,r,a){return n.copy(this.spaces[a].fromXYZ).multiply(this.spaces[r].toXYZ)},_getDrawingBufferColorSpace:function(n){return this.spaces[n].outputColorSpaceConfig.drawingBufferColorSpace},_getUnpackColorSpace:function(n=this.workingColorSpace){return this.spaces[n].workingColorSpaceConfig.unpackColorSpace}},t=[.64,.33,.3,.6,.15,.06],e=[.2126,.7152,.0722],i=[.3127,.329];return s.define({[Zi]:{primaries:t,whitePoint:i,transfer:ji,toXYZ:Xn,fromXYZ:Yn,luminanceCoefficients:e,workingColorSpaceConfig:{unpackColorSpace:Q},outputColorSpaceConfig:{drawingBufferColorSpace:Q}},[Q]:{primaries:t,whitePoint:i,transfer:Be,toXYZ:Xn,fromXYZ:Yn,luminanceCoefficients:e,outputColorSpaceConfig:{drawingBufferColorSpace:Q}}}),s}var lt=vs();function Mt(s){return s<.04045?s*.0773993808:Math.pow(s*.9478672986+.0521327014,2.4)}function Kt(s){return s<.0031308?s*12.92:1.055*Math.pow(s,.41666)-.055}var Gt,Ve=class{static getDataURL(t,e="image/png"){if(/^data:/i.test(t.src)||typeof HTMLCanvasElement>"u")return t.src;let i;if(t instanceof HTMLCanvasElement)i=t;else{Gt===void 0&&(Gt=Ji("canvas")),Gt.width=t.width,Gt.height=t.height;let n=Gt.getContext("2d");t instanceof ImageData?n.putImageData(t,0,0):n.drawImage(t,0,0,t.width,t.height),i=Gt}return i.toDataURL(e)}static sRGBToLinear(t){if(typeof HTMLImageElement<"u"&&t instanceof HTMLImageElement||typeof HTMLCanvasElement<"u"&&t instanceof HTMLCanvasElement||typeof ImageBitmap<"u"&&t instanceof ImageBitmap){let e=Ji("canvas");e.width=t.width,e.height=t.height;let i=e.getContext("2d");i.drawImage(t,0,0,t.width,t.height);let n=i.getImageData(0,0,t.width,t.height),r=n.data;for(let a=0;a<r.length;a++)r[a]=Mt(r[a]/255)*255;return i.putImageData(n,0,0),e}else if(t.data){let e=t.data.slice(0);for(let i=0;i<e.length;i++)e instanceof Uint8Array||e instanceof Uint8ClampedArray?e[i]=Math.floor(Mt(e[i]/255)*255):e[i]=Mt(e[i]);return{data:e,width:t.width,height:t.height}}else return J("ImageUtils.sRGBToLinear(): Unsupported image type. No color space conversion applied."),t}},ys=0,We=class{constructor(t=null){this.isTextureSource=!0,Object.defineProperty(this,"id",{value:ys++}),this.uuid=cn(),this.data=t,this.dataReady=!0,this.version=0}getSize(t){let e=this.data;return typeof HTMLVideoElement<"u"&&e instanceof HTMLVideoElement?t.set(e.videoWidth,e.videoHeight,0):typeof VideoFrame<"u"&&e instanceof VideoFrame?t.set(e.displayWidth,e.displayHeight,0):e!==null?t.set(e.width||0,e.height||0,e.depth||0):t.set(0,0,0),t}set needsUpdate(t){t===!0&&this.version++}toJSON(t){let e=t===void 0||typeof t=="string";if(!e&&t.images[this.uuid]!==void 0)return t.images[this.uuid];let i={uuid:this.uuid,url:""},n=this.data;if(n!==null){let r;if(Array.isArray(n)){r=[];for(let a=0,o=n.length;a<o;a++)n[a].isDataTexture?r.push(Ti(n[a].image)):r.push(Ti(n[a]))}else r=Ti(n);i.url=r}return e||(t.images[this.uuid]=i),i}};function Ti(s){return typeof HTMLImageElement<"u"&&s instanceof HTMLImageElement||typeof HTMLCanvasElement<"u"&&s instanceof HTMLCanvasElement||typeof ImageBitmap<"u"&&s instanceof ImageBitmap?Ve.getDataURL(s):s.data?{data:Array.from(s.data),width:s.width,height:s.height,type:s.data.constructor.name}:(J("Texture: Unable to serialize Texture."),{})}var Ms=0,Ai=new _,mt=class s extends he{constructor(t=s.DEFAULT_IMAGE,e=s.DEFAULT_MAPPING,i=oe,n=oe,r=Ft,a=Jt,o=pe,l=si,c=s.DEFAULT_ANISOTROPY,h=ri){super(),this.isTexture=!0,Object.defineProperty(this,"id",{value:Ms++}),this.uuid=cn(),this.name="",this.source=new We(t),this.mipmaps=[],this.mapping=e,this.channel=0,this.wrapS=i,this.wrapT=n,this.magFilter=r,this.minFilter=a,this.anisotropy=c,this.format=o,this.internalFormat=null,this.type=l,this.offset=new st(0,0),this.repeat=new st(1,1),this.center=new st(0,0),this.rotation=0,this.matrixAutoUpdate=!0,this.matrix=new T,this.generateMipmaps=!0,this.mipmapsAutoUpdate=!0,this.premultiplyAlpha=!1,this.flipY=!0,this.unpackAlignment=4,this.colorSpace=h,this.userData={},this.updateRanges=[],this.version=0,this.onUpdate=null,this.renderTarget=null,this.isRenderTargetTexture=!1,this.isArrayTexture=!!(t&&t.depth&&t.depth>1),this.pmremVersion=0,this.isPMREMTexture=!1,this.normalized=!1}get width(){return this.source.getSize(Ai).x}get height(){return this.source.getSize(Ai).y}get depth(){return this.source.getSize(Ai).z}get image(){return this.source.data}set image(t){this.source.data=t}updateMatrix(){this.matrix.setUvTransform(this.offset.x,this.offset.y,this.repeat.x,this.repeat.y,this.rotation,this.center.x,this.center.y)}addUpdateRange(t,e){this.updateRanges.push({start:t,count:e})}clearUpdateRanges(){this.updateRanges.length=0}clone(){return new this.constructor().copy(this)}copy(t){return this.name=t.name,this.source=t.source,this.mipmaps=t.mipmaps.slice(0),this.mapping=t.mapping,this.channel=t.channel,this.wrapS=t.wrapS,this.wrapT=t.wrapT,this.magFilter=t.magFilter,this.minFilter=t.minFilter,this.anisotropy=t.anisotropy,this.format=t.format,this.internalFormat=t.internalFormat,this.type=t.type,this.normalized=t.normalized,this.offset.copy(t.offset),this.repeat.copy(t.repeat),this.center.copy(t.center),this.rotation=t.rotation,this.matrixAutoUpdate=t.matrixAutoUpdate,this.matrix.copy(t.matrix),this.generateMipmaps=t.generateMipmaps,this.mipmapsAutoUpdate=t.mipmapsAutoUpdate,this.premultiplyAlpha=t.premultiplyAlpha,this.flipY=t.flipY,this.unpackAlignment=t.unpackAlignment,this.colorSpace=t.colorSpace,this.renderTarget=t.renderTarget,this.isRenderTargetTexture=t.isRenderTargetTexture,this.isPMREMTexture=t.isPMREMTexture,this.isArrayTexture=t.isArrayTexture,this.userData=JSON.parse(JSON.stringify(t.userData)),this.needsUpdate=!0,this}setValues(t){for(let e in t){let i=t[e];if(i===void 0){J(`Texture.setValues(): parameter '${e}' has value of undefined.`);continue}let n=this[e];if(n===void 0){J(`Texture.setValues(): property '${e}' does not exist.`);continue}n&&i&&n.isVector2&&i.isVector2||n&&i&&n.isVector3&&i.isVector3||n&&i&&n.isMatrix3&&i.isMatrix3?n.copy(i):this[e]=i}}toJSON(t){let e=t===void 0||typeof t=="string";if(!e&&t.textures[this.uuid]!==void 0)return t.textures[this.uuid];let i={metadata:{version:4.7,type:"Texture",generator:"Texture.toJSON"},uuid:this.uuid,name:this.name,image:this.source.toJSON(t).uuid,mapping:this.mapping,channel:this.channel,repeat:[this.repeat.x,this.repeat.y],offset:[this.offset.x,this.offset.y],center:[this.center.x,this.center.y],rotation:this.rotation,wrap:[this.wrapS,this.wrapT],format:this.format,internalFormat:this.internalFormat,type:this.type,normalized:this.normalized,colorSpace:this.colorSpace,minFilter:this.minFilter,magFilter:this.magFilter,anisotropy:this.anisotropy,flipY:this.flipY,generateMipmaps:this.generateMipmaps,mipmapsAutoUpdate:this.mipmapsAutoUpdate,premultiplyAlpha:this.premultiplyAlpha,unpackAlignment:this.unpackAlignment};return Object.keys(this.userData).length>0&&(i.userData=this.userData),e||(t.textures[this.uuid]=i),i}dispose(){this.dispatchEvent({type:"dispose"})}transformUv(t){if(this.mapping!==ln)return t;if(t.applyMatrix3(this.matrix),t.x<0||t.x>1)switch(this.wrapS){case Oe:t.x=t.x-Math.floor(t.x);break;case oe:t.x=t.x<0?0:1;break;case Gi:Math.abs(Math.floor(t.x)%2)===1?t.x=Math.ceil(t.x)-t.x:t.x=t.x-Math.floor(t.x);break}if(t.y<0||t.y>1)switch(this.wrapT){case Oe:t.y=t.y-Math.floor(t.y);break;case oe:t.y=t.y<0?0:1;break;case Gi:Math.abs(Math.floor(t.y)%2)===1?t.y=Math.ceil(t.y)-t.y:t.y=t.y-Math.floor(t.y);break}return this.flipY&&(t.y=1-t.y),t}set needsUpdate(t){t===!0&&(this.version++,this.source.needsUpdate=!0)}set needsPMREMUpdate(t){t===!0&&this.pmremVersion++}};mt.DEFAULT_IMAGE=null;mt.DEFAULT_MAPPING=ln;mt.DEFAULT_ANISOTROPY=1;var mn=class mn{constructor(t=0,e=0,i=0,n=1){this.x=t,this.y=e,this.z=i,this.w=n}get width(){return this.z}set width(t){this.z=t}get height(){return this.w}set height(t){this.w=t}set(t,e,i,n){return this.x=t,this.y=e,this.z=i,this.w=n,this}setScalar(t){return this.x=t,this.y=t,this.z=t,this.w=t,this}setX(t){return this.x=t,this}setY(t){return this.y=t,this}setZ(t){return this.z=t,this}setW(t){return this.w=t,this}setComponent(t,e){switch(t){case 0:this.x=e;break;case 1:this.y=e;break;case 2:this.z=e;break;case 3:this.w=e;break;default:throw new Error("THREE.Vector4: index is out of range: "+t)}return this}getComponent(t){switch(t){case 0:return this.x;case 1:return this.y;case 2:return this.z;case 3:return this.w;default:throw new Error("THREE.Vector4: index is out of range: "+t)}}clone(){return new this.constructor(this.x,this.y,this.z,this.w)}copy(t){return this.x=t.x,this.y=t.y,this.z=t.z,this.w=t.w!==void 0?t.w:1,this}add(t){return this.x+=t.x,this.y+=t.y,this.z+=t.z,this.w+=t.w,this}addScalar(t){return this.x+=t,this.y+=t,this.z+=t,this.w+=t,this}addVectors(t,e){return this.x=t.x+e.x,this.y=t.y+e.y,this.z=t.z+e.z,this.w=t.w+e.w,this}addScaledVector(t,e){return this.x+=t.x*e,this.y+=t.y*e,this.z+=t.z*e,this.w+=t.w*e,this}sub(t){return this.x-=t.x,this.y-=t.y,this.z-=t.z,this.w-=t.w,this}subScalar(t){return this.x-=t,this.y-=t,this.z-=t,this.w-=t,this}subVectors(t,e){return this.x=t.x-e.x,this.y=t.y-e.y,this.z=t.z-e.z,this.w=t.w-e.w,this}multiply(t){return this.x*=t.x,this.y*=t.y,this.z*=t.z,this.w*=t.w,this}multiplyScalar(t){return this.x*=t,this.y*=t,this.z*=t,this.w*=t,this}applyMatrix4(t){let e=this.x,i=this.y,n=this.z,r=this.w,a=t.elements;return this.x=a[0]*e+a[4]*i+a[8]*n+a[12]*r,this.y=a[1]*e+a[5]*i+a[9]*n+a[13]*r,this.z=a[2]*e+a[6]*i+a[10]*n+a[14]*r,this.w=a[3]*e+a[7]*i+a[11]*n+a[15]*r,this}divide(t){return this.x/=t.x,this.y/=t.y,this.z/=t.z,this.w/=t.w,this}divideScalar(t){return this.multiplyScalar(1/t)}setAxisAngleFromQuaternion(t){let e=R(t.w,-1,1);this.w=2*Math.acos(e);let i=Math.sqrt(1-e*e);return i<1e-4?(this.x=1,this.y=0,this.z=0):(this.x=t.x/i,this.y=t.y/i,this.z=t.z/i),this}setAxisAngleFromRotationMatrix(t){let e,i,n,r,l=t.elements,c=l[0],h=l[4],f=l[8],u=l[1],d=l[5],p=l[9],m=l[2],x=l[6],g=l[10];if(Math.abs(h-u)<.01&&Math.abs(f-m)<.01&&Math.abs(p-x)<.01){if(Math.abs(h+u)<.1&&Math.abs(f+m)<.1&&Math.abs(p+x)<.1&&Math.abs(c+d+g-3)<.1)return this.set(1,0,0,0),this;e=Math.PI;let w=(c+1)/2,M=(d+1)/2,S=(g+1)/2,b=(h+u)/4,E=(f+m)/4,P=(p+x)/4;return w>M&&w>S?w<.01?(i=0,n=.707106781,r=.707106781):(i=Math.sqrt(w),n=b/i,r=E/i):M>S?M<.01?(i=.707106781,n=0,r=.707106781):(n=Math.sqrt(M),i=b/n,r=P/n):S<.01?(i=.707106781,n=.707106781,r=0):(r=Math.sqrt(S),i=E/r,n=P/r),this.set(i,n,r,e),this}let v=Math.sqrt((x-p)*(x-p)+(f-m)*(f-m)+(u-h)*(u-h));return Math.abs(v)<.001&&(v=1),this.x=(x-p)/v,this.y=(f-m)/v,this.z=(u-h)/v,this.w=Math.acos((c+d+g-1)/2),this}setFromMatrixPosition(t){let e=t.elements;return this.x=e[12],this.y=e[13],this.z=e[14],this.w=e[15],this}min(t){return this.x=Math.min(this.x,t.x),this.y=Math.min(this.y,t.y),this.z=Math.min(this.z,t.z),this.w=Math.min(this.w,t.w),this}max(t){return this.x=Math.max(this.x,t.x),this.y=Math.max(this.y,t.y),this.z=Math.max(this.z,t.z),this.w=Math.max(this.w,t.w),this}clamp(t,e){return this.x=R(this.x,t.x,e.x),this.y=R(this.y,t.y,e.y),this.z=R(this.z,t.z,e.z),this.w=R(this.w,t.w,e.w),this}clampScalar(t,e){return this.x=R(this.x,t,e),this.y=R(this.y,t,e),this.z=R(this.z,t,e),this.w=R(this.w,t,e),this}clampLength(t,e){let i=this.length();return this.divideScalar(i||1).multiplyScalar(R(i,t,e))}floor(){return this.x=Math.floor(this.x),this.y=Math.floor(this.y),this.z=Math.floor(this.z),this.w=Math.floor(this.w),this}ceil(){return this.x=Math.ceil(this.x),this.y=Math.ceil(this.y),this.z=Math.ceil(this.z),this.w=Math.ceil(this.w),this}round(){return this.x=Math.round(this.x),this.y=Math.round(this.y),this.z=Math.round(this.z),this.w=Math.round(this.w),this}roundToZero(){return this.x=Math.trunc(this.x),this.y=Math.trunc(this.y),this.z=Math.trunc(this.z),this.w=Math.trunc(this.w),this}negate(){return this.x=-this.x,this.y=-this.y,this.z=-this.z,this.w=-this.w,this}dot(t){return this.x*t.x+this.y*t.y+this.z*t.z+this.w*t.w}lengthSq(){return this.x*this.x+this.y*this.y+this.z*this.z+this.w*this.w}length(){return Math.sqrt(this.x*this.x+this.y*this.y+this.z*this.z+this.w*this.w)}manhattanLength(){return Math.abs(this.x)+Math.abs(this.y)+Math.abs(this.z)+Math.abs(this.w)}normalize(){return this.divideScalar(this.length()||1)}setLength(t){return this.normalize().multiplyScalar(t)}lerp(t,e){return this.x+=(t.x-this.x)*e,this.y+=(t.y-this.y)*e,this.z+=(t.z-this.z)*e,this.w+=(t.w-this.w)*e,this}lerpVectors(t,e,i){return this.x=t.x+(e.x-t.x)*i,this.y=t.y+(e.y-t.y)*i,this.z=t.z+(e.z-t.z)*i,this.w=t.w+(e.w-t.w)*i,this}equals(t){return t.x===this.x&&t.y===this.y&&t.z===this.z&&t.w===this.w}fromArray(t,e=0){return this.x=t[e],this.y=t[e+1],this.z=t[e+2],this.w=t[e+3],this}toArray(t=[],e=0){return t[e]=this.x,t[e+1]=this.y,t[e+2]=this.z,t[e+3]=this.w,t}fromBufferAttribute(t,e){return this.x=t.getX(e),this.y=t.getY(e),this.z=t.getZ(e),this.w=t.getW(e),this}random(){return this.x=Math.random(),this.y=Math.random(),this.z=Math.random(),this.w=Math.random(),this}*[Symbol.iterator](){yield this.x,yield this.y,yield this.z,yield this.w}};mn.prototype.isVector4=!0;var gt=mn;var ni=class ni{constructor(t,e,i,n,r,a,o,l,c,h,f,u,d,p,m,x){this.elements=[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1],t!==void 0&&this.set(t,e,i,n,r,a,o,l,c,h,f,u,d,p,m,x)}set(t,e,i,n,r,a,o,l,c,h,f,u,d,p,m,x){let g=this.elements;return g[0]=t,g[4]=e,g[8]=i,g[12]=n,g[1]=r,g[5]=a,g[9]=o,g[13]=l,g[2]=c,g[6]=h,g[10]=f,g[14]=u,g[3]=d,g[7]=p,g[11]=m,g[15]=x,this}identity(){return this.set(1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1),this}clone(){return new ni().fromArray(this.elements)}copy(t){let e=this.elements,i=t.elements;return e[0]=i[0],e[1]=i[1],e[2]=i[2],e[3]=i[3],e[4]=i[4],e[5]=i[5],e[6]=i[6],e[7]=i[7],e[8]=i[8],e[9]=i[9],e[10]=i[10],e[11]=i[11],e[12]=i[12],e[13]=i[13],e[14]=i[14],e[15]=i[15],this}copyPosition(t){let e=this.elements,i=t.elements;return e[12]=i[12],e[13]=i[13],e[14]=i[14],this}setFromMatrix3(t){let e=t.elements;return this.set(e[0],e[3],e[6],0,e[1],e[4],e[7],0,e[2],e[5],e[8],0,0,0,0,1),this}extractBasis(t,e,i){return this.determinantAffine()===0?(t.set(1,0,0),e.set(0,1,0),i.set(0,0,1),this):(t.setFromMatrixColumn(this,0),e.setFromMatrixColumn(this,1),i.setFromMatrixColumn(this,2),this)}makeBasis(t,e,i){return this.set(t.x,e.x,i.x,0,t.y,e.y,i.y,0,t.z,e.z,i.z,0,0,0,0,1),this}extractRotation(t){if(t.determinantAffine()===0)return this.identity();let e=this.elements,i=t.elements,n=1/Vt.setFromMatrixColumn(t,0).length(),r=1/Vt.setFromMatrixColumn(t,1).length(),a=1/Vt.setFromMatrixColumn(t,2).length();return e[0]=i[0]*n,e[1]=i[1]*n,e[2]=i[2]*n,e[3]=0,e[4]=i[4]*r,e[5]=i[5]*r,e[6]=i[6]*r,e[7]=0,e[8]=i[8]*a,e[9]=i[9]*a,e[10]=i[10]*a,e[11]=0,e[12]=0,e[13]=0,e[14]=0,e[15]=1,this}makeRotationFromEuler(t){let e=this.elements,i=t.x,n=t.y,r=t.z,a=Math.cos(i),o=Math.sin(i),l=Math.cos(n),c=Math.sin(n),h=Math.cos(r),f=Math.sin(r);if(t.order==="XYZ"){let u=a*h,d=a*f,p=o*h,m=o*f;e[0]=l*h,e[4]=-l*f,e[8]=c,e[1]=d+p*c,e[5]=u-m*c,e[9]=-o*l,e[2]=m-u*c,e[6]=p+d*c,e[10]=a*l}else if(t.order==="YXZ"){let u=l*h,d=l*f,p=c*h,m=c*f;e[0]=u+m*o,e[4]=p*o-d,e[8]=a*c,e[1]=a*f,e[5]=a*h,e[9]=-o,e[2]=d*o-p,e[6]=m+u*o,e[10]=a*l}else if(t.order==="ZXY"){let u=l*h,d=l*f,p=c*h,m=c*f;e[0]=u-m*o,e[4]=-a*f,e[8]=p+d*o,e[1]=d+p*o,e[5]=a*h,e[9]=m-u*o,e[2]=-a*c,e[6]=o,e[10]=a*l}else if(t.order==="ZYX"){let u=a*h,d=a*f,p=o*h,m=o*f;e[0]=l*h,e[4]=p*c-d,e[8]=u*c+m,e[1]=l*f,e[5]=m*c+u,e[9]=d*c-p,e[2]=-c,e[6]=o*l,e[10]=a*l}else if(t.order==="YZX"){let u=a*l,d=a*c,p=o*l,m=o*c;e[0]=l*h,e[4]=m-u*f,e[8]=p*f+d,e[1]=f,e[5]=a*h,e[9]=-o*h,e[2]=-c*h,e[6]=d*f+p,e[10]=u-m*f}else if(t.order==="XZY"){let u=a*l,d=a*c,p=o*l,m=o*c;e[0]=l*h,e[4]=-f,e[8]=c*h,e[1]=u*f+m,e[5]=a*h,e[9]=d*f-p,e[2]=p*f-d,e[6]=o*h,e[10]=m*f+u}return e[3]=0,e[7]=0,e[11]=0,e[12]=0,e[13]=0,e[14]=0,e[15]=1,this}makeRotationFromQuaternion(t){return this.compose(ws,t,bs)}lookAt(t,e,i){let n=this.elements;return nt.subVectors(t,e),nt.lengthSq()===0&&(nt.z=1),nt.normalize(),_t.crossVectors(i,nt),_t.lengthSq()===0&&(Math.abs(i.z)===1?nt.x+=1e-4:nt.z+=1e-4,nt.normalize(),_t.crossVectors(i,nt)),_t.normalize(),Ie.crossVectors(nt,_t),n[0]=_t.x,n[4]=Ie.x,n[8]=nt.x,n[1]=_t.y,n[5]=Ie.y,n[9]=nt.y,n[2]=_t.z,n[6]=Ie.z,n[10]=nt.z,this}multiply(t){return this.multiplyMatrices(this,t)}premultiply(t){return this.multiplyMatrices(t,this)}multiplyMatrices(t,e){let i=t.elements,n=e.elements,r=this.elements,a=i[0],o=i[4],l=i[8],c=i[12],h=i[1],f=i[5],u=i[9],d=i[13],p=i[2],m=i[6],x=i[10],g=i[14],v=i[3],w=i[7],M=i[11],S=i[15],b=n[0],E=n[4],P=n[8],k=n[12],O=n[1],X=n[5],$=n[9],it=n[13],zt=n[2],H=n[6],Ee=n[10],Te=n[14],Ae=n[3],Re=n[7],Ce=n[11],Pe=n[15];return r[0]=a*b+o*O+l*zt+c*Ae,r[4]=a*E+o*X+l*H+c*Re,r[8]=a*P+o*$+l*Ee+c*Ce,r[12]=a*k+o*it+l*Te+c*Pe,r[1]=h*b+f*O+u*zt+d*Ae,r[5]=h*E+f*X+u*H+d*Re,r[9]=h*P+f*$+u*Ee+d*Ce,r[13]=h*k+f*it+u*Te+d*Pe,r[2]=p*b+m*O+x*zt+g*Ae,r[6]=p*E+m*X+x*H+g*Re,r[10]=p*P+m*$+x*Ee+g*Ce,r[14]=p*k+m*it+x*Te+g*Pe,r[3]=v*b+w*O+M*zt+S*Ae,r[7]=v*E+w*X+M*H+S*Re,r[11]=v*P+w*$+M*Ee+S*Ce,r[15]=v*k+w*it+M*Te+S*Pe,this}multiplyScalar(t){let e=this.elements;return e[0]*=t,e[4]*=t,e[8]*=t,e[12]*=t,e[1]*=t,e[5]*=t,e[9]*=t,e[13]*=t,e[2]*=t,e[6]*=t,e[10]*=t,e[14]*=t,e[3]*=t,e[7]*=t,e[11]*=t,e[15]*=t,this}determinant(){let t=this.elements,e=t[0],i=t[4],n=t[8],r=t[12],a=t[1],o=t[5],l=t[9],c=t[13],h=t[2],f=t[6],u=t[10],d=t[14],p=t[3],m=t[7],x=t[11],g=t[15],v=l*d-c*u,w=o*d-c*f,M=o*u-l*f,S=a*d-c*h,b=a*u-l*h,E=a*f-o*h;return e*(m*v-x*w+g*M)-i*(p*v-x*S+g*b)+n*(p*w-m*S+g*E)-r*(p*M-m*b+x*E)}determinantAffine(){let t=this.elements,e=t[0],i=t[4],n=t[8],r=t[1],a=t[5],o=t[9],l=t[2],c=t[6],h=t[10];return e*(a*h-o*c)-i*(r*h-o*l)+n*(r*c-a*l)}transpose(){let t=this.elements,e;return e=t[1],t[1]=t[4],t[4]=e,e=t[2],t[2]=t[8],t[8]=e,e=t[6],t[6]=t[9],t[9]=e,e=t[3],t[3]=t[12],t[12]=e,e=t[7],t[7]=t[13],t[13]=e,e=t[11],t[11]=t[14],t[14]=e,this}setPosition(t,e,i){let n=this.elements;return t.isVector3?(n[12]=t.x,n[13]=t.y,n[14]=t.z):(n[12]=t,n[13]=e,n[14]=i),this}invert(){let t=this.elements,e=t[0],i=t[1],n=t[2],r=t[3],a=t[4],o=t[5],l=t[6],c=t[7],h=t[8],f=t[9],u=t[10],d=t[11],p=t[12],m=t[13],x=t[14],g=t[15],v=e*o-i*a,w=e*l-n*a,M=e*c-r*a,S=i*l-n*o,b=i*c-r*o,E=n*c-r*l,P=h*m-f*p,k=h*x-u*p,O=h*g-d*p,X=f*x-u*m,$=f*g-d*m,it=u*g-d*x,zt=v*it-w*$+M*X+S*O-b*k+E*P;if(zt===0)return this.set(0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0);let H=1/zt;return t[0]=(o*it-l*$+c*X)*H,t[1]=(n*$-i*it-r*X)*H,t[2]=(m*E-x*b+g*S)*H,t[3]=(u*b-f*E-d*S)*H,t[4]=(l*O-a*it-c*k)*H,t[5]=(e*it-n*O+r*k)*H,t[6]=(x*M-p*E-g*w)*H,t[7]=(h*E-u*M+d*w)*H,t[8]=(a*$-o*O+c*P)*H,t[9]=(i*O-e*$-r*P)*H,t[10]=(p*b-m*M+g*v)*H,t[11]=(f*M-h*b-d*v)*H,t[12]=(o*k-a*X-l*P)*H,t[13]=(e*X-i*k+n*P)*H,t[14]=(m*w-p*S-x*v)*H,t[15]=(h*S-f*w+u*v)*H,this}scale(t){let e=this.elements,i=t.x,n=t.y,r=t.z;return e[0]*=i,e[4]*=n,e[8]*=r,e[1]*=i,e[5]*=n,e[9]*=r,e[2]*=i,e[6]*=n,e[10]*=r,e[3]*=i,e[7]*=n,e[11]*=r,this}getMaxScaleOnAxis(){let t=this.elements,e=t[0]*t[0]+t[1]*t[1]+t[2]*t[2],i=t[4]*t[4]+t[5]*t[5]+t[6]*t[6],n=t[8]*t[8]+t[9]*t[9]+t[10]*t[10];return Math.sqrt(Math.max(e,i,n))}makeTranslation(t,e,i){return t.isVector3?this.set(1,0,0,t.x,0,1,0,t.y,0,0,1,t.z,0,0,0,1):this.set(1,0,0,t,0,1,0,e,0,0,1,i,0,0,0,1),this}makeRotationX(t){let e=Math.cos(t),i=Math.sin(t);return this.set(1,0,0,0,0,e,-i,0,0,i,e,0,0,0,0,1),this}makeRotationY(t){let e=Math.cos(t),i=Math.sin(t);return this.set(e,0,i,0,0,1,0,0,-i,0,e,0,0,0,0,1),this}makeRotationZ(t){let e=Math.cos(t),i=Math.sin(t);return this.set(e,-i,0,0,i,e,0,0,0,0,1,0,0,0,0,1),this}makeRotationAxis(t,e){let i=Math.cos(e),n=Math.sin(e),r=1-i,a=t.x,o=t.y,l=t.z,c=r*a,h=r*o;return this.set(c*a+i,c*o-n*l,c*l+n*o,0,c*o+n*l,h*o+i,h*l-n*a,0,c*l-n*o,h*l+n*a,r*l*l+i,0,0,0,0,1),this}makeScale(t,e,i){return this.set(t,0,0,0,0,e,0,0,0,0,i,0,0,0,0,1),this}makeShear(t,e,i,n,r,a){return this.set(1,i,r,0,t,1,a,0,e,n,1,0,0,0,0,1),this}compose(t,e,i){let n=this.elements,r=e._x,a=e._y,o=e._z,l=e._w,c=r+r,h=a+a,f=o+o,u=r*c,d=r*h,p=r*f,m=a*h,x=a*f,g=o*f,v=l*c,w=l*h,M=l*f,S=i.x,b=i.y,E=i.z;return n[0]=(1-(m+g))*S,n[1]=(d+M)*S,n[2]=(p-w)*S,n[3]=0,n[4]=(d-M)*b,n[5]=(1-(u+g))*b,n[6]=(x+v)*b,n[7]=0,n[8]=(p+w)*E,n[9]=(x-v)*E,n[10]=(1-(u+m))*E,n[11]=0,n[12]=t.x,n[13]=t.y,n[14]=t.z,n[15]=1,this}decompose(t,e,i){let n=this.elements;t.x=n[12],t.y=n[13],t.z=n[14];let r=this.determinantAffine();if(r===0)return i.set(1,1,1),e.identity(),this;let a=Vt.set(n[0],n[1],n[2]).length(),o=Vt.set(n[4],n[5],n[6]).length(),l=Vt.set(n[8],n[9],n[10]).length();r<0&&(a=-a),ht.copy(this);let c=1/a,h=1/o,f=1/l;return ht.elements[0]*=c,ht.elements[1]*=c,ht.elements[2]*=c,ht.elements[4]*=h,ht.elements[5]*=h,ht.elements[6]*=h,ht.elements[8]*=f,ht.elements[9]*=f,ht.elements[10]*=f,e.setFromRotationMatrix(ht),i.x=a,i.y=o,i.z=l,this}makePerspective(t,e,i,n,r,a,o=le,l=!1){let c=this.elements,h=2*r/(e-t),f=2*r/(i-n),u=(e+t)/(e-t),d=(i+n)/(i-n),p,m;if(l)p=r/(a-r),m=a*r/(a-r);else if(o===le)p=-(a+r)/(a-r),m=-2*a*r/(a-r);else if(o===Ki)p=-a/(a-r),m=-a*r/(a-r);else throw new Error("THREE.Matrix4.makePerspective(): Invalid coordinate system: "+o);return c[0]=h,c[4]=0,c[8]=u,c[12]=0,c[1]=0,c[5]=f,c[9]=d,c[13]=0,c[2]=0,c[6]=0,c[10]=p,c[14]=m,c[3]=0,c[7]=0,c[11]=-1,c[15]=0,this}makeOrthographic(t,e,i,n,r,a,o=le,l=!1){let c=this.elements,h=2/(e-t),f=2/(i-n),u=-(e+t)/(e-t),d=-(i+n)/(i-n),p,m;if(l)p=1/(a-r),m=a/(a-r);else if(o===le)p=-2/(a-r),m=-(a+r)/(a-r);else if(o===Ki)p=-1/(a-r),m=-r/(a-r);else throw new Error("THREE.Matrix4.makeOrthographic(): Invalid coordinate system: "+o);return c[0]=h,c[4]=0,c[8]=0,c[12]=u,c[1]=0,c[5]=f,c[9]=0,c[13]=d,c[2]=0,c[6]=0,c[10]=p,c[14]=m,c[3]=0,c[7]=0,c[11]=0,c[15]=1,this}equals(t){let e=this.elements,i=t.elements;for(let n=0;n<16;n++)if(e[n]!==i[n])return!1;return!0}fromArray(t,e=0){for(let i=0;i<16;i++)this.elements[i]=t[i+e];return this}toArray(t=[],e=0){let i=this.elements;return t[e]=i[0],t[e+1]=i[1],t[e+2]=i[2],t[e+3]=i[3],t[e+4]=i[4],t[e+5]=i[5],t[e+6]=i[6],t[e+7]=i[7],t[e+8]=i[8],t[e+9]=i[9],t[e+10]=i[10],t[e+11]=i[11],t[e+12]=i[12],t[e+13]=i[13],t[e+14]=i[14],t[e+15]=i[15],t}};ni.prototype.isMatrix4=!0;var F=ni,Vt=new _,ht=new F,ws=new _(0,0,0),bs=new _(1,1,1),_t=new _,Ie=new _,nt=new _,Zn=new F,jn=new rt,wt=class s{constructor(t=0,e=0,i=0,n=s.DEFAULT_ORDER){this.isEuler=!0,this._x=t,this._y=e,this._z=i,this._order=n}get x(){return this._x}set x(t){this._x=t,this._onChangeCallback()}get y(){return this._y}set y(t){this._y=t,this._onChangeCallback()}get z(){return this._z}set z(t){this._z=t,this._onChangeCallback()}get order(){return this._order}set order(t){this._order=t,this._onChangeCallback()}set(t,e,i,n=this._order){return this._x=t,this._y=e,this._z=i,this._order=n,this._onChangeCallback(),this}clone(){return new this.constructor(this._x,this._y,this._z,this._order)}copy(t){return this._x=t._x,this._y=t._y,this._z=t._z,this._order=t._order,this._onChangeCallback(),this}setFromRotationMatrix(t,e=this._order,i=!0){let n=t.elements,r=n[0],a=n[4],o=n[8],l=n[1],c=n[5],h=n[9],f=n[2],u=n[6],d=n[10];switch(e){case"XYZ":this._y=Math.asin(R(o,-1,1)),Math.abs(o)<.9999999?(this._x=Math.atan2(-h,d),this._z=Math.atan2(-a,r)):(this._x=Math.atan2(u,c),this._z=0);break;case"YXZ":this._x=Math.asin(-R(h,-1,1)),Math.abs(h)<.9999999?(this._y=Math.atan2(o,d),this._z=Math.atan2(l,c)):(this._y=Math.atan2(-f,r),this._z=0);break;case"ZXY":this._x=Math.asin(R(u,-1,1)),Math.abs(u)<.9999999?(this._y=Math.atan2(-f,d),this._z=Math.atan2(-a,c)):(this._y=0,this._z=Math.atan2(l,r));break;case"ZYX":this._y=Math.asin(-R(f,-1,1)),Math.abs(f)<.9999999?(this._x=Math.atan2(u,d),this._z=Math.atan2(l,r)):(this._x=0,this._z=Math.atan2(-a,c));break;case"YZX":this._z=Math.asin(R(l,-1,1)),Math.abs(l)<.9999999?(this._x=Math.atan2(-h,c),this._y=Math.atan2(-f,r)):(this._x=0,this._y=Math.atan2(o,d));break;case"XZY":this._z=Math.asin(-R(a,-1,1)),Math.abs(a)<.9999999?(this._x=Math.atan2(u,c),this._y=Math.atan2(o,r)):(this._x=Math.atan2(-h,d),this._y=0);break;default:J("Euler: .setFromRotationMatrix() encountered an unknown order: "+e)}return this._order=e,i===!0&&this._onChangeCallback(),this}setFromQuaternion(t,e,i){return Zn.makeRotationFromQuaternion(t),this.setFromRotationMatrix(Zn,e,i)}setFromVector3(t,e=this._order){return this.set(t.x,t.y,t.z,e)}reorder(t){return jn.setFromEuler(this),this.setFromQuaternion(jn,t)}equals(t){return t._x===this._x&&t._y===this._y&&t._z===this._z&&t._order===this._order}fromArray(t){return this._x=t[0],this._y=t[1],this._z=t[2],t[3]!==void 0&&(this._order=t[3]),this._onChangeCallback(),this}toArray(t=[],e=0){return t[e]=this._x,t[e+1]=this._y,t[e+2]=this._z,t[e+3]=this._order,t}_onChange(t){return this._onChangeCallback=t,this}_onChangeCallback(){}*[Symbol.iterator](){yield this._x,yield this._y,yield this._z,yield this._order}};wt.DEFAULT_ORDER="XYZ";var qe=class{constructor(){this.mask=1}set(t){this.mask=(1<<t|0)>>>0}enable(t){this.mask|=1<<t|0}enableAll(){this.mask=-1}toggle(t){this.mask^=1<<t|0}disable(t){this.mask&=~(1<<t|0)}disableAll(){this.mask=0}test(t){return(this.mask&t.mask)!==0}isEnabled(t){return(this.mask&(1<<t|0))!==0}},_s=0,Kn=new _,Wt=new rt,vt=new F,Le=new _,se=new _,Ss=new _,Es=new rt,Jn=new _(1,0,0),$n=new _(0,1,0),Qn=new _(0,0,1),t1={type:"added"},Ts={type:"removed"},qt={type:"childadded",child:null},Ri={type:"childremoved",child:null},Ci=!0,Pi=!0,Xe=class s extends he{constructor(){super(),this.isObject3D=!0,Object.defineProperty(this,"id",{value:_s++}),this.uuid=cn(),this.name="",this.type="Object3D",this.parent=null,this.children=[],this.up=s.DEFAULT_UP.clone();let t=new _,e=new wt,i=new rt,n=new _(1,1,1);function r(){i.setFromEuler(e,!1)}function a(){e.setFromQuaternion(i,void 0,!1)}e._onChange(r),i._onChange(a),Object.defineProperties(this,{position:{configurable:!0,enumerable:!0,value:t},rotation:{configurable:!0,enumerable:!0,value:e},quaternion:{configurable:!0,enumerable:!0,value:i},scale:{configurable:!0,enumerable:!0,value:n},modelViewMatrix:{value:new F},normalMatrix:{value:new T}}),this.matrix=new F,this.matrixWorld=new F,this.matrixAutoUpdate=Ci,this.matrixWorldAutoUpdate=Pi,this.matrixWorldNeedsUpdate=!1,this.layers=new qe,this.visible=!0,this.castShadow=!1,this.receiveShadow=!1,this.frustumCulled=!0,this.renderOrder=0,this.animations=[],this.customDepthMaterial=void 0,this.customDistanceMaterial=void 0,this.static=!1,this.userData={},this.pivot=null}onBeforeShadow(){}onAfterShadow(){}onBeforeRender(){}onAfterRender(){}applyMatrix4(t){this.matrixAutoUpdate&&this.updateMatrix(),this.matrix.premultiply(t),this.matrix.decompose(this.position,this.quaternion,this.scale),this.pivot!==null&&this.position.copy(this.pivot).applyMatrix4(this.matrix).sub(this.pivot)}applyQuaternion(t){return this.quaternion.premultiply(t),this}setRotationFromAxisAngle(t,e){this.quaternion.setFromAxisAngle(t,e)}setRotationFromEuler(t){this.quaternion.setFromEuler(t,!0)}setRotationFromMatrix(t){this.quaternion.setFromRotationMatrix(t)}setRotationFromQuaternion(t){this.quaternion.copy(t)}rotateOnAxis(t,e){return Wt.setFromAxisAngle(t,e),this.quaternion.multiply(Wt),this}rotateOnWorldAxis(t,e){return Wt.setFromAxisAngle(t,e),this.quaternion.premultiply(Wt),this}rotateX(t){return this.rotateOnAxis(Jn,t)}rotateY(t){return this.rotateOnAxis($n,t)}rotateZ(t){return this.rotateOnAxis(Qn,t)}translateOnAxis(t,e){return Kn.copy(t).applyQuaternion(this.quaternion),this.position.add(Kn.multiplyScalar(e)),this}translateX(t){return this.translateOnAxis(Jn,t)}translateY(t){return this.translateOnAxis($n,t)}translateZ(t){return this.translateOnAxis(Qn,t)}localToWorld(t){return this.updateWorldMatrix(!0,!1),t.applyMatrix4(this.matrixWorld)}worldToLocal(t){return this.updateWorldMatrix(!0,!1),t.applyMatrix4(vt.copy(this.matrixWorld).invert())}lookAt(t,e,i){t.isVector3?Le.copy(t):Le.set(t,e,i);let n=this.parent;this.updateWorldMatrix(!0,!1),se.setFromMatrixPosition(this.matrixWorld),this.isCamera||this.isLight?vt.lookAt(se,Le,this.up):vt.lookAt(Le,se,this.up),this.quaternion.setFromRotationMatrix(vt),n&&(vt.extractRotation(n.matrixWorld),Wt.setFromRotationMatrix(vt),this.quaternion.premultiply(Wt.invert()))}add(t){if(arguments.length>1){for(let e=0;e<arguments.length;e++)this.add(arguments[e]);return this}return t===this?(V("Object3D.add: object can't be added as a child of itself.",t),this):(t&&t.isObject3D?(t.removeFromParent(),t.parent=this,this.children.push(t),t.dispatchEvent(t1),qt.child=t,this.dispatchEvent(qt),qt.child=null):V("Object3D.add: object not an instance of THREE.Object3D.",t),this)}remove(t){if(arguments.length>1){for(let i=0;i<arguments.length;i++)this.remove(arguments[i]);return this}let e=this.children.indexOf(t);return e!==-1&&(t.parent=null,this.children.splice(e,1),t.dispatchEvent(Ts),Ri.child=t,this.dispatchEvent(Ri),Ri.child=null),this}removeFromParent(){let t=this.parent;return t!==null&&t.remove(this),this}clear(){return this.remove(...this.children)}attach(t){return this.updateWorldMatrix(!0,!1),vt.copy(this.matrixWorld).invert(),t.parent!==null&&(t.parent.updateWorldMatrix(!0,!1),vt.multiply(t.parent.matrixWorld)),t.applyMatrix4(vt),t.removeFromParent(),t.parent=this,this.children.push(t),t.updateWorldMatrix(!1,!0),t.dispatchEvent(t1),qt.child=t,this.dispatchEvent(qt),qt.child=null,this}getObjectById(t){return this.getObjectByProperty("id",t)}getObjectByName(t){return this.getObjectByProperty("name",t)}getObjectByProperty(t,e){if(this[t]===e)return this;for(let i=0,n=this.children.length;i<n;i++){let a=this.children[i].getObjectByProperty(t,e);if(a!==void 0)return a}}getObjectsByProperty(t,e,i=[]){this[t]===e&&i.push(this);let n=this.children;for(let r=0,a=n.length;r<a;r++)n[r].getObjectsByProperty(t,e,i);return i}getWorldPosition(t){return this.updateWorldMatrix(!0,!1),t.setFromMatrixPosition(this.matrixWorld)}getWorldQuaternion(t){return this.updateWorldMatrix(!0,!1),this.matrixWorld.decompose(se,t,Ss),t}getWorldScale(t){return this.updateWorldMatrix(!0,!1),this.matrixWorld.decompose(se,Es,t),t}getWorldDirection(t){this.updateWorldMatrix(!0,!1);let e=this.matrixWorld.elements;return t.set(e[8],e[9],e[10]).normalize()}raycast(){}intersectsFrustum(){return!0}traverse(t){t(this);let e=this.children;for(let i=0,n=e.length;i<n;i++)e[i].traverse(t)}traverseVisible(t){if(this.visible===!1)return;t(this);let e=this.children;for(let i=0,n=e.length;i<n;i++)e[i].traverseVisible(t)}traverseAncestors(t){let e=this.parent;e!==null&&(t(e),e.traverseAncestors(t))}updateMatrix(){this.matrix.compose(this.position,this.quaternion,this.scale);let t=this.pivot;if(t!==null){let e=t.x,i=t.y,n=t.z,r=this.matrix.elements;r[12]+=e-r[0]*e-r[4]*i-r[8]*n,r[13]+=i-r[1]*e-r[5]*i-r[9]*n,r[14]+=n-r[2]*e-r[6]*i-r[10]*n}this.matrixWorldNeedsUpdate=!0}updateMatrixWorld(t){this.matrixAutoUpdate&&this.updateMatrix(),(this.matrixWorldNeedsUpdate||t)&&(this.matrixWorldAutoUpdate===!0&&(this.parent===null?this.matrixWorld.copy(this.matrix):this.matrixWorld.multiplyMatrices(this.parent.matrixWorld,this.matrix)),this.matrixWorldNeedsUpdate=!1,t=!0);let e=this.children;for(let i=0,n=e.length;i<n;i++)e[i].updateMatrixWorld(t)}updateWorldMatrix(t,e,i=!1){let n=this.parent;if(t===!0&&n!==null&&n.updateWorldMatrix(!0,!1)===!0&&(i=!0),this.matrixAutoUpdate&&this.updateMatrix(),(this.matrixWorldNeedsUpdate||i)&&(this.matrixWorldAutoUpdate===!0&&(this.parent===null?this.matrixWorld.copy(this.matrix):this.matrixWorld.multiplyMatrices(this.parent.matrixWorld,this.matrix)),this.matrixWorldNeedsUpdate=!1,i=!0),e===!0){let r=this.children;for(let a=0,o=r.length;a<o;a++)r[a].updateWorldMatrix(!1,!0,i)}return i}toJSON(t){let e=t===void 0||typeof t=="string",i={};e&&(t={geometries:{},materials:{},textures:{},images:{},shapes:{},skeletons:{},animations:{},nodes:{}},i.metadata={version:4.7,type:"Object",generator:"Object3D.toJSON"});let n={};n.uuid=this.uuid,n.type=this.type,n.name=this.name,n.castShadow=this.castShadow,n.receiveShadow=this.receiveShadow,n.visible=this.visible,n.frustumCulled=this.frustumCulled,n.renderOrder=this.renderOrder,n.static=this.static,n.matrixAutoUpdate=this.matrixAutoUpdate,n.matrixWorldAutoUpdate=this.matrixWorldAutoUpdate,Object.keys(this.userData).length>0&&(n.userData=this.userData),n.layers=this.layers.mask,n.matrix=this.matrix.toArray(),n.up=this.up.toArray(),this.pivot!==null&&(n.pivot=this.pivot.toArray()),this.morphTargetDictionary!==void 0&&(n.morphTargetDictionary=Object.assign({},this.morphTargetDictionary)),this.morphTargetInfluences!==void 0&&(n.morphTargetInfluences=this.morphTargetInfluences.slice()),this.isMesh&&(n.count=this.count),this.isInstancedMesh&&(n.type="InstancedMesh",n.instanceMatrix=this.instanceMatrix.toJSON(),this.instanceColor!==null&&(n.instanceColor=this.instanceColor.toJSON()),this.morphTexture!==null&&(n.morphTexture=this.morphTexture.toJSON(t))),this.isBatchedMesh&&(n.type="BatchedMesh",n.perObjectFrustumCulled=this.perObjectFrustumCulled,n.sortObjects=this.sortObjects,n.drawRanges=this._drawRanges,n.reservedRanges=this._reservedRanges,n.geometryInfo=this._geometryInfo.map(o=>({...o,boundingBox:o.boundingBox?o.boundingBox.toJSON():void 0,boundingSphere:o.boundingSphere?o.boundingSphere.toJSON():void 0})),n.instanceInfo=this._instanceInfo.map(o=>({...o})),n.availableInstanceIds=this._availableInstanceIds.slice(),n.availableGeometryIds=this._availableGeometryIds.slice(),n.nextIndexStart=this._nextIndexStart,n.nextVertexStart=this._nextVertexStart,n.geometryCount=this._geometryCount,n.maxInstanceCount=this._maxInstanceCount,n.maxVertexCount=this._maxVertexCount,n.maxIndexCount=this._maxIndexCount,n.geometryInitialized=this._geometryInitialized,n.matricesTexture=this._matricesTexture.toJSON(t),n.indirectTexture=this._indirectTexture.toJSON(t),this._colorsTexture!==null&&(n.colorsTexture=this._colorsTexture.toJSON(t)),this.boundingSphere!==null&&(n.boundingSphere=this.boundingSphere.toJSON()),this.boundingBox!==null&&(n.boundingBox=this.boundingBox.toJSON()));function r(o,l){return o[l.uuid]===void 0&&(o[l.uuid]=l.toJSON(t)),l.uuid}if(this.isScene)this.background&&(this.background.isColor?n.background=this.background.toJSON():this.background.isTexture&&(n.background=this.background.toJSON(t).uuid)),this.environment&&this.environment.isTexture&&this.environment.isRenderTargetTexture!==!0&&(n.environment=this.environment.toJSON(t).uuid);else if(this.isMesh||this.isLine||this.isPoints){n.geometry=r(t.geometries,this.geometry);let o=this.geometry.parameters;if(o!==void 0&&o.shapes!==void 0){let l=o.shapes;if(Array.isArray(l))for(let c=0,h=l.length;c<h;c++){let f=l[c];r(t.shapes,f)}else r(t.shapes,l)}}if(this.isSkinnedMesh&&(n.bindMode=this.bindMode,n.bindMatrix=this.bindMatrix.toArray(),this.skeleton!==void 0&&(r(t.skeletons,this.skeleton),n.skeleton=this.skeleton.uuid)),this.material!==void 0)if(Array.isArray(this.material)){let o=[];for(let l=0,c=this.material.length;l<c;l++)o.push(r(t.materials,this.material[l]));n.material=o}else n.material=r(t.materials,this.material);if(this.children.length>0){n.children=[];for(let o=0;o<this.children.length;o++)n.children.push(this.children[o].toJSON(t).object)}if(this.animations.length>0){n.animations=[];for(let o=0;o<this.animations.length;o++){let l=this.animations[o];n.animations.push(r(t.animations,l))}}if(e){let o=a(t.geometries),l=a(t.materials),c=a(t.textures),h=a(t.images),f=a(t.shapes),u=a(t.skeletons),d=a(t.animations),p=a(t.nodes);o.length>0&&(i.geometries=o),l.length>0&&(i.materials=l),c.length>0&&(i.textures=c),h.length>0&&(i.images=h),f.length>0&&(i.shapes=f),u.length>0&&(i.skeletons=u),d.length>0&&(i.animations=d),p.length>0&&(i.nodes=p)}return i.object=n,i;function a(o){let l=[];for(let c in o){let h=o[c];delete h.metadata,l.push(h)}return l}}clone(t){return new this.constructor().copy(this,t)}copy(t,e=!0){if(this.name=t.name,this.up.copy(t.up),this.position.copy(t.position),this.rotation.order=t.rotation.order,this.quaternion.copy(t.quaternion),this.scale.copy(t.scale),this.pivot=t.pivot!==null?t.pivot.clone():null,this.matrix.copy(t.matrix),this.matrixWorld.copy(t.matrixWorld),this.matrixAutoUpdate=t.matrixAutoUpdate,this.matrixWorldAutoUpdate=t.matrixWorldAutoUpdate,this.matrixWorldNeedsUpdate=t.matrixWorldNeedsUpdate,this.layers.mask=t.layers.mask,this.visible=t.visible,this.castShadow=t.castShadow,this.receiveShadow=t.receiveShadow,this.frustumCulled=t.frustumCulled,this.renderOrder=t.renderOrder,this.static=t.static,this.animations=t.animations.slice(),this.userData=JSON.parse(JSON.stringify(t.userData)),e===!0)for(let i=0;i<t.children.length;i++){let n=t.children[i];this.add(n.clone())}return this}dispose(){this.dispatchEvent({type:"dispose"})}static get DEFAULT_MATRIX_AUTO_UPDATE(){return Tt('Object3D: "DEFAULT_MATRIX_AUTO_UPDATE" has been deprecated. Set "matrixAutoUpdate" per object instead.'),Ci}static set DEFAULT_MATRIX_AUTO_UPDATE(t){Tt('Object3D: "DEFAULT_MATRIX_AUTO_UPDATE" has been deprecated. Set "matrixAutoUpdate" per object instead.'),Ci=t}static get DEFAULT_MATRIX_WORLD_AUTO_UPDATE(){return Tt('Object3D: "DEFAULT_MATRIX_WORLD_AUTO_UPDATE" has been deprecated. Set "matrixWorldAutoUpdate" per object instead.'),Pi}static set DEFAULT_MATRIX_WORLD_AUTO_UPDATE(t){Tt('Object3D: "DEFAULT_MATRIX_WORLD_AUTO_UPDATE" has been deprecated. Set "matrixWorldAutoUpdate" per object instead.'),Pi=t}};Xe.DEFAULT_UP=new _(0,1,0);var f1={aliceblue:15792383,antiquewhite:16444375,aqua:65535,aquamarine:8388564,azure:15794175,beige:16119260,bisque:16770244,black:0,blanchedalmond:16772045,blue:255,blueviolet:9055202,brown:10824234,burlywood:14596231,cadetblue:6266528,chartreuse:8388352,chocolate:13789470,coral:16744272,cornflowerblue:6591981,cornsilk:16775388,crimson:14423100,cyan:65535,darkblue:139,darkcyan:35723,darkgoldenrod:12092939,darkgray:11119017,darkgreen:25600,darkgrey:11119017,darkkhaki:12433259,darkmagenta:9109643,darkolivegreen:5597999,darkorange:16747520,darkorchid:10040012,darkred:9109504,darksalmon:15308410,darkseagreen:9419919,darkslateblue:4734347,darkslategray:3100495,darkslategrey:3100495,darkturquoise:52945,darkviolet:9699539,deeppink:16716947,deepskyblue:49151,dimgray:6908265,dimgrey:6908265,dodgerblue:2003199,firebrick:11674146,floralwhite:16775920,forestgreen:2263842,fuchsia:16711935,gainsboro:14474460,ghostwhite:16316671,gold:16766720,goldenrod:14329120,gray:8421504,green:32768,greenyellow:11403055,grey:8421504,honeydew:15794160,hotpink:16738740,indianred:13458524,indigo:4915330,ivory:16777200,khaki:15787660,lavender:15132410,lavenderblush:16773365,lawngreen:8190976,lemonchiffon:16775885,lightblue:11393254,lightcoral:15761536,lightcyan:14745599,lightgoldenrodyellow:16448210,lightgray:13882323,lightgreen:9498256,lightgrey:13882323,lightpink:16758465,lightsalmon:16752762,lightseagreen:2142890,lightskyblue:8900346,lightslategray:7833753,lightslategrey:7833753,lightsteelblue:11584734,lightyellow:16777184,lime:65280,limegreen:3329330,linen:16445670,magenta:16711935,maroon:8388608,mediumaquamarine:6737322,mediumblue:205,mediumorchid:12211667,mediumpurple:9662683,mediumseagreen:3978097,mediumslateblue:8087790,mediumspringgreen:64154,mediumturquoise:4772300,mediumvioletred:13047173,midnightblue:1644912,mintcream:16121850,mistyrose:16770273,moccasin:16770229,navajowhite:16768685,navy:128,oldlace:16643558,olive:8421376,olivedrab:7048739,orange:16753920,orangered:16729344,orchid:14315734,palegoldenrod:15657130,palegreen:10025880,paleturquoise:11529966,palevioletred:14381203,papayawhip:16773077,peachpuff:16767673,peru:13468991,pink:16761035,plum:14524637,powderblue:11591910,purple:8388736,rebeccapurple:6697881,red:16711680,rosybrown:12357519,royalblue:4286945,saddlebrown:9127187,salmon:16416882,sandybrown:16032864,seagreen:3050327,seashell:16774638,sienna:10506797,silver:12632256,skyblue:8900331,slateblue:6970061,slategray:7372944,slategrey:7372944,snow:16775930,springgreen:65407,steelblue:4620980,tan:13808780,teal:32896,thistle:14204888,tomato:16737095,turquoise:4251856,violet:15631086,wheat:16113331,white:16777215,whitesmoke:16119285,yellow:16776960,yellowgreen:10145074},ft={h:0,s:0,l:0},Dt={h:0,s:0,l:0};function Ii(s,t,e){return e<0&&(e+=1),e>1&&(e-=1),e<1/6?s+(t-s)*6*e:e<1/2?t:e<2/3?s+(t-s)*6*(2/3-e):s}var W=class{constructor(t,e,i){return this.isColor=!0,this.r=1,this.g=1,this.b=1,this.set(t,e,i)}set(t,e,i){if(e===void 0&&i===void 0){let n=t;n&&n.isColor?this.copy(n):typeof n=="number"?this.setHex(n):typeof n=="string"&&this.setStyle(n)}else this.setRGB(t,e,i);return this}setScalar(t){return this.r=t,this.g=t,this.b=t,this}setHex(t,e=Q){return t=Math.floor(t),this.r=(t>>16&255)/255,this.g=(t>>8&255)/255,this.b=(t&255)/255,lt.colorSpaceToWorking(this,e),this}setRGB(t,e,i,n=lt.workingColorSpace){return this.r=t,this.g=e,this.b=i,lt.colorSpaceToWorking(this,n),this}setHSL(t,e,i,n=lt.workingColorSpace){if(t=xs(t,1),e=R(e,0,1),i=R(i,0,1),e===0)this.r=this.g=this.b=i;else{let r=i<=.5?i*(1+e):i+e-i*e,a=2*i-r;this.r=Ii(a,r,t+1/3),this.g=Ii(a,r,t),this.b=Ii(a,r,t-1/3)}return lt.colorSpaceToWorking(this,n),this}setStyle(t,e=Q){function i(r){r!==void 0&&parseFloat(r)<1&&J("Color: Alpha component of "+t+" will be ignored.")}let n;if(n=/^(\w+)\(([^\)]*)\)/.exec(t)){let r,a=n[1],o=n[2];switch(a){case"rgb":case"rgba":if(r=/^\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*(?:,\s*(\d+(?:\.\d+)?|\.\d+)\s*)?$/.exec(o))return i(r[4]),this.setRGB(Math.min(255,parseInt(r[1],10))/255,Math.min(255,parseInt(r[2],10))/255,Math.min(255,parseInt(r[3],10))/255,e);if(r=/^\s*(\d+(?:\.\d+)?|\.\d+)\%\s*,\s*(\d+(?:\.\d+)?|\.\d+)\%\s*,\s*(\d+(?:\.\d+)?|\.\d+)\%\s*(?:,\s*(\d+(?:\.\d+)?|\.\d+)\s*)?$/.exec(o))return i(r[4]),this.setRGB(Math.min(100,parseFloat(r[1]))/100,Math.min(100,parseFloat(r[2]))/100,Math.min(100,parseFloat(r[3]))/100,e);break;case"hsl":case"hsla":if(r=/^\s*([+-]?(?:\d+(?:\.\d+)?|\.\d+))\s*,\s*(\d+(?:\.\d+)?|\.\d+)\%\s*,\s*(\d+(?:\.\d+)?|\.\d+)\%\s*(?:,\s*(\d+(?:\.\d+)?|\.\d+)\s*)?$/.exec(o))return i(r[4]),this.setHSL(parseFloat(r[1])/360,parseFloat(r[2])/100,parseFloat(r[3])/100,e);break;default:J("Color: Unknown color model "+t)}}else if(n=/^\#([A-Fa-f\d]+)$/.exec(t)){let r=n[1],a=r.length;if(a===3)return this.setRGB(parseInt(r.charAt(0),16)/15,parseInt(r.charAt(1),16)/15,parseInt(r.charAt(2),16)/15,e);if(a===6)return this.setHex(parseInt(r,16),e);J("Color: Invalid hex color "+t)}else if(t&&t.length>0)return this.setColorName(t,e);return this}setColorName(t,e=Q){let i=f1[t.toLowerCase()];return i!==void 0?this.setHex(i,e):J("Color: Unknown color "+t),this}clone(){return new this.constructor(this.r,this.g,this.b)}copy(t){return this.r=t.r,this.g=t.g,this.b=t.b,this}copySRGBToLinear(t){return this.r=Mt(t.r),this.g=Mt(t.g),this.b=Mt(t.b),this}copyLinearToSRGB(t){return this.r=Kt(t.r),this.g=Kt(t.g),this.b=Kt(t.b),this}convertSRGBToLinear(){return this.copySRGBToLinear(this),this}convertLinearToSRGB(){return this.copyLinearToSRGB(this),this}getHex(t=Q){return lt.workingToColorSpace(K.copy(this),t),Math.round(R(K.r*255,0,255))*65536+Math.round(R(K.g*255,0,255))*256+Math.round(R(K.b*255,0,255))}getHexString(t=Q){return("000000"+this.getHex(t).toString(16)).slice(-6)}getHSL(t,e=lt.workingColorSpace){lt.workingToColorSpace(K.copy(this),e);let i=K.r,n=K.g,r=K.b,a=Math.max(i,n,r),o=Math.min(i,n,r),l,c,h=(o+a)/2;if(o===a)l=0,c=0;else{let f=a-o;switch(c=h<=.5?f/(a+o):f/(2-a-o),a){case i:l=(n-r)/f+(n<r?6:0);break;case n:l=(r-i)/f+2;break;case r:l=(i-n)/f+4;break}l/=6}return t.h=l,t.s=c,t.l=h,t}getRGB(t,e=lt.workingColorSpace){return lt.workingToColorSpace(K.copy(this),e),t.r=K.r,t.g=K.g,t.b=K.b,t}getStyle(t=Q){lt.workingToColorSpace(K.copy(this),t);let e=K.r,i=K.g,n=K.b;return t!==Q?`color(${t} ${e.toFixed(3)} ${i.toFixed(3)} ${n.toFixed(3)})`:`rgb(${Math.round(e*255)},${Math.round(i*255)},${Math.round(n*255)})`}offsetHSL(t,e,i){return this.getHSL(ft),this.setHSL(ft.h+t,ft.s+e,ft.l+i)}add(t){return this.r+=t.r,this.g+=t.g,this.b+=t.b,this}addColors(t,e){return this.r=t.r+e.r,this.g=t.g+e.g,this.b=t.b+e.b,this}addScalar(t){return this.r+=t,this.g+=t,this.b+=t,this}sub(t){return this.r=Math.max(0,this.r-t.r),this.g=Math.max(0,this.g-t.g),this.b=Math.max(0,this.b-t.b),this}multiply(t){return this.r*=t.r,this.g*=t.g,this.b*=t.b,this}multiplyScalar(t){return this.r*=t,this.g*=t,this.b*=t,this}lerp(t,e){return this.r+=(t.r-this.r)*e,this.g+=(t.g-this.g)*e,this.b+=(t.b-this.b)*e,this}lerpColors(t,e,i){return this.r=t.r+(e.r-t.r)*i,this.g=t.g+(e.g-t.g)*i,this.b=t.b+(e.b-t.b)*i,this}lerpHSL(t,e){this.getHSL(ft),t.getHSL(Dt),ft.s===0&&(ft.h=Dt.h),Dt.s===0&&(Dt.h=ft.h);let i=_i(ft.h,Dt.h,e),n=_i(ft.s,Dt.s,e),r=_i(ft.l,Dt.l,e);return this.setHSL(i,n,r),this}setFromVector3(t){return this.r=t.x,this.g=t.y,this.b=t.z,this}applyMatrix3(t){let e=this.r,i=this.g,n=this.b,r=t.elements;return this.r=r[0]*e+r[3]*i+r[6]*n,this.g=r[1]*e+r[4]*i+r[7]*n,this.b=r[2]*e+r[5]*i+r[8]*n,this}equals(t){return t.r===this.r&&t.g===this.g&&t.b===this.b}fromArray(t,e=0){return this.r=t[e],this.g=t[e+1],this.b=t[e+2],this}toArray(t=[],e=0){return t[e]=this.r,t[e+1]=this.g,t[e+2]=this.b,t}fromBufferAttribute(t,e){return this.r=t.getX(e),this.g=t.getY(e),this.b=t.getZ(e),this}toJSON(){return this.getHex()}*[Symbol.iterator](){yield this.r,yield this.g,yield this.b}},K=new W;W.NAMES=f1;var fe=class{constructor(t=new _(1/0,1/0,1/0),e=new _(-1/0,-1/0,-1/0)){this.isBox3=!0,this.min=t,this.max=e}set(t,e){return this.min.copy(t),this.max.copy(e),this}setFromArray(t){this.makeEmpty();for(let e=0,i=t.length;e<i;e+=3)this.expandByPoint(ut.fromArray(t,e));return this}setFromBufferAttribute(t){this.makeEmpty();for(let e=0,i=t.count;e<i;e++)this.expandByPoint(ut.fromBufferAttribute(t,e));return this}setFromPoints(t){this.makeEmpty();for(let e=0,i=t.length;e<i;e++)this.expandByPoint(t[e]);return this}setFromCenterAndSize(t,e){let i=ut.copy(e).multiplyScalar(.5);return this.min.copy(t).sub(i),this.max.copy(t).add(i),this}setFromObject(t,e=!1){return this.makeEmpty(),this.expandByObject(t,e)}clone(){return new this.constructor().copy(this)}copy(t){return this.min.copy(t.min),this.max.copy(t.max),this}makeEmpty(){return this.min.x=this.min.y=this.min.z=1/0,this.max.x=this.max.y=this.max.z=-1/0,this}isEmpty(){return this.max.x<this.min.x||this.max.y<this.min.y||this.max.z<this.min.z}getCenter(t){return this.isEmpty()?t.set(0,0,0):t.addVectors(this.min,this.max).multiplyScalar(.5)}getSize(t){return this.isEmpty()?t.set(0,0,0):t.subVectors(this.max,this.min)}expandByPoint(t){return this.min.min(t),this.max.max(t),this}expandByVector(t){return this.min.sub(t),this.max.add(t),this}expandByScalar(t){return this.min.addScalar(-t),this.max.addScalar(t),this}expandByObject(t,e=!1){t.updateWorldMatrix(!1,!1);let i=t.geometry;if(i!==void 0){let r=i.getAttribute("position");if(e===!0&&r!==void 0&&t.isInstancedMesh!==!0&&t.isBatchedMesh!==!0)for(let a=0,o=r.count;a<o;a++)t.isMesh===!0?t.getVertexPosition(a,ut):ut.fromBufferAttribute(r,a),ut.applyMatrix4(t.matrixWorld),this.expandByPoint(ut);else t.boundingBox!==void 0?(t.boundingBox===null&&t.computeBoundingBox(),ke.copy(t.boundingBox)):(i.boundingBox===null&&i.computeBoundingBox(),ke.copy(i.boundingBox)),ke.applyMatrix4(t.matrixWorld),this.union(ke)}let n=t.children;for(let r=0,a=n.length;r<a;r++)this.expandByObject(n[r],e);return this}containsPoint(t){return t.x>=this.min.x&&t.x<=this.max.x&&t.y>=this.min.y&&t.y<=this.max.y&&t.z>=this.min.z&&t.z<=this.max.z}containsBox(t){return this.min.x<=t.min.x&&t.max.x<=this.max.x&&this.min.y<=t.min.y&&t.max.y<=this.max.y&&this.min.z<=t.min.z&&t.max.z<=this.max.z}getParameter(t,e){return e.set((t.x-this.min.x)/(this.max.x-this.min.x),(t.y-this.min.y)/(this.max.y-this.min.y),(t.z-this.min.z)/(this.max.z-this.min.z))}intersectsBox(t){return t.max.x>=this.min.x&&t.min.x<=this.max.x&&t.max.y>=this.min.y&&t.min.y<=this.max.y&&t.max.z>=this.min.z&&t.min.z<=this.max.z}intersectsSphere(t){return t.isEmpty()?!1:(this.clampPoint(t.center,ut),ut.distanceToSquared(t.center)<=t.radius*t.radius)}intersectsPlane(t){let e,i;return t.normal.x>0?(e=t.normal.x*this.min.x,i=t.normal.x*this.max.x):(e=t.normal.x*this.max.x,i=t.normal.x*this.min.x),t.normal.y>0?(e+=t.normal.y*this.min.y,i+=t.normal.y*this.max.y):(e+=t.normal.y*this.max.y,i+=t.normal.y*this.min.y),t.normal.z>0?(e+=t.normal.z*this.min.z,i+=t.normal.z*this.max.z):(e+=t.normal.z*this.max.z,i+=t.normal.z*this.min.z),e<=-t.constant&&i>=-t.constant}intersectsTriangle(t){if(this.isEmpty()||(this.getCenter(re),ze.subVectors(this.max,re),Xt.subVectors(t.a,re),Yt.subVectors(t.b,re),Zt.subVectors(t.c,re),!Li(As,Xt,Yt,Zt,ze)))return!1;St.subVectors(Yt,Xt),Et.subVectors(Zt,Yt),Nt.subVectors(Xt,Zt);let e=[0,-St.z,St.y,0,-Et.z,Et.y,0,-Nt.z,Nt.y,St.z,0,-St.x,Et.z,0,-Et.x,Nt.z,0,-Nt.x,-St.y,St.x,0,-Et.y,Et.x,0,-Nt.y,Nt.x,0];return Li(e,Xt,Yt,Zt,ze)?(De.crossVectors(St,Et),e=[De.x,De.y,De.z],Li(e,Xt,Yt,Zt,ze)):!1}clampPoint(t,e){return e.copy(t).clamp(this.min,this.max)}distanceToPoint(t){return this.clampPoint(t,ut).distanceTo(t)}getBoundingSphere(t){return this.isEmpty()?t.makeEmpty():(this.getCenter(t.center),t.radius=this.getSize(ut).length()*.5),t}intersect(t){return this.min.max(t.min),this.max.min(t.max),this.isEmpty()&&this.makeEmpty(),this}union(t){return this.min.min(t.min),this.max.max(t.max),this}applyMatrix4(t){return this.isEmpty()?this:(yt[0].set(this.min.x,this.min.y,this.min.z).applyMatrix4(t),yt[1].set(this.min.x,this.min.y,this.max.z).applyMatrix4(t),yt[2].set(this.min.x,this.max.y,this.min.z).applyMatrix4(t),yt[3].set(this.min.x,this.max.y,this.max.z).applyMatrix4(t),yt[4].set(this.max.x,this.min.y,this.min.z).applyMatrix4(t),yt[5].set(this.max.x,this.min.y,this.max.z).applyMatrix4(t),yt[6].set(this.max.x,this.max.y,this.min.z).applyMatrix4(t),yt[7].set(this.max.x,this.max.y,this.max.z).applyMatrix4(t),this.setFromPoints(yt),this)}translate(t){return this.min.add(t),this.max.add(t),this}equals(t){return t.min.equals(this.min)&&t.max.equals(this.max)}toJSON(){return{min:this.min.toArray(),max:this.max.toArray()}}fromJSON(t){return this.min.fromArray(t.min),this.max.fromArray(t.max),this}},yt=[new _,new _,new _,new _,new _,new _,new _,new _],ut=new _,ke=new fe,Xt=new _,Yt=new _,Zt=new _,St=new _,Et=new _,Nt=new _,re=new _,ze=new _,De=new _,Ut=new _,As=[1,0,0,0,1,0,0,0,1];function Li(s,t,e,i,n){for(let r=0,a=s.length-3;r<=a;r+=3){Ut.fromArray(s,r);let o=n.x*Math.abs(Ut.x)+n.y*Math.abs(Ut.y)+n.z*Math.abs(Ut.z),l=t.dot(Ut),c=e.dot(Ut),h=i.dot(Ut);if(Math.max(-Math.max(l,c,h),Math.min(l,c,h))>o)return!1}return!0}var Rs=new fe,ae=new _,ki=new _,ue=class{constructor(t=new _,e=-1){this.isSphere=!0,this.center=t,this.radius=e}set(t,e){return this.center.copy(t),this.radius=e,this}setFromPoints(t,e){let i=this.center;e!==void 0?i.copy(e):Rs.setFromPoints(t).getCenter(i);let n=0;for(let r=0,a=t.length;r<a;r++)n=Math.max(n,i.distanceToSquared(t[r]));return this.radius=Math.sqrt(n),this}copy(t){return this.center.copy(t.center),this.radius=t.radius,this}isEmpty(){return this.radius<0}makeEmpty(){return this.center.set(0,0,0),this.radius=-1,this}containsPoint(t){return this.radius>=0&&t.distanceToSquared(this.center)<=this.radius*this.radius}distanceToPoint(t){return t.distanceTo(this.center)-this.radius}intersectsSphere(t){if(this.isEmpty()||t.isEmpty())return!1;let e=this.radius+t.radius;return t.center.distanceToSquared(this.center)<=e*e}intersectsBox(t){return t.intersectsSphere(this)}intersectsPlane(t){return Math.abs(t.distanceToPoint(this.center))<=this.radius}clampPoint(t,e){let i=this.center.distanceToSquared(t);return e.copy(t),i>this.radius*this.radius&&(e.sub(this.center).normalize(),e.multiplyScalar(this.radius).add(this.center)),e}getBoundingBox(t){return this.isEmpty()?(t.makeEmpty(),t):(t.set(this.center,this.center),t.expandByScalar(this.radius),t)}applyMatrix4(t){return this.center.applyMatrix4(t),this.radius=this.radius*t.getMaxScaleOnAxis(),this}translate(t){return this.center.add(t),this}expandByPoint(t){if(this.isEmpty())return this.center.copy(t),this.radius=0,this;ae.subVectors(t,this.center);let e=ae.lengthSq();if(e>this.radius*this.radius){let i=Math.sqrt(e),n=(i-this.radius)*.5;this.center.addScaledVector(ae,n/i),this.radius+=n}return this}union(t){return t.isEmpty()?this:this.isEmpty()?(this.copy(t),this):(this.center.equals(t.center)===!0?this.radius=Math.max(this.radius,t.radius):(ki.subVectors(t.center,this.center).setLength(t.radius),this.expandByPoint(ae.copy(t.center).add(ki)),this.expandByPoint(ae.copy(t.center).sub(ki))),this)}equals(t){return t.center.equals(this.center)&&t.radius===this.radius}clone(){return new this.constructor().copy(this)}toJSON(){return{radius:this.radius,center:this.center.toArray()}}fromJSON(t){return this.radius=t.radius,this.center.fromArray(t.center),this}};var At=class extends mt{constructor(t=null,e=1,i=1,n,r,a,o,l,c=Vi,h=Vi,f,u){super(null,a,o,l,c,h,n,r,f,u),this.isDataTexture=!0,this.image={data:t,width:e,height:i},this.generateMipmaps=!1,this.flipY=!1,this.unpackAlignment=1}};function u1(s){let t={};for(let e in s){t[e]={};for(let i in s[e]){let n=s[e][i];if(e1(n))n.isRenderTargetTexture?(J("UniformsUtils: Textures of render targets cannot be cloned via cloneUniforms() or mergeUniforms()."),t[e][i]=null):t[e][i]=n.clone();else if(Array.isArray(n))if(e1(n[0])){let r=[];for(let a=0,o=n.length;a<o;a++)r[a]=n[a].clone();t[e][i]=r}else t[e][i]=n.slice();else t[e][i]=n}}return t}function tt(s){let t={};for(let e=0;e<s.length;e++){let i=u1(s[e]);for(let n in i)t[n]=i[n]}return t}function e1(s){return s&&(s.isColor||s.isMatrix3||s.isMatrix4||s.isVector2||s.isVector3||s.isVector4||s.isTexture||s.isQuaternion)}function jt(s,t){return!s||s.constructor===t?s:typeof t.BYTES_PER_ELEMENT=="number"?new t(s):Array.prototype.slice.call(s)}function Ne(s){return s!==void 0&&s.inTangents!==void 0&&s.outTangents!==void 0}var Rt=class{constructor(t,e,i,n){this.parameterPositions=t,this._cachedIndex=0,this.resultBuffer=n!==void 0?n:new e.constructor(i),this.sampleValues=e,this.valueSize=i,this.settings=null,this.DefaultSettings_={}}evaluate(t){let e=this.parameterPositions,i=this._cachedIndex,n=e[i],r=e[i-1];i:{t:{let a;e:{n:if(!(t<n)){for(let o=i+2;;){if(n===void 0){if(t<r)break n;return i=e.length,this._cachedIndex=i,this.copySampleValue_(i-1)}if(i===o)break;if(r=n,n=e[++i],t<n)break t}a=e.length;break e}if(!(t>=r)){let o=e[1];t<o&&(i=2,r=o);for(let l=i-2;;){if(r===void 0)return this._cachedIndex=0,this.copySampleValue_(0);if(i===l)break;if(n=r,r=e[--i-1],t>=r)break t}a=i,i=0;break e}break i}for(;i<a;){let o=i+a>>>1;t<e[o]?a=o:i=o+1}if(n=e[i],r=e[i-1],r===void 0)return this._cachedIndex=0,this.copySampleValue_(0);if(n===void 0)return i=e.length,this._cachedIndex=i,this.copySampleValue_(i-1)}this._cachedIndex=i,this.intervalChanged_(i,r,n)}return this.interpolate_(i,r,t,n)}getSettings_(){return this.settings||this.DefaultSettings_}copySampleValue_(t){let e=this.resultBuffer,i=this.sampleValues,n=this.valueSize,r=t*n;for(let a=0;a!==n;++a)e[a]=i[r+a];return e}interpolate_(){throw new Error("THREE.Interpolant: Call to abstract method.")}intervalChanged_(){}},Ye=class extends Rt{constructor(t,e,i,n){super(t,e,i,n),this._weightPrev=-0,this._offsetPrev=-0,this._weightNext=-0,this._offsetNext=-0,this.DefaultSettings_={endingStart:qi,endingEnd:qi}}intervalChanged_(t,e,i){let n=this.parameterPositions,r=t-2,a=t+1,o=n[r],l=n[a];if(o===void 0)switch(this.getSettings_().endingStart){case Xi:r=t,o=2*e-i;break;case Yi:r=n.length-2,o=e+n[r]-n[r+1];break;default:r=t,o=i}if(l===void 0)switch(this.getSettings_().endingEnd){case Xi:a=t,l=2*i-e;break;case Yi:a=1,l=i+n[1]-n[0];break;default:a=t-1,l=e}let c=(i-e)*.5,h=this.valueSize;this._weightPrev=c/(e-o),this._weightNext=c/(l-i),this._offsetPrev=r*h,this._offsetNext=a*h}interpolate_(t,e,i,n){let r=this.resultBuffer,a=this.sampleValues,o=this.valueSize,l=t*o,c=l-o,h=this._offsetPrev,f=this._offsetNext,u=this._weightPrev,d=this._weightNext,p=(i-e)/(n-e),m=p*p,x=m*p,g=-u*x+2*u*m-u*p,v=(1+u)*x+(-1.5-2*u)*m+(-.5+u)*p+1,w=(-1-d)*x+(1.5+d)*m+.5*p,M=d*x-d*m;for(let S=0;S!==o;++S)r[S]=g*a[h+S]+v*a[c+S]+w*a[l+S]+M*a[f+S];return r}},Ze=class extends Rt{constructor(t,e,i,n){super(t,e,i,n)}interpolate_(t,e,i,n){let r=this.resultBuffer,a=this.sampleValues,o=this.valueSize,l=t*o,c=l-o,h=(i-e)/(n-e),f=1-h;for(let u=0;u!==o;++u)r[u]=a[c+u]*f+a[l+u]*h;return r}},je=class extends Rt{constructor(t,e,i,n){super(t,e,i,n)}interpolate_(t){return this.copySampleValue_(t-1)}},Ke=class extends Rt{interpolate_(t,e,i,n){let r=this.resultBuffer,a=this.sampleValues,o=this.valueSize,l=t*o,c=l-o,h=this.inTangents,f=this.outTangents;if(!h||!f){let p=(i-e)/(n-e),m=1-p;for(let x=0;x!==o;++x)r[x]=a[c+x]*m+a[l+x]*p;return r}let u=o*2,d=t-1;for(let p=0;p!==o;++p){let m=a[c+p],x=a[l+p],g=d*u+p*2,v=f[g],w=f[g+1],M=t*u+p*2,S=h[M],b=h[M+1],E=Ps(i,e,v,S,n);r[p]=d1(E,m,w,b,x)}return r}};function d1(s,t,e,i,n){let r=1-s;return r*r*r*t+3*r*r*s*e+3*r*s*s*i+s*s*s*n}function Cs(s,t,e,i,n){let r=1-s;return 3*r*r*(e-t)+6*r*s*(i-e)+3*s*s*(n-i)}function Ps(s,t,e,i,n){let r=(s-t)/(n-t);for(let a=0;a<8;a++){let o=d1(r,t,e,i,n)-s;if(Math.abs(o)<1e-10)break;let l=Cs(r,t,e,i,n);if(Math.abs(l)<1e-10)break;r=Math.max(0,Math.min(1,r-o/l))}return r}var at=class{constructor(t,e,i,n){if(t===void 0)throw new Error("THREE.KeyframeTrack: track name is undefined");if(e===void 0||e.length===0)throw new Error("THREE.KeyframeTrack: no keyframes in track named "+t);this.name=t,this.times=jt(e,this.TimeBufferType),this.values=jt(i,this.ValueBufferType),this.setInterpolation(n||this.DefaultInterpolation)}static toJSON(t){let e=t.constructor,i;if(e.toJSON!==this.toJSON)i=e.toJSON(t);else{i={name:t.name,times:jt(t.times,Array),values:jt(t.values,Array)};let n=t.getInterpolation();n!==t.DefaultInterpolation&&(i.interpolation=n),Ne(t.settings)&&(i.settings={inTangents:jt(t.settings.inTangents,Array),outTangents:jt(t.settings.outTangents,Array)})}return i.type=t.ValueTypeName,i}InterpolantFactoryMethodDiscrete(t){return new je(this.times,this.values,this.getValueSize(),t)}InterpolantFactoryMethodLinear(t){return new Ze(this.times,this.values,this.getValueSize(),t)}InterpolantFactoryMethodSmooth(t){return new Ye(this.times,this.values,this.getValueSize(),t)}InterpolantFactoryMethodBezier(t){let e=new Ke(this.times,this.values,this.getValueSize(),t);return this.settings&&(e.inTangents=this.settings.inTangents,e.outTangents=this.settings.outTangents),e}setInterpolation(t){let e;switch(t){case ce:e=this.InterpolantFactoryMethodDiscrete;break;case He:e=this.InterpolantFactoryMethodLinear;break;case Fe:e=this.InterpolantFactoryMethodSmooth;break;case Wi:e=this.InterpolantFactoryMethodBezier;break}if(e===void 0){let i="unsupported interpolation for "+this.ValueTypeName+" keyframe track named "+this.name;if(this.createInterpolant===void 0)if(t!==this.DefaultInterpolation)this.setInterpolation(this.DefaultInterpolation);else throw new Error(i);return J("KeyframeTrack:",i),this}return this.createInterpolant=e,this}getInterpolation(){switch(this.createInterpolant){case this.InterpolantFactoryMethodDiscrete:return ce;case this.InterpolantFactoryMethodLinear:return He;case this.InterpolantFactoryMethodSmooth:return Fe;case this.InterpolantFactoryMethodBezier:return Wi}}getValueSize(){return this.values.length/this.times.length}shift(t){if(t!==0){let e=this.times;for(let i=0,n=e.length;i!==n;++i)e[i]+=t;Ne(this.settings)&&(i1(this.settings.inTangents,t),i1(this.settings.outTangents,t))}return this}scale(t){if(t!==1){let e=this.times;for(let i=0,n=e.length;i!==n;++i)e[i]*=t;Ne(this.settings)&&(n1(this.settings.inTangents,t),n1(this.settings.outTangents,t))}return this}trim(t,e){let i=this.times,n=i.length,r=0,a=n-1;for(;r!==n&&i[r]<t;)++r;for(;a!==-1&&i[a]>e;)--a;if(++a,r!==0||a!==n){r>=a&&(a=Math.max(a,1),r=a-1);let o=this.getValueSize();this.times=i.slice(r,a),this.values=this.values.slice(r*o,a*o)}return this}validate(){let t=!0,e=this.getValueSize();e-Math.floor(e)!==0&&(V("KeyframeTrack: Invalid value size in track.",this),t=!1);let i=this.times,n=this.values,r=i.length;r===0&&(V("KeyframeTrack: Track is empty.",this),t=!1);let a=null;for(let o=0;o!==r;o++){let l=i[o];if(typeof l=="number"&&isNaN(l)){V("KeyframeTrack: Time is not a valid number.",this,o,l),t=!1;break}if(a!==null&&a>l){V("KeyframeTrack: Out of order keys.",this,o,l,a),t=!1;break}a=l}if(n!==void 0&&ps(n))for(let o=0,l=n.length;o!==l;++o){let c=n[o];if(isNaN(c)){V("KeyframeTrack: Value is not a valid number.",this,o,c),t=!1;break}}return t}optimize(){let t=this.times.slice(),e=this.values.slice(),i=this.getValueSize(),n=this.getInterpolation()===Fe,r=t.length-1,a=1;for(let o=1;o<r;++o){let l=!1,c=t[o],h=t[o+1];if(c!==h&&(o!==1||c!==t[0]))if(n)l=!0;else{let f=o*i,u=f-i,d=f+i;for(let p=0;p!==i;++p){let m=e[f+p];if(m!==e[u+p]||m!==e[d+p]){l=!0;break}}}if(l){if(o!==a){t[a]=t[o];let f=o*i,u=a*i;for(let d=0;d!==i;++d)e[u+d]=e[f+d]}++a}}if(r>0){t[a]=t[r];for(let o=r*i,l=a*i,c=0;c!==i;++c)e[l+c]=e[o+c];++a}return a!==t.length?(this.times=t.slice(0,a),this.values=e.slice(0,a*i)):(this.times=t,this.values=e),this}clone(){let t=this.times.slice(),e=this.values.slice(),i=this.constructor,n=new i(this.name,t,e);return n.createInterpolant=this.createInterpolant,Ne(this.settings)&&(n.settings={inTangents:this.settings.inTangents.slice(),outTangents:this.settings.outTangents.slice()}),n}};function i1(s,t){for(let e=0,i=s.length;e!==i;e+=2)s[e]+=t}function n1(s,t){for(let e=0,i=s.length;e!==i;e+=2)s[e]*=t}at.prototype.ValueTypeName="";at.prototype.TimeBufferType=Float32Array;at.prototype.ValueBufferType=Float32Array;at.prototype.DefaultInterpolation=He;var Ct=class extends at{constructor(t,e,i){super(t,e,i)}};Ct.prototype.ValueTypeName="bool";Ct.prototype.ValueBufferType=Array;Ct.prototype.DefaultInterpolation=ce;Ct.prototype.InterpolantFactoryMethodLinear=void 0;Ct.prototype.InterpolantFactoryMethodSmooth=void 0;var Je=class extends at{constructor(t,e,i,n){super(t,e,i,n)}};Je.prototype.ValueTypeName="color";var $e=class extends at{constructor(t,e,i,n){super(t,e,i,n)}};$e.prototype.ValueTypeName="number";var Qe=class extends Rt{constructor(t,e,i,n){super(t,e,i,n)}interpolate_(t,e,i,n){let r=this.resultBuffer,a=this.sampleValues,o=this.valueSize,l=(i-e)/(n-e),c=t*o;for(let h=c+o;c!==h;c+=4)rt.slerpFlat(r,0,a,c-o,a,c,l);return r}},de=class extends at{constructor(t,e,i,n){super(t,e,i,n)}InterpolantFactoryMethodLinear(t){return new Qe(this.times,this.values,this.getValueSize(),t)}};de.prototype.ValueTypeName="quaternion";de.prototype.InterpolantFactoryMethodSmooth=void 0;var Pt=class extends at{constructor(t,e,i){super(t,e,i)}};Pt.prototype.ValueTypeName="string";Pt.prototype.ValueBufferType=Array;Pt.prototype.DefaultInterpolation=ce;Pt.prototype.InterpolantFactoryMethodLinear=void 0;Pt.prototype.InterpolantFactoryMethodSmooth=void 0;var ti=class extends at{constructor(t,e,i,n){super(t,e,i,n)}};ti.prototype.ValueTypeName="vector";var ei=class{constructor(t,e,i){let n=this,r=!1,a=0,o=0,l,c=[];this.onStart=void 0,this.onLoad=t,this.onProgress=e,this.onError=i,this._abortController=null,this.itemStart=function(h){o++,r===!1&&n.onStart!==void 0&&n.onStart(h,a,o),r=!0},this.itemEnd=function(h){a++,n.onProgress!==void 0&&n.onProgress(h,a,o),a===o&&(r=!1,n.onLoad!==void 0&&n.onLoad())},this.itemError=function(h){n.onError!==void 0&&n.onError(h)},this.resolveURL=function(h){return h=h.normalize("NFC"),l?l(h):h},this.setURLModifier=function(h){return l=h,this},this.addHandler=function(h,f){return c.push(h,f),this},this.removeHandler=function(h){let f=c.indexOf(h);return f!==-1&&c.splice(f,2),this},this.getHandler=function(h){for(let f=0,u=c.length;f<u;f+=2){let d=c[f],p=c[f+1];if(d.global&&(d.lastIndex=0),d.test(h))return p}return null},this.abort=function(){return this.abortController.abort(),this._abortController=null,this}}get abortController(){return this._abortController||(this._abortController=new AbortController),this._abortController}},p1=new ei,ii=class{constructor(t){this.manager=t!==void 0?t:p1,this.crossOrigin="anonymous",this.withCredentials=!1,this.path="",this.resourcePath="",this.requestHeader={},this.priority="auto",this.cache="default",typeof __THREE_DEVTOOLS__<"u"&&__THREE_DEVTOOLS__.dispatchEvent(new CustomEvent("observe",{detail:this}))}load(){}loadAsync(t,e){let i=this;return new Promise(function(n,r){i.load(t,n,e,r)})}parse(){}setCrossOrigin(t){return this.crossOrigin=t,this}setWithCredentials(t){return this.withCredentials=t,this}setPath(t){return this.path=t,this}setResourcePath(t){return this.resourcePath=t,this}setRequestHeader(t){return this.requestHeader=t,this}setPriority(t){return this.priority=t,this}setCache(t){return this.cache=t,this}abort(){return this}};ii.DEFAULT_MATERIAL_NAME="__DEFAULT";var hn="\\[\\]\\.:\\/",Is=new RegExp("["+hn+"]","g"),fn="[^"+hn+"]",Ls="[^"+hn.replace("\\.","")+"]",ks=/((?:WC+[\/:])*)/.source.replace("WC",fn),zs=/(WCOD+)?/.source.replace("WCOD",Ls),Ds=/(?:\.(WC+)(?:\[(.+)\])?)?/.source.replace("WC",fn),Ns=/\.(WC+)(?:\[(.+)\])?/.source.replace("WC",fn),Us=new RegExp("^"+ks+zs+Ds+Ns+"$"),Fs=["material","materials","bones","map"],Ue=["__proto__","constructor","prototype"],$i=class{constructor(t,e,i){let n=i||U.parseTrackName(e);this._targetGroup=t,this._bindings=t.subscribe_(e,n)}getValue(t,e){this.bind();let i=this._targetGroup.nCachedObjects_,n=this._bindings[i];n!==void 0&&n.getValue(t,e)}setValue(t,e){let i=this._bindings;for(let n=this._targetGroup.nCachedObjects_,r=i.length;n!==r;++n)i[n].setValue(t,e)}bind(){let t=this._bindings;for(let e=this._targetGroup.nCachedObjects_,i=t.length;e!==i;++e)t[e].bind()}unbind(){let t=this._bindings;for(let e=this._targetGroup.nCachedObjects_,i=t.length;e!==i;++e)t[e].unbind()}},U=class s{constructor(t,e,i){this.path=e,this.parsedPath=i||s.parseTrackName(e),this.node=s.findNode(t,this.parsedPath.nodeName),this.rootNode=t,this.getValue=this._getValue_unbound,this.setValue=this._setValue_unbound}static create(t,e,i){return t&&t.isAnimationObjectGroup?new s.Composite(t,e,i):new s(t,e,i)}static sanitizeNodeName(t){return t.replace(/\s/g,"_").replace(Is,"")}static parseTrackName(t){let e=Us.exec(t);if(e===null)throw new Error("THREE.PropertyBinding: Cannot parse trackName: "+t);let i={nodeName:e[2],objectName:e[3],objectIndex:e[4],propertyName:e[5],propertyIndex:e[6]},n=i.nodeName&&i.nodeName.lastIndexOf(".");if(n!==void 0&&n!==-1){let r=i.nodeName.substring(n+1);Fs.indexOf(r)!==-1&&(i.nodeName=i.nodeName.substring(0,n),i.objectName=r)}if(i.propertyName===null||i.propertyName.length===0)throw new Error("THREE.PropertyBinding: can not parse propertyName from trackName: "+t);return i}static findNode(t,e){if(e===void 0||e===""||e==="."||e===-1||e===t.name||e===t.uuid)return t;if(t.skeleton){let i=t.skeleton.getBoneByName(e);if(i!==void 0)return i}if(t.children){let i=function(r){for(let a=0;a<r.length;a++){let o=r[a];if(o.name===e||o.uuid===e)return o;let l=i(o.children);if(l)return l}return null},n=i(t.children);if(n)return n}return null}_getValue_unavailable(){}_setValue_unavailable(){}_getValue_direct(t,e){t[e]=this.targetObject[this.propertyName]}_getValue_array(t,e){let i=this.resolvedProperty;for(let n=0,r=i.length;n!==r;++n)t[e++]=i[n]}_getValue_arrayElement(t,e){t[e]=this.resolvedProperty[this.propertyIndex]}_getValue_toArray(t,e){this.resolvedProperty.toArray(t,e)}_setValue_direct(t,e){this.targetObject[this.propertyName]=t[e]}_setValue_direct_setNeedsUpdate(t,e){this.targetObject[this.propertyName]=t[e],this.targetObject.needsUpdate=!0}_setValue_direct_setMatrixWorldNeedsUpdate(t,e){this.targetObject[this.propertyName]=t[e],this.targetObject.matrixWorldNeedsUpdate=!0}_setValue_array(t,e){let i=this.resolvedProperty;for(let n=0,r=i.length;n!==r;++n)i[n]=t[e++]}_setValue_array_setNeedsUpdate(t,e){let i=this.resolvedProperty;for(let n=0,r=i.length;n!==r;++n)i[n]=t[e++];this.targetObject.needsUpdate=!0}_setValue_array_setMatrixWorldNeedsUpdate(t,e){let i=this.resolvedProperty;for(let n=0,r=i.length;n!==r;++n)i[n]=t[e++];this.targetObject.matrixWorldNeedsUpdate=!0}_setValue_arrayElement(t,e){this.resolvedProperty[this.propertyIndex]=t[e]}_setValue_arrayElement_setNeedsUpdate(t,e){this.resolvedProperty[this.propertyIndex]=t[e],this.targetObject.needsUpdate=!0}_setValue_arrayElement_setMatrixWorldNeedsUpdate(t,e){this.resolvedProperty[this.propertyIndex]=t[e],this.targetObject.matrixWorldNeedsUpdate=!0}_setValue_fromArray(t,e){this.resolvedProperty.fromArray(t,e)}_setValue_fromArray_setNeedsUpdate(t,e){this.resolvedProperty.fromArray(t,e),this.targetObject.needsUpdate=!0}_setValue_fromArray_setMatrixWorldNeedsUpdate(t,e){this.resolvedProperty.fromArray(t,e),this.targetObject.matrixWorldNeedsUpdate=!0}_getValue_unbound(t,e){this.bind(),this.getValue(t,e)}_setValue_unbound(t,e){this.bind(),this.setValue(t,e)}bind(){let t=this.node,e=this.parsedPath,i=e.objectName,n=e.propertyName,r=e.propertyIndex;if(t||(t=s.findNode(this.rootNode,e.nodeName),this.node=t),this.getValue=this._getValue_unavailable,this.setValue=this._setValue_unavailable,!t){J("PropertyBinding: No target node found for track: "+this.path+".");return}if(Ue.includes(i)||Ue.includes(e.objectIndex)||Ue.includes(n)||Ue.includes(r)){V("PropertyBinding: Can not bind to unsafe property for track: "+this.path+".");return}if(i){let c=e.objectIndex;switch(i){case"materials":if(!t.material){V("PropertyBinding: Can not bind to material as node does not have a material.",this);return}if(!t.material.materials){V("PropertyBinding: Can not bind to material.materials as node.material does not have a materials array.",this);return}t=t.material.materials;break;case"bones":if(!t.skeleton){V("PropertyBinding: Can not bind to bones as node does not have a skeleton.",this);return}t=t.skeleton.bones;for(let h=0;h<t.length;h++)if(t[h].name===c){c=h;break}break;case"map":if("map"in t){t=t.map;break}if(!t.material){V("PropertyBinding: Can not bind to material as node does not have a material.",this);return}if(!t.material.map){V("PropertyBinding: Can not bind to material.map as node.material does not have a map.",this);return}t=t.material.map;break;default:if(t[i]===void 0){V("PropertyBinding: Can not bind to objectName of node undefined.",this);return}t=t[i]}if(c!==void 0){if(t[c]===void 0){V("PropertyBinding: Trying to bind to objectIndex of objectName, but is undefined.",this,t);return}t=t[c]}}let a=t[n];if(a===void 0){let c=e.nodeName;V("PropertyBinding: Trying to update property for track: "+c+"."+n+" but it wasn't found.",t);return}let o=this.Versioning.None;this.targetObject=t,t.isMaterial===!0?o=this.Versioning.NeedsUpdate:t.isObject3D===!0&&(o=this.Versioning.MatrixWorldNeedsUpdate);let l=this.BindingType.Direct;if(r!==void 0){if(n==="morphTargetInfluences"){if(!t.geometry){V("PropertyBinding: Can not bind to morphTargetInfluences because node does not have a geometry.",this);return}if(!t.geometry.morphAttributes){V("PropertyBinding: Can not bind to morphTargetInfluences because node does not have a geometry.morphAttributes.",this);return}t.morphTargetDictionary[r]!==void 0&&(r=t.morphTargetDictionary[r])}if(a[r]===void 0){V("PropertyBinding: Trying to update property index for track: "+this.path+" but it wasn't found.",t);return}l=this.BindingType.ArrayElement,this.resolvedProperty=a,this.propertyIndex=r}else a.fromArray!==void 0&&a.toArray!==void 0?(l=this.BindingType.HasFromToArray,this.resolvedProperty=a):Array.isArray(a)?(l=this.BindingType.EntireArray,this.resolvedProperty=a):this.propertyName=n;this.getValue=this.GetterByBindingType[l],this.setValue=this.SetterByBindingTypeAndVersioning[l][o]}unbind(){this.node=null,this.getValue=this._getValue_unbound,this.setValue=this._setValue_unbound}};U.Composite=$i;U.prototype.BindingType={Direct:0,EntireArray:1,ArrayElement:2,HasFromToArray:3};U.prototype.Versioning={None:0,NeedsUpdate:1,MatrixWorldNeedsUpdate:2};U.prototype.GetterByBindingType=[U.prototype._getValue_direct,U.prototype._getValue_array,U.prototype._getValue_arrayElement,U.prototype._getValue_toArray];U.prototype.SetterByBindingTypeAndVersioning=[[U.prototype._setValue_direct,U.prototype._setValue_direct_setNeedsUpdate,U.prototype._setValue_direct_setMatrixWorldNeedsUpdate],[U.prototype._setValue_array,U.prototype._setValue_array_setNeedsUpdate,U.prototype._setValue_array_setMatrixWorldNeedsUpdate],[U.prototype._setValue_arrayElement,U.prototype._setValue_arrayElement_setNeedsUpdate,U.prototype._setValue_arrayElement_setMatrixWorldNeedsUpdate],[U.prototype._setValue_fromArray,U.prototype._setValue_fromArray_setNeedsUpdate,U.prototype._setValue_fromArray_setMatrixWorldNeedsUpdate]];var $0=new Float32Array(1);var gn=class gn{constructor(t,e,i,n){this.elements=[1,0,0,1],t!==void 0&&this.set(t,e,i,n)}identity(){return this.set(1,0,0,1),this}fromArray(t,e=0){for(let i=0;i<4;i++)this.elements[i]=t[i+e];return this}set(t,e,i,n){let r=this.elements;return r[0]=t,r[2]=e,r[1]=i,r[3]=n,this}};gn.prototype.isMatrix2=!0;var Qi=gn;typeof __THREE_DEVTOOLS__<"u"&&__THREE_DEVTOOLS__.dispatchEvent(new CustomEvent("register",{detail:{revision:"188"}}));typeof window<"u"&&(window.__THREE__?J("WARNING: Multiple instances of Three.js being imported."):window.__THREE__="188");var nr=`#ifdef USE_ALPHAHASH
	if ( diffuseColor.a < getAlphaHashThreshold( vPosition ) ) discard;
#endif`,sr=`#ifdef USE_ALPHAHASH
	const float ALPHA_HASH_SCALE = 0.05;
	float hash2D( vec2 value ) {
		return fract( 1.0e4 * sin( 17.0 * value.x + 0.1 * value.y ) * ( 0.1 + abs( sin( 13.0 * value.y + value.x ) ) ) );
	}
	float hash3D( vec3 value ) {
		return hash2D( vec2( hash2D( value.xy ), value.z ) );
	}
	float getAlphaHashThreshold( vec3 position ) {
		float maxDeriv = max(
			length( dFdx( position.xyz ) ),
			length( dFdy( position.xyz ) )
		);
		float pixScale = 1.0 / ( ALPHA_HASH_SCALE * maxDeriv );
		vec2 pixScales = vec2(
			exp2( floor( log2( pixScale ) ) ),
			exp2( ceil( log2( pixScale ) ) )
		);
		vec2 alpha = vec2(
			hash3D( floor( pixScales.x * position.xyz ) ),
			hash3D( floor( pixScales.y * position.xyz ) )
		);
		float lerpFactor = fract( log2( pixScale ) );
		float x = ( 1.0 - lerpFactor ) * alpha.x + lerpFactor * alpha.y;
		float a = min( lerpFactor, 1.0 - lerpFactor );
		vec3 cases = vec3(
			x * x / ( 2.0 * a * ( 1.0 - a ) ),
			( x - 0.5 * a ) / ( 1.0 - a ),
			1.0 - ( ( 1.0 - x ) * ( 1.0 - x ) / ( 2.0 * a * ( 1.0 - a ) ) )
		);
		float threshold = ( x < ( 1.0 - a ) )
			? ( ( x < a ) ? cases.x : cases.y )
			: cases.z;
		return clamp( threshold , 1.0e-6, 1.0 );
	}
#endif`,rr=`#ifdef USE_ALPHAMAP
	diffuseColor.a *= texture2D( alphaMap, vAlphaMapUv ).g;
#endif`,ar=`#ifdef USE_ALPHAMAP
	uniform sampler2D alphaMap;
#endif`,or=`#ifdef USE_ALPHATEST
	#ifdef ALPHA_TO_COVERAGE
	diffuseColor.a = smoothstep( alphaTest, alphaTest + fwidth( diffuseColor.a ), diffuseColor.a );
	if ( diffuseColor.a == 0.0 ) discard;
	#else
	if ( diffuseColor.a < alphaTest ) discard;
	#endif
#endif`,lr=`#ifdef USE_ALPHATEST
	uniform float alphaTest;
#endif`,cr=`#ifdef USE_AOMAP
	float ambientOcclusion = ( texture2D( aoMap, vAoMapUv ).r - 1.0 ) * aoMapIntensity + 1.0;
	#if defined( STANDARD )
		reflectedLight.indirectDiffuse *= computeMultiBounceOcclusion( ambientOcclusion, material.diffuseContribution );
	#else
		reflectedLight.indirectDiffuse *= ambientOcclusion;
	#endif
	#if defined( USE_CLEARCOAT ) 
		clearcoatSpecularIndirect *= computeSpecularOcclusion( saturate( dot( geometryClearcoatNormal, geometryViewDir ) ), ambientOcclusion, material.clearcoatRoughness );
	#endif
	#if defined( USE_SHEEN ) 
		sheenSpecularIndirect *= ambientOcclusion;
	#endif
	#if defined( STANDARD )
		float dotNV = saturate( dot( geometryNormal, geometryViewDir ) );
		float specularOcclusion = computeSpecularOcclusion( dotNV, ambientOcclusion, material.roughness );
		reflectedLight.indirectSpecular *= computeMultiBounceOcclusion( specularOcclusion, material.specularColorBlended );
	#endif
#endif`,hr=`#ifdef USE_AOMAP
	uniform sampler2D aoMap;
	uniform float aoMapIntensity;
#endif`,fr=`#ifdef USE_BATCHING
	#if ! defined( GL_ANGLE_multi_draw )
	#define gl_DrawID _gl_DrawID
	uniform int _gl_DrawID;
	#endif
	uniform highp sampler2D batchingTexture;
	uniform highp usampler2D batchingIdTexture;
	mat4 getBatchingMatrix( const in float i ) {
		int size = textureSize( batchingTexture, 0 ).x;
		int j = int( i ) * 4;
		int x = j % size;
		int y = j / size;
		vec4 v1 = texelFetch( batchingTexture, ivec2( x, y ), 0 );
		vec4 v2 = texelFetch( batchingTexture, ivec2( x + 1, y ), 0 );
		vec4 v3 = texelFetch( batchingTexture, ivec2( x + 2, y ), 0 );
		vec4 v4 = texelFetch( batchingTexture, ivec2( x + 3, y ), 0 );
		return mat4( v1, v2, v3, v4 );
	}
	float getIndirectIndex( const in int i ) {
		int size = textureSize( batchingIdTexture, 0 ).x;
		int x = i % size;
		int y = i / size;
		return float( texelFetch( batchingIdTexture, ivec2( x, y ), 0 ).r );
	}
#endif
#ifdef USE_BATCHING_COLOR
	uniform sampler2D batchingColorTexture;
	vec4 getBatchingColor( const in float i ) {
		int size = textureSize( batchingColorTexture, 0 ).x;
		int j = int( i );
		int x = j % size;
		int y = j / size;
		return texelFetch( batchingColorTexture, ivec2( x, y ), 0 );
	}
#endif`,ur=`#ifdef USE_BATCHING
	mat4 batchingMatrix = getBatchingMatrix( getIndirectIndex( gl_DrawID ) );
#endif`,dr=`vec3 transformed = vec3( position );
#ifdef USE_ALPHAHASH
	vPosition = vec3( position );
#endif`,pr=`vec3 objectNormal = vec3( normal );
#ifdef USE_TANGENT
	vec3 objectTangent = vec3( tangent.xyz );
#endif`,mr=`float G_BlinnPhong_Implicit( ) {
	return 0.25;
}
float D_BlinnPhong( const in float shininess, const in float dotNH ) {
	return RECIPROCAL_PI * ( shininess * 0.5 + 1.0 ) * pow( dotNH, shininess );
}
vec3 BRDF_BlinnPhong( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in vec3 specularColor, const in float shininess ) {
	vec3 halfDir = normalize( lightDir + viewDir );
	float dotNH = saturate( dot( normal, halfDir ) );
	float dotVH = saturate( dot( viewDir, halfDir ) );
	vec3 F = F_Schlick( specularColor, 1.0, dotVH );
	float G = G_BlinnPhong_Implicit( );
	float D = D_BlinnPhong( shininess, dotNH );
	return F * ( G * D );
} // validated`,gr=`#ifdef USE_IRIDESCENCE
	const mat3 XYZ_TO_REC709 = mat3(
		 3.2404542, -0.9692660,  0.0556434,
		-1.5371385,  1.8760108, -0.2040259,
		-0.4985314,  0.0415560,  1.0572252
	);
	vec3 Fresnel0ToIor( vec3 fresnel0 ) {
		vec3 sqrtF0 = sqrt( fresnel0 );
		return ( vec3( 1.0 ) + sqrtF0 ) / ( vec3( 1.0 ) - sqrtF0 );
	}
	vec3 IorToFresnel0( vec3 transmittedIor, float incidentIor ) {
		return pow2( ( transmittedIor - vec3( incidentIor ) ) / ( transmittedIor + vec3( incidentIor ) ) );
	}
	float IorToFresnel0( float transmittedIor, float incidentIor ) {
		return pow2( ( transmittedIor - incidentIor ) / ( transmittedIor + incidentIor ));
	}
	vec3 evalSensitivity( float OPD, vec3 shift ) {
		float phase = 2.0 * PI * OPD * 1.0e-9;
		vec3 val = vec3( 5.4856e-13, 4.4201e-13, 5.2481e-13 );
		vec3 pos = vec3( 1.6810e+06, 1.7953e+06, 2.2084e+06 );
		vec3 var = vec3( 4.3278e+09, 9.3046e+09, 6.6121e+09 );
		vec3 xyz = val * sqrt( 2.0 * PI * var ) * cos( pos * phase + shift ) * exp( - pow2( phase ) * var );
		xyz.x += 9.7470e-14 * sqrt( 2.0 * PI * 4.5282e+09 ) * cos( 2.2399e+06 * phase + shift[ 0 ] ) * exp( - 4.5282e+09 * pow2( phase ) );
		xyz /= 1.0685e-7;
		vec3 rgb = XYZ_TO_REC709 * xyz;
		return rgb;
	}
	vec3 evalIridescence( float outsideIOR, float eta2, float cosTheta1, float thinFilmThickness, vec3 baseF0 ) {
		vec3 I;
		float iridescenceIOR = mix( outsideIOR, eta2, smoothstep( 0.0, 0.03, thinFilmThickness ) );
		float sinTheta2Sq = pow2( outsideIOR / iridescenceIOR ) * ( 1.0 - pow2( cosTheta1 ) );
		float cosTheta2Sq = 1.0 - sinTheta2Sq;
		if ( cosTheta2Sq < 0.0 ) {
			return vec3( 1.0 );
		}
		float cosTheta2 = sqrt( cosTheta2Sq );
		float R0 = IorToFresnel0( iridescenceIOR, outsideIOR );
		float R12 = F_Schlick( R0, 1.0, cosTheta1 );
		float T121 = 1.0 - R12;
		float phi12 = 0.0;
		if ( iridescenceIOR < outsideIOR ) phi12 = PI;
		float phi21 = PI - phi12;
		vec3 baseIOR = Fresnel0ToIor( clamp( baseF0, 0.0, 0.9999 ) );		vec3 R1 = IorToFresnel0( baseIOR, iridescenceIOR );
		vec3 R23 = F_Schlick( R1, 1.0, cosTheta2 );
		vec3 phi23 = vec3( 0.0 );
		if ( baseIOR[ 0 ] < iridescenceIOR ) phi23[ 0 ] = PI;
		if ( baseIOR[ 1 ] < iridescenceIOR ) phi23[ 1 ] = PI;
		if ( baseIOR[ 2 ] < iridescenceIOR ) phi23[ 2 ] = PI;
		float OPD = 2.0 * iridescenceIOR * thinFilmThickness * cosTheta2;
		vec3 phi = vec3( phi21 ) + phi23;
		vec3 R123 = clamp( R12 * R23, 1e-5, 0.9999 );
		vec3 r123 = sqrt( R123 );
		vec3 Rs = pow2( T121 ) * R23 / ( vec3( 1.0 ) - R123 );
		vec3 C0 = R12 + Rs;
		I = C0;
		vec3 Cm = Rs - T121;
		for ( int m = 1; m <= 2; ++ m ) {
			Cm *= r123;
			vec3 Sm = 2.0 * evalSensitivity( float( m ) * OPD, float( m ) * phi );
			I += Cm * Sm;
		}
		return max( I, vec3( 0.0 ) );
	}
#endif`,xr=`#ifdef USE_BUMPMAP
	uniform sampler2D bumpMap;
	uniform float bumpScale;
	vec2 dHdxy_fwd() {
		vec2 dSTdx = dFdx( vBumpMapUv );
		vec2 dSTdy = dFdy( vBumpMapUv );
		float Hll = bumpScale * texture2D( bumpMap, vBumpMapUv ).x;
		float dBx = bumpScale * texture2D( bumpMap, vBumpMapUv + dSTdx ).x - Hll;
		float dBy = bumpScale * texture2D( bumpMap, vBumpMapUv + dSTdy ).x - Hll;
		return vec2( dBx, dBy );
	}
	vec3 perturbNormalArb( vec3 surf_pos, vec3 surf_norm, vec2 dHdxy, float faceDirection ) {
		vec3 vSigmaX = normalize( dFdx( surf_pos.xyz ) );
		vec3 vSigmaY = normalize( dFdy( surf_pos.xyz ) );
		vec3 vN = surf_norm;
		vec3 R1 = cross( vSigmaY, vN );
		vec3 R2 = cross( vN, vSigmaX );
		float fDet = dot( vSigmaX, R1 ) * faceDirection;
		vec3 vGrad = sign( fDet ) * ( dHdxy.x * R1 + dHdxy.y * R2 );
		return normalize( abs( fDet ) * surf_norm - vGrad );
	}
#endif`,vr=`#if NUM_CLIPPING_PLANES > 0
	vec4 plane;
	#ifdef ALPHA_TO_COVERAGE
		float distanceToPlane, distanceGradient;
		float clipOpacity = 1.0;
		#pragma unroll_loop_start
		for ( int i = 0; i < UNION_CLIPPING_PLANES; i ++ ) {
			plane = clippingPlanes[ i ];
			distanceToPlane = - dot( vClipPosition, plane.xyz ) + plane.w;
			distanceGradient = fwidth( distanceToPlane ) / 2.0;
			clipOpacity *= smoothstep( - distanceGradient, distanceGradient, distanceToPlane );
			if ( clipOpacity == 0.0 ) discard;
		}
		#pragma unroll_loop_end
		#if UNION_CLIPPING_PLANES < NUM_CLIPPING_PLANES
			float unionClipOpacity = 1.0;
			#pragma unroll_loop_start
			for ( int i = UNION_CLIPPING_PLANES; i < NUM_CLIPPING_PLANES; i ++ ) {
				plane = clippingPlanes[ i ];
				distanceToPlane = - dot( vClipPosition, plane.xyz ) + plane.w;
				distanceGradient = fwidth( distanceToPlane ) / 2.0;
				unionClipOpacity *= 1.0 - smoothstep( - distanceGradient, distanceGradient, distanceToPlane );
			}
			#pragma unroll_loop_end
			clipOpacity *= 1.0 - unionClipOpacity;
		#endif
		diffuseColor.a *= clipOpacity;
		if ( diffuseColor.a == 0.0 ) discard;
	#else
		#pragma unroll_loop_start
		for ( int i = 0; i < UNION_CLIPPING_PLANES; i ++ ) {
			plane = clippingPlanes[ i ];
			if ( dot( vClipPosition, plane.xyz ) > plane.w ) discard;
		}
		#pragma unroll_loop_end
		#if UNION_CLIPPING_PLANES < NUM_CLIPPING_PLANES
			bool clipped = true;
			#pragma unroll_loop_start
			for ( int i = UNION_CLIPPING_PLANES; i < NUM_CLIPPING_PLANES; i ++ ) {
				plane = clippingPlanes[ i ];
				clipped = ( dot( vClipPosition, plane.xyz ) > plane.w ) && clipped;
			}
			#pragma unroll_loop_end
			if ( clipped ) discard;
		#endif
	#endif
#endif`,yr=`#if NUM_CLIPPING_PLANES > 0
	varying vec3 vClipPosition;
	uniform vec4 clippingPlanes[ NUM_CLIPPING_PLANES ];
#endif`,Mr=`#if NUM_CLIPPING_PLANES > 0
	varying vec3 vClipPosition;
#endif`,wr=`#if NUM_CLIPPING_PLANES > 0
	vClipPosition = - mvPosition.xyz;
#endif`,br=`#if defined( USE_COLOR ) || defined( USE_COLOR_ALPHA )
	diffuseColor *= vColor;
#endif`,_r=`#if defined( USE_COLOR ) || defined( USE_COLOR_ALPHA )
	varying vec4 vColor;
#endif`,Sr=`#if defined( USE_COLOR ) || defined( USE_COLOR_ALPHA ) || defined( USE_INSTANCING_COLOR ) || defined( USE_BATCHING_COLOR )
	varying vec4 vColor;
#endif`,Er=`#if defined( USE_COLOR ) || defined( USE_COLOR_ALPHA ) || defined( USE_INSTANCING_COLOR ) || defined( USE_BATCHING_COLOR )
	vColor = vec4( 1.0 );
#endif
#ifdef USE_COLOR_ALPHA
	vColor *= color;
#elif defined( USE_COLOR )
	vColor.rgb *= color;
#endif
#ifdef USE_INSTANCING_COLOR
	vColor.rgb *= instanceColor.rgb;
#endif
#ifdef USE_BATCHING_COLOR
	vColor *= getBatchingColor( getIndirectIndex( gl_DrawID ) );
#endif`,Tr=`#define PI 3.141592653589793
#define PI2 6.283185307179586
#define PI_HALF 1.5707963267948966
#define RECIPROCAL_PI 0.3183098861837907
#define RECIPROCAL_PI2 0.15915494309189535
#define EPSILON 1e-6
#ifndef saturate
#define saturate( a ) clamp( a, 0.0, 1.0 )
#endif
#define whiteComplement( a ) ( 1.0 - saturate( a ) )
float pow2( const in float x ) { return x*x; }
vec3 pow2( const in vec3 x ) { return x*x; }
float pow3( const in float x ) { return x*x*x; }
float pow4( const in float x ) { float x2 = x*x; return x2*x2; }
float max3( const in vec3 v ) { return max( max( v.x, v.y ), v.z ); }
float average( const in vec3 v ) { return dot( v, vec3( 0.3333333 ) ); }
highp float rand( const in vec2 uv ) {
	const highp float a = 12.9898, b = 78.233, c = 43758.5453;
	highp float dt = dot( uv.xy, vec2( a,b ) ), sn = mod( dt, PI );
	return fract( sin( sn ) * c );
}
#ifdef HIGH_PRECISION
	float precisionSafeLength( vec3 v ) { return length( v ); }
#else
	float precisionSafeLength( vec3 v ) {
		float maxComponent = max3( abs( v ) );
		return length( v / maxComponent ) * maxComponent;
	}
#endif
struct IncidentLight {
	vec3 color;
	vec3 direction;
	bool visible;
};
struct ReflectedLight {
	vec3 directDiffuse;
	vec3 directSpecular;
	vec3 indirectDiffuse;
	vec3 indirectSpecular;
};
#ifdef USE_ALPHAHASH
	varying vec3 vPosition;
#endif
vec3 transformDirection( in vec3 dir, in mat4 matrix ) {
	return normalize( ( matrix * vec4( dir, 0.0 ) ).xyz );
}
#define inverseTransformDirection transformDirectionByInverseViewMatrix
vec3 transformNormalByInverseViewMatrix( in vec3 normal, in mat4 viewMatrix ) {
	return normalize( ( vec4( normal, 0.0 ) * viewMatrix ).xyz );
}
vec3 transformDirectionByInverseViewMatrix( in vec3 dir, in mat4 viewMatrix ) {
	return normalize( ( vec4( dir, 0.0 ) * viewMatrix ).xyz );
}
bool isPerspectiveMatrix( mat4 m ) {
	return m[ 2 ][ 3 ] == - 1.0;
}
vec2 equirectUv( in vec3 dir ) {
	float u = atan( dir.z, dir.x ) * RECIPROCAL_PI2 + 0.5;
	float v = asin( clamp( dir.y, - 1.0, 1.0 ) ) * RECIPROCAL_PI + 0.5;
	return vec2( u, v );
}
vec3 BRDF_Lambert( const in vec3 diffuseColor ) {
	return RECIPROCAL_PI * diffuseColor;
}
vec3 F_Schlick( const in vec3 f0, const in float f90, const in float dotVH ) {
	float fresnel = exp2( ( - 5.55473 * dotVH - 6.98316 ) * dotVH );
	return f0 * ( 1.0 - fresnel ) + ( f90 * fresnel );
}
float F_Schlick( const in float f0, const in float f90, const in float dotVH ) {
	float fresnel = exp2( ( - 5.55473 * dotVH - 6.98316 ) * dotVH );
	return f0 * ( 1.0 - fresnel ) + ( f90 * fresnel );
} // validated`,Ar=`vec3 transformedNormal = objectNormal;
#ifdef USE_TANGENT
	vec3 transformedTangent = objectTangent;
#endif
#ifdef USE_BATCHING
	mat3 bm = mat3( batchingMatrix );
	transformedNormal /= vec3( dot( bm[ 0 ], bm[ 0 ] ), dot( bm[ 1 ], bm[ 1 ] ), dot( bm[ 2 ], bm[ 2 ] ) );
	transformedNormal = bm * transformedNormal;
	#ifdef USE_TANGENT
		transformedTangent = bm * transformedTangent;
	#endif
#endif
#ifdef USE_INSTANCING
	mat3 im = mat3( instanceMatrix );
	transformedNormal /= vec3( dot( im[ 0 ], im[ 0 ] ), dot( im[ 1 ], im[ 1 ] ), dot( im[ 2 ], im[ 2 ] ) );
	transformedNormal = im * transformedNormal;
	#ifdef USE_TANGENT
		transformedTangent = im * transformedTangent;
	#endif
#endif
transformedNormal = normalMatrix * transformedNormal;
#ifdef FLIP_SIDED
	transformedNormal = - transformedNormal;
#endif
#ifdef USE_TANGENT
	transformedTangent = ( modelViewMatrix * vec4( transformedTangent, 0.0 ) ).xyz;
#endif`,Rr=`#ifdef USE_DISPLACEMENTMAP
	uniform sampler2D displacementMap;
	uniform float displacementScale;
	uniform float displacementBias;
#endif`,Cr=`#ifdef USE_DISPLACEMENTMAP
	transformed += normalize( objectNormal ) * ( texture2D( displacementMap, vDisplacementMapUv ).x * displacementScale + displacementBias );
#endif`,Pr=`#ifdef USE_EMISSIVEMAP
	vec4 emissiveColor = texture2D( emissiveMap, vEmissiveMapUv );
	#ifdef DECODE_VIDEO_TEXTURE_EMISSIVE
		emissiveColor = sRGBTransferEOTF( emissiveColor );
	#endif
	totalEmissiveRadiance *= emissiveColor.rgb;
#endif`,Ir=`#ifdef USE_EMISSIVEMAP
	uniform sampler2D emissiveMap;
#endif`,Lr="gl_FragColor = linearToOutputTexel( gl_FragColor );",kr=`vec4 LinearTransferOETF( in vec4 value ) {
	return value;
}
vec4 sRGBTransferEOTF( in vec4 value ) {
	return vec4( mix( pow( value.rgb * 0.9478672986 + vec3( 0.0521327014 ), vec3( 2.4 ) ), value.rgb * 0.0773993808, vec3( lessThanEqual( value.rgb, vec3( 0.04045 ) ) ) ), value.a );
}
vec4 sRGBTransferOETF( in vec4 value ) {
	return vec4( mix( pow( value.rgb, vec3( 0.41666 ) ) * 1.055 - vec3( 0.055 ), value.rgb * 12.92, vec3( lessThanEqual( value.rgb, vec3( 0.0031308 ) ) ) ), value.a );
}`,zr=`#ifdef USE_ENVMAP
	#ifdef ENV_WORLDPOS
		vec3 cameraToFrag;
		if ( isOrthographic ) {
			cameraToFrag = normalize( vec3( - viewMatrix[ 0 ][ 2 ], - viewMatrix[ 1 ][ 2 ], - viewMatrix[ 2 ][ 2 ] ) );
		} else {
			cameraToFrag = normalize( vWorldPosition - cameraPosition );
		}
		vec3 worldNormal = transformNormalByInverseViewMatrix( normal, viewMatrix );
		#ifdef ENVMAP_MODE_REFLECTION
			vec3 reflectVec = reflect( cameraToFrag, worldNormal );
		#else
			vec3 reflectVec = refract( cameraToFrag, worldNormal, refractionRatio );
		#endif
	#else
		vec3 reflectVec = vReflect;
	#endif
	#ifdef ENVMAP_TYPE_CUBE
		vec4 envColor = textureCube( envMap, envMapRotation * reflectVec );
		#ifdef ENVMAP_BLENDING_MULTIPLY
			outgoingLight = mix( outgoingLight, outgoingLight * envColor.xyz, specularStrength * reflectivity );
		#elif defined( ENVMAP_BLENDING_MIX )
			outgoingLight = mix( outgoingLight, envColor.xyz, specularStrength * reflectivity );
		#elif defined( ENVMAP_BLENDING_ADD )
			outgoingLight += envColor.xyz * specularStrength * reflectivity;
		#endif
	#endif
#endif`,Dr=`#ifdef USE_ENVMAP
	uniform float envMapIntensity;
	uniform mat3 envMapRotation;
	uniform samplerCube envMap;
	#ifdef ENVMAP_TYPE_PMREM
		float roughnessToMip( const in float roughness ) {
			float r = clamp( roughness, 0.0, 1.0 );
			return ENVMAP_MAX_LOD * r * ( 2.0 - r );
		}
	#endif
#endif`,Nr=`#ifdef USE_ENVMAP
	uniform float reflectivity;
	#if defined( USE_BUMPMAP ) || defined( USE_NORMALMAP ) || defined( PHONG ) || defined( LAMBERT )
		#define ENV_WORLDPOS
	#endif
	#ifdef ENV_WORLDPOS
		varying vec3 vWorldPosition;
		uniform float refractionRatio;
	#else
		varying vec3 vReflect;
	#endif
#endif`,Ur=`#ifdef USE_ENVMAP
	#if defined( USE_BUMPMAP ) || defined( USE_NORMALMAP ) || defined( PHONG ) || defined( LAMBERT )
		#define ENV_WORLDPOS
	#endif
	#ifdef ENV_WORLDPOS
		
		varying vec3 vWorldPosition;
	#else
		varying vec3 vReflect;
		uniform float refractionRatio;
	#endif
#endif`,Fr=`#ifdef USE_ENVMAP
	#ifdef ENV_WORLDPOS
		vWorldPosition = worldPosition.xyz;
	#else
		vec3 cameraToVertex;
		if ( isOrthographic ) {
			cameraToVertex = normalize( vec3( - viewMatrix[ 0 ][ 2 ], - viewMatrix[ 1 ][ 2 ], - viewMatrix[ 2 ][ 2 ] ) );
		} else {
			cameraToVertex = normalize( worldPosition.xyz - cameraPosition );
		}
		vec3 worldNormal = transformNormalByInverseViewMatrix( transformedNormal, viewMatrix );
		#ifdef ENVMAP_MODE_REFLECTION
			vReflect = reflect( cameraToVertex, worldNormal );
		#else
			vReflect = refract( cameraToVertex, worldNormal, refractionRatio );
		#endif
	#endif
#endif`,Br=`#ifdef USE_FOG
	vFogDepth = - mvPosition.z;
#endif`,Or=`#ifdef USE_FOG
	varying float vFogDepth;
#endif`,Hr=`#ifdef USE_FOG
	#ifdef FOG_EXP2
		float fogFactor = 1.0 - exp( - fogDensity * fogDensity * vFogDepth * vFogDepth );
	#else
		float fogFactor = smoothstep( fogNear, fogFar, vFogDepth );
	#endif
	gl_FragColor.rgb = mix( gl_FragColor.rgb, fogColor, fogFactor );
#endif`,Gr=`#ifdef USE_FOG
	uniform vec3 fogColor;
	varying float vFogDepth;
	#ifdef FOG_EXP2
		uniform float fogDensity;
	#else
		uniform float fogNear;
		uniform float fogFar;
	#endif
#endif`,Vr=`#ifdef USE_GRADIENTMAP
	uniform sampler2D gradientMap;
#endif
vec3 getGradientIrradiance( vec3 normal, vec3 lightDirection ) {
	float dotNL = dot( normal, lightDirection );
	vec2 coord = vec2( dotNL * 0.5 + 0.5, 0.0 );
	#ifdef USE_GRADIENTMAP
		return vec3( textureLod( gradientMap, coord, 0.0 ).r );
	#else
		vec2 fw = fwidth( coord ) * 0.5;
		return mix( vec3( 0.7 ), vec3( 1.0 ), smoothstep( 0.7 - fw.x, 0.7 + fw.x, coord.x ) );
	#endif
}`,Wr=`#ifdef USE_LIGHTMAP
	uniform sampler2D lightMap;
	uniform float lightMapIntensity;
#endif`,qr=`LambertMaterial material;
material.diffuseColor = diffuseColor.rgb;
material.specularStrength = specularStrength;`,Xr=`varying vec3 vViewPosition;
struct LambertMaterial {
	vec3 diffuseColor;
	float specularStrength;
};
void RE_Direct_Lambert( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material, inout ReflectedLight reflectedLight ) {
	float dotNL = saturate( dot( geometryNormal, directLight.direction ) );
	vec3 irradiance = dotNL * directLight.color;
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
void RE_IndirectDiffuse_Lambert( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
#define RE_Direct				RE_Direct_Lambert
#define RE_IndirectDiffuse		RE_IndirectDiffuse_Lambert`,Yr=`uniform bool receiveShadow;
uniform vec3 ambientLightColor;
vec3 getAmbientLightIrradiance( const in vec3 ambientLightColor ) {
	vec3 irradiance = ambientLightColor;
	return irradiance;
}
float getDistanceAttenuation( const in float lightDistance, const in float cutoffDistance, const in float decayExponent ) {
	float distanceFalloff = 1.0 / max( pow( lightDistance, decayExponent ), 0.01 );
	if ( cutoffDistance > 0.0 ) {
		distanceFalloff *= pow2( saturate( 1.0 - pow4( lightDistance / cutoffDistance ) ) );
	}
	return distanceFalloff;
}
float getSpotAttenuation( const in float coneCosine, const in float penumbraCosine, const in float angleCosine ) {
	return smoothstep( coneCosine, penumbraCosine, angleCosine );
}
#if NUM_SUN_LIGHTS > 0
	struct SunLight {
		vec3 direction;
		vec3 color;
	};
	uniform SunLight sunLights[ NUM_SUN_LIGHTS ];
	void getSunLightInfo( const in SunLight sunLight, out IncidentLight light ) {
		light.color = sunLight.color;
		light.direction = sunLight.direction;
		light.visible = true;
	}
#endif
#if NUM_DIR_LIGHTS > 0
	struct DirectionalLight {
		vec3 direction;
		vec3 color;
	};
	uniform DirectionalLight directionalLights[ NUM_DIR_LIGHTS ];
	void getDirectionalLightInfo( const in DirectionalLight directionalLight, out IncidentLight light ) {
		light.color = directionalLight.color;
		light.direction = directionalLight.direction;
		light.visible = true;
	}
#endif
#if NUM_POINT_LIGHTS > 0
	struct PointLight {
		vec3 position;
		vec3 color;
		float distance;
		float decay;
	};
	uniform PointLight pointLights[ NUM_POINT_LIGHTS ];
	void getPointLightInfo( const in PointLight pointLight, const in vec3 geometryPosition, out IncidentLight light ) {
		vec3 lVector = pointLight.position - geometryPosition;
		light.direction = normalize( lVector );
		float lightDistance = length( lVector );
		light.color = pointLight.color;
		light.color *= getDistanceAttenuation( lightDistance, pointLight.distance, pointLight.decay );
		light.visible = ( light.color != vec3( 0.0 ) );
	}
#endif
#if NUM_SPOT_LIGHTS > 0
	struct SpotLight {
		vec3 position;
		vec3 direction;
		vec3 color;
		float distance;
		float decay;
		float coneCos;
		float penumbraCos;
	};
	uniform SpotLight spotLights[ NUM_SPOT_LIGHTS ];
	void getSpotLightInfo( const in SpotLight spotLight, const in vec3 geometryPosition, out IncidentLight light ) {
		vec3 lVector = spotLight.position - geometryPosition;
		light.direction = normalize( lVector );
		float angleCos = dot( light.direction, spotLight.direction );
		float spotAttenuation = getSpotAttenuation( spotLight.coneCos, spotLight.penumbraCos, angleCos );
		if ( spotAttenuation > 0.0 ) {
			float lightDistance = length( lVector );
			light.color = spotLight.color * spotAttenuation;
			light.color *= getDistanceAttenuation( lightDistance, spotLight.distance, spotLight.decay );
			light.visible = ( light.color != vec3( 0.0 ) );
		} else {
			light.color = vec3( 0.0 );
			light.visible = false;
		}
	}
#endif
#if NUM_RECT_AREA_LIGHTS > 0
	struct RectAreaLight {
		vec3 color;
		vec3 position;
		vec3 halfWidth;
		vec3 halfHeight;
	};
	uniform sampler2D ltc_1;	uniform sampler2D ltc_2;
	uniform RectAreaLight rectAreaLights[ NUM_RECT_AREA_LIGHTS ];
#endif
#if NUM_HEMI_LIGHTS > 0
	struct HemisphereLight {
		vec3 direction;
		vec3 skyColor;
		vec3 groundColor;
	};
	uniform HemisphereLight hemisphereLights[ NUM_HEMI_LIGHTS ];
	vec3 getHemisphereLightIrradiance( const in HemisphereLight hemiLight, const in vec3 normal ) {
		float dotNL = dot( normal, hemiLight.direction );
		float hemiDiffuseWeight = 0.5 * dotNL + 0.5;
		vec3 irradiance = mix( hemiLight.groundColor, hemiLight.skyColor, hemiDiffuseWeight );
		return irradiance;
	}
	vec3 getHemisphereLightRadiance( const in HemisphereLight hemiLight, const in vec3 radianceVec, const in float roughness ) {
		float alpha = pow2( roughness );
		float t = 2.0 * alpha / ( 1.0 + alpha );
		float dotRL = dot( radianceVec, hemiLight.direction );
		float pixelHalfWidth = 0.5 * length( vec2( dFdx( dotRL ), dFdy( dotRL ) ) );
		float lobeWidth2 = pow2( t ) * ( 1.0 - pow2( dotRL ) );
		float upper = sqrt( pow2( dotRL + pixelHalfWidth ) + lobeWidth2 );
		float lower = sqrt( pow2( dotRL - pixelHalfWidth ) + lobeWidth2 );
		float hemiSpecularWeight = saturate( dotRL / max( upper + lower, 2e-4 ) + 0.5 );
		return mix( hemiLight.groundColor, hemiLight.skyColor, hemiSpecularWeight ) * RECIPROCAL_PI;
	}
#endif
vec3 getIndirectLightRadiance( const in vec3 lookupVec, const in vec3 lookupNormal, const in float roughness ) {
	vec3 radiance = getAmbientLightIrradiance( ambientLightColor ) * RECIPROCAL_PI;
	#if ( NUM_HEMI_LIGHTS > 0 )
		vec3 radianceVec = normalize( mix( lookupVec, lookupNormal, pow4( roughness ) ) );
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_HEMI_LIGHTS; i ++ ) {
			radiance += getHemisphereLightRadiance( hemisphereLights[ i ], radianceVec, roughness );
		}
		#pragma unroll_loop_end
	#endif
	return radiance;
}
#include <lightprobes_pars_fragment>`,Zr=`#ifdef USE_ANISOTROPY
	vec3 getAnisotropyBentNormal( const in vec3 viewDir, const in vec3 normal, const in float roughness, const in vec3 bitangent, const in float anisotropy ) {
		vec3 bentNormal = cross( bitangent, viewDir );
		bentNormal = normalize( cross( bentNormal, bitangent ) );
		return normalize( mix( bentNormal, normal, pow2( pow2( 1.0 - anisotropy * ( 1.0 - roughness ) ) ) ) );
	}
#endif
#ifdef USE_ENVMAP
	vec3 getIBLIrradiance( const in vec3 normal ) {
		#ifdef ENVMAP_TYPE_PMREM
			vec3 worldNormal = transformNormalByInverseViewMatrix( normal, viewMatrix );
			vec4 envMapColor = textureLod( envMap, envMapRotation * worldNormal, ENVMAP_MAX_LOD );
			return PI * envMapColor.rgb * envMapIntensity;
		#else
			return vec3( 0.0 );
		#endif
	}
	vec3 getIBLRadiance( const in vec3 viewDir, const in vec3 normal, const in float roughness ) {
		#ifdef ENVMAP_TYPE_PMREM
			vec3 reflectVec = reflect( - viewDir, normal );
			reflectVec = normalize( mix( reflectVec, normal, pow4( roughness ) ) );
			reflectVec = transformDirectionByInverseViewMatrix( reflectVec, viewMatrix );
			vec4 envMapColor = textureLod( envMap, envMapRotation * reflectVec, roughnessToMip( roughness ) );
			return envMapColor.rgb * envMapIntensity;
		#else
			return vec3( 0.0 );
		#endif
	}
	#ifdef USE_RETROREFLECTION
		vec3 getIBLRetroRadiance( const in vec3 viewDir, const in vec3 normal, const in float roughness ) {
			#ifdef ENVMAP_TYPE_PMREM
				vec3 retroVec = normalize( mix( viewDir, normal, pow4( roughness ) ) );
				retroVec = transformDirectionByInverseViewMatrix( retroVec, viewMatrix );
				vec4 envMapColor = textureLod( envMap, envMapRotation * retroVec, roughnessToMip( roughness ) );
				return envMapColor.rgb * envMapIntensity;
			#else
				return vec3( 0.0 );
			#endif
		}
	#endif
	#ifdef USE_ANISOTROPY
		vec3 getIBLAnisotropyRadiance( const in vec3 viewDir, const in vec3 normal, const in float roughness, const in vec3 bitangent, const in float anisotropy ) {
			#ifdef ENVMAP_TYPE_PMREM
				return getIBLRadiance( viewDir, getAnisotropyBentNormal( viewDir, normal, roughness, bitangent, anisotropy ), roughness );
			#else
				return vec3( 0.0 );
			#endif
		}
		#ifdef USE_RETROREFLECTION
			vec3 getIBLAnisotropyRetroRadiance( const in vec3 viewDir, const in vec3 normal, const in float roughness, const in vec3 bitangent, const in float anisotropy ) {
				#ifdef ENVMAP_TYPE_PMREM
					return getIBLRetroRadiance( viewDir, getAnisotropyBentNormal( viewDir, normal, roughness, bitangent, anisotropy ), roughness );
				#else
					return vec3( 0.0 );
				#endif
			}
		#endif
	#endif
#endif`,jr=`ToonMaterial material;
material.diffuseColor = diffuseColor.rgb;`,Kr=`varying vec3 vViewPosition;
struct ToonMaterial {
	vec3 diffuseColor;
};
void RE_Direct_Toon( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in ToonMaterial material, inout ReflectedLight reflectedLight ) {
	vec3 irradiance = getGradientIrradiance( geometryNormal, directLight.direction ) * directLight.color;
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
void RE_IndirectDiffuse_Toon( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in ToonMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
#define RE_Direct				RE_Direct_Toon
#define RE_IndirectDiffuse		RE_IndirectDiffuse_Toon`,Jr=`BlinnPhongMaterial material;
material.diffuseColor = diffuseColor.rgb;
material.specularColor = specular;
material.specularShininess = shininess;
material.specularStrength = specularStrength;`,$r=`varying vec3 vViewPosition;
struct BlinnPhongMaterial {
	vec3 diffuseColor;
	vec3 specularColor;
	float specularShininess;
	float specularStrength;
};
void RE_Direct_BlinnPhong( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in BlinnPhongMaterial material, inout ReflectedLight reflectedLight ) {
	float dotNL = saturate( dot( geometryNormal, directLight.direction ) );
	vec3 irradiance = dotNL * directLight.color;
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
	reflectedLight.directSpecular += irradiance * BRDF_BlinnPhong( directLight.direction, geometryViewDir, geometryNormal, material.specularColor, material.specularShininess ) * material.specularStrength;
}
void RE_IndirectDiffuse_BlinnPhong( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in BlinnPhongMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
#define RE_Direct				RE_Direct_BlinnPhong
#define RE_IndirectDiffuse		RE_IndirectDiffuse_BlinnPhong`,Qr=`PhysicalMaterial material;
material.diffuseColor = diffuseColor.rgb;
material.diffuseContribution = diffuseColor.rgb * ( 1.0 - metalnessFactor );
material.metalness = metalnessFactor;
vec3 dxy = max( abs( dFdx( nonPerturbedNormal ) ), abs( dFdy( nonPerturbedNormal ) ) );
float geometryRoughness = max( max( dxy.x, dxy.y ), dxy.z );
material.roughness = max( roughnessFactor, 0.045 );
material.roughness += geometryRoughness;
material.roughness = min( material.roughness, 1.0 );
#ifdef USE_DIFFUSE_ROUGHNESS
	float diffuseRoughnessFactor = diffuseRoughness;
	#ifdef USE_DIFFUSE_ROUGHNESSMAP
		diffuseRoughnessFactor *= texture2D( diffuseRoughnessMap, vDiffuseRoughnessMapUv ).r;
	#endif
	material.diffuseRoughness = saturate( diffuseRoughnessFactor );
#endif
#ifdef IOR
	material.ior = ior;
	#ifdef USE_SPECULAR
		float specularIntensityFactor = specularIntensity;
		vec3 specularColorFactor = specularColor;
		#ifdef USE_SPECULAR_COLORMAP
			specularColorFactor *= texture2D( specularColorMap, vSpecularColorMapUv ).rgb;
		#endif
		#ifdef USE_SPECULAR_INTENSITYMAP
			specularIntensityFactor *= texture2D( specularIntensityMap, vSpecularIntensityMapUv ).a;
		#endif
		material.specularF90 = mix( specularIntensityFactor, 1.0, metalnessFactor );
	#else
		float specularIntensityFactor = 1.0;
		vec3 specularColorFactor = vec3( 1.0 );
		material.specularF90 = 1.0;
	#endif
	material.specularColor = min( pow2( ( material.ior - 1.0 ) / ( material.ior + 1.0 ) ) * specularColorFactor, vec3( 1.0 ) ) * specularIntensityFactor;
	material.specularColorBlended = mix( material.specularColor, diffuseColor.rgb, metalnessFactor );
#else
	material.specularColor = vec3( 0.04 );
	material.specularColorBlended = mix( material.specularColor, diffuseColor.rgb, metalnessFactor );
	material.specularF90 = 1.0;
#endif
#ifdef USE_CLEARCOAT
	material.clearcoat = clearcoat;
	material.clearcoatRoughness = clearcoatRoughness;
	material.clearcoatF0 = vec3( 0.04 );
	material.clearcoatF90 = 1.0;
	#ifdef USE_CLEARCOATMAP
		material.clearcoat *= texture2D( clearcoatMap, vClearcoatMapUv ).x;
	#endif
	#ifdef USE_CLEARCOAT_ROUGHNESSMAP
		material.clearcoatRoughness *= texture2D( clearcoatRoughnessMap, vClearcoatRoughnessMapUv ).y;
	#endif
	material.clearcoat = saturate( material.clearcoat );	material.clearcoatRoughness = max( material.clearcoatRoughness, 0.045 );
	material.clearcoatRoughness += geometryRoughness;
	material.clearcoatRoughness = min( material.clearcoatRoughness, 1.0 );
#endif
#ifdef USE_DISPERSION
	material.dispersion = dispersion;
#endif
#ifdef USE_RETROREFLECTION
	material.retroreflectivity = retroreflectivity;
#endif
#ifdef USE_IRIDESCENCE
	material.iridescence = iridescence;
	material.iridescenceIOR = iridescenceIOR;
	#ifdef USE_IRIDESCENCEMAP
		material.iridescence *= texture2D( iridescenceMap, vIridescenceMapUv ).r;
	#endif
	#ifdef USE_IRIDESCENCE_THICKNESSMAP
		material.iridescenceThickness = (iridescenceThicknessMaximum - iridescenceThicknessMinimum) * texture2D( iridescenceThicknessMap, vIridescenceThicknessMapUv ).g + iridescenceThicknessMinimum;
	#else
		material.iridescenceThickness = iridescenceThicknessMaximum;
	#endif
#endif
#ifdef USE_SHEEN
	material.sheenColor = sheenColor;
	#ifdef USE_SHEEN_COLORMAP
		material.sheenColor *= texture2D( sheenColorMap, vSheenColorMapUv ).rgb;
	#endif
	material.sheenRoughness = clamp( sheenRoughness, 0.0001, 1.0 );
	#ifdef USE_SHEEN_ROUGHNESSMAP
		material.sheenRoughness *= texture2D( sheenRoughnessMap, vSheenRoughnessMapUv ).a;
	#endif
#endif
#ifdef USE_ANISOTROPY
	#ifdef USE_ANISOTROPYMAP
		mat2 anisotropyMat = mat2( anisotropyVector.x, anisotropyVector.y, - anisotropyVector.y, anisotropyVector.x );
		vec3 anisotropyPolar = texture2D( anisotropyMap, vAnisotropyMapUv ).rgb;
		vec2 anisotropyV = anisotropyMat * normalize( 2.0 * anisotropyPolar.rg - vec2( 1.0 ) ) * anisotropyPolar.b;
	#else
		vec2 anisotropyV = anisotropyVector;
	#endif
	material.anisotropy = length( anisotropyV );
	if( material.anisotropy == 0.0 ) {
		anisotropyV = vec2( 1.0, 0.0 );
	} else {
		anisotropyV /= material.anisotropy;
		material.anisotropy = saturate( material.anisotropy );
	}
	material.alphaT = mix( pow2( material.roughness ), 1.0, pow2( material.anisotropy ) );
	material.anisotropyT = tbn[ 0 ] * anisotropyV.x + tbn[ 1 ] * anisotropyV.y;
	material.anisotropyB = tbn[ 1 ] * anisotropyV.x - tbn[ 0 ] * anisotropyV.y;
#endif`,ta=`uniform sampler2D dfgLUT;
struct PhysicalMaterial {
	vec3 diffuseColor;
	vec3 diffuseContribution;
	vec3 specularColor;
	vec3 specularColorBlended;
	float roughness;
	float metalness;
	float specularF90;
	float dispersion;
	vec2 dfg;
	vec3 multiScatteringCompensation;
	#ifdef USE_DIFFUSE_ROUGHNESS
		float diffuseRoughness;
	#endif
	#ifdef USE_RETROREFLECTION
		float retroreflectivity;
	#endif
	#ifdef USE_CLEARCOAT
		float clearcoat;
		float clearcoatRoughness;
		vec3 clearcoatF0;
		float clearcoatF90;
	#endif
	#ifdef USE_IRIDESCENCE
		float iridescence;
		float iridescenceIOR;
		float iridescenceThickness;
		vec3 iridescenceFresnel;
		vec3 iridescenceF0Dielectric;
		vec3 iridescenceF0Metallic;
	#endif
	#ifdef USE_SHEEN
		vec3 sheenColor;
		float sheenRoughness;
	#endif
	#ifdef IOR
		float ior;
	#endif
	#ifdef USE_TRANSMISSION
		float transmission;
		float transmissionAlpha;
		float thickness;
		float attenuationDistance;
		vec3 attenuationColor;
	#endif
	#ifdef USE_ANISOTROPY
		float anisotropy;
		float alphaT;
		vec3 anisotropyT;
		vec3 anisotropyB;
	#endif
};
vec3 clearcoatSpecularDirect = vec3( 0.0 );
vec3 clearcoatSpecularIndirect = vec3( 0.0 );
vec3 sheenSpecularDirect = vec3( 0.0 );
vec3 sheenSpecularIndirect = vec3(0.0 );
vec3 Schlick_to_F0( const in vec3 f, const in float f90, const in float dotVH ) {
    float x = clamp( 1.0 - dotVH, 0.0, 1.0 );
    float x2 = x * x;
    float x5 = clamp( x * x2 * x2, 0.0, 0.9999 );
    return ( f - vec3( f90 ) * x5 ) / ( 1.0 - x5 );
}
#ifdef USE_DIFFUSE_ROUGHNESS
	const float EON_EPSILON = 1e-7;
	float FON_DirectionalAlbedo( const in float mu, const in float roughness, const in float A ) {
		float muComp = 1.0 - mu;
		float gOverPi = muComp * ( 0.0571085289 + muComp * ( 0.491881867 + muComp * ( - 0.332181442 + muComp * 0.0714429953 ) ) );
		return A * ( 1.0 + roughness * gOverPi );
	}
	vec3 BRDF_EON( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in vec3 diffuseColor, const in float roughness ) {
		vec3 rho = saturate( diffuseColor );
		if ( roughness <= EON_EPSILON ) return BRDF_Lambert( rho );
		float dotNL = saturate( dot( normal, lightDir ) );
		float dotNV = saturate( dot( normal, viewDir ) );
		float s = dot( lightDir, viewDir ) - dotNL * dotNV;
		float sOverT = ( s > 0.0 ) ? s / max( max( dotNL, dotNV ), EON_EPSILON ) : s;
		float A = 1.0 / ( 1.0 + ( 0.5 - 2.0 / ( 3.0 * PI ) ) * roughness );
		vec3 singleScatter = rho * RECIPROCAL_PI * A * ( 1.0 + roughness * sOverT );
		float averageAlbedo = A * ( 1.0 + ( 2.0 / 3.0 - 28.0 / ( 15.0 * PI ) ) * roughness );
		float albedoV = FON_DirectionalAlbedo( dotNV, roughness, A );
		float albedoL = FON_DirectionalAlbedo( dotNL, roughness, A );
		vec3 rhoMultiScatter = rho * rho * averageAlbedo / max( vec3( EON_EPSILON ), vec3( 1.0 ) - rho * ( 1.0 - averageAlbedo ) );
		vec3 multiScatter = rhoMultiScatter * RECIPROCAL_PI
			* max( EON_EPSILON, 1.0 - albedoV )
			* max( EON_EPSILON, 1.0 - albedoL )
			/ max( EON_EPSILON, 1.0 - averageAlbedo );
		return singleScatter + multiScatter;
	}
	vec3 EON_DirectionalAlbedo( const in vec3 diffuseColor, const in float roughness, const in float dotNV ) {
		vec3 rho = saturate( diffuseColor );
		if ( roughness <= EON_EPSILON ) return rho;
		float A = 1.0 / ( 1.0 + ( 0.5 - 2.0 / ( 3.0 * PI ) ) * roughness );
		float directionalAlbedo = FON_DirectionalAlbedo( dotNV, roughness, A );
		float averageAlbedo = A * ( 1.0 + ( 2.0 / 3.0 - 28.0 / ( 15.0 * PI ) ) * roughness );
		vec3 rhoMultiScatter = rho * rho * averageAlbedo / max( vec3( EON_EPSILON ), vec3( 1.0 ) - rho * ( 1.0 - averageAlbedo ) );
		return rho * directionalAlbedo + rhoMultiScatter * ( 1.0 - directionalAlbedo );
	}
#endif
float V_GGX_SmithCorrelated( const in float alpha, const in float dotNL, const in float dotNV ) {
	float a2 = pow2( alpha );
	float gv = dotNL * sqrt( a2 + ( 1.0 - a2 ) * pow2( dotNV ) );
	float gl = dotNV * sqrt( a2 + ( 1.0 - a2 ) * pow2( dotNL ) );
	return 0.5 / max( gv + gl, EPSILON );
}
float D_GGX( const in float alpha, const in float dotNH ) {
	float a2 = pow2( alpha );
	float denom = pow2( dotNH ) * ( a2 - 1.0 ) + 1.0;
	return RECIPROCAL_PI * a2 / pow2( denom );
}
#ifdef USE_ANISOTROPY
	float V_GGX_SmithCorrelated_Anisotropic( const in float alphaT, const in float alphaB, const in float dotTV, const in float dotBV, const in float dotTL, const in float dotBL, const in float dotNV, const in float dotNL ) {
		float gv = dotNL * length( vec3( alphaT * dotTV, alphaB * dotBV, dotNV ) );
		float gl = dotNV * length( vec3( alphaT * dotTL, alphaB * dotBL, dotNL ) );
		return 0.5 / max( gv + gl, EPSILON );
	}
	float D_GGX_Anisotropic( const in float alphaT, const in float alphaB, const in float dotNH, const in float dotTH, const in float dotBH ) {
		float a2 = alphaT * alphaB;
		highp vec3 v = vec3( alphaB * dotTH, alphaT * dotBH, a2 * dotNH );
		highp float v2 = dot( v, v );
		float w2 = a2 / v2;
		return RECIPROCAL_PI * a2 * pow2 ( w2 );
	}
#endif
#ifdef USE_CLEARCOAT
	vec3 BRDF_GGX_Clearcoat( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in PhysicalMaterial material) {
		vec3 f0 = material.clearcoatF0;
		float f90 = material.clearcoatF90;
		float roughness = max( material.clearcoatRoughness, 0.045 );
		float alpha = pow2( roughness );
		vec3 halfDir = normalize( lightDir + viewDir );
		float dotNL = saturate( dot( normal, lightDir ) );
		float dotNV = saturate( dot( normal, viewDir ) );
		float dotNH = saturate( dot( normal, halfDir ) );
		float dotVH = saturate( dot( viewDir, halfDir ) );
		vec3 F = F_Schlick( f0, f90, dotVH );
		float V = V_GGX_SmithCorrelated( alpha, dotNL, dotNV );
		float D = D_GGX( alpha, dotNH );
		return F * ( V * D );
	}
#endif
vec3 BRDF_GGX( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in PhysicalMaterial material ) {
	vec3 f0 = material.specularColorBlended;
	float f90 = material.specularF90;
	float roughness = max( material.roughness, 0.045 );
	float alpha = pow2( roughness );
	vec3 halfDir = normalize( lightDir + viewDir );
	float dotNL = saturate( dot( normal, lightDir ) );
	float dotNV = saturate( dot( normal, viewDir ) );
	float dotNH = saturate( dot( normal, halfDir ) );
	float dotVH = saturate( dot( viewDir, halfDir ) );
	vec3 F = F_Schlick( f0, f90, dotVH );
	#ifdef USE_IRIDESCENCE
		F = mix( F, material.iridescenceFresnel, material.iridescence );
	#endif
	#ifdef USE_ANISOTROPY
		float dotTL = dot( material.anisotropyT, lightDir );
		float dotTV = dot( material.anisotropyT, viewDir );
		float dotTH = dot( material.anisotropyT, halfDir );
		float dotBL = dot( material.anisotropyB, lightDir );
		float dotBV = dot( material.anisotropyB, viewDir );
		float dotBH = dot( material.anisotropyB, halfDir );
		float alphaT = max( material.alphaT, alpha );
		float V = V_GGX_SmithCorrelated_Anisotropic( alphaT, alpha, dotTV, dotBV, dotTL, dotBL, dotNV, dotNL );
		float D = D_GGX_Anisotropic( alphaT, alpha, dotNH, dotTH, dotBH );
	#else
		float V = V_GGX_SmithCorrelated( alpha, dotNL, dotNV );
		float D = D_GGX( alpha, dotNH );
	#endif
	return F * ( V * D );
}
vec2 LTC_Uv( const in vec3 N, const in vec3 V, const in float roughness ) {
	const float LUT_SIZE = 64.0;
	const float LUT_SCALE = ( LUT_SIZE - 1.0 ) / LUT_SIZE;
	const float LUT_BIAS = 0.5 / LUT_SIZE;
	float dotNV = saturate( dot( N, V ) );
	vec2 uv = vec2( roughness, sqrt( 1.0 - dotNV ) );
	uv = uv * LUT_SCALE + LUT_BIAS;
	return uv;
}
float LTC_ClippedSphereFormFactor( const in vec3 f ) {
	float l = length( f );
	return max( ( l * l + f.z ) / ( l + 1.0 ), 0.0 );
}
vec3 LTC_EdgeVectorFormFactor( const in vec3 v1, const in vec3 v2 ) {
	float x = dot( v1, v2 );
	float y = abs( x );
	float a = 0.8543985 + ( 0.4965155 + 0.0145206 * y ) * y;
	float b = 3.4175940 + ( 4.1616724 + y ) * y;
	float v = a / b;
	float theta_sintheta = ( x > 0.0 ) ? v : 0.5 * inversesqrt( max( 1.0 - x * x, 1e-7 ) ) - v;
	return cross( v1, v2 ) * theta_sintheta;
}
vec3 LTC_Evaluate( const in vec3 N, const in vec3 V, const in vec3 P, const in mat3 mInv, const in vec3 rectCoords[ 4 ] ) {
	vec3 v1 = rectCoords[ 1 ] - rectCoords[ 0 ];
	vec3 v2 = rectCoords[ 3 ] - rectCoords[ 0 ];
	vec3 lightNormal = cross( v1, v2 );
	if( dot( lightNormal, P - rectCoords[ 0 ] ) < 0.0 ) return vec3( 0.0 );
	vec3 T1, T2;
	T1 = normalize( V - N * dot( V, N ) );
	T2 = - cross( N, T1 );
	mat3 mat = mInv * transpose( mat3( T1, T2, N ) );
	vec3 coords[ 4 ];
	coords[ 0 ] = mat * ( rectCoords[ 0 ] - P );
	coords[ 1 ] = mat * ( rectCoords[ 1 ] - P );
	coords[ 2 ] = mat * ( rectCoords[ 2 ] - P );
	coords[ 3 ] = mat * ( rectCoords[ 3 ] - P );
	coords[ 0 ] = normalize( coords[ 0 ] );
	coords[ 1 ] = normalize( coords[ 1 ] );
	coords[ 2 ] = normalize( coords[ 2 ] );
	coords[ 3 ] = normalize( coords[ 3 ] );
	vec3 vectorFormFactor = vec3( 0.0 );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 0 ], coords[ 1 ] );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 1 ], coords[ 2 ] );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 2 ], coords[ 3 ] );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 3 ], coords[ 0 ] );
	float result = LTC_ClippedSphereFormFactor( vectorFormFactor );
	return vec3( result );
}
#if defined( USE_SHEEN )
float D_Charlie( float roughness, float dotNH ) {
	float alpha = pow2( roughness );
	float invAlpha = 1.0 / alpha;
	float cos2h = dotNH * dotNH;
	float sin2h = max( 1.0 - cos2h, 0.0078125 );
	return ( 2.0 + invAlpha ) * pow( sin2h, invAlpha * 0.5 ) / ( 2.0 * PI );
}
float V_Neubelt( float dotNV, float dotNL ) {
	return saturate( 1.0 / ( 4.0 * ( dotNL + dotNV - dotNL * dotNV ) ) );
}
vec3 BRDF_Sheen( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, vec3 sheenColor, const in float sheenRoughness ) {
	vec3 halfDir = normalize( lightDir + viewDir );
	float dotNL = saturate( dot( normal, lightDir ) );
	float dotNV = saturate( dot( normal, viewDir ) );
	float dotNH = saturate( dot( normal, halfDir ) );
	float D = D_Charlie( sheenRoughness, dotNH );
	float V = V_Neubelt( dotNV, dotNL );
	return sheenColor * ( D * V );
}
#endif
float IBLSheenBRDF( const in vec3 normal, const in vec3 viewDir, const in float roughness ) {
	float dotNV = saturate( dot( normal, viewDir ) );
	float r2 = roughness * roughness;
	float rInv = 1.0 / ( roughness + 0.1 );
	float a = -1.9362 + 1.0678 * roughness + 0.4573 * r2 - 0.8469 * rInv;
	float b = -0.6014 + 0.5538 * roughness - 0.4670 * r2 - 0.1255 * rInv;
	float DG = exp( a * dotNV + b );
	return saturate( DG );
}
vec3 EnvironmentBRDF( const in vec3 normal, const in vec3 viewDir, const in vec3 specularColor, const in float specularF90, const in float roughness ) {
	float dotNV = saturate( dot( normal, viewDir ) );
	vec2 fab = textureLod( dfgLUT, vec2( roughness, dotNV ), 0.0 ).rg;
	return specularColor * fab.x + specularF90 * fab.y;
}
#ifdef USE_IRIDESCENCE
void computeMultiscatteringIridescence( const in vec2 fab, const in vec3 specularColor, const in float specularF90, const in float iridescence, const in vec3 iridescenceF0, inout vec3 singleScatter, inout vec3 multiScatter ) {
#else
void computeMultiscattering( const in vec2 fab, const in vec3 specularColor, const in float specularF90, inout vec3 singleScatter, inout vec3 multiScatter ) {
#endif
	#ifdef USE_IRIDESCENCE
		vec3 Fr = mix( specularColor, iridescenceF0, iridescence );
	#else
		vec3 Fr = specularColor;
	#endif
	vec3 FssEss = Fr * fab.x + specularF90 * fab.y;
	float Ess = fab.x + fab.y;
	float Ems = 1.0 - Ess;
	vec3 Favg = Fr + ( 1.0 - Fr ) * 0.047619;	vec3 Fms = FssEss * Favg / ( 1.0 - Ems * Favg );
	singleScatter += FssEss;
	multiScatter += Fms * Ems;
}
#if NUM_RECT_AREA_LIGHTS > 0
	void RE_Direct_RectArea_Physical( const in RectAreaLight rectAreaLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
		vec3 normal = geometryNormal;
		vec3 viewDir = geometryViewDir;
		vec3 position = geometryPosition;
		vec3 lightPos = rectAreaLight.position;
		vec3 halfWidth = rectAreaLight.halfWidth;
		vec3 halfHeight = rectAreaLight.halfHeight;
		vec3 lightColor = rectAreaLight.color;
		float roughness = material.roughness;
		vec3 rectCoords[ 4 ];
		rectCoords[ 0 ] = lightPos + halfWidth - halfHeight;		rectCoords[ 1 ] = lightPos - halfWidth - halfHeight;
		rectCoords[ 2 ] = lightPos - halfWidth + halfHeight;
		rectCoords[ 3 ] = lightPos + halfWidth + halfHeight;
		vec2 uv = LTC_Uv( normal, viewDir, roughness );
		vec4 t1 = textureLod( ltc_1, uv, 0.0 );
		vec4 t2 = textureLod( ltc_2, uv, 0.0 );
		mat3 mInv = mat3(
			vec3( t1.x, 0, t1.y ),
			vec3(    0, 1,    0 ),
			vec3( t1.z, 0, t1.w )
		);
		vec3 fresnel = ( material.specularColorBlended * t2.x + ( material.specularF90 - material.specularColorBlended ) * t2.y );
		reflectedLight.directSpecular += lightColor * fresnel * LTC_Evaluate( normal, viewDir, position, mInv, rectCoords );
		reflectedLight.directDiffuse += lightColor * material.diffuseContribution * LTC_Evaluate( normal, viewDir, position, mat3( 1.0 ), rectCoords );
		#ifdef USE_CLEARCOAT
			vec3 Ncc = geometryClearcoatNormal;
			vec2 uvClearcoat = LTC_Uv( Ncc, viewDir, material.clearcoatRoughness );
			vec4 t1Clearcoat = textureLod( ltc_1, uvClearcoat, 0.0 );
			vec4 t2Clearcoat = textureLod( ltc_2, uvClearcoat, 0.0 );
			mat3 mInvClearcoat = mat3(
				vec3( t1Clearcoat.x, 0, t1Clearcoat.y ),
				vec3(             0, 1,             0 ),
				vec3( t1Clearcoat.z, 0, t1Clearcoat.w )
			);
			vec3 fresnelClearcoat = material.clearcoatF0 * t2Clearcoat.x + ( material.clearcoatF90 - material.clearcoatF0 ) * t2Clearcoat.y;
			clearcoatSpecularDirect += lightColor * fresnelClearcoat * LTC_Evaluate( Ncc, viewDir, position, mInvClearcoat, rectCoords );
		#endif
	}
#endif
void RE_Direct_Physical( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
	float dotNL = saturate( dot( geometryNormal, directLight.direction ) );
	vec3 irradiance = dotNL * directLight.color;
	#ifdef USE_CLEARCOAT
		float dotNLcc = saturate( dot( geometryClearcoatNormal, directLight.direction ) );
		vec3 ccIrradiance = dotNLcc * directLight.color;
		clearcoatSpecularDirect += ccIrradiance * BRDF_GGX_Clearcoat( directLight.direction, geometryViewDir, geometryClearcoatNormal, material );
	#endif
	#ifdef USE_SHEEN
 
 		sheenSpecularDirect += irradiance * BRDF_Sheen( directLight.direction, geometryViewDir, geometryNormal, material.sheenColor, material.sheenRoughness );
 
 		float sheenAlbedoV = IBLSheenBRDF( geometryNormal, geometryViewDir, material.sheenRoughness );
 		float sheenAlbedoL = IBLSheenBRDF( geometryNormal, directLight.direction, material.sheenRoughness );
 
 		float sheenEnergyComp = 1.0 - max3( material.sheenColor ) * max( sheenAlbedoV, sheenAlbedoL );
 
 		irradiance *= sheenEnergyComp;
 
 	#endif
	vec3 specularBRDF = BRDF_GGX( directLight.direction, geometryViewDir, geometryNormal, material );
	#ifdef USE_RETROREFLECTION
		vec3 retroViewDir = reflect( - geometryViewDir, geometryNormal );
		vec3 retroSpecularBRDF = BRDF_GGX( directLight.direction, retroViewDir, geometryNormal, material );
		specularBRDF = mix( specularBRDF, retroSpecularBRDF, saturate( material.retroreflectivity ) );
	#endif
	reflectedLight.directSpecular += irradiance * specularBRDF * material.multiScatteringCompensation;
	vec3 halfDir = normalize( directLight.direction + geometryViewDir );
	float dotVH = saturate( dot( geometryViewDir, halfDir ) );
	vec3 F = F_Schlick( material.specularColor, material.specularF90, dotVH );
	#ifdef USE_RETROREFLECTION
		vec3 retroHalfDir = normalize( directLight.direction + retroViewDir );
		float dotRetroVH = saturate( dot( retroViewDir, retroHalfDir ) );
		vec3 retroF = F_Schlick( material.specularColor, material.specularF90, dotRetroVH );
		F = mix( F, retroF, saturate( material.retroreflectivity ) );
	#endif
	#ifdef USE_DIFFUSE_ROUGHNESS
		vec3 diffuseBRDF = BRDF_EON( directLight.direction, geometryViewDir, geometryNormal, material.diffuseColor, material.diffuseRoughness ) * ( 1.0 - material.metalness );
	#else
		vec3 diffuseBRDF = BRDF_Lambert( material.diffuseContribution );
	#endif
	reflectedLight.directDiffuse += irradiance * diffuseBRDF * ( 1.0 - F );
}
void RE_IndirectDiffuse_Physical( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
	vec3 singleScattering = vec3( 0.0 );
	vec3 multiScattering = vec3( 0.0 );
	#ifdef USE_IRIDESCENCE
		computeMultiscatteringIridescence( material.dfg, material.specularColor, material.specularF90, material.iridescence, material.iridescenceF0Dielectric, singleScattering, multiScattering );
	#else
		computeMultiscattering( material.dfg, material.specularColor, material.specularF90, singleScattering, multiScattering );
	#endif
	#ifdef USE_DIFFUSE_ROUGHNESS
		float dotNV = saturate( dot( geometryNormal, geometryViewDir ) );
		vec3 diffuseAlbedo = EON_DirectionalAlbedo( material.diffuseColor, material.diffuseRoughness, dotNV ) * ( 1.0 - material.metalness );
		vec3 diffuse = irradiance * RECIPROCAL_PI * diffuseAlbedo * ( 1.0 - singleScattering - multiScattering );
	#else
		vec3 diffuse = irradiance * BRDF_Lambert( material.diffuseContribution ) * ( 1.0 - singleScattering - multiScattering );
	#endif
	#ifdef USE_SHEEN
		float sheenAlbedo = IBLSheenBRDF( geometryNormal, geometryViewDir, material.sheenRoughness );
		sheenSpecularIndirect += irradiance * material.sheenColor * sheenAlbedo * RECIPROCAL_PI;
		float sheenEnergyComp = 1.0 - max3( material.sheenColor ) * sheenAlbedo;
		diffuse *= sheenEnergyComp;
	#endif
	reflectedLight.indirectDiffuse += diffuse;
}
void RE_IndirectSpecular_Physical( const in vec3 radiance, const in vec3 clearcoatRadiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight) {
	#ifdef USE_CLEARCOAT
		clearcoatSpecularIndirect += clearcoatRadiance * EnvironmentBRDF( geometryClearcoatNormal, geometryViewDir, material.clearcoatF0, material.clearcoatF90, material.clearcoatRoughness );
	#endif
	vec3 singleScatteringDielectric = vec3( 0.0 );
	vec3 multiScatteringDielectric = vec3( 0.0 );
	vec3 singleScatteringMetallic = vec3( 0.0 );
	vec3 multiScatteringMetallic = vec3( 0.0 );
	#ifdef USE_IRIDESCENCE
		computeMultiscatteringIridescence( material.dfg, material.specularColor, material.specularF90, material.iridescence, material.iridescenceF0Dielectric, singleScatteringDielectric, multiScatteringDielectric );
		computeMultiscatteringIridescence( material.dfg, material.diffuseColor, material.specularF90, material.iridescence, material.iridescenceF0Metallic, singleScatteringMetallic, multiScatteringMetallic );
	#else
		computeMultiscattering( material.dfg, material.specularColor, material.specularF90, singleScatteringDielectric, multiScatteringDielectric );
		computeMultiscattering( material.dfg, material.diffuseColor, material.specularF90, singleScatteringMetallic, multiScatteringMetallic );
	#endif
	vec3 singleScattering = mix( singleScatteringDielectric, singleScatteringMetallic, material.metalness );
	vec3 multiScattering = mix( multiScatteringDielectric, multiScatteringMetallic, material.metalness );
	vec3 indirectSpecular = radiance * ( singleScattering + multiScattering );
	#ifdef USE_SHEEN
		float sheenAlbedo = IBLSheenBRDF( geometryNormal, geometryViewDir, material.sheenRoughness );
		float sheenEnergyComp = 1.0 - max3( material.sheenColor ) * sheenAlbedo;
		indirectSpecular *= sheenEnergyComp;
	#endif
	reflectedLight.indirectSpecular += indirectSpecular;
}
#define RE_Direct				RE_Direct_Physical
#define RE_Direct_RectArea		RE_Direct_RectArea_Physical
#define RE_IndirectDiffuse		RE_IndirectDiffuse_Physical
#define RE_IndirectSpecular		RE_IndirectSpecular_Physical
float computeSpecularOcclusion( const in float dotNV, const in float ambientOcclusion, const in float roughness ) {
	return saturate( pow( dotNV + ambientOcclusion, exp2( - 16.0 * roughness - 1.0 ) ) - 1.0 + ambientOcclusion );
}
vec3 computeMultiBounceOcclusion( const in float visibility, const in vec3 albedo ) {
	vec3 a = 2.0404 * albedo - 0.3324;
	vec3 b = - 4.7951 * albedo + 0.6417;
	vec3 c = 2.7552 * albedo + 0.6903;
	return max( vec3( visibility ), ( ( visibility * a + b ) * visibility + c ) * visibility );
}`,ea=`
vec3 geometryPosition = - vViewPosition;
vec3 geometryNormal = normal;
vec3 geometryViewDir = ( isOrthographic ) ? vec3( 0, 0, 1 ) : normalize( vViewPosition );
vec3 geometryClearcoatNormal = vec3( 0.0 );
#ifdef USE_CLEARCOAT
	geometryClearcoatNormal = clearcoatNormal;
#endif
#ifdef USE_IRIDESCENCE
	float dotNVi = saturate( dot( normal, geometryViewDir ) );
	if ( material.iridescenceThickness == 0.0 ) {
		material.iridescence = 0.0;
	} else {
		material.iridescence = saturate( material.iridescence );
	}
	if ( material.iridescence > 0.0 ) {
		vec3 iridescenceFresnelDielectric = evalIridescence( 1.0, material.iridescenceIOR, dotNVi, material.iridescenceThickness, material.specularColor );
		vec3 iridescenceFresnelMetallic = evalIridescence( 1.0, material.iridescenceIOR, dotNVi, material.iridescenceThickness, material.diffuseColor );
		material.iridescenceFresnel = mix( iridescenceFresnelDielectric, iridescenceFresnelMetallic, material.metalness );
		material.iridescenceF0Dielectric = Schlick_to_F0( iridescenceFresnelDielectric, 1.0, dotNVi );
		material.iridescenceF0Metallic = Schlick_to_F0( iridescenceFresnelMetallic, 1.0, dotNVi );
	}
#endif
#ifdef STANDARD
	float dotNVms = saturate( dot( geometryNormal, geometryViewDir ) );
	material.dfg = textureLod( dfgLUT, vec2( material.roughness, dotNVms ), 0.0 ).rg;
	#if ( NUM_SUN_LIGHTS > 0 || NUM_DIR_LIGHTS > 0 || NUM_POINT_LIGHTS > 0 || NUM_SPOT_LIGHTS > 0 )
		float EssMs = material.dfg.x + material.dfg.y;
		material.multiScatteringCompensation = 1.0 + material.specularColorBlended * ( 1.0 / EssMs - 1.0 );
	#endif
#endif
IncidentLight directLight;
#if ( NUM_POINT_LIGHTS > 0 ) && defined( RE_Direct )
	PointLight pointLight;
	#if defined( USE_SHADOWMAP ) && NUM_POINT_LIGHT_SHADOWS > 0
	PointLightShadow pointLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_POINT_LIGHTS; i ++ ) {
		pointLight = pointLights[ i ];
		getPointLightInfo( pointLight, geometryPosition, directLight );
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_POINT_LIGHT_SHADOWS ) && ( defined( SHADOWMAP_TYPE_PCF ) || defined( SHADOWMAP_TYPE_BASIC ) )
		pointLightShadow = pointLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getPointShadow( pointShadowMap[ i ], pointLightShadow.shadowMapSize, pointLightShadow.shadowIntensity, pointLightShadow.shadowBias, pointLightShadow.shadowRadius, vPointShadowCoord[ i ], pointLightShadow.shadowCameraNear, pointLightShadow.shadowCameraFar ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_SPOT_LIGHTS > 0 ) && defined( RE_Direct )
	SpotLight spotLight;
	vec4 spotColor;
	vec3 spotLightCoord;
	bool inSpotLightMap;
	#if defined( USE_SHADOWMAP ) && NUM_SPOT_LIGHT_SHADOWS > 0
	SpotLightShadow spotLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SPOT_LIGHTS; i ++ ) {
		spotLight = spotLights[ i ];
		getSpotLightInfo( spotLight, geometryPosition, directLight );
		#if ( UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS_WITH_MAPS )
		#define SPOT_LIGHT_MAP_INDEX UNROLLED_LOOP_INDEX
		#elif ( UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS )
		#define SPOT_LIGHT_MAP_INDEX NUM_SPOT_LIGHT_MAPS
		#else
		#define SPOT_LIGHT_MAP_INDEX ( UNROLLED_LOOP_INDEX - NUM_SPOT_LIGHT_SHADOWS + NUM_SPOT_LIGHT_SHADOWS_WITH_MAPS )
		#endif
		#if ( SPOT_LIGHT_MAP_INDEX < NUM_SPOT_LIGHT_MAPS )
			spotLightCoord = vSpotLightCoord[ i ].xyz / vSpotLightCoord[ i ].w;
			inSpotLightMap = all( lessThan( abs( spotLightCoord * 2. - 1. ), vec3( 1.0 ) ) );
			spotColor = texture2D( spotLightMap[ SPOT_LIGHT_MAP_INDEX ], spotLightCoord.xy );
			directLight.color = inSpotLightMap ? directLight.color * spotColor.rgb : directLight.color;
		#endif
		#undef SPOT_LIGHT_MAP_INDEX
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS )
		spotLightShadow = spotLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getShadow( spotShadowMap[ i ], spotLightShadow.shadowMapSize, spotLightShadow.shadowIntensity, spotLightShadow.shadowBias, spotLightShadow.shadowRadius, vSpotLightCoord[ i ] ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_SUN_LIGHTS > 0 ) && defined( RE_Direct )
	SunLight sunLight;
	#if defined( USE_SHADOWMAP ) && NUM_SUN_LIGHT_SHADOWS > 0
	SunLightShadow sunLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SUN_LIGHTS; i ++ ) {
		sunLight = sunLights[ i ];
		getSunLightInfo( sunLight, directLight );
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_SUN_LIGHT_SHADOWS )
		sunLightShadow = sunLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getSunShadow( sunShadowMap[ i ], sunLightShadow, UNROLLED_LOOP_INDEX ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_DIR_LIGHTS > 0 ) && defined( RE_Direct )
	DirectionalLight directionalLight;
	#if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
	DirectionalLightShadow directionalLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_DIR_LIGHTS; i ++ ) {
		directionalLight = directionalLights[ i ];
		getDirectionalLightInfo( directionalLight, directLight );
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_DIR_LIGHT_SHADOWS )
		directionalLightShadow = directionalLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getShadow( directionalShadowMap[ i ], directionalLightShadow.shadowMapSize, directionalLightShadow.shadowIntensity, directionalLightShadow.shadowBias, directionalLightShadow.shadowRadius, vDirectionalShadowCoord[ i ] ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_RECT_AREA_LIGHTS > 0 ) && defined( RE_Direct_RectArea )
	RectAreaLight rectAreaLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_RECT_AREA_LIGHTS; i ++ ) {
		rectAreaLight = rectAreaLights[ i ];
		RE_Direct_RectArea( rectAreaLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if defined( RE_IndirectDiffuse )
	vec3 irradiance = getAmbientLightIrradiance( ambientLightColor );
	#if ( NUM_HEMI_LIGHTS > 0 )
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_HEMI_LIGHTS; i ++ ) {
			irradiance += getHemisphereLightIrradiance( hemisphereLights[ i ], geometryNormal );
		}
		#pragma unroll_loop_end
	#endif
	#if NUM_LIGHT_PROBE_GRIDS > 0
		vec3 probeWorldPos = ( ( vec4( geometryPosition, 1.0 ) - viewMatrix[ 3 ] ) * viewMatrix ).xyz;
		vec3 probeWorldNormal = transformNormalByInverseViewMatrix( geometryNormal, viewMatrix );
		int probeGrid = - 1;
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_LIGHT_PROBE_GRIDS; i ++ ) {
			if ( isInsideLightProbeGrid( probeWorldPos, probeWorldNormal, probesMin[ i ], probesMax[ i ], probesResolution[ i ] ) ) probeGrid = UNROLLED_LOOP_INDEX;
		}
		#pragma unroll_loop_end
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_LIGHT_PROBE_GRIDS; i ++ ) {
			if ( probeGrid == UNROLLED_LOOP_INDEX ) irradiance += getLightProbeGridIrradiance( probesSH[ i ], probesMin[ i ], probesMax[ i ], probesResolution[ i ], probeWorldPos, probeWorldNormal ) * probesIntensity[ i ];
		}
		#pragma unroll_loop_end
	#endif
#endif
#if defined( RE_IndirectSpecular )
	#ifdef USE_ANISOTROPY
		vec3 radianceNormal = getAnisotropyBentNormal( geometryViewDir, geometryNormal, material.roughness, material.anisotropyB, material.anisotropy );
	#else
		vec3 radianceNormal = geometryNormal;
	#endif
	vec3 radiance = getIndirectLightRadiance( reflect( - geometryViewDir, radianceNormal ), radianceNormal, material.roughness );
	#ifdef USE_RETROREFLECTION
		radiance = mix( radiance, getIndirectLightRadiance( geometryViewDir, radianceNormal, material.roughness ), saturate( material.retroreflectivity ) );
	#endif
	vec3 clearcoatRadiance = vec3( 0.0 );
	#ifdef USE_CLEARCOAT
		clearcoatRadiance += getIndirectLightRadiance( reflect( - geometryViewDir, geometryClearcoatNormal ), geometryClearcoatNormal, material.clearcoatRoughness );
	#endif
#endif`,ia=`#if defined( RE_IndirectDiffuse )
	#ifdef USE_LIGHTMAP
		vec4 lightMapTexel = texture2D( lightMap, vLightMapUv );
		vec3 lightMapIrradiance = lightMapTexel.rgb * lightMapIntensity;
		irradiance += lightMapIrradiance;
	#endif
	#if defined( USE_ENVMAP ) && defined( ENVMAP_TYPE_PMREM )
		#if defined( STANDARD ) || defined( LAMBERT ) || defined( PHONG )
			irradiance += getIBLIrradiance( geometryNormal );
		#endif
	#endif
#endif
#if defined( USE_ENVMAP ) && defined( RE_IndirectSpecular )
	#ifdef USE_ANISOTROPY
		vec3 iblRadiance = getIBLAnisotropyRadiance( geometryViewDir, geometryNormal, material.roughness, material.anisotropyB, material.anisotropy );
	#else
		vec3 iblRadiance = getIBLRadiance( geometryViewDir, geometryNormal, material.roughness );
	#endif
	#ifdef USE_RETROREFLECTION
		#ifdef USE_ANISOTROPY
			vec3 retroIBLRadiance = getIBLAnisotropyRetroRadiance( geometryViewDir, geometryNormal, material.roughness, material.anisotropyB, material.anisotropy );
		#else
			vec3 retroIBLRadiance = getIBLRetroRadiance( geometryViewDir, geometryNormal, material.roughness );
		#endif
		iblRadiance = mix( iblRadiance, retroIBLRadiance, saturate( material.retroreflectivity ) );
	#endif
	radiance += iblRadiance;
	#ifdef USE_CLEARCOAT
		clearcoatRadiance += getIBLRadiance( geometryViewDir, geometryClearcoatNormal, material.clearcoatRoughness );
	#endif
#endif`,na=`#if defined( RE_IndirectDiffuse )
	RE_IndirectDiffuse( irradiance, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
#endif
#if defined( RE_IndirectSpecular )
	RE_IndirectSpecular( radiance, clearcoatRadiance, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
#endif`,sa=`#if NUM_LIGHT_PROBE_GRIDS > 0
uniform highp sampler3D probesSH[ NUM_LIGHT_PROBE_GRIDS ];
uniform vec3 probesMin[ NUM_LIGHT_PROBE_GRIDS ];
uniform vec3 probesMax[ NUM_LIGHT_PROBE_GRIDS ];
uniform vec3 probesResolution[ NUM_LIGHT_PROBE_GRIDS ];
uniform float probesIntensity[ NUM_LIGHT_PROBE_GRIDS ];
bool isInsideLightProbeGrid( vec3 worldPos, vec3 worldNormal, vec3 probesMin, vec3 probesMax, vec3 probesResolution ) {
	vec3 spacing = ( probesMax - probesMin ) / probesResolution;
	vec3 samplePos = worldPos + worldNormal * spacing * 0.5 * step( 1.5, probesResolution );
	vec3 margin = spacing * 0.01;
	return all( greaterThanEqual( samplePos, probesMin - margin ) ) && all( lessThanEqual( samplePos, probesMax + margin ) );
}
vec3 getLightProbeGridIrradiance( highp sampler3D probesSH, vec3 probesMin, vec3 probesMax, vec3 probesResolution, vec3 worldPos, vec3 worldNormal ) {
	vec3 res = probesResolution;
	vec3 gridRange = probesMax - probesMin;
	vec3 probeSpacing = gridRange / res;
	vec3 samplePos = worldPos + worldNormal * probeSpacing * 0.5;
	vec3 uvw = clamp( ( samplePos - probesMin ) / gridRange, 0.5 / res, 1.0 - 0.5 / res );
	float nz          = res.z;
	float paddedSlices = nz + 2.0;
	float atlasDepth  = 7.0 * paddedSlices;
	float uvZBase     = uvw.z * nz + 1.0;
	vec4 s0 = textureLod( probesSH, vec3( uvw.xy, ( uvZBase                       ) / atlasDepth ), 0.0 );
	vec4 s1 = textureLod( probesSH, vec3( uvw.xy, ( uvZBase +       paddedSlices   ) / atlasDepth ), 0.0 );
	vec4 s2 = textureLod( probesSH, vec3( uvw.xy, ( uvZBase + 2.0 * paddedSlices   ) / atlasDepth ), 0.0 );
	vec4 s3 = textureLod( probesSH, vec3( uvw.xy, ( uvZBase + 3.0 * paddedSlices   ) / atlasDepth ), 0.0 );
	vec4 s4 = textureLod( probesSH, vec3( uvw.xy, ( uvZBase + 4.0 * paddedSlices   ) / atlasDepth ), 0.0 );
	vec4 s5 = textureLod( probesSH, vec3( uvw.xy, ( uvZBase + 5.0 * paddedSlices   ) / atlasDepth ), 0.0 );
	vec4 s6 = textureLod( probesSH, vec3( uvw.xy, ( uvZBase + 6.0 * paddedSlices   ) / atlasDepth ), 0.0 );
	vec3 c0 = s0.xyz;
	vec3 c1 = vec3( s0.w, s1.xy );
	vec3 c2 = vec3( s1.zw, s2.x );
	vec3 c3 = s2.yzw;
	vec3 c4 = s3.xyz;
	vec3 c5 = vec3( s3.w, s4.xy );
	vec3 c6 = vec3( s4.zw, s5.x );
	vec3 c7 = s5.yzw;
	vec3 c8 = s6.xyz;
	float x = worldNormal.x, y = worldNormal.y, z = worldNormal.z;
	vec3 result = c0 * 0.886227;
	result += c1 * 2.0 * 0.511664 * y;
	result += c2 * 2.0 * 0.511664 * z;
	result += c3 * 2.0 * 0.511664 * x;
	result += c4 * 2.0 * 0.429043 * x * y;
	result += c5 * 2.0 * 0.429043 * y * z;
	result += c6 * ( 0.743125 * z * z - 0.247708 );
	result += c7 * 2.0 * 0.429043 * x * z;
	result += c8 * 0.429043 * ( x * x - y * y );
	return max( result, vec3( 0.0 ) );
}
#endif`,ra=`#if defined( USE_LOGARITHMIC_DEPTH_BUFFER )
	gl_FragDepth = vIsPerspective == 0.0 ? gl_FragCoord.z : log2( vFragDepth ) * logDepthBufFC * 0.5;
#endif`,aa=`#if defined( USE_LOGARITHMIC_DEPTH_BUFFER )
	uniform float logDepthBufFC;
	varying float vFragDepth;
	varying float vIsPerspective;
#endif`,oa=`#ifdef USE_LOGARITHMIC_DEPTH_BUFFER
	varying float vFragDepth;
	varying float vIsPerspective;
#endif`,la=`#ifdef USE_LOGARITHMIC_DEPTH_BUFFER
	vFragDepth = 1.0 + gl_Position.w;
	vIsPerspective = float( isPerspectiveMatrix( projectionMatrix ) );
#endif`,ca=`#ifdef USE_MAP
	vec4 sampledDiffuseColor = texture2D( map, vMapUv );
	#ifdef DECODE_VIDEO_TEXTURE
		sampledDiffuseColor = sRGBTransferEOTF( sampledDiffuseColor );
	#endif
	diffuseColor *= sampledDiffuseColor;
#endif`,ha=`#ifdef USE_MAP
	uniform sampler2D map;
#endif`,fa=`#if defined( USE_MAP ) || defined( USE_ALPHAMAP )
	#if defined( USE_POINTS_UV )
		vec2 uv = vUv;
	#else
		vec2 uv = ( uvTransform * vec3( gl_PointCoord.x, 1.0 - gl_PointCoord.y, 1 ) ).xy;
	#endif
#endif
#ifdef USE_MAP
	diffuseColor *= texture2D( map, uv );
#endif
#ifdef USE_ALPHAMAP
	diffuseColor.a *= texture2D( alphaMap, uv ).g;
#endif`,ua=`#if defined( USE_POINTS_UV )
	varying vec2 vUv;
#else
	#if defined( USE_MAP ) || defined( USE_ALPHAMAP )
		uniform mat3 uvTransform;
	#endif
#endif
#ifdef USE_MAP
	uniform sampler2D map;
#endif
#ifdef USE_ALPHAMAP
	uniform sampler2D alphaMap;
#endif`,da=`float metalnessFactor = metalness;
#ifdef USE_METALNESSMAP
	vec4 texelMetalness = texture2D( metalnessMap, vMetalnessMapUv );
	metalnessFactor *= texelMetalness.b;
#endif`,pa=`#ifdef USE_METALNESSMAP
	uniform sampler2D metalnessMap;
#endif`,ma=`#ifdef USE_INSTANCING_MORPH
	float morphTargetInfluences[ MORPHTARGETS_COUNT ];
	float morphTargetBaseInfluence = texelFetch( morphTexture, ivec2( 0, gl_InstanceID ), 0 ).r;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		morphTargetInfluences[i] =  texelFetch( morphTexture, ivec2( i + 1, gl_InstanceID ), 0 ).r;
	}
#endif`,ga=`#if defined( USE_MORPHCOLORS )
	#if defined( USE_COLOR_ALPHA )
		vColor *= morphTargetBaseInfluence;
	#elif defined( USE_COLOR )
		vColor.rgb *= morphTargetBaseInfluence;
	#endif
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		#if defined( USE_COLOR_ALPHA )
			if ( morphTargetInfluences[ i ] != 0.0 ) vColor += getMorph( gl_VertexID, i, 2 ) * morphTargetInfluences[ i ];
		#elif defined( USE_COLOR )
			if ( morphTargetInfluences[ i ] != 0.0 ) vColor.rgb += getMorph( gl_VertexID, i, 2 ).rgb * morphTargetInfluences[ i ];
		#endif
	}
#endif`,xa=`#ifdef USE_MORPHNORMALS
	objectNormal *= morphTargetBaseInfluence;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		if ( morphTargetInfluences[ i ] != 0.0 ) objectNormal += getMorph( gl_VertexID, i, 1 ).xyz * morphTargetInfluences[ i ];
	}
#endif`,va=`#ifdef USE_MORPHTARGETS
	#ifndef USE_INSTANCING_MORPH
		uniform float morphTargetBaseInfluence;
		uniform float morphTargetInfluences[ MORPHTARGETS_COUNT ];
	#endif
	uniform sampler2DArray morphTargetsTexture;
	uniform ivec2 morphTargetsTextureSize;
	vec4 getMorph( const in int vertexIndex, const in int morphTargetIndex, const in int offset ) {
		int texelIndex = vertexIndex * MORPHTARGETS_TEXTURE_STRIDE + offset;
		int y = texelIndex / morphTargetsTextureSize.x;
		int x = texelIndex - y * morphTargetsTextureSize.x;
		ivec3 morphUV = ivec3( x, y, morphTargetIndex );
		return texelFetch( morphTargetsTexture, morphUV, 0 );
	}
#endif`,ya=`#ifdef USE_MORPHTARGETS
	transformed *= morphTargetBaseInfluence;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		if ( morphTargetInfluences[ i ] != 0.0 ) transformed += getMorph( gl_VertexID, i, 0 ).xyz * morphTargetInfluences[ i ];
	}
#endif`,Ma=`float faceDirection = gl_FrontFacing ? 1.0 : - 1.0;
#ifdef FLAT_SHADED
	vec3 fdx = dFdx( vViewPosition );
	vec3 fdy = dFdy( vViewPosition );
	vec3 normal = normalize( cross( fdx, fdy ) );
#else
	vec3 normal = normalize( vNormal );
	#ifdef DOUBLE_SIDED
		normal *= faceDirection;
	#endif
#endif
#if defined( USE_NORMALMAP_TANGENTSPACE ) || defined( USE_CLEARCOAT_NORMALMAP ) || defined( USE_ANISOTROPY )
	#ifdef USE_TANGENT
		mat3 tbn = mat3( normalize( vTangent ), normalize( vBitangent ), normal );
	#else
		mat3 tbn = getTangentFrame( - vViewPosition, normal,
		#if defined( USE_NORMALMAP )
			vNormalMapUv
		#elif defined( USE_CLEARCOAT_NORMALMAP )
			vClearcoatNormalMapUv
		#else
			vUv
		#endif
		);
	#endif
	#ifdef DOUBLE_SIDED
		tbn[0] *= faceDirection;
		tbn[1] *= faceDirection;
	#endif
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	#ifdef USE_TANGENT
		mat3 tbn2 = mat3( normalize( vTangent ), normalize( vBitangent ), normal );
	#else
		mat3 tbn2 = getTangentFrame( - vViewPosition, normal, vClearcoatNormalMapUv );
	#endif
	#ifdef DOUBLE_SIDED
		tbn2[0] *= faceDirection;
		tbn2[1] *= faceDirection;
	#endif
#endif
vec3 nonPerturbedNormal = normal;`,wa=`#ifdef USE_NORMALMAP_OBJECTSPACE
	normal = texture2D( normalMap, vNormalMapUv ).xyz * 2.0 - 1.0;
	#ifdef FLIP_SIDED
		normal = - normal;
	#endif
	#ifdef DOUBLE_SIDED
		normal = normal * faceDirection;
	#endif
	normal = normalize( normalMatrix * normal );
#elif defined( USE_NORMALMAP_TANGENTSPACE )
	vec3 mapN = texture2D( normalMap, vNormalMapUv ).xyz * 2.0 - 1.0;
	#if defined( USE_PACKED_NORMALMAP )
		mapN = vec3( mapN.xy, sqrt( saturate( 1.0 - dot( mapN.xy, mapN.xy ) ) ) );
	#endif
	mapN.xy *= normalScale;
	normal = normalize( tbn * mapN );
#elif defined( USE_BUMPMAP )
	normal = perturbNormalArb( - vViewPosition, normal, dHdxy_fwd(), faceDirection );
#endif`,ba=`#ifndef FLAT_SHADED
	varying vec3 vNormal;
	#ifdef USE_TANGENT
		varying vec3 vTangent;
		varying vec3 vBitangent;
	#endif
#endif`,_a=`#ifndef FLAT_SHADED
	varying vec3 vNormal;
	#ifdef USE_TANGENT
		varying vec3 vTangent;
		varying vec3 vBitangent;
	#endif
#endif`,Sa=`#ifndef FLAT_SHADED
	vNormal = normalize( transformedNormal );
	#ifdef USE_TANGENT
		vTangent = normalize( transformedTangent );
		vBitangent = normalize( cross( vNormal, vTangent ) * tangent.w );
		#ifdef FLIP_SIDED
			vBitangent = - vBitangent;
		#endif
	#endif
#endif`,Ea=`#ifdef USE_NORMALMAP
	uniform sampler2D normalMap;
	uniform vec2 normalScale;
#endif
#ifdef USE_NORMALMAP_OBJECTSPACE
	uniform mat3 normalMatrix;
#endif
#if ! defined ( USE_TANGENT ) && ( defined ( USE_NORMALMAP_TANGENTSPACE ) || defined ( USE_CLEARCOAT_NORMALMAP ) || defined( USE_ANISOTROPY ) )
	mat3 getTangentFrame( vec3 eye_pos, vec3 surf_norm, vec2 uv ) {
		vec3 q0 = dFdx( eye_pos.xyz );
		vec3 q1 = dFdy( eye_pos.xyz );
		vec2 st0 = dFdx( uv.st );
		vec2 st1 = dFdy( uv.st );
		vec3 N = surf_norm;
		vec3 q1perp = cross( q1, N );
		vec3 q0perp = cross( N, q0 );
		vec3 T = q1perp * st0.x + q0perp * st1.x;
		vec3 B = q1perp * st0.y + q0perp * st1.y;
		float det = max( dot( T, T ), dot( B, B ) );
		float scale = ( det == 0.0 ) ? 0.0 : inversesqrt( det );
		return mat3( T * scale, B * scale, N );
	}
#endif`,Ta=`#ifdef USE_CLEARCOAT
	vec3 clearcoatNormal = nonPerturbedNormal;
#endif`,Aa=`#ifdef USE_CLEARCOAT_NORMALMAP
	vec3 clearcoatMapN = texture2D( clearcoatNormalMap, vClearcoatNormalMapUv ).xyz * 2.0 - 1.0;
	clearcoatMapN.xy *= clearcoatNormalScale;
	clearcoatNormal = normalize( tbn2 * clearcoatMapN );
#endif`,Ra=`#ifdef USE_CLEARCOATMAP
	uniform sampler2D clearcoatMap;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	uniform sampler2D clearcoatNormalMap;
	uniform vec2 clearcoatNormalScale;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	uniform sampler2D clearcoatRoughnessMap;
#endif`,Ca=`#ifdef USE_IRIDESCENCEMAP
	uniform sampler2D iridescenceMap;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	uniform sampler2D iridescenceThicknessMap;
#endif`,Pa=`#ifdef OPAQUE
diffuseColor.a = 1.0;
#endif
#ifdef USE_TRANSMISSION
diffuseColor.a *= material.transmissionAlpha;
#endif
gl_FragColor = vec4( outgoingLight, diffuseColor.a );`,Ia=`vec3 packNormalToRGB( const in vec3 normal ) {
	return normalize( normal ) * 0.5 + 0.5;
}
vec3 unpackRGBToNormal( const in vec3 rgb ) {
	return 2.0 * rgb.xyz - 1.0;
}
const float PackUpscale = 256. / 255.;const float UnpackDownscale = 255. / 256.;const float ShiftRight8 = 1. / 256.;
const float Inv255 = 1. / 255.;
const vec4 PackFactors = vec4( 1.0, 256.0, 256.0 * 256.0, 256.0 * 256.0 * 256.0 );
const vec2 UnpackFactors2 = vec2( UnpackDownscale, 1.0 / PackFactors.g );
const vec3 UnpackFactors3 = vec3( UnpackDownscale / PackFactors.rg, 1.0 / PackFactors.b );
const vec4 UnpackFactors4 = vec4( UnpackDownscale / PackFactors.rgb, 1.0 / PackFactors.a );
vec4 packDepthToRGBA( const in float v ) {
	if( v <= 0.0 )
		return vec4( 0., 0., 0., 0. );
	if( v >= 1.0 )
		return vec4( 1., 1., 1., 1. );
	float vuf;
	float af = modf( v * PackFactors.a, vuf );
	float bf = modf( vuf * ShiftRight8, vuf );
	float gf = modf( vuf * ShiftRight8, vuf );
	return vec4( vuf * Inv255, gf * PackUpscale, bf * PackUpscale, af );
}
vec3 packDepthToRGB( const in float v ) {
	if( v <= 0.0 )
		return vec3( 0., 0., 0. );
	if( v >= 1.0 )
		return vec3( 1., 1., 1. );
	float vuf;
	float bf = modf( v * PackFactors.b, vuf );
	float gf = modf( vuf * ShiftRight8, vuf );
	return vec3( vuf * Inv255, gf * PackUpscale, bf );
}
vec2 packDepthToRG( const in float v ) {
	if( v <= 0.0 )
		return vec2( 0., 0. );
	if( v >= 1.0 )
		return vec2( 1., 1. );
	float vuf;
	float gf = modf( v * 256., vuf );
	return vec2( vuf * Inv255, gf );
}
float unpackRGBAToDepth( const in vec4 v ) {
	return dot( v, UnpackFactors4 );
}
float unpackRGBToDepth( const in vec3 v ) {
	return dot( v, UnpackFactors3 );
}
float unpackRGToDepth( const in vec2 v ) {
	return v.r * UnpackFactors2.r + v.g * UnpackFactors2.g;
}
vec4 pack2HalfToRGBA( const in vec2 v ) {
	vec4 r = vec4( v.x, fract( v.x * 255.0 ), v.y, fract( v.y * 255.0 ) );
	return vec4( r.x - r.y / 255.0, r.y, r.z - r.w / 255.0, r.w );
}
vec2 unpackRGBATo2Half( const in vec4 v ) {
	return vec2( v.x + ( v.y / 255.0 ), v.z + ( v.w / 255.0 ) );
}
float viewZToOrthographicDepth( const in float viewZ, const in float near, const in float far ) {
	return ( viewZ + near ) / ( near - far );
}
float orthographicDepthToViewZ( const in float depth, const in float near, const in float far ) {
	#ifdef USE_REVERSED_DEPTH_BUFFER
	
		return depth * ( far - near ) - far;
	#else
		return depth * ( near - far ) - near;
	#endif
}
float viewZToPerspectiveDepth( const in float viewZ, const in float near, const in float far ) {
	return ( ( near + viewZ ) * far ) / ( ( far - near ) * viewZ );
}
float perspectiveDepthToViewZ( const in float depth, const in float near, const in float far ) {
	
	#ifdef USE_REVERSED_DEPTH_BUFFER
		return ( near * far ) / ( ( near - far ) * depth - near );
	#else
		return ( near * far ) / ( ( far - near ) * depth - far );
	#endif
}`,La=`#ifdef PREMULTIPLIED_ALPHA
	gl_FragColor.rgb *= gl_FragColor.a;
#endif`,ka=`vec4 mvPosition = vec4( transformed, 1.0 );
#ifdef USE_BATCHING
	mvPosition = batchingMatrix * mvPosition;
#endif
#ifdef USE_INSTANCING
	mvPosition = instanceMatrix * mvPosition;
#endif
mvPosition = modelViewMatrix * mvPosition;
gl_Position = projectionMatrix * mvPosition;`,za=`#ifdef DITHERING
	gl_FragColor.rgb = dithering( gl_FragColor.rgb );
#endif`,Da=`#ifdef DITHERING
	vec3 dithering( vec3 color ) {
		float grid_position = rand( gl_FragCoord.xy );
		vec3 dither_shift_RGB = vec3( 0.25 / 255.0, -0.25 / 255.0, 0.25 / 255.0 );
		dither_shift_RGB = mix( 2.0 * dither_shift_RGB, -2.0 * dither_shift_RGB, grid_position );
		return color + dither_shift_RGB;
	}
#endif`,Na=`float roughnessFactor = roughness;
#ifdef USE_ROUGHNESSMAP
	vec4 texelRoughness = texture2D( roughnessMap, vRoughnessMapUv );
	roughnessFactor *= texelRoughness.g;
#endif`,Ua=`#ifdef USE_ROUGHNESSMAP
	uniform sampler2D roughnessMap;
#endif`,Fa=`#if NUM_SPOT_LIGHT_COORDS > 0
	varying vec4 vSpotLightCoord[ NUM_SPOT_LIGHT_COORDS ];
#endif
#if NUM_SPOT_LIGHT_MAPS > 0
	uniform sampler2D spotLightMap[ NUM_SPOT_LIGHT_MAPS ];
#endif
#ifdef USE_SHADOWMAP
	#if NUM_SUN_LIGHT_SHADOWS > 0
		#define SUN_LIGHT_CASCADES 2
		#if defined( SHADOWMAP_TYPE_PCF )
			uniform sampler2DShadow sunShadowMap[ NUM_SUN_LIGHT_SHADOWS ];
		#else
			uniform sampler2D sunShadowMap[ NUM_SUN_LIGHT_SHADOWS ];
		#endif
		uniform mat4 sunShadowMatrix[ NUM_SUN_LIGHT_SHADOWS * SUN_LIGHT_CASCADES ];
		uniform vec4 sunShadowCascade[ NUM_SUN_LIGHT_SHADOWS * SUN_LIGHT_CASCADES ];
		varying vec4 vSunShadowWorldPosition;
		varying vec3 vSunShadowWorldNormal;
		struct SunLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform SunLightShadow sunLightShadows[ NUM_SUN_LIGHT_SHADOWS ];
	#endif
	#if NUM_DIR_LIGHT_SHADOWS > 0
		#if defined( SHADOWMAP_TYPE_PCF )
			uniform sampler2DShadow directionalShadowMap[ NUM_DIR_LIGHT_SHADOWS ];
		#else
			uniform sampler2D directionalShadowMap[ NUM_DIR_LIGHT_SHADOWS ];
		#endif
		varying vec4 vDirectionalShadowCoord[ NUM_DIR_LIGHT_SHADOWS ];
		struct DirectionalLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform DirectionalLightShadow directionalLightShadows[ NUM_DIR_LIGHT_SHADOWS ];
	#endif
	#if NUM_SPOT_LIGHT_SHADOWS > 0
		#if defined( SHADOWMAP_TYPE_PCF )
			uniform sampler2DShadow spotShadowMap[ NUM_SPOT_LIGHT_SHADOWS ];
		#else
			uniform sampler2D spotShadowMap[ NUM_SPOT_LIGHT_SHADOWS ];
		#endif
		struct SpotLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform SpotLightShadow spotLightShadows[ NUM_SPOT_LIGHT_SHADOWS ];
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
		#if defined( SHADOWMAP_TYPE_PCF )
			uniform samplerCubeShadow pointShadowMap[ NUM_POINT_LIGHT_SHADOWS ];
		#elif defined( SHADOWMAP_TYPE_BASIC )
			uniform samplerCube pointShadowMap[ NUM_POINT_LIGHT_SHADOWS ];
		#endif
		varying vec4 vPointShadowCoord[ NUM_POINT_LIGHT_SHADOWS ];
		struct PointLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
			float shadowCameraNear;
			float shadowCameraFar;
		};
		uniform PointLightShadow pointLightShadows[ NUM_POINT_LIGHT_SHADOWS ];
	#endif
	#if defined( SHADOWMAP_TYPE_PCF )
		float interleavedGradientNoise( vec2 position ) {
			return fract( 52.9829189 * fract( dot( position, vec2( 0.06711056, 0.00583715 ) ) ) );
		}
		vec2 vogelDiskSample( int sampleIndex, int samplesCount, float phi ) {
			const float goldenAngle = 2.399963229728653;
			float r = sqrt( ( float( sampleIndex ) + 0.5 ) / float( samplesCount ) );
			float theta = float( sampleIndex ) * goldenAngle + phi;
			return vec2( cos( theta ), sin( theta ) ) * r;
		}
	#endif
	#if defined( SHADOWMAP_TYPE_PCF )
		float getShadow( sampler2DShadow shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord ) {
			float shadow = 1.0;
			shadowCoord.xyz /= shadowCoord.w;
			#ifdef USE_REVERSED_DEPTH_BUFFER
				shadowCoord.z -= shadowBias;
			#else
				shadowCoord.z += shadowBias;
			#endif
			bool inFrustum = shadowCoord.x >= 0.0 && shadowCoord.x <= 1.0 && shadowCoord.y >= 0.0 && shadowCoord.y <= 1.0;
			bool frustumTest = inFrustum && shadowCoord.z <= 1.0;
			if ( frustumTest ) {
				vec2 texelSize = vec2( 1.0 ) / shadowMapSize;
				vec2 radius = shadowRadius * texelSize;
				float phi = interleavedGradientNoise( gl_FragCoord.xy ) * PI2;
				shadow = (
					texture( shadowMap, vec3( shadowCoord.xy + vogelDiskSample( 0, 5, phi ) * radius, shadowCoord.z ) ) +
					texture( shadowMap, vec3( shadowCoord.xy + vogelDiskSample( 1, 5, phi ) * radius, shadowCoord.z ) ) +
					texture( shadowMap, vec3( shadowCoord.xy + vogelDiskSample( 2, 5, phi ) * radius, shadowCoord.z ) ) +
					texture( shadowMap, vec3( shadowCoord.xy + vogelDiskSample( 3, 5, phi ) * radius, shadowCoord.z ) ) +
					texture( shadowMap, vec3( shadowCoord.xy + vogelDiskSample( 4, 5, phi ) * radius, shadowCoord.z ) )
				) * 0.2;
			}
			return mix( 1.0, shadow, shadowIntensity );
		}
	#elif defined( SHADOWMAP_TYPE_VSM )
		float getShadow( sampler2D shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord ) {
			float shadow = 1.0;
			shadowCoord.xyz /= shadowCoord.w;
			#ifdef USE_REVERSED_DEPTH_BUFFER
				shadowCoord.z -= shadowBias;
			#else
				shadowCoord.z += shadowBias;
			#endif
			bool inFrustum = shadowCoord.x >= 0.0 && shadowCoord.x <= 1.0 && shadowCoord.y >= 0.0 && shadowCoord.y <= 1.0;
			bool frustumTest = inFrustum && shadowCoord.z <= 1.0;
			if ( frustumTest ) {
				vec2 distribution = textureLod( shadowMap, shadowCoord.xy, 0.0 ).rg;
				float mean = distribution.x;
				float variance = distribution.y * distribution.y;
				#ifdef USE_REVERSED_DEPTH_BUFFER
					float hard_shadow = step( mean, shadowCoord.z );
				#else
					float hard_shadow = step( shadowCoord.z, mean );
				#endif
				
				if ( hard_shadow == 1.0 ) {
					shadow = 1.0;
				} else {
					variance = max( variance, 0.0000001 );
					float d = shadowCoord.z - mean;
					float p_max = variance / ( variance + d * d );
					p_max = clamp( ( p_max - 0.3 ) / 0.65, 0.0, 1.0 );
					shadow = max( hard_shadow, p_max );
				}
			}
			return mix( 1.0, shadow, shadowIntensity );
		}
	#else
		float getShadow( sampler2D shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord ) {
			float shadow = 1.0;
			shadowCoord.xyz /= shadowCoord.w;
			#ifdef USE_REVERSED_DEPTH_BUFFER
				shadowCoord.z -= shadowBias;
			#else
				shadowCoord.z += shadowBias;
			#endif
			bool inFrustum = shadowCoord.x >= 0.0 && shadowCoord.x <= 1.0 && shadowCoord.y >= 0.0 && shadowCoord.y <= 1.0;
			bool frustumTest = inFrustum && shadowCoord.z <= 1.0;
			if ( frustumTest ) {
				float depth = textureLod( shadowMap, shadowCoord.xy, 0.0 ).r;
				#ifdef USE_REVERSED_DEPTH_BUFFER
					shadow = step( depth, shadowCoord.z );
				#else
					shadow = step( shadowCoord.z, depth );
				#endif
			}
			return mix( 1.0, shadow, shadowIntensity );
		}
	#endif
	#if NUM_SUN_LIGHT_SHADOWS > 0
		float getSunShadow(
			#if defined( SHADOWMAP_TYPE_PCF )
				sampler2DShadow shadowMap,
			#else
				sampler2D shadowMap,
			#endif
			SunLightShadow sunLightShadow,
			int shadowIndex
		) {
			vec4 shadowWorldPosition = vec4( vSunShadowWorldPosition.xyz + vSunShadowWorldNormal * sunLightShadow.shadowNormalBias, 1.0 );
			float viewDepth = vSunShadowWorldPosition.w;
			int cascadeOffset = shadowIndex * SUN_LIGHT_CASCADES;
			float shadow = 1.0;
			for ( int i = SUN_LIGHT_CASCADES - 1; i >= 0; i -- ) {
				vec4 cascade = sunShadowCascade[ cascadeOffset + i ];
				if ( viewDepth >= cascade.x && viewDepth < cascade.y ) {
					float cascadeShadow = getShadow(
						shadowMap,
						sunLightShadow.shadowMapSize,
						sunLightShadow.shadowIntensity,
						sunLightShadow.shadowBias,
						sunLightShadow.shadowRadius,
						sunShadowMatrix[ cascadeOffset + i ] * shadowWorldPosition
					);
					shadow = mix( cascadeShadow, shadow, smoothstep( cascade.z, cascade.y, viewDepth ) );
				}
			}
			return shadow;
		}
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
	#if defined( SHADOWMAP_TYPE_PCF )
	float getPointShadow( samplerCubeShadow shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord, float shadowCameraNear, float shadowCameraFar ) {
		float shadow = 1.0;
		vec3 lightToPosition = shadowCoord.xyz;
		vec3 bd3D = normalize( lightToPosition );
		vec3 absVec = abs( lightToPosition );
		float viewSpaceZ = max( max( absVec.x, absVec.y ), absVec.z );
		if ( viewSpaceZ - shadowCameraFar <= 0.0 && viewSpaceZ - shadowCameraNear >= 0.0 ) {
			float lightDistance = length( lightToPosition );
			float depthRange = shadowCameraFar - shadowCameraNear;
			#ifdef USE_REVERSED_DEPTH_BUFFER
				float depthA = - shadowCameraNear / depthRange - shadowBias;
				float depthB = shadowCameraNear * shadowCameraFar / ( depthRange * lightDistance );
			#else
				float depthA = shadowCameraFar / depthRange + shadowBias;
				float depthB = - shadowCameraNear * shadowCameraFar / ( depthRange * lightDistance );
			#endif
			float texelSize = shadowRadius / shadowMapSize.x;
			vec3 absDir = abs( bd3D );
			vec3 tangent = absDir.x > absDir.z ? vec3( 0.0, 1.0, 0.0 ) : vec3( 1.0, 0.0, 0.0 );
			tangent = normalize( cross( bd3D, tangent ) );
			vec3 bitangent = cross( bd3D, tangent );
			float phi = interleavedGradientNoise( gl_FragCoord.xy ) * PI2;
			shadow = 0.0;
			for ( int i = 0; i < 5; i ++ ) {
				vec2 offset = vogelDiskSample( i, 5, phi );
				vec3 direction = bd3D + ( tangent * offset.x + bitangent * offset.y ) * texelSize;
				vec3 absDirection = abs( direction );
				float dp = depthA + depthB / max( max( absDirection.x, absDirection.y ), absDirection.z );
				shadow += texture( shadowMap, vec4( direction, dp ) );
			}
			shadow *= 0.2;
		}
		return mix( 1.0, shadow, shadowIntensity );
	}
	#elif defined( SHADOWMAP_TYPE_BASIC )
	float getPointShadow( samplerCube shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord, float shadowCameraNear, float shadowCameraFar ) {
		float shadow = 1.0;
		vec3 lightToPosition = shadowCoord.xyz;
		vec3 absVec = abs( lightToPosition );
		float viewSpaceZ = max( max( absVec.x, absVec.y ), absVec.z );
		if ( viewSpaceZ - shadowCameraFar <= 0.0 && viewSpaceZ - shadowCameraNear >= 0.0 ) {
			float dp = ( shadowCameraFar * ( viewSpaceZ - shadowCameraNear ) ) / ( viewSpaceZ * ( shadowCameraFar - shadowCameraNear ) );
			dp += shadowBias;
			vec3 bd3D = normalize( lightToPosition );
			float depth = textureLod( shadowMap, bd3D, 0.0 ).r;
			#ifdef USE_REVERSED_DEPTH_BUFFER
				depth = 1.0 - depth;
			#endif
			shadow = step( dp, depth );
		}
		return mix( 1.0, shadow, shadowIntensity );
	}
	#endif
	#endif
#endif`,Ba=`#if NUM_SPOT_LIGHT_COORDS > 0
	uniform mat4 spotLightMatrix[ NUM_SPOT_LIGHT_COORDS ];
	varying vec4 vSpotLightCoord[ NUM_SPOT_LIGHT_COORDS ];
#endif
#ifdef USE_SHADOWMAP
	#if NUM_SUN_LIGHT_SHADOWS > 0
		varying vec4 vSunShadowWorldPosition;
		varying vec3 vSunShadowWorldNormal;
	#endif
	#if NUM_DIR_LIGHT_SHADOWS > 0
		uniform mat4 directionalShadowMatrix[ NUM_DIR_LIGHT_SHADOWS ];
		varying vec4 vDirectionalShadowCoord[ NUM_DIR_LIGHT_SHADOWS ];
		struct DirectionalLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform DirectionalLightShadow directionalLightShadows[ NUM_DIR_LIGHT_SHADOWS ];
	#endif
	#if NUM_SPOT_LIGHT_SHADOWS > 0
		struct SpotLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform SpotLightShadow spotLightShadows[ NUM_SPOT_LIGHT_SHADOWS ];
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
		uniform mat4 pointShadowMatrix[ NUM_POINT_LIGHT_SHADOWS ];
		varying vec4 vPointShadowCoord[ NUM_POINT_LIGHT_SHADOWS ];
		struct PointLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
			float shadowCameraNear;
			float shadowCameraFar;
		};
		uniform PointLightShadow pointLightShadows[ NUM_POINT_LIGHT_SHADOWS ];
	#endif
#endif`,Oa=`#if ( defined( USE_SHADOWMAP ) && ( NUM_DIR_LIGHT_SHADOWS > 0 || NUM_SUN_LIGHT_SHADOWS > 0 || NUM_POINT_LIGHT_SHADOWS > 0 ) ) || ( NUM_SPOT_LIGHT_COORDS > 0 )
	#ifdef HAS_NORMAL
		vec3 shadowWorldNormal = transformNormalByInverseViewMatrix( transformedNormal, viewMatrix );
	#else
		vec3 shadowWorldNormal = vec3( 0.0 );
	#endif
	vec4 shadowWorldPosition;
#endif
#if defined( USE_SHADOWMAP )
	#if NUM_SUN_LIGHT_SHADOWS > 0
		vSunShadowWorldPosition = vec4( worldPosition.xyz, - mvPosition.z );
		vSunShadowWorldNormal = shadowWorldNormal;
	#endif
	#if NUM_DIR_LIGHT_SHADOWS > 0
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_DIR_LIGHT_SHADOWS; i ++ ) {
			shadowWorldPosition = worldPosition + vec4( shadowWorldNormal * directionalLightShadows[ i ].shadowNormalBias, 0 );
			vDirectionalShadowCoord[ i ] = directionalShadowMatrix[ i ] * shadowWorldPosition;
		}
		#pragma unroll_loop_end
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_POINT_LIGHT_SHADOWS; i ++ ) {
			shadowWorldPosition = worldPosition + vec4( shadowWorldNormal * pointLightShadows[ i ].shadowNormalBias, 0 );
			vPointShadowCoord[ i ] = pointShadowMatrix[ i ] * shadowWorldPosition;
		}
		#pragma unroll_loop_end
	#endif
#endif
#if NUM_SPOT_LIGHT_COORDS > 0
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SPOT_LIGHT_COORDS; i ++ ) {
		shadowWorldPosition = worldPosition;
		#if ( defined( USE_SHADOWMAP ) && UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS )
			shadowWorldPosition.xyz += shadowWorldNormal * spotLightShadows[ i ].shadowNormalBias;
		#endif
		vSpotLightCoord[ i ] = spotLightMatrix[ i ] * shadowWorldPosition;
	}
	#pragma unroll_loop_end
#endif`,Ha=`float getShadowMask() {
	float shadow = 1.0;
	#ifdef USE_SHADOWMAP
	#if NUM_SUN_LIGHT_SHADOWS > 0
	SunLightShadow sunLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SUN_LIGHT_SHADOWS; i ++ ) {
		sunLight = sunLightShadows[ i ];
		shadow *= receiveShadow ? getSunShadow( sunShadowMap[ i ], sunLight, UNROLLED_LOOP_INDEX ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#if NUM_DIR_LIGHT_SHADOWS > 0
	DirectionalLightShadow directionalLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_DIR_LIGHT_SHADOWS; i ++ ) {
		directionalLight = directionalLightShadows[ i ];
		shadow *= receiveShadow ? getShadow( directionalShadowMap[ i ], directionalLight.shadowMapSize, directionalLight.shadowIntensity, directionalLight.shadowBias, directionalLight.shadowRadius, vDirectionalShadowCoord[ i ] ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#if NUM_SPOT_LIGHT_SHADOWS > 0
	SpotLightShadow spotLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SPOT_LIGHT_SHADOWS; i ++ ) {
		spotLight = spotLightShadows[ i ];
		shadow *= receiveShadow ? getShadow( spotShadowMap[ i ], spotLight.shadowMapSize, spotLight.shadowIntensity, spotLight.shadowBias, spotLight.shadowRadius, vSpotLightCoord[ i ] ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0 && ( defined( SHADOWMAP_TYPE_PCF ) || defined( SHADOWMAP_TYPE_BASIC ) )
	PointLightShadow pointLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_POINT_LIGHT_SHADOWS; i ++ ) {
		pointLight = pointLightShadows[ i ];
		shadow *= receiveShadow ? getPointShadow( pointShadowMap[ i ], pointLight.shadowMapSize, pointLight.shadowIntensity, pointLight.shadowBias, pointLight.shadowRadius, vPointShadowCoord[ i ], pointLight.shadowCameraNear, pointLight.shadowCameraFar ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#endif
	return shadow;
}`,Ga=`#ifdef USE_SKINNING
	mat4 boneMatX = getBoneMatrix( skinIndex.x );
	mat4 boneMatY = getBoneMatrix( skinIndex.y );
	mat4 boneMatZ = getBoneMatrix( skinIndex.z );
	mat4 boneMatW = getBoneMatrix( skinIndex.w );
#endif`,Va=`#ifdef USE_SKINNING
	uniform mat4 bindMatrix;
	uniform mat4 bindMatrixInverse;
	uniform highp sampler2D boneTexture;
	mat4 getBoneMatrix( const in float i ) {
		int size = textureSize( boneTexture, 0 ).x;
		int j = int( i ) * 4;
		int x = j % size;
		int y = j / size;
		vec4 v1 = texelFetch( boneTexture, ivec2( x, y ), 0 );
		vec4 v2 = texelFetch( boneTexture, ivec2( x + 1, y ), 0 );
		vec4 v3 = texelFetch( boneTexture, ivec2( x + 2, y ), 0 );
		vec4 v4 = texelFetch( boneTexture, ivec2( x + 3, y ), 0 );
		return mat4( v1, v2, v3, v4 );
	}
#endif`,Wa=`#ifdef USE_SKINNING
	vec4 skinVertex = bindMatrix * vec4( transformed, 1.0 );
	vec4 skinned = vec4( 0.0 );
	skinned += boneMatX * skinVertex * skinWeight.x;
	skinned += boneMatY * skinVertex * skinWeight.y;
	skinned += boneMatZ * skinVertex * skinWeight.z;
	skinned += boneMatW * skinVertex * skinWeight.w;
	transformed = ( bindMatrixInverse * skinned ).xyz;
#endif`,qa=`#ifdef USE_SKINNING
	mat4 skinMatrix = mat4( 0.0 );
	skinMatrix += skinWeight.x * boneMatX;
	skinMatrix += skinWeight.y * boneMatY;
	skinMatrix += skinWeight.z * boneMatZ;
	skinMatrix += skinWeight.w * boneMatW;
	skinMatrix = bindMatrixInverse * skinMatrix * bindMatrix;
	objectNormal = vec4( skinMatrix * vec4( objectNormal, 0.0 ) ).xyz;
	#ifdef USE_TANGENT
		objectTangent = vec4( skinMatrix * vec4( objectTangent, 0.0 ) ).xyz;
	#endif
#endif`,Xa=`float specularStrength;
#ifdef USE_SPECULARMAP
	vec4 texelSpecular = texture2D( specularMap, vSpecularMapUv );
	specularStrength = texelSpecular.r;
#else
	specularStrength = 1.0;
#endif`,Ya=`#ifdef USE_SPECULARMAP
	uniform sampler2D specularMap;
#endif`,Za=`#if defined( TONE_MAPPING )
	gl_FragColor.rgb = toneMapping( gl_FragColor.rgb );
#endif`,ja=`#ifndef saturate
#define saturate( a ) clamp( a, 0.0, 1.0 )
#endif
uniform float toneMappingExposure;
vec3 LinearToneMapping( vec3 color ) {
	return saturate( toneMappingExposure * color );
}
vec3 ReinhardToneMapping( vec3 color ) {
	color *= toneMappingExposure;
	return saturate( color / ( vec3( 1.0 ) + color ) );
}
vec3 CineonToneMapping( vec3 color ) {
	color *= toneMappingExposure;
	color = max( vec3( 0.0 ), color - 0.004 );
	return pow( ( color * ( 6.2 * color + 0.5 ) ) / ( color * ( 6.2 * color + 1.7 ) + 0.06 ), vec3( 2.2 ) );
}
vec3 RRTAndODTFit( vec3 v ) {
	vec3 a = v * ( v + 0.0245786 ) - 0.000090537;
	vec3 b = v * ( 0.983729 * v + 0.4329510 ) + 0.238081;
	return a / b;
}
vec3 ACESFilmicToneMapping( vec3 color ) {
	const mat3 ACESInputMat = mat3(
		vec3( 0.59719, 0.07600, 0.02840 ),		vec3( 0.35458, 0.90834, 0.13383 ),
		vec3( 0.04823, 0.01566, 0.83777 )
	);
	const mat3 ACESOutputMat = mat3(
		vec3(  1.60475, -0.10208, -0.00327 ),		vec3( -0.53108,  1.10813, -0.07276 ),
		vec3( -0.07367, -0.00605,  1.07602 )
	);
	color *= toneMappingExposure / 0.6;
	color = ACESInputMat * color;
	color = RRTAndODTFit( color );
	color = ACESOutputMat * color;
	return saturate( color );
}
const mat3 LINEAR_REC2020_TO_LINEAR_SRGB = mat3(
	vec3( 1.6605, - 0.1246, - 0.0182 ),
	vec3( - 0.5876, 1.1329, - 0.1006 ),
	vec3( - 0.0728, - 0.0083, 1.1187 )
);
const mat3 LINEAR_SRGB_TO_LINEAR_REC2020 = mat3(
	vec3( 0.6274, 0.0691, 0.0164 ),
	vec3( 0.3293, 0.9195, 0.0880 ),
	vec3( 0.0433, 0.0113, 0.8956 )
);
vec3 agxDefaultContrastApprox( vec3 x ) {
	vec3 x2 = x * x;
	vec3 x4 = x2 * x2;
	return + 15.5 * x4 * x2
		- 40.14 * x4 * x
		+ 31.96 * x4
		- 6.868 * x2 * x
		+ 0.4298 * x2
		+ 0.1191 * x
		- 0.00232;
}
vec3 AgXToneMapping( vec3 color ) {
	const mat3 AgXInsetMatrix = mat3(
		vec3( 0.856627153315983, 0.137318972929847, 0.11189821299995 ),
		vec3( 0.0951212405381588, 0.761241990602591, 0.0767994186031903 ),
		vec3( 0.0482516061458583, 0.101439036467562, 0.811302368396859 )
	);
	const mat3 AgXOutsetMatrix = mat3(
		vec3( 1.1271005818144368, - 0.1413297634984383, - 0.14132976349843826 ),
		vec3( - 0.11060664309660323, 1.157823702216272, - 0.11060664309660294 ),
		vec3( - 0.016493938717834573, - 0.016493938717834257, 1.2519364065950405 )
	);
	const float AgxMinEv = - 12.47393;	const float AgxMaxEv = 4.026069;
	color *= toneMappingExposure;
	color = LINEAR_SRGB_TO_LINEAR_REC2020 * color;
	color = AgXInsetMatrix * color;
	color = max( color, 1e-10 );	color = log2( color );
	color = ( color - AgxMinEv ) / ( AgxMaxEv - AgxMinEv );
	color = clamp( color, 0.0, 1.0 );
	color = agxDefaultContrastApprox( color );
	color = AgXOutsetMatrix * color;
	color = pow( max( vec3( 0.0 ), color ), vec3( 2.2 ) );
	color = LINEAR_REC2020_TO_LINEAR_SRGB * color;
	color = clamp( color, 0.0, 1.0 );
	return color;
}
vec3 NeutralToneMapping( vec3 color ) {
	const float StartCompression = 0.8 - 0.04;
	const float Desaturation = 0.15;
	color *= toneMappingExposure;
	float x = min( color.r, min( color.g, color.b ) );
	float offset = x < 0.08 ? x - 6.25 * x * x : 0.04;
	color -= offset;
	float peak = max( color.r, max( color.g, color.b ) );
	if ( peak < StartCompression ) return color;
	float d = 1. - StartCompression;
	float newPeak = 1. - d * d / ( peak + d - StartCompression );
	color *= newPeak / peak;
	float g = 1. - 1. / ( Desaturation * ( peak - newPeak ) + 1. );
	return mix( color, vec3( newPeak ), g );
}
vec3 CustomToneMapping( vec3 color ) { return color; }`,Ka=`#ifdef USE_TRANSMISSION
	material.transmission = transmission;
	material.transmissionAlpha = 1.0;
	material.thickness = thickness;
	material.attenuationDistance = attenuationDistance;
	material.attenuationColor = attenuationColor;
	#ifdef USE_TRANSMISSIONMAP
		material.transmission *= texture2D( transmissionMap, vTransmissionMapUv ).r;
	#endif
	#ifdef USE_THICKNESSMAP
		material.thickness *= texture2D( thicknessMap, vThicknessMapUv ).g;
	#endif
	vec3 pos = vWorldPosition;
	vec3 v = normalize( cameraPosition - pos );
	vec3 n = transformNormalByInverseViewMatrix( normal, viewMatrix );
	vec4 transmitted = getIBLVolumeRefraction(
		n, v, material.roughness, material.diffuseContribution, material.specularColorBlended, material.specularF90,
		pos, modelMatrix, viewMatrix, projectionMatrix, material.dispersion, material.ior, material.thickness,
		material.attenuationColor, material.attenuationDistance );
	material.transmissionAlpha = mix( material.transmissionAlpha, transmitted.a, material.transmission );
	totalDiffuse = mix( totalDiffuse, transmitted.rgb, material.transmission );
#endif`,Ja=`#ifdef USE_TRANSMISSION
	uniform float transmission;
	uniform float thickness;
	uniform float attenuationDistance;
	uniform vec3 attenuationColor;
	#ifdef USE_TRANSMISSIONMAP
		uniform sampler2D transmissionMap;
	#endif
	#ifdef USE_THICKNESSMAP
		uniform sampler2D thicknessMap;
	#endif
	uniform vec2 transmissionSamplerSize;
	uniform sampler2D transmissionSamplerMap;
	uniform mat4 modelMatrix;
	uniform mat4 projectionMatrix;
	varying vec3 vWorldPosition;
	float w0( float a ) {
		return ( 1.0 / 6.0 ) * ( a * ( a * ( - a + 3.0 ) - 3.0 ) + 1.0 );
	}
	float w1( float a ) {
		return ( 1.0 / 6.0 ) * ( a *  a * ( 3.0 * a - 6.0 ) + 4.0 );
	}
	float w2( float a ){
		return ( 1.0 / 6.0 ) * ( a * ( a * ( - 3.0 * a + 3.0 ) + 3.0 ) + 1.0 );
	}
	float w3( float a ) {
		return ( 1.0 / 6.0 ) * ( a * a * a );
	}
	float g0( float a ) {
		return w0( a ) + w1( a );
	}
	float g1( float a ) {
		return w2( a ) + w3( a );
	}
	float h0( float a ) {
		return - 1.0 + w1( a ) / ( w0( a ) + w1( a ) );
	}
	float h1( float a ) {
		return 1.0 + w3( a ) / ( w2( a ) + w3( a ) );
	}
	vec4 bicubic( sampler2D tex, vec2 uv, vec4 texelSize, float lod ) {
		uv = uv * texelSize.zw + 0.5;
		vec2 iuv = floor( uv );
		vec2 fuv = fract( uv );
		float g0x = g0( fuv.x );
		float g1x = g1( fuv.x );
		float h0x = h0( fuv.x );
		float h1x = h1( fuv.x );
		float h0y = h0( fuv.y );
		float h1y = h1( fuv.y );
		vec2 p0 = ( vec2( iuv.x + h0x, iuv.y + h0y ) - 0.5 ) * texelSize.xy;
		vec2 p1 = ( vec2( iuv.x + h1x, iuv.y + h0y ) - 0.5 ) * texelSize.xy;
		vec2 p2 = ( vec2( iuv.x + h0x, iuv.y + h1y ) - 0.5 ) * texelSize.xy;
		vec2 p3 = ( vec2( iuv.x + h1x, iuv.y + h1y ) - 0.5 ) * texelSize.xy;
		return g0( fuv.y ) * ( g0x * textureLod( tex, p0, lod ) + g1x * textureLod( tex, p1, lod ) ) +
			g1( fuv.y ) * ( g0x * textureLod( tex, p2, lod ) + g1x * textureLod( tex, p3, lod ) );
	}
	vec4 textureBicubic( sampler2D sampler, vec2 uv, float lod ) {
		vec2 fLodSize = vec2( textureSize( sampler, int( lod ) ) );
		vec2 cLodSize = vec2( textureSize( sampler, int( lod + 1.0 ) ) );
		vec2 fLodSizeInv = 1.0 / fLodSize;
		vec2 cLodSizeInv = 1.0 / cLodSize;
		vec4 fSample = bicubic( sampler, uv, vec4( fLodSizeInv, fLodSize ), floor( lod ) );
		vec4 cSample = bicubic( sampler, uv, vec4( cLodSizeInv, cLodSize ), ceil( lod ) );
		return mix( fSample, cSample, fract( lod ) );
	}
	vec3 getVolumeTransmissionRay( const in vec3 n, const in vec3 v, const in float thickness, const in float ior, const in mat4 modelMatrix ) {
		vec3 refractionVector = refract( - v, normalize( n ), 1.0 / ior );
		vec3 modelScale;
		modelScale.x = length( vec3( modelMatrix[ 0 ].xyz ) );
		modelScale.y = length( vec3( modelMatrix[ 1 ].xyz ) );
		modelScale.z = length( vec3( modelMatrix[ 2 ].xyz ) );
		return normalize( refractionVector ) * thickness * modelScale;
	}
	float applyIorToRoughness( const in float roughness, const in float ior ) {
		return roughness * clamp( ior * 2.0 - 2.0, 0.0, 1.0 );
	}
	vec4 getTransmissionSample( const in vec2 fragCoord, const in float roughness, const in float ior ) {
		float lod = log2( transmissionSamplerSize.x ) * applyIorToRoughness( roughness, ior );
		return textureBicubic( transmissionSamplerMap, fragCoord.xy, lod );
	}
	vec3 volumeAttenuation( const in float transmissionDistance, const in vec3 attenuationColor, const in float attenuationDistance ) {
		if ( isinf( attenuationDistance ) ) {
			return vec3( 1.0 );
		} else {
			vec3 attenuationCoefficient = -log( attenuationColor ) / attenuationDistance;
			vec3 transmittance = exp( - attenuationCoefficient * transmissionDistance );			return transmittance;
		}
	}
	vec4 getIBLVolumeRefraction( const in vec3 n, const in vec3 v, const in float roughness, const in vec3 diffuseColor,
		const in vec3 specularColor, const in float specularF90, const in vec3 position, const in mat4 modelMatrix,
		const in mat4 viewMatrix, const in mat4 projMatrix, const in float dispersion, const in float ior, const in float thickness,
		const in vec3 attenuationColor, const in float attenuationDistance ) {
		vec4 transmittedLight;
		vec3 transmittance;
		#ifdef USE_DISPERSION
			float halfSpread = ( ior - 1.0 ) * 0.025 * dispersion;
			vec3 iors = vec3( ior - halfSpread, ior, ior + halfSpread );
			for ( int i = 0; i < 3; i ++ ) {
				vec3 transmissionRay = getVolumeTransmissionRay( n, v, thickness, iors[ i ], modelMatrix );
				vec3 refractedRayExit = position + transmissionRay;
				vec4 ndcPos = projMatrix * viewMatrix * vec4( refractedRayExit, 1.0 );
				vec2 refractionCoords = ndcPos.xy / ndcPos.w;
				refractionCoords += 1.0;
				refractionCoords /= 2.0;
				vec4 transmissionSample = getTransmissionSample( refractionCoords, roughness, iors[ i ] );
				transmittedLight[ i ] = transmissionSample[ i ];
				transmittedLight.a += transmissionSample.a;
				transmittance[ i ] = diffuseColor[ i ] * volumeAttenuation( length( transmissionRay ), attenuationColor, attenuationDistance )[ i ];
			}
			transmittedLight.a /= 3.0;
		#else
			vec3 transmissionRay = getVolumeTransmissionRay( n, v, thickness, ior, modelMatrix );
			vec3 refractedRayExit = position + transmissionRay;
			vec4 ndcPos = projMatrix * viewMatrix * vec4( refractedRayExit, 1.0 );
			vec2 refractionCoords = ndcPos.xy / ndcPos.w;
			refractionCoords += 1.0;
			refractionCoords /= 2.0;
			transmittedLight = getTransmissionSample( refractionCoords, roughness, ior );
			transmittance = diffuseColor * volumeAttenuation( length( transmissionRay ), attenuationColor, attenuationDistance );
		#endif
		vec3 attenuatedColor = transmittance * transmittedLight.rgb;
		vec3 F = EnvironmentBRDF( n, v, specularColor, specularF90, roughness );
		float transmittanceFactor = ( transmittance.r + transmittance.g + transmittance.b ) / 3.0;
		return vec4( ( 1.0 - F ) * attenuatedColor, 1.0 - ( 1.0 - transmittedLight.a ) * transmittanceFactor );
	}
#endif`,$a=`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
	varying vec2 vUv;
#endif
#ifdef USE_MAP
	varying vec2 vMapUv;
#endif
#ifdef USE_ALPHAMAP
	varying vec2 vAlphaMapUv;
#endif
#ifdef USE_LIGHTMAP
	varying vec2 vLightMapUv;
#endif
#ifdef USE_AOMAP
	varying vec2 vAoMapUv;
#endif
#ifdef USE_BUMPMAP
	varying vec2 vBumpMapUv;
#endif
#ifdef USE_NORMALMAP
	varying vec2 vNormalMapUv;
#endif
#ifdef USE_EMISSIVEMAP
	varying vec2 vEmissiveMapUv;
#endif
#ifdef USE_METALNESSMAP
	varying vec2 vMetalnessMapUv;
#endif
#ifdef USE_ROUGHNESSMAP
	varying vec2 vRoughnessMapUv;
#endif
#ifdef USE_DIFFUSE_ROUGHNESSMAP
	varying vec2 vDiffuseRoughnessMapUv;
#endif
#ifdef USE_ANISOTROPYMAP
	varying vec2 vAnisotropyMapUv;
#endif
#ifdef USE_CLEARCOATMAP
	varying vec2 vClearcoatMapUv;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	varying vec2 vClearcoatNormalMapUv;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	varying vec2 vClearcoatRoughnessMapUv;
#endif
#ifdef USE_IRIDESCENCEMAP
	varying vec2 vIridescenceMapUv;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	varying vec2 vIridescenceThicknessMapUv;
#endif
#ifdef USE_SHEEN_COLORMAP
	varying vec2 vSheenColorMapUv;
#endif
#ifdef USE_SHEEN_ROUGHNESSMAP
	varying vec2 vSheenRoughnessMapUv;
#endif
#ifdef USE_SPECULARMAP
	varying vec2 vSpecularMapUv;
#endif
#ifdef USE_SPECULAR_COLORMAP
	varying vec2 vSpecularColorMapUv;
#endif
#ifdef USE_SPECULAR_INTENSITYMAP
	varying vec2 vSpecularIntensityMapUv;
#endif
#ifdef USE_TRANSMISSIONMAP
	uniform mat3 transmissionMapTransform;
	varying vec2 vTransmissionMapUv;
#endif
#ifdef USE_THICKNESSMAP
	uniform mat3 thicknessMapTransform;
	varying vec2 vThicknessMapUv;
#endif`,Qa=`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
	varying vec2 vUv;
#endif
#ifdef USE_MAP
	uniform mat3 mapTransform;
	varying vec2 vMapUv;
#endif
#ifdef USE_ALPHAMAP
	uniform mat3 alphaMapTransform;
	varying vec2 vAlphaMapUv;
#endif
#ifdef USE_LIGHTMAP
	uniform mat3 lightMapTransform;
	varying vec2 vLightMapUv;
#endif
#ifdef USE_AOMAP
	uniform mat3 aoMapTransform;
	varying vec2 vAoMapUv;
#endif
#ifdef USE_BUMPMAP
	uniform mat3 bumpMapTransform;
	varying vec2 vBumpMapUv;
#endif
#ifdef USE_NORMALMAP
	uniform mat3 normalMapTransform;
	varying vec2 vNormalMapUv;
#endif
#ifdef USE_DISPLACEMENTMAP
	uniform mat3 displacementMapTransform;
	varying vec2 vDisplacementMapUv;
#endif
#ifdef USE_EMISSIVEMAP
	uniform mat3 emissiveMapTransform;
	varying vec2 vEmissiveMapUv;
#endif
#ifdef USE_METALNESSMAP
	uniform mat3 metalnessMapTransform;
	varying vec2 vMetalnessMapUv;
#endif
#ifdef USE_ROUGHNESSMAP
	uniform mat3 roughnessMapTransform;
	varying vec2 vRoughnessMapUv;
#endif
#ifdef USE_DIFFUSE_ROUGHNESSMAP
	uniform mat3 diffuseRoughnessMapTransform;
	varying vec2 vDiffuseRoughnessMapUv;
#endif
#ifdef USE_ANISOTROPYMAP
	uniform mat3 anisotropyMapTransform;
	varying vec2 vAnisotropyMapUv;
#endif
#ifdef USE_CLEARCOATMAP
	uniform mat3 clearcoatMapTransform;
	varying vec2 vClearcoatMapUv;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	uniform mat3 clearcoatNormalMapTransform;
	varying vec2 vClearcoatNormalMapUv;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	uniform mat3 clearcoatRoughnessMapTransform;
	varying vec2 vClearcoatRoughnessMapUv;
#endif
#ifdef USE_SHEEN_COLORMAP
	uniform mat3 sheenColorMapTransform;
	varying vec2 vSheenColorMapUv;
#endif
#ifdef USE_SHEEN_ROUGHNESSMAP
	uniform mat3 sheenRoughnessMapTransform;
	varying vec2 vSheenRoughnessMapUv;
#endif
#ifdef USE_IRIDESCENCEMAP
	uniform mat3 iridescenceMapTransform;
	varying vec2 vIridescenceMapUv;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	uniform mat3 iridescenceThicknessMapTransform;
	varying vec2 vIridescenceThicknessMapUv;
#endif
#ifdef USE_SPECULARMAP
	uniform mat3 specularMapTransform;
	varying vec2 vSpecularMapUv;
#endif
#ifdef USE_SPECULAR_COLORMAP
	uniform mat3 specularColorMapTransform;
	varying vec2 vSpecularColorMapUv;
#endif
#ifdef USE_SPECULAR_INTENSITYMAP
	uniform mat3 specularIntensityMapTransform;
	varying vec2 vSpecularIntensityMapUv;
#endif
#ifdef USE_TRANSMISSIONMAP
	uniform mat3 transmissionMapTransform;
	varying vec2 vTransmissionMapUv;
#endif
#ifdef USE_THICKNESSMAP
	uniform mat3 thicknessMapTransform;
	varying vec2 vThicknessMapUv;
#endif`,to=`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
	vUv = vec3( uv, 1 ).xy;
#endif
#ifdef USE_MAP
	vMapUv = ( mapTransform * vec3( MAP_UV, 1 ) ).xy;
#endif
#ifdef USE_ALPHAMAP
	vAlphaMapUv = ( alphaMapTransform * vec3( ALPHAMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_LIGHTMAP
	vLightMapUv = ( lightMapTransform * vec3( LIGHTMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_AOMAP
	vAoMapUv = ( aoMapTransform * vec3( AOMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_BUMPMAP
	vBumpMapUv = ( bumpMapTransform * vec3( BUMPMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_NORMALMAP
	vNormalMapUv = ( normalMapTransform * vec3( NORMALMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_DISPLACEMENTMAP
	vDisplacementMapUv = ( displacementMapTransform * vec3( DISPLACEMENTMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_EMISSIVEMAP
	vEmissiveMapUv = ( emissiveMapTransform * vec3( EMISSIVEMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_METALNESSMAP
	vMetalnessMapUv = ( metalnessMapTransform * vec3( METALNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_ROUGHNESSMAP
	vRoughnessMapUv = ( roughnessMapTransform * vec3( ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_DIFFUSE_ROUGHNESSMAP
	vDiffuseRoughnessMapUv = ( diffuseRoughnessMapTransform * vec3( DIFFUSE_ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_ANISOTROPYMAP
	vAnisotropyMapUv = ( anisotropyMapTransform * vec3( ANISOTROPYMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_CLEARCOATMAP
	vClearcoatMapUv = ( clearcoatMapTransform * vec3( CLEARCOATMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	vClearcoatNormalMapUv = ( clearcoatNormalMapTransform * vec3( CLEARCOAT_NORMALMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	vClearcoatRoughnessMapUv = ( clearcoatRoughnessMapTransform * vec3( CLEARCOAT_ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_IRIDESCENCEMAP
	vIridescenceMapUv = ( iridescenceMapTransform * vec3( IRIDESCENCEMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	vIridescenceThicknessMapUv = ( iridescenceThicknessMapTransform * vec3( IRIDESCENCE_THICKNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SHEEN_COLORMAP
	vSheenColorMapUv = ( sheenColorMapTransform * vec3( SHEEN_COLORMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SHEEN_ROUGHNESSMAP
	vSheenRoughnessMapUv = ( sheenRoughnessMapTransform * vec3( SHEEN_ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SPECULARMAP
	vSpecularMapUv = ( specularMapTransform * vec3( SPECULARMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SPECULAR_COLORMAP
	vSpecularColorMapUv = ( specularColorMapTransform * vec3( SPECULAR_COLORMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SPECULAR_INTENSITYMAP
	vSpecularIntensityMapUv = ( specularIntensityMapTransform * vec3( SPECULAR_INTENSITYMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_TRANSMISSIONMAP
	vTransmissionMapUv = ( transmissionMapTransform * vec3( TRANSMISSIONMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_THICKNESSMAP
	vThicknessMapUv = ( thicknessMapTransform * vec3( THICKNESSMAP_UV, 1 ) ).xy;
#endif`,eo=`#if defined( USE_ENVMAP ) || defined( DISTANCE ) || defined ( USE_SHADOWMAP ) || defined ( USE_TRANSMISSION ) || NUM_SPOT_LIGHT_COORDS > 0
	vec4 worldPosition = vec4( transformed, 1.0 );
	#ifdef USE_BATCHING
		worldPosition = batchingMatrix * worldPosition;
	#endif
	#ifdef USE_INSTANCING
		worldPosition = instanceMatrix * worldPosition;
	#endif
	worldPosition = modelMatrix * worldPosition;
#endif`,io=`varying vec2 vUv;
uniform mat3 uvTransform;
void main() {
	vUv = ( uvTransform * vec3( uv, 1 ) ).xy;
	gl_Position = vec4( position.xy, 1.0, 1.0 );
}`,no=`uniform sampler2D t2D;
uniform float backgroundIntensity;
varying vec2 vUv;
void main() {
	vec4 texColor = texture2D( t2D, vUv );
	#ifdef DECODE_VIDEO_TEXTURE
		texColor = vec4( mix( pow( texColor.rgb * 0.9478672986 + vec3( 0.0521327014 ), vec3( 2.4 ) ), texColor.rgb * 0.0773993808, vec3( lessThanEqual( texColor.rgb, vec3( 0.04045 ) ) ) ), texColor.w );
	#endif
	texColor.rgb *= backgroundIntensity;
	gl_FragColor = texColor;
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,so=`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
	gl_Position.z = gl_Position.w;
}`,ro=`uniform float backgroundBlurriness;
uniform float backgroundIntensity;
uniform mat3 backgroundRotation;
varying vec3 vWorldDirection;
#include <envmap_common_pars_fragment>
#ifndef ENVMAP_TYPE_PMREM
vec3 cubeDirection( int axis, float side, vec2 uv ) {
	vec3 d = vec3( 2.0 * uv - 1.0, side );
	return axis == 0 ? d.zxy : axis == 1 ? d.yzx : d;
}
vec4 sampleBlurred( vec3 direction ) {
	vec3 a = abs( direction );
	int axis = a.x > a.z && a.x > a.y ? 0 : a.z > a.y ? 2 : 1;
	vec3 d = direction / max( max( a.x, a.y ), a.z );
	float side = d[ axis ];
	vec2 uv = 0.5 * ( axis == 0 ? d.yz : axis == 1 ? d.zx : d.xy ) + 0.5;
	float size = float( textureSize( envMap, 0 ).x );
	vec2 p = uv * size - 0.5;
	vec2 i = floor( p );
	vec2 f = p - i;
	vec2 s1 = ( 1.0 + f * ( 3.0 + f * ( 3.0 - 2.0 * f ) ) ) / 6.0;
	vec2 s0 = 1.0 - s1;
	vec2 q = 1.0 - f;
	vec2 t0 = ( i + 0.5 - q * q * q / ( 6.0 * s0 ) ) / size;
	vec2 t1 = ( i + 1.5 + f * f * f / ( 6.0 * s1 ) ) / size;
	return mix(
		mix( textureCube( envMap, cubeDirection( axis, side, t0 ) ), textureCube( envMap, cubeDirection( axis, side, vec2( t1.x, t0.y ) ) ), s1.x ),
		mix( textureCube( envMap, cubeDirection( axis, side, vec2( t0.x, t1.y ) ) ), textureCube( envMap, cubeDirection( axis, side, t1 ) ), s1.x ),
		s1.y
	);
}
#endif
void main() {
	#ifdef ENVMAP_TYPE_PMREM
		vec4 texColor = textureLod( envMap, backgroundRotation * vWorldDirection, roughnessToMip( backgroundBlurriness ) );
	#else
		vec3 direction = backgroundRotation * vWorldDirection;
		vec4 texColor;
		if ( backgroundBlurriness > 0.0 ) {
			texColor = sampleBlurred( direction );
		} else {
			texColor = textureCube( envMap, direction );
		}
	#endif
	texColor.rgb *= backgroundIntensity;
	gl_FragColor = texColor;
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,ao=`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
	gl_Position.z = gl_Position.w;
}`,oo=`uniform samplerCube tCube;
uniform float tFlip;
uniform float opacity;
varying vec3 vWorldDirection;
void main() {
	vec4 texColor = textureCube( tCube, vec3( tFlip * vWorldDirection.x, vWorldDirection.yz ) );
	gl_FragColor = texColor;
	gl_FragColor.a *= opacity;
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,lo=`#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
varying vec2 vHighPrecisionZW;
void main() {
	#include <uv_vertex>
	#include <batching_vertex>
	#include <skinbase_vertex>
	#include <morphinstance_vertex>
	#ifdef USE_DISPLACEMENTMAP
		#include <beginnormal_vertex>
		#include <morphnormal_vertex>
		#include <skinnormal_vertex>
	#endif
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vHighPrecisionZW = gl_Position.zw;
}`,co=`#if DEPTH_PACKING == 3200
	uniform float opacity;
#endif
#include <common>
#include <packing>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
varying vec2 vHighPrecisionZW;
void main() {
	vec4 diffuseColor = vec4( 1.0 );
	#include <clipping_planes_fragment>
	#if DEPTH_PACKING == 3200
		diffuseColor.a = opacity;
	#endif
	#include <map_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <logdepthbuf_fragment>
	#ifdef USE_REVERSED_DEPTH_BUFFER
		float fragCoordZ = vHighPrecisionZW[ 0 ] / vHighPrecisionZW[ 1 ];
	#else
		float fragCoordZ = 0.5 * vHighPrecisionZW[ 0 ] / vHighPrecisionZW[ 1 ] + 0.5;
	#endif
	#if DEPTH_PACKING == 3200
		gl_FragColor = vec4( vec3( 1.0 - fragCoordZ ), opacity );
	#elif DEPTH_PACKING == 3201
		gl_FragColor = packDepthToRGBA( fragCoordZ );
	#elif DEPTH_PACKING == 3202
		gl_FragColor = vec4( packDepthToRGB( fragCoordZ ), 1.0 );
	#elif DEPTH_PACKING == 3203
		gl_FragColor = vec4( packDepthToRG( fragCoordZ ), 0.0, 1.0 );
	#endif
}`,ho=`#define DISTANCE
varying vec3 vWorldPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <batching_vertex>
	#include <skinbase_vertex>
	#include <morphinstance_vertex>
	#ifdef USE_DISPLACEMENTMAP
		#include <beginnormal_vertex>
		#include <morphnormal_vertex>
		#include <skinnormal_vertex>
	#endif
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <worldpos_vertex>
	#include <clipping_planes_vertex>
	vWorldPosition = worldPosition.xyz;
}`,fo=`#define DISTANCE
uniform vec3 referencePosition;
uniform float nearDistance;
uniform float farDistance;
varying vec3 vWorldPosition;
#include <common>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( 1.0 );
	#include <clipping_planes_fragment>
	#include <map_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	float dist = length( vWorldPosition - referencePosition );
	dist = ( dist - nearDistance ) / ( farDistance - nearDistance );
	dist = saturate( dist );
	gl_FragColor = vec4( dist, 0.0, 0.0, 1.0 );
}`,uo=`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
}`,po=`uniform sampler2D tEquirect;
varying vec3 vWorldDirection;
#include <common>
void main() {
	vec3 direction = normalize( vWorldDirection );
	vec2 sampleUV = equirectUv( direction );
	gl_FragColor = texture2D( tEquirect, sampleUV );
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,mo=`uniform float scale;
attribute float lineDistance;
varying float vLineDistance;
#include <common>
#include <uv_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	vLineDistance = scale * lineDistance;
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <fog_vertex>
}`,go=`uniform vec3 diffuse;
uniform float opacity;
uniform float dashSize;
uniform float totalSize;
varying float vLineDistance;
#include <common>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	if ( mod( vLineDistance, totalSize ) > dashSize ) {
		discard;
	}
	vec3 outgoingLight = vec3( 0.0 );
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	outgoingLight = diffuseColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
}`,xo=`#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <envmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#if defined ( USE_ENVMAP ) || defined ( USE_SKINNING )
		#include <beginnormal_vertex>
		#include <morphnormal_vertex>
		#include <skinbase_vertex>
		#include <skinnormal_vertex>
		#include <defaultnormal_vertex>
	#endif
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <worldpos_vertex>
	#include <envmap_vertex>
	#include <fog_vertex>
}`,vo=`uniform vec3 diffuse;
uniform float opacity;
#ifndef FLAT_SHADED
	varying vec3 vNormal;
#endif
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_pars_fragment>
#include <fog_pars_fragment>
#include <specularmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <specularmap_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	#ifdef USE_LIGHTMAP
		vec4 lightMapTexel = texture2D( lightMap, vLightMapUv );
		reflectedLight.indirectDiffuse += lightMapTexel.rgb * lightMapIntensity * RECIPROCAL_PI;
	#else
		reflectedLight.indirectDiffuse += vec3( 1.0 );
	#endif
	#include <aomap_fragment>
	reflectedLight.indirectDiffuse *= diffuseColor.rgb;
	vec3 outgoingLight = reflectedLight.indirectDiffuse;
	#include <envmap_fragment>
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,yo=`#define LAMBERT
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <envmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <envmap_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,Mo=`#define LAMBERT
uniform vec3 diffuse;
uniform vec3 emissive;
uniform float opacity;
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_pars_fragment>
#include <envmap_physical_pars_fragment>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_lambert_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <specularmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <specularmap_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_lambert_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + totalEmissiveRadiance;
	#include <envmap_fragment>
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,wo=`#define MATCAP
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <color_pars_vertex>
#include <displacementmap_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <fog_vertex>
	vViewPosition = - mvPosition.xyz;
}`,bo=`#define MATCAP
uniform vec3 diffuse;
uniform float opacity;
uniform sampler2D matcap;
varying vec3 vViewPosition;
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <fog_pars_fragment>
#include <normal_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	vec3 viewDir = normalize( vViewPosition );
	vec3 x = normalize( vec3( viewDir.z, 0.0, - viewDir.x ) );
	vec3 y = cross( viewDir, x );
	vec2 uv = vec2( dot( x, normal ), dot( y, normal ) ) * 0.495 + 0.5;
	#ifdef USE_MATCAP
		vec4 matcapColor = texture2D( matcap, uv );
	#else
		vec4 matcapColor = vec4( vec3( mix( 0.2, 0.8, uv.y ) ), 1.0 );
	#endif
	vec3 outgoingLight = diffuseColor.rgb * matcapColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,_o=`#define NORMAL
#if defined( FLAT_SHADED ) || defined( USE_BUMPMAP ) || defined( USE_NORMALMAP_TANGENTSPACE )
	varying vec3 vViewPosition;
#endif
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphinstance_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
#if defined( FLAT_SHADED ) || defined( USE_BUMPMAP ) || defined( USE_NORMALMAP_TANGENTSPACE )
	vViewPosition = - mvPosition.xyz;
#endif
}`,So=`#define NORMAL
uniform float opacity;
#if defined( FLAT_SHADED ) || defined( USE_BUMPMAP ) || defined( USE_NORMALMAP_TANGENTSPACE )
	varying vec3 vViewPosition;
#endif
#include <uv_pars_fragment>
#include <normal_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( 0.0, 0.0, 0.0, opacity );
	#include <clipping_planes_fragment>
	#include <logdepthbuf_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	gl_FragColor = vec4( normalize( normal ) * 0.5 + 0.5, diffuseColor.a );
	#ifdef OPAQUE
		gl_FragColor.a = 1.0;
	#endif
}`,Eo=`#define PHONG
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <envmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphinstance_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <envmap_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,To=`#define PHONG
uniform vec3 diffuse;
uniform vec3 emissive;
uniform vec3 specular;
uniform float shininess;
uniform float opacity;
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_pars_fragment>
#include <envmap_physical_pars_fragment>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_phong_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <specularmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <specularmap_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_phong_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + reflectedLight.directSpecular + reflectedLight.indirectSpecular + totalEmissiveRadiance;
	#include <envmap_fragment>
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,Ao=`#define STANDARD
varying vec3 vViewPosition;
#ifdef USE_TRANSMISSION
	varying vec3 vWorldPosition;
#endif
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
#ifdef USE_TRANSMISSION
	vWorldPosition = worldPosition.xyz;
#endif
}`,Ro=`#define STANDARD
#ifdef PHYSICAL
	#define IOR
	#define USE_SPECULAR
#endif
uniform vec3 diffuse;
uniform vec3 emissive;
uniform float roughness;
uniform float metalness;
uniform float opacity;
#ifdef IOR
	uniform float ior;
#endif
#ifdef USE_SPECULAR
	uniform float specularIntensity;
	uniform vec3 specularColor;
	#ifdef USE_SPECULAR_COLORMAP
		uniform sampler2D specularColorMap;
	#endif
	#ifdef USE_SPECULAR_INTENSITYMAP
		uniform sampler2D specularIntensityMap;
	#endif
#endif
#ifdef USE_CLEARCOAT
	uniform float clearcoat;
	uniform float clearcoatRoughness;
#endif
#ifdef USE_DIFFUSE_ROUGHNESS
	uniform float diffuseRoughness;
	#ifdef USE_DIFFUSE_ROUGHNESSMAP
		uniform sampler2D diffuseRoughnessMap;
	#endif
#endif
#ifdef USE_DISPERSION
	uniform float dispersion;
#endif
#ifdef USE_RETROREFLECTION
	uniform float retroreflectivity;
#endif
#ifdef USE_IRIDESCENCE
	uniform float iridescence;
	uniform float iridescenceIOR;
	uniform float iridescenceThicknessMinimum;
	uniform float iridescenceThicknessMaximum;
#endif
#ifdef USE_SHEEN
	uniform vec3 sheenColor;
	uniform float sheenRoughness;
	#ifdef USE_SHEEN_COLORMAP
		uniform sampler2D sheenColorMap;
	#endif
	#ifdef USE_SHEEN_ROUGHNESSMAP
		uniform sampler2D sheenRoughnessMap;
	#endif
#endif
#ifdef USE_ANISOTROPY
	uniform vec2 anisotropyVector;
	#ifdef USE_ANISOTROPYMAP
		uniform sampler2D anisotropyMap;
	#endif
#endif
varying vec3 vViewPosition;
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <iridescence_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_physical_pars_fragment>
#include <fog_pars_fragment>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_physical_pars_fragment>
#include <transmission_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <clearcoat_pars_fragment>
#include <iridescence_pars_fragment>
#include <roughnessmap_pars_fragment>
#include <metalnessmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <roughnessmap_fragment>
	#include <metalnessmap_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <clearcoat_normal_fragment_begin>
	#include <clearcoat_normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_physical_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 totalDiffuse = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse;
	vec3 totalSpecular = reflectedLight.directSpecular + reflectedLight.indirectSpecular;
	#include <transmission_fragment>
	vec3 outgoingLight = totalDiffuse + totalSpecular + totalEmissiveRadiance;
	#ifdef USE_SHEEN
 
		outgoingLight = outgoingLight + sheenSpecularDirect + sheenSpecularIndirect;
 
 	#endif
	#ifdef USE_CLEARCOAT
		float dotNVcc = saturate( dot( geometryClearcoatNormal, geometryViewDir ) );
		vec3 Fcc = F_Schlick( material.clearcoatF0, material.clearcoatF90, dotNVcc );
		outgoingLight = outgoingLight * ( 1.0 - material.clearcoat * Fcc ) + ( clearcoatSpecularDirect + clearcoatSpecularIndirect ) * material.clearcoat;
	#endif
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,Co=`#define TOON
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,Po=`#define TOON
uniform vec3 diffuse;
uniform vec3 emissive;
uniform float opacity;
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <gradientmap_pars_fragment>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_toon_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_toon_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + totalEmissiveRadiance;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,Io=`uniform float size;
uniform float scale;
#include <common>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
#ifdef USE_POINTS_UV
	varying vec2 vUv;
	uniform mat3 uvTransform;
#endif
void main() {
	#ifdef USE_POINTS_UV
		vUv = ( uvTransform * vec3( uv, 1 ) ).xy;
	#endif
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <project_vertex>
	gl_PointSize = size;
	#ifdef USE_SIZEATTENUATION
		bool isPerspective = isPerspectiveMatrix( projectionMatrix );
		if ( isPerspective ) gl_PointSize *= ( scale / - mvPosition.z );
	#endif
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <worldpos_vertex>
	#include <fog_vertex>
}`,Lo=`uniform vec3 diffuse;
uniform float opacity;
#include <common>
#include <color_pars_fragment>
#include <map_particle_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	vec3 outgoingLight = vec3( 0.0 );
	#include <logdepthbuf_fragment>
	#include <map_particle_fragment>
	#include <color_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	outgoingLight = diffuseColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
}`,ko=`#include <common>
#include <batching_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <shadowmap_pars_vertex>
void main() {
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphinstance_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <worldpos_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,zo=`uniform vec3 color;
uniform float opacity;
#include <common>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <logdepthbuf_pars_fragment>
#include <shadowmap_pars_fragment>
#include <shadowmask_pars_fragment>
void main() {
	#include <logdepthbuf_fragment>
	gl_FragColor = vec4( color, opacity * ( 1.0 - getShadowMask() ) );
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
}`,Do=`uniform float rotation;
uniform vec2 center;
#include <common>
#include <uv_pars_vertex>
#include <fog_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	vec4 mvPosition = modelViewMatrix[ 3 ];
	vec2 scale = vec2( length( modelMatrix[ 0 ].xyz ), length( modelMatrix[ 1 ].xyz ) );
	#ifndef USE_SIZEATTENUATION
		bool isPerspective = isPerspectiveMatrix( projectionMatrix );
		if ( isPerspective ) scale *= - mvPosition.z;
	#endif
	vec2 alignedPosition = ( position.xy - ( center - vec2( 0.5 ) ) ) * scale;
	vec2 rotatedPosition;
	rotatedPosition.x = cos( rotation ) * alignedPosition.x - sin( rotation ) * alignedPosition.y;
	rotatedPosition.y = sin( rotation ) * alignedPosition.x + cos( rotation ) * alignedPosition.y;
	mvPosition.xy += rotatedPosition;
	gl_Position = projectionMatrix * mvPosition;
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <fog_vertex>
}`,No=`uniform vec3 diffuse;
uniform float opacity;
#include <common>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	vec3 outgoingLight = vec3( 0.0 );
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	outgoingLight = diffuseColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
}`,C={alphahash_fragment:nr,alphahash_pars_fragment:sr,alphamap_fragment:rr,alphamap_pars_fragment:ar,alphatest_fragment:or,alphatest_pars_fragment:lr,aomap_fragment:cr,aomap_pars_fragment:hr,batching_pars_vertex:fr,batching_vertex:ur,begin_vertex:dr,beginnormal_vertex:pr,bsdfs:mr,iridescence_fragment:gr,bumpmap_pars_fragment:xr,clipping_planes_fragment:vr,clipping_planes_pars_fragment:yr,clipping_planes_pars_vertex:Mr,clipping_planes_vertex:wr,color_fragment:br,color_pars_fragment:_r,color_pars_vertex:Sr,color_vertex:Er,common:Tr,defaultnormal_vertex:Ar,displacementmap_pars_vertex:Rr,displacementmap_vertex:Cr,emissivemap_fragment:Pr,emissivemap_pars_fragment:Ir,colorspace_fragment:Lr,colorspace_pars_fragment:kr,envmap_fragment:zr,envmap_common_pars_fragment:Dr,envmap_pars_fragment:Nr,envmap_pars_vertex:Ur,envmap_physical_pars_fragment:Zr,envmap_vertex:Fr,fog_vertex:Br,fog_pars_vertex:Or,fog_fragment:Hr,fog_pars_fragment:Gr,gradientmap_pars_fragment:Vr,lightmap_pars_fragment:Wr,lights_lambert_fragment:qr,lights_lambert_pars_fragment:Xr,lights_pars_begin:Yr,lights_toon_fragment:jr,lights_toon_pars_fragment:Kr,lights_phong_fragment:Jr,lights_phong_pars_fragment:$r,lights_physical_fragment:Qr,lights_physical_pars_fragment:ta,lights_fragment_begin:ea,lights_fragment_maps:ia,lights_fragment_end:na,lightprobes_pars_fragment:sa,logdepthbuf_fragment:ra,logdepthbuf_pars_fragment:aa,logdepthbuf_pars_vertex:oa,logdepthbuf_vertex:la,map_fragment:ca,map_pars_fragment:ha,map_particle_fragment:fa,map_particle_pars_fragment:ua,metalnessmap_fragment:da,metalnessmap_pars_fragment:pa,morphinstance_vertex:ma,morphcolor_vertex:ga,morphnormal_vertex:xa,morphtarget_pars_vertex:va,morphtarget_vertex:ya,normal_fragment_begin:Ma,normal_fragment_maps:wa,normal_pars_fragment:ba,normal_pars_vertex:_a,normal_vertex:Sa,normalmap_pars_fragment:Ea,clearcoat_normal_fragment_begin:Ta,clearcoat_normal_fragment_maps:Aa,clearcoat_pars_fragment:Ra,iridescence_pars_fragment:Ca,opaque_fragment:Pa,packing:Ia,premultiplied_alpha_fragment:La,project_vertex:ka,dithering_fragment:za,dithering_pars_fragment:Da,roughnessmap_fragment:Na,roughnessmap_pars_fragment:Ua,shadowmap_pars_fragment:Fa,shadowmap_pars_vertex:Ba,shadowmap_vertex:Oa,shadowmask_pars_fragment:Ha,skinbase_vertex:Ga,skinning_pars_vertex:Va,skinning_vertex:Wa,skinnormal_vertex:qa,specularmap_fragment:Xa,specularmap_pars_fragment:Ya,tonemapping_fragment:Za,tonemapping_pars_fragment:ja,transmission_fragment:Ka,transmission_pars_fragment:Ja,uv_pars_fragment:$a,uv_pars_vertex:Qa,uv_vertex:to,worldpos_vertex:eo,background_vert:io,background_frag:no,backgroundCube_vert:so,backgroundCube_frag:ro,cube_vert:ao,cube_frag:oo,depth_vert:lo,depth_frag:co,distance_vert:ho,distance_frag:fo,equirect_vert:uo,equirect_frag:po,linedashed_vert:mo,linedashed_frag:go,meshbasic_vert:xo,meshbasic_frag:vo,meshlambert_vert:yo,meshlambert_frag:Mo,meshmatcap_vert:wo,meshmatcap_frag:bo,meshnormal_vert:_o,meshnormal_frag:So,meshphong_vert:Eo,meshphong_frag:To,meshphysical_vert:Ao,meshphysical_frag:Ro,meshtoon_vert:Co,meshtoon_frag:Po,points_vert:Io,points_frag:Lo,shadow_vert:ko,shadow_frag:zo,sprite_vert:Do,sprite_frag:No};var y={common:{diffuse:{value:new W(16777215)},opacity:{value:1},map:{value:null},mapTransform:{value:new T},alphaMap:{value:null},alphaMapTransform:{value:new T},alphaTest:{value:0}},specularmap:{specularMap:{value:null},specularMapTransform:{value:new T}},envmap:{envMap:{value:null},envMapRotation:{value:new T},reflectivity:{value:1},ior:{value:1.5},refractionRatio:{value:.98},dfgLUT:{value:null}},aomap:{aoMap:{value:null},aoMapIntensity:{value:1},aoMapTransform:{value:new T}},lightmap:{lightMap:{value:null},lightMapIntensity:{value:1},lightMapTransform:{value:new T}},bumpmap:{bumpMap:{value:null},bumpMapTransform:{value:new T},bumpScale:{value:1}},normalmap:{normalMap:{value:null},normalMapTransform:{value:new T},normalScale:{value:new st(1,1)}},displacementmap:{displacementMap:{value:null},displacementMapTransform:{value:new T},displacementScale:{value:1},displacementBias:{value:0}},emissivemap:{emissiveMap:{value:null},emissiveMapTransform:{value:new T}},metalnessmap:{metalnessMap:{value:null},metalnessMapTransform:{value:new T}},roughnessmap:{roughnessMap:{value:null},roughnessMapTransform:{value:new T}},gradientmap:{gradientMap:{value:null}},fog:{fogDensity:{value:25e-5},fogNear:{value:1},fogFar:{value:2e3},fogColor:{value:new W(16777215)}},lights:{ambientLightColor:{value:[]},sunLights:{value:[],properties:{direction:{},color:{}}},sunLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{}}},sunShadowMatrix:{value:[]},sunShadowCascade:{value:[]},directionalLights:{value:[],properties:{direction:{},color:{}}},directionalLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{}}},directionalShadowMatrix:{value:[]},spotLights:{value:[],properties:{color:{},position:{},direction:{},distance:{},coneCos:{},penumbraCos:{},decay:{}}},spotLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{}}},spotLightMap:{value:[]},spotLightMatrix:{value:[]},pointLights:{value:[],properties:{color:{},position:{},decay:{},distance:{}}},pointLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{},shadowCameraNear:{},shadowCameraFar:{}}},pointShadowMatrix:{value:[]},hemisphereLights:{value:[],properties:{direction:{},skyColor:{},groundColor:{}}},rectAreaLights:{value:[],properties:{color:{},position:{},width:{},height:{}}},ltc_1:{value:null},ltc_2:{value:null},probesSH:{value:[]},probesMin:{value:[]},probesMax:{value:[]},probesResolution:{value:[]},probesIntensity:{value:[]}},points:{diffuse:{value:new W(16777215)},opacity:{value:1},size:{value:1},scale:{value:1},map:{value:null},alphaMap:{value:null},alphaMapTransform:{value:new T},alphaTest:{value:0},uvTransform:{value:new T}},sprite:{diffuse:{value:new W(16777215)},opacity:{value:1},center:{value:new st(.5,.5)},rotation:{value:0},map:{value:null},mapTransform:{value:new T},alphaMap:{value:null},alphaMapTransform:{value:new T},alphaTest:{value:0}}},m1={basic:{uniforms:tt([y.common,y.specularmap,y.envmap,y.aomap,y.lightmap,y.fog]),vertexShader:C.meshbasic_vert,fragmentShader:C.meshbasic_frag},lambert:{uniforms:tt([y.common,y.specularmap,y.envmap,y.aomap,y.lightmap,y.emissivemap,y.bumpmap,y.normalmap,y.displacementmap,y.fog,y.lights,{emissive:{value:new W(0)},envMapIntensity:{value:1}}]),vertexShader:C.meshlambert_vert,fragmentShader:C.meshlambert_frag},phong:{uniforms:tt([y.common,y.specularmap,y.envmap,y.aomap,y.lightmap,y.emissivemap,y.bumpmap,y.normalmap,y.displacementmap,y.fog,y.lights,{emissive:{value:new W(0)},specular:{value:new W(1118481)},shininess:{value:30},envMapIntensity:{value:1}}]),vertexShader:C.meshphong_vert,fragmentShader:C.meshphong_frag},standard:{uniforms:tt([y.common,y.envmap,y.aomap,y.lightmap,y.emissivemap,y.bumpmap,y.normalmap,y.displacementmap,y.roughnessmap,y.metalnessmap,y.fog,y.lights,{emissive:{value:new W(0)},roughness:{value:1},metalness:{value:0},envMapIntensity:{value:1}}]),vertexShader:C.meshphysical_vert,fragmentShader:C.meshphysical_frag},toon:{uniforms:tt([y.common,y.aomap,y.lightmap,y.emissivemap,y.bumpmap,y.normalmap,y.displacementmap,y.gradientmap,y.fog,y.lights,{emissive:{value:new W(0)}}]),vertexShader:C.meshtoon_vert,fragmentShader:C.meshtoon_frag},matcap:{uniforms:tt([y.common,y.bumpmap,y.normalmap,y.displacementmap,y.fog,{matcap:{value:null}}]),vertexShader:C.meshmatcap_vert,fragmentShader:C.meshmatcap_frag},points:{uniforms:tt([y.points,y.fog]),vertexShader:C.points_vert,fragmentShader:C.points_frag},dashed:{uniforms:tt([y.common,y.fog,{scale:{value:1},dashSize:{value:1},totalSize:{value:2}}]),vertexShader:C.linedashed_vert,fragmentShader:C.linedashed_frag},depth:{uniforms:tt([y.common,y.displacementmap]),vertexShader:C.depth_vert,fragmentShader:C.depth_frag},normal:{uniforms:tt([y.common,y.bumpmap,y.normalmap,y.displacementmap,{opacity:{value:1}}]),vertexShader:C.meshnormal_vert,fragmentShader:C.meshnormal_frag},sprite:{uniforms:tt([y.sprite,y.fog]),vertexShader:C.sprite_vert,fragmentShader:C.sprite_frag},background:{uniforms:{uvTransform:{value:new T},t2D:{value:null},backgroundIntensity:{value:1}},vertexShader:C.background_vert,fragmentShader:C.background_frag},backgroundCube:{uniforms:{envMap:{value:null},backgroundBlurriness:{value:0},backgroundIntensity:{value:1},backgroundRotation:{value:new T}},vertexShader:C.backgroundCube_vert,fragmentShader:C.backgroundCube_frag},cube:{uniforms:{tCube:{value:null},tFlip:{value:-1},opacity:{value:1}},vertexShader:C.cube_vert,fragmentShader:C.cube_frag},equirect:{uniforms:{tEquirect:{value:null}},vertexShader:C.equirect_vert,fragmentShader:C.equirect_frag},distance:{uniforms:tt([y.common,y.displacementmap,{referencePosition:{value:new _},nearDistance:{value:1},farDistance:{value:1e3}}]),vertexShader:C.distance_vert,fragmentShader:C.distance_frag},shadow:{uniforms:tt([y.lights,y.fog,{color:{value:new W(0)},opacity:{value:1}}]),vertexShader:C.shadow_vert,fragmentShader:C.shadow_frag}};m1.physical={uniforms:tt([m1.standard.uniforms,{clearcoat:{value:0},clearcoatMap:{value:null},clearcoatMapTransform:{value:new T},clearcoatNormalMap:{value:null},clearcoatNormalMapTransform:{value:new T},clearcoatNormalScale:{value:new st(1,1)},clearcoatRoughness:{value:0},clearcoatRoughnessMap:{value:null},clearcoatRoughnessMapTransform:{value:new T},diffuseRoughness:{value:0},diffuseRoughnessMap:{value:null},diffuseRoughnessMapTransform:{value:new T},dispersion:{value:0},retroreflectivity:{value:0},iridescence:{value:0},iridescenceMap:{value:null},iridescenceMapTransform:{value:new T},iridescenceIOR:{value:1.3},iridescenceThicknessMinimum:{value:100},iridescenceThicknessMaximum:{value:400},iridescenceThicknessMap:{value:null},iridescenceThicknessMapTransform:{value:new T},sheen:{value:0},sheenColor:{value:new W(0)},sheenColorMap:{value:null},sheenColorMapTransform:{value:new T},sheenRoughness:{value:1},sheenRoughnessMap:{value:null},sheenRoughnessMapTransform:{value:new T},transmission:{value:0},transmissionMap:{value:null},transmissionMapTransform:{value:new T},transmissionSamplerSize:{value:new st},transmissionSamplerMap:{value:null},thickness:{value:0},thicknessMap:{value:null},thicknessMapTransform:{value:new T},attenuationDistance:{value:0},attenuationColor:{value:new W(0)},specularColor:{value:new W(1,1,1)},specularColorMap:{value:null},specularColorMapTransform:{value:new T},specularIntensity:{value:1},specularIntensityMap:{value:null},specularIntensityMapTransform:{value:new T},anisotropyVector:{value:new st},anisotropyMap:{value:null},anisotropyMapTransform:{value:new T}}]),vertexShader:C.meshphysical_vert,fragmentShader:C.meshphysical_frag};var Uo=new T;Uo.set(-1,0,0,0,1,0,0,0,1);var r6={[tn]:"LINEAR_TONE_MAPPING",[en]:"REINHARD_TONE_MAPPING",[nn]:"CINEON_TONE_MAPPING",[sn]:"ACES_FILMIC_TONE_MAPPING",[an]:"AGX_TONE_MAPPING",[on]:"NEUTRAL_TONE_MAPPING",[rn]:"CUSTOM_TONE_MAPPING"};var a6=new Float32Array(16),o6=new Float32Array(9),l6=new Float32Array(4);var c6={[tn]:"Linear",[en]:"Reinhard",[nn]:"Cineon",[sn]:"ACESFilmic",[an]:"AgX",[on]:"Neutral",[rn]:"Custom"};var h6={[s1]:"SHADOWMAP_TYPE_PCF",[r1]:"SHADOWMAP_TYPE_VSM"};var f6={[c1]:"ENVMAP_MODE_REFRACTION"};var u6={[a1]:"ENVMAP_BLENDING_MULTIPLY",[o1]:"ENVMAP_BLENDING_MIX",[l1]:"ENVMAP_BLENDING_ADD"};var Fo=new T;Fo.set(-1,0,0,0,1,0,0,0,1);var d6=new Uint16Array([12469,15057,12620,14925,13266,14620,13807,14376,14323,13990,14545,13625,14713,13328,14840,12882,14931,12528,14996,12233,15039,11829,15066,11525,15080,11295,15085,10976,15082,10705,15073,10495,13880,14564,13898,14542,13977,14430,14158,14124,14393,13732,14556,13410,14702,12996,14814,12596,14891,12291,14937,11834,14957,11489,14958,11194,14943,10803,14921,10506,14893,10278,14858,9960,14484,14039,14487,14025,14499,13941,14524,13740,14574,13468,14654,13106,14743,12678,14818,12344,14867,11893,14889,11509,14893,11180,14881,10751,14852,10428,14812,10128,14765,9754,14712,9466,14764,13480,14764,13475,14766,13440,14766,13347,14769,13070,14786,12713,14816,12387,14844,11957,14860,11549,14868,11215,14855,10751,14825,10403,14782,10044,14729,9651,14666,9352,14599,9029,14967,12835,14966,12831,14963,12804,14954,12723,14936,12564,14917,12347,14900,11958,14886,11569,14878,11247,14859,10765,14828,10401,14784,10011,14727,9600,14660,9289,14586,8893,14508,8533,15111,12234,15110,12234,15104,12216,15092,12156,15067,12010,15028,11776,14981,11500,14942,11205,14902,10752,14861,10393,14812,9991,14752,9570,14682,9252,14603,8808,14519,8445,14431,8145,15209,11449,15208,11451,15202,11451,15190,11438,15163,11384,15117,11274,15055,10979,14994,10648,14932,10343,14871,9936,14803,9532,14729,9218,14645,8742,14556,8381,14461,8020,14365,7603,15273,10603,15272,10607,15267,10619,15256,10631,15231,10614,15182,10535,15118,10389,15042,10167,14963,9787,14883,9447,14800,9115,14710,8665,14615,8318,14514,7911,14411,7507,14279,7198,15314,9675,15313,9683,15309,9712,15298,9759,15277,9797,15229,9773,15166,9668,15084,9487,14995,9274,14898,8910,14800,8539,14697,8234,14590,7790,14479,7409,14367,7067,14178,6621,15337,8619,15337,8631,15333,8677,15325,8769,15305,8871,15264,8940,15202,8909,15119,8775,15022,8565,14916,8328,14804,8009,14688,7614,14569,7287,14448,6888,14321,6483,14088,6171,15350,7402,15350,7419,15347,7480,15340,7613,15322,7804,15287,7973,15229,8057,15148,8012,15046,7846,14933,7611,14810,7357,14682,7069,14552,6656,14421,6316,14251,5948,14007,5528,15356,5942,15356,5977,15353,6119,15348,6294,15332,6551,15302,6824,15249,7044,15171,7122,15070,7050,14949,6861,14818,6611,14679,6349,14538,6067,14398,5651,14189,5311,13935,4958,15359,4123,15359,4153,15356,4296,15353,4646,15338,5160,15311,5508,15263,5829,15188,6042,15088,6094,14966,6001,14826,5796,14678,5543,14527,5287,14377,4985,14133,4586,13869,4257,15360,1563,15360,1642,15358,2076,15354,2636,15341,3350,15317,4019,15273,4429,15203,4732,15105,4911,14981,4932,14836,4818,14679,4621,14517,4386,14359,4156,14083,3795,13808,3437,15360,122,15360,137,15358,285,15355,636,15344,1274,15322,2177,15281,2765,15215,3223,15120,3451,14995,3569,14846,3567,14681,3466,14511,3305,14344,3121,14037,2800,13753,2467,15360,0,15360,1,15359,21,15355,89,15346,253,15325,479,15287,796,15225,1148,15133,1492,15008,1749,14856,1882,14685,1886,14506,1783,14324,1608,13996,1398,13702,1183]);var M1=[[.006,.166,.21],[.62,.62,.6],[.42,.018,.022],[.05,.003,.012],[.016,.17,.055]],Bo=[[3.402,2.55,0,.8,.112,0,0,1]],w1=[[5.845,2.907,0,1.13,.205,0,.2,1],[.55,1.71,1.262,4,.48,1,0,0],[.55,1.71,-1.262,4,.48,-1,0,0]],m6=w1.length,Oo=[[-.874,1.6,.64,1.32,.165,1,0,0],[-.874,1.6,-.64,1.32,.165,-1,0,0]],vn=s=>s.map(([t,e,i,n,r,a,o])=>{let l=new F().makeRotationY(a>0?0:a<0?Math.PI:Math.PI/2);return o&&l.premultiply(new F().makeRotationZ(o)),l.scale(new _(n,r,1)).setPosition(t,e,i)}),g6=vn(w1),x6=vn(Bo),v6=vn(Oo),y6=new F;var M6=new F;var ve={names:256,shops:78,upper:24,products:40,notices:40,brands:41};var Ho=ve.shops,Go=Ho+ve.upper,Vo=Go+ve.products,T6=Vo+ve.notices;var _1={x:-2,z:.35,a:-.151},R6=Math.cos(_1.a),C6=Math.sin(_1.a);var ye={col:2236965,rough:.95},Bt={col:12172737,rough:.3,kind:90},yn=(s,t,e,i,n,r=0,a=!1,o=.045)=>{let c=Math.cos(r),h=Math.sin(r),f=(u,d,p)=>[t+Math.sin(u)*d*c+p*h,e+Math.cos(u)*d,i-Math.sin(u)*d*h+p*c];for(let u=0;u<14;u++){let d=u/14*6.28318,p=(u+1)/14*6.28318,m=o/2,x=n-o;s.quad(f(d,x,m),f(p,x,m),f(p,n,m),f(d,n,m),ye),s.quad(f(p,x,-m),f(d,x,-m),f(d,n,-m),f(p,n,-m),ye),s.quad(f(d,n,m),f(p,n,m),f(p,n,-m),f(d,n,-m),ye),s.quad(f(p,x,m),f(d,x,m),f(d,x,-m),f(p,x,-m),ye)}if(a)for(let u=0;u<7;u++){let d=u*.4488;s.tube(f(d,n-o,0),f(d+Math.PI,n-o,0),.005,Bt,3)}},b1=(s,t,e,i,n,r)=>{let a={col:r,rough:.35},o=(p,m)=>[t+p,e+m*n,i],l=o(-.08,-.04),c=o(-.2,.5),h=o(.36,.52),f=o(.39,.4),u=o(-.5,0),d=o(.53,0);return s.tube(l,c,.017,a,5),s.tube(l,f,.019,a,5),s.tube(c,h,.016,a,5),s.tube(u,l,.011,a,4),s.tube(u,c,.01,a,4),s.tube(f,d,.014,a,4),s.tube(f,h,.02,a,5),{seat:c,head:h,crank:l}},S1=[1,null,s=>{s.tube([-1.5,2.12,.12],[.75,2.12,.12],.018,Bt,5);for(let e of[-1.45,-.4,.7])s.tube([e,2.12,0],[e,2.12,.13],.014,Bt,4);[-1.28,-1.02,-.74,-.5].forEach((e,i)=>yn(s,e,2.12-.29,.15+i%2*.05,.31,.12*(i%2?1:-1))),b1(s,.2,1.5,.13,1,11740702);let t=b1(s,-.15,.92,1,-1,2060171);yn(s,-.65,.92,1,.33,0,!0),yn(s,.38,.92,1,.33,.25,!0),s.box(t.seat[0]-.14,0,.93,.26,.1,.14,{col:2827296,rough:.7},null,"fklrt"),s.tube([t.head[0]+.02,.02,.72],[t.head[0]+.02,.02,1.28],.014,Bt,5),s.tube([t.head[0]+.02,.02,1],[t.head[0],.42,1],.013,Bt,5),s.lathe(-1.25,0,1.15,[[.17,0],[.25,.13],[.24,.13],[.2,.09]],12,{col:8161940,rough:.4}),s.lathe(-1.25,.1,1.15,[[.21,0]],12,{col:5861498,rough:.08},!0),s.box(.75,0,.75,.42,.17,.24,{col:9120290,rough:.5}),s.tube([.79,.17,.87],[1.13,.17,.87],.02,Bt,4),s.tube([.95,.17,1.25],[.95,.68,1.25],.022,{col:2381990,rough:.4},6),s.tube([.82,.7,1.25],[1.08,.7,1.25],.015,{col:2827296},4),s.box(.86,0,1.17,.18,.03,.16,Bt);for(let e=0;e<4;e++)s.lathe(1.05+e%2*.03,e*.055,.3,[[.26,.005],[.31,0],[.325,.026],[.31,.052],[.26,.05]],13,ye,!1)}];var te=90,$t=165,Y=255;var I={col:12896460,rough:.24,kind:te},B={col:3421754,rough:.6},q={col:8017205,rough:.75},bn={col:11556143,rough:.9},qo={col:10130827,rough:.95};var Xo={tint:1,rough:.55};function Mn(s,t,e,i,n,r,a=!0){s.tube([t,e,i],[t,e+r+.42,i],.022,I,5);for(let l=0;l<8;l++){let c=l/8*6.283,h=(l+1)/8*6.283,f=(M,S,b)=>[t+Math.sin(M)*S,e+b,i+Math.cos(M)*S],u={kind:Y,rough:.9,col:16777215,tint:a&&l%2?0:1},d=[t,e+r+.4,i],p=f(c,n,r),m=f(h,n,r),x=(c+h)/2,g=[Math.sin(x)*.35,.93,Math.cos(x)*.35];s.quad(p,m,[t+.001,d[1],i],d,{...u,n:g},void 0,[.12,.12,0,0]);let v=f(c,n,r-.16),w=f(h,n,r-.16);s.quad(v,w,m,p,{...u,tint:a&&l%2?1:0,n:[Math.sin(x),.1,Math.cos(x)]},void 0,[.35,.35,.12,.12])}}var E1=(s,t,e,i,n,r)=>{let a=(f,u)=>{let d=Math.sin(f*127.1+u*311.7+n*74.7)*43758.5453;return d-Math.floor(d)},o=r?19:16,l=r?7:5,c=(f,u)=>{let d=u%o/o*6.28318,p=f/l,m=t*(.82+.3*a(u%o,1)),x=p*m*(1+(f&&f<l?(a(u%o,f+2)-.5)*.16:0)),g=Math.sin(d)*x,v=Math.cos(d)*x*.86;return[g,f===l?-.07:Math.max(0,e*(1-p)**1.25*(1+.12*Math.sin(d*2+n))+e*.2*Math.exp(-((g-.42)**2+(v+.1)**2)*7)+(a(u%o,f+9)-.5)*(r?.07:.035)),v]},h=!r;for(let f=0;f<l;f++)for(let u=0;u<o;u++){let d=c(f+1,u),p=c(f+1,u+1),m=c(f,u+1),x=c(f,u),g=[p[0]-d[0],p[1]-d[1],p[2]-d[2]],v=[x[0]-d[0]+m[0]-p[0],x[1]-d[1]+m[1]-p[1],x[2]-d[2]+m[2]-p[2]],w=[g[1]*v[2]-g[2]*v[1],g[2]*v[0]-g[0]*v[2],g[0]*v[1]-g[1]*v[0]],M=Math.hypot(...w)||1,S={...s.o,rough:1,col:i},b=a(u,f+30),E=(X,$)=>(h?.84+.2*a($%o,X+20)+.07*b:.62+.62*b)-(X===l?.14:0),P=.2,k=w.map(X=>X/M),O=s.v(d,k,P,.05,S,0,E(f+1,u));s.v(p,k,P+.6,.05,S,0,E(f+1,u+1)),s.v(m,k,P+.6,.65,S,0,E(f,u+1)),s.v(x,k,P,.65,S,0,E(f,u)),s.I.push(O,O+1,O+2,O,O+2,O+3)}for(let f=0;f<(h?7:16);f++){let u=a(f,40)*6.283,d=t*(.9+.35*a(f,41)),p=.03+.05*a(f,42);s.lathe(Math.sin(u)*d,-.01,Math.cos(u)*d*.86,[[p,0],[p*.75,p*.8],[0,p]],5,{col:h?10325362:[9078656,10723222,7433833][f%3],rough:1},!1)}},R1=(s,t,e,i,n)=>{s.lathe(0,0,0,[[0,0]],3,{},!1);let r=10,a={col:2500138,rough:.9};for(let o=0;o<r;o++){let l=o/r*6.283,c=(o+1)/r*6.283,h=(f,u,d)=>[t+d,e+Math.sin(f)*u,i+Math.cos(f)*u];s.quad(h(l,n,-.02),h(l,n,.02),h(c,n,.02),h(c,n,-.02),a),s.quad(h(l,n,.02),h(l,n*.82,.02),h(c,n*.82,.02),h(c,n,.02),a),s.quad(h(l,n*.82,-.02),h(l,n,-.02),h(c,n,-.02),h(c,n*.82,-.02),a)}for(let o=0;o<4;o++){let l=o*.785;s.tube([t,e+Math.sin(l)*n*.85,i+Math.cos(l)*n*.85],[t,e-Math.sin(l)*n*.85,i-Math.cos(l)*n*.85],.008,{col:10066329,rough:.5},3)}},T1=(s,t=1.7,e=.95)=>{for(let i of[-t*.36,t*.36])for(let n of[-e*.5-.03,e*.5+.03])R1(s,i,.32,n,.32);s.box(-t/2,.62,-e/2,t,.09,e,{cell:"crate",rough:.8});for(let i of[-t*.36,t*.36])s.box(i-.03,.32,-e*.5,.06,.3,e,q,null,"fkrl");s.tube([-t/2-.45,.95,-e*.35],[-t/2,.66,-e*.35],.022,q),s.tube([-t/2-.45,.95,e*.35],[-t/2,.66,e*.35],.022,q),s.tube([-t/2-.45,.95,-e*.35],[-t/2-.45,.95,e*.35],.022,q)},ci=(s,t,e)=>{for(let r of[-.65,.65])for(let a of[-.5,.5])R1(s,r,.3,a,.3);s.box(-1.9/2,.42,-.95/2,1.9,.5,.95,{col:16777215,tint:1,rough:.5},{cell:t,tint:0}),s.quad([1.9/2,.42,-.95/2],[-1.9/2,.42,-.95/2],[-1.9/2,.92,-.95/2],[1.9/2,.92,-.95/2],{cell:t}),s.box(-1.9/2-.05,.92,-.95/2-.05,1.9+.1,.04,.95+.1,I);for(let r of[-1.9/2+.03,1.9/2-.03])for(let a of[-.95/2+.03,.95/2-.03])s.tube([r,.95,a],[r,2.12,a],.018,I);s.box(-1.9/2-.15,2.12,-.95/2-.2,1.9+.3,.05,.95+.4,{col:16777215,tint:1,rough:.6},null,"fklrtb");for(let[r,a]of[[.95/2+.2,1],[-.95/2-.2,-1]]){let o=[-a*1.0999999999999999,1.84,r],l=[a*(1.9/2+.15),1.84,r];s.quad(o,l,[l[0],2.14,r],[o[0],2.14,r],{cell:t,glow:.35});let c=r-a*.012;s.quad([l[0],1.84,c],[o[0],1.84,c],[o[0],2.14,c],[l[0],2.14,c],{col:12170408})}e&&(s.box(-.85,.96,-.3,.95,.42,.45,{cell:"snack",rough:.15,glow:.25}),s.box(-.87,1.38,-.32,.99,.02,.49,I)),s.lathe(0,1.98,0,[[.05,0],[.06,.05],[.02,.12]],6,{col:16773828,glow:1})},hi=(s,t,e,i,n,r=bn)=>s.lathe(t,0,e,[[i*.68,0],[i*.95,n*.8],[i*1.1,n*.82],[i*1.1,n]],8,r),fi=(s,t,e,i,n,r=.5,a=.36,o=.12)=>{for(let l=0;l<t;l++){let c=(l-t/2)*r;s.quad([c+.01,i,n+a],[c+r-.01,i,n+a],[c+r-.01,i+.13,n+a],[c+.01,i+.13,n+a],{cell:"crate"}),s.heap(c+.015,i+.1+o,n,r-.03,a*.55,.06,e[l%e.length],{},3),s.quad([c+.015,i+.1,n+a],[c+r-.015,i+.1,n+a],[c+r-.015,i+.1+o,n+a*.5],[c+.015,i+.1+o,n+a*.5],{cell:e[l%e.length],rough:.55}),s.quad([c,i,n],[c,i,n+a],[c,i+.13,n+a],[c,i+.13+o,n],{cell:"crate"}),s.quad([c+r,i,n+a],[c+r,i,n],[c+r,i+.13+o,n],[c+r,i+.13,n+a],{cell:"crate"})}};var Qt=(s,t,e,i=Xo)=>s.lathe(t,0,e,[[.17,0],[.13,.38],[.15,.41]],6,i),A1=(s,t,e,i,n,r,a,o)=>{let l={col:a,rough:.5},c={col:a>>1&8355711,rough:.5};s.box(t-n/2,e,i-.05,n,r,.1,l),s.box(t-n/2-.003,e+r*.55,i+.046,n+.006,r*.45,.012,c),s.box(t-.018,e+r*.5,i+.058,.036,.03,.008,{col:14263361,rough:.25,kind:te});for(let h=0;h<5;h++){let f=h/5*3.1416,u=(h+1)/5*3.1416;s.tube([t+Math.cos(f)*n*.32,e+r+Math.sin(f)*o,i],[t+Math.cos(u)*n*.32,e+r+Math.sin(u)*o,i],.009,c,3)}},wn=(s,t,e,i,n,r)=>s.lathe(t,e,i,[[.01,0],[n*.7,n*.29],[n,n],[n*.7,n*1.71],[.01,n*2]],8,{col:r,rough:.35}),C1={cyclefix:S1,sacks:[0,[.6,.24],s=>{[["h_potato",14207392],["h_onion",13616820],["basketveg",12166780]].forEach(([t,e],i)=>{let n=-.42+i*.42;s.lathe(n,0,i%2*.06,[[.17,0],[.205,.1],[.2,.32],[.215,.44]],8,{cell:"sack",rough:.95,col:e},!1),s.lathe(n,.42,i%2*.06,[[.2,0],[.15,.05],[.06,.08]],8,{cell:t,rough:.7})})}],ricebags:[0,[.45,.28],s=>{for(let t=0;t<4;t++)for(let e=0;e<2-(t>2);e++)s.box(-.42+e*.42+t%2*.03,t*.16,-.26,.4,.155,.52,{cell:"sack",rough:.95,col:t%2?16777215:15261638})}],cement:[0,[.5,.32],s=>{for(let t=0;t<6;t++)for(let e=0;e<2;e++)s.box(-.48+e*.48+t%2*.03,t*.13,-.3,.46,.125,.6,{cell:"cement",rough:.98})}],fruitstep:[0,[.78,.42],s=>{s.box(-.75,0,-.4,1.5,.5,.4,q),s.box(-.75,0,0,1.5,.2,.38,q),fi(s,3,["h_apple","h_orange","h_banana"],.5,-.4),fi(s,3,["h_tomato","h_onion","h_potato"],.2,.02)}],vegstep:[0,[.78,.42],s=>{s.box(-.75,0,-.4,1.5,.5,.4,q),s.box(-.75,0,0,1.5,.2,.38,q),fi(s,3,["h_cauli","basketveg","h_tomato"],.5,-.4),fi(s,3,["h_potato","h_onion","basketveg"],.2,.02)}],fridge:[0,[.33,.3],s=>{s.box(-.32,.05,-.28,.64,1.85,.56,{col:12653087,rough:.35},{cell:"fridge",col:16777215,rough:.12,glow:.3}),s.box(-.3,0,-.26,.6,.05,.52,B)}],cylinders:[0,[.38,.18],s=>{for(let t=0;t<2;t++){let e=-.18+t*.36;s.lathe(e,0,0,[[.13,0],[.155,.05],[.155,.48],[.09,.6]],10,{col:t?11869978:13186090,rough:.42}),s.lathe(e,.58,0,[[.09,0],[.1,.1]],8,{col:10295830,rough:.5},!1),s.lathe(e,.6,0,[[.025,0],[.025,.07]],5,I)}}],jars20:[0,[.34,.18],s=>{for(let t=0;t<2;t++)s.lathe(-.17+t*.34,0,0,[[.13,0],[.14,.03],[.135,.16],[.142,.18],[.135,.3],[.06,.39],[.05,.44]],9,{col:7320796,rough:.1});s.lathe(0,.44,0,[[.13,0],[.14,.03],[.135,.16],[.142,.18],[.135,.3],[.06,.39],[.05,.44]],9,{col:8832230,rough:.1})}],buckets:[0,[.5,.2],s=>{let t=[2450411,14230827,1418058,15906565];for(let e=0;e<3;e++)for(let i=0;i<4;i++)s.lathe(-.34+e*.34,i*.11,0,[[.1,0],[.15,.24],[.16,.25]],8,{col:t[(e+i)%4],rough:.35},i===3)}],pots:[0,[.5,.24],s=>{for(let t=0;t<3;t++){let e=t===1;for(let i=0;i<3-t%2;i++)s.lathe(-.34+t*.34,i*.3,0,[[.1,0],[.16,.09],[.155,.2],[.09,.26],[.12,.31]],10,e?{col:14260797,rough:.25,kind:te}:I)}}],news:[0,[.42,.14],s=>{s.quad([-.4,.25,.12],[.4,.25,.12],[.4,1.25,-.1],[-.4,1.25,-.1],{cell:"news"});for(let t of[-.4,.4])s.tube([t,0,.18],[t,1.28,-.11],.018,q),s.tube([t,0,-.35],[t,1.28,-.11],.018,q)}],tyres:[0,[.34,.32],s=>{for(let t=0;t<4;t++)s.lathe(t%2*.03,t*.15,0,[[.22,.02],[.3,0],[.32,.07],[.3,.14],[.2,.13],[.18,.07]],10,{col:2302758,rough:.95},!1)}],pipes:[0,[.2,.16],s=>{for(let t=0;t<9;t++)s.tube([-.16+t*.04,0,.1-t%3*.05],[-.2+t*.045,2+t*7%5*.13,-.14],.017,{col:[15263455,14257695,5593439][t%3],rough:.45},4)}],rack:[0,[.72,.24],s=>{s.tube([-.7,1.55,0],[.7,1.55,0],.014,I);for(let t of[-.68,.68])s.tube([t,0,0],[t,1.56,0],.014,I),s.tube([t,.04,-.22],[t,.04,.22],.014,I);for(let t=0;t<7;t++){let e=(t%2?.35:-.3)+t%3*.15,i=-.56+t*.187,n=Math.cos(e)*.21,r=Math.sin(e)*.21;s.quad([i-n,.42,-r],[i+n,.42,r],[i+n,1.52,r],[i-n,1.52,-r],{cell:"cloth"+t*3%8,kind:Y,rough:.95},void 0,[.16,.16,0,0])}}],suitcases:[0,[.5,.2],s=>{[[-.33,.62,.4,2306127],[.08,.5,.36,8004400],[.42,.4,.3,2829360]].forEach(([t,e,i,n])=>{let r={col:n,rough:.45};s.box(t-i/2,.05,-.13,i,e,.24,r);for(let a=1;a<5;a++)s.box(t-i/2+i*a/5-.006,.09,.11,.012,e-.08,.012,{col:1316122,rough:.5},null,"flr");s.box(t-i*.2,.05+e,-.03,.015,.2,.015,I,null,"fklr"),s.box(t+i*.2,.05+e,-.03,.015,.2,.015,I,null,"fklr"),s.box(t-i*.24,.25+e,-.035,i*.48,.025,.03,B),s.box(t-i*.4,0,-.08,i*.8,.05,.14,B,null,"fklr")})}],bagstand:[0,[.42,.2],s=>{for(let t of[-.4,.4])s.tube([t,0,0],[t,1.5,0],.015,I,4);for(let t of[1.48,.86])s.tube([-.4,t,0],[.4,t,0],.012,I,4);[9059116,3032168,12159557,3813680,6056767,10242658].forEach((t,e)=>A1(s,-.27+e%3*.27,(e<3?1.47:.85)-.5,.03,.23,.24,t,.26))}],baghang:[0,null,s=>{s.tube([-1.42,2.4,.04],[1.42,2.4,.04],.01,I,3),[9059116,3032168,12159557,3813680,6056767,10242658,7162415,2575173].forEach((t,e)=>{let i=-1.26+e*.36+(e>3,0);e===3||e===4||A1(s,i,1.72+e%2*.08,.03+e%2*.05,.27,.27,t,.41-e%2*.08)})}],ballhang:[0,null,s=>{s.tube([-1.42,2.42,.04],[1.42,2.42,.04],.008,B,3);let t=[12728876,2776992,14264108,3836492,14867920];for(let e of[-1.25,-.9,.88,1.22]){for(let i=0;i<4;i++)wn(s,e+i%2*.05,1.62+i*.17,.06,.1,t[(i+(e*7|0)+9)%5]);s.tube([e,2.42,.04],[e+.02,2.2,.06],.006,{col:14867920},3)}}],balls:[0,[.4,.3],s=>{s.box(-.38,0,-.28,.76,.4,.56,{cell:"basket",rough:.95});let t=[12728876,2776992,14264108,3836492,14867920,11882538];for(let e=0;e<6;e++)wn(s,-.25+e%3*.25,.42+e%2*.04,-.13+(e/3|0)*.26,.125,t[e]);wn(s,-.05,.6,0,.125,2776992)}],helmets:[0,null,s=>{s.tube([-1.42,2.42,.05],[1.42,2.42,.05],.01,I,3),[10231580,1912664,14210508,1513499,13072924].forEach((t,e)=>{let i=[-1.24,-.92,-.6,.9,1.22][e],n=2.06-e%2*.1;s.lathe(i,n,.06,[[.1,0],[.13,.07],[.125,.17],[.08,.24],[.01,.265]],9,{col:t,rough:.16}),s.quad([i-.095,n+.05,.165],[i+.095,n+.05,.165],[i+.09,n+.15,.18],[i-.09,n+.15,.18],{col:1119516,rough:.06}),s.tube([i,n+.25,.06],[i,2.42,.05],.006,B,3)})}],shoehang:[0,null,s=>{s.tube([-1.42,2.4,.04],[1.42,2.4,.04],.008,B,3);let t=[3811872,2303534,13223094,9058858,2968170,4999748];for(let e=0;e<10;e++){if(e===4||e===5)continue;let i=-1.3+e*.29,n=1.86+e%3*.1;for(let r of[-.05,.05])s.box(i+r-.038,n,.02,.076,.24,.05,{col:t[e*5%6],rough:.55}),s.box(i+r-.036,n+.02,.07,.072,.12,.035,{col:t[e*5%6],rough:.5});s.tube([i,n+.24,.04],[i,2.4,.04],.004,B,3)}}],covers:[0,null,s=>{for(let t of[-1.27,1.27]){s.box(t-.17,.9,0,.34,1.35,.02,{col:15065818,rough:.5},null,"flr");let e=[11680330,2907020,2040102,14267738,5212792,14930904,6965894,13004858];for(let i=0;i<7;i++)for(let n=0;n<4;n++)s.box(t-.15+n*.078,.95+i*.185,.022,.066,.14,.012,{col:e[(n*3+i*5+(t>0?2:0))%8],rough:.22},null,"flrt")}}],coils:[0,null,s=>{s.tube([-1.42,2.4,.05],[1.42,2.4,.05],.01,B,3);let t=[10824226,2314383,13805098,1776671,3111493];for(let e=0;e<8;e++){if(e===3||e===4)continue;let i=-1.27+e*.363,n=2.1-e%2*.09;for(let r=0;r<8;r++){let a=r*.785,o=a+.785;s.tube([i+Math.sin(a)*.12,n+Math.cos(a)*.12,.06],[i+Math.sin(o)*.12,n+Math.cos(o)*.12,.06],.032,{col:t[e*3%5],rough:.4},4)}s.tube([i,n+.12,.06],[i,2.4,.05],.005,B,3)}}],fans:[0,[.42,.2],s=>{for(let[t,e,i]of[[-.24,1.05,4024975],[.24,.86,9386548]]){s.lathe(t,0,0,[[.17,0],[.16,.03],[.03,.05]],9,B),s.tube([t,.04,0],[t,e-.1,0],.016,I,5);for(let n of[.2,.13])for(let r=0;r<10;r++){let a=r*.6283,o=a+.6283;s.tube([t+Math.sin(a)*n,e+Math.cos(a)*n,.09],[t+Math.sin(o)*n,e+Math.cos(o)*n,.09],.005,I,3)}for(let n=0;n<3;n++){let r=n*2.094+.3,a=(o,l)=>[t+Math.sin(r+o)*l,e+Math.cos(r+o)*l,.05];s.quad(a(-.25,.04),a(-.35,.17),a(.35,.17),a(.25,.04),{col:i,rough:.35,n:[0,0,1]})}s.lathe(t,e-.05,0,[[.04,0],[.06,.05],[.04,.1]],7,{col:i,rough:.4})}}],foldtable:[0,[.6,.28],s=>{s.box(-.6,.66,-.28,1.2,.04,.56,q,null,"fklrtb");for(let e of[-.55,.51])for(let i of[-.24,.2])s.box(e,0,i,.04,.66,.04,q,null,"fklr");let t=[8142666,3495292,13218954,4810830,14276040,9067052,3093568,11034682];for(let e=0;e<4;e++)for(let i=0;i<4+e*3%3;i++)s.box(-.56+e*.29,.7+i*.045,-.2+i%2*.012,.255,.04,.36,{col:t[(e*3+i*5)%8],rough:.95})}],crates:[0,[.4,.24],s=>{for(let t=0;t<3;t++)for(let e=0;e<2;e++){let i=-.39+e*.4,n=t*.27,r=[11022890,2841492,3897926][(t+e)%3];if(s.box(i,n,-.17,.38,.25,.34,{col:r,rough:.55},null,"fklr"),t===2)for(let a=0;a<12;a++)s.lathe(i+.05+a%4*.092,n+.12,-.12+(a/4|0)*.115,[[.032,0],[.032,.12],[.013,.2],[.014,.22]],5,{col:[3806992,1989166,12873770][(a+e)%3],rough:.15})}}],strips:[0,null,s=>{for(let t=0;t<9;t++){if(t===4||t===3)continue;let e=-1.25+t*.312,i=.74+t%3*.1;s.card(e,2.42-i,.02+t%2*.05,.27,i,"strip"+(t*3+(t>>2))%4,{kind:Y,rough:.3},void 0,[.13,.13,0,0])}s.tube([-1.42,2.42,.04],[1.42,2.42,.04],.008,B,3)}],clothhang:[0,null,s=>{for(let t=0;t<8;t++){if(t===3||t===4)continue;let e=-1.27+t*.363,i=1.05+t%2*.12;s.card(e,2.4-i,.03+t%3*.05,.37,i,"cloth"+(t*5+2)%8,{kind:Y,rough:.95},void 0,[.18,.18,0,0])}s.tube([-1.45,2.4,.06],[1.45,2.4,.06],.01,I,3)}],swag:[0,null,s=>{for(let t=0;t<8;t++){let e=o=>2.55-.2*Math.sin(o*Math.PI*2%Math.PI),i=t/8,n=(t+1)/8,r=-1.5+i*3,a=-1.5+n*3;s.quad([r,e(i)-.13,.05],[a,e(n)-.13,.05],[a,e(n),.05],[r,e(i),.05],{cell:"garland",kind:Y,rough:.95},[0,1,.3,.42],[.05,.05,0,0])}for(let t of[-1.45,1.45])s.card(t,1.6,.06,.13,.95,"garland",{kind:Y,rough:.95},void 0,[.12,.12,0,0])}],awning:[1,null,s=>{for(let i=0;i<6;i++){let n=-1.55+i*3.1/6,r=n+3.1/6,a={kind:Y,rough:.92,tint:i%2?0:1};s.quad([n,2.36,1.15],[r,2.36,1.15],[r,2.74,.05],[n,2.74,.05],a,void 0,[.08,.08,0,0]),s.quad([n,2.16,1.17],[r,2.16,1.17],[r,2.36,1.15],[n,2.36,1.15],{...a,tint:i%2?1:0},void 0,[.3,.3,.08,.08])}for(let i of[-3.1/2+.03,3.1/2-.03])s.tube([i,2.05,.03],[i,2.34,1.12],.014,B,3)}],step:[0,null,s=>{s.box(-1.5,-.4,0,3,.4,.42,qo)}],dhoormat:[0,null,s=>s.box(-.4,0,0,.8,.012,.45,{cell:"dhaka",rough:.98},null,"ft")],stools:[0,[.5,.2],s=>{Qt(s,-.32,0),Qt(s,.05,.08),Qt(s,.36,-.05,{col:12854830,rough:.4})}],bench:[0,[.75,.17],s=>{s.box(-.72,.42,-.15,1.44,.04,.3,q,null,"fklrtb");for(let t of[-.6,.56])s.box(t,0,-.13,.05,.42,.26,q,null,"fklr")}],teaset:[0,[.62,.55],s=>{s.box(-.45,.7,-.3,.9,.03,.6,{col:16777215,tint:1,rough:.4});for(let t of[-.4,.4])for(let e of[-.25,.25])s.tube([t,0,e],[t,.7,e],.016,B,3);Qt(s,-.72,.05),Qt(s,.72,-.05),Qt(s,0,.55,{col:2450411,rough:.4});for(let t of[-.2,.1])s.lathe(t,.73,t,[[.026,0],[.032,.09]],6,{col:12087338,rough:.12})}],panipuri:[1,[.95,.5],s=>{ci(s,"cart0",!0),s.lathe(.45,.96,.05,[[.2,0],[.24,.16],[.22,.18]],10,I),s.lathe(.45,1.13,.05,[[.2,0],[.12,.08],[.02,.1]],10,{cell:"h_orange",col:15251576}),s.lathe(.1,.96,.33,[[.06,0],[.07,.14]],7,{col:11874847,rough:.3})}],chatpate:[1,[.95,.5],s=>C1.panipuri[2](s)],momo:[1,[.95,.5],s=>{ci(s,"cart1",!1);for(let t=0;t<3;t++)s.lathe(-.45,.96+t*.13,0,[[.24,0],[.245,.115],[.24,.125]],12,I,t===2);s.lathe(-.45,1.36,0,[[.24,0],[.13,.07],[.02,.09]],12,I),s.lathe(.12,.96,.1,[[.2,0],[.21,.05]],12,I,!1),s.heap(-.06,.985,-.08,.36,.36,.04,"steamer",{rough:.4},3),s.lathe(.6,.96,.05,[[.14,0],[.19,.09],[.2,.1]],9,B);for(let t=0;t<3;t++)s.lathe(.32+t*.13,.96,.36,[[.032,0],[.035,.11],[.015,.17]],6,{col:[12854830,3116858,15245596][t],rough:.25})}],juice:[1,[.95,.5],s=>{ci(s,"cart2",!1),s.box(.05,.96,-.25,.5,.5,.4,{col:3111482,rough:.45}),s.lathe(.3,1.2,.18,[[.1,0],[.1,.02]],10,I);for(let t=0;t<9;t++)s.tube([-.85+t*.03,.98+t%3*.05,.35-t*.05],[-.05,1+t%3*.05,.3-t*.05],.022,{col:8362556,rough:.6},4);for(let t=0;t<4;t++)s.lathe(.62+t%2*.12,.96,.2+(t>>1)*.14,[[.032,0],[.04,.13]],6,{col:13226090,rough:.12})}],tea:[1,[.95,.5],s=>{ci(s,"cart3",!0),s.lathe(.35,.96,.05,[[.13,0],[.18,.06],[.17,.16],[.06,.25],[.05,.28]],11,I),s.tube([.5,1.05,.05],[.66,1.2,.05],.022,I,5),s.lathe(.72,.96,-.15,[[.12,0],[.14,.18],[.02,.24]],9,I);for(let t=0;t<5;t++)s.lathe(.18+t*.08,.96,.36,[[.026,0],[.032,.09]],6,{col:12087338,rough:.12});s.lathe(1.15,0,-.1,[[.13,0],[.155,.05],[.155,.48],[.09,.6]],9,{col:13186090,rough:.42})}],fruitcart:[1,[.9,.52],s=>{T1(s),[["h_apple",-.84,-.46],["h_orange",-.28,-.46],["h_banana",.28,-.46],["h_banana",-.84,0],["h_apple",-.28,0],["h_orange",.28,0]].forEach(([t,e,i])=>s.heap(e,.71,i,.55,.45,.17,t)),s.box(.86,.71,-.2,.02,.3,.02,I),s.lathe(.7,.9,.3,[[.12,0],[.13,.02]],8,I),Mn(s,0,.7,-.42,1.25,1.5)}],vegcart:[1,[.9,.52],s=>{T1(s),[["h_tomato",-.84,-.46],["h_cauli",-.28,-.46],["h_onion",.28,-.46],["basketveg",-.84,0],["h_potato",-.28,0],["h_tomato",.28,0]].forEach(([t,e,i])=>s.heap(e,.71,i,.55,.45,.14,t)),Mn(s,0,.7,-.42,1.2,1.5,!1)}],flowers:[1,[.8,.4],s=>{s.box(-.75,0,-.35,1.5,.55,.7,{cell:"basket",rough:.9}),s.heap(-.74,.55,-.34,.74,.68,.12,"h_marigold",{rough:.95}),s.heap(0,.55,-.34,.74,.68,.1,"h_marigold",{rough:.95,col:16761048});for(let t of[-.78,.78])s.tube([t,0,-.35],[t,1.95,-.35],.02,q);s.tube([-.78,1.9,-.35],[.78,1.9,-.35],.02,q);for(let t=0;t<9;t++)s.card(-.68+t*.17,1.05+t%2*.12,-.33,.12,.84-t%2*.12,"garland",{kind:Y,rough:.95,col:t%4===2?16765148:16777215},void 0,[.14,.14,0,0]);s.quad([-1,1.95,.55],[1,1.95,.55],[1,2.25,-.5],[-1,2.25,-.5],{kind:Y,rough:.9,tint:1},void 0,[.16,.16,0,0])}],newsstand:[1,[.75,.36],s=>{s.box(-.72,0,-.3,1.44,.75,.6,q),s.quad([-.72,.75,.3],[0,.75,.3],[0,1.02,-.3],[-.72,1.02,-.3],{cell:"news"}),s.quad([0,.75,.3],[.72,.75,.3],[.72,1.02,-.3],[0,1.02,-.3],{cell:"news"}),s.card(-.36,1.1,-.31,.7,.8,"news"),s.card(.36,1.1,-.31,.7,.8,"news");for(let t=0;t<4;t++)s.card(-.5+t*.33,1.35,-.02,.2,.55,"strip"+t,{kind:Y,rough:.35},void 0,[.12,.12,0,0]);for(let t of[-.72,.72])s.tube([t,.7,-.3],[t,2.1,-.3],.02,q);s.quad([-.95,1.95,.5],[.95,1.95,.5],[.95,2.2,-.45],[-.95,2.2,-.45],{kind:Y,rough:.9,tint:1},void 0,[.14,.14,0,0])}],bin:[0,[.24,.24],s=>{s.lathe(0,.08,0,[[.19,0],[.23,.62],[.25,.64]],9,{col:16777215,tint:1,rough:.5},!1),s.lathe(0,.72,0,[[.25,0],[.16,.12],[.03,.15]],9,{col:16777215,tint:1,rough:.5}),s.lathe(0,0,0,[[.12,0],[.12,.08]],6,B)}],drain:[0,null,s=>s.box(-.32,0,-.32,.64,.02,.64,{cell:"drain",rough:.9},null,"ft")],bricks:[0,[.5,.3],s=>{for(let t=0;t<5;t++)for(let e=0;e<4-(t>3)*2;e++)for(let i=0;i<2;i++)s.box(-.48+e*.24+t%2*.03,t*.085,-.24+i*.24,.228,.08,.23,{col:[9851450,8866358,10641738][(e+i+t)%3],rough:.95})}],sand:[0,[.9,.7],s=>E1(s,1.12,.6,11574394,3)],gravel:[0,[.9,.7],s=>E1(s,1.05,.48,10262930,7,1)],citybench:[1,[.85,.28],s=>{for(let t=0;t<4;t++)s.box(-.82,.42,-.2+t*.115,1.64,.03,.09,{cell:"crate",rough:.7});for(let t=0;t<3;t++)s.box(-.82,.56+t*.13,-.25,1.64,.09,.025,{cell:"crate",rough:.7});for(let t of[-.7,.66])s.box(t,0,-.22,.05,.42,.42,B),s.box(t,.42,-.27,.05,.5,.03,B)}],busstop:[1,[2.05,.75],s=>{for(let t of[-1.95,1.95])for(let e of[-.65,.6])s.tube([t,0,e],[t,2.4+(e<0?0:.18),e],.04,{col:2381990,rough:.4},6);s.quad([-2.2,2.62,.95],[2.2,2.62,.95],[2.2,2.4,-.8],[-2.2,2.4,-.8],{col:3108804,rough:.4}),s.box(-2.2,2.5,.93,4.4,.28,.05,{col:1789852},{cell:"sign16",col:16777215,glow:.2}),s.box(-1.9,.42,-.55,3.8,.05,.42,I,null,"fklrtb"),s.quad([-1.9,.75,-.66],[0,.75,-.66],[0,1.75,-.66],[-1.9,1.75,-.66],{cell:"bill1",glow:.2}),s.quad([0,.75,-.66],[1.9,.75,-.66],[1.9,1.75,-.66],[0,1.75,-.66],{cell:"bill0",glow:.2}),s.quad([0,.75,-.68],[-1.9,.75,-.68],[-1.9,1.75,-.68],[0,1.75,-.68],{cell:"wall0"}),s.quad([1.9,.75,-.68],[0,.75,-.68],[0,1.75,-.68],[1.9,1.75,-.68],{cell:"wall2"});for(let t of[-1.5,1.5])s.box(t,0,-.45,.06,.42,.2,B)}],police:[1,[1.05,1.05],s=>{s.lathe(0,0,0,[[1.05,0],[1.05,.22],[.98,.25]],14,{col:15263455,rough:.8});for(let t=0;t<14;t+=2){let e=t/14*6.283,i=(t+1)/14*6.283,n=1.06;s.quad([Math.sin(e)*n,0,Math.cos(e)*n],[Math.sin(i)*n,0,Math.cos(i)*n],[Math.sin(i)*n,.22,Math.cos(i)*n],[Math.sin(e)*n,.22,Math.cos(e)*n],{col:2052003})}Mn(s,0,.25,0,1.35,2.15)}],lamp:[1,[.14,.14],s=>{s.lathe(0,0,0,[[.16,0],[.15,.5],[.085,.55],[.055,7.6]],7,{col:9278360,rough:.45,kind:te});for(let t of[-1,1])s.tube([0,7.4,0],[t*1.5,7.95,0],.035,{col:9278360,rough:.45,kind:te},5),s.box(t*1.5-.28+t*.2,7.9,-.1,.56,.07,.2,{col:6054247,rough:.5},null,"fklrt"),s.quad([t*1.5-.24+t*.2,7.895,-.08],[t*1.5+.24+t*.2,7.895,-.08],[t*1.5+.24+t*.2,7.895,.08],[t*1.5-.24+t*.2,7.895,.08],{col:16774096,glow:.7})}],adpanel:[1,null,s=>{s.box(-.4,2.6,-.07,.8,2.1,.14,{col:14276301},{cell:"up3",glow:.25}),s.quad([.4,2.6,-.07],[-.4,2.6,-.07],[-.4,4.7,-.07],[.4,4.7,-.07],{cell:"up2",glow:.25})}],shrine:[1,[.7,.7],s=>{let t={col:14246443,rough:.8},e={col:15315514,rough:.7};s.box(-.7,0,-.7,1.4,.35,1.4,{col:11680298,rough:.85}),s.box(-.5,.35,-.5,1,.95,.8,t,{col:3806224}),s.box(-.16,.37,.28,.32,.42,.04,{col:14836764,rough:.7}),s.lathe(0,.78,.3,[[.09,0],[.1,.07],[.03,.16]],7,{col:14836764}),s.box(-.6,1.3,-.6,1.2,.08,1.05,e),s.lathe(0,1.38,-.1,[[.62,0],[.52,.3],[.32,.68],[.1,.98],[.12,1.04],[.02,1.2]],6,{col:15262418,rough:.7}),s.tube([0,2.5,-.1],[0,3.6,-.1],.015,I,3),s.quad([0,3.1,-.1],[.55,3.3,-.1],[.02,3.55,-.1],[0,3.55,-.1],{col:14165532,kind:Y,rough:.9},void 0,[0,.6,0,0]);for(let i of[-.35,0,.35])s.tube([i,1.3,.4],[i,1.12,.4],.006,B,3),s.lathe(i,.98,.4,[[.06,0],[.045,.08],[.02,.13]],7,{col:14263361,rough:.22,kind:te});s.card(0,1.02,.46,1,.24,"garland",{kind:Y},[0,1,0,.3]),s.lathe(.45,.35,.5,[[.03,0],[.05,.03]],6,{col:16757575,glow:1})}],tulsi:[0,[.3,.3],s=>{s.box(-.3,0,-.3,.6,.16,.6,{col:15262418,rough:.8}),s.box(-.2,.16,-.2,.4,.5,.4,{col:16777215,tint:1,rough:.8}),s.box(-.26,.66,-.26,.52,.1,.52,{col:15262418,rough:.8}),s.leaves(0,.74,0,.55,.62,"leafA",3,{sway:.12}),s.lathe(0,.4,.21,[[.05,0],[.05,.05]],6,{col:14165532})}],potA:[0,[.2,.2],s=>{hi(s,0,0,.17,.3),s.leaves(0,.24,0,.62,.6,"leafA",3,{sway:.12,tint:.4})}],potB:[0,[.2,.2],s=>{hi(s,0,0,.17,.28),s.leaves(0,.2,0,.6,.52,"leafB",3,{sway:.1})}],potC:[0,[.2,.2],s=>{hi(s,0,0,.17,.3,{col:14275264,rough:.8}),s.leaves(0,.22,0,.62,.58,"leafC",3,{sway:.1})}],potP:[0,[.22,.22],s=>{hi(s,0,0,.2,.34,{col:16777215,tint:1,rough:.6}),s.leaves(0,.28,0,1.15,1.15,"palm",3,{sway:.18})}],pots3:[0,null,s=>{for(let t=0;t<3;t++){let e=-.45+t*.45;s.lathe(e,0,0,[[.09,0],[.13,.2],[.14,.22]],7,bn),s.leaves(e,.17,0,.44,.4,["leafB","leafA","leafC"][t],2,{sway:.12})}}],weed:[0,null,s=>{s.leaves(0,-.04,0,.8,.38,"g_weed",2,{sway:.12,tint:.5})}],grass:[0,null,s=>{s.leaves(0,-.04,0,.85,.36,"g_grass",3,{sway:.16,tint:.5})}],creeper:[1,null,s=>{for(let t=0;t<3;t++)s.quad([-1.2+t*.8,-0+t%2*.3,.04+t*.015],[-.1+t*.8,-0+t%2*.3,.04+t*.015],[-.1+t*.8,2.4+t%2*.4,.05],[-1.2+t*.8,2.4+t%2*.4,.05],{cell:"g_creeper",kind:$t,rough:.75,tint:.4,n:[0,.35,.94]},void 0,[.08,.08,.02,.02])}],bougain:[1,null,s=>{s.tube([0,0,.12],[.1,1.7,.1],.035,{col:6967864,rough:.95},5),s.tube([.1,1.6,.1],[-.7,2.4,.2],.022,{col:6967864},4);let t=(e,i,n,r,a,o,l)=>{let c=Math.cos(o)*r/2,h=Math.sin(o)*r/2;s.quad([e-c,i-a/2,n+h],[e+c,i-a/2,n-h],[e+c,i+a/2,n-h+l],[e-c,i+a/2,n+h+l],{cell:"g_bougain",kind:$t,rough:.8,n:[h*.5,.5,1],tint:.35},void 0,[.16,.16,.05,.05])};[[0,2.3,.25,1.5,1.3,.1,-.1],[-.9,2.1,.22,1.3,1.1,-.25,-.1],[.9,2.15,.24,1.3,1.2,.3,-.12],[-.3,1.6,.35,1.1,1,.5,-.2],[.45,1.65,.38,1.1,1,-.5,-.2],[-1.5,1.75,.2,.9,1,.2,-.05],[1.45,1.7,.2,.9,1.05,-.2,-.05],[0,2.75,.05,1.7,.9,0,-.3]].forEach(e=>t(...e))}],banana:[1,[.25,.25],s=>{[[0,0,2.1],[.42,.2,1.5],[-.3,.32,1.2]].forEach(([e,i,n],r)=>{s.lathe(e,-.05,i,[[.13,0],[.1,n*.6],[.06,n]],7,{col:9083470,rough:.7},!1);let a=r?5:7;for(let o=0;o<a;o++){let l=o/a*6.283+r*1.3+.4*(o*7%3),c=(r?1.35:1.95)*(.8+.2*(o*5%3)),h=.75+.35*(o*3%4)/3,f=Math.cos(l),u=Math.sin(l),d=.24+.03*(o%3),p=[e,n-.05,i],m=null;for(let x=0;x<=4;x++){let g=x/4,v=c*g*.82,w=n-.05+h*c*(g*.75-g*g*.78),M=x===0?.05:d*(x===4?.55:1),S=[e+f*v-u*M,w-.05*(x%2),i+u*v+f*M],b=[e+f*v+u*M,w-.05*(x%2),i+u*v-f*M];m&&s.quad(m[0],m[1],b,S,{cell:"g_banana",kind:$t,rough:.5,n:[f*.25,1,u*.25],tint:.3},[0,1,(x-1)/4,g],[g*.25,g*.25,g*.35,g*.35]),m=[S,b]}}})}],arecapalm:[1,[.2,.2],s=>{s.lathe(0,-.1,0,[[.17,0],[.12,.6],[.095,3.2],[.1,5.9],[.13,6.1],[.1,6.9]],7,{col:10129788,rough:.95},!1);for(let t=0;t<12;t++){let e=t*.5236*1.07,i=2.1,n=.95-.5*(t*5%4)/3,r=Math.cos(e),a=Math.sin(e),o=null;for(let l=0;l<=4;l++){let c=l/4,h=i*c*.9,f=6.85+i*(n*c-c*c*1.05),u=.36,d=[r*h-a*u,f-.12,a*h+r*u],p=[r*h+a*u,f-.12,a*h-r*u];o&&s.quad(o[0],o[1],p,d,{cell:"g_frond",kind:$t,rough:.6,n:[r*.3,1,a*.3],tint:.3},[0,1,(l-1)/4,c],[c*.3,c*.3,c*.45,c*.45]),o=[d,p]}}}],ashoka:[1,[.2,.2],s=>{s.lathe(0,-.1,0,[[.12,0],[.09,1.2]],6,{col:7035717,rough:.95},!1);for(let t=0;t<5;t++){let e=.7+t*1.15,i=1.7-t*.24;s.leaves(0,e,0,i,1.55,"g_ashoka",3,{sway:.03+.03*t,tint:.4})}}],mango:[1,[.22,.22],s=>{s.lathe(0,-.1,0,[[.2,0],[.13,.8],[.12,1.9]],7,{col:6245946,rough:1},!1);for(let[e,i,n]of[[.7,.2,2.6],[-.6,.4,2.5],[.1,-.7,2.7]])s.tube([0,1.6,0],[e,n,i],.05,{col:6245946,rough:1},4);let t=(e,i)=>(Math.sin(e*12.9898+i*78.233)*43758.5453%1+1)%1;for(let e=0;e<22;e++){let i=t(e,1)*6.283,n=t(e,2)*2-1,r=1.25*Math.cbrt(t(e,3)),a=Math.cos(i)*Math.sqrt(1-n*n)*r*1.15,o=2.9+n*r*.85,l=Math.sin(i)*Math.sqrt(1-n*n)*r*1.15,c=1.05+.45*t(e,4),h=t(e,5)*3.14,f=Math.cos(h)*c/2,u=Math.sin(h)*c/2,d=(t(e,6)-.5)*.7;s.quad([a-f,o-c/2,l-u-d],[a+f,o-c/2,l+u-d],[a+f,o+c/2,l+u+d],[a-f,o+c/2,l-u+d],{cell:"g_mango",kind:$t,rough:.7,n:[a,o-2.4,l],tint:.45,col:n<-.2?11053216:16777215},void 0,[.06,.06,.1,.1])}}],neem:[1,[.2,.2],s=>{s.lathe(0,-.1,0,[[.16,0],[.1,1.2],[.09,2.6]],7,{col:7167305,rough:1},!1);let t=(e,i)=>(Math.sin(e*39.346+i*11.135)*43758.5453%1+1)%1;for(let e=0;e<20;e++){let i=t(e,1)*6.283,n=t(e,2)*2-1,r=1.35*Math.cbrt(t(e,3)),a=Math.cos(i)*Math.sqrt(1-n*n)*r*1.2,o=3.7+n*r*.8,l=Math.sin(i)*Math.sqrt(1-n*n)*r*1.2,c=1.5+.5*t(e,4),h=t(e,5)*3.14,f=Math.cos(h)*c/2,u=Math.sin(h)*c/2;s.quad([a-f,o-c*.36,l-u],[a+f,o-c*.36,l+u],[a+f,o+c*.36,l+u],[a-f,o+c*.36,l-u],{cell:"g_neem",kind:$t,rough:.7,n:[a,o-3.1,l],tint:.45,col:n<-.2?11053216:16777215},void 0,[.08,.08,.12,.12])}}],posters:[0,null,s=>s.card(0,1,.03,1.3,1.3,"posters",{rough:.9})],roofbill:[1,null,s=>{for(let t of[-2.4,0,2.4])s.tube([t,0,0],[t,3.6,0],.05,B,4),s.tube([t,0,-1.4],[t,2.6,-.05],.04,B,4);s.quad([3,.9,-.04],[-3,.9,-.04],[-3,3.9,-.04],[3,3.9,-.04],{col:7040626})}],post2:[1,null,s=>{for(let t of[-1.9,1.9])s.tube([t,-.2,-.06],[t,4.9,-.06],.07,{col:7041142,rough:.5},6);s.quad([2.3,2.8,-.05],[-2.3,2.8,-.05],[-2.3,5.1,-.05],[2.3,5.1,-.05],{col:8093314})}],flagpole:[1,null,s=>{s.tube([0,0,0],[0,3.4,0],.025,{col:12167036},4),s.quad([0,2.55,0],[.75,2.85,.05],[.02,3.38,0],[0,3.38,0],{col:16777215,tint:1,kind:Y,rough:.9},void 0,[0,.8,0,0])}],roofline:[1,null,s=>{for(let t of[-2.2,2.2])s.tube([t,0,0],[t,1.75,0],.02,B,4);s.tube([-2.2,1.7,0],[2.2,1.7,0],.006,B,3);for(let t=0;t<7;t++){let e=.8+t%3*.2;s.card(-1.85+t*.62,1.68-e,0,.5,e,"cloth"+(t*3+1)%8,{kind:Y,rough:.95},void 0,[.5,.5,0,0])}}],raildry:[0,null,s=>{for(let t=0;t<4;t++){let e=.62+t%2*.2;s.card(.35+t*.55,1-e,.93,.46,e,"cloth"+(t*5+1)%8,{kind:Y,rough:.95},[0,1,.15,1],[.2,.2,0,0])}}],railpots:[0,null,s=>{for(let t=0;t<3;t++){let e=.4+t*.78;s.lathe(e,0,.7,[[.08,0],[.12,.18],[.13,.2]],7,bn),s.leaves(e,.15,.72,.5,.55,["leafC","leafA","leafB"][t],2,{sway:.12})}}]};[[9182488,["cart1",.7,.93],["steamer",.22,.66],["cart3",.03,.19]],[1328012,["bill3",.56,.95],["sign10",.3,.5],["white",.06,.26]],[1927994,["sign9",.7,.93],["jars",.34,.64],["white",.06,.29]],[5902896,["sign12",.7,.93],["fabric",.08,.65]]].forEach(([s,...t],e)=>C1["aframe"+e]=[0,[.27,.2],i=>{for(let n of[1,-1]){let r=(a,o,l=0)=>[a*n,.05+.92*o,n*(.2-.18*o+l)];i.quad(r(-.27,0),r(.27,0),r(.27,1),r(-.27,1),{col:s,rough:.6});for(let[a,o,l]of t)i.quad(r(-.245,o,.006),r(.245,o,.006),r(.245,l,.006),r(-.245,l,.006),{cell:a,rough:.5})}i.box(-.27,.93,-.03,.54,.05,.06,q)}]);var D6=new F;var _n=3,Zo=`
uniform vec4 lampP,carP[${_n}];uniform vec3 lampD,carD[${_n}];
float back(vec3 p,vec3 n,vec4 P,vec3 D,float eye){if(P.w<.01)return 0.;vec3 l=p-P.xyz;float d=length(l);if(d>150.||d<.3)return 0.;l/=d;
  float a=1.-dot(normalize(p-cameraPosition),l);return P.w*smoothstep(.80,.985,dot(l,D))*smoothstep(.05,.5,-dot(l,n))*exp(-a*eye)*(1.-smoothstep(110.,150.,d))/(1.+d*d*.0009);}
float retro(vec3 p,vec3 n){float s=back(p,n,lampP,lampD,70.);for(int i=0;i<${_n};i++)s+=back(p,n,carP[i],carD[i],45.);return min(s,1.3);}`;var Sn=[{a:"\u092C\u0941\u091F\u0935\u0932",b:"\u0915\u093E\u0920\u092E\u093E\u0921\u094C\u0901",en:"Butwal - Kathmandu",via:["\u0938\u0941\u0928\u0935\u0932","\u092C\u0930\u094D\u0926\u0918\u093E\u091F","\u0928\u093E\u0930\u093E\u092F\u0923\u0917\u0922","\u092E\u0941\u0917\u094D\u0932\u093F\u0928"],by:"coach"},{a:"\u092C\u0941\u091F\u0935\u0932",b:"\u092A\u094B\u0916\u0930\u093E",en:"Butwal - Pokhara",via:["\u092A\u093E\u0932\u094D\u092A\u093E","\u0935\u093E\u0932\u093F\u0919","\u0938\u094D\u092F\u093E\u0919\u094D\u091C\u093E"],by:"coach"},{a:"\u0938\u0941\u0928\u094C\u0932\u0940",b:"\u0915\u093E\u0920\u092E\u093E\u0921\u094C\u0901",en:"Sunauli - Kathmandu",via:["\u092D\u0948\u0930\u0939\u0935\u093E","\u092C\u0941\u091F\u0935\u0932","\u0928\u093E\u0930\u093E\u092F\u0923\u0917\u0922"],by:"coach"},{a:"\u092C\u0941\u091F\u0935\u0932",b:"\u0928\u0947\u092A\u093E\u0932\u0917\u091E\u094D\u091C",en:"Butwal - Nepalgunj",via:["\u091A\u0928\u094D\u0926\u094D\u0930\u094C\u091F\u093E","\u092D\u093E\u0932\u0941\u0935\u093E\u0919","\u0915\u094B\u0939\u0932\u092A\u0941\u0930"],by:"coach"},{a:"\u092C\u0941\u091F\u0935\u0932",b:"\u0928\u093E\u0930\u093E\u092F\u0923\u0917\u0922",en:"Butwal - Narayangadh",via:["\u0938\u0941\u0928\u0935\u0932","\u092C\u0930\u094D\u0926\u0918\u093E\u091F","\u0915\u093E\u0935\u093E\u0938\u094B\u0924\u0940"],by:"bus"},{a:"\u092C\u0941\u091F\u0935\u0932",b:"\u092A\u093E\u0932\u094D\u092A\u093E",en:"Butwal - Palpa",via:["\u0926\u094B\u092D\u093E\u0928","\u0924\u093E\u0928\u0938\u0947\u0928"],by:"bus"},{a:"\u092C\u0941\u091F\u0935\u0932",b:"\u0926\u093E\u0919",en:"Butwal - Dang",via:["\u091A\u0928\u094D\u0926\u094D\u0930\u094C\u091F\u093E","\u0932\u092E\u0939\u0940","\u0918\u094B\u0930\u093E\u0939\u0940"],by:"bus"},{a:"\u092C\u0941\u091F\u0935\u0932",b:"\u0917\u0941\u0932\u094D\u092E\u0940",en:"Butwal - Gulmi",via:["\u092A\u093E\u0932\u094D\u092A\u093E","\u0930\u093F\u0921\u0940","\u0924\u092E\u094D\u0918\u093E\u0938"],by:"bus"},{a:"\u092C\u0941\u091F\u0935\u0932",b:"\u092D\u0948\u0930\u0939\u0935\u093E",en:"Butwal - Bhairahawa",via:["\u092F\u094B\u0917\u0940\u0915\u0941\u091F\u0940","\u092E\u0923\u093F\u0917\u094D\u0930\u093E\u092E","\u0921\u094D\u0930\u093E\u0907\u092D\u0930 \u091F\u094B\u0932"],by:"city"},{a:"\u092C\u0941\u091F\u0935\u0932",b:"\u0932\u0941\u092E\u094D\u092C\u093F\u0928\u0940",en:"Butwal - Lumbini",via:["\u092E\u0923\u093F\u0917\u094D\u0930\u093E\u092E","\u092D\u0948\u0930\u0939\u0935\u093E"],by:"city"},{a:"\u092C\u0941\u091F\u0935\u0932",b:"\u0938\u0941\u0928\u0935\u0932",en:"Butwal - Sunwal",via:["\u092E\u094B\u0924\u0940\u092A\u0941\u0930","\u092D\u0941\u092E\u0939\u0940"],by:"city"},{a:"\u092C\u0941\u091F\u0935\u0932",b:"\u0938\u093E\u0932\u091D\u0923\u094D\u0921\u0940",en:"Butwal - Saljhandi",via:["\u092E\u0941\u0930\u094D\u0917\u093F\u092F\u093E","\u091C\u093F\u0924\u0917\u0922\u0940"],by:"city"},{a:"\u092C\u0938\u092A\u093E\u0930\u094D\u0915",b:"\u092E\u093F\u0932\u0928\u091A\u094B\u0915",en:"Bus Park - Milanchok",via:["\u091F\u094D\u0930\u093E\u092B\u093F\u0915\u091A\u094B\u0915","\u0939\u0938\u094D\u092A\u093F\u091F\u0932\u0932\u093E\u0907\u0928"],by:"town"},{a:"\u092C\u0938\u092A\u093E\u0930\u094D\u0915",b:"\u0926\u0947\u0935\u0940\u0928\u0917\u0930",en:"Bus Park - Devinagar",via:["\u0930\u093E\u091C\u092E\u093E\u0930\u094D\u0917\u091A\u094C\u0930\u093E\u0939\u093E"],by:"town"},{a:"\u092C\u0941\u091F\u0935\u0932",b:"\u0915\u093E\u0920\u092E\u093E\u0921\u094C\u0901",en:"Butwal - Kathmandu night",via:["\u0930\u093E\u0924\u094D\u0930\u0940 \u0938\u0947\u0935\u093E"],by:"coach"},{a:"\u0930\u093F\u091C\u0930\u094D\u092D",b:"",en:"Reserved",via:[],by:"any"}];var P1={school:"\u0935\u093F\u0926\u094D\u092F\u093E\u0932\u092F \u092C\u0938",schoolE:"SCHOOL BUS",amb:"AMBULANCE",ambN:"\u090F\u092E\u094D\u092C\u0941\u0932\u0947\u0928\u094D\u0938",pol:"\u092A\u094D\u0930\u0939\u0930\u0940",polE:"POLICE",elec:"ELECTRIC",elecN:"\u0935\u093F\u0926\u094D\u092F\u0941\u0924\u0940\u092F",taxi:"TAXI",taxiN:"\u091F\u094D\u092F\u093E\u0915\u094D\u0938\u0940",tour:"TOURIST",nosmoke:"\u0927\u0941\u092E\u094D\u0930\u092A\u093E\u0928 \u0928\u093F\u0937\u0947\u0927",stop:"STOP",care:"\u092C\u093E\u0932\u092C\u093E\u0932\u093F\u0915\u093E \u091B\u0928\u094D",emer:"\u0906\u0915\u0938\u094D\u092E\u093F\u0915 \u0922\u094B\u0915\u093E",power:"POWER"};var Ot=64,jo=4,Ko=new Uint8Array(Ot*Ot*4),O6=new Float32Array(Ot*Ot*3),En=new At(Ko,Ot,Ot);En.minFilter=En.magFilter=Ft;var Jo={slT:{value:En},slO:{value:new gt(0,0,1/(Ot*jo),0)},slN:{value:0}},Tn=`uniform sampler2D slT;uniform vec4 slO;uniform float slN;vec3 streetLight(vec3 p){vec2 q=(p.xz-slO.xy)*slO.z;return slO.w>0.&&max(abs(q.x),abs(q.y))<.49?textureLod(slT,q+.5,0.).rgb*slO.w:vec3(0.);}
// a body also gets the sky and what the town throws back
vec3 bodyLight(vec3 p){return streetLight(p)*.72+slN*vec3(.095,.108,.140);}
`;var I1={Maruti800:{warm:.9,pow:.8,x:[1.35,1.4],f:[["L",32.7,51,55.4,51,55.4,66.8,32.7,66.8],["B",56.2,50.5,63.1,50.5,63.1,67,56.2,67]],r:[["B",47,68.1,60.3,68.1,60.3,76.7,47,76.7],["T",47,59.5,60.3,59.5,60.3,67.2,47,67.2],["R",47,54.4,60.3,54.4,60.3,58.8,47,58.8],["T",47,50,60.3,50,60.3,53.9,47,53.9]]},WagonR:{warm:.6,x:[1.3,1.3],f:[["L",[47.4,66.9,7,7]],["H",[51.6,77.6,4.7,2.9]],["B",52.1,82.4,57,84.9,63.4,83.4,61.3,79.4,56.6,80]],r:[["T",52,148.8,58.7,148.8,61.5,141,64.5,129,65.7,118,65.7,107,50.9,107,51.6,120,51.6,130,50.9,140],["B",51,98.9,65.7,98.9,65.7,106.3,51,106.3],["R",51.2,98,65.6,98,69.3,91,53.8,91],["T",54,90.3,69.4,90.3,68.3,80,65.5,75.5,64,72.5,57.8,72.5,55,76,54,81]]},Swift:{warm:.5,x:[1.4,1.45],f:[["L",[54.1,70.6,5.7,5.7]],["H",[58.2,79.2,4,2.8]],["B",65.6,76.6,73.8,84.6,76.8,84.6,76.4,82,67.3,76]],r:[["T",56.1,94.8,61.2,97.1,67.9,96.9,80.2,93.9,81.7,90,81.2,78.8,56.1,78.8],["R",58.7,68.5,70,68.5,70.6,78,58.7,78],["B",71.7,78,73.6,78,72,68.6,69.6,68.6],["T",74.4,78,80.5,78,75.5,68.6,73,68.6],["T",56.1,67.9,75.4,67.9,70,61.5,61.8,58,56.8,60.8]]},Scorpio:{warm:.4,x:[1.8,1.85],f:[["L",[54.4,92.5,6.2,6.2]],["H",[66.9,93.5,5,5]],["B",73.3,87,76.9,87,76.9,100.7,73.3,100.7],["P",50.4,84.6,75,87.2,75,85.4,50.4,82.6]],r:[["T",61,160,74.2,160.6,75.3,147,73,145.4,63,145.4],["T",62.5,139,64,141,75.5,141,77.2,126,75,124,65,124],["B",64.7,111,78,111,78,120.4,64.7,120.4],["R",64.7,98.2,78,98.2,78,108.4,64.7,108.4],["T",64.5,81.5,78.2,81.5,78.2,95.5,64.5,95.5]]},Innova:{warm:.5,x:[1.57,1.77],f:[["P",58,66.8,63,78.3,83.1,78.3,82.6,65,59.8,65],["L",[69.2,71.5,5.1,5.5]],["B",63.6,78.9,67.9,83,80.9,85.1,83.4,81.2,83.4,78.5]],r:[["T",62.8,103,80.2,103,82.5,98,82.9,74,63,74],["R",66.4,82.3,77.8,82.3,77.8,93.2,66.4,93.2],["B",78.2,82.5,82.7,82.5,82.7,93.2,78.2,93.2]]},AutoRickshaw:{warm:1,pow:.6,paint:.85,x:[1.22,1.1],f:[["L",[0,55.4,7.6,7.1]],["B",40.3,84,57,84,57,93,40.3,93]],r:[["T",33.6,64,43.3,64,43.3,73,33.6,73],["B",33.6,57,43.3,57,43.3,63.5,33.6,63.5]]},TukTuk:{warm:1,pow:.6,x:[.85,1.05],f:[["L",[35.5,74.8,5.9,6.4]],["B",49.3,81.2,52.2,81.2,52.4,73.8,49.8,73.8]],r:[["B",34,68,41,68,40.6,74.6,34,74.6],["T",33.6,54.8,41.6,54.8,41.6,67.4,33.6,67.4],["T",[36.6,47.3,3,3]]]},IndianBus:{warm:.95,pow:.9,x:[5.2,5.2],f:[["H",[58.5,90.4,7.2,7.2]],["L",[79.9,90.4,10.9,10.9]],["B",96.7,84,103.3,84,103.3,96.7,96.7,96.7]],r:[["R",[98,191,4.9,4.9]],["B",[98,176.3,5,5]],["T",[98,161.8,5,5]]]},CoachA:{warm:.1,pow:1.1,x:[5.4,5.5],f:[["H",[73.4,87.8,4.7,4.7]],["L",[89.5,93.4,7,7]],["P",[105,101.3,3.9,3.9]],["B",106.6,109.8,110.3,110.2,112.8,107.7,112.2,106.2,106.6,106.6],["P",83.5,51.6,98.9,52,107,55.2,107,52.5,98.9,48.4,83.5,48.4]],r:[["T",102,175,109.5,178.8,109.5,173.8,102,168.9],["B",101.5,165,109.2,168.8,109.2,163.7,101.3,158.9],["T",101,154.9,108.7,158.7,108.7,153.7,101,148.8],["T",100.7,144.8,108.5,148.6,108.5,143.6,100.7,138.7],["T",100.6,134.8,108.4,138.6,108.4,133.6,100.6,128.7],["T",100.6,124.8,108.4,128.6,108.4,123.6,100.6,118.7],["T",100.7,114.7,108.6,118.5,108.6,113.5,100.7,108.6],["R",101,104.6,109,108.4,109,103.4,101,98.5],["T",101.5,94.6,109.4,98.4,109.4,93.4,101.5,88.5],["T",102,84.5,109.8,88.3,109.8,83.3,102,78.4]]},Tata2515:{warm:1,pow:1.1,lift:1.3,paint:.6,x:[3.6,2.95],f:[["L",79.4,97.6,99.6,97.6,99.6,113.4,79.4,113.4],["B",99.9,97.6,102.8,97.6,102.8,113.4,99.9,113.4]],r:[["R",71.6,86.2,83.2,86.2,83.2,101.6,71.6,101.6],["T",85,86.2,99.8,86.2,99.8,101.6,85,101.6],["B",101.2,86.2,113.6,86.2,113.6,101.6,101.2,101.6]]},Compact:{warm:.35,x:[.95,1.2],f:[["P",31.2,55,35.8,59.9,52.4,74.2,62.6,81.7,63.8,78.3,62,71.8,56.6,64,50.7,58.7,43.5,55.7],["L",[50,66.8,5.2,5.2]],["B",[55.7,72.2,3.8,3.8]]],r:[["T",56.4,86.8,58.4,92,62,94.6,65.3,93.3,66.8,87,66.4,70,64.4,67.2,59.6,68.3,56.5,74.3],["B",58,74.3,66.7,74.3,66.7,86.5,58,86.5],["R",58.4,69.7,66.5,69.7,66.5,73,58.4,73]]},Hatch:{warm:.3,x:[1.15,1.35],f:[["P",37.9,67.9,41.1,77.1,51.3,82.9,66.2,86.9,69.7,79.5,68.9,70.6,51.3,68.8],["L",[48,77,7.4,7.2]],["H",[63.2,78.9,4.8,6.2]],["B",66.2,87.3,68.2,88.1,71.5,84.3,73.1,79.5,72.1,73.6,68.9,70.6,70.1,78.9]],r:[["T",29.4,96,32.2,99.3,68.9,99.3,70.9,95.5,73.3,84.4,34.6,84.4,29.4,89.5],["R",33.6,95.7,55.8,95.7,55.8,91.3,34.5,91.3],["B",56.3,95.7,67.4,95.7,66.8,91.3,56.3,91.3]]},Hatch80:{warm:.95,pow:.75,x:[1.4,1.45],f:[["L",46,69.5,63.4,69.5,63.4,57.1,43.5,57.1],["B",63.8,69.5,68.3,69.5,69.7,57.1,63.8,57.1],["B",59,43,66.5,43,66.5,36.8,58.5,36.8]],r:[["B",52.2,78.5,60,78.7,61.2,70.4,53.9,70.4],["R",53.9,69.9,61.3,69.9,62.6,53.9,54.6,53.9],["T",60.1,78.7,71.4,76.7,73.4,70,74.4,53.9,62.7,53.9,61.4,69.9]]},Sedan:{warm:.55,x:[1.35,1.55],f:[["P",37,62.5,40.4,72.9,47,77,65.1,78.3,65.1,62.5],["L",[45,70.1,4.7,6]],["H",[58.8,70.1,3.8,5.6]],["B",65.7,78.3,71.7,78.3,72.7,74.1,72.1,62.5,65.1,62.5],["P",[67.3,46.9,2.3,3.3]]],r:[["B",41.6,75.8,43.1,80.2,47.6,82.5,66,82.8,67.5,75,41.5,75.2],["R",41,74.3,48,74.3,47.8,63.4,39.3,63.4],["T",48.1,74.5,67.4,74.5,68.5,63.4,47.9,63.4]]},Wagon:{warm:.6,x:[1.35,1.5],f:[["P",36.7,63.6,40.4,74,46.6,78.4,64.5,79.6,64.4,63.6],["L",[44.7,71.4,4.6,6]],["H",[58,71.4,3.7,5.6]],["B",65,79.6,70.3,79.6,71.8,74.6,70.9,63.6,64.6,63.6],["P",[66.5,47.5,2.4,3.3]]],r:[["R",54.1,86.4,62.4,86.4,62,76.4,54.1,76.4],["B",62.7,86.4,66.9,86.4,68.2,76.4,62.3,76.4],["T",54.2,76,68.3,76,70,64.3,54.6,64.3]]},VanHire:{warm:.75,x:[1.55,1.75],f:[["P",56.4,74.1,61.2,86.8,80.8,86.8,80.3,72.1,58.1,72.1],["L",[67.2,79.3,5,6.1]],["B",61.8,87.5,66,92.1,78.6,94.4,81,90.1,81,87.1]],r:[["T",61,114.3,77.9,114.3,80.2,108.7,80.6,82.1,61.2,82.1],["R",64.5,91.3,75.6,91.3,75.6,103.4,64.5,103.4],["B",76,91.5,80.4,91.5,80.4,103.4,76,103.4]]},PickupD:{warm:.6,x:[1.95,2.1],f:[["P",56.2,108,75.4,108,75.2,80.6,57.5,80.6,55.7,82.8],["H",[65.7,104,6.2,4.4]],["L",[67,88.9,8.3,8.2]],["B",75.7,108,78.4,108,79,80.6,75.5,80.6]],r:[["T",67.2,117.2,76.9,117.2,77.8,111.4,78.5,82.4,67.2,82.1],["R",67.3,102,73.8,102,73.8,111.2,67.3,111.2],["B",74.1,102,77.7,102,77.7,111.2,74.1,111.2]]},Suv:{warm:.5,x:[1.65,1.8],f:[["P",60.7,95.1,73.7,95.1,73.7,103.3,60.7,103.3],["P",60.2,82.2,73.7,82.2,73.7,90.4,60.2,90.4],["H",[64.3,99.3,3.8,3.8]],["H",[72,99.3,2,3]],["L",[63.9,86.7,4,3.7]],["L",[71.7,86.7,2,3]],["B",74,95.4,76.8,95.4,76.8,103,74,103],["B",74,82.4,76.8,82.4,76.8,90.4,74,90.4]],r:[["T",69.7,109.5,76.8,109.5,76.8,114.2,69.7,114.2],["B",70.1,101.8,77.6,101.8,77.6,107.4,70.1,107.4],["R",70.2,92.1,78,92.1,78,99.2,70.2,99.2],["T",70.1,82.4,77.9,82.4,77.9,89.7,70.1,89.7]]},Jeep:{warm:1,pow:.7,x:[1.3,1.35],f:[["L",[50.3,96.5,8.9,10.5]],["B",39.9,78.8,57.6,78.8,58.9,76.7,58.5,72.2,40.4,72.2]],r:[["T",[59.2,104.4,5.2,6.1]],["R",[59.1,86.6,4.8,5.8]],["B",[59.1,86.6,4.8,5.8],-1]]},Coach:{warm:.25,pow:1,x:[5.4,5.5],f:[["H",[71.2,96.5,5.3,5.3]],["L",[87.9,102.7,6,6]],["B",[102.4,107.5,4.3,4.5]],["P",62,89.8,87,96,98,99.7,110.5,105.4,110.5,103.8,98,98,87,94.2,62,88.2],["P",[81.4,56.1,4.9,4.9]]],r:[["R",99.3,194.9,111.5,194.9,111.5,212.8,99.3,212.8],["T",99.3,145,111.5,145,111.5,191.8,99.3,191.8],["B",99.3,116,111.5,116,111.5,141.8,99.3,141.8]]},Pulsar135:{warm:.7,pow:.7,paint:1,two:1,x:[.5,.6],f:[["P",0,93.5,6.9,94,13.8,96,13,88.2,10.3,81.3,3.3,77.9,0,77.4],["L",[0,85.8,7.8,6.4]],["B",18.6,89.5,19.2,91.2,21.5,91.3,23.5,90.4,24.8,89,23.5,88,21.5,87.5,19.2,87.6]],r:[["T",0,100,5.5,100,6.7,99,8,96,3.7,97.8,0,99],["T",0,78.7,4.2,78.7,4.2,75.7,0,75.7],["B",10.1,89.3,10.6,90.9,12.8,91,14.8,90.5,16.2,89.3,14.8,88.2,12.8,87.7,10.6,87.8]]},TVS_Apache:{warm:.6,pow:.7,two:1,x:[.45,.55],f:[["L",[0,77.4,5.4,5.2]],["P",.9,85.4,13.2,92.2,10.3,85.7,3.6,82.7],["B",17,90.3,23.5,91,23.8,89,17.4,87.5]],r:[["T",0,87.8,9.7,87.2,11.1,86.6,12,85.2,10.8,82.8,10.1,84.1,9,85.6,5.6,84.6,0,84],["B",17,79.1,23.4,79.9,23.9,77.8,17.4,76.3]]},FZ16:{warm:.6,pow:.7,two:1,x:[.35,.6],f:[["L",0,87.7,1.3,87.7,5,90.2,6.2,90.2,7.8,87.7,8,85,6.7,78.4,3.7,75,2.5,74.1,0,74.1],["B",12.1,80.6,12.9,82.7,15,82.8,18.7,81.7,18.8,79.3,13.3,78.3]],r:[["T",0,75.3,3.2,75.3,4,74.3,4,72.1,2.7,70.6,0,70.6],["B",8.9,71.6,10.3,73.5,15.3,72.6,15.7,71.3,9.8,69.5]]},RX100:{warm:1,pow:.6,two:1,x:[.4,.6],f:[["L",[0,92.3,9.3,9.1]],["B",[17.6,92.1,3.6,3.7]]],r:[["T",0,82.4,7.4,82.4,7.4,73.9,0,73.9],["B",[15.4,78.2,3.3,3.3]]]},scooter:{warm:.85,pow:.6,two:1,x:[.3,.4],f:[["L",[0,82,5.9,6.3]],["B",[14.7,62.2,2.6,2.7]]],r:[["T",0,56.5,1.7,56.1,3.5,52.7,3.7,48.6,0,48.6],["B",[12.7,50.2,2.1,2.2]]]},Tipper:{warm:.5,pow:1,x:[3.7,3.7],f:[["L",[86,70,6.2,6.2]],["H",[101,70,5.2,5.2]],["B",108.4,59.5,114,59.5,114,80,108.4,80]],r:[["R",61,78,78.3,78,78.3,93.5,61,93.5],["T",80.3,78,98.2,78,98.2,93.5,80.3,93.5],["B",100,78,117.5,78,117.5,93.5,100,93.5]]},Tractor:{warm:.9,pow:.7,x:[1.48,1.55],f:[["L",[14,112,6.4,6.6]],["B",25.7,107,36.8,107,36.8,113.8,25.7,113.8]],r:[["T",64.8,118,74.2,118,74.2,127.6,64.8,127.6],["B",75.2,118,84.6,118,84.6,127.6,75.2,127.6]]},Trolley:{warm:.7,pow:.7,x:[1.7,1.72],f:[],r:[["R",52,79.3,61.7,79.3,61.7,88.6,52,88.6],["T",62.5,79.3,72.4,79.3,72.4,88.6,62.5,88.6],["B",73.6,79.3,83.4,79.3,83.4,88.6,73.6,88.6]]},Scooter2:{warm:.1,pow:.6,x:[.5,.85],f:[["L",1,61.8,9.5,64.8,14,72,5,69.2,1,67],["P",0,92.8,12,92.8,18.5,96.7,11,94.6,0,94.1],["B",17,78,18.5,75,18.5,69.5,15.5,66.3,15,70,15.5,75]],r:[["T",0,63,9.4,65.3,11,72,0,72],["B",10.2,66.2,15,70,14.5,71.8,11.6,72]]},MidiBus:{warm:.7,pow:.9,x:[3.46,3.45],f:[["L",[67,95,6.4,6.4]],["H",[81.7,95,6,6]],["B",60,113.8,88.6,113.8,88.6,121.2,60,121.2]],r:[["B",74,102.4,88.4,102.4,88.4,112.6,74,112.6],["T",74,91.4,88.4,91.4,88.4,101.6,74,101.6],["T",74,79.8,88.4,79.8,88.4,90,74,90],["R",74,69.5,88.4,69.5,88.4,78.6,74,78.6]]},ERick:{warm:.3,pow:.6,x:[1.1,1.65],f:[["L",[0,101,8.6,9.3]],["B",[45.8,81.7,5,5]]],r:[["T",40.6,63.6,53,63.6,53,74.6,40.6,74.6],["B",40.6,56.2,53,56.2,53,62,40.6,62],["R",42,52.4,52,52.4,52,55.1,42,55.1],["T",[28.6,63,5,5]]]},ERick3:{warm:.6,pow:.6,x:[1.02,1.32],f:[["L",[0,80.5,9.4,9.6]],["B",[32,80.6,4.6,4.6]]],r:[["B",28.4,44.4,40.6,44.4,40.6,50.1,28.4,50.1],["T",28.4,33.6,40.6,33.6,40.6,43.3,28.4,43.3]]},ERick2:{warm:.3,pow:.6,x:[1.1,1.65],f:[["L",[0,101,8.6,9.3]],["B",[45.8,81.7,5,5]]],r:[["T",40.6,63.6,53,63.6,53,74.6,40.6,74.6],["B",40.6,56.2,53,56.2,53,62,40.6,62],["R",42,52.4,52,52.4,52,55.1,42,55.1],["T",[28.6,63,5,5]]]},ELoadOpen:{warm:.3,pow:.6,x:[1.1,1.65],f:[["L",[0,101,8.6,9.3]],["B",[45.8,81.7,5,5]]],r:[["T",40.6,63.6,53,63.6,53,74.6,40.6,74.6],["B",40.6,56.2,53,56.2,53,62,40.6,62],["R",42,52.4,52,52.4,52,55.1,42,55.1],["T",[28.6,63,5,5]]]},ELoadBox:{warm:.3,pow:.6,x:[1.1,1.65],f:[["L",[0,101,8.6,9.3]],["B",[45.8,81.7,5,5]]],r:[["T",40.6,63.6,53,63.6,53,74.6,40.6,74.6],["B",40.6,56.2,53,56.2,53,62,40.6,62],["R",42,52.4,52,52.4,52,55.1,42,55.1],["T",[28.6,63,5,5]]]},ELoadCage:{warm:.3,pow:.6,x:[1.1,1.65],f:[["L",[0,101,8.6,9.3]],["B",[45.8,81.7,5,5]]],r:[["T",40.6,63.6,53,63.6,53,74.6,40.6,74.6],["B",40.6,56.2,53,56.2,53,62,40.6,62],["R",42,52.4,52,52.4,52,55.1,42,55.1],["T",[28.6,63,5,5]]]},ELoadTarp:{warm:.3,pow:.6,x:[1.1,1.65],f:[["L",[0,101,8.6,9.3]],["B",[45.8,81.7,5,5]]],r:[["T",40.6,63.6,53,63.6,53,74.6,40.6,74.6],["B",40.6,56.2,53,56.2,53,62,40.6,62],["R",42,52.4,52,52.4,52,55.1,42,55.1],["T",[28.6,63,5,5]]]},SchoolBus:{warm:.75,pow:1.1,x:[3.38,3.85],f:[["L",70.8,94,73,87.9,75.5,85.8,81.9,84.7,89.1,90.8,89.1,97.3,84.9,102.2,78.6,103.4,73,100.1],["H",51.5,91.5,54.8,87.5,59.9,86.6,64.3,89.2,66.1,94,62.3,100.5,57.3,101.4,54.8,100.5,51.5,96.6],["B",106.7,107.5,108.7,106.5,109.7,107.5,109.7,112.5,107.7,113.5,106.7,112.5]],r:[["T",85.9,101.5,87.4,100,98.3,100,99.7,101.5,99.7,114.5,98.3,116,87.4,116,85.9,114.5],["R",85.9,118.5,87.4,117,98.3,117,99.6,117.7,99.6,126.3,98.3,127,87.4,127,85.9,125.5],["B",85.9,87.5,87.4,86,98.3,86,99.7,87.5,99.7,97.5,98.3,99,87.4,99,85.9,97.5]]},EMicro:{warm:.1,pow:.9,x:[2.46,2.28],f:[["L",54.7,71,55.7,68.5,58,67.1,60.7,67.6,62.4,69.7,62.3,72.4,60.6,74.5,57.9,75,54.9,72.4],["H",66.6,71.1,67.5,68.5,69.8,67.1,72.4,67.6,74.1,69.7,74.3,71.1,72.3,74.5,69.7,75,67.4,73.6],["B",57.8,59,80.4,59.4,79.8,61,57.8,61]],r:[["T",76,80,87.5,80,88,122,75,124],["B",76,85.5,77.5,84,85,84,86.5,85.5,86.5,91.5,85,93,77.5,93,76,91.5]]},BusLong:{warm:.95,pow:1.1,x:[5.29,4.54],f:[["L",44,63,70,63,70,80,44,80],["H",76,63,102,63,102,80,76,80],["B",85,88,105,88,105,95,85,95]],r:[["T",100,85,115,85,115,150,100,150],["R",102,88,113,88,113,98,102,98]]},TruckNose:{warm:1,pow:1.1,x:[3.5,3.74],f:[["L",[79,105,11.5,11.5]],["B",45,125,49,125,49,130,45,130]],r:[["T",87,115,90,112,102,112,104.6,113.5,105,119,103.5,121.6,102,122,90,122,87.4,120.5],["T",76,102.5,77,101.5,105,101.5,105.9,102,106,105.5,105,106.5,77,106.5,76.1,106],["B",71,115,72.5,112.4,78,112,80.6,113.5,81,119,79.5,121.6,74,122,71.4,120.5,71,119]]},HighAmbulance:{warm:.75,pow:.9,x:[2.2,2.56],f:[["L",44.4,78.4,76.9,78.4,77.1,91.3,76.7,91.8,44.6,91.6],["B",48,70,76,70,76,75,48,75]],r:[["T",68,58,83,58,83,100,70.9,100.1,68,100],["R",70,60,82,60,82,66,70,66]]},JeepLong:{warm:.95,pow:.9,x:[1.93,1.92],f:[["L",50.4,80.4,50.6,80.1,76.2,80.4,76.6,94.3,57.1,94.8,50.6,94.8],["B",52,72,74,72,74,77,52,77]],r:[["T",70,74,83,74,83,106,70,106],["R",71,76,82,76,82,83,71,83]]},Micro2:{warm:.95,pow:.9,x:[2.2,2.22],f:[["L",44.4,78.4,76.8,78.1,77.2,78.6,76.9,91.5,44.6,91.6],["B",48,70,76,70,76,75,48,75]],r:[["T",68,58,83,58,83,100,68,100],["R",70,60,82,60,82,66,70,66]]},PickupS:{warm:.95,pow:.9,x:[2.39,2.42],f:[["L",50.6,80.1,76.1,80.4,76.6,94.3,76.2,94.6,57.1,94.8,50.6,94.8],["B",52,72,74,72,74,77,52,77]],r:[["T",76,95,77,93.3,82,93,84,95,84,117,83,118.7,78,119,76.3,118,76,117],["B",76,86,77,84.3,82,84,83.7,85,84,90,83,91.7,78,92,76.3,91,76,90]]},Hatch2:{warm:.1,pow:.9,x:[1.3,1.27],f:[["L",33.6,84.8,68.4,84.9,72.3,91.7,69.5,95.4,60.5,95.8,38.1,87.7]],r:[["T",48.9,85.2,53.8,80.4,66.4,80.4,70.3,82.9,70.6,99.4,67.7,102.8,54.4,102.9,50.2,99.4],["T",53.9,43.7,55,41.4,63.6,41.4,64.7,43.7]]}};var Qo=Object.keys(I1),q6=Qo.length;var An="float lampF_=0.,fadeF_=fade;if(fade>1.5){lampF_=floor(fade-2.);fadeF_=min(1.,fract(fade)/.98+.002);}";var X6=new _;var t0=s=>[1,3,5].map(t=>{let e=parseInt(s.slice(t,t+2),16)/255;return e<=.04045?e/12.92:((e+.055)/1.055)**2.4}),Me=["#f4f3ee","#141416","#c4161c","#ee6a10","#f5c21a","#0f8a4b","#0e9c97","#3aa0dc","#1551a8","#10255c","#5a2a8c","#e2347e","#f3e4c0","#b9bdc2","#6e1420","#54585c"].map(t0),z1=["white","black","red","orange","yellow","green","teal","sky","blue","navy","purple","pink","cream","silver","maroon","grey"],e0=Object.keys(P1),It={name:[0,0,512,64,2,16,0,1],led:[1024,0,512,64,2,16,1,2],board:[1024,0,512,64,2,16,1,3],slogan:[0,512,512,64,2,16,2,1],art:[0,1024,256,256,4,7,2,0],win:[1024,1024,256,256,4,4,2,4],cloth:[1024,1280,256,256,4,3,2,4],sticker:[0,1536,128,128,8,16,2,0],load:[1024,1536,256,256,4,4,3,4],sand:[1280,1536,256,256,1,1,3,4],hay:[1536,1536,256,256,1,1,3,4],box:[1792,1536,256,256,1,1,3,4],brick:[1024,1536,256,256,1,1,3,4],tail:[0,1792,512,256,4,4,2,0],tarp:[1024,1280,256,256,1,1,3,4],seat:[1280,1280,256,256,1,1,3,4],check:[1536,1280,256,256,1,1,3,4],marks:[1792,1280,256,256,1,1,3,0],nep:[768,1280,128,128,2,3,2,0],learn:[896,1408,128,128,1,1,3,0]};e0.forEach((s,t)=>It[s]=[1024+t%4*256,512+(t>>2)*64,256,64,1,1,3,1]);var i0={panel:[1024,768,256,192,4,4,2,4],band:[1024,960,256,64,2,2,2,4],panel2:[1024,768,256,192,4,4,2,4],band2:[1024,960,256,64,2,2,2,4],gril:[1536,960,128,64,1,1,3,4],lens:[1664,960,128,64,1,1,3,4],louv:[1792,960,256,64,1,1,3,4],eye:[0,1024,256,256,1,1,3,0],horn:[512,576,512,64,1,1,3,1]};Object.assign(It,i0);var Rn=Object.keys(It);var i8={sheet:{value:null},pal:{value:Me.map(s=>new _(...s))},slA:{value:Rn.map(s=>new gt(It[s][0]/2048,It[s][1]/2048,It[s][2]/2048,It[s][3]/2048))},slB:{value:Rn.map(s=>new gt(...It[s].slice(4)))},nite:{value:0},cars:{value:null}},L1=Rn.length,n8=`attribute vec4 PCOL,PVT;
#ifdef SOLO
uniform vec4 uPt,uVa;uniform vec3 uDim;const float fade=1.;
#else
attribute vec4 paint,va;attribute float fade;attribute vec2 wh;flat varying vec4 vLm;varying vec3 vSl;
${Tn}
#endif
uniform vec3 pal[16];uniform vec4 slA[${L1}],slB[${L1}];varying float vF;varying vec4 vC;varying vec3 vT,vPt,vP3,vN3;varying vec2 vU,vLv;flat varying vec4 vS,vI;flat varying vec3 vB,vD;flat varying float vMis;
`,s8=`
#ifdef SOLO
vec4 pt=uPt,vv=uVa;float rq=floor(_crm.a*255.+.5),op=_vt.z;vC=vec4(_crm.rgb,_vt.y/255.);vT=vec3(_vt.x,floor(rq/16.)*17.,mod(rq,16.)*17.);vLv=vec2(position.x/uDim.x+.5,position.y/uDim.y);
#else
vec4 pt=paint,vv=va;float op=vt.w;if(wh.y>0.){float a=pt.w/wh.y,cc=cos(a),ss=sin(a);vec2 q=position.xy-wh;transformed.xy=wh+vec2(q.x*cc+q.y*ss,q.y*cc-q.x*ss);}vC=vcol;vT=vt.xyz;vLv=vec2(wh.x,-wh.y);
#endif
float bits=vv.w;if(op>.5&&mod(floor(bits/exp2(op)),2.)<.5)transformed=vec3(0.);
#ifdef SOLO
if(abs(_vt.y-243.)<.5)transformed+=normalize(normal)*.02;
#else
if(abs(vcol.a*255.-243.)<.5)transformed+=normalize(normal)*.02;   // lettering stands clear of the simpler panes
#endif

#ifdef SOLO
vF=1.;
#else
${An}vF=fadeF_;vSl=bodyLight((modelMatrix*instanceMatrix*vec4(position,1.)).xyz);vLm=vec4(normalize((modelViewMatrix*instanceMatrix*vec4(1.,0.,0.,0.)).xyz),op>.5?0.:lampF_);   // garlands, tape and stickers do not shine
#endif
vPt=pt.rgb;vU=uv;vP3=position;vN3=normal;vMis=mod(floor(vv.w/65536.),4.);float pk=vv.z;vB=pal[int(mod(pk,16.))];vD=pal[int(mod(floor(pk/16.),16.))];vI=vec4(-1.,mod(floor(pk/256.),8.),vv.y,vv.x);
#if !defined(SOLO)&&defined(USE_INSTANCING)
if(abs(vcol.a*255.-230.)<.5){mat4 mw=modelMatrix*instanceMatrix;vB=((cameraPosition-mw[3].xyz)*mat3(mw))/dot(mw[0].xyz,mw[0].xyz);vD=vec3(mod(floor(vv.w/262144.),4.),0.,0.);}   // glass: where the eye is, who is in
#endif
vS=vec4(0.);
int si=int(vT.x+.5)-200;if(si>=0){vec4 A=slA[si],Q=slB[si];float k=Q.z<.5?mod(floor(pk/32768.),16.):Q.z<1.5?mod(floor(pk/2048.),16.):Q.z<2.5?floor(fract(vv.y*(7.31+float(si)*1.37))*Q.y):0.;k=min(k,Q.y-1.);vS=vec4(A.x+A.z*mod(k,Q.x),A.y+A.w*floor(k/Q.x),A.zw);vI.x=Q.w;}`;var D1=s=>s.b+16*s.c+256*s.d+2048*s.route+32768*s.name;var n0=[[.005,.179,.214],[.05,.15,.42],[.42,.035,.02],[.02,.2,.06],[.55,.2,.02],[.16,.02,.1]],s0=s=>[1,3,5].map(t=>{let e=parseInt(s.slice(t,t+2),16)/255;return e<=.04045?e/12.92:((e+.055)/1.055)**2.4}),ct={garland:1,loadA:2,loadB:3,curtain:4,flaps:5,skirt:6,sticker:7,horns:8,rack:9,board:10,x1:11,x2:12,x3:13,x4:14,x5:15},kn=s=>{let t=(Math.imul(s|0,2654435761)^1540483477)>>>0;return()=>{t=t+1831565813>>>0;let e=Math.imul(t^t>>>15,1|t);return e=e+Math.imul(e^e>>>7,61|e)^e,((e^e>>>14)>>>0)/4294967296}},ui=(s,t)=>{let e=0;for(let n of t)e+=n[1];let i=s()*e;for(let n of t)if((i-=n[1])<0)return n[0];return t[0][0]},A=s=>Object.entries(s).map(([t,e])=>[t,e]),be=A({"#eceae4":32,"#c4c6c8":18,"#7c8084":12,"#2b2e31":9,"#8e1519":9,"#1c3f7c":8}),H1=A({"#eceae4":28,"#c4c6c8":14,"#25282b":16,"#6e7275":10,"#5b1a20":6,"#24456f":5}),N1=A({"#f2f2ee":28,"#c9ccd0":14,"#2a2e32":10,"#1d4e8f":9,"#5f9a90":6}),G1=A({"#e8e2cf":18,"#eceae4":14,"#8a2a24":11,"#2f5f86":10,"#a9b7a6":6}),Cn=A({"#f1efe8":30,"#1b4f9c":10,"#b0161c":10,"#e8a814":8,"#0d7a5a":6,"#e05a12":6,"#16828e":6}),di=A({"#c8541a":10,"#1d4f9a":9,"#b01a1e":8,"#d9a21c":8,"#e9e5d8":7,"#1f7a46":5}),U1=A({"#17181a":14,"#9c1016":8,"#16357a":7,"#4a4e53":4}),V1=A({"#e8e6df":10,"#b01c24":9,"#1b1c1f":8,"#1f4f98":6,"#6a6f74":4,"#5fa39b":2}),Pn=A({"#eceae2":30,"#bfc2c4":10,"#5e6164":6,"#24456f":6,"#7a1c20":5}),r0=A({"#b81e1e":14,"#1c4f9c":12,"#d8641a":6,"#1f7a3a":6}),a0={new:[0,.16],good:[.16,.42],worn:[.42,.72],old:[.72,1]},o0=(s,t)=>{let e=a0[ui(s,A(t))];return e[0]+(e[1]-e[0])*s()},l0=s=>Sn.map((t,e)=>[e,t.by===s?4:t.by==="any"?.5:0]).filter(t=>t[1]),c0=[["1",5],["2",3],["3",3],["4",2],["5",4],["6",1],["7",2],["0",.5]],F1=(s,t)=>{for(let e=0;e<9;e++){let i=s()*16|0;if(!t.includes(i))return i}return 9},h0=s=>Me.map((t,e)=>Math.abs(d0(t)**.5-s**.5)<.22?e:-1).filter(t=>t>=0),f0=(s,t)=>Math.abs(s[0]-t[0])+Math.abs(s[1]-t[1])+Math.abs(s[2]-t[2])<.22,xt={garland:.1,curtain:.45,flaps:.45,horns:0,skirt:.35,sticker:.45,x1:.16,x4:.1,x5:.05,rack:.1,loadA:.04,loadB:.03},In={...xt,rack:.45,loadA:.16,loadB:.1,horns:.4,x2:.6},B1=A({"#f1efe8":1}),u0=A({"#eceae4":16,"#c4c6c8":8,"#7c8084":6,"#2f4f74":4,"#8a2a24":3}),ot={Coach:{c:Cn,age:{new:5,good:4,worn:1.2},liv:c0,by:"coach",o:{garland:.35,curtain:.8,flaps:.85,sticker:.4}},MidiBus:{c:Cn,age:{good:3,worn:5,old:2.5},liv:[["6",4],["7",4],["2",2],["1",2],["4",2],["0",1]],by:"city",o:{garland:.45,rack:.6,loadA:.25,flaps:.7,sticker:.6,horns:.6}},SchoolBus:{c:A({"#e9a80c":10,"#f0b41c":5}),b:1,cc:1,age:{good:5,worn:4,old:.7},by:"any",o:{flaps:.6,garland:.12},on:["x1"]},Hatch2:{c:A({"#ece6d8":12,"#3f86b0":9,"#c3c6c8":9,"#a8412f":6,"#4b5054":5}),age:{new:3,good:5,worn:3},o:{...xt,flaps:.5}},BusLong:{c:A({"#b3241f":6,"#1f5aa6":5,"#1f7a52":5,"#e9e6dc":6,"#c98a1c":3,"#2f8f9c":3,"#7a2030":2}),age:{good:4,worn:5,old:2},by:"coach",o:{garland:.5,flaps:.8,sticker:.6,horns:.6}},TruckNose:{c:di,cs:[0,12,2,4,8,3,5,6,7,10],age:{good:3,worn:5,old:3},o:{garland:.5,loadA:.35,loadB:.3,flaps:.85,sticker:.7,horns:.7}},HighAmbulance:{c:A({"#f3f3ef":10}),b:2,cc:8,age:{good:6,worn:3},o:{flaps:.6},on:["x3"]},JeepPolice:{c:A({"#1d2f63":6,"#27528f":4}),b:0,cc:0,age:{good:5,worn:5},o:{flaps:.6},on:["x4"],gov:1},JeepLong:{c:A({"#eceae4":12,"#5a5f4a":4,"#7c8084":5,"#5b1a20":3,"#24456f":3,"#d8d4c8":4}),age:{good:3,worn:6,old:2.5},o:{garland:.3,flaps:.6,sticker:.6}},Micro2:{c:A({"#eeece6":18,"#d8d4c8":6,"#2f6d8f":2,"#8fa6a0":2}),age:{good:3,worn:6,old:2},by:"city",o:{garland:.35,flaps:.7,sticker:.7},on:["board"],hire:1},PickupS:{c:Pn,age:{good:3,worn:6,old:3},o:{garland:.25,flaps:.7,sticker:.6,loadA:.35,loadB:.35}},EMicro:{c:A({"#f2f1ec":30,"#1f7f9c":5,"#2e8f57":6,"#d9dcde":8,"#16508f":3}),age:{new:6,good:4,worn:.5},liv:[["0",4],["7",3],["5",2],["1",2],["2",2]],by:"city",o:{garland:.2,curtain:.25,sticker:.5}},TipperOld:{c:di,age:{worn:4,old:6},liv:[["0",5],["6",2],["7",2]],by:"any",o:{garland:.4,loadA:.4,loadB:.35,flaps:.8,sticker:.7,horns:.8}},TipperNew:{c:A({"#e8a01c":9,"#eceae2":7,"#c4221c":5,"#1d5fa8":5,"#d9641a":4}),age:{new:2,good:5,worn:4},liv:[["0",6],["7",2],["3",1]],by:"any",o:{garland:.2,loadA:.45,loadB:.35,flaps:.8,sticker:.4}},Tipper:{c:A({"#e88f1a":9,"#eceae2":6,"#c4221c":5,"#1d5fa8":6,"#d9641a":4,"#2f8f4a":3}),age:{new:1.5,good:5,worn:5,old:1.2},o:{}},Scooter2:{c:A({"#1f6f78":7,"#e8e6df":10,"#a81c24":9,"#1b1c1f":9,"#1f3f86":8,"#d9a62a":3,"#8a8f94":6}),age:{new:4,good:5,worn:2,old:.4},o:{}},Trolley:{c:A({"#1c4f9c":10,"#b81e1e":9,"#d8641a":5,"#1f7a3a":5}),age:{good:2,worn:6,old:4},o:{}},Tractor:{c:r0,age:{good:2,worn:5,old:4},o:{garland:.35,loadA:.35,loadB:.35,sticker:.5,x1:.5}},EScooter:{c:A({"#e9ebea":10,"#2a2d30":8,"#9fc7c0":6,"#3f78b8":5,"#d8533a":4,"#c9d06a":2}),age:{new:6,good:4},o:{sticker:.3}},SportScooter:{c:V1,age:{new:4,good:5,worn:2},liv:[["0",3],["3",4],["5",2]],o:{sticker:.5}},AdvBike:{c:A({"#d8d6ce":6,"#1c1d1f":9,"#5a5f4a":5,"#1f4a86":5,"#c8481a":4,"#a8321e":3}),age:{new:4,good:5,worn:1.5},o:{rack:.6,sticker:.4,x1:.45}},Classic350:{c:A({"#161719":14,"#4d1419":7,"#3d4a38":6,"#27405e":6,"#8a8c86":5,"#b98a3a":2}),age:{new:3,good:5,worn:3},o:{rack:.35,sticker:.3,x1:.3}},Compact:{c:be,age:{new:.7,good:3,worn:6,old:2.4},o:{...xt,flaps:.6,sticker:.6}},Hatch:{c:be,age:{new:3,good:5,worn:2.5,old:.5},o:xt},Hatch80:{c:G1,age:{worn:5,old:5},o:{...xt,x1:.25,rack:.2,loadA:.08}},Sedan:{c:be,age:{new:2,good:5,worn:3},o:xt},EHatch:{m:"Compact",c:N1,age:{new:6,good:4},o:{garland:.08,curtain:.4,sticker:.3,skirt:.4},on:["horns"],ev:1},ECar:{m:"Hatch",c:N1,age:{new:7,good:3},o:{garland:.08,curtain:.4,sticker:.3,skirt:.4},on:["horns"],ev:1},OldTaxi:{m:"Sedan",c:B1,age:{worn:5,old:5},liv:[["7",4],["0",3],["6",1]],o:{...xt,garland:.3,flaps:.7},on:["board"],hire:1},Wagon:{c:u0,age:{good:2,worn:5,old:3},o:{...xt,rack:.35,loadA:.12,loadB:.1}},WagonTaxi:{m:"Wagon",c:B1,age:{worn:5,old:4},liv:[["7",4],["0",2]],o:{...xt,garland:.3,flaps:.7},on:["board"],hire:1},VanHire:{c:A({"#eeece6":20,"#c6c8ca":8,"#5e6164":4,"#24456f":3,"#7a1c20":3}),age:{new:2,good:5,worn:4},liv:[["0",6],["7",1.5],["5",1.5]],o:{garland:.25,curtain:.6,flaps:.7,skirt:.4,sticker:.6,rack:.4,loadA:.2,loadB:.1,horns:.2,x2:.4},hire:1},SchoolVan:{m:"VanHire",c:A({"#e9a80c":10,"#f0b41c":5}),b:1,cc:1,age:{good:4,worn:5},o:{flaps:.6,garland:.12,curtain:.4},on:["x1"],hire:1},Ambulance:{m:"VanHire",c:A({"#f3f3ef":10}),b:2,cc:8,liv:[["7",3],["1",2]],age:{good:6,worn:3},o:{flaps:.5},on:["board","x3"]},PoliceVan:{m:"VanHire",c:A({"#27528f":10}),b:0,cc:0,liv:[["7",1]],age:{good:5,worn:4},o:{flaps:.6,horns:.5},on:["board","x4"],gov:1},PickupD:{c:Pn,age:{new:1,good:4,worn:5,old:2},liv:[["0",6],["7",1]],o:{garland:.2,curtain:.4,flaps:.7,skirt:.3,sticker:.6,rack:.75,loadA:.4,loadB:.35,horns:.55,x1:.2,x2:.5,x4:.12}},Suv:{c:H1,age:{new:3,good:5,worn:3},o:{...In,x3:.7}},Jeep:{c:A({"#1e2b22":6,"#5b1a20":5,"#17181a":6,"#eceae4":6,"#5a5f4a":5,"#24456f":3}),age:{good:4,worn:5,old:2},o:{...In,horns:0}}};for(let[s,t]of[["SwiftA","Hatch"],["TallA","Compact"]])ot[s]={...ot[t],m:void 0};ot.SuvA={...ot.Suv,o:{...In,x3:0}};ot.ERick=ot.ERick2=ot.ERick3={c:A({"#1f62ae":8,"#b8231f":6,"#1f8a4c":6,"#17878a":5,"#d8a81f":3,"#e4e2da":2}),age:{new:2,good:4,worn:4,old:1},o:{}};for(let[s,t]of[["Open",[2,5,8,3,4,6,2,15]],["Box",[0,12,13,0,12]],["Cage",[5,8,15,3,6,2,13]],["Tarp",[12,5,8,15,12,9]]])ot["ELoad"+s]={...ot.ERick,bs:t};ot.TukTuk={c:A({"#c4aa26":2,"#307c4b":4,"#b43026":2,"#2661ae":2,"#268186":2}),age:{good:3,worn:5,old:1.6}};var Ln={new:2,good:5,worn:3,old:.7},we=(s,t=Ln)=>({c:A(s),age:t,o:{}});Object.assign(ot,{Pulsar135:we({"#17181a":14,"#9c1016":8,"#16357a":6,"#7d8287":3}),TVS_Apache:we({"#17181a":8,"#e2e2de":7,"#a8141a":6,"#4a4e53":4}),FZ16:we({"#1a1b1e":9,"#16357a":6,"#9c1016":4,"#6a6f74":4}),RX100:we({"#17181a":9,"#6d1218":6,"#1a3f86":5,"#8d9296":2},{good:2,worn:5,old:4}),scooter:{c:V1,age:Ln,o:{}},bike:we({"#1a1b1d":8,"#9c1016":5,"#1d4a8c":5,"#1f6a42":4,"#a9adb0":2},{good:3,worn:5,old:3}),Maruti800:{c:G1,age:{good:2,worn:5,old:3},o:{}},Scorpio:{c:H1,age:Ln,o:{}},Innova:{c:A({"#eceae4":14,"#c4c6c8":14,"#6e7275":7,"#25282b":4,"#b9ab8c":4}),age:{new:3,good:5,worn:3},o:{...xt,x2:.4,rack:.25,loadA:.08}},HiAce:{c:A({"#f1efe9":26,"#c9ccce":7,"#d8cfb8":4,"#2a4f7c":2}),age:{new:2,good:5,worn:4},liv:[["0",4],["7",3],["5",2],["1",1]],by:"city",o:{garland:.4,curtain:.5,flaps:.7,sticker:.7,horns:.3},on:["board"],hire:1},Tata2515:{c:di,age:{good:2,worn:5,old:3},o:{}}});var O1={car:{c:be,age:{new:2,good:5,worn:3,old:.8}},moto:{c:U1,age:{new:2,good:5,worn:3,old:.6}},auto:{c:be,age:{good:3,worn:5,old:1.6}},van:{c:Pn,age:{good:4,worn:5,old:1.5}},bus:{c:Cn,age:{good:2,worn:5,old:3}},truck:{c:di,age:{good:2,worn:5,old:3}},cycle:{c:U1,age:{good:3,worn:5,old:3}}},d0=s=>s[0]*.3+s[1]*.6+s[2]*.1;function Lt(s,t,e){let i=t|0;for(let M of s)i=Math.imul(i^M.charCodeAt(0),16777619);let n=kn(i),r=ot[s]||O1[e]||O1.car;for(let M=0;M<4;M++)n();let a,o=ui(n,r.c);a=s0(o);let l=.92+.14*n();a=s==="MidiBus"?n0[(t>>2)%6]:s==="CoachA"?M1[(t>>2)%5]:a.map(M=>Math.min(.95,M*l));let c=o0(n,r.age),h=a[0]*.3+a[1]*.6+a[2]*.1,f=z1.map((M,S)=>f0(Me[S],a)?S:-1).filter(M=>M>=0),u=r.b??(r.bs&&r.bs[n()*r.bs.length|0])??F1(n,[...f,...h0(h),15]),d=r.cc??(r.cs&&r.cs[n()*r.cs.length|0])??F1(n,[...f,u,...h>.4?[0,12]:[1]]),p=r.liv?+ui(n,r.liv):0,m=r.by?ui(n,l0(r.by)):15,x=n()*16|0,g=0;for(let M in ct)n()<(r.o?.[M]??0)&&(g|=1<<ct[M]);let v=M=>g&1<<ct[M];for(let M of r.on||[])g|=1<<ct[M];(v("board")||r.on)&&r.on&&(g&=~(1<<ct.rack|1<<ct.loadA|1<<ct.loadB)),(v("loadA")||v("loadB"))&&!/Tipper|Tractor/.test(s)&&(g|=1<<ct.rack),g&1<<ct.loadA&&g&1<<ct.loadB&&(g&=~(1<<(n()<.5?ct.loadA:ct.loadB))),c>.68&&n()<.45&&s!=="BusLong"&&(g+=65536*(e==="car"||e==="van"||/Hatch|Suv|Sedan|Wagon|Pickup|ECar|Compact|OldTaxi|SwiftA|TallA/.test(s)?1:2));let w={id:t,paint:a,ci:s==="MidiBus"?(t>>2)%6:s==="CoachA"?(t>>2)%5:o,age:c,seed:n(),b:u,c:d,d:p,route:m,name:x,bits:g,hire:!!r.hire,gov:!!r.gov,ev:!!r.ev};return w.z=D1(w),w}var zn=(s,t,e,i)=>{for(let n=0,r=t;n<12;n++,r+=388)if(!i(Lt(s,r,e).ci))return r;return t};var ee={about:"Rules for number plates of vehicles in Butwal. The browser game reads this file; the PC version can read the same one. All numbers are made up by chance.",sources:["https://en.wikipedia.org/wiki/Vehicle_registration_plates_of_Nepal","https://kathmandupost.com/money/2018/11/03/registrations-resume-under-new-numbering-scheme","https://kathmandupost.com/national/2025/08/26/government-pushes-ahead-with-decision-to-enforce-embossed-number-plates-amid-confusion","https://www.nepaldrives.com/why-nepal-needs-green-number-plates-for-electric-vehicles","https://attariyaonline.com/144423/","https://www.setopati.com/social/383761"],notes:{auto:"Letter for hire three-wheelers read from police reports in the news (six districts).",provincial:"Form as quoted in news reports: name of the province, office, three-digit lot, letter, four digits.",micro:"A Butwal microbus in the news has the heavy letter; the general table gives the light one. Both are used.",shares:"Estimates, not counted.",electric:"No colour of their own: only tourist vehicles are green."},colour:{private:["red","white"],hire:["black","white"],government:["white","red"],tourist:["green","white"],corporation:["yellow","black"],diplomatic:["blue","white"],indianPrivate:["white","black"],indianHire:["yellow","black"]},letter:{moto:{private:"\u092A",hire:"\u092B",government:"\u092C",corporation:"\u092A",tourist:"\u092F"},car:{private:"\u091A",hire:"\u091C",government:"\u091D",corporation:"\u091E",tourist:"\u092F",diplomatic:"\u0938\u0940.\u0921\u0940."},micro:{private:"\u091A",hire:["\u0916","\u091C"],government:"\u091D",corporation:"\u091E",tourist:"\u092F"},auto:{hire:"\u0939"},bus:{hire:"\u0916",government:"\u0917",corporation:"\u0918",tourist:"\u092F"},truck:{private:"\u0915",hire:"\u0916",government:"\u0917",corporation:"\u0918"}},use:{moto:{private:975,government:18,corporation:7},car:{private:930,hire:40,government:20,corporation:7,diplomatic:3},hirecar:{hire:1},micro:{hire:90,tourist:6,government:4},auto:{hire:1},bus:{hire:95,tourist:5},coach:{hire:85,tourist:15},truck:{hire:90,private:7,government:3},police:{government:1},ambulance:{private:1}},share:{\u0932\u0941:55,provincial:18,\u092C\u093E:9,\u0917:4,\u0928\u093E:3,\u0930\u093E:1.5,\u092D\u0947:1.5,\u0915\u094B:.5,\u0938\u0947:.4,\u0927:.4,\u091C:.3,\u092E\u0947:.2,\u0938:.1,\u092E:.1,embossed:3,indian:3},guests:{about:"how many times as often plates from elsewhere are seen: highway, main street, side street, lane",road:[1.9,1.1,.6,.25],coach:2.2},lot:{moto:99,scooter:99,car:30,micro:6,auto:6,bus:6,truck:9},province:{\u0932\u0941\u092E\u094D\u092C\u093F\u0928\u0940:[86,"LUMBINI"],\u0917\u0923\u094D\u0921\u0915\u0940:[6,"GANDAKI"],\u092C\u093E\u0917\u092E\u0924\u0940:[5,"BAGMATI"],\u0915\u0930\u094D\u0923\u093E\u0932\u0940:[1,"KARNALI"],\u092E\u0927\u0947\u0938:[1,"MADHES"],\u0938\u0941\u0926\u0942\u0930\u092A\u0936\u094D\u091A\u093F\u092E:[.6,"SUDURPASHCHIM"],\u0915\u094B\u0936\u0940:[.4,"KOSHI"]},embossed:{moto:"A",scooter:"K",car:"B",micro:"B",auto:"C",erickshaw:"C1",tractor:"E",bus:"G",truck:"G",newest:.3},indian:{"UP 56":9,"UP 55":7,"UP 53":9,"UP 57":4,"UP 52":3,"UP 51":3,"UP 32":3,"UP 65":2,"BR 01":2,"BR 05":1.5,"BR 22":2,"BR 06":1,"BR 28":1.5,"DL 03":.7},notUsed:[8990,3002,3336,8440,8291,7795,4041,8684,315,7998,1148,119,6423]};var W1={Pulsar135:[null,[-.95,.67,.2,.14,0]],TVS_Apache:[null,[-1.021,.681,.205,.096,0]],FZ16:[null,[-.99,.66,.2,.14,0]],RX100:[null,[-.995,.7,.2,.14,0]],scooter:[null,[-.8,.395,.2,.14,0]],Maruti800:[[1.671,.357,.406,.112,1],[-1.632,.62,.406,.112,1]],WagonR:[[1.803,.455,.392,.114,1],[-1.803,.668,.392,.114,1]],Swift:[[1.929,.467,.445,.128,1],[-1.929,.656,.445,.128,1]],Scorpio:[[2.254,.648,.446,.128,1],[-2.191,.843,.446,.128,1]],Innova:[[2.31,.496,.46,.125,1],[-2.187,.78,.46,.145,1]],HiAce:[[2.36,.45,.46,.125,2],[-2.37,.75,.46,.15,2]],TukTuk:[null,[-1.285,.62,.3,.15,3]],AutoRickshaw:[null,[-1.315,.64,.3,.15,3]],IndianBus:[[5.576,.585,.54,.165,2],[-5.576,.585,.37,.185,3]],ERick:[null,[-1.735,.626,.31,.112,3]],ERick2:[null,[-1.735,.626,.31,.112,3]],ERick3:[null,[-1.349,.418,.26,.095,3]],ELoadOpen:[null,[-1.735,.626,.31,.112,3]],ELoadBox:[null,[-1.735,.626,.31,.112,3]],ELoadCage:[null,[-1.735,.626,.31,.112,3]],ELoadTarp:[null,[-1.735,.626,.31,.112,3]],MidiBus:[[3.497,.445,.5,.14,2],[-3.477,.445,.5,.14,2]],Tipper:[[3.826,.595,.5,.142,2],[-3.7,.93,.41,.112,2]],Tractor:[null,[-1.21,1.11,.37,.17,3]],Trolley:[null,[-1.788,.834,.4,.118,2]],Scooter2:[null,[-.909,.468,.2,.084,1]],CoachA:[[6.004,.557,.44,.135,2],[-6.004,.518,.44,.135,2]],Tata2515:[[4.33,.7,.52,.16,2],[-4.3,.86,.4,.2,3]],Compact:[[1.752,.455,.44,.115,1],[-1.732,.43,.44,.115,1]],Hatch:[[1.942,.555,.45,.12,1],[-1.93,.455,.46,.12,1]],Hatch80:[[1.795,.45,.45,.12,1],[-1.822,.455,.45,.12,1]],Sedan:[[2.12,.555,.46,.125,1],[-2.085,.685,.46,.125,1]],Wagon:[[2.1,.55,.46,.125,1],[-2.068,.735,.46,.12,1]],OldTaxi:[[2.12,.555,.46,.125,1],[-2.085,.685,.46,.125,1]],WagonTaxi:[[2.1,.55,.46,.125,1],[-2.068,.735,.46,.12,1]],EHatch:[[1.752,.455,.44,.115,1],[-1.732,.43,.44,.115,1]],ECar:[[1.942,.555,.45,.12,1],[-1.93,.455,.46,.12,1]],VanHire:[[2.285,.55,.46,.125,1],[-2.163,.865,.46,.15,1]],SchoolVan:[[2.285,.55,.46,.125,1],[-2.163,.865,.46,.15,1]],Ambulance:[[2.285,.55,.46,.125,1],[-2.163,.865,.46,.15,1]],PoliceVan:[[2.285,.55,.46,.125,1],[-2.163,.865,.46,.15,1]],PickupD:[[2.565,.62,.46,.125,1],[-2.552,.475,.46,.115,1]],Suv:[[2.262,.63,.46,.125,1],[-2.262,.605,.46,.125,1]],Jeep:[[1.905,.53,.42,.115,1],[-1.704,.545,.42,.11,1]],EMicro:[[2.735,.555,.46,.125,2],[-2.745,.6,.46,.145,2]],Hatch2:[[1.8,.42,.44,.115,1],[-1.795,.6,.44,.115,1]],BusLong:[[5.565,.715,.54,.165,2],[-5.555,.78,.38,.185,3]],TruckNose:[[3.785,.86,.52,.16,2],[-3.8,1.22,.4,.2,3]],HighAmbulance:[[2.705,.45,.46,.125,1],[-2.71,.75,.46,.15,1]],JeepPolice:[[2.015,.52,.46,.125,1],[-2.02,.8,.46,.15,1]],JeepLong:[[2.015,.52,.46,.125,1],[-2.02,.8,.46,.15,1]],Micro2:[[2.36,.45,.46,.125,2],[-2.37,.75,.46,.15,2]],PickupS:[[2.465,.52,.46,.125,1],[-2.525,1.07,.46,.15,1]],SchoolBus:[[4.155,.52,.5,.135,2],[-4.082,.5,.38,.16,3]],Coach:[[6.012,.7,.54,.14,2],[-5.985,.66,.4,.17,3]]};W1.Vino=W1.scooter;var w8=Object.fromEntries(Object.keys(bi).map((s,t)=>[s,t]));var Dn=s=>Object.entries(s),b8=Object.keys(ee.colour);var _8=Dn(ee.share),S8=Dn(ee.province),E8=Dn(ee.indian),T8=new Set(ee.notUsed);var A8=new F;var q1={Pulsar135:[14,15,17,22],TVS_Apache:[11,12,14,18],FZ16:[9,10,11,14],RX100:[6,7,9,13],scooter:[12,14,16,20],bike:[4,7,11,14],TukTuk:[4,4,3,2],ERick:[8,9,9,7],ERick2:[6,7,6,4],ERick3:[6,7,6,5],ELoadOpen:[3,4,4,3],ELoadBox:[3,3.5,3,2],ELoadCage:[2.5,3.5,4,3.5],ELoadTarp:[2.5,3,3,3],AutoRickshaw:[5,5,3,2],Scooter2:[9,11,13,15],Tractor:[1.5,1.2,4,5],Maruti800:[3,3,3,0],WagonR:[4,3,3,0],Swift:[4,3,3,0],Scorpio:[4,2,1.5,0],Innova:[3,2,1,0],Compact:[3,4,4,0],Hatch:[4,4,3,0],Hatch80:[2,2,2,0],Sedan:[4,3,2,0],Wagon:[2,2,2,0],EHatch:[2.5,3,2.5,0],ECar:[3,3,2,0],OldTaxi:[3,4,2,0],WagonTaxi:[3,3,2,0],PickupD:[4,3,2,0],Suv:[4,2.5,1.5,0],Jeep:[3,2,1.5,0],HiAce:[5,2.5,.6,0],VanHire:[4,3,1.5,0],EMicro:[4,4,.8,0],SchoolVan:[4,5,4,0],Ambulance:[1.6,1.6,.6,0],PoliceVan:[1.4,1.6,.6,0],IndianBus:[3.6,1,0,0],Coach:[2.4,.5,0,0],CoachA:[2.4,.3,0,0],SchoolBus:[2.5,3.2,1.2,0],Hatch2:[3.4,3.6,3,0],BusLong:[2.6,.5,0,0],TruckNose:[3,.9,.1,0],HighAmbulance:[1.2,1.2,.4,0],JeepPolice:[1.4,1.4,.6,0],JeepLong:[2.4,1.8,1.4,0],Micro2:[3,2,1,0],PickupS:[3,2.2,1.6,0],Tata2515:[3,.7,0,0],Tipper:[4,1,.25,0],MidiBus:[3.4,2,.2,0]};var F8=new ue(new _,1e5);var M0=Object.keys(N).filter(s=>N[s].car);var dh=Object.fromEntries(["Maruti800","WagonR","Swift","CoachA","MidiBus","Tipper","Scorpio","IndianBus","HiAce"].map(s=>[s,[40,0]]));var mh=new Float64Array(24),gh=new Float64Array(24),Nn=4096,xh=new Int32Array(Nn),vh=new Int32Array(Nn),yh=new Int32Array(Nn),Mh=new Float64Array(16);var w0=typeof navigator<"u"&&!/Android|iPhone|iPad|Mobile/i.test(navigator.userAgent),wh=typeof location<"u"&&new URLSearchParams(location.search).get("draw")||(w0?"split":"multi");var X1=-512,Y1=-48,b0=-1536;var Ah=Y1-X1,_0=.0108,S0=3.3;var Rh=[[-315.09,-248.54],[-277.47,-244.88],[-239.45,-241.19],[-199.19,-237.27],[-159.07,-233.37]].map(([s,t])=>({x:s,z:t,c:.9953,n:-.0968,hx:.8,hz:2}));var E0=`
uniform sampler2D rvT,rvN;uniform vec4 rvK;uniform vec4 rvG;uniform vec3 rvS;
vec4 rvAt(vec2 p){vec4 r=textureLod(rvT,(p-vec2(${X1}.,${b0}.))*rvG.xy+rvG.zw,0.);r.xy+=${S0}-${_0}*p.y;r.x+=rvK.y;return r;}
bool rvIn(vec2 p){return p.x<${Y1}.;}
// light gathered by the ripples: two moving layers, the darker of the two wins
float rvLight(vec2 p,float t){return min(texture2D(rvN,p*.33+vec2(.030,.052)*t).b,texture2D(rvN,vec2(p.y,-p.x)*.29+vec2(-.041,.023)*t+.37).b);}
// how far the picture of the bed is pushed aside by the ripples above it
vec2 rvBend(vec3 p,float d){vec2 s=texture2D(rvN,p.xz*.31+vec2(.035,-.11)*rvK.x).rg-.5;return s*min(d,.7)*.62;}
void rvWet(vec3 p,float n,float far,inout vec3 c,inout float ro){vec4 r=rvAt(p.xz);float d=r.x-p.y;if(d<-.4||r.x-r.y<-1.)return;
  float w=smoothstep(-.13-.12*n,-.015,d);c*=mix(vec3(1.),vec3(.44,.42,.40),w);ro=mix(ro,.24,w*.85);
  if(d>0.){vec3 V=normalize(cameraPosition-p);float vy=sqrt(1.-(1.-V.y*V.y)*.565),path=d*(1.15+1./vy);c*=exp(-path*mix(vec3(.50,.23,.29),vec3(2.2,2.7,4.2),rvK.z));
    float k=smoothstep(.015,.22,d)*exp(-d*.55)*(1.-smoothstep(28.,75.,far))*rvS.z*(1.-rvK.z);if(k>.01)c*=1.+k*(rvLight(p.xz-rvS.xy*d,rvK.x)*3.1-.62);}}
`;var Ch={M:new F,Q:new rt,E:new wt,P:new _,Z:new _};var ie={hide:{tc:[[235,-93.6],[216,-70.2],[214.7,-54.2],[219.7,-44.2],[209.3,-37],[208.6,-43.2],[208.5,-48.9],[200.6,-43],[198.7,-11.8],[199.4,-5.6],[208.6,-8.9],[217.1,-13.7],[216.3,-22.5],[209.9,-19.9],[204.4,-19.3],[211.1,12.4],[203.8,10.7],[197.1,12.3],[206.3,1.3],[196.8,2.7],[277,-41.6],[275.9,-33],[270.4,-44.6],[271.5,-1.9],[275.3,-9.6],[262.5,-11],[279.3,-21.8],[267.4,-23],[268.1,26.9],[278.9,16],[266.4,13.6],[271.1,3.7],[263.6,.1]],bridge:[],obelisk:[],fort:[[-425.5,-220.9],[-400,-236.5],[-436.8,-186.6],[-470.1,-162.4]],mandir:[[163.7,-179.1]],masjid:[[-368.5,-282.6],[-383,-283.4],[-380.4,-293.9],[-366.5,-313.2],[-373.2,-307]],amar:[[85.8,-52],[81.4,-66.5],[81.3,-71.4],[80.6,-79.7],[75.7,-92.9],[78.3,-110.5],[74.8,-118.2],[66.2,-55.2],[59.5,-50.7],[63.5,-76.1],[55.6,-73.4],[61.3,-80.9],[64.4,-92.7],[59.3,-91.1],[54.3,-91.7],[60,-105.4],[48.7,-110.1],[60.8,-116.7]],temple:[[198.2,117.7],[196.5,112],[195.9,104.2]],buddha:[],hospital:[[64.8,451.5],[30.2,428.2],[91.4,450.5],[58.3,413.3],[57.1,489.1],[47.3,455.1],[116.7,445.1],[103.1,455.2],[92.3,431.5],[85.8,510.6],[29.6,482.6],[117.3,493.4],[117.6,472.2],[7.6,542],[106.3,515.3],[95.4,517.5],[86.5,517.1],[86.7,531.5],[7.8,527.4],[112.9,577.9],[93,595.9],[71.8,597.8],[88.3,546.6],[-.7,554.8]],buspark:[[70.9,750.6],[67.4,740.9],[65.9,730.5],[62.4,712.1],[37.7,759.1],[64.7,722.1],[105.2,800.7],[108.6,769.7],[49.6,803.9],[48.8,844.7],[106.9,834],[107,864.4],[115.7,805.9],[112.7,802.3],[59.4,792.2],[72.5,801.9]],hat:[[14.5,-518.3],[48.1,-567.9],[7.1,-584.1],[34.7,-544],[33.2,-565.2],[47,-587.3]],golpark:[[274.8,-1136.5],[279.1,-1085.3],[287.4,-1099.7],[280.1,-1095.7],[333.9,-1147.7],[342.2,-1107.7],[349.6,-1123.2],[343.2,-1117.3],[340.5,-1122.2],[339,-1128]],campus:[[383,-1051.9],[420.8,-958.3],[400,-962.7],[449.6,-1028.3],[454.2,-1056.7],[418.3,-1054.6]],fulbari:[[-690.1,-428.2],[-677.9,-470.4],[-686,-453.1]],telecom:[[16.2,-473.9],[1,-458.5],[57.9,-448.3],[64.5,-468.3],[59.5,-487],[66.1,-487.1],[72.7,-507.4],[63.1,-511.5]],bhupi:[[313.7,-242.3],[299.7,-226.5]],hw1:[],hw2:[],hw3:[],hw4:[],works:[[380.6,-629],[382.5,-641.9],[433.6,-630.9],[420.8,-681.3],[422,-689],[424.3,-698],[438.9,-704.5],[433.7,-646.6],[456.6,-657.6],[398.7,-670.1],[392.9,-651.1]]},walls:{tc:[[15.45,.78,[242.69,-33.15,244.12,-33.39,245.34,-34.52,246.01,-36.23,245.95,-38.07,245.19,-39.54,243.91,-40.25,242.48,-40.01,241.26,-38.88,240.59,-37.17,240.65,-35.33,241.41,-33.86]],[15.95,1.35,[242.57,-38.19,241.7,-37.15,241.9,-37.09,242.66,-38]],[15.95,1.35,[241.7,-37.15,241.9,-35.82,242.07,-35.93,241.9,-37.09]],[15.95,1.35,[241.9,-35.82,243.02,-35.06,243.05,-35.27,242.07,-35.93]],[15.95,1.35,[243.02,-35.06,244.33,-35.4,244.2,-35.56,243.05,-35.27]],[15.95,1.35,[244.33,-35.4,244.96,-36.59,244.75,-36.6,244.2,-35.56]],[15.95,1.35,[244.96,-36.59,244.49,-37.86,244.34,-37.71,244.75,-36.6]],[15.95,12,[243.06,-37.05,243.65,-36.94,243.54,-36.35,242.95,-36.46]],[14.63,17.6,[267.82,-24.75,266.56,-17.46,279.37,-15.25,280.63,-22.54]],[14.46,18.2,[266.51,-17.16,265.1,-8.99,278.9,-6.6,280.31,-14.78]],[14.33,14.6,[265.05,-8.69,263.52,.18,277.31,2.56,278.85,-6.31]],[14.19,14.8,[263.47,.47,261.9,9.54,276.68,12.09,278.25,3.03]],[14.06,23.6,[261.85,9.84,259.74,22.05,273.54,24.44,275.65,12.22]],[14.81,14.4,[270.11,-47.39,267.47,-32.12,278.8,-30.16,281.44,-45.44]],[14.63,11.8,[214.5,-14.48,216.57,-26.5,207.31,-28.1,205.23,-16.08]],[14.58,10.6,[213.44,-10.09,214.15,-14.23,202.33,-16.28,201.61,-12.14]],[14.46,12.2,[211.25,.79,213.09,-9.85,199.29,-12.23,197.46,-1.59]],[14.31,17.4,[209.16,10.58,210.79,1.12,196.99,-1.26,195.36,8.2]],[15.16,13.6,[222.37,-38.89,227.47,-68.46,207.77,-71.86,202.15,-39.34,218.9,-36.45]],[15.88,8,[222.42,-33.78,222.78,-33.78,222.78,-33.42,222.42,-33.42]],[16.16,8,[224.42,-46.68,224.78,-46.68,224.78,-46.32,224.42,-46.32]],[16.38,8,[226.42,-59.68,226.78,-59.68,226.78,-59.32,226.42,-59.32]],[15.84,4,[233.97,-92.63,234.68,-96.77,231.23,-97.37,230.52,-93.23]]],bridge:[[18.77,1.2,[-354.89,-257.81,-120.43,-235.01,-120.4,-235.31,-354.86,-258.11]],[18.77,1,[-355.03,-256.42,-120.57,-233.62,-120.55,-233.76,-355.01,-256.56]],[18.77,1.2,[-355.93,-247.11,-121.47,-224.31,-121.5,-224.01,-355.96,-246.81]],[18.77,1,[-355.79,-248.5,-121.33,-225.7,-121.35,-225.56,-355.81,-248.36]],[18.74,1.05,[-357.36,-246.92,-359.75,-247.1,-359.73,-247.3,-357.34,-247.12]],[18.39,1.05,[-359.75,-247.1,-362.14,-247.29,-362.12,-247.49,-359.73,-247.3]],[18.13,1.05,[-356.27,-258.07,-358.65,-258.35,-358.64,-258.55,-356.25,-258.27]],[18.07,1.05,[-358.65,-258.35,-361.04,-258.63,-361.02,-258.83,-358.64,-258.55]],[18.07,1.05,[-361.04,-258.63,-363.42,-258.92,-363.4,-259.11,-361.02,-258.83]],[17.19,1.05,[-363.42,-258.92,-365.81,-259.2,-365.79,-259.4,-363.4,-259.11]],[18.72,1.05,[-119,-235.2,-116.61,-235.02,-116.63,-234.82,-119.02,-235]],[18.29,1.05,[-116.61,-235.02,-114.22,-234.83,-114.24,-234.63,-116.63,-234.82]],[18.29,1.05,[-114.22,-234.83,-111.82,-234.65,-111.84,-234.45,-114.24,-234.63]],[18.32,1.05,[-111.82,-234.65,-109.43,-234.47,-109.45,-234.27,-111.84,-234.45]],[18.47,1.05,[-109.43,-234.47,-107.04,-234.29,-107.06,-234.09,-109.45,-234.27]],[18.5,1.05,[-107.04,-234.29,-104.64,-234.1,-104.66,-233.9,-107.06,-234.09]],[18.48,1.05,[-104.64,-234.1,-102.25,-233.87,-102.27,-233.67,-104.66,-233.9]],[18.47,1.05,[-102.25,-233.87,-99.87,-233.64,-99.89,-233.44,-102.27,-233.67]],[17.98,1.05,[-120.09,-224.05,-117.71,-223.77,-117.72,-223.57,-120.11,-223.85]],[17.31,1.05,[-117.71,-223.77,-115.32,-223.49,-115.34,-223.29,-117.72,-223.57]],[17.11,1.05,[-115.32,-223.49,-112.94,-223.2,-112.96,-223.01,-115.34,-223.29]]],obelisk:[[9.75,1,[155.7,371.4,158.45,370.66,160.46,368.65,161.2,365.9,160.46,363.15,158.45,361.14,155.7,360.4,152.95,361.14,150.94,363.15,150.2,365.9,150.94,368.65,152.95,370.66]],[10.05,3,[155.7,369,157.52,368.41,158.65,366.86,158.65,364.94,157.52,363.39,155.7,362.8,153.88,363.39,152.75,364.94,152.75,366.86,153.88,368.41]]],fort:[[13.3,.95,[-457.9,-184.39,-454.8,-184.02,-454.91,-183.13,-458.01,-183.5]],[13.3,.95,[-454.8,-184.02,-451.7,-183.65,-451.81,-182.76,-454.91,-183.13],1],[13.3,.95,[-451.7,-183.65,-448.6,-183.28,-448.71,-182.39,-451.81,-182.76],1],[13.3,.95,[-448.6,-183.28,-445.5,-182.91,-445.61,-182.01,-448.71,-182.39],1],[13.3,.95,[-445.5,-182.91,-442.4,-182.54,-442.51,-181.64,-445.61,-182.01],1],[13.3,.95,[-442.4,-182.54,-440.54,-182.31,-440.65,-181.42,-442.51,-181.64],1],[13.3,.95,[-437.51,-181.95,-436.2,-181.79,-436.31,-180.9,-437.61,-181.06],1],[13.3,.95,[-435.62,-181.43,-434.73,-180.01,-435.49,-179.53,-436.38,-180.95],1],[13.3,.95,[-434.84,-180.15,-433.01,-178.29,-433.65,-177.66,-435.48,-179.52],1],[13.3,.95,[-433.1,-178.37,-430.99,-176.83,-431.52,-176.11,-433.63,-177.65],1],[13.3,.95,[-431.1,-176.9,-428.77,-175.72,-429.18,-174.92,-431.51,-176.1],1],[13.3,.95,[-428.89,-175.77,-426.4,-174.98,-426.67,-174.12,-429.16,-174.91],1],[13.3,.95,[-426.53,-175.01,-423.94,-174.63,-424.07,-173.74,-426.66,-174.12],1],[13.3,.95,[-424.07,-174.63,-421.46,-174.67,-421.45,-173.77,-424.06,-173.73],1],[13.3,.95,[-421.59,-174.66,-419.02,-175.12,-418.86,-174.24,-421.43,-173.78],1],[13.3,.95,[-419.14,-175.09,-416.68,-175.96,-416.38,-175.11,-418.84,-174.24],1],[13.3,.95,[-416.79,-175.9,-414.5,-177.15,-414.07,-176.36,-416.36,-175.11],1],[13.3,.95,[-414.61,-177.08,-412.55,-178.69,-411.99,-177.98,-414.06,-176.37],1],[13.3,.95,[-412.64,-178.6,-410.86,-180.51,-410.2,-179.9,-411.98,-177.99],1],[13.3,.95,[-410.94,-180.41,-409.5,-182.59,-408.75,-182.09,-410.19,-179.92],1],[13.3,.95,[-409.56,-182.48,-408.48,-184.86,-407.66,-184.48,-408.74,-182.1],1],[13.3,.95,[-408.53,-184.73,-407.84,-187.26,-406.97,-187.02,-407.66,-184.5],1],[13.3,.95,[-407.87,-187.13,-407.6,-189.73,-406.7,-189.64,-406.97,-187.04],1],[13.3,.95,[-407.6,-189.6,-407.76,-192.21,-406.86,-192.26,-406.7,-189.65],1],[13.3,.95,[-407.74,-192.08,-408.31,-194.63,-407.43,-194.83,-406.86,-192.28],1],[13.3,.95,[-408.27,-194.51,-409.24,-196.93,-408.41,-197.27,-407.44,-194.84],1],[13.3,.95,[-409.19,-196.81,-410.54,-199.05,-409.77,-199.52,-408.42,-197.28],1],[13.3,.95,[-410.46,-198.95,-412.15,-200.94,-411.47,-201.52,-409.78,-199.53],1],[13.3,.95,[-412.06,-200.85,-414.05,-202.54,-413.47,-203.22,-411.48,-201.53],1],[13.3,.95,[-413.95,-202.46,-416.19,-203.81,-415.72,-204.58,-413.48,-203.23],1],[13.3,.95,[-416.07,-203.76,-418.49,-204.73,-418.16,-205.56,-415.73,-204.59],1],[13.3,.95,[-418.37,-204.69,-420.92,-205.26,-420.72,-206.14,-418.17,-205.57],1],[13.3,.95,[-457.2,-189.4,-457.2,-186.5,-458.1,-186.5,-458.1,-189.4]],[13.3,.95,[-457.2,-186.5,-457.2,-183.6,-458.1,-183.6,-458.1,-186.5]],[9,4.3,[-458.02,-183.58,-436.31,-180.98,-435.65,-179.4,-433.77,-177.5,-431.62,-175.93,-429.25,-174.73,-426.71,-173.92,-424.08,-173.53,-421.42,-173.57,-418.8,-174.04,-416.29,-174.93,-413.95,-176.2,-411.85,-177.83,-410.04,-179.78,-408.57,-182,-407.47,-184.42,-406.78,-186.99,-406.5,-189.64,-406.66,-192.3,-407.24,-194.89,-408.23,-197.36,-409.61,-199.64,-411.33,-201.67,-413.36,-203.39,-415.64,-204.77,-418.11,-205.76,-420.72,-206.34,-432.88,-205.48,-433.69,-193.63,-441.06,-191.5,-458.3,-189.67]],[9.99,.82,[-436.15,-173.18,-434.53,-172.03,-434.71,-171.79,-436.32,-172.94]],[9.91,.8,[-434.55,-172.04,-432.83,-171.05,-432.98,-170.79,-434.7,-171.78]],[9.83,.81,[-432.84,-171.05,-431.04,-170.22,-431.17,-169.95,-432.97,-170.78]],[9.74,.8,[-431.06,-170.23,-429.19,-169.57,-429.29,-169.28,-431.16,-169.95]],[9.66,.8,[-429.2,-169.57,-427.28,-169.08,-427.36,-168.79,-429.28,-169.28]],[9.58,.8,[-427.3,-169.09,-425.34,-168.78,-425.39,-168.48,-427.34,-168.79]],[9.5,.8,[-425.35,-168.78,-423.38,-168.65,-423.39,-168.35,-425.37,-168.48]],[9.44,.78,[-423.39,-168.65,-421.41,-168.71,-421.4,-168.41,-423.38,-168.35]],[9.37,.79,[-421.42,-168.71,-419.46,-168.95,-419.42,-168.65,-421.39,-168.41]],[9.31,.78,[-419.47,-168.94,-417.53,-169.36,-417.47,-169.07,-419.41,-168.65]],[9.25,.78,[-417.55,-169.36,-415.66,-169.95,-415.57,-169.67,-417.46,-169.07]],[9.19,.77,[-415.67,-169.95,-413.84,-170.71,-413.73,-170.44,-415.55,-169.67]],[9.16,.75,[-413.85,-170.71,-412.1,-171.64,-411.96,-171.37,-413.71,-170.44]],[9.12,.76,[-412.12,-171.63,-410.46,-172.72,-410.3,-172.47,-411.95,-171.38]],[9.1,.74,[-410.47,-172.71,-408.92,-173.95,-408.74,-173.71,-410.28,-172.48]],[9.08,.74,[-408.93,-173.94,-407.51,-175.31,-407.3,-175.1,-408.73,-173.72]],[9.07,.73,[-407.51,-175.3,-406.22,-176.8,-405.99,-176.6,-407.29,-175.11]],[9.07,.72,[-406.23,-176.79,-405.07,-178.4,-404.83,-178.23,-405.98,-176.62]],[9.08,.74,[-405.08,-178.39,-404.08,-180.1,-403.82,-179.95,-404.82,-178.24]],[9.1,.74,[-404.09,-180.09,-403.25,-181.88,-402.98,-181.76,-403.82,-179.96]],[9.12,.77,[-403.26,-181.87,-402.59,-183.74,-402.31,-183.64,-402.98,-181.77]],[9.17,.77,[-402.59,-183.72,-402.1,-185.64,-401.81,-185.57,-402.3,-183.65]],[9.22,.78,[-402.1,-185.63,-401.79,-187.59,-401.49,-187.54,-401.81,-185.58]],[9.28,.79,[-401.79,-187.57,-401.65,-189.55,-401.36,-189.53,-401.49,-187.55]],[9.35,.8,[-401.65,-189.53,-401.7,-191.52,-401.4,-191.52,-401.36,-189.54]],[9.43,.82,[-401.7,-191.5,-401.93,-193.47,-401.64,-193.5,-401.4,-191.54]],[9.53,.8,[-401.93,-193.46,-402.34,-195.39,-402.05,-195.46,-401.64,-193.52]],[9.61,.83,[-402.34,-195.38,-402.93,-197.27,-402.64,-197.36,-402.05,-195.47]],[9.72,.83,[-402.92,-197.26,-403.68,-199.09,-403.4,-199.2,-402.64,-197.37]],[9.83,.83,[-403.68,-199.08,-404.6,-200.83,-404.33,-200.97,-403.41,-199.22]],[9.94,.82,[-404.59,-200.82,-405.68,-202.48,-405.42,-202.64,-404.34,-200.98]],[10.03,.8,[-405.67,-202.47,-406.9,-204.02,-406.66,-204.21,-405.43,-202.65]],[10.11,.79,[-406.89,-204.01,-408.26,-205.44,-408.04,-205.65,-406.67,-204.22]],[10.19,.79,[-408.25,-205.43,-409.74,-206.73,-409.54,-206.96,-408.05,-205.66]],[10.26,.79,[-409.73,-206.73,-411.34,-207.88,-411.16,-208.13,-409.55,-206.97]],[10.33,.77,[-411.33,-207.88,-413.03,-208.88,-412.88,-209.14,-411.17,-208.13]],[10.13,.97,[-413.02,-208.87,-414.81,-209.72,-414.69,-209.99,-412.89,-209.15]],[10.13,1.12,[-414.8,-209.71,-416.66,-210.39,-416.56,-210.67,-414.7,-210]],[10.52,.79,[-416.65,-210.38,-418.57,-210.89,-418.49,-211.18,-416.57,-210.67]],[9.56,3.51,[-440.64,-181.54,-437.6,-181.18,-437.64,-180.8,-440.68,-181.16]],[9.56,3.28,[-440.68,-181.18,-437.64,-180.82,-437.69,-180.44,-440.73,-180.81]],[9.56,3.05,[-440.72,-180.82,-437.69,-180.46,-437.73,-180.08,-440.77,-180.45]],[9.56,2.82,[-440.77,-180.47,-437.73,-180.1,-437.77,-179.73,-440.81,-180.09]],[9.56,2.6,[-440.81,-180.11,-437.77,-179.75,-437.82,-179.37,-440.85,-179.73]],[9.56,2.37,[-440.85,-179.75,-437.81,-179.39,-437.86,-179.01,-440.9,-179.38]],[9.56,2.14,[-440.89,-179.4,-437.86,-179.03,-437.9,-178.65,-440.94,-179.02]],[9.56,1.91,[-440.94,-179.04,-437.9,-178.67,-437.94,-178.3,-440.98,-178.66]],[9.56,1.68,[-440.98,-178.68,-437.94,-178.32,-437.99,-177.94,-441.03,-178.3]],[9.56,1.46,[-441.02,-178.32,-437.99,-177.96,-438.03,-177.58,-441.07,-177.95]],[9.56,1.23,[-441.07,-177.97,-438.03,-177.6,-438.07,-177.22,-441.11,-177.59]],[9.56,3.99,[-441.04,-181.57,-440.64,-181.52,-440.76,-180.54,-441.15,-180.58]],[9.56,3.31,[-441.15,-180.58,-440.76,-180.54,-440.88,-179.55,-441.27,-179.6]],[9.56,2.63,[-441.27,-179.6,-440.88,-179.55,-440.99,-178.57,-441.39,-178.62]],[9.56,1.94,[-441.39,-178.62,-440.99,-178.57,-441.11,-177.59,-441.51,-177.64]],[9.56,3.99,[-437.6,-181.16,-437.2,-181.11,-437.32,-180.13,-437.72,-180.17]],[9.56,3.31,[-437.72,-180.17,-437.32,-180.13,-437.44,-179.14,-437.84,-179.19]],[9.56,2.63,[-437.84,-179.19,-437.44,-179.14,-437.56,-178.16,-437.96,-178.21]],[9.56,1.94,[-437.96,-178.21,-437.56,-178.16,-437.68,-177.18,-438.07,-177.22]],[10.72,2.6,[-465.75,-166.08,-463.15,-166.08,-463.15,-165.92,-465.75,-165.92]],[10.72,2.6,[-461.15,-163.56,-460.33,-166.03,-460.17,-165.97,-460.99,-163.51]],[10.22,6,[-467.3,-163.9,-465.82,-164.52,-465.2,-166,-465.82,-167.48,-467.3,-168.1,-468.78,-167.48,-469.4,-166,-468.78,-164.52]],[10.22,6,[-458.7,-163.9,-457.22,-164.52,-456.6,-166,-457.22,-167.48,-458.7,-168.1,-460.18,-167.48,-460.8,-166,-460.18,-164.52]],[10.53,2.3,[-472.6,-160.56,-471.05,-163.31,-470.85,-163.19,-472.4,-160.44]],[10.74,2.3,[-471.05,-163.31,-469.5,-166.06,-469.3,-165.94,-470.85,-163.19]],[10.61,2.3,[-456.6,-166.12,-454.3,-166.12,-454.3,-165.88,-456.6,-165.88]],[10.56,2.3,[-454.3,-166.12,-452,-166.12,-452,-165.88,-454.3,-165.88]],[10.56,2.3,[-452.09,-166.07,-449.59,-169.27,-449.41,-169.13,-451.91,-165.93]],[10.52,2.3,[-449.5,-169.32,-446.42,-169.32,-446.42,-169.08,-449.5,-169.08]],[10.44,2.3,[-446.42,-169.32,-443.33,-169.32,-443.33,-169.08,-446.42,-169.08]],[10.36,2.3,[-443.33,-169.32,-440.25,-169.32,-440.25,-169.08,-443.33,-169.08]],[10.27,2.3,[-440.25,-169.32,-437.17,-169.32,-437.17,-169.08,-440.25,-169.08]],[10.19,2.3,[-437.17,-169.32,-434.08,-169.32,-434.08,-169.08,-437.17,-169.08]],[10.09,2.3,[-434.08,-169.32,-431,-169.32,-431,-169.08,-434.08,-169.08]],[9.98,2.3,[-430.99,-169.32,-428.1,-168.96,-428.13,-168.73,-431.01,-169.08]],[9.87,2.3,[-428.1,-168.96,-425.21,-168.61,-425.24,-168.37,-428.13,-168.73]],[9.76,2.3,[-425.21,-168.61,-422.32,-168.25,-422.35,-168.01,-425.24,-168.37]],[9.63,2.3,[-422.32,-168.25,-419.43,-167.9,-419.46,-167.66,-422.35,-168.01]],[9.49,2.3,[-419.43,-167.9,-416.54,-167.54,-416.57,-167.3,-419.46,-167.66]],[9.35,2.3,[-416.54,-167.54,-413.65,-167.19,-413.68,-166.95,-416.57,-167.3]],[9.2,2.3,[-413.65,-167.19,-410.76,-166.83,-410.79,-166.59,-413.68,-166.95]],[9.04,2.3,[-410.76,-166.83,-407.87,-166.47,-407.9,-166.24,-410.79,-166.59]],[8.86,2.3,[-407.87,-166.47,-404.99,-166.12,-405.01,-165.88,-407.9,-166.24]],[10.76,3,[-451.01,-177.38,-446.42,-177.61,-446.19,-173.02,-450.78,-172.79]],[13.33,1.1,[-416.63,-180.63,-415.45,-181.56,-413.54,-179.11,-414.73,-178.19],1],[13.3,1.9,[-421.44,-176.44,-420.64,-176.44,-420.64,-175.64,-421.44,-175.64],1],[13.3,1.9,[-410.52,-184.67,-409.72,-184.67,-409.72,-183.87,-410.52,-183.87],1],[13.3,1.9,[-409.33,-191.38,-408.53,-191.38,-408.53,-190.58,-409.33,-190.58],1],[13.3,1.9,[-411.44,-197.87,-410.64,-197.87,-410.64,-197.07,-411.44,-197.07],1],[13.3,1.9,[-427.76,-176.99,-426.96,-176.99,-426.96,-176.19,-427.76,-176.19],1],[13.3,2.2,[-420.7,-182.79,-419.7,-182.79,-419.7,-181.79,-420.7,-181.79],1],[10.28,1.3,[-441.8,-172.24,-440.41,-172.69,-439.56,-173.87,-439.56,-175.33,-440.41,-176.51,-441.8,-176.96,-443.19,-176.51,-444.04,-175.33,-444.04,-173.87,-443.19,-172.69]],[11.16,2,[-459.5,-182.1,-458.5,-182.1,-458.5,-181.1,-459.5,-181.1]],[11.11,2,[-456.9,-182.1,-455.9,-182.1,-455.9,-181.1,-456.9,-181.1]],[11.07,2,[-454.3,-182.1,-453.3,-182.1,-453.3,-181.1,-454.3,-181.1]],[10.54,.85,[-456,-170.45,-454.34,-170.82,-453.31,-171.8,-453.31,-173,-454.34,-173.98,-456,-174.35,-457.66,-173.98,-458.69,-173,-458.69,-171.8,-457.66,-170.82]],[10.96,3.3,[-424.38,-223.63,-416.49,-220.75,-416.62,-220.37,-424.51,-223.25]],[9.54,1.32,[-404.35,-226.63,-404.9,-228.17,-406.01,-229.38,-407.49,-230.08,-409.13,-230.15,-410.67,-229.6,-411.88,-228.49,-412.58,-227.01,-412.65,-225.37,-413.59,-225.23,-413.5,-227.24,-412.64,-229.06,-411.16,-230.41,-409.27,-231.09,-407.26,-231,-405.44,-230.14,-404.09,-228.66,-403.41,-226.77]],[9.54,1.64,[-403.41,-226.77,-404.09,-228.66,-405.44,-230.14,-407.26,-231,-409.27,-231.09,-411.16,-230.41,-412.64,-229.06,-413.5,-227.24,-413.59,-225.23,-414.53,-225.09,-414.42,-227.47,-413.41,-229.62,-411.65,-231.22,-409.41,-232.03,-407.03,-231.92,-404.88,-230.91,-403.28,-229.15,-402.47,-226.91]],[9.54,1.96,[-402.47,-226.91,-403.28,-229.15,-404.88,-230.91,-407.03,-231.92,-409.41,-232.03,-411.65,-231.22,-413.41,-229.62,-414.42,-227.47,-414.53,-225.09,-415.47,-224.95,-415.34,-227.69,-414.17,-230.18,-412.14,-232.04,-409.55,-232.97,-406.81,-232.84,-404.32,-231.67,-402.46,-229.64,-401.53,-227.05]],[9.54,2.28,[-401.53,-227.05,-402.46,-229.64,-404.32,-231.67,-406.81,-232.84,-409.55,-232.97,-412.14,-232.04,-414.17,-230.18,-415.34,-227.69,-415.47,-224.95,-416.41,-224.8,-416.27,-227.92,-414.94,-230.75,-412.63,-232.85,-409.7,-233.91,-406.58,-233.77,-403.75,-232.44,-401.65,-230.13,-400.59,-227.2]],[9.54,2.6,[-400.59,-227.2,-401.65,-230.13,-403.75,-232.44,-406.58,-233.77,-409.7,-233.91,-412.63,-232.85,-414.94,-230.75,-416.27,-227.92,-416.41,-224.8,-417.35,-224.66,-417.19,-228.15,-415.7,-231.31,-413.12,-233.66,-409.84,-234.85,-406.35,-234.69,-403.19,-233.2,-400.84,-230.62,-399.65,-227.34]],[10.89,.9,[-448.3,-180.17,-446.7,-180.17,-446.7,-179.67,-448.3,-179.67]],[10.8,.9,[-444.8,-180.17,-443.2,-180.17,-443.2,-179.67,-444.8,-179.67]],[13.3,.62,[-424.5,-192.7,-422.87,-193.37,-422.2,-195,-422.87,-196.63,-424.5,-197.3,-426.13,-196.63,-426.8,-195,-426.13,-193.37],1],[13.3,4,[-424.5,-194.3,-423.89,-194.65,-423.89,-195.35,-424.5,-195.7,-425.11,-195.35,-425.11,-194.65],1]],mandir:[[17.54,8,[155.6,-183.7,157.9,-171.8,171.84,-174.49,169.54,-186.39]],[18.51,.9,[156.47,-178.67,156.77,-177.1,156.23,-177,155.93,-178.57]],[18.46,.9,[157.21,-174.84,157.74,-172.1,157.15,-171.98,156.62,-174.73]]],masjid:[[11.92,9.1,[-372.5,-287.5,-372.5,-304,-391,-304,-391,-287.5]],[-.2,8.95,[-373.11,-286.74,-373.11,-288.46,-371.39,-288.46,-371.39,-286.74]],[-.2,8.08,[-372.99,-303.16,-372.99,-304.64,-371.51,-304.64,-371.51,-303.16]],[-.2,10.7,[-391.3,-287.2,-391.3,-288.2,-390.3,-288.2,-390.3,-287.2]],[-.2,9.7,[-391.24,-303.36,-391.24,-304.24,-390.36,-304.24,-390.36,-303.36]],[12.12,4.4,[-364.65,-287.1,-364.65,-300.3,-364.35,-300.3,-364.35,-287.1]],[12.12,4.4,[-364.65,-302.7,-364.65,-305.4,-364.35,-305.4,-364.35,-302.7]],[12.12,4.8,[-364.93,-299.57,-364.93,-300.33,-364.07,-300.33,-364.07,-299.57]],[12.12,4.8,[-364.93,-302.67,-364.93,-303.43,-364.07,-303.43,-364.07,-302.67]],[12.12,5,[-364.8,-300.3,-364.8,-302.7,-364.2,-302.7,-364.2,-300.3]],[11.92,5,[-371.9,-304.4,-365.3,-304.4,-365.3,-307.6,-371.9,-307.6]],[11.67,10.4,[-363,-309.4,-363,-315.7,-370,-315.7,-370,-309.4]],[11.75,7.6,[-363.6,-279,-363.6,-286,-369.6,-286,-369.6,-279]],[12,10.3,[-394.8,-280.6,-370.2,-280.6,-370.2,-286,-394.8,-286]]],amar:[[16.36,13.5,[63.93,-118,63.85,-126.34,55.25,-126.25,55.33,-117.91]],[16.31,13.5,[64.04,-112.7,63.93,-117.94,54.94,-117.75,55.05,-112.51]],[16.29,7.4,[64.14,-108,64.04,-112.64,55.45,-112.46,55.54,-107.82]],[16.26,16.55,[64.29,-101,64.14,-107.94,54.94,-107.75,55.09,-100.81]],[16.11,16.55,[64.58,-95.2,64.29,-100.94,55.7,-100.51,55.99,-94.77]],[16.07,16.55,[64.93,-90.9,64.58,-95.14,56.01,-94.44,56.36,-90.2]],[15.96,16.55,[65.54,-83.3,64.93,-90.84,55.56,-90.08,56.18,-82.54]],[15.76,9.95,[67,-68.9,65.55,-83.24,56.99,-82.37,58.44,-68.03]],[15.69,13.5,[67.52,-63.9,67.01,-68.84,58.45,-67.96,58.96,-63.02]],[15.56,13.5,[68.36,-55.7,67.52,-63.84,58.37,-62.9,59.21,-54.76]],[15.52,4.35,[68.67,-52.7,68.37,-55.64,59.81,-54.76,60.12,-51.82]],[16.37,13.5,[73.35,-122,73.45,-117.36,77.45,-117.44,77.35,-122.08]],[16.25,13.5,[73.45,-117.3,73.65,-107.46,79.05,-107.57,78.85,-117.41]],[16.14,13.5,[73.65,-107.4,73.91,-97.26,81.51,-97.45,81.25,-107.59]],[16.06,10.45,[73.91,-97.2,74.42,-90.96,82,-91.58,81.49,-97.82]],[16,16.55,[74.43,-90.9,74.8,-86.26,83.18,-86.94,82.8,-91.58]],[15.91,16.55,[74.81,-86.2,75.39,-79.66,83.96,-80.42,83.37,-86.96]],[15.86,13.5,[75.4,-79.6,75.78,-75.86,84.34,-76.74,83.95,-80.48]],[15.8,10.45,[75.79,-75.8,76.22,-71.66,84.77,-72.54,84.34,-76.68]],[15.75,13.5,[76.22,-71.6,76.55,-68.46,85.1,-69.34,84.78,-72.48]],[15.68,13.5,[76.55,-68.4,77.02,-63.86,85.58,-64.74,85.11,-69.28]],[15.62,10.45,[77.03,-63.8,77.54,-58.86,86.09,-59.74,85.58,-64.68]],[15.53,10.45,[77.54,-58.8,78.01,-54.26,86.57,-55.14,86.1,-59.68]],[15.46,13.5,[78.02,-54.2,78.52,-49.36,87.07,-50.25,86.57,-55.09]],[15.4,13.5,[78.53,-49.3,78.89,-45.96,87.44,-46.9,87.08,-50.24]],[17.55,6,[64.82,-116.15,65.12,-116.15,65.12,-115.85,64.82,-115.85]],[17.23,6,[65.69,-92.15,65.99,-92.15,65.99,-91.85,65.69,-91.85]],[16.67,6,[67.94,-68.15,68.24,-68.15,68.24,-67.85,67.94,-67.85]],[16.62,6,[69.59,-52.15,69.89,-52.15,69.89,-51.85,69.59,-51.85]],[17.1,6,[72.57,-104.15,72.88,-104.15,72.88,-103.85,72.57,-103.85]],[16.81,6,[74.41,-78.15,74.71,-78.15,74.71,-77.85,74.41,-77.85]],[16.48,6,[76.58,-57.15,76.88,-57.15,76.88,-56.85,76.58,-56.85]],[17.62,1.7,[64.41,-121.3,64.41,-121.7,64.81,-121.7,64.81,-121.3]],[17.48,1.7,[64.87,-99.3,64.87,-99.7,65.27,-99.7,65.27,-99.3]],[17.28,1.5,[65.43,-91.7,65.43,-93.3,65.67,-93.3,65.67,-91.7]],[17.39,1.7,[72.89,-117.7,72.89,-117.3,72.49,-117.3,72.49,-117.7]],[17.05,1.7,[74.11,-88.2,74.11,-87.8,73.71,-87.8,73.71,-88.2]],[16.98,1.5,[74.44,-83.8,74.44,-82.2,74.2,-82.2,74.2,-83.8]],[17.53,1.7,[64.77,-103.8,64.77,-104.2,65.18,-104.2,65.18,-103.8]],[17.04,1.7,[65.79,-86.8,65.79,-87.2,66.19,-87.2,66.19,-86.8]],[16.51,1.5,[77.67,-52.3,77.67,-50.7,77.43,-50.7,77.43,-52.3]]],temple:[[13.3,6.9,[201.1,110.1,201.1,97.8,190.8,97.8,190.8,110.1]],[13.3,6.5,[200.6,118.6,200.6,110.1,195.6,110.1,195.6,118.6]],[13.94,.9,[201.9,112,202.7,112,202.7,113.2,201.9,113.2]]],buddha:[[13.65,1.95,[101,74,110.8,74,110.8,81.2,101,81.2]],[14.44,1,[104.4,81.2,107.4,81.2,107.4,81.4,104.4,81.4]],[14.28,1,[104.4,81.4,107.4,81.4,107.4,81.6,104.4,81.6]],[14.12,1,[104.4,81.6,107.4,81.6,107.4,81.8,104.4,81.8]],[13.96,1,[104.4,81.8,107.4,81.8,107.4,82,104.4,82]],[13.79,1,[104.4,82,107.4,82,107.4,82.2,104.4,82.2]],[13.63,1,[104.4,82.2,107.4,82.2,107.4,82.4,104.4,82.4]],[14.65,2.55,[104.4,76.2,107.4,76.2,107.4,79,104.4,79]],[13.65,5.2,[104.6,83.6,109.4,83.6,109.4,87.8,104.6,87.8]],[14.38,1.65,[102.12,82.57,103.22,86.37,102.98,86.43,101.88,82.63]],[14.31,1.65,[103.22,86.37,105.42,94.67,105.18,94.73,102.98,86.43]],[14.31,1.65,[105.3,94.58,107.3,94.58,107.3,94.82,105.3,94.82]],[14.34,1.65,[107.19,94.65,108.89,90.95,109.11,91.05,107.41,94.75]],[14.39,1.65,[108.88,90.97,110.38,84.17,110.62,84.23,109.12,91.03]],[14.52,1.65,[110.38,84.19,110.58,82.59,110.82,82.61,110.62,84.21]],[14.65,1.5,[103.62,86.62,104.12,86.62,104.12,87.12,103.62,87.12]],[14.65,1.5,[103.81,87.35,104.31,87.35,104.31,87.85,103.81,87.85]],[14.65,1.5,[104.01,88.08,104.51,88.08,104.51,88.58,104.01,88.58]],[14.65,1.5,[104.2,88.82,104.7,88.82,104.7,89.32,104.2,89.32]],[14.65,1.5,[104.4,89.55,104.9,89.55,104.9,90.05,104.4,90.05]],[14.65,1.5,[104.59,90.28,105.09,90.28,105.09,90.78,104.59,90.78]],[14.65,1.5,[104.78,91.02,105.28,91.02,105.28,91.52,104.78,91.52]],[14.65,1.5,[104.98,91.75,105.48,91.75,105.48,92.25,104.98,92.25]],[14.65,1.5,[105.17,92.48,105.67,92.48,105.67,92.98,105.17,92.98]],[14.65,4.8,[106.25,91.85,107.75,91.85,107.75,93.35,106.25,93.35]]],hospital:[[7.5,4.23,[122.2,550.99,122.51,545.74,122.83,545.76,122.52,551.01]],[7.54,4.23,[122.51,545.74,122.82,540.49,123.14,540.51,122.83,545.76]],[7.57,4.23,[122.82,540.49,123.13,535.24,123.45,535.26,123.14,540.51]],[7.62,4.23,[123.13,535.24,123.44,529.99,123.76,530.01,123.45,535.26]],[7.66,4.23,[123.44,529.99,123.87,523.32,124.19,523.34,123.76,530.01]],[7.7,4.23,[123.87,523.32,124.31,516.66,124.63,516.68,124.19,523.34]],[7.75,4.23,[124.31,516.66,124.74,509.99,125.06,510.01,124.63,516.68]],[7.8,4.23,[124.74,509.99,125.04,504.09,125.35,504.11,125.06,510.01]],[7.84,4.23,[125.04,504.09,125.33,498.19,125.65,498.21,125.35,504.11]],[7.88,4.23,[125.33,498.19,125.63,492.29,125.94,492.31,125.65,498.21]],[7.91,4.23,[125.63,492.29,125.92,486.39,126.24,486.41,125.94,492.31]],[8,4.23,[126.42,478.38,127.05,472.53,127.37,472.57,126.74,478.42]],[8.03,4.23,[127.05,472.53,127.68,466.68,128,466.72,127.37,472.57]],[8.06,4.23,[127.68,466.68,128.31,460.83,128.63,460.87,128,466.72]],[8.1,4.23,[128.31,460.83,128.94,454.98,129.26,455.02,128.63,460.87]],[8.14,4.23,[128.94,454.98,129.47,449.73,129.78,449.77,129.26,455.02]],[8.18,4.23,[129.47,449.73,129.99,444.48,130.31,444.52,129.78,449.77]],[8.22,4.23,[129.99,444.48,130.52,439.23,130.83,439.27,130.31,444.52]],[8.26,4.23,[130.52,439.23,131.04,433.98,131.36,434.02,130.83,439.27]],[8.26,4.23,[131.2,434.16,125.76,434.08,125.76,433.76,131.2,433.84]],[8.24,4.23,[125.76,434.08,120.32,434,120.32,433.68,125.76,433.76]],[8.2,4.23,[120.32,434,114.88,433.92,114.88,433.6,120.32,433.68]],[8.18,4.23,[114.88,433.92,109.44,433.84,109.44,433.52,114.88,433.6]],[8.16,4.23,[109.44,433.84,104,433.76,104,433.44,109.44,433.52]],[8.96,5,[125.73,486.3,125.73,485.2,126.83,485.2,126.83,486.3]],[9,5,[125.73,479.6,125.73,478.5,126.83,478.5,126.83,479.6]],[8.96,3.2,[125.93,485.25,125.93,482.3,126.13,482.3,126.13,485.25]],[8.98,3.2,[123.05,480.21,125.96,479.47,126,479.63,123.09,480.37]],[8.46,2.6,[121.91,556.05,121.91,555.35,122.61,555.35,122.61,556.05]],[8.5,2.6,[121.91,551.85,121.91,551.15,122.61,551.15,122.61,551.85]],[8.47,1,[122.76,554.55,122.76,554.45,124.86,554.45,124.86,554.55]],[8.49,1,[122.76,552.55,122.76,552.45,124.86,552.45,124.86,552.55]],[7.94,3,[121.69,560.29,121.86,555.89,122.46,555.91,122.29,560.31]],[7.9,3,[121.67,564.8,121.7,560,122.3,560,122.27,564.8]],[7.86,3,[121.65,569.3,121.67,564.5,122.27,564.5,122.25,569.3]],[7.84,3,[118.91,573.61,121.69,568.85,122.21,569.15,119.43,573.91]],[7.78,3,[119,578.3,119.02,573.5,119.62,573.5,119.6,578.3]],[7.76,3,[118.97,582.8,119,578,119.6,578,119.57,582.8]],[7.72,3,[118.94,587.3,118.97,582.5,119.57,582.5,119.54,587.3]],[7.68,3,[118.92,591.8,118.95,587,119.55,587,119.52,591.8]],[7.64,3,[118.89,596.3,118.92,591.5,119.52,591.5,119.49,596.3]],[7.59,3,[118.87,600.8,118.89,596,119.49,596,119.47,600.8]],[7.56,3,[118.84,605.3,118.87,600.5,119.47,600.5,119.44,605.3]],[7.5,3,[118.82,609.8,118.84,605,119.44,605,119.42,609.8]],[7.44,3,[118.79,614.3,118.82,609.5,119.42,609.5,119.39,614.3]],[7.4,3,[118.76,618.8,118.79,614,119.39,614,119.36,618.8]],[7.34,3,[118.74,623.3,118.77,618.5,119.37,618.5,119.34,623.3]],[7.3,3,[118.72,627.3,118.74,623,119.34,623,119.32,627.3]],[8.4,4,[105.9,564.9,106.1,564.9,106.1,565.1,105.9,565.1]],[8.34,4,[105.9,571.9,106.1,571.9,106.1,572.1,105.9,572.1]],[8.28,4,[105.9,578.9,106.1,578.9,106.1,579.1,105.9,579.1]],[8.22,4,[105.9,585.9,106.1,585.9,106.1,586.1,105.9,586.1]],[8.4,4,[111.4,564.9,111.6,564.9,111.6,565.1,111.4,565.1]],[8.34,4,[111.4,571.9,111.6,571.9,111.6,572.1,111.4,572.1]],[8.28,4,[111.4,578.9,111.6,578.9,111.6,579.1,111.4,579.1]],[8.22,4,[111.4,585.9,111.6,585.9,111.6,586.1,111.4,586.1]],[8.4,4,[116.9,564.9,117.1,564.9,117.1,565.1,116.9,565.1]],[8.34,4,[116.9,571.9,117.1,571.9,117.1,572.1,116.9,572.1]],[8.28,4,[116.9,578.9,117.1,578.9,117.1,579.1,116.9,579.1]],[8.22,4,[116.9,585.9,117.1,585.9,117.1,586.1,116.9,586.1]],[8.3,1.5,[107,570,109.4,570,109.4,583,107,583]],[8.8,2.4,[125.52,511.5,125.52,505.7,126.22,505.7,126.22,511.5]],[8.77,2.5,[126.97,511.5,126.97,511.4,127.07,511.4,127.07,511.5]],[8.8,2.5,[126.97,505.8,126.97,505.7,127.07,505.7,127.07,505.8]],[8.87,2.4,[126,501.9,126,496.1,126.7,496.1,126.7,501.9]],[8.83,2.5,[127.45,501.9,127.45,501.8,127.55,501.8,127.55,501.9]],[8.89,2.5,[127.45,496.2,127.45,496.1,127.55,496.1,127.55,496.2]],[8.6,.9,[44.01,515.88,60.01,516.88,59.99,517.12,43.99,516.12]],[8.64,.9,[43.99,511.88,59.99,510.88,60.01,511.12,44.01,512.12]],[8.64,.9,[59.88,517,59.88,505,60.12,505,60.12,517]],[12.99,.95,[120.9,602.5,165.3,602.5,165.3,605.5,120.9,605.5],1],[7.76,5.56,[121.04,602.54,121.56,602.54,121.56,603.06,121.04,603.06]],[7.76,5.56,[121.04,604.94,121.56,604.94,121.56,605.46,121.04,605.46]],[7.72,5.6,[126.34,602.54,126.86,602.54,126.86,603.06,126.34,603.06]],[7.7,5.62,[126.34,604.94,126.86,604.94,126.86,605.46,126.34,605.46]],[7.87,5.45,[159.34,602.54,159.86,602.54,159.86,603.06,159.34,603.06]],[7.85,5.47,[159.34,604.94,159.86,604.94,159.86,605.46,159.34,605.46]],[7.9,5.42,[164.64,602.54,165.16,602.54,165.16,603.06,164.64,603.06]],[7.88,5.44,[164.64,604.94,165.16,604.94,165.16,605.46,164.64,605.46]],[8.04,.6,[121.3,602.62,126.6,602.62,126.6,605.38,121.3,605.38]],[8.18,.6,[159.6,602.62,164.9,602.62,164.9,605.38,159.6,605.38]],[8.16,.36,[142,601.8,144,601.8,144,606.2,142,606.2]],[8.16,5,[142.55,603.55,143.45,603.55,143.45,604.45,142.55,604.45]],[13.84,1.5,[126.8,605.44,159.4,605.44,159.4,605.68,126.8,605.68],1],[13.84,1.5,[126.8,602.32,159.4,602.32,159.4,602.56,126.8,602.56],1],[13.94,1.15,[120.87,602.5,121.03,602.5,121.03,605.5,120.87,605.5],1],[13.94,1.15,[165.17,602.5,165.33,602.5,165.33,605.5,165.17,605.5],1],[13.17,.5,[123.9,605.5,126.8,605.5,126.8,606,123.9,606],1],[12.9,.5,[123.9,606,126.8,606,126.8,606.5,123.9,606.5],1],[12.64,.5,[123.9,606.5,126.8,606.5,126.8,607,123.9,607],1],[12.37,.5,[123.9,607,126.8,607,126.8,607.5,123.9,607.5],1],[12.1,.5,[123.9,607.5,126.8,607.5,126.8,608,123.9,608],1],[11.83,.5,[123.9,608,126.8,608,126.8,608.5,123.9,608.5],1],[11.56,.5,[123.9,608.5,126.8,608.5,126.8,609,123.9,609],1],[11.29,.5,[123.9,609,126.8,609,126.8,609.5,123.9,609.5],1],[11.03,.5,[123.9,609.5,126.8,609.5,126.8,610,123.9,610],1],[10.76,.5,[123.9,610,126.8,610,126.8,610.5,123.9,610.5],1],[10.49,.5,[123.9,610.5,126.8,610.5,126.8,611,123.9,611],1],[10.22,.5,[123.9,611,126.8,611,126.8,611.5,123.9,611.5],1],[9.95,.5,[123.9,611.5,126.8,611.5,126.8,612,123.9,612]],[9.69,.5,[123.9,612,126.8,612,126.8,612.5,123.9,612.5]],[9.42,.5,[123.9,612.5,126.8,612.5,126.8,613,123.9,613]],[9.15,.5,[123.9,613,126.8,613,126.8,613.5,123.9,613.5]],[8.88,.5,[123.9,613.5,126.8,613.5,126.8,614,123.9,614]],[8.61,.5,[123.9,614,126.8,614,126.8,614.5,123.9,614.5]],[8.34,.5,[123.9,614.5,126.8,614.5,126.8,615,123.9,615]],[8.08,.5,[123.9,615,126.8,615,126.8,615.5,123.9,615.5]],[7.81,.5,[123.9,615.5,126.8,615.5,126.8,616,123.9,616]],[7.54,.5,[123.9,616,126.8,616,126.8,616.5,123.9,616.5]],[12.87,2.22,[124.1,605.5,123.9,605.5,123.9,607.5,124.1,607.5],1],[11.79,2.22,[124.1,607.5,123.9,607.5,123.9,609.5,124.1,609.5],1],[10.72,2.22,[124.1,609.5,123.9,609.5,123.9,611.5,124.1,611.5],1],[9.65,2.22,[124.1,611.5,123.9,611.5,123.9,613.5,124.1,613.5]],[8.58,2.22,[124.1,613.5,123.9,613.5,123.9,615.5,124.1,615.5]],[8.04,2.22,[124.1,615.5,123.9,615.5,123.9,616.5,124.1,616.5]],[12.87,2.22,[126.6,605.5,126.8,605.5,126.8,607.5,126.6,607.5],1],[11.79,2.22,[126.6,607.5,126.8,607.5,126.8,609.5,126.6,609.5],1],[10.72,2.22,[126.6,609.5,126.8,609.5,126.8,611.5,126.6,611.5],1],[9.65,2.22,[126.6,611.5,126.8,611.5,126.8,613.5,126.6,613.5]],[8.58,2.22,[126.6,613.5,126.8,613.5,126.8,615.5,126.6,615.5]],[8.04,2.22,[126.6,615.5,126.8,615.5,126.8,616.5,126.6,616.5]],[7.65,2.54,[125.06,610.76,125.54,610.76,125.54,611.24,125.06,611.24]],[13.17,.5,[123.9,602,126.8,602,126.8,602.5,123.9,602.5],1],[12.9,.5,[123.9,601.5,126.8,601.5,126.8,602,123.9,602],1],[12.64,.5,[123.9,601,126.8,601,126.8,601.5,123.9,601.5],1],[12.37,.5,[123.9,600.5,126.8,600.5,126.8,601,123.9,601],1],[12.1,.5,[123.9,600,126.8,600,126.8,600.5,123.9,600.5],1],[11.83,.5,[123.9,599.5,126.8,599.5,126.8,600,123.9,600],1],[11.56,.5,[123.9,599,126.8,599,126.8,599.5,123.9,599.5],1],[11.29,.5,[123.9,598.5,126.8,598.5,126.8,599,123.9,599],1],[11.03,.5,[123.9,598,126.8,598,126.8,598.5,123.9,598.5],1],[10.76,.5,[123.9,597.5,126.8,597.5,126.8,598,123.9,598],1],[10.49,.5,[123.9,597,126.8,597,126.8,597.5,123.9,597.5],1],[10.22,.5,[123.9,596.5,126.8,596.5,126.8,597,123.9,597]],[12.87,2.22,[124.1,600.5,123.9,600.5,123.9,602.5,124.1,602.5],1],[11.79,2.22,[124.1,598.5,123.9,598.5,123.9,600.5,124.1,600.5],1],[10.72,2.22,[124.1,596.5,123.9,596.5,123.9,598.5,124.1,598.5],1],[12.87,2.22,[126.6,600.5,126.8,600.5,126.8,602.5,126.6,602.5],1],[11.79,2.22,[126.6,598.5,126.8,598.5,126.8,600.5,126.6,600.5],1],[10.72,2.22,[126.6,596.5,126.8,596.5,126.8,598.5,126.6,598.5],1],[10.32,.4,[120.9,594.1,126.8,594.1,126.8,596.5,120.9,596.5],1],[7.83,2.24,[123.56,594.96,124.24,594.96,124.24,595.64,123.56,595.64]],[9.96,.5,[120.9,596.5,123.7,596.5,123.7,597.06,120.9,597.06]],[9.69,.5,[120.9,597.06,123.7,597.06,123.7,597.62,120.9,597.62]],[9.43,.5,[120.9,597.62,123.7,597.62,123.7,598.18,120.9,598.18]],[9.17,.5,[120.9,598.18,123.7,598.18,123.7,598.74,120.9,598.74]],[8.9,.5,[120.9,598.74,123.7,598.74,123.7,599.3,120.9,599.3]],[8.64,.5,[120.9,599.3,123.7,599.3,123.7,599.86,120.9,599.86]],[8.37,.5,[120.9,599.86,123.7,599.86,123.7,600.42,120.9,600.42]],[8.11,.5,[120.9,600.42,123.7,600.42,123.7,600.98,120.9,600.98]],[7.84,.5,[120.9,600.98,123.7,600.98,123.7,601.54,120.9,601.54]],[7.58,.5,[120.9,601.54,123.7,601.54,123.7,602.1,120.9,602.1]],[9.67,2.21,[121.1,596.5,120.9,596.5,120.9,598.74,121.1,598.74]],[8.61,2.21,[121.1,598.74,120.9,598.74,120.9,600.98,121.1,600.98]],[8.08,2.21,[121.1,600.98,120.9,600.98,120.9,602.1,121.1,602.1]],[9.67,2.21,[123.5,596.5,123.7,596.5,123.7,598.74,123.5,598.74]],[8.61,2.21,[123.5,598.74,123.7,598.74,123.7,600.98,123.5,600.98]],[8.08,2.21,[123.5,600.98,123.7,600.98,123.7,602.1,123.5,602.1]],[10.72,1.15,[120.9,594.05,126.8,594.05,126.8,594.2,120.9,594.2],1],[10.72,1.15,[120.85,594.1,121,594.1,121,596.5,120.85,596.5],1],[10.72,1.15,[126.7,594.1,126.85,594.1,126.85,596.5,126.7,596.5],1],[13.17,.5,[159.5,605.5,162.3,605.5,162.3,606,159.5,606],1],[12.9,.5,[159.5,606,162.3,606,162.3,606.5,159.5,606.5],1],[12.63,.5,[159.5,606.5,162.3,606.5,162.3,607,159.5,607],1],[12.36,.5,[159.5,607,162.3,607,162.3,607.5,159.5,607.5],1],[12.09,.5,[159.5,607.5,162.3,607.5,162.3,608,159.5,608],1],[11.83,.5,[159.5,608,162.3,608,162.3,608.5,159.5,608.5],1],[11.56,.5,[159.5,608.5,162.3,608.5,162.3,609,159.5,609],1],[11.29,.5,[159.5,609,162.3,609,162.3,609.5,159.5,609.5],1],[11.02,.5,[159.5,609.5,162.3,609.5,162.3,610,159.5,610],1],[10.75,.5,[159.5,610,162.3,610,162.3,610.5,159.5,610.5],1],[10.48,.5,[159.5,610.5,162.3,610.5,162.3,611,159.5,611],1],[10.21,.5,[159.5,611,162.3,611,162.3,611.5,159.5,611.5],1],[9.94,.5,[159.5,611.5,162.3,611.5,162.3,612,159.5,612]],[9.67,.5,[159.5,612,162.3,612,162.3,612.5,159.5,612.5]],[9.4,.5,[159.5,612.5,162.3,612.5,162.3,613,159.5,613]],[9.13,.5,[159.5,613,162.3,613,162.3,613.5,159.5,613.5]],[8.87,.5,[159.5,613.5,162.3,613.5,162.3,614,159.5,614]],[8.6,.5,[159.5,614,162.3,614,162.3,614.5,159.5,614.5]],[8.33,.5,[159.5,614.5,162.3,614.5,162.3,615,159.5,615]],[8.06,.5,[159.5,615,162.3,615,162.3,615.5,159.5,615.5]],[7.79,.5,[159.5,615.5,162.3,615.5,162.3,616,159.5,616]],[7.52,.5,[159.5,616,162.3,616,162.3,616.5,159.5,616.5]],[12.86,2.23,[159.7,605.5,159.5,605.5,159.5,607.5,159.7,607.5],1],[11.79,2.23,[159.7,607.5,159.5,607.5,159.5,609.5,159.7,609.5],1],[10.71,2.23,[159.7,609.5,159.5,609.5,159.5,611.5,159.7,611.5],1],[9.63,2.23,[159.7,611.5,159.5,611.5,159.5,613.5,159.7,613.5]],[8.56,2.23,[159.7,613.5,159.5,613.5,159.5,615.5,159.7,615.5]],[8.02,2.23,[159.7,615.5,159.5,615.5,159.5,616.5,159.7,616.5]],[12.86,2.23,[162.1,605.5,162.3,605.5,162.3,607.5,162.1,607.5],1],[11.79,2.23,[162.1,607.5,162.3,607.5,162.3,609.5,162.1,609.5],1],[10.71,2.23,[162.1,609.5,162.3,609.5,162.3,611.5,162.1,611.5],1],[9.63,2.23,[162.1,611.5,162.3,611.5,162.3,613.5,162.1,613.5]],[8.56,2.23,[162.1,613.5,162.3,613.5,162.3,615.5,162.1,615.5]],[8.02,2.23,[162.1,615.5,162.3,615.5,162.3,616.5,162.1,616.5]],[7.8,2.39,[160.66,610.76,161.14,610.76,161.14,611.24,160.66,611.24]],[13.18,.5,[159.5,602,162.3,602,162.3,602.5,159.5,602.5],1],[12.93,.5,[159.5,601.5,162.3,601.5,162.3,602,159.5,602],1],[12.67,.5,[159.5,601,162.3,601,162.3,601.5,159.5,601.5],1],[12.41,.5,[159.5,600.5,162.3,600.5,162.3,601,159.5,601],1],[12.16,.5,[159.5,600,162.3,600,162.3,600.5,159.5,600.5],1],[11.9,.5,[159.5,599.5,162.3,599.5,162.3,600,159.5,600],1],[11.65,.5,[159.5,599,162.3,599,162.3,599.5,159.5,599.5],1],[11.39,.5,[159.5,598.5,162.3,598.5,162.3,599,159.5,599],1],[11.13,.5,[159.5,598,162.3,598,162.3,598.5,159.5,598.5],1],[10.88,.5,[159.5,597.5,162.3,597.5,162.3,598,159.5,598],1],[10.62,.5,[159.5,597,162.3,597,162.3,597.5,159.5,597.5],1],[10.36,.5,[159.5,596.5,162.3,596.5,162.3,597,159.5,597]],[10.11,.5,[159.5,596,162.3,596,162.3,596.5,159.5,596.5]],[9.85,.5,[159.5,595.5,162.3,595.5,162.3,596,159.5,596]],[9.59,.5,[159.5,595,162.3,595,162.3,595.5,159.5,595.5]],[9.34,.5,[159.5,594.5,162.3,594.5,162.3,595,159.5,595]],[9.08,.5,[159.5,594,162.3,594,162.3,594.5,159.5,594.5]],[8.83,.5,[159.5,593.5,162.3,593.5,162.3,594,159.5,594]],[8.57,.5,[159.5,593,162.3,593,162.3,593.5,159.5,593.5]],[8.31,.5,[159.5,592.5,162.3,592.5,162.3,593,159.5,593]],[8.06,.5,[159.5,592,162.3,592,162.3,592.5,159.5,592.5]],[7.8,.5,[159.5,591.5,162.3,591.5,162.3,592,159.5,592]],[12.91,2.18,[159.7,600.5,159.5,600.5,159.5,602.5,159.7,602.5],1],[11.89,2.18,[159.7,598.5,159.5,598.5,159.5,600.5,159.7,600.5],1],[10.86,2.18,[159.7,596.5,159.5,596.5,159.5,598.5,159.7,598.5],1],[9.84,2.18,[159.7,594.5,159.5,594.5,159.5,596.5,159.7,596.5]],[8.81,2.18,[159.7,592.5,159.5,592.5,159.5,594.5,159.7,594.5]],[8.3,2.18,[159.7,591.5,159.5,591.5,159.5,592.5,159.7,592.5]],[12.91,2.18,[162.1,600.5,162.3,600.5,162.3,602.5,162.1,602.5],1],[11.89,2.18,[162.1,598.5,162.3,598.5,162.3,600.5,162.1,600.5],1],[10.86,2.18,[162.1,596.5,162.3,596.5,162.3,598.5,162.1,598.5],1],[9.84,2.18,[162.1,594.5,162.3,594.5,162.3,596.5,162.1,596.5]],[8.81,2.18,[162.1,592.5,162.3,592.5,162.3,594.5,162.1,594.5]],[8.3,2.18,[162.1,591.5,162.3,591.5,162.3,592.5,162.1,592.5]],[7.94,2.25,[160.66,596.76,161.14,596.76,161.14,597.24,160.66,597.24]],[13.94,1.15,[121,605.42,123.8,605.42,123.8,605.58,121,605.58],1],[13.94,1.15,[162.4,602.42,165.3,602.42,165.3,602.58,162.4,602.58],1],[13.94,1.15,[162.4,605.42,165.3,605.42,165.3,605.58,162.4,605.58],1],[13.94,1.15,[121,602.42,123.8,602.42,123.8,602.58,121,602.58],1],[7.8,11.4,[44,502,44,436,18,436,18,502]],[7.4,8.4,[29.5,553,29.5,519,-3.5,519,-3.5,553]],[8.26,2.3,[29.1,556.2,29.1,553.8,31.1,553.8,31.1,556.2]],[7.4,6,[29.4,519,29.9,519,32.9,515.6,32.4,515.6]],[7.14,14.4,[60,609,87,609,87,589,60,589]],[8.88,3,[54,392.7,57.2,390.85,57.2,387.15,54,385.3,50.8,387.15,50.8,390.85]],[8.96,2.7,[98.13,468.81,100.94,466.89,103.59,470.77,100.78,472.69]],[8.96,15.8,[102.36,471.98,103.02,471.53,103.69,472.52,103.03,472.97]],[9.12,2.7,[109.9,448.9,107.9,446.16,111.7,443.39,113.7,446.14]],[9.14,19,[112.94,444.59,112.47,443.94,113.44,443.23,113.91,443.88]],[8.84,1.25,[112,463.76,114.39,462.38,114.39,459.62,112,458.24,109.61,459.62,109.61,462.38]],[8.88,.94,[118,457.92,119.66,456.96,119.66,455.04,118,454.08,116.34,455.04,116.34,456.96]],[8.82,1.07,[93,460.28,94.97,459.14,94.97,456.86,93,455.72,91.03,456.86,91.03,459.14]],[8.66,.88,[108,494.04,109.77,493.02,109.77,490.98,108,489.96,106.23,490.98,106.23,493.02]],[8.92,.9,[83.5,475.55,92.5,475.55,92.5,476.45,83.5,476.45]],[8.92,.9,[83.5,477.75,92.5,477.75,92.5,478.65,83.5,478.65]],[8.9,.9,[84.5,479.75,93.5,479.75,93.5,480.65,84.5,480.65]],[8.94,.9,[111.5,479.55,120.5,479.55,120.5,480.45,111.5,480.45]],[8.8,2.7,[111.6,508,111.6,502,114,502,114,508]],[7.95,4.1,[57,476,66,476,66,440,57,440]],[8.1,4.1,[64,436,72,436,72,414,64,414]]],buspark:[[5.12,12.6,[119.4,787.6,119.4,752,97.8,752,97.8,787.6]],[6.12,12.6,[98,784.2,105.6,784.2,105.6,789,98,789]],[6.56,6,[93.3,718.3,94.7,718.3,94.7,719.7,93.3,719.7]],[6.38,5,[113.12,741.62,112.38,741.12,112.88,740.38,113.62,740.88]],[6.4,5,[102.6,737.7,101.8,737.1,102.4,736.3,103.2,736.9]],[6.58,3,[108.62,718.09,108.53,717.91,108.72,717.82,108.8,718]],[6.62,3,[107.28,715.18,107.2,715,107.38,714.91,107.47,715.09]],[6.63,3.6,[99.95,714.14,98.86,710.92,99.05,710.86,100.14,714.08]],[6.19,2.6,[58,703.73,86.4,703.93,86.4,703.67,58,703.47]],[6.02,2.6,[86.27,704,86.27,722,86.53,722,86.53,704]],[5.74,2.6,[86.27,731,86.27,749,86.53,749,86.53,731]],[6.17,2.6,[40,703.53,52,703.63,52,703.37,40,703.27]],[6.75,.35,[102,701.2,119,701.2,119,705.4,102,705.4]],[6.77,1.1,[102,701.2,113,701.2,113,701.38,102,701.38]],[6.72,1.1,[102,705.22,113,705.22,113,705.4,102,705.4]],[6.75,1.1,[102,701.2,102.18,701.2,102.18,705.4,102,705.4]],[6.75,.9,[104.2,702.7,106.3,702.7,106.3,703.9,104.2,703.9]],[5.56,4,[42.5,714.6,83,714.6,83,709.6,42.5,709.6]],[6.22,.62,[27.63,733.47,28.96,736.8,28.56,736.97,27.22,733.64]],[6.14,.62,[31.19,742.36,32.53,745.69,32.12,745.85,30.79,742.52]],[6.08,.62,[34.76,751.24,36.1,754.57,35.69,754.73,34.35,751.41]],[6.02,.62,[38.33,760.12,39.66,763.45,39.26,763.62,37.92,760.29]],[5.98,.62,[41.89,769.01,43.23,772.34,42.82,772.5,41.49,769.17]],[5.94,.62,[45.46,777.89,46.8,781.22,46.39,781.38,45.05,778.06]],[6.04,.2,[28.87,732.33,50.27,785.63,46.93,786.97,25.53,733.67]],[5.88,.62,[49.42,789.6,49.39,793.07,48.95,793.07,48.98,789.6]],[5.83,.62,[49.35,798.93,49.32,802.4,48.88,802.4,48.91,798.93]],[5.78,.62,[49.28,808.27,49.26,811.73,48.82,811.73,48.84,808.27]],[5.82,.2,[51,789.01,50.8,817.01,47.2,816.99,47.4,788.99]],[5.74,.62,[49.11,818.1,49.05,821.4,48.62,821.4,48.67,818.1]],[5.68,.62,[48.96,827.1,48.9,830.4,48.47,830.4,48.52,827.1]],[5.64,.62,[48.81,836.1,48.75,839.4,48.32,839.4,48.37,836.1]],[5.6,.62,[48.66,845.1,48.6,848.4,48.17,848.4,48.22,845.1]],[5.56,.62,[48.51,854.1,48.45,857.4,48.02,857.4,48.07,854.1]],[5.52,.62,[48.36,863.1,48.3,866.4,47.87,866.4,47.92,863.1]],[5.62,.2,[50.7,817.53,49.8,871.53,46.2,871.47,47.1,817.47]],[6.45,.2,[47.5,721.2,83,721.2,83,723.6,47.5,723.6]],[6.31,.62,[50.6,730.78,53.97,730.78,53.97,731.22,50.6,731.22]],[6.34,.62,[59.74,730.78,63.11,730.78,63.11,731.22,59.74,731.22]],[6.36,.62,[68.89,730.78,72.26,730.78,72.26,731.22,68.89,731.22]],[6.38,.62,[78.03,730.78,81.4,730.78,81.4,731.22,78.03,731.22]],[6.36,.2,[50,729.8,82,729.8,82,732.2,50,732.2]],[6.22,.62,[54.1,740.78,57.65,740.78,57.65,741.22,54.1,741.22]],[6.25,.62,[63.6,740.78,67.15,740.78,67.15,741.22,63.6,741.22]],[6.26,.62,[73.1,740.78,76.65,740.78,76.65,741.22,73.1,741.22]],[6.26,.2,[53.5,739.8,82,739.8,82,742.2,53.5,742.2]],[6.18,.62,[58.1,750.38,61.45,750.38,61.45,750.82,58.1,750.82]],[6.2,.62,[67.2,750.38,70.55,750.38,70.55,750.82,67.2,750.82]],[6.2,.62,[76.3,750.38,79.65,750.38,79.65,750.82,76.3,750.82]],[6.2,.2,[57.5,749.4,84.8,749.4,84.8,751.8,57.5,751.8]],[4.86,4.3,[67.4,806.2,77.6,806.2,77.6,797.4,67.4,797.4]],[4.9,4.1,[54.4,794.8,64.8,794.8,64.8,790.4,54.4,790.4]],[4.86,4,[54.4,799,58,799,58,794.8,54.4,794.8]],[4.92,4,[109,804.8,114.6,804.8,114.6,800.8,109,800.8]],[5.86,2.5,[81.6,805.77,79.84,803.35,80,803.23,81.76,805.65]],[4.76,6.5,[98.7,849.4,114.5,849.4,114.5,818.6,98.7,818.6]],[5.84,2.5,[108.95,818.6,108.45,818.6,108.45,816.2,108.95,816.2]],[5.83,2.5,[104.75,818.6,104.25,818.6,104.25,816.2,104.75,816.2]],[4.61,6.5,[98.5,876.4,115.1,876.4,115.1,854.2,98.5,854.2]],[5.68,2.5,[109.15,854.2,108.65,854.2,108.65,851.8,109.15,851.8]],[5.66,2.5,[104.95,854.2,104.45,854.2,104.45,851.8,104.95,851.8]],[5.58,1.2,[95.44,877,95.44,860,95.76,860,95.76,877]],[5.66,1.2,[95.44,860,95.44,840,95.76,840,95.76,860]],[5.76,1.2,[95.44,840,95.44,820,95.76,820,95.76,840]],[5.83,1.2,[95.44,820,95.44,807.5,95.76,807.5,95.76,820]],[5.88,1.2,[95.45,807.45,97.05,802.15,97.35,802.25,95.75,807.55]],[5.92,1.2,[97.09,802.08,100.49,799.08,100.71,799.32,97.31,802.32]],[5.93,1.2,[100.56,799.05,104.96,797.85,105.04,798.15,100.64,799.35]],[5.94,1.2,[105,797.84,116.5,797.84,116.5,798.16,105,798.16]],[5.1,2.2,[94.4,804,94.6,804,94.6,875,94.4,875]]],hat:[[15.02,8.75,[24,-484,15,-554,4.88,-552.7,13.88,-482.7]],[15.52,1,[24,-484,15,-554,16.54,-554.2,25.54,-484.2]],[15.84,.5,[25.54,-484.2,16.54,-554.2,16.87,-554.24,25.87,-484.24]],[15.66,.5,[25.87,-484.24,16.87,-554.24,17.21,-554.28,26.21,-484.28]],[15.48,.5,[26.21,-484.28,17.21,-554.28,17.55,-554.33,26.55,-484.33]],[15.3,.5,[26.55,-484.33,17.55,-554.33,17.89,-554.37,26.89,-484.37]],[15.12,.5,[26.89,-484.37,17.89,-554.37,18.22,-554.41,27.22,-484.41]],[20.02,.75,[25.2,-484.15,16.2,-554.15,16.34,-554.17,25.34,-484.17],1],[19.84,.18,[24,-484,15,-554,16.34,-554.17,25.34,-484.17],1],[14.98,8.75,[16.2,-559,10,-610,-1.52,-608.6,4.68,-557.6]],[23.73,3.65,[16.2,-559,14.13,-576,2.62,-574.6,4.68,-557.6],1],[15.48,1,[16.2,-559,10,-610,11.54,-610.19,17.74,-559.19]],[15.8,.5,[17.74,-559.19,11.54,-610.19,11.88,-610.23,18.08,-559.23]],[15.62,.5,[18.08,-559.23,11.88,-610.23,12.21,-610.27,18.41,-559.27]],[15.44,.5,[18.41,-559.27,12.21,-610.27,12.55,-610.31,18.75,-559.31]],[15.26,.5,[18.75,-559.31,12.55,-610.31,12.89,-610.35,19.09,-559.35]],[19.98,.75,[17.4,-559.15,11.2,-610.15,11.34,-610.16,17.54,-559.16],1],[19.8,.18,[16.2,-559,10,-610,11.34,-610.16,17.54,-559.16],1],[15.33,4.2,[32.4,-567,32.4,-534.4,39,-534.4,39,-567]],[15.33,1,[32.4,-567,32.4,-534.4,30.9,-534.4,30.9,-567]],[15.33,.78,[30.9,-567,30.9,-534.4,30.54,-534.4,30.54,-567]],[14.92,11.6,[42.2,-577.4,43.9,-558.2,54.26,-559.12,52.56,-578.32]]],golpark:[[26.15,9.5,[326.5,-1140.6,341.5,-1140.6,341.5,-1154,326.5,-1154]],[26.02,14.4,[333.9,-1131.6,334.6,-1119.2,347.18,-1119.91,346.48,-1132.31]],[25.72,11.4,[335.2,-1118.9,336.2,-1112.2,346.58,-1113.75,345.58,-1120.45]],[25.62,11,[336.3,-1111.9,337.6,-1104.6,347.05,-1106.28,345.75,-1113.58]],[25.14,17.6,[295.2,-1091.4,291.2,-1106.2,274.79,-1101.76,278.79,-1086.96]],[26.09,2.5,[258,-1121.8,261.5,-1121.85,261.5,-1121.65,258,-1121.6]],[26.1,2.5,[261.5,-1121.85,265,-1121.9,265,-1121.7,261.5,-1121.65]],[26.1,2.5,[265,-1121.9,268.5,-1121.95,268.5,-1121.75,265,-1121.7]],[26.1,2.5,[268.5,-1121.95,272,-1122,272,-1121.8,268.5,-1121.75]],[26.12,2.5,[272,-1122,275.5,-1122.05,275.5,-1121.85,272,-1121.8]],[26.12,2.5,[275.5,-1122.05,279,-1122.1,279,-1121.9,275.5,-1121.85]],[25.23,3.9,[279.6,-1120.8,289.6,-1120.8,289.6,-1126.8,279.6,-1126.8]],[25.41,4.5,[269.8,-1132,279.2,-1132,279.2,-1141,269.8,-1141]],[26.32,4,[275.46,-1147.33,276.46,-1147.45,276.57,-1146.45,275.58,-1146.33]],[26.35,4,[281.67,-1147.67,282.66,-1147.79,282.78,-1146.8,281.79,-1146.68]],[26.32,1.75,[278.76,-1147.57,279.55,-1147.67,279.63,-1146.97,278.84,-1146.88]],[26.14,2.1,[270,-1130.7,276.4,-1130.7,276.4,-1130.5,270,-1130.5]],[26.29,1.35,[287.45,-1136,287.75,-1136,286.75,-1140,286.45,-1140]],[26.32,1.35,[286.45,-1140,286.75,-1140,285.75,-1145,285.45,-1145]],[26.47,1.35,[285.45,-1145,285.75,-1145,284.95,-1149.6,284.65,-1149.6]],[26.34,.5,[326.6,-1139.8,329.4,-1139.8,329.4,-1137.4,326.6,-1137.4]]],campus:[[25.86,11.95,[395,-1050.7,441.5,-1050.7,441.5,-1061.5,395,-1061.5]],[26.36,1,[395,-1048.5,441.5,-1048.5,441.5,-1050.7,395,-1050.7]],[25.87,10.35,[395,-1048.75,395.4,-1048.75,395.4,-1048.34,395,-1048.34]],[26,10.35,[402.55,-1048.75,402.95,-1048.75,402.95,-1048.34,402.55,-1048.34]],[26.12,10.35,[410.3,-1048.75,410.7,-1048.75,410.7,-1048.34,410.3,-1048.34]],[26.25,10.35,[418.05,-1048.75,418.45,-1048.75,418.45,-1048.34,418.05,-1048.34]],[26.38,10.35,[425.8,-1048.75,426.2,-1048.75,426.2,-1048.34,425.8,-1048.34]],[26.53,10.35,[433.55,-1048.75,433.95,-1048.75,433.95,-1048.34,433.55,-1048.34]],[26.7,10.35,[441.1,-1048.75,441.5,-1048.75,441.5,-1048.34,441.1,-1048.34]],[26.9,11.35,[446.4,-1050,462,-1050,462,-1063.6,446.4,-1063.6]],[26.31,11.95,[450.2,-1002.4,466.4,-1002.4,466.4,-1048.6,450.2,-1048.6]],[26.81,1,[448,-1002.4,450.2,-1002.4,450.2,-1048.6,448,-1048.6]],[26.87,10.35,[448.25,-1048.6,448.25,-1048.2,447.84,-1048.2,447.84,-1048.6]],[26.7,10.35,[448.25,-1041.1,448.25,-1040.7,447.84,-1040.7,447.84,-1041.1]],[26.51,10.35,[448.25,-1033.4,448.25,-1033,447.84,-1033,447.84,-1033.4]],[26.35,10.35,[448.25,-1025.7,448.25,-1025.3,447.84,-1025.3,447.84,-1025.7]],[26.19,10.35,[448.25,-1018,448.25,-1017.6,447.84,-1017.6,447.84,-1018]],[26.04,10.35,[448.25,-1010.3,448.25,-1009.9,447.84,-1009.9,447.84,-1010.3]],[25.89,10.35,[448.25,-1002.8,448.25,-1002.4,447.84,-1002.4,447.84,-1002.8]],[25.52,7.9,[375,-1049.4,394.4,-1049.4,394.4,-1060,375,-1060]],[25.67,2,[357.7,-1062.03,358.59,-1058.83,358.34,-1058.77,357.45,-1061.97]],[25.6,2,[358.59,-1058.83,359.48,-1055.63,359.23,-1055.57,358.34,-1058.77]],[25.54,2,[359.48,-1055.63,360.37,-1052.43,360.12,-1052.37,359.23,-1055.57]],[25.48,2,[360.37,-1052.43,361.26,-1049.23,361.01,-1049.17,360.12,-1052.37]],[25.41,2,[361.26,-1049.23,362.15,-1046.03,361.9,-1045.97,361.01,-1049.17]],[25.34,2,[362.15,-1046.03,363.04,-1042.83,362.79,-1042.77,361.9,-1045.97]],[25.27,2,[363.04,-1042.83,363.93,-1039.63,363.67,-1039.57,362.79,-1042.77]],[25.18,2,[363.93,-1039.63,364.81,-1036.43,364.56,-1036.37,363.67,-1039.57]],[25.12,2,[364.81,-1036.43,365.7,-1033.23,365.45,-1033.17,364.56,-1036.37]],[25.05,2,[365.7,-1033.23,366.59,-1030.03,366.34,-1029.97,365.45,-1033.17]],[24.98,2,[366.59,-1030.03,367.43,-1027.03,367.17,-1026.97,366.34,-1029.97]],[24.91,2,[367.43,-1027.03,368.26,-1024.03,368.01,-1023.97,367.17,-1026.97]],[24.84,2,[368.26,-1024.03,369.09,-1021.03,368.84,-1020.97,368.01,-1023.97]],[24.77,2,[369.09,-1021.03,369.93,-1018.03,369.67,-1017.97,368.84,-1020.97]],[24.71,2,[369.93,-1018.03,370.76,-1015.03,370.51,-1014.97,369.67,-1017.97]],[24.64,2,[370.76,-1015.03,371.59,-1012.03,371.34,-1011.97,370.51,-1014.97]],[24.58,2,[371.59,-1012.03,372.43,-1009.03,372.17,-1008.97,371.34,-1011.97]],[24.51,2,[372.43,-1009.03,373.26,-1006.03,373.01,-1005.97,372.17,-1008.97]],[24.45,2,[373.26,-1006.03,374.09,-1003.03,373.84,-1002.97,373.01,-1005.97]],[24.39,2,[374.09,-1003.03,374.93,-1000.03,374.67,-999.97,373.84,-1002.97]],[24.33,2,[374.93,-1000.03,375.77,-996.99,375.52,-996.93,374.67,-999.97]],[24.28,2,[375.77,-996.99,376.61,-993.95,376.36,-993.89,375.52,-996.93]],[24.23,2,[376.61,-993.95,377.46,-990.91,377.21,-990.85,376.36,-993.89]],[24.17,2,[377.46,-990.91,378.3,-987.87,378.05,-987.81,377.21,-990.85]],[24.12,2,[378.3,-987.87,379.15,-984.83,378.9,-984.77,378.05,-987.81]],[24.07,2,[379.15,-984.83,379.99,-981.79,379.74,-981.73,378.9,-984.77]],[24.01,2,[379.99,-981.79,380.84,-978.75,380.59,-978.69,379.74,-981.73]],[23.95,2,[380.84,-978.75,381.68,-975.71,381.43,-975.65,380.59,-978.69]],[23.9,2,[381.68,-975.71,382.53,-972.67,382.27,-972.61,381.43,-975.65]],[23.84,2,[382.53,-972.67,383.37,-969.63,383.12,-969.57,382.27,-972.61]],[23.31,2,[388.65,-950.62,389.29,-946.82,389.03,-946.78,388.39,-950.58]],[23.37,2,[389.29,-946.82,389.93,-943.02,389.67,-942.98,389.03,-946.78]],[23.58,4,[386.54,-959.42,386.77,-958.61,385.9,-958.36,385.67,-959.18]],[23.4,4,[388.7,-951.64,388.93,-950.82,388.06,-950.58,387.83,-951.39]],[22.98,4.2,[384.56,-969.2,384.56,-962.6,389.56,-962.6,389.56,-969.2]],[23.27,4.2,[394,-958.6,406,-958.6,406,-967,394,-967]],[23.49,7.6,[411,-955,431,-955,431,-962,411,-962]],[26,1.8,[372,-1065.73,375.92,-1065.76,375.92,-1065.5,372,-1065.47]],[26.06,1.8,[375.92,-1065.76,379.83,-1065.8,379.83,-1065.54,375.92,-1065.5]],[26.11,1.8,[379.83,-1065.8,383.75,-1065.83,383.75,-1065.57,379.83,-1065.54]],[26.17,1.8,[383.75,-1065.83,387.67,-1065.86,387.67,-1065.6,383.75,-1065.57]],[26.22,1.8,[387.67,-1065.86,391.58,-1065.9,391.58,-1065.64,387.67,-1065.6]],[26.28,1.8,[391.58,-1065.9,395.5,-1065.93,395.5,-1065.67,391.58,-1065.64]],[26.35,1.8,[395.5,-1065.93,399.42,-1065.96,399.42,-1065.7,395.5,-1065.67]],[26.41,1.8,[399.42,-1065.96,403.33,-1066,403.33,-1065.74,399.42,-1065.7]],[26.48,1.8,[403.33,-1066,407.25,-1066.03,407.25,-1065.77,403.33,-1065.74]],[26.6,1.8,[411.17,-1066.06,415.08,-1066.1,415.08,-1065.84,411.17,-1065.8]],[26.66,1.8,[415.08,-1066.1,419,-1066.13,419,-1065.87,415.08,-1065.84]],[26.74,1.8,[419,-1066.13,422.92,-1066.16,422.92,-1065.9,419,-1065.87]],[26.8,1.8,[422.92,-1066.16,426.83,-1066.2,426.83,-1065.94,422.92,-1065.9]],[26.86,1.8,[426.83,-1066.2,430.75,-1066.23,430.75,-1065.97,426.83,-1065.94]],[26.94,1.8,[430.75,-1066.23,434.67,-1066.26,434.67,-1066,430.75,-1065.97]],[27.01,1.8,[434.67,-1066.26,438.58,-1066.3,438.58,-1066.04,434.67,-1066]],[27.07,1.8,[438.58,-1066.3,442.5,-1066.33,442.5,-1066.07,438.58,-1066.04]],[27.17,1.8,[442.5,-1066.33,446.42,-1066.36,446.42,-1066.1,442.5,-1066.07]],[27.25,1.8,[446.42,-1066.36,450.33,-1066.4,450.33,-1066.14,446.42,-1066.1]],[27.35,1.8,[450.33,-1066.4,454.25,-1066.43,454.25,-1066.17,450.33,-1066.14]],[27.45,1.8,[454.25,-1066.43,458.17,-1066.46,458.17,-1066.2,454.25,-1066.17]],[27.55,1.8,[458.17,-1066.46,462.08,-1066.5,462.08,-1066.24,458.17,-1066.2]],[27.67,1.8,[462.08,-1066.5,466,-1066.53,466,-1066.27,462.08,-1066.24]],[25.8,.6,[415.7,-1037.3,418.3,-1037.3,418.3,-1034.7,415.7,-1034.7]],[25.18,.46,[409.09,-1021.83,410.75,-1022.53,410.91,-1022.17,409.25,-1021.47]],[24.74,.46,[403.14,-1007.66,404.63,-1008.67,404.86,-1008.34,403.37,-1007.33]],[25.72,.46,[427.86,-1026.91,428.51,-1025.23,428.14,-1025.09,427.49,-1026.77]],[25.54,.46,[434.14,-1012.91,434.26,-1011.12,433.86,-1011.09,433.74,-1012.88]],[24.88,2.8,[391.12,-1016.3,390.58,-1021.67,390.88,-1021.7,391.42,-1016.33]]],fulbari:[[30.69,.65,[-672.16,-424.65,-671.06,-427,-670.79,-426.88,-671.89,-424.52]],[30.77,.65,[-671.07,-426.97,-669.97,-429.33,-669.7,-429.2,-670.8,-426.84]],[30.84,.65,[-669.98,-429.29,-668.88,-431.65,-668.61,-431.52,-669.71,-429.17]],[30.89,.65,[-668.89,-431.62,-667.79,-433.97,-667.52,-433.84,-668.62,-431.49]],[30.93,.65,[-667.8,-433.94,-666.7,-436.29,-666.43,-436.16,-667.53,-433.81]],[30.96,.65,[-666.71,-436.26,-665.61,-438.61,-665.34,-438.49,-666.44,-436.13]],[30.99,.65,[-665.62,-438.58,-664.52,-440.94,-664.25,-440.81,-665.35,-438.45]],[31.01,.65,[-664.53,-440.9,-663.43,-443.26,-663.15,-443.13,-664.26,-440.78]],[31.04,.65,[-663.44,-443.23,-662.34,-445.58,-662.06,-445.45,-663.17,-443.1]],[31.08,.65,[-662.35,-445.55,-661.25,-447.9,-660.97,-447.77,-662.08,-445.42]],[31.12,.65,[-661.26,-447.87,-660.15,-450.22,-659.88,-450.1,-660.99,-447.74]],[31.16,.65,[-660.17,-450.19,-659.06,-452.54,-658.79,-452.42,-659.9,-450.06]],[31.2,.65,[-659.08,-452.51,-657.97,-454.87,-657.7,-454.74,-658.81,-452.39]],[31.25,.65,[-657.99,-454.84,-656.88,-457.19,-656.61,-457.06,-657.72,-454.71]],[31.3,.65,[-656.9,-457.16,-655.79,-459.51,-655.52,-459.38,-656.63,-457.03]],[31.34,.65,[-655.81,-459.48,-654.7,-461.83,-654.43,-461.71,-655.54,-459.35]],[31.38,.65,[-654.72,-461.8,-653.61,-464.15,-653.34,-464.03,-654.45,-461.67]],[31.42,.65,[-653.63,-464.12,-652.52,-466.48,-652.25,-466.35,-653.36,-464]],[31.45,.65,[-652.54,-466.45,-651.43,-468.8,-651.16,-468.67,-652.27,-466.32]],[31.48,.65,[-651.45,-468.77,-650.34,-471.12,-650.07,-470.99,-651.17,-468.64]],[31.49,.65,[-650.36,-471.09,-649.25,-473.44,-648.98,-473.31,-650.08,-470.96]],[31.5,.65,[-649.27,-473.41,-648.16,-475.76,-647.89,-475.64,-648.99,-473.28]],[31.51,.65,[-648.18,-475.73,-647.07,-478.09,-646.8,-477.96,-647.9,-475.61]],[31.5,.65,[-647.08,-478.05,-645.98,-480.41,-645.71,-480.28,-646.81,-477.93]],[35.05,8.6,[-682.36,-444.57,-677.86,-454.17,-685.55,-457.78,-690.06,-448.19]],[34.65,1.4,[-680.58,-448.38,-677.86,-454.17,-676.41,-453.49,-679.13,-447.7]],[35.26,.6,[-679.13,-447.7,-676.41,-453.49,-676.1,-453.34,-678.82,-447.55]],[35.07,.6,[-678.82,-447.55,-676.1,-453.34,-675.79,-453.2,-678.51,-447.41]],[34.88,.6,[-678.51,-447.41,-675.79,-453.2,-675.48,-453.06,-678.21,-447.26]],[34.69,.6,[-678.21,-447.26,-675.48,-453.06,-675.18,-452.91,-677.9,-447.12]],[34.5,.6,[-677.9,-447.12,-675.18,-452.91,-674.87,-452.77,-677.59,-446.97]],[33.94,1.2,[-679.9,-455.46,-677.61,-460.35,-673.26,-458.31,-675.56,-453.42]],[35.09,4.4,[-678.56,-454.78,-678.05,-455.86,-676.61,-455.18,-677.12,-454.1]],[35.01,4.4,[-676.74,-458.67,-676.23,-459.76,-674.78,-459.08,-675.29,-457.99]],[35.02,2.3,[-675.85,-459.74,-674.53,-462.55,-674.26,-462.42,-675.57,-459.62]],[33.94,1.2,[-675.62,-459.64,-674.3,-462.44,-672.81,-461.74,-674.13,-458.94]],[34.92,2.3,[-674.53,-462.55,-673.21,-465.36,-672.94,-465.23,-674.26,-462.42]],[33.87,1.2,[-674.3,-462.44,-672.98,-465.25,-671.49,-464.55,-672.81,-461.74]],[34.77,2.3,[-673.21,-465.36,-671.89,-468.16,-671.62,-468.03,-672.94,-465.23]],[33.87,1.2,[-672.98,-465.25,-671.67,-468.06,-670.17,-467.35,-671.49,-464.55]],[34.69,2.3,[-671.89,-468.16,-670.58,-470.97,-670.3,-470.84,-671.62,-468.03]],[33.89,1.2,[-671.67,-468.06,-670.35,-470.86,-668.86,-470.16,-670.17,-467.35]],[34.63,2.3,[-670.58,-470.97,-669.26,-473.77,-668.99,-473.65,-670.3,-470.84]],[33.94,1.2,[-670.35,-470.86,-669.03,-473.67,-667.54,-472.97,-668.86,-470.16]],[34.62,2.3,[-669.26,-473.77,-667.94,-476.58,-667.67,-476.45,-668.99,-473.65]],[34.04,1.2,[-669.03,-473.67,-667.71,-476.47,-666.22,-475.77,-667.54,-472.97]],[34.91,2.3,[-688.56,-432.68,-687.17,-435.62,-686.9,-435.49,-688.28,-432.55]],[35.04,2.3,[-687.17,-435.62,-685.79,-438.56,-685.52,-438.44,-686.9,-435.49]],[35.15,2.3,[-685.79,-438.56,-684.41,-441.5,-684.14,-441.38,-685.52,-438.44]],[35.22,2.3,[-684.41,-441.5,-683.03,-444.45,-682.76,-444.32,-684.14,-441.38]],[35.17,9.2,[-679.5,-462.9,-672.06,-478.74,-680.21,-482.56,-687.65,-466.72]],[34.46,8.4,[-669.23,-478.18,-664.56,-488.14,-671.8,-491.54,-676.47,-481.58]],[34.22,1.1,[-685.07,-432.7,-684,-434.96,-682.83,-434.41,-683.89,-432.15]],[34.3,1.1,[-683.92,-435.14,-682.86,-437.41,-681.68,-436.85,-682.74,-434.59]],[34.36,1.1,[-682.77,-437.59,-681.71,-439.85,-680.53,-439.3,-681.59,-437.03]],[34.33,1.1,[-681.62,-440.03,-680.56,-442.29,-679.38,-441.74,-680.45,-439.48]],[37.95,3.5,[-695.57,-454.09,-693.95,-457.53,-690.51,-455.92,-692.13,-452.48]],[37.09,1.5,[-689.44,-452.32,-687.1,-457.3,-686.56,-457.04,-688.9,-452.06]]],telecom:[[15.31,2.8,[36.61,-516,36.96,-512.86,37.2,-512.89,36.85,-516.03]],[15.32,2.8,[36.96,-512.86,37.31,-509.72,37.55,-509.75,37.2,-512.89]],[15.32,2.8,[37.31,-509.72,37.66,-506.58,37.89,-506.61,37.55,-509.75]],[15.32,2.8,[37.66,-506.58,38,-503.44,38.24,-503.47,37.89,-506.61]],[15.32,2.8,[38,-503.44,38.35,-500.3,38.59,-500.33,38.24,-503.47]],[15.32,2.8,[38.35,-500.3,38.7,-497.16,38.94,-497.19,38.59,-500.33]],[15.32,2.8,[38.7,-497.16,39.05,-494.02,39.29,-494.05,38.94,-497.19]],[15.34,2.8,[39.05,-494.02,39.4,-490.88,39.64,-490.91,39.29,-494.05]],[15.34,2.8,[39.4,-490.88,39.75,-487.74,39.99,-487.77,39.64,-490.91]],[15.36,2.8,[39.75,-487.74,40.1,-484.6,40.33,-484.63,39.99,-487.77]],[15.39,2.8,[40.76,-478.6,41.11,-475.44,41.35,-475.47,41,-478.63]],[15.4,2.8,[41.11,-475.44,41.46,-472.28,41.7,-472.31,41.35,-475.47]],[15.42,2.8,[41.46,-472.28,41.81,-469.12,42.05,-469.15,41.7,-472.31]],[15.44,2.8,[41.81,-469.12,42.16,-465.96,42.4,-465.99,42.05,-469.15]],[15.48,2.8,[42.16,-465.96,42.51,-462.8,42.75,-462.83,42.4,-465.99]],[15.49,2.8,[42.51,-462.8,42.87,-459.64,43.1,-459.67,42.75,-462.83]],[15.54,2.8,[42.87,-459.64,43.22,-456.48,43.45,-456.51,43.1,-459.67]],[15.57,2.8,[43.22,-456.48,43.57,-453.32,43.8,-453.35,43.45,-456.51]],[15.6,2.8,[43.57,-453.32,43.92,-450.16,44.16,-450.19,43.8,-453.35]],[15.66,2.8,[43.92,-450.16,44.27,-447,44.51,-447.03,44.16,-450.19]],[15.7,2.8,[44.27,-447,44.66,-443.5,44.89,-443.53,44.51,-447.03]],[15.76,2.8,[44.66,-443.5,45.04,-440,45.28,-440.03,44.89,-443.53]],[15.86,2.7,[40.49,-484.69,40.54,-484.2,40.05,-484.14,39.99,-484.64]],[15.88,2.7,[40.94,-480.62,40.99,-480.12,40.5,-480.07,40.44,-480.56]],[15.88,2.7,[41.11,-479.09,41.16,-478.59,40.67,-478.54,40.61,-479.04]],[15.58,2.7,[40.24,-484.16,40.65,-480.54,40.75,-480.55,40.34,-484.17]],[15.38,3,[43.79,-478.53,44.01,-476.55,42.02,-476.32,41.8,-478.31]],[16.12,3,[38.84,-459.1,38.84,-458.9,38.64,-458.9,38.64,-459.1]],[15.85,3,[35.62,-488.1,35.62,-487.9,35.42,-487.9,35.42,-488.1]],[15.78,3,[33.07,-511.1,33.07,-510.9,32.87,-510.9,32.87,-511.1]],[15.43,8.2,[59.6,-499.5,62.9,-470.5,73.33,-471.69,70.03,-500.69]],[15.32,15.2,[64.8,-517,66.4,-503,76.83,-504.19,75.23,-518.19]],[15.82,17.4,[65.21,-509.01,63.48,-509.5,62.61,-511.08,63.1,-512.81,64.68,-513.68,66.41,-513.18,67.28,-511.61,66.78,-509.88]],[16.06,3,[72.9,-493.1,76.1,-493.1,76.1,-489.9,72.9,-489.9]],[15.74,8.4,[56.5,-456.5,56.5,-443,75,-443,75,-456.5]],[15.74,4.2,[51.3,-455.9,51.3,-446.4,55.9,-446.4,55.9,-455.9]],[15.64,2.3,[29.32,-438.6,28.98,-441,28.74,-440.97,29.08,-438.57]],[15.6,2.3,[28.98,-441,28.64,-443.4,28.41,-443.37,28.74,-440.97]],[15.51,2.3,[28.06,-447.6,27.69,-450.22,27.45,-450.19,27.82,-447.57]],[15.48,2.3,[27.69,-450.22,27.32,-452.85,27.08,-452.82,27.45,-450.19]],[15.44,2.3,[27.32,-452.85,26.95,-455.48,26.72,-455.44,27.08,-452.82]],[15.42,2.3,[26.95,-455.48,26.59,-458.1,26.35,-458.07,26.72,-455.44]],[15.39,2.3,[26.59,-458.1,26.22,-460.72,25.98,-460.69,26.35,-458.07]],[15.38,2.3,[26.22,-460.72,25.85,-463.35,25.61,-463.32,25.98,-460.69]],[15.36,2.3,[25.85,-463.35,25.48,-465.98,25.25,-465.94,25.61,-463.32]],[15.34,2.3,[25.48,-465.98,25.12,-468.6,24.88,-468.57,25.25,-465.94]],[15.42,2.3,[3.5,-438,6.37,-438.07,6.36,-438.31,3.49,-438.24]],[15.46,2.3,[6.37,-438.07,9.24,-438.13,9.23,-438.37,6.36,-438.31]],[15.48,2.3,[9.24,-438.13,12.11,-438.2,12.1,-438.44,9.23,-438.37]],[15.52,2.3,[12.11,-438.2,14.97,-438.27,14.97,-438.51,12.1,-438.44]],[15.54,2.3,[14.97,-438.27,17.84,-438.33,17.84,-438.57,14.97,-438.51]],[15.58,2.3,[17.84,-438.33,20.71,-438.4,20.71,-438.64,17.84,-438.57]],[15.6,2.3,[20.71,-438.4,23.58,-438.47,23.57,-438.71,20.71,-438.64]],[15.63,2.3,[23.58,-438.47,26.45,-438.53,26.44,-438.77,23.57,-438.71]],[15.66,2.3,[26.45,-438.53,29.32,-438.6,29.31,-438.84,26.44,-438.77]],[16.1,2.4,[28.33,-443.15,28.27,-443.55,28.67,-443.61,28.72,-443.21]],[16.04,2.4,[27.74,-447.35,27.68,-447.75,28.08,-447.81,28.13,-447.41]],[15.78,2.4,[28.52,-443.58,27.98,-447.39,27.89,-447.37,28.42,-443.57]],[15.92,3,[-9.15,-467.25,-8.85,-467.25,-8.85,-466.95,-9.15,-466.95]],[15.92,3,[-9.15,-448.05,-8.85,-448.05,-8.85,-447.75,-9.15,-447.75]],[15.92,3,[-3.95,-467.25,-3.65,-467.25,-3.65,-466.95,-3.95,-466.95]],[15.92,3,[-3.95,-448.05,-3.65,-448.05,-3.65,-447.75,-3.95,-447.75]],[15.92,3,[1.25,-467.25,1.55,-467.25,1.55,-466.95,1.25,-466.95]],[15.92,3,[1.25,-448.05,1.55,-448.05,1.55,-447.75,1.25,-447.75]],[15.92,3,[6.45,-467.25,6.75,-467.25,6.75,-466.95,6.45,-466.95]],[15.92,3,[6.45,-448.05,6.75,-448.05,6.75,-447.75,6.45,-447.75]],[15.92,3,[11.65,-467.25,11.95,-467.25,11.95,-466.95,11.65,-466.95]],[15.92,3,[11.65,-448.05,11.95,-448.05,11.95,-447.75,11.65,-447.75]],[15.92,3,[16.85,-467.25,17.15,-467.25,17.15,-466.95,16.85,-466.95]],[15.92,3,[16.85,-448.05,17.15,-448.05,17.15,-447.75,16.85,-447.75]],[15.92,2.4,[3.9,-462.7,4.1,-462.7,4.1,-462.5,3.9,-462.5]],[15.92,2.4,[3.9,-452.5,4.1,-452.5,4.1,-452.3,3.9,-452.3]],[15.61,.6,[8.5,-444.8,14.5,-444.8,14.5,-440.4,8.5,-440.4]],[15.91,2.9,[8.74,-444.56,9.06,-444.56,9.06,-444.24,8.74,-444.24]],[15.94,2.9,[8.74,-440.96,9.06,-440.96,9.06,-440.64,8.74,-440.64]],[15.96,2.9,[13.94,-444.56,14.26,-444.56,14.26,-444.24,13.94,-444.24]],[16.01,2.9,[13.94,-440.96,14.26,-440.96,14.26,-440.64,13.94,-440.64]],[15.04,4,[-3.4,-440.4,5.2,-440.4,5.2,-444,-3.4,-444]],[15.27,7.9,[25.4,-470.2,24.7,-478,7.27,-476.44,7.97,-468.64]],[15.27,1,[25.4,-470.2,24.59,-479.2,25.79,-479.3,26.6,-470.31]],[16.06,1,[24.3,-482.55,24.3,-484.05,26.9,-484.05,26.9,-482.55]],[15.76,.6,[19.6,-479.32,21.4,-479.32,21.4,-478.48,19.6,-478.48]],[15.74,.6,[17.5,-482.94,19.3,-482.94,19.3,-482.1,17.5,-482.1]],[15.74,.6,[14.3,-479.32,16.1,-479.32,16.1,-478.48,14.3,-478.48]],[15.71,.6,[11.5,-482.64,13.3,-482.64,13.3,-481.8,11.5,-481.8]],[15.7,.6,[8.3,-479.32,10.1,-479.32,10.1,-478.48,8.3,-478.48]],[15.67,.6,[5.7,-482.35,7.5,-482.35,7.5,-481.51,5.7,-481.51]],[15.98,3,[27.25,-451.15,27.25,-451.45,27.55,-451.45,27.55,-451.15]],[15.98,3,[27.25,-453.75,27.25,-454.05,27.55,-454.05,27.55,-453.75]],[16.14,3,[46.06,-454.05,46.06,-453.75,45.76,-453.75,45.76,-454.05]],[16.14,3,[46.06,-451.45,46.06,-451.15,45.76,-451.15,45.76,-451.45]]],bhupi:[[17.37,4.3,[295.8,-229.87,296.13,-231.02,297.28,-230.69,296.95,-229.54]],[17.26,4.3,[298.72,-240.11,299.05,-241.26,300.2,-240.93,299.87,-239.78]],[16.66,.7,[303.8,-224.3,297.2,-224.3,297.2,-227.85,303.8,-227.85]],[17.09,2.7,[303.6,-224.4,303.44,-224.4,303.44,-224.56,303.6,-224.56]],[17.11,2.7,[303.6,-227.44,303.44,-227.44,303.44,-227.6,303.6,-227.6]],[17.22,2.7,[297.56,-224.4,297.4,-224.4,297.4,-224.56,297.56,-224.56]],[17.22,2.7,[297.56,-227.44,297.4,-227.44,297.4,-227.6,297.56,-227.6]],[17.36,1,[303.5,-224.4,297.5,-224.4,297.5,-224.5,303.5,-224.5]],[17.11,1.1,[305.37,-227.62,303.46,-228.21,303.63,-228.78,305.54,-228.19]],[16.1,3.4,[304.6,-223.2,304.6,-226.2,302.6,-226.2,302.6,-223.2]],[16.35,3.7,[300.9,-242.2,306.46,-242.87,306.03,-246.44,300.47,-245.77]],[16.75,.6,[300.9,-242.2,306.46,-242.87,306.6,-241.68,301.04,-241.01]],[17.12,3,[304.7,-228.48,304.98,-228.6,305.1,-228.32,304.82,-228.2]]],hw1:[[17.93,3,[294.92,-324.1,294.85,-323.83,294.58,-323.9,294.65,-324.17]],[17.77,3,[290,-296.12,289.96,-295.84,289.68,-295.88,289.72,-296.16]],[17.66,3,[285.01,-268.12,284.97,-267.84,284.69,-267.88,284.73,-268.16]],[17.78,3,[274.09,-208.11,274.04,-207.84,273.77,-207.89,273.82,-208.16]],[17.69,3,[269.14,-180.11,269.09,-179.84,268.82,-179.89,268.87,-180.16]],[17.48,3,[263.75,-152.11,263.7,-151.84,263.43,-151.89,263.48,-152.16]],[17.21,3,[258.8,-124.11,258.75,-123.84,258.48,-123.89,258.53,-124.16]],[16.91,3,[253.42,-96.12,253.38,-95.84,253.1,-95.88,253.14,-96.16]],[16.66,3,[248.79,-68.11,248.74,-67.84,248.47,-67.89,248.52,-68.16]]],hw2:[[19.21,3,[337.06,-552.12,337.02,-551.84,336.74,-551.88,336.78,-552.16]],[19.11,3,[332.06,-524.11,332.01,-523.84,331.74,-523.89,331.79,-524.16]],[19.02,3,[327.24,-496.12,327.2,-495.84,326.92,-495.88,326.96,-496.16]],[18.89,3,[321.97,-468.12,321.93,-467.84,321.65,-467.88,321.69,-468.16]],[18.71,3,[317.04,-440.11,316.99,-439.84,316.72,-439.89,316.77,-440.16]],[18.48,3,[311.42,-412.11,311.37,-411.84,311.1,-411.89,311.15,-412.16]],[18.29,3,[306.19,-384.11,306.14,-383.84,305.87,-383.89,305.92,-384.16]]],hw3:[[21.68,3,[373.38,-812.14,373.38,-811.86,373.1,-811.86,373.1,-812.14]],[21.25,3,[372.56,-784.14,372.56,-783.86,372.28,-783.86,372.28,-784.14]],[20.82,3,[372.23,-756.14,372.23,-755.86,371.95,-755.86,371.95,-756.14]],[20.4,3,[369.84,-728.12,369.8,-727.84,369.52,-727.88,369.56,-728.16]],[20.04,3,[364.64,-700.11,364.58,-699.83,364.3,-699.89,364.36,-700.17]],[19.78,3,[359.54,-672.11,359.48,-671.83,359.2,-671.89,359.26,-672.17]],[19.6,3,[354.19,-644.11,354.14,-643.84,353.87,-643.89,353.92,-644.16]],[19.45,3,[348.86,-616.11,348.8,-615.83,348.52,-615.89,348.58,-616.17]]],hw4:[[26.34,3,[312.66,-1112.17,312.74,-1111.91,312.48,-1111.83,312.4,-1112.09]],[26,3,[320.11,-1084.17,320.18,-1083.9,319.91,-1083.83,319.84,-1084.1]],[25.55,3,[328.1,-1056.18,328.19,-1055.91,327.92,-1055.82,327.83,-1056.09]],[24.98,3,[336.05,-1028.17,336.12,-1027.9,335.85,-1027.83,335.78,-1028.1]],[24.43,3,[343.33,-1000.17,343.4,-999.9,343.13,-999.83,343.06,-1000.1]],[23.89,3,[351.26,-972.17,351.33,-971.9,351.06,-971.83,350.99,-972.1]],[23.46,3,[358.87,-944.17,358.94,-943.9,358.67,-943.83,358.6,-944.1]],[23.05,3,[364.48,-916.17,364.54,-915.89,364.26,-915.83,364.2,-916.11]],[22.71,3,[369.8,-888.16,369.85,-887.89,369.58,-887.84,369.53,-888.11]],[22.36,3,[372.44,-860.15,372.46,-859.87,372.18,-859.85,372.16,-860.13]]],works:[[18.86,14.2,[414.6,-657.5,409.6,-630.5,424.35,-627.77,429.35,-654.77]],[18.86,4,[418.39,-661.48,417.55,-656.95,422.47,-656.04,423.3,-660.57]],[19.27,5.2,[402.6,-713,397.4,-683.4,440.74,-675.79,445.94,-705.39]],[18.8,6.4,[436.1,-655.5,431.1,-628.5,457.65,-623.58,462.65,-650.58]],[19.47,1.9,[391.6,-716,391.16,-712.52,391.33,-712.5,391.78,-715.98]],[19.42,1.9,[391.16,-712.52,390.71,-709.04,390.89,-709.01,391.33,-712.5]],[19.37,1.9,[390.71,-709.04,390.27,-705.56,390.45,-705.53,390.89,-709.01]],[19.32,1.9,[390.27,-705.56,389.82,-702.07,390,-702.05,390.45,-705.53]],[19.28,1.9,[389.82,-702.07,389.38,-698.59,389.56,-698.57,390,-702.05]],[19.24,1.9,[389.38,-698.59,388.93,-695.11,389.11,-695.09,389.56,-698.57]],[19.21,1.9,[388.93,-695.11,388.49,-691.63,388.67,-691.61,389.11,-695.09]],[19.18,1.9,[388.49,-691.63,388.04,-688.15,388.22,-688.13,388.67,-691.61]],[19.15,1.9,[388.04,-688.15,387.6,-684.67,387.78,-684.64,388.22,-688.13]],[19.1,1.9,[387.6,-684.67,387.16,-681.19,387.33,-681.16,387.78,-684.64]],[19.09,1.9,[387.16,-681.19,386.71,-677.7,386.89,-677.68,387.33,-681.16]],[19.06,1.9,[386.71,-677.7,386.27,-674.22,386.45,-674.2,386.89,-677.68]],[19.04,1.9,[386.27,-674.22,385.82,-670.74,386,-670.72,386.45,-674.2]],[19.01,1.9,[385.82,-670.74,385.38,-667.26,385.56,-667.24,386,-670.72]],[19.5,2.4,[385.8,-667.41,385.75,-667.01,385.3,-667.07,385.35,-667.46]],[19.47,2.4,[384.91,-660.44,384.86,-660.05,384.41,-660.1,384.46,-660.5]],[19.18,2.3,[385.47,-667.05,384.63,-660.48,384.75,-660.46,385.59,-667.03]],[18.94,1.9,[384.49,-660.3,384.04,-656.81,384.22,-656.79,384.67,-660.27]],[18.92,1.9,[384.04,-656.81,383.6,-653.33,383.78,-653.31,384.22,-656.79]],[18.9,1.9,[383.6,-653.33,383.16,-649.85,383.33,-649.83,383.78,-653.31]],[18.88,1.9,[383.16,-649.85,382.71,-646.37,382.89,-646.35,383.33,-649.83]],[18.88,1.9,[382.71,-646.37,382.27,-642.89,382.45,-642.87,382.89,-646.35]],[18.86,1.9,[382.27,-642.89,381.82,-639.41,382,-639.38,382.45,-642.87]],[18.84,1.9,[381.82,-639.41,381.38,-635.93,381.56,-635.9,382,-639.38]],[18.82,1.9,[381.38,-635.93,380.93,-632.44,381.11,-632.42,381.56,-635.9]],[18.82,1.9,[380.93,-632.44,380.49,-628.96,380.67,-628.94,381.11,-632.42]],[18.8,1.9,[380.49,-628.96,380.04,-625.48,380.22,-625.46,380.67,-628.94]],[18.78,1.9,[380.04,-625.48,379.6,-622,379.78,-621.98,380.22,-625.46]]]},gone:{tc:[[238.1,-89.1,239.6,-97.7,231.4,-98.2,230.9,-89.6],[204.4,-72.1,205.2,-72.2,206.6,-62.8,206.1,-62.7,206.9,-58.4,216.5,-60.1,216.8,-58.4,229,-60.5,225.7,-79.2,217.9,-77.8,218,-77,210.2,-75.6,210.4,-74.3,204.2,-73.2],[210.7,-57.5,211.3,-50.3,218.7,-50.9,218.1,-58.2],[211.1,-51.8,211.7,-36,228.2,-36.6,227.6,-53.6,215.2,-53.2,215.3,-51.9],[204.5,-37.2,204.8,-37.2,204.8,-31.9,214.3,-32.4,213.8,-42.1,204.2,-41.7],[203.7,-46.1,204.2,-39.5,213.4,-40.2,212.9,-46.8],[203,-53.2,203.5,-44,214.1,-44.6,213.6,-53.7],[196.3,-47.1,197,-38.2,196,-38.1,196,-37.7,205.1,-37.7,205.1,-48.3,203.2,-48.3,203.2,-47.9,197.1,-47.8,197,-48.3,196.1,-48.3,196.1,-47.1],[191.5,-15.6,191.9,-7.4,205.9,-8,205.6,-16.2],[191.7,-9.3,191.9,-1.5,207.1,-1.9,206.9,-9.7],[205.1,-12.8,204.7,-5.4,212.1,-5,212.5,-12.3],[213,-17.5,213.5,-9.5,221.2,-10,220.7,-18],[212.1,-26.6,212.8,-17.7,220.4,-18.3,219.7,-27.2],[205.2,-26.1,205.6,-13.4,214.5,-13.7,214.2,-26.3],[201.5,-24,201.7,-14.5,207.3,-14.5,207.1,-24.1],[205.4,7.2,205.5,17.8,216.8,17.7,216.6,7.1],[200.3,7.7,200.4,13.8,207.4,13.7,207.3,7.5],[191.9,17.7,193.4,17.7,193.4,16.9,200.2,16.7,200.2,17.5,202.7,17.4,202.4,7,191.6,7.3],[200.7,-3.6,201,6.4,211.8,6.1,211.6,-3.9],[191.3,-2.5,191.5,8,202.3,7.8,202.1,-2.7],[272.3,-35.5,281.4,-35.3,281.5,-37.2,280.8,-37.2,280.8,-39.9,281.5,-39.9,281.6,-47.8,272.5,-47.9],[266.5,-40.6,266,-29.5,285.5,-28.5,285.6,-29.9,284.7,-29.9,284.9,-36.6,275,-37.1,275.1,-40.2],[266.9,-40.1,273.7,-39.9,274,-48.3,270.9,-48.6,270.9,-49.2,267.2,-49.3],[264.8,-8.8,264.7,-2.3,267.5,-2.2,267.5,1.5,275.4,1.6,275.6,-8.7],[267.6,-6.5,282.7,-6,282.9,-12,281.3,-12,281.3,-12.7,274.1,-12.9,274.2,-15.6,267.9,-15.8],[258.9,-17.4,258.2,-7.7,266.3,-7.2,266.6,-11.2,269.7,-11,270,-16.7],[274.5,-19.6,281.3,-18.6,281.3,-19.3,283.3,-19.3,284,-23.9,275.4,-25.2],[261.1,-25.8,261,-20.5,273.7,-20.2,273.8,-25.5],[258.4,20.3,257.9,35.5,273.3,36.1,273.4,33,277.7,33.1,278.1,21],[272.6,11.3,272.9,21.1,285.2,20.7,285,11],[257.9,10.5,257.9,16.7,266.5,16.6,266.5,18.4,274.9,18.4,274.9,10.5],[267,-.4,267.3,8.1,275.2,7.8,274.9,-.7],[258.1,-3.9,258.2,4.2,269.1,4.1,269,-4]],bridge:[],obelisk:[],fort:[[-430.8,-226.9,-430,-214.4,-420.1,-215,-420.9,-227.5],[-405.8,-230.6,-395.6,-229.5,-395.5,-230.4,-396.7,-230.6,-395.5,-237.9,-394.7,-237.8,-394.2,-242.4,-404.4,-243.5],[-442.2,-194.9,-446.1,-183.2,-431.5,-178.4,-427.6,-190],[-475.3,-157.8,-467.2,-156.1,-464.8,-167,-472.6,-168.7,-473.3,-166,-473.5,-166]],mandir:[[156.4,-169.8,173.7,-173,173.5,-174.6,172.8,-174.5,170.9,-186.1,171.3,-186.1,170.9,-188.3,153.6,-185.1]],masjid:[[-371.3,-284.7,-371.3,-277.4,-362,-277.4,-362,-287.8,-369.4,-287.8,-369.4,-284.7],[-396.4,-287.9,-396.5,-279.3,-369.7,-278.9,-369.5,-287.5],[-392.5,-285.6,-365.9,-285.5,-365.8,-290.5,-368.3,-290.6,-368.3,-297.2,-365.8,-297.2,-365.8,-305.6,-375.4,-305.6,-375.4,-305.1,-389.3,-305,-389.4,-305.6,-392.5,-305.6],[-371.6,-317.1,-371.4,-309.1,-368.9,-309.2,-368.8,-307.7,-361.3,-307.9,-361.5,-317.3],[-376.6,-303.5,-370,-303.3,-369.6,-313.8,-381.4,-314.2,-381.4,-313.2,-382.3,-313.2,-382.5,-308.5,-375.4,-308.5,-375.4,-305.1,-376.5,-305.1]],amar:[[78.1,-46.8,93.4,-46.7,93.5,-53.9,96.3,-53.9,96.3,-55.5,95.7,-55.4,94.4,-60.3,78.2,-60.4],[76.5,-69.7,76.8,-62.9,86.3,-63.3,86,-70.1],[76.3,-75.2,76.1,-67.8,86.2,-67.5,86.4,-75],[74.2,-88.1,74.8,-75,86.9,-75.6,86.4,-84.2,83.1,-84,82.9,-88.5],[73.4,-97.6,73.3,-86.8,80,-86.8,80.1,-97.5],[83.4,-115.5,73,-115.2,73.3,-105.5,83.8,-105.8],[70.9,-121.1,71.9,-114.3,78.8,-115.3,77.8,-122],[71.5,-59.4,60.5,-59,60.7,-51.1,61.8,-51.1,61.7,-51.9,70.8,-52.5,70.9,-51.5,72.2,-51.5],[62.2,-44.7,62,-47.5,62.8,-47.5,62.7,-49.6,61.9,-49.5,61.7,-51.9,62.6,-52,62.4,-56.9,56,-56.7,56.2,-52.8,57.4,-52.8,57.5,-48.1,56.3,-48.1,56.5,-44.5],[58.3,-79.7,58.3,-72.4,68.7,-72.4,68.7,-79.7],[50.3,-70.7,55.2,-70.8,55.2,-70.3,61.2,-70.4,61,-78.9,51.9,-78.7,51.9,-76.5,50.1,-76.4],[54.4,-84.3,54.4,-82,53.5,-82,53.6,-77.3,69.1,-77.5,68.8,-87.7,57.4,-87.5,57.5,-84.4],[68.5,-88.7,67.6,-97.2,60.5,-96.8,61.1,-88.3],[55,-95.2,55.3,-86.7,63.5,-87,63.2,-95.5],[44.2,-94.2,44.1,-88.5,43.3,-88.5,43.4,-86.8,45,-86.9,45.1,-85.9,57.6,-86.5,57.2,-95.7,51.1,-95.4,51.2,-91.3,49.3,-91.2,49.1,-95.3,43,-95.1,43,-94.2],[53.4,-105.7,55,-105.7,55,-102.2,57.2,-102.2,57.2,-99.8,66.6,-99.8,66.6,-108.5,53.4,-108.5],[40.1,-107.4,47.3,-107.4,47.4,-106.9,57,-106.4,57.4,-112.8,55,-112.9,54.9,-111.8,40.4,-112.9],[54.8,-116,55.2,-115.9,54.8,-111.2,66.8,-111.1,66.8,-122.3,54.8,-122.3]],temple:[[201.8,114.4,195.4,114.1,195.3,116.1,195.7,116.1,195.6,121,200.4,121.3],[191.4,107.4,191.1,116,195.7,116.1,195.7,116.4,201.6,116.6,201.9,107.7],[189.2,98.8,189,109.4,202.5,109.7,202.8,96.1,193.9,96,193.9,98.9]],buddha:[],hospital:[[59.1,417.7,54.1,484.1,70.5,485.3,75.4,418.9],[15.1,417.3,13,435.5,45.2,439.2,47.3,420.9],[87.3,446.3,87.1,454.8,95.8,455,95.6,446.1],[33.1,406.9,24.1,406.8,23.6,416.8,85.1,421.4,85.1,420.5,93.1,420.3,92.8,409.8,33.1,405.9],[51.2,481.9,49.6,494.7,63.1,496.3,64.6,483.5],[38.1,436.2,35.3,463.1,47,464.3,47.2,463.1,57.6,464.2,59.2,447.4,54.1,446.9,54.5,443.9,47.2,443.1,47.8,437.2],[114.1,426.5,108.2,461.9,119.2,463.7,125.1,428.3],[100.4,435.3,97.2,474.5,105.7,475.1,108.9,435.9],[83.3,425.1,83.1,437.5,101.3,437.9,101.6,425.5],[81.1,506.1,80.9,514.9,90.5,515.1,90.7,506.3],[17.9,440.8,13.7,502.1,42.8,504.1,45.6,463.1,37.7,462.5,39.1,442.3],[114.8,486.6,112.2,498.6,119.8,500.2,122.4,488.3],[113.8,461.4,110.1,480.8,121.3,483,125.1,463.5],[-20.1,556.9,-4.6,557.9,-4,549.7,3.9,550.3,3.4,558.4,33,560.4,34.8,534.5,14.4,533.1,14.5,531.3,27.8,532.2,28.8,517.3,11.1,516.1,9.9,532.9,3.4,532.5,4.5,515.6,-17.2,514.2],[97.8,504.5,97.7,520.2,102.5,520.3,102.5,523,112.1,523.2,112.4,504.7],[90,506.2,89.6,515.5,91.3,515.6,91,522.4,99.3,522.8,100.1,506.6],[80.5,512.6,79.8,520.4,92.5,521.6,93.3,513.8],[80,520.4,79.6,536.6,93.6,536.9,93.8,526.4,88.7,526.3,88.9,520.6],[3.8,519.6,3,534.8,11.8,535.3,12.6,520],[107.7,573.1,109.1,583.9,118,582.8,116.7,572],[88.3,590.6,87.7,600.5,97.6,601.2,98.3,591.3],[55,584.4,54.4,595.6,58.1,595.8,58,596.9,54.3,596.7,53.6,608.3,87.3,610.2,87.6,605.9,89.3,606,89.6,600,85.5,599.8,85.6,598.6,89.7,598.8,90.4,586.4],[79.3,538.8,78.7,553.7,97.2,554.4,97.8,539.4],[-6,549.9,-6.8,558.6,4.6,559.7,5.4,550.9]],buspark:[[55.5,747.6,55.5,753.7,86.3,753.5,86.3,747.4],[51.1,737.9,51,743.7,83.8,743.9,83.9,738.1],[84,728,48,727.2,47.8,733.1,83.8,734.1],[40.5,708.5,40.4,715.3,84.3,715.8,84.3,709],[23.1,731.9,45.7,789,51.9,786.2,30.2,729.5],[45,724.2,83.8,724.6,85.1,719.9,45,719.6],[100,797.2,100.2,804.4,110.2,804.2,110.2,797],[96.4,750.2,95.5,788.6,120.7,789.2,121.6,750.7],[44.4,786.1,46.6,790.7,45.7,819,52.8,819.1,53.1,789.1,50.7,783.2],[45.8,815.8,44.8,873.4,51.9,873.6,52.9,815.9],[96.9,816.4,96.8,851.6,116.9,851.7,117,816.5],[95.6,877.8,117.5,878.4,117.7,872.4,117.5,868.5,117.8,868.5,118.3,851,96.4,850.3],[112.4,808.9,117.7,809.1,117.8,802.9,112.7,802.7],[107.9,797.3,107.7,806.7,114.4,806.8,114.5,805.1,117.5,805.2,117.6,799.6,115,799.6,115,797.4],[59.3,800.6,59.4,796.3,66.2,796.3,66.3,788.2,52.7,788.2,52.6,800.6],[65.1,796.1,65.6,808.4,79.9,807.8,79.4,795.5]],hat:[[3.2,-554,12.1,-480.9,25.8,-482.6,16.8,-555.7],[45.1,-556.4,45.1,-557.4,53.8,-557.7,53.8,-557.4,56.4,-557.7,53.8,-579.8,39.8,-578.1,42.4,-556.1],[-3.7,-610.3,2.6,-556.1,17.8,-557.9,11.5,-612],[29.4,-532.8,31.2,-533,31.2,-533.3,31.8,-533.3,31.8,-533,42,-534,40.1,-555.2,27.4,-554],[26,-555.5,42.3,-557.3,40.3,-574.9,24.1,-573.1],[38.2,-645.2,34.1,-638.8,34.7,-616,35.1,-613.2,36.3,-613.3,38.3,-589.7,38.1,-589.7,42.4,-556.2,45.1,-556.3,45.1,-557.4,53.8,-557.7,53.8,-556.7,58.9,-557,49.9,-640.7,46.5,-644.7,65.8,-648.1,63.5,-659.5,37,-656]],golpark:[[268.3,-1142.4,269,-1130,281.2,-1130.7,280.5,-1143.1],[276.8,-1078.1,276.8,-1078.8,281.9,-1079.1,281.8,-1081.3,284.8,-1081.4,284.9,-1081.2,284.8,-1089.6,273.3,-1089.4,273.3,-1087.8,274.5,-1087.7,274.3,-1078.6,276.7,-1078.6,276.7,-1078.1],[280.2,-1102.9,285.5,-1092.1,294.7,-1096.6,289.3,-1107.4],[275.6,-1100.1,276.8,-1090.5,284.6,-1091.4,283.4,-1101],[324.2,-1155.3,325.7,-1138.6,343.6,-1140.1,342.1,-1156.8],[335.1,-1113.8,336.4,-1102.8,349,-1104.3,348.5,-1108.3,354.6,-1109.1,353.9,-1114.6,350.7,-1114.2,350.5,-1115.7],[353.8,-1121,353.5,-1125.3,353.8,-1125.3,353.8,-1125.8,352.3,-1125.6,352.2,-1126.2,344.9,-1125.4,345.5,-1120.1],[333.6,-1120.6,334.4,-1112.2,352.7,-1113.9,351.9,-1122.3],[333.3,-1124.2,333.9,-1118.7,347.8,-1120.2,347.2,-1125.7],[332.1,-1132.6,333.3,-1121.9,349,-1123.7,348.3,-1129.9,345.1,-1129.6,344.6,-1134]],campus:[[369.8,-1056.4,370.1,-1046.7,396.3,-1047.5,395.8,-1061.9,373,-1061.1,373.1,-1056.5],[409.4,-953.2,432.4,-953.5,432.3,-963.4,409.2,-963.1],[392.8,-956.5,408,-957.5,407.3,-968.8,392,-967.8],[440.8,-1052.1,441.2,-1037.9,447.3,-1038.1,447.4,-1033.9,441.4,-1033.7,442,-1014.9,448.5,-1015.1,448.6,-1012.3,442,-1012.1,442.4,-1001.7,450.2,-1002,450.3,-999.7,469.1,-1000.3,468.3,-1026,457.8,-1025.7,457.6,-1032.3,468.1,-1032.6,467.6,-1046.7,461.9,-1046.6,461.8,-1050.6,447.4,-1050.2,447.3,-1052.3],[444.7,-1065.2,444.7,-1048.2,463.7,-1048.2,463.7,-1065.2],[393.4,-1062.3,393.7,-1046,443.2,-1047,442.9,-1063.3]],fulbari:[[-700.2,-421.3,-691.5,-416.1,-680,-435.1,-688.7,-440.3],[-689.7,-463.7,-675.7,-457,-666,-477.1,-680,-483.8],[-696.8,-451.3,-681.7,-443,-675.1,-454.9,-690.2,-463.1]],telecom:[[27,-469.3,26.6,-479.2,5.3,-478.4,5.4,-476.4,7,-476.5,7.2,-468.8,5.7,-468.8,5.7,-468.5],[14.6,-471.2,7.1,-470.3,7.2,-468.8,-1.5,-468.6,-1.5,-469.4,-15.1,-467.9,-12.7,-447,-6.2,-447.8,-6,-446.5,17.1,-449.1],[46.8,-441.1,70,-443.1,68.9,-455.5,45.7,-453.5],[58.4,-463.5,71.4,-464.8,70.5,-473.1,57.5,-471.7],[52.9,-500.5,56.9,-472.3,66.1,-473.6,62.1,-501.8],[60.8,-495.6,62.8,-477.7,71.5,-478.6,69.5,-496.5],[69,-499,77.7,-499.7,77.4,-503.5,77.1,-503.4,75.9,-515.7,67.7,-515],[57.1,-505,70,-506,69.1,-517.9,56.2,-517]],bhupi:[[314.2,-234.3,314.3,-237.3,315.7,-237.3,315.6,-234.3,322.8,-234.1,322.3,-244.7,323,-244.7,323.1,-247.2,318.9,-247.3,318.9,-247.9,305.7,-248.1,305.7,-248.9,304.5,-248.9,304.2,-234.6],[295.6,-230.3,295.7,-222.7,303.8,-222.7,303.7,-230.3]],hw1:[],hw2:[],hw3:[],hw4:[],works:[[375.6,-639.5,372.4,-620.6,385.6,-618.4,388.7,-637.4],[375.2,-646.3,374.5,-639.2,389.7,-637.5,390.5,-644.6],[411.7,-644.9,407.9,-626.6,455.4,-616.9,459.2,-635.2],[395.4,-681.5,444.4,-671.9,446.2,-681,397.3,-690.7],[395.9,-688.5,446.4,-680.2,448,-689.5,397.5,-697.8],[399,-697.7,447.9,-688.8,449.6,-698.2,400.7,-707.1],[399.7,-704.8,476.2,-692.9,478,-704.3,401.5,-716.2],[403.7,-660.5,400.6,-645.7,463.7,-632.7,466.8,-647.5],[446,-668,443,-651.8,467.2,-647.3,470.3,-663.5],[394.5,-680.6,391.5,-661.3,403,-659.5,406,-678.8],[389.7,-657.7,388.2,-645.4,396,-644.5,397.5,-656.7]]},clear:{tc:[[267.4,-25.3,266,-17.1,279.8,-14.7,281.2,-22.9],[266.1,-17.7,264.5,-8.6,279.3,-6,280.9,-15.2],[264.6,-9.3,262.9,.6,277.7,3.1,279.4,-6.7],[263.1,-.1,261.3,9.9,277.1,12.7,278.8,2.6],[261.4,9.3,259.2,22.5,273.9,25,276.2,11.8],[269.7,-48,266.9,-31.7,279.2,-29.6,282,-45.8],[214.9,-13.9,217.1,-26.9,206.9,-28.7,204.7,-15.7],[213.8,-9.5,214.7,-14.6,201.9,-16.9,201,-11.7],[211.7,1.4,213.7,-10.3,198.9,-12.8,196.9,-1.2],[209.6,11.2,211.4,.7,196.6,-1.8,194.8,8.6],[222.8,-38.6,228,-68.9,207.4,-72.4,201.6,-38.9,219,-35.9],[234.4,-92.1,235.3,-97.2,230.8,-97.9,229.9,-92.8]],bridge:[],fort:[[-458.5,-183.1,-436.7,-180.5,-436.1,-179.1,-434.1,-177.1,-431.9,-175.5,-429.4,-174.3,-426.8,-173.4,-424.1,-173,-421.4,-173.1,-418.7,-173.6,-416.1,-174.5,-413.7,-175.8,-411.5,-177.5,-409.6,-179.5,-408.1,-181.8,-407,-184.3,-406.3,-186.9,-406,-189.6,-406.2,-192.4,-406.8,-195,-407.8,-197.6,-409.2,-199.9,-411,-202,-413.1,-203.8,-415.4,-205.2,-418,-206.2,-420.7,-206.8,-433.3,-205.9,-434.2,-194,-441.2,-192,-458.8,-190.1],[-467.3,-163.4,-465.4,-164.1,-464.7,-166,-465.4,-167.9,-467.3,-168.6,-469.2,-167.9,-469.9,-166,-469.2,-164.1],[-458.7,-163.4,-456.8,-164.1,-456.1,-166,-456.8,-167.9,-458.7,-168.6,-460.6,-167.9,-461.3,-166,-460.6,-164.1],[-451.5,-177.9,-451.3,-172.3,-445.7,-172.5,-445.9,-178.1],[-400.9,-226.6,-399,-226.9,-400.4,-230.9,-402.9,-233.6,-406.2,-235.2,-409.9,-235.4,-413.4,-234.1,-416.1,-231.6,-417.7,-228.3,-417.9,-224.1,-415.9,-224.4,-415.8,-227.8,-414.5,-230.4,-412.4,-232.4,-409.6,-233.4,-406.7,-233.3,-404.1,-232,-402.1,-229.9]],obelisk:[[155.7,369.5,157.8,368.8,159.2,367,159.2,364.8,157.8,363,155.7,362.3,153.6,363,152.2,364.8,152.2,367,153.6,368.8]],mandir:[[155,-184.1,157.5,-171.2,172.4,-174.1,169.9,-187],[155.5,-184.2,158,-171.3,155.4,-170.8,153,-183.7]],masjid:[[-372,-287,-372,-304.5,-391.5,-304.5,-391.5,-287],[-372.4,-303.9,-364.8,-303.9,-364.8,-308.1,-372.4,-308.1],[-362.5,-308.9,-362.5,-316.2,-370.5,-316.2,-370.5,-308.9],[-363.1,-278.5,-363.1,-286.5,-370.1,-286.5,-370.1,-278.5],[-395.3,-280.1,-369.7,-280.1,-369.7,-286.5,-395.3,-286.5]],amar:[[64.4,-117.5,64.3,-126.8,54.7,-126.7,54.8,-117.4],[64.6,-112.2,64.4,-118.5,54.4,-118.2,54.6,-112],[64.7,-107.5,64.5,-113.2,54.9,-112.9,55,-107.3],[64.8,-100.5,64.6,-108.5,54.4,-108.2,54.6,-100.3],[65.1,-94.7,64.8,-101.5,55.2,-101,55.5,-94.2],[65.5,-90.4,65,-95.7,55.5,-94.9,55.9,-89.7],[66.1,-82.8,65.4,-91.4,55,-90.5,55.7,-82],[67.5,-68.5,66,-83.8,56.4,-82.8,58,-67.5],[68.1,-63.5,67.5,-69.4,57.9,-68.4,58.5,-62.5],[68.9,-55.3,68,-64.4,57.8,-63.3,58.8,-54.2],[69.2,-52.3,68.8,-56.2,59.3,-55.2,59.7,-51.3],[72.8,-122.5,73,-116.9,78,-117,77.8,-122.6],[72.9,-117.8,73.2,-106.9,79.6,-107.1,79.3,-117.9],[73.1,-107.9,73.4,-96.7,82,-97,81.7,-108.1],[73.4,-97.7,74,-90.4,82.5,-91.1,81.9,-98.4],[73.9,-91.4,74.3,-85.7,83.7,-86.5,83.3,-92.1],[74.3,-86.7,74.9,-79.1,84.5,-80,83.8,-87.5],[74.9,-80,75.3,-75.3,84.9,-76.3,84.4,-81],[75.2,-76.2,75.8,-71.1,85.3,-72.1,84.8,-77.2],[75.7,-72,76.1,-67.9,85.6,-68.9,85.2,-73],[76,-68.8,76.6,-63.3,86.1,-64.3,85.6,-69.8],[76.5,-64.2,77.1,-58.3,86.6,-59.3,86,-65.2],[77,-59.2,77.6,-53.7,87.1,-54.7,86.5,-60.2],[77.5,-54.6,78.1,-48.8,87.6,-49.8,87,-55.6],[78,-49.7,78.4,-45.4,88,-46.5,87.5,-50.8]],temple:[[201.6,110.6,201.6,97.3,190.3,97.3,190.3,110.6],[201.1,119.1,201.1,109.6,195.1,109.6,195.1,119.1]],buddha:[[104.1,83.1,104.1,88.3,109.9,88.3,109.9,83.1],[98.8,72.8,112,72.8,111.6,84,110,92,108.2,96.2,104.4,96.2,101.4,86]],hospital:[[44.5,502.5,44.5,435.5,17.5,435.5,17.5,502.5],[30,553.5,30,518.5,-4,518.5,-4,553.5],[59.5,609.5,87.5,609.5,87.5,588.5,59.5,588.5],[54,393.3,57.7,391.1,57.7,386.9,54,384.7,50.3,386.9,50.3,391.1],[97.4,468.7,100.6,473.4,104.3,470.9,101.1,466.2],[109.8,449.6,114.4,446.3,111.8,442.7,107.2,446.1],[111.1,508.5,114.5,508.5,114.5,501.5,111.1,501.5],[56.5,476.5,66.5,476.5,66.5,439.5,56.5,439.5],[63.5,436.5,72.5,436.5,72.5,413.5,63.5,413.5],[121.5,430,131.5,430,130.6,500,127.4,560,121.5,560],[29,502,59,502,59,557,29,557],[104.5,563,119,563,119,588,104.5,588],[120,593,127.4,593,127.4,618,120,618],[158.6,590,166,590,166,618,158.6,618],[68,510,103,510,103,545,68,545],[86,474,108,474,108,482,86,482]],buspark:[[119.9,788.1,119.9,751.5,97.3,751.5,97.3,788.1],[97.5,783.7,97.5,789.5,106.1,789.5,106.1,783.7],[42,715.1,83.5,715.1,83.5,709.1,42,709.1],[66.9,806.7,78.1,806.7,78.1,796.9,66.9,796.9],[53.9,795.3,65.3,795.3,65.3,789.9,53.9,789.9],[53.9,799.5,58.5,799.5,58.5,794.3,53.9,794.3],[108.5,805.3,115.1,805.3,115.1,800.3,108.5,800.3],[98.2,849.9,115,849.9,115,818.1,98.2,818.1],[98,876.9,115.6,876.9,115.6,853.7,98,853.7],[50,814,78,814,78,845,50,845],[52,726,86,726,86,790,52,790],[26,732,50,732,52,818,44,818],[95,797,118,797,118,818,95,818],[97,698,122,698,122,708,97,708],[92,710,116,710,116,745,92,745]],hat:[[24.6,-483.6,15.4,-554.6,4.3,-553.1,13.4,-482.1],[16.8,-558.6,10.4,-610.6,-2.1,-609,4.2,-557],[16.8,-558.6,14.6,-576.6,2.1,-575,4.2,-557],[31.9,-567.5,31.9,-533.9,39.5,-533.9,39.5,-567.5],[41.7,-577.9,43.4,-557.7,54.8,-558.7,53,-578.9],[24,-483,29,-483,20,-556,15,-556],[10,-611,14,-611,21,-558,16,-558],[20,-531,41,-531,41,-569,17,-569]],golpark:[[326,-1140.1,342,-1140.1,342,-1154.5,326,-1154.5],[333.4,-1132.1,334.1,-1118.7,347.7,-1119.4,347,-1132.8],[334.6,-1119.3,335.8,-1111.6,347.1,-1113.3,346,-1121],[335.7,-1112.3,337.2,-1104,347.6,-1105.9,346.2,-1114.2],[295.8,-1091,291.6,-1106.8,274.2,-1102.1,278.4,-1086.3],[279.1,-1120.3,290.1,-1120.3,290.1,-1127.3,279.1,-1127.3],[269.3,-1131.5,279.7,-1131.5,279.7,-1141.5,269.3,-1141.5],[317,-1156,336,-1156,336,-1102,328,-1102],[268,-1156,287,-1156,289,-1122,256,-1120,256,-1125,268,-1127]],campus:[[394.5,-1050.2,442,-1050.2,442,-1062,394.5,-1062],[445.9,-1049.5,462.5,-1049.5,462.5,-1064.1,445.9,-1064.1],[449.7,-1001.9,466.9,-1001.9,466.9,-1049.1,449.7,-1049.1],[374.5,-1048.9,394.9,-1048.9,394.9,-1060.5,374.5,-1060.5],[384.1,-969.7,384.1,-962.1,390.1,-962.1,390.1,-969.7],[393.5,-958.1,406.5,-958.1,406.5,-967.5,393.5,-967.5],[410.5,-954.5,431.5,-954.5,431.5,-962.5,410.5,-962.5],[342.7,-1068,357.7,-1068,391.6,-940,376.6,-940],[371,-1068,467,-1068,467,-1043,371,-1043],[441,-1046,468,-1046,468,-1e3,441,-1e3],[385,-1024,394,-1024,394,-1014,385,-1014],[374,-960,420,-960,420,-950,374,-950],[413,-1040,421,-1040,421,-1032,413,-1032]],fulbari:[[-682.1,-443.9,-677.2,-454.4,-685.8,-458.4,-690.7,-448],[-679.3,-462.2,-671.4,-479,-680.5,-483.2,-688.3,-466.5],[-669,-477.5,-663.9,-488.4,-672,-492.2,-677.1,-481.3],[-696.2,-453.8,-691.9,-451.8,-689.8,-456.2,-694.2,-458.2],[-687.2,-430.9,-660.4,-488,-644.7,-480.6,-671.5,-423.5],[-691.8,-447.5,-670.6,-492.7,-658.8,-487.2,-680.1,-441.9],[-700.3,-456.4,-694.2,-469.6,-672.9,-459.6,-679.1,-446.4]],telecom:[[59,-499.9,62.5,-469.9,73.9,-471.2,70.5,-501.2],[64.2,-517.4,66,-502.4,77.4,-503.7,75.7,-518.7],[65.3,-508.5,67.2,-509.5,67.8,-511.7,66.7,-513.6,64.6,-514.2,62.7,-513.1,62.1,-511,63.1,-509.1],[56,-457,56,-442.5,75.5,-442.5,75.5,-457],[50.8,-456.4,50.8,-445.9,56.4,-445.9,56.4,-456.4],[-3.9,-439.9,5.7,-439.9,5.7,-444.5,-3.9,-444.5],[25.9,-469.7,25.2,-478.5,6.7,-476.9,7.5,-468.1],[31.1,-517,37.5,-517,46.2,-439,39.8,-439],[40.1,-486,60,-486,60,-477,40.9,-477],[55,-501,76,-501,76,-468,57,-468],[60,-519,78,-519,78,-500,60,-500],[45,-458,77,-458,77,-441,45,-441],[-12,-470,28,-470,31,-437,2,-437],[4,-485,27,-485,27,-469,4,-469],[70,-496,79,-496,79,-487,70,-487]],bhupi:[[300.5,-241.6,307,-242.4,306.5,-247,299.9,-246.2],[293,-229,298,-243,304,-243,303,-228],[296,-230,306,-230,306,-219,296,-219],[300,-247,307,-247,306,-239,300,-239]],hw1:[],hw2:[],hw3:[],hw4:[],works:[[414.2,-658.1,409,-630.1,424.8,-627.2,429.9,-655.2],[418,-662.1,417,-656.5,422.9,-655.5,423.9,-661],[402.2,-713.6,396.8,-683,441.1,-675.2,446.5,-705.8],[435.7,-656.1,430.5,-628.1,458.1,-623,463.2,-651],[395,-715,480,-701,478,-690,446,-672,394,-682],[392,-680,412,-680,412,-626,380,-626,379,-640],[404,-662,468,-652,460,-616,404,-624]]}};var Un={hide:{n1:[[-896.1,159.4],[-942.5,210],[-1015,214],[-988.6,186.9],[-932.5,188.8],[-911.6,181.6],[-989.4,248.4],[-985.9,242.6],[-923.6,194.5],[-938.7,200.7],[-961.2,230.9],[-977.6,175.4],[-999.9,161.4],[-969,163.3],[-981.2,150.8],[-1004.2,166.3],[-949.9,221.4],[-990.5,135.7],[-950.8,136.6],[-947.6,132.2],[-926.5,130.5],[-970.8,190.4],[-957.8,218.3],[-922.7,218.5],[-934.5,226.3],[-981.7,249.2],[-983.5,253.6],[-978.6,246.1],[-983.1,237.3],[-979.8,198.4],[-985.3,179.7],[-973.2,169.3],[-959.1,175.6],[-999.5,192.7],[-992.6,190.1],[-996.6,200.5],[-1012.5,222.9],[-1019.5,233],[-913.6,345.5],[-923.5,381.9],[-1019.4,330.1],[-1017.7,350.1],[-1009.7,318.4],[-937,338],[-990,263],[-1006.1,300.6],[-984.3,364.9],[-897.2,374.7],[-900.7,380.8],[-924.1,373.6],[-1001,346.5],[-1004.1,355.6],[-996.8,360],[-957.3,372.8],[-962.5,378],[-972.8,373.4],[-989.2,283.6],[-998.9,280.2],[-1001.5,291.4],[-923.1,365],[-918.1,354.3],[-910.6,357.5],[-908.1,337.1],[-1022.1,357.2],[-1016.8,341.9],[-987.1,315.1],[-977,256.2],[-860.8,189.1],[-779.6,129.2],[-787.5,136.1],[-773,163.2],[-801.3,177.2],[-811.5,180.8],[-814.5,191.9],[-825.1,209.7],[-843.3,179.4],[-852.2,160.3],[-772,140.1],[-797.5,169.6],[-789.3,178.5],[-817.9,203.3],[-805.1,209.2],[-805.5,244.8],[-846.1,231.1],[-851.5,205.3],[-801.9,200.8],[-792,154.7],[-857.5,248.2],[-868.2,212.2],[-879.3,228.5],[-873.2,219.6],[-824.5,167.8],[-883,145.6],[-874.5,241.4],[-845.8,195.4],[-860.6,254.1],[-849.5,241.3],[-826.7,218.1],[-829,221.3],[-835.6,215.7],[-838.9,219.8],[-832.3,224.5],[-819.9,221.1],[-813.9,186.7],[-807.6,172.8],[-789.7,188.3],[-795.6,190.2],[-780.7,181.2],[-781.3,168.3],[-778.5,159.8],[-770,149.9],[-782,140],[-860.5,140.8],[-855.1,130.9],[-869.7,159],[-873,154.6],[-862.2,156.3],[-857.1,166.8],[-854.2,172.3],[-848.6,168.6],[-838.6,174.1],[-829.8,182.4],[-831.2,171.3],[-829.9,156.5],[-821.9,161.3],[-817.8,150.5],[-838.9,141.3],[-803.9,131.9],[-806.7,137.6],[-812.4,134.4],[-808.3,130],[-883.7,244.7],[-878.8,236.9],[-856.4,204.2],[-802.1,237.9],[-850,281.8],[-841.7,261],[-813,257.6],[-847.8,322.1],[-831,330.9],[-876.6,287.7],[-869.8,297.5],[-857.1,298.8],[-887.4,367.2],[-894.8,367.1],[-864.6,260.7],[-881.6,344],[-868.7,364],[-868.1,319.9],[-876.7,316.3],[-874.6,302.8],[-879.5,299],[-884.6,295.2],[-841.9,310.9],[-838.5,321.9],[-892.5,314.5],[-1012,121.5],[-1023.7,126.1],[-1000.6,123.8],[-988.2,88.8],[-962.8,84.3],[-972,70.1],[-965.1,63],[-961.9,76.8],[-961.7,98.5],[-961.3,107.1],[-962.9,120.7],[-942.3,93.7],[-942.7,113],[-927.9,78],[-901.2,75.3],[-914.1,106.6],[-941.7,106.2],[-930.4,92.7],[-942.7,100.2],[-943,125.2],[-915.9,111.6],[-914.2,79.7],[-944.9,74.2],[-898.4,60.6],[-906.1,85.6],[-991.5,82.3],[-903,117.3],[-958.4,427.2],[-926.4,433.8],[-945.1,422.1],[-907.4,441.6],[-902.3,389],[-954.3,412.8],[-941.1,438.4],[-940.9,398.9],[-977,402],[-974.2,389.9],[-1022.9,414.2],[-1021,408.5],[-770.9,95.3],[-808.5,84.4],[-795.7,100.8],[-771.8,111.6],[-826.1,64.1],[-817.8,68.2],[-788.2,77.1],[-779.8,63],[-813.3,91.5],[-853.7,107.3],[-855.7,116],[-839.2,103.5],[-859.1,127.5],[-851.5,126.8],[-856,123.6],[-828.6,124.9],[-805.9,125.7],[-808.4,115],[-836.6,87.1],[-830.5,90.5],[-833.3,96.1],[-828.9,73.1],[-822.4,77.4],[-814.1,59.8],[-788.5,93.2],[-794.7,91.6],[-804,71.8],[-781.7,77.7],[-790.3,83],[-785.4,69.3],[-795.5,62.8],[-881.1,74],[-890.1,91.2],[-880.9,413.7],[-857.1,395.7],[-854.3,389.4],[-888.3,437],[-894.1,436.6],[-883.4,397.1],[-764.2,152.8],[-763.2,142.4],[-1034.2,378.4],[-1047,298.9],[-1046.5,285.3],[-1048.5,312.4],[-1038.3,260.5],[-1029.9,290.8],[-1036.7,370.5],[-1028.6,374.2],[-1040.5,277.8],[-1123.1,264.7],[-1125.4,286.8],[-1108.1,297.8],[-1123,316.3],[-1074.8,263.6],[-1138.2,378.2],[-1117.5,380.3],[-1113.9,373.9],[-1093.7,377],[-1094.5,355],[-1085.2,341.7],[-1111.5,353.3],[-1110.5,305.4],[-1099,323.2],[-1106.1,318.5],[-1097.8,264.8],[-1088.1,291.6],[-1081.2,273.9],[-1055.4,271],[-1062.2,292],[-1068.3,300.8],[-1121.7,276.5],[-1080.8,283.4],[-1058,277.9],[-1124.7,329.8],[-1093.7,349.4],[-1087.8,347.9],[-1083.2,333.3],[-1079.8,321.4],[-1084.9,321.3],[-1058.3,322.6],[-1112.6,363.2],[-1140.2,316.6],[-1123.9,323.4],[-1117.1,267.6],[-1101.6,268.6],[-1025,372.3],[-1033.6,376.4],[-1047.2,254.2],[-1028.1,248],[-1051.6,212.4],[-1038.3,243.6],[-1050.1,188.7],[-1034.2,203.3],[-1046,146.4],[-1041,249.2],[-1051.7,206.7],[-1078.2,208.2],[-1069.2,238.2],[-1103,200.2],[-1091.9,247.8],[-1109.9,242.8],[-1111,230.9],[-1067,257],[-1075.6,203.8],[-1084.2,174.7],[-1070,189.9],[-1055.8,197.4],[-1082.7,216.2],[-1060.1,165],[-1061.6,233.1],[-1088.5,226.1],[-1058.4,222.1],[-1076.5,148.6],[-1068.4,142.9],[-1059.8,245.2],[-1069.5,179.4],[-1086.8,214],[-1081.1,200.5],[-1087.9,220.6],[-1083.2,222.8],[-1079.2,224.8],[-1075.6,227.3],[-1073.5,233.4],[-1077.9,231.6],[-1063.3,242.2],[-1080.5,245],[-1112.5,254.6],[-1110.7,249.5],[-1096,250.6],[-1085.5,253.9],[-1093,178.6],[-1099.7,192.7],[-1093.6,194.4],[-1034.7,127.4],[-1038.5,420.3],[-1041.1,384.9],[-1044.1,399.9],[-1042.7,394.2],[-1038.3,429.3],[-1041.6,434],[-1033.4,409.1],[-1035.6,413.6],[-1028.3,425.9],[-1030.5,402.4],[-1057.7,410],[-1064.1,422.3],[-1115.7,404.5],[-1113.6,393.9],[-1112,388.3],[-1124.1,403.2],[-1064.5,435.1],[-1097.2,408.6],[-1105.8,426.5],[-1093.4,386.2],[-1117.9,417.4],[-1097.3,416.5],[-1095,398.7],[-1128.8,420.7],[-1074,440.6],[-754.6,62.1],[-729.4,79.6],[-767.8,86.6],[-1138.9,340.2],[-1143.9,325.3],[-959.2,485.5],[-992.4,480.2],[-968.6,504],[-1012,457.4],[-979,462.2],[-914.4,452.1],[-928.4,476.9],[-879.2,443.7],[-865.2,451.6],[-871.3,450.2],[-860,460.3],[-1047.1,451.5],[-1053.6,445.8],[-1025.3,492.6],[-1048.3,496.1],[-1133.7,483.5],[-1063.5,491],[-1080.8,457.6],[-1124.6,448.7],[-1144.1,439.1],[-1147.9,411.1],[-1144.9,450.4],[-1132.7,467],[-1136.1,471.2],[-1133.1,477.9],[-1066.2,472.4],[-1055.6,463.1],[-1131.9,461.2],[-1125.7,458.4],[-1139.7,389.6],[-1074.6,497.2],[-1057.3,475],[-1073.2,450.4],[-892.8,55.9],[-975.5,58.7],[-734.6,164.5],[-741.7,151.3],[-728.2,167],[-746.7,158.4],[-723,-50],[-751,-42.5],[-737.6,-45.7],[-743.9,16.2],[-763.7,14.9],[-738.9,25.1],[-767.7,33.4],[-746.6,46.5],[-755.2,48.3],[-755.5,6.7],[-762.8,4],[-742.2,48.3],[-719.6,124.6],[-890.3,49.7],[-776.7,10.4],[-782.4,44.9],[-888.2,39.1],[-881.2,23.2],[-874.7,9.8],[-857.9,4.8],[-836.4,16.1],[-850.5,39.8],[-802.9,37.7],[-824.6,15.8],[-838.9,22.6],[-810.6,51.9],[-805.2,44.5],[-810.7,41.2],[-800.1,31.8],[-770.7,44.5],[-774.5,50.3],[-776.6,54.4],[-789.3,40.7],[-781.6,28.5],[-853.5,5.9],[-817.8,.2],[-823.3,3.8],[-997.1,28],[-999.3,1.6],[-975.3,3.6],[-964.8,21.7],[-962.6,36.8],[-982.6,48.8],[-991.9,10.2],[-874.1,-11.2],[-831.5,-47.6],[-840.9,-27.1],[-843.8,-19.5],[-871.7,-24.1],[-813.3,-64],[-865.5,-33],[-869.5,-29.7],[-845.1,-58.7],[-850.4,-49.1],[-834.6,-81],[-834.7,-42],[-779.8,-81],[-794,-77.2],[-799.2,-49.9],[-811.9,-29.2],[-781.9,-59.4],[-806.4,-49.8],[-813.3,-34.8],[-789.5,-26.1],[-782.1,-30.9],[-814.5,-4.1],[-863.6,-37.7],[-796.9,-68.5],[-837.5,-71.5],[-855.8,-43.9],[-846,-.2],[-844.4,-13.1],[-839,-9.3],[-845.6,-8.4],[-820.1,-5.1],[-823.5,-2.8],[-819.7,-24.7],[-932.3,-59],[-945.2,-58.8],[-969.1,-9.1],[-955,-47.1],[-951.5,-60.5],[-937.1,-28.7],[-948.7,-23.4],[-953.7,-2.5],[-950.9,-10],[-964,-27],[-973.2,-1.9],[-922.8,-6.5],[-949.5,-45.7],[-960,-37.4],[-946,-88.3],[-714.9,165.8],[-704.2,171.8],[-720.9,132.9],[-713.1,135.3],[-1024,119.6],[-1029.4,218.5],[-1029.3,172.4],[-1027.9,194.7],[-1027.2,241.1],[-1027.4,364.4],[-1021.2,571.9],[-977.3,570.5],[-1001.8,635],[-937.5,608.5],[-947.1,601.2],[-917.2,636.7],[-958.1,605.8],[-944.3,587.4],[-936.7,578.8],[-907.6,585.9],[-901.8,606.5],[-909.7,619.3],[-902.4,615.3],[-953,565.5],[-939,629.5],[-965.4,626.3],[-989.7,616.6],[-1014.7,595.6],[-993.5,589.3],[-990.8,580.8],[-1022,623.8],[-1011.6,629.8],[-927.4,591.9],[-946.1,548],[-1043.5,611.8],[-1051.4,623.5],[-1031.6,599.6],[-1094.2,638.8],[-1078.3,565.7],[-1096.6,541.7],[-1110.8,554.5],[-1069.6,530.8],[-1075.3,553.9],[-1069.2,543.1],[-1092.6,596.6],[-1095.6,601.8],[-1026.2,405.2],[-1081.7,509],[-889.6,618.8],[-872,583.5],[-883.2,609.8],[-854.6,595.3],[-857.9,608.5],[-868.5,611],[-876.6,600.1],[-865.4,620.8],[-872.6,629.3],[-877.1,638.2],[-855.4,548],[-854.9,569.2],[-879.2,578.7],[-895.4,627.7],[-883.1,597.8],[-893.9,602.8],[-881.6,634],[-882.9,639.4],[-863.3,604.4],[-862.3,575.8],[-895,612.4],[-1104,669.3],[-911.8,655.5],[-905.3,643.5],[-930.1,652],[-957.7,653],[-984.6,648.1],[-976.1,652.4],[-886.4,644],[-892.8,652.5]],n7:[[-607.3,-228.7],[-631.4,-203.1],[-631.9,-193.7],[-630.7,-163.8],[-633.1,-246.3],[-624,-225.8],[-630.5,-230.5],[-589.6,-203.3],[-629.5,-210.4],[-609.1,-204.1],[-634.8,-143.6],[-613.4,-131.9],[-602.9,-153],[-619,-207.1],[-624.6,-34.4],[-639.9,-33],[-690.1,-263.6],[-640.6,-210.5],[-683.6,-130.4],[-680.5,-141.6],[-677.7,-148.8],[-674.9,-155.1],[-673.2,-163],[-648.4,-130.7],[-649.2,-139.8],[-640.9,-199.9],[-668.5,-178.8],[-664.2,-185.8],[-662,-197.8],[-661.4,-203.6],[-662.8,-211.3],[-662.5,-220.4],[-658.5,-241.7],[-653.6,-249.2],[-692.3,-251.4],[-656.5,-106.6],[-667.2,-80.9],[-664,-101.9],[-663.8,-55.8],[-664.9,-48.8],[-652.4,-48],[-657.3,-16.3],[-650.2,-17.5],[-724.8,-101.2],[-659.4,-113],[-703.9,-88.6],[-697.5,-66.1],[-723.2,-78.2],[-705.6,-56.7],[-690.4,-52.6],[-716.6,-81.6],[-711,-83.8],[-695.4,-90.1],[-688.2,-92.6],[-707.4,-22.9],[-716.1,-6.8],[-641.3,-10.5],[-671.7,-3],[-663.2,-25.8],[-652.1,-56.4],[-657,-57.2],[-693.7,-113.4],[-717.2,-107.8],[-684.9,-120.3],[-652.2,-123.7],[-685.8,50.7],[-688.4,40.2],[-683.1,33.6],[-677.9,55.2],[-664.6,91.5],[-743.2,76.3],[-742.7,96.9],[-698.5,73],[-679.4,82.2],[-688.1,103.1],[-664.8,113.3],[-721.4,9.7],[-739.6,67.2],[-753.4,112.5],[-675.7,28],[-682.1,28.6],[-647.6,16.7],[-678.8,103.1],[-682.4,108.2],[-699.6,101.2],[-693.7,96.9],[-699.1,131.6],[-683.3,128.2],[-690.5,134.6]],r1:[[-24.9,-81.9],[-15.3,-71.5],[-17.1,-86.2],[-12.3,-55.5],[-14.9,-58],[-14.9,-63.2],[-13,-47.3],[-10.7,-37.8],[-11.4,-29.3],[-6.5,21.2],[-5.9,38],[-.7,57.3],[-.4,64.3],[.5,69.2],[3.6,64.5],[5.9,69],[4.2,76.7],[3.6,93.4],[1.3,102.6],[7.7,126.1],[14.2,126.8],[12,113.8],[20.5,173.9],[18.8,164.6],[17.9,149],[9.2,150.1],[19.5,156.4],[10.8,157.9]]},walls:{n1:[[2.44,7.1,[-981.53,261.73,-977.56,254.94,-985.68,250.2,-989.65,256.99]],[3.17,1.28,[-977.26,264.9,-976.08,262.86,-975.93,262.95,-977.1,264.99]],[3.24,1.28,[-974.04,259.31,-972.67,256.92,-972.51,257.01,-973.88,259.4]],[3.2,1.9,[-976.25,262.79,-976.04,262.42,-975.68,262.63,-975.89,263]],[3.23,1.9,[-974.39,259.56,-974.19,259.2,-973.82,259.41,-974.03,259.77]],[3.2,2,[-975.94,262.48,-975.11,261.05,-975.01,261.11,-975.83,262.54]],[3.17,1.4,[-981.58,262.35,-981.52,262.25,-977.14,264.76,-977.2,264.87]],[3.26,1.4,[-977.1,254.57,-977.04,254.46,-972.67,256.98,-972.73,257.08]],[3.27,1.32,[-972.62,256.83,-970.78,253.74,-970.62,253.83,-972.46,256.93]],[3.31,1.32,[-970.19,252.75,-969.15,250.99,-968.99,251.08,-970.04,252.84]],[2.28,3.75,[-976.92,254.05,-973.65,248.55,-977.95,245.99,-981.22,251.5]],[2.28,9.7,[-980.95,250.26,-975.08,240.37,-982.82,235.78,-988.69,245.67]],[3.34,1.15,[-969.09,250.9,-967,247.38,-966.85,247.47,-968.94,250.99]],[2.34,7,[-970.8,250.01,-967.99,245.28,-974.87,241.19,-977.68,245.92]],[2.38,8.15,[-966.94,245.67,-963.37,239.65,-971.11,235.05,-974.68,241.07]],[2.47,4,[-966.46,237.22,-962.63,230.8,-969.5,226.7,-973.33,233.12]],[3.47,.75,[-962.55,239.78,-960.55,236.43,-960.4,236.53,-962.4,239.87]],[3.5,1.9,[-960.41,236.17,-958.73,233.35,-958.6,233.43,-960.29,236.24]],[3.53,1.1,[-958.48,232.98,-955.76,230.22,-955.63,230.35,-958.36,233.11]],[2.56,4.5,[-968.03,226.83,-961.7,220.18,-966.77,215.36,-973.1,222.01]],[2.6,10.4,[-956.2,227.48,-951.45,223.19,-957.47,216.51,-962.23,220.79]],[2.65,4.1,[-950.56,223.74,-945.88,219.52,-951.23,213.58,-955.91,217.79]],[3.67,1.15,[-947.18,222.4,-945.25,220.66,-945.13,220.8,-947.06,222.54]],[3.63,1.8,[-949.5,224.46,-947.49,222.66,-947.39,222.77,-949.4,224.58]],[3.71,1.35,[-944.8,220.26,-941.98,217.72,-941.86,217.85,-944.68,220.4]],[2.78,10.3,[-946.68,215.94,-941.63,211.39,-948.32,203.96,-953.37,208.51]],[3.74,1.05,[-941.83,217.59,-940.57,216.45,-940.45,216.58,-941.71,217.72]],[3.76,1.05,[-938.6,214.67,-938.26,214.37,-938.14,214.51,-938.48,214.81]],[3.74,1.8,[-940.43,216.3,-938.8,214.83,-938.7,214.94,-940.33,216.41]],[2.84,4,[-940.36,211.59,-936.35,207.98,-941.03,202.78,-945.05,206.39]],[3.83,3.75,[-935.79,208.01,-930.5,203.25,-935.18,198.05,-940.47,202.81]],[3.88,.95,[-935.86,208.08,-930.42,203.18,-929.52,204.19,-934.96,209.08]],[2.93,3.8,[-929.55,203.74,-925.57,200.59,-929.61,195.5,-933.58,198.64]],[3.88,.8,[-928.26,205.36,-926.53,203.99,-926.42,204.14,-928.15,205.5]],[3.9,.8,[-925.44,203.12,-924.37,202.28,-924.26,202.42,-925.33,203.26]],[2.94,10.3,[-925.13,200.53,-920.78,197.52,-926.47,189.29,-930.82,192.3]],[3.96,1.6,[-918.1,197.88,-915.88,196.34,-915.77,196.49,-917.99,198.02]],[3.96,2.1,[-919.22,198.63,-918.31,198,-918.23,198.12,-919.13,198.75]],[4.01,2.1,[-915.6,196.12,-911.61,193.37,-911.52,193.49,-915.51,196.25]],[4.02,1.6,[-911.31,193.18,-911.02,192.98,-910.92,193.13,-911.21,193.33]],[3.12,7.1,[-912.36,189.99,-907.1,186.36,-912.22,178.95,-917.48,182.59]],[4.18,2.8,[-908.8,183.89,-905.31,181.47,-902.24,185.91,-905.73,188.33]],[4.1,2.8,[-912.36,189.99,-907.1,186.36,-905.73,188.33,-911,191.97]],[3.1,1.25,[-980.39,271.6,-979.41,269.51,-979.25,269.59,-980.23,271.67]],[3.15,1.25,[-978.97,268.56,-977.35,265.09,-977.18,265.17,-978.81,268.64]],[2.78,3.6,[-990.07,270.05,-985.85,261.04,-990.38,258.92,-994.59,267.94]],[2.16,4.05,[-987.38,282.02,-983.23,273.14,-990.48,269.75,-994.63,278.63]],[2.98,1.2,[-985.73,282.9,-985.3,281.99,-985.14,282.07,-985.56,282.98]],[3.06,1.2,[-981.92,274.75,-981.49,273.84,-981.33,273.92,-981.75,274.82]],[3.08,1.5,[-981.38,273.78,-980.45,271.79,-980.36,271.83,-981.29,273.83]],[1.9,3.85,[-990.76,289.27,-987.63,282.56,-993.97,279.6,-997.11,286.3]],[2.91,.95,[-989.07,290.06,-987.55,286.8,-987.38,286.87,-988.91,290.13]],[1.83,6.95,[-994.39,297.5,-991.68,291.71,-998.93,288.32,-1001.64,294.12]],[2.89,.95,[-990.09,292.23,-989.2,290.33,-989.03,290.41,-989.92,292.31]],[1.79,4,[-996.17,301.53,-994.43,297.82,-999.87,295.28,-1001.6,298.99]],[1.76,7.15,[-1000.84,307.69,-997.88,301.18,-1005.16,297.86,-1008.12,304.38]],[2.75,1.35,[-997.92,309.18,-996.6,306.27,-996.43,306.35,-997.76,309.26]],[2.78,1.25,[-995.44,303.72,-994.83,302.38,-994.66,302.45,-995.27,303.8]],[2.78,1.85,[-996.5,306.01,-995.56,303.94,-995.42,304,-996.36,306.07]],[1.7,11.1,[-1004.86,316.01,-1001.45,308.11,-1010.64,304.15,-1014.04,312.04]],[2.71,1.5,[-1001.36,317.14,-999.67,313.24,-999.51,313.31,-1001.19,317.21]],[2.73,1.9,[-999.57,312.96,-998.22,309.82,-998.08,309.88,-999.43,313.01]],[1.62,4.05,[-1006.02,324.22,-1003.16,317.61,-1010.51,314.44,-1013.36,321.05]],[1.62,4,[-1012.73,329.9,-1010.27,323.48,-1016.81,320.97,-1019.26,327.39]],[2.61,.95,[-1007.67,331.88,-1006.67,329.26,-1006.5,329.33,-1007.51,331.94]],[1.56,3.9,[-1013.17,338.29,-1010.83,331.17,-1019.38,328.36,-1021.72,335.48]],[1.52,4.35,[-1011.51,344.32,-1010.08,339.94,-1016.26,337.92,-1017.69,342.31]],[2.48,1.6,[-1013.17,349.36,-1011.97,345.65,-1011.8,345.7,-1013,349.41]],[1.48,3.6,[-1017.18,348.69,-1015.36,343.07,-1021.07,341.23,-1022.89,346.85]],[1.63,3.8,[-1017.54,355.67,-1015.56,349.53,-1023.17,347.08,-1025.15,353.22]],[1.74,4,[-1023.9,366.19,-1018.51,355.76,-1027.39,351.16,-1032.79,361.59]],[2.21,1.9,[-1025.98,373.94,-1024.15,370.62,-1023.99,370.7,-1025.83,374.03]],[1.1,10.85,[-1031.99,382.74,-1027.36,374.33,-1035.24,369.99,-1039.87,378.4]],[4.07,1.05,[-891.97,187.48,-915,203.41,-915.1,203.26,-892.07,187.33]],[3.92,2.2,[-915.44,203.74,-922.95,209.08,-923.04,208.96,-915.52,203.62]],[3.9,5,[-896.54,208.96,-914.04,221.15,-914.16,220.99,-896.65,208.8]],[3.86,2.45,[-923.37,209.41,-927.23,212.89,-927.37,212.74,-923.5,209.26]],[3.78,2.45,[-927.97,213.56,-935.32,220.18,-935.46,220.03,-928.11,213.41]],[3.82,2.4,[-927.23,212.89,-927.97,213.56,-928.11,213.41,-927.37,212.74]],[2.7,3.95,[-934.92,221.23,-939.23,225.11,-935.21,229.57,-930.9,225.68]],[2.62,7.5,[-939.11,225.54,-939.85,226.21,-931.15,235.87,-930.41,235.2]],[2.62,7.5,[-942.38,228.48,-946.09,231.83,-937.39,241.49,-933.68,238.14]],[2.62,7.5,[-935.7,230.81,-938.23,233.09,-933.68,238.14,-931.15,235.87]],[3.59,1,[-946.12,232.39,-948.28,234.33,-948.95,233.59,-946.79,231.65]],[2.48,7.2,[-949.51,233.56,-954.21,238.92,-945.95,246.17,-941.25,240.82]],[3.21,1.65,[-954.82,239.01,-982.3,290.36,-982.46,290.28,-954.98,238.93]],[2.42,6.2,[-944.78,243.14,-951.6,254.89,-943.82,259.41,-937,247.66]],[2.9,1.5,[-982.38,290.53,-984.25,294.52,-984.41,294.44,-982.55,290.46]],[2.9,2.9,[-980.17,292.45,-981.27,294.81,-983.62,293.71,-982.52,291.35]],[1.69,4.6,[-984.36,294.69,-994.74,317.54,-988.37,320.44,-977.98,297.58]],[2.63,1.6,[-994.79,317.73,-1003.37,339.63,-1003.53,339.56,-994.96,317.67]],[2.62,4.5,[-986.65,330.3,-990.97,341.83,-991.07,341.79,-986.74,330.27]],[1.54,5.7,[-1003.58,339.86,-1005.04,344.32,-996.49,347.13,-995.03,342.67]],[1.4,5.3,[-1004.19,344.91,-1007.84,356.23,-992.62,361.15,-988.96,349.83]],[2.31,2.1,[-1013.26,366.45,-1016.78,372.84,-1016.91,372.77,-1013.39,366.38]],[2.19,1.35,[-1016.9,373.01,-1025,387.73,-1025.15,387.64,-1017.05,372.92]],[2.9,4.1,[-988.96,191.96,-981.23,182.78,-987.73,177.3,-995.46,186.48]],[3.92,1.2,[-987.96,192.79,-985.19,189.5,-984.77,189.86,-987.54,193.15]],[4,1.2,[-983.26,187.21,-980.3,183.69,-979.88,184.04,-982.84,187.56]],[2.48,3.75,[-1010.67,225.57,-1007.46,219.02,-1013.75,215.94,-1016.96,222.5]],[3.46,1.1,[-1012.67,230.83,-1010.38,226.16,-1010.22,226.24,-1012.5,230.91]],[2.36,7.1,[-1016.83,237.25,-1013.67,230.79,-1020.85,227.27,-1024.02,233.74]],[2.3,10.3,[-1020.79,245.34,-1017.1,237.79,-1026.08,233.4,-1029.77,240.94]],[2.26,10,[-1024.23,251.45,-1021.41,245.7,-1029.5,241.74,-1032.31,247.49]],[2.21,7.1,[-1027.56,258.72,-1024.31,252.08,-1031.5,248.56,-1034.75,255.2]],[2.2,7.2,[-1032.22,268.24,-1028.88,261.42,-1036.97,257.46,-1040.31,264.29]],[2.65,10.3,[-1040.68,289.76,-1036.46,275.31,-1046.05,272.5,-1050.28,286.95]],[2.02,4.5,[-1045.1,302.01,-1042.71,293.85,-1050.39,291.61,-1052.78,299.77]],[2.95,1.4,[-1042.26,303.05,-1041.41,300.17,-1041.24,300.22,-1042.08,303.1]],[3.02,1.4,[-1040.68,297.68,-1039.76,294.51,-1039.59,294.56,-1040.51,297.73]],[2.99,1.8,[-1041.35,300.17,-1040.99,298.94,-1040.94,298.96,-1041.3,300.18]],[2.99,1.8,[-1040.99,298.92,-1040.63,297.69,-1040.58,297.71,-1040.94,298.94]],[1.75,3.6,[-1050.13,323.38,-1046.66,315.7,-1052.58,313.02,-1056.05,320.7]],[1.73,13,[-1053.38,329.59,-1051.12,324.58,-1059.31,320.87,-1061.58,325.88]],[3.97,1.9,[-976.53,188.7,-980.9,193.9,-980.97,193.85,-976.59,188.64]],[3.89,1.7,[-982.06,195.27,-986.19,200.17,-986.25,200.12,-982.13,195.22]],[2.79,3.2,[-977.12,196.69,-980.34,200.51,-977.59,202.83,-974.37,199.01]],[3.75,1.7,[-984.54,203.52,-986.79,206.2,-986.97,206.05,-984.71,203.37]],[3.6,1.2,[-998.7,215.69,-1000.9,220.18,-1000.97,220.14,-998.77,215.65]],[2.39,7.2,[-1003.41,227.12,-1007.81,236.1,-999.73,240.06,-995.33,231.08]],[2.32,12,[-1008.6,238.17,-1012.03,245.17,-1003.04,249.57,-999.61,242.56]],[2.09,4,[-1026.58,274.23,-1029.39,282.12,-1021.85,284.8,-1019.05,276.91]],[2.03,3.65,[-1029.38,283.17,-1031.48,290.36,-1025.25,292.19,-1023.14,284.99]],[3.52,10.2,[-922.97,143.13,-917.47,148.23,-911.35,141.63,-916.85,136.53]],[3.46,7.8,[-917.11,148.57,-911.93,153.43,-905.77,146.87,-910.94,142.01]],[3.37,13.2,[-911.49,153.87,-906.22,159.08,-899.89,152.68,-905.17,147.47]],[3.32,10.9,[-905.65,159.36,-900.74,164.22,-894.42,157.82,-899.32,152.96]],[3.52,10.2,[-923.09,155.02,-928.96,149.58,-935.08,156.18,-929.21,161.62]],[3.46,10.2,[-917.71,160.1,-922.65,155.43,-928.83,161.97,-923.89,166.64]],[3.32,7.8,[-911.84,165.9,-917.23,160.58,-923.55,166.98,-918.16,172.3]],[3.1,7,[-879.65,184.57,-864.15,198.74,-858.08,192.09,-873.58,177.93]],[4.12,3.4,[-883.26,201.87,-889.16,196.47,-885.12,192.04,-879.21,197.44]],[4.08,1.9,[-870.94,204.69,-878.69,197.61,-878.57,197.48,-870.82,204.56]],[3.07,13.2,[-862.9,199.6,-857.37,204.66,-851.3,198.01,-856.83,192.95]],[3.02,13.2,[-864.21,211.41,-870.12,206.01,-876.19,212.66,-870.28,218.05]],[4.16,1.05,[-885.52,181.38,-882.06,184.54,-882.23,184.73,-885.69,181.57]],[4.16,1.05,[-886.11,188.97,-889.59,185.79,-889.42,185.61,-885.94,188.79]]],n2:[[.98,3.9,[-1037.6,393.35,-1033.74,386.34,-1039.87,382.97,-1043.73,389.98]],[2.01,1.5,[-1036.48,395.1,-1033.98,390.55,-1033.82,390.63,-1036.33,395.19]],[2.07,1.5,[-1032.82,388.44,-1031.9,386.78,-1031.75,386.87,-1032.66,388.53]],[.79,7.2,[-1047.17,410.34,-1043.32,403.33,-1051.2,398.99,-1055.06,406]],[1.8,1.1,[-1045.64,411.75,-1044,408.77,-1043.85,408.86,-1045.49,411.84]],[1.86,1.1,[-1042.94,406.84,-1041.31,403.86,-1041.15,403.95,-1042.79,406.93]],[1.98,2.1,[-1026.73,393.05,-1030.82,400.5,-1030.98,400.41,-1026.88,392.97]],[.85,12.2,[-1030.06,402.06,-1034.4,409.95,-1026.52,414.28,-1022.18,406.4]],[2.54,4.3,[-884.88,257,-873.2,240.19,-878.13,236.77,-889.81,253.58]],[2.42,10.9,[-893.3,268.24,-888.97,261.51,-896.54,256.64,-900.87,263.37]],[3.49,1.9,[-888.23,261.51,-887.91,261,-887.76,261.1,-888.08,261.61]],[3.54,1.9,[-885.58,257.39,-885.31,256.97,-885.16,257.06,-885.43,257.48]],[3.37,1.9,[-897.64,276.14,-892.99,268.91,-892.84,269.01,-897.49,276.24]],[2.91,2,[-922.82,323.47,-913.59,305.72,-913.43,305.81,-922.66,323.55]],[3.15,2,[-910.82,300.4,-902.51,284.43,-902.35,284.51,-910.66,300.48]],[1.75,7.2,[-927.52,331.16,-923.83,324.07,-931.82,319.91,-935.51,327.01]],[1.59,4.7,[-935.88,347.67,-931.96,340.13,-937.28,337.36,-941.21,344.9]],[1.39,4.6,[-945.8,366.74,-941.42,358.31,-946.74,355.55,-951.13,363.97]],[2.67,2.3,[-931.34,339.84,-930.11,337.47,-930.04,337.51,-931.27,339.88]],[2.7,2.3,[-930.07,337.4,-928.84,335.03,-928.77,335.07,-930,337.44]],[1.07,4.4,[-969.01,407.57,-963.85,397.85,-970.91,394.1,-976.07,403.82]],[2.04,.6,[-967.87,409.3,-965.99,405.77,-965.83,405.86,-967.71,409.39]],[2.11,.6,[-963.65,401.36,-961.77,397.82,-961.61,397.91,-963.49,401.44]],[.96,7.2,[-972.75,418.03,-968.77,410.53,-976.71,406.31,-980.7,413.81]],[1.93,1.9,[-975.84,424.32,-972.84,418.67,-972.68,418.75,-975.68,424.4]],[.84,10.2,[-980.26,432.17,-976.5,425.1,-982.69,421.82,-986.44,428.88]],[2.02,7.2,[-895.67,299.83,-899.59,307.37,-892.49,311.06,-888.57,303.52]],[1.92,16.2,[-902.36,312.69,-904.9,317.57,-895.14,322.65,-892.6,317.77]],[2.84,2.1,[-905.13,318.58,-910.9,329.67,-910.97,329.63,-905.2,318.54]],[1.7,10.2,[-910.52,330.99,-914.22,338.09,-906.23,342.24,-902.54,335.14]],[2.64,3,[-911.87,342.69,-916.03,350.67,-920.46,348.36,-916.31,340.38]],[1.5,7.2,[-921.03,350.32,-924.95,357.86,-916.97,362.02,-913.05,354.48]],[2.46,2.8,[-922.45,360.85,-925.22,366.18,-928.77,364.33,-926,359.01]],[1.31,4.1,[-931.77,370.1,-936.63,379.44,-932.2,381.75,-927.33,372.41]],[.92,4.3,[-953.06,410.37,-961.5,426.27,-956.2,429.09,-947.76,413.19]],[.86,10,[-962.26,428.13,-966.48,436.08,-958.53,440.3,-954.31,432.35]],[2.15,10.7,[-887.97,285.83,-891.8,292.82,-883.91,297.15,-880.07,290.16]],[2.28,13.2,[-882.71,278.02,-887.3,285.17,-879.73,290.04,-875.14,282.89]],[3.42,2.5,[-873.66,271.35,-878.53,278.92,-881.91,276.75,-877.04,269.18]],[3.03,10.2,[-834.23,210.84,-839.13,217.16,-832.01,222.67,-827.12,216.35]],[3.11,10.8,[-829.33,204.51,-833.86,210.36,-826.75,215.88,-822.22,210.03]],[3.18,10.2,[-825.29,199.05,-828.88,204.1,-821.55,209.32,-817.96,204.27]],[3.25,13.2,[-820.94,190.81,-825.09,198.47,-817.18,202.76,-813.03,195.09]],[2.04,11.03,[-882.6,299.78,-879.11,302.18,-876.3,298.1,-879.79,295.7]],[1.88,10.2,[-863.12,321.79,-871.63,315.95,-873.52,318.7,-865.01,324.55]],[1.76,10.15,[-854.11,319.59,-844.73,327.42,-840.93,322.87,-850.31,315.04]],[1.84,7.2,[-841.99,322.48,-838.22,325.4,-835.01,321.25,-838.78,318.33]],[2.76,1.68,[-845.51,326.45,-843.87,327.72,-843.98,327.86,-845.62,326.59]],[2.73,1.68,[-842.59,328.71,-841.19,329.8,-841.3,329.94,-842.7,328.85]],[2,7.1,[-878.08,303.23,-873.69,306.13,-870.65,301.54,-875.04,298.63]],[2.13,10.2,[-873.42,297.96,-868.46,300.91,-866.15,297.02,-871.1,294.07]],[1.94,4.2,[-872.59,315.15,-876.3,312.06,-881.02,317.73,-877.32,320.82]],[1.61,10.2,[-838.1,330.86,-827.72,338.3,-823.89,332.95,-834.26,325.51]],[1.29,4.2,[-992.71,364.97,-978.91,371.48,-975.71,364.7,-989.52,358.19]],[1.25,7.2,[-978.24,372.54,-968.96,377.31,-967.34,374.16,-976.62,369.39]],[1.21,10.98,[-970.05,388.66,-976.23,386.09,-978.3,391.08,-972.12,393.65]],[2.27,1.58,[-968.34,385.46,-971.38,384.19,-971.31,384.03,-968.27,385.29]],[2.25,1.58,[-974.15,383.04,-975.17,382.62,-975.1,382.46,-974.08,382.88]],[2.25,1.73,[-972.77,383.56,-974,383.05,-973.98,382.99,-972.74,383.51]],[1.25,4.2,[-966.94,378.58,-960.59,382.07,-957.74,376.89,-964.09,373.4]],[1.32,10.2,[-961.24,373.7,-955.67,376.45,-953.4,371.85,-958.97,369.1]],[1.14,10.15,[-941.9,395.09,-944.7,399.57,-939.83,402.62,-937.02,398.14]],[-.08,4.2,[-1067.83,468.76,-1069.96,473.95,-1064.62,476.13,-1062.49,470.95]],[1.07,1.63,[-1071.15,467.02,-1072.65,470.68,-1072.82,470.61,-1071.32,466.95]],[.95,1.63,[-1073.26,472.18,-1073.54,472.85,-1073.71,472.79,-1073.43,472.11]],[.07,7.2,[-1077.04,462.19,-1075.01,456.3,-1084.46,453.05,-1086.49,458.94]],[.11,7.86,[-1060.23,457.61,-1062.73,464.06,-1052.47,468.03,-1049.98,461.59]],[1.23,1.33,[-1064.42,455.62,-1065.76,459.08,-1065.93,459.01,-1064.59,455.55]],[1.12,1.33,[-1066.84,461.87,-1067.17,462.71,-1067.34,462.65,-1067.01,461.81]],[1.15,1.48,[-1066.35,460.47,-1066.84,461.72,-1066.89,461.7,-1066.41,460.45]],[.22,4.05,[-1071.16,454.79,-1068.72,448.72,-1075.29,446.08,-1077.73,452.15]],[.25,7.1,[-1069.18,447.61,-1065.7,438.71,-1075.95,434.71,-1079.43,443.61]],[.33,4.2,[-1049.66,446.56,-1052.69,451.79,-1045.06,456.2,-1042.03,450.96]],[.34,7.2,[-1053.95,442.81,-1056.11,447.4,-1053.18,448.78,-1051.02,444.19]],[1.4,1.2,[-1055.61,441.64,-1056.7,443.97,-1056.86,443.89,-1055.77,441.57]],[1.34,1.2,[-1057.39,445.43,-1058.07,446.87,-1058.23,446.8,-1057.55,445.35]],[.4,7.1,[-1062.24,438.41,-1058.3,430.93,-1068.03,425.8,-1071.98,433.29]],[.54,4.91,[-1056.13,427.18,-1055.05,420.1,-1065.92,418.43,-1067.01,425.52]],[.52,7.2,[-1046.73,427.98,-1049.46,432.92,-1039.83,438.24,-1037.1,433.3]],[.64,4.05,[-1040.28,425.88,-1042.25,429.62,-1036.23,432.79,-1034.27,429.05]],[.73,7.1,[-1050.28,414.74,-1048.48,409.47,-1058.89,405.91,-1060.69,411.18]],[.67,7.76,[-1040.49,416.57,-1042.66,421.07,-1036.42,424.07,-1034.26,419.57]],[.77,4.2,[-1036.34,410.33,-1038.63,415.14,-1034.78,416.97,-1032.49,412.16]],[1.61,10.15,[-880.32,347.37,-878.1,342.91,-882.9,340.53,-885.11,345]],[1.42,7.2,[-870.25,360.82,-872.22,364.42,-867.23,367.14,-865.27,363.53]],[2.49,1.35,[-873.93,358.41,-875.01,360.39,-875.17,360.3,-874.09,358.33]],[2.46,1.35,[-875.78,361.81,-876.23,362.64,-876.39,362.55,-875.94,361.72]],[1.37,7.94,[-887.24,368.25,-885.48,365.3,-889.73,362.75,-891.5,365.71]],[1.35,10.15,[-888.92,371.87,-887.34,368.38,-897.36,363.85,-898.94,367.33]],[1.27,7.2,[-893.5,380.51,-890.35,374.24,-900.17,369.29,-903.33,375.56]],[1.22,10.77,[-896.28,385.68,-894.19,381.68,-903.95,376.6,-906.03,380.6]],[1.12,4.05,[-885.66,391.86,-889.01,398.2,-881.07,402.4,-877.72,396.06]],[2.19,1.58,[-890.08,389.12,-891.86,392.48,-892.02,392.39,-890.24,389.04]],[2.13,1.58,[-893.26,395.13,-893.76,396.08,-893.92,395.99,-893.42,395.04]],[2.16,1.73,[-892.61,393.8,-893.24,394.98,-893.29,394.95,-892.67,393.77]],[1.15,4.2,[-900.12,392.61,-898.08,389.47,-904.84,385.07,-906.89,388.22]],[.82,7.2,[-912.78,435.93,-916.58,442.92,-906.92,448.17,-903.11,441.17]],[1.9,1.4,[-914.8,434.43,-916.14,436.9,-916.29,436.81,-914.96,434.35]],[1.89,1.4,[-917.57,439.53,-918.93,442.05,-919.09,441.96,-917.72,439.45]],[1.89,1.55,[-916.9,438.21,-917.54,439.39,-917.6,439.36,-916.96,438.18]],[.9,4.84,[-924.87,437.82,-922.08,433.21,-928.49,429.33,-931.28,433.94]],[.76,10.2,[-915.2,445.03,-920.9,454.98,-913.57,459.18,-907.86,449.23]],[1.9,1.45,[-919.31,442.26,-921.03,445.25,-921.18,445.16,-919.47,442.17]],[1.88,1.45,[-922.52,447.86,-925.37,452.82,-925.52,452.73,-922.68,447.77]],[1.89,1.6,[-921.83,446.55,-922.49,447.71,-922.55,447.68,-921.88,446.52]],[.9,7.2,[-931.63,449.01,-927.54,442.78,-936.74,436.75,-940.83,442.98]]],n3:[[1.92,10.15,[-1095.83,381.01,-1099.15,386.8,-1091.06,391.45,-1087.74,385.66]],[1.96,4.05,[-1113.82,384.49,-1111.96,380.56,-1121.22,376.18,-1123.08,380.11]],[2.13,13.2,[-1094.21,372.12,-1098.27,378.96,-1093.22,381.97,-1089.15,375.13]],[1.92,4.2,[-1108.42,380.59,-1106.02,372.23,-1114.87,369.69,-1117.27,378.05]],[2.16,4.05,[-1106.94,367.96,-1105.48,361.23,-1116.23,358.89,-1117.69,365.62]],[3.08,4.2,[-1064.86,261.72,-1061.98,254.23,-1067.61,252.07,-1070.49,259.56]],[3.21,4.2,[-1049.76,249.12,-1053.34,255.73,-1046.65,259.35,-1043.07,252.75]],[3.07,4.2,[-1063.39,246.21,-1059.35,241.77,-1063.21,238.26,-1067.25,242.71]],[4.19,1.38,[-1060.46,249.35,-1059.6,248.41,-1059.47,248.53,-1060.32,249.47]],[4.07,1.38,[-1058.51,247.21,-1055.95,244.38,-1055.82,244.5,-1058.38,247.33]],[3.16,10.95,[-1040.68,239.11,-1043.26,244.32,-1035.87,247.98,-1033.29,242.78]],[4.04,1.44,[-1047.21,235.49,-1048.01,237.1,-1048.17,237.02,-1047.37,235.41]],[4.07,1.44,[-1048.73,238.56,-1050.1,241.32,-1050.26,241.24,-1048.89,238.48]],[3.2,13.2,[-1055.63,225.58,-1054.29,220.3,-1061.25,218.54,-1062.59,223.82]],[4.14,1.42,[-1051.31,227.04,-1050.82,225.11,-1050.65,225.15,-1051.13,227.08]],[4.15,1.42,[-1050.42,223.54,-1049.8,221.08,-1049.63,221.12,-1050.25,223.58]],[2.64,10.2,[-1096.93,350.91,-1099.04,356.38,-1091.98,359.09,-1089.88,353.62]],[2.36,10.2,[-1106.18,357.41,-1105.18,350.93,-1116.05,349.26,-1117.05,355.74]],[2.73,7.2,[-1095.56,346.68,-1097.01,349.87,-1091.8,352.23,-1090.35,349.03]],[2.78,10.2,[-1090.23,345.18,-1091.42,348.37,-1085.39,350.63,-1084.19,347.45]],[3.7,1.7,[-1097.82,341.95,-1098.33,343.31,-1098.49,343.25,-1097.98,341.89]],[3.62,1.7,[-1098.89,344.83,-1099.26,345.8,-1099.43,345.73,-1099.06,344.76]],[2.93,4.2,[-1092.02,334.7,-1094.98,342.01,-1084.79,346.14,-1081.82,338.83]],[3.83,1.4,[-1094.41,333.35,-1095.6,336.29,-1095.77,336.23,-1094.57,333.28]],[3.73,1.4,[-1096.73,339.07,-1097.64,341.31,-1097.8,341.24,-1096.9,339.01]],[3.78,1.55,[-1096.22,337.68,-1096.72,338.92,-1096.78,338.9,-1096.28,337.66]],[3.02,4.2,[-1085.4,327.97,-1088.67,335.03,-1080.98,338.6,-1077.71,331.54]],[3.97,1.36,[-1090.97,325.01,-1092.11,327.48,-1092.28,327.4,-1091.13,324.93]],[3.88,1.36,[-1093.38,330.2,-1094.53,332.7,-1094.7,332.62,-1093.54,330.13]],[3.91,1.51,[-1092.8,328.84,-1093.36,330.05,-1093.42,330.03,-1092.85,328.81]],[2.93,7.2,[-1098.09,326.53,-1095.91,321.53,-1100.42,319.56,-1102.6,324.56]],[3,10.82,[-1104.55,323.24,-1101.64,316.21,-1107.6,313.74,-1110.52,320.77]],[3.16,10.2,[-1084.6,316.44,-1088.41,324.62,-1085.27,326.09,-1081.46,317.9]],[4.11,1.17,[-1087.04,314.91,-1088.18,317.35,-1088.34,317.27,-1087.21,314.84]],[4.01,1.17,[-1089.44,320.07,-1091.15,323.73,-1091.31,323.66,-1089.61,319.99]],[4.04,1.32,[-1088.86,318.71,-1089.43,319.92,-1089.48,319.9,-1088.92,318.68]],[3.16,8.05,[-1080.47,317.6,-1083.14,323.33,-1079.21,325.16,-1076.55,319.43]],[3.14,7.1,[-1084.36,296.59,-1081.99,292.63,-1091.43,286.99,-1093.8,290.95]],[3.09,10.78,[-1072.07,295.81,-1074.54,300.52,-1064.81,305.64,-1062.33,300.92]],[4.15,1.39,[-1075.92,293.39,-1076.76,294.98,-1076.92,294.89,-1076.08,293.3]],[4.15,1.39,[-1077.51,296.41,-1078.72,298.72,-1078.88,298.64,-1077.67,296.33]],[3.16,4.89,[-1078.84,288.38,-1074.82,280.5,-1082.06,276.81,-1086.08,284.7]],[2.99,10.98,[-1066.51,286.3,-1069.35,292.44,-1059.36,297.05,-1056.53,290.92]],[4.14,1.54,[-1070.44,284.1,-1070.99,285.3,-1071.15,285.22,-1070.6,284.03]],[4.14,1.54,[-1072.25,288.02,-1073.57,290.87,-1073.73,290.79,-1072.41,287.95]],[4.13,1.69,[-1071.67,286.66,-1072.24,287.87,-1072.29,287.85,-1071.73,286.63]],[3.6,10.2,[-1078.21,277.75,-1076.29,273.71,-1084.17,269.96,-1086.09,274]],[4.16,1.45,[-1074.46,279.92,-1073.4,277.7,-1073.24,277.77,-1074.3,280]],[4.16,1.45,[-1072.71,276.23,-1072.24,275.25,-1072.08,275.33,-1072.54,276.31]],[2.92,10.15,[-1060.81,273.61,-1063.08,277.78,-1055.21,282.08,-1052.93,277.92]],[3.11,4.2,[-1068.9,269.44,-1066.54,264.44,-1076.49,259.74,-1078.85,264.74]],[2.94,4.05,[-1058.08,266.08,-1060.86,271.99,-1052.72,275.82,-1049.94,269.91]],[3.14,4.78,[-1043.54,245.73,-1045.23,249.91,-1038.48,252.63,-1036.79,248.45]],[4.03,1.18,[-1049.91,242.78,-1050.76,244.89,-1050.93,244.82,-1050.08,242.71]],[4.07,1.18,[-1051.37,246.39,-1051.86,247.62,-1052.03,247.55,-1051.53,246.32]],[3.14,4.2,[-1059.55,235.92,-1058.18,232.65,-1063.75,230.32,-1065.12,233.59]],[4.09,1.71,[-1055.23,238.11,-1054.82,237.12,-1054.65,237.19,-1055.07,238.18]],[4.07,1.71,[-1054.19,235.63,-1053.59,234.2,-1053.42,234.27,-1054.02,235.7]],[3.38,7.2,[-1033.61,212.47,-1036.63,217.17,-1027.39,223.13,-1024.36,218.43]],[3.23,7.91,[-1048.64,214.86,-1048.07,210.79,-1054.53,209.88,-1055.1,213.95]],[3.32,7.1,[-1049.7,209.41,-1048.8,204.95,-1053.69,203.97,-1054.59,208.43]],[3.2,4.2,[-1035.86,199.65,-1038.12,203.99,-1032.55,206.88,-1030.29,202.54]],[4.34,1.39,[-1038.81,197.72,-1039.89,199.8,-1040.05,199.71,-1038.97,197.64]],[4.35,1.39,[-1040.64,201.23,-1041.39,202.69,-1041.55,202.6,-1040.8,201.15]],[3.54,4.2,[-1052.93,202.67,-1049.86,196.74,-1058.77,192.12,-1061.84,198.04]],[4.34,1.51,[-1048.66,205.27,-1048.33,204.64,-1048.17,204.72,-1048.5,205.36]],[4.38,1.51,[-1046.95,201.98,-1045.26,198.73,-1045.1,198.81,-1046.79,202.06]],[4.35,1.66,[-1047.59,203.31,-1046.97,202.12,-1046.92,202.15,-1047.53,203.34]],[3.27,7.2,[-1031.41,189.81,-1033.64,192.97,-1024.66,199.32,-1022.42,196.16]],[4.44,1.69,[-1036.3,185.92,-1037.09,187.04,-1037.24,186.93,-1036.45,185.82]],[4.45,1.69,[-1038.02,188.36,-1038.94,189.65,-1039.09,189.55,-1038.17,188.25]],[3.45,7.98,[-1046.51,194.48,-1043.28,189.18,-1052.67,183.46,-1055.9,188.75]],[3.54,4.2,[-1040.67,168.7,-1039.72,179.42,-1028.76,178.45,-1029.71,167.73]],[5.21,10.86,[-1091.36,221.24,-1086.7,223.94,-1084.38,219.94,-1089.04,217.24]],[5.89,1.61,[-1094.36,225.71,-1091.25,227.51,-1091.34,227.67,-1094.45,225.87]],[5.61,1.61,[-1089.85,228.33,-1089.09,228.77,-1089.18,228.92,-1089.94,228.48]],[5.07,10.2,[-1093.32,226.07,-1085.83,230.2,-1083.6,226.16,-1091.09,222.03]],[4.66,4.89,[-1086.14,224.16,-1082.52,225.95,-1080.35,221.54,-1083.97,219.76]],[5.56,1.37,[-1089.05,229.29,-1087.74,229.94,-1087.82,230.1,-1089.13,229.45]],[5.35,1.37,[-1086.28,230.65,-1084.81,231.38,-1084.89,231.54,-1086.36,230.81]],[4.39,7.88,[-1081.68,225.75,-1078.38,227.37,-1076.66,223.86,-1079.96,222.24]],[5.33,1.24,[-1085.07,231.86,-1084.02,232.38,-1084.09,232.54,-1085.15,232.02]],[5.13,1.24,[-1082.56,233.09,-1081.15,233.79,-1081.23,233.95,-1082.64,233.26]],[4.19,4.2,[-1078.06,227.85,-1074.59,229.63,-1073.06,226.66,-1076.54,224.88]],[4.23,10.15,[-1080.95,232.05,-1076.93,234.48,-1074.89,231.11,-1078.91,228.68]],[5.14,1.63,[-1082.27,233.57,-1080.25,234.78,-1080.35,234.94,-1082.37,233.72]],[4.93,1.63,[-1078.87,235.62,-1077.65,236.36,-1077.74,236.51,-1078.96,235.78]],[4,7.2,[-1076.49,234.68,-1073.17,236.62,-1070.54,232.11,-1073.85,230.17]],[4.92,1.42,[-1077.95,236.49,-1076.87,237.12,-1076.96,237.27,-1078.04,236.64]],[4.77,1.42,[-1075.47,237.94,-1074.03,238.78,-1074.12,238.93,-1075.56,238.09]],[3.76,10.2,[-1075.96,244.05,-1082.3,240.68,-1085.14,246.03,-1078.8,249.4]],[3.98,4.2,[-1080.86,251.22,-1086.01,248.59,-1090.09,256.59,-1084.95,259.22]],[3.5,4.2,[-1073.07,239.17,-1068.55,242.07,-1065.38,237.14,-1069.91,234.24]],[3.17,10.2,[-1062.55,246.1,-1060.21,248.07,-1056.97,244.24,-1059.31,242.26]],[3.61,4.2,[-1135.25,322.61,-1132.65,314.78,-1143.09,311.32,-1145.69,319.14]],[3.53,10.2,[-1127.56,319.23,-1129.38,324.05,-1120.21,327.52,-1118.39,322.69]],[3.74,7.2,[-1123.3,290.67,-1120.92,284.3,-1131.23,280.45,-1133.61,286.82]],[3.92,4.2,[-1119.19,280.89,-1116.88,275.11,-1124.27,272.16,-1126.58,277.94]],[4.41,10.15,[-1136.67,336.58,-1140.68,336.36,-1141.09,343.88,-1137.08,344.1]],[3.4,10.79,[-1128.72,325.02,-1130.92,329.62,-1121.01,334.38,-1118.8,329.78]],[4.66,4.2,[-1141.91,329.75,-1139.94,322.51,-1145.93,320.88,-1147.9,328.11]],[4.67,1.18,[-1138.28,331.1,-1137.53,328.37,-1137.36,328.42,-1138.1,331.15]],[4.65,1.18,[-1136.74,325.48,-1136.12,323.19,-1135.95,323.24,-1136.57,325.52]],[4.63,1.33,[-1137.08,326.92,-1136.73,325.62,-1136.67,325.64,-1137.03,326.93]],[3.56,4.2,[-1124.96,312.25,-1127.3,317.46,-1120.78,320.4,-1118.43,315.19]],[3.8,4.2,[-1115.27,300.52,-1117.26,304.79,-1107.28,309.42,-1105.3,305.15]],[4.64,1.49,[-1118.83,298.48,-1120.1,301.2,-1120.27,301.13,-1119,298.4]],[4.6,1.49,[-1120.78,302.67,-1121.11,303.38,-1121.28,303.3,-1120.95,302.6]],[3.88,10.2,[-1112.97,292.36,-1115.37,298.47,-1105.13,302.5,-1102.73,296.39]],[4.77,1.41,[-1115.89,290.84,-1116.5,292.39,-1116.66,292.33,-1116.05,290.77]],[4.69,1.41,[-1117.59,295.19,-1118.54,297.6,-1118.71,297.54,-1117.76,295.12]],[4.72,1.56,[-1117.1,293.79,-1117.59,295.04,-1117.64,295.01,-1117.15,293.77]],[4.17,10.2,[-1116.1,271.85,-1113.08,266.16,-1118.2,263.45,-1121.21,269.13]],[4.58,4.2,[-1121.73,268.55,-1119.1,263.7,-1124.49,260.78,-1127.12,265.62]],[5.19,1.34,[-1115.22,272.48,-1113.45,269.23,-1113.29,269.31,-1115.06,272.57]],[5.28,1.34,[-1112.68,267.8,-1112.25,267.02,-1112.09,267.11,-1112.52,267.89]],[4.27,7.2,[-1103.7,265.35,-1105.4,268.85,-1099.43,271.75,-1097.73,268.25]],[4.42,4.2,[-1101.67,260.02,-1103.9,264.54,-1094.04,269.41,-1091.8,264.9]],[4.58,4.2,[-1109.44,257.98,-1108.36,252.82,-1115.63,251.31,-1116.7,256.47]],[4.74,7.1,[-1108.12,252.36,-1107.02,248.38,-1113.27,246.65,-1114.37,250.62]],[4.65,10.2,[-1097.29,248.76,-1099.25,252.5,-1091.42,256.61,-1089.46,252.87]],[5.82,1.51,[-1099.18,247.38,-1099.95,248.84,-1100.11,248.76,-1099.34,247.29]],[5.82,1.51,[-1100.7,250.28,-1101.47,251.73,-1101.63,251.65,-1100.86,250.2]],[5.16,4.8,[-1094.82,243.7,-1096.94,247.9,-1088.91,251.94,-1086.8,247.74]],[5.97,1.38,[-1097.53,241.94,-1098.48,243.81,-1098.64,243.73,-1097.69,241.85]],[5.95,1.38,[-1099.21,245.26,-1099.97,246.77,-1100.13,246.69,-1099.37,245.18]],[4.9,7.2,[-1107.33,247.13,-1105.29,240.78,-1112.42,238.48,-1114.46,244.84]],[5.44,10.2,[-1109.28,233.67,-1107.81,230.48,-1112.83,228.18,-1114.29,231.36]],[6.09,1.25,[-1103.54,236.68,-1102.91,235.3,-1102.74,235.37,-1103.38,236.76]],[6.19,1.25,[-1102.23,233.83,-1101.79,232.86,-1101.63,232.94,-1102.07,233.9]],[5.4,10.2,[-1083.17,213.23,-1085.55,217.18,-1082.19,219.2,-1079.8,215.25]],[5.4,4.2,[-1087.53,210.74,-1089.93,215.19,-1086.09,217.26,-1083.69,212.82]],[5.75,4.2,[-1099.77,206.11,-1096.49,198.57,-1106.15,194.36,-1109.44,201.9]],[6.3,1.45,[-1095.41,208.39,-1094.51,206.33,-1094.34,206.41,-1095.24,208.47]],[6.26,1.45,[-1093.31,203.58,-1091.84,200.21,-1091.68,200.28,-1093.15,203.66]],[6.29,1.6,[-1093.86,204.96,-1093.32,203.73,-1093.27,203.76,-1093.8,204.99]],[5.33,10.86,[-1080.23,204.61,-1082.26,208.71,-1076.2,211.71,-1074.17,207.61]],[6.15,1.4,[-1085.61,201.55,-1086.64,203.62,-1086.8,203.55,-1085.77,201.47]],[6.22,1.4,[-1087.36,205.08,-1087.95,206.28,-1088.11,206.2,-1087.52,205]],[5.28,10.15,[-1077.72,200.2,-1079.77,203.97,-1073.56,207.35,-1071.51,203.58]],[6.13,1.34,[-1083.32,196.76,-1084.26,198.49,-1084.41,198.41,-1083.47,196.68]],[6.18,1.34,[-1085.03,199.92,-1085.7,201.14,-1085.86,201.06,-1085.19,199.83]],[6.02,7.2,[-1098.93,196.56,-1096.01,191.29,-1100.53,188.79,-1103.45,194.06]],[6.25,1.42,[-1092.26,200.64,-1091.93,200.04,-1091.77,200.13,-1092.11,200.73]],[6.23,1.42,[-1091.15,198.62,-1089.01,194.75,-1088.85,194.84,-1090.99,198.71]],[5.28,10.2,[-1082.01,197.61,-1084.05,201.31,-1080.13,203.46,-1078.1,199.75]],[5.2,10.82,[-1091.99,198.71,-1089.25,192.77,-1095.14,190.05,-1097.88,195.99]],[5.24,10.2,[-1070.12,186.8,-1073.07,190.58,-1069.85,193.1,-1066.9,189.31]],[6.03,1.52,[-1075.82,181.9,-1076.35,182.59,-1076.5,182.47,-1075.96,181.79]],[6.12,1.52,[-1077.35,183.86,-1079.21,186.24,-1079.35,186.13,-1077.49,183.75]],[5.74,10.9,[-1091.81,182.56,-1089.1,177.19,-1096.17,173.61,-1098.89,178.98]],[5.13,4.2,[-1083.81,179.09,-1080.63,172.11,-1084.65,170.28,-1087.82,177.26]],[6.17,1.43,[-1082.03,180.29,-1081.69,179.55,-1081.53,179.63,-1081.86,180.36]],[6.16,1.43,[-1080.45,176.82,-1078.56,172.67,-1078.39,172.74,-1080.28,176.9]],[6.17,1.58,[-1081.02,178.19,-1080.46,176.97,-1080.41,177,-1080.96,178.21]],[5.28,10.2,[-1070.74,174.23,-1074.53,180.91,-1068.2,184.5,-1064.41,177.82]],[5.38,10.2,[-1060.72,158.01,-1066.39,168.27,-1059.55,172.04,-1053.89,161.79]],[6.96,10.2,[-1076.07,153.09,-1072.12,147.44,-1076.89,144.11,-1080.84,149.76]],[6.34,1.59,[-1069.95,157.79,-1069.43,157.05,-1069.29,157.15,-1069.81,157.89]],[6.35,1.59,[-1067.72,154.59,-1065.61,151.56,-1065.46,151.67,-1067.57,154.69]],[6.34,1.74,[-1068.52,155.83,-1067.76,154.73,-1067.71,154.76,-1068.47,155.86]],[5.18,7.95,[-1046.81,138.19,-1054.22,147.43,-1045.64,154.32,-1038.23,145.08]],[4.88,4.2,[-1007.38,117.08,-1017.54,118.34,-1016.2,129.14,-1006.04,127.88]],[5.05,7.75,[-1021.07,121.97,-1028.29,124.36,-1026.36,130.16,-1019.15,127.78]],[5.84,1.41,[-1021.68,119,-1023.52,119.6,-1023.58,119.43,-1021.74,118.83]],[5.96,1.41,[-1026.37,120.55,-1029.56,121.6,-1029.62,121.43,-1026.42,120.38]],[5.89,1.56,[-1024.98,120.03,-1026.25,120.46,-1026.27,120.4,-1025,119.98]],[4.76,10.2,[-998.97,115.01,-1007.06,117.61,-1003.7,128.09,-995.61,125.49]],[5.59,1.58,[-1000.25,109.88,-1004.19,111.15,-1004.25,110.97,-1000.31,109.71]],[5.67,1.58,[-1007.05,112.06,-1009.01,112.7,-1009.07,112.52,-1007.1,111.89]],[5.64,1.73,[-1005.65,111.56,-1006.93,111.97,-1006.95,111.92,-1005.67,111.51]],[5.83,7.2,[-1066.06,147.79,-1063.1,142.07,-1070.84,138.08,-1073.8,143.8]],[6.36,1.18,[-1064.19,149.15,-1063.4,147.62,-1063.24,147.7,-1064.03,149.23]],[6.49,1.18,[-1062.03,144.95,-1060.92,142.8,-1060.76,142.88,-1061.87,145.03]],[6.41,1.33,[-1062.66,146.29,-1062.05,145.1,-1061.99,145.13,-1062.61,146.32]],[5.05,10.92,[-1033.33,123.42,-1038.75,126.32,-1036,131.45,-1030.58,128.55]]],n4:[[1.97,8,[-843.49,307.72,-848.32,314.6,-840.22,320.29,-835.39,313.41]],[3.04,1.49,[-846.41,305.24,-847.33,306.56,-847.48,306.46,-846.55,305.14]],[3,1.49,[-849.06,309.02,-851.64,312.69,-851.79,312.59,-849.21,308.91]],[3.03,1.64,[-848.25,307.78,-849.02,308.87,-849.07,308.84,-848.3,307.74]],[2.07,4.2,[-854.57,303.05,-852.12,299.25,-859.55,294.46,-862,298.26]],[2.24,10.2,[-849.44,291.08,-840.81,280.66,-849.28,273.65,-857.91,284.06]],[2.56,5.03,[-840.56,265.89,-836.64,260.5,-842.76,256.06,-846.67,261.45]],[3.45,1.45,[-836.09,269.57,-835.59,268.88,-835.44,268.99,-835.94,269.67]],[3.52,1.45,[-833.82,266.45,-831.76,263.62,-831.61,263.72,-833.68,266.56]],[3.48,1.6,[-834.65,267.68,-833.86,266.6,-833.82,266.63,-834.6,267.72]],[2.66,10.2,[-815.04,252.05,-818.93,257.73,-810.9,263.24,-807.01,257.55]],[3.71,1.62,[-817.24,250.11,-817.63,250.69,-817.78,250.59,-817.39,250.01]],[3.66,1.62,[-819.33,253.16,-821.53,256.38,-821.68,256.28,-819.48,253.06]],[3.67,1.77,[-818.53,251.91,-819.29,253.02,-819.34,252.99,-818.58,251.88]],[2.72,10.15,[-805.69,239.36,-811.01,246.83,-806.13,250.31,-800.81,242.84]],[2.9,4.2,[-803.42,234.55,-805.72,237.83,-800.74,241.33,-798.43,238.04]],[3.93,1.31,[-806.36,232.06,-807.32,233.43,-807.47,233.33,-806.51,231.95]],[3.88,1.31,[-808.25,234.76,-809.07,235.92,-809.21,235.81,-808.4,234.65]],[2.97,4.91,[-818.99,228.29,-815.24,222.99,-820.5,219.27,-824.25,224.58]],[3.87,1.44,[-813.92,232.31,-813.35,231.49,-813.2,231.6,-813.77,232.41]],[3.94,1.44,[-811.61,229.04,-809.77,226.43,-809.62,226.54,-811.47,229.15]],[3.91,1.59,[-812.43,230.28,-811.65,229.19,-811.61,229.22,-812.38,230.32]],[3.13,7.2,[-802.73,213.23,-800.51,209.97,-807.52,205.2,-809.74,208.46]],[3.24,4.05,[-799.24,204.98,-796.92,200.43,-804.51,196.57,-806.83,201.12]],[3.39,7.2,[-794.13,193.22,-792.28,190.21,-797.15,187.23,-798.99,190.24]],[4.35,1.15,[-790.19,196.05,-789.6,195.09,-789.44,195.18,-790.03,196.15]],[4.37,1.15,[-788.75,193.71,-787.98,192.45,-787.82,192.54,-788.6,193.8]],[3.4,10.2,[-788.64,191.05,-786.8,187.71,-790.76,185.52,-792.61,188.85]],[3.46,10.2,[-786.43,186.44,-781.56,177.83,-789.68,173.24,-794.55,181.85]],[4.47,1.51,[-784.78,187.78,-782.97,184.59,-782.81,184.67,-784.62,187.87]],[4.52,1.51,[-781.49,181.97,-779.56,178.56,-779.41,178.65,-781.34,182.06]],[4.5,1.66,[-782.18,183.29,-781.52,182.12,-781.47,182.15,-782.13,183.32]],[3.57,10.15,[-781.35,177.29,-775.45,167.4,-783.32,162.71,-789.22,172.6]],[4.58,1.51,[-779.35,178.89,-776.95,174.86,-776.8,174.96,-779.2,178.98]],[4.64,1.51,[-775.41,172.29,-773.09,168.4,-772.94,168.49,-775.26,172.38]],[4.62,1.66,[-776.13,173.58,-775.44,172.43,-775.39,172.46,-776.08,173.62]],[3.71,4.2,[-771.7,167.65,-768.63,161.67,-774.51,158.64,-777.59,164.63]],[3.75,4.78,[-778.41,164.02,-774.88,157.61,-778.57,155.59,-782.09,161.99]],[3.9,10.94,[-769.9,154.56,-765.71,148.26,-770.1,145.34,-774.29,151.64]],[4.81,1.54,[-765.82,157.69,-765.37,157.01,-765.22,157.11,-765.67,157.79]],[4.88,1.54,[-763.7,154.52,-761.24,150.81,-761.09,150.91,-763.55,154.62]],[4.85,1.69,[-764.48,155.78,-763.74,154.66,-763.69,154.69,-764.43,155.81]],[3.9,4.77,[-746.25,153.03,-751.26,161.24,-747.11,163.78,-742.1,155.56]],[5,1.31,[-752.17,149.01,-753.9,151.86,-754.06,151.76,-752.32,148.92]],[4.89,1.31,[-755.46,154.42,-757.54,157.82,-757.7,157.73,-755.62,154.32]],[4.94,1.46,[-754.74,153.13,-755.43,154.27,-755.49,154.24,-754.79,153.1]],[4.02,4.88,[-761.84,147.08,-758.39,142.05,-764.59,137.79,-768.04,142.82]],[4.97,1.44,[-759.1,149.38,-757.65,147.26,-757.5,147.36,-758.95,149.48]],[5.04,1.44,[-756.73,145.92,-755.26,143.78,-755.11,143.88,-756.58,146.02]],[4.04,7.2,[-742.34,147.57,-745.44,152.14,-741.13,155.06,-738.03,150.5]],[5.08,1.63,[-747.32,143.76,-748.95,146.16,-749.1,146.06,-747.47,143.66]],[5.02,1.63,[-749.86,147.5,-750.81,148.9,-750.96,148.8,-750.01,147.4]],[2.54,4.9,[-866.81,255.16,-870.56,260.06,-862.45,266.26,-858.7,261.36]],[3.75,1.55,[-868.83,253.17,-870.02,254.72,-870.16,254.61,-868.97,253.06]],[3.81,1.55,[-871,256,-873.01,258.62,-873.15,258.51,-871.15,255.89]],[2.62,7.75,[-861.67,249.53,-865.31,254.59,-859.53,258.74,-855.89,253.68]],[3.88,1.67,[-864.53,247.04,-865.02,247.73,-865.17,247.62,-864.67,246.94]],[3.77,1.67,[-865.96,249.04,-868.57,252.67,-868.72,252.57,-866.11,248.94]],[2.68,7.97,[-857.9,244.76,-860.87,248.79,-857.1,251.56,-854.13,247.54]],[3.88,1.46,[-860.8,242.19,-861.4,243,-861.54,242.89,-860.94,242.08]],[3.87,1.46,[-862.36,244.3,-864.18,246.78,-864.33,246.67,-862.5,244.2]],[2.78,4.2,[-876.3,235.1,-872.01,228.11,-881.39,222.37,-885.68,229.36]],[3.96,1.23,[-869.99,239.37,-867.77,235.75,-867.62,235.84,-869.84,239.47]],[3.94,1.23,[-866.2,233.19,-865.34,231.79,-865.19,231.88,-866.05,233.28]],[3.88,1.38,[-866.93,234.48,-866.23,233.33,-866.18,233.37,-866.88,234.51]],[2.76,4.2,[-849.82,235.92,-854.73,242.56,-849.12,246.71,-844.2,240.08]],[2.87,7.2,[-868.16,227.36,-864.96,222.55,-874.12,216.46,-877.32,221.27]],[4.06,1.55,[-863.73,230.73,-861.45,227.31,-861.3,227.41,-863.58,230.83]],[3.98,1.55,[-860.56,225.96,-860.14,225.33,-859.99,225.43,-860.41,226.06]],[2.84,7.2,[-845.76,226.65,-850.25,232.87,-846.45,235.61,-841.96,229.4]],[4.14,1.62,[-847.73,224.8,-848.37,225.68,-848.52,225.57,-847.88,224.69]],[4.02,1.62,[-850.13,228.11,-852.63,231.58,-852.78,231.47,-850.27,228.01]],[4.11,1.77,[-849.3,226.88,-850.09,227.97,-850.13,227.93,-849.35,226.85]],[3,10.89,[-852.9,210.48,-847.01,202.5,-850.16,200.19,-856.04,208.17]],[4.25,1.4,[-850.25,212.87,-847.15,208.67,-847.01,208.78,-850.1,212.98]],[4.26,1.4,[-845.37,206.26,-843.95,204.33,-843.8,204.43,-845.23,206.37]],[4.31,1.55,[-846.21,207.48,-845.41,206.4,-845.37,206.44,-846.16,207.52]],[3.17,4.2,[-843.57,199.39,-841.21,195.66,-848.02,191.34,-850.38,195.07]],[4.4,1.44,[-841.16,201.33,-840.78,200.73,-840.63,200.82,-841.01,201.42]],[4.42,1.44,[-839.92,199.36,-838.42,197.01,-838.27,197.1,-839.76,199.46]],[3.4,7.2,[-835.42,180.29,-831.92,176.02,-840.43,169.05,-843.93,173.32]],[4.57,1.19,[-831.24,184.17,-829.33,181.85,-829.19,181.96,-831.1,184.28]],[4.64,1.19,[-828.31,180.6,-827.29,179.36,-827.16,179.48,-828.17,180.71]],[3.38,7.2,[-815.89,183.42,-817.73,186.36,-811.97,189.98,-810.13,187.04]],[4.57,1.41,[-818.14,181.6,-818.62,182.35,-818.77,182.26,-818.29,181.5]],[4.65,1.41,[-819.48,183.73,-820.36,185.13,-820.51,185.03,-819.63,183.63]],[3.46,7.2,[-831.17,175.58,-827.03,170.04,-831.15,166.96,-835.29,172.5]],[3.44,10.93,[-812.39,177.45,-814.85,181.86,-810.67,184.19,-808.21,179.78]],[3.69,11.04,[-823.33,171.3,-820.94,167.09,-825.77,164.35,-828.16,168.55]],[3.52,7.78,[-804.3,172.21,-806.99,175.93,-798.34,182.18,-795.66,178.46]],[4.75,1.21,[-810.22,167.5,-811.25,168.93,-811.4,168.82,-810.36,167.39]],[4.77,1.21,[-812.2,170.24,-813.31,171.78,-813.46,171.67,-812.35,170.14]],[3.54,4.2,[-807.77,169.63,-810.57,173.65,-807.38,175.87,-804.58,171.85]],[3.7,10.2,[-820.1,164.44,-818.29,161.27,-823.73,158.17,-825.54,161.34]],[3.62,8.01,[-826.78,160.87,-824.64,157.55,-833.06,152.13,-835.19,155.44]],[4.77,1.47,[-820.49,165.33,-819.71,164.11,-819.56,164.21,-820.34,165.43]],[4.79,1.47,[-818.83,162.75,-817.98,161.43,-817.83,161.52,-818.68,162.85]],[3.6,7.2,[-799.92,164.53,-803.11,170.08,-795.1,174.7,-791.9,169.14]],[4.92,1.19,[-806.65,160.25,-807.05,160.94,-807.21,160.85,-806.81,160.16]],[4.76,1.19,[-808.55,163.54,-810.2,166.41,-810.35,166.32,-808.71,163.45]],[4.9,1.34,[-807.85,162.24,-808.52,163.4,-808.58,163.37,-807.91,162.21]],[3.76,7.84,[-815.72,155.78,-812.19,149.93,-819.9,145.28,-823.44,151.13]],[3.87,7.2,[-797.63,146.78,-801.42,152.32,-792.34,158.53,-788.55,152.99]],[4.08,10.2,[-806.5,140.55,-804.06,136.27,-807.45,134.34,-809.89,138.62]],[3.9,4.2,[-810.49,138.43,-807.95,134.02,-814.23,130.39,-816.78,134.8]],[3.96,10.15,[-807.58,133.04,-805.21,129.39,-809,126.93,-811.37,130.58]],[4.21,7.2,[-803.66,135.21,-800.88,130.47,-804.09,128.58,-806.88,133.33]],[4.08,7.1,[-775.97,136.42,-781.33,133.05,-787.19,142.36,-781.82,145.74]],[5.35,1.28,[-771.44,129.88,-772.23,129.39,-772.13,129.23,-771.34,129.73]],[5.45,1.28,[-774.77,127.79,-777.39,126.14,-777.3,125.98,-774.67,127.64]],[5.42,1.43,[-773.49,128.53,-774.62,127.82,-774.59,127.77,-773.46,128.48]],[3.96,10.77,[-786.54,129.48,-793.11,139.81,-788.46,142.77,-781.9,132.43]],[5.19,1.53,[-788.66,127.72,-791.44,132.09,-791.59,131.99,-788.81,127.62]],[5.25,1.53,[-793.04,134.62,-795.6,138.65,-795.75,138.55,-793.2,134.53]],[5.24,1.68,[-792.29,133.35,-793.01,134.48,-793.06,134.45,-792.34,133.31]],[4.04,7.2,[-804.82,128.26,-803.14,125.26,-807.03,123.08,-808.71,126.09]],[4.12,7.2,[-766.05,138.03,-771.46,133.78,-778.01,142.11,-772.6,146.37]],[4.29,4.2,[-772.95,129.73,-783.46,123.84,-786.22,128.75,-775.7,134.64]],[4.31,7.78,[-721.13,120.54,-723.79,125.55,-718.11,128.57,-715.44,123.56]],[5.4,1.43,[-728.02,116.48,-728.74,117.82,-728.9,117.73,-728.18,116.39]],[5.31,1.43,[-729.5,119.25,-731.02,122.1,-731.18,122.02,-729.66,119.16]]],n5:[[4.8,10.89,[-854.61,32.91,-857.63,36.12,-849.63,43.66,-846.6,40.45]],[6.01,1.47,[-857.7,29.52,-858.59,30.46,-858.72,30.34,-857.83,29.39]],[5.86,1.47,[-859.7,31.64,-861.2,33.24,-861.33,33.11,-859.83,31.52]],[4.09,4.2,[-890.18,81.74,-897.6,96.88,-889.93,100.65,-882.5,85.51]],[5.26,1.46,[-892.18,80.37,-897.77,91.76,-897.93,91.68,-892.34,80.29]],[5.16,1.46,[-899.09,94.45,-899.92,96.14,-900.08,96.06,-899.25,94.37]],[5.18,1.61,[-898.49,93.1,-899.08,94.31,-899.13,94.28,-898.54,93.08]],[5.58,10.2,[-843.07,-9.84,-840.83,-12.89,-845.68,-16.46,-847.92,-13.4]],[5.53,4.2,[-837.41,-5.73,-835.18,-8.34,-839.67,-12.18,-841.9,-9.58]],[5.49,7.2,[-843.7,-5.1,-841.82,-8.27,-847.54,-11.65,-849.41,-8.47]],[6.48,1.19,[-839.4,-2.15,-838.67,-3.38,-838.52,-3.29,-839.24,-2.06]],[6.52,1.19,[-837.85,-4.78,-837.17,-5.93,-837.01,-5.84,-837.69,-4.69]],[5.79,10.15,[-822.64,-.5,-827.7,3.73,-823.98,8.17,-818.92,3.93]],[5.4,4.89,[-842.4,4.26,-840.37,-1.06,-849.66,-4.59,-851.68,.73]],[5.58,10.2,[-826.9,6.85,-833.55,13.53,-825.75,21.29,-819.11,14.6]],[6.44,1.48,[-832.18,1.11,-834.84,3.78,-834.97,3.65,-832.31,.98]],[6.38,1.48,[-836.96,5.91,-839.32,8.28,-839.45,8.16,-837.08,5.78]],[6.4,1.63,[-835.95,4.82,-836.89,5.77,-836.94,5.73,-835.99,4.78]],[5.19,7.2,[-837.63,11.06,-841.6,15.54,-835.27,21.15,-831.3,16.67]],[5.24,7.2,[-852.36,9.42,-850.69,3.43,-854.65,2.32,-856.32,8.32]],[6.29,1.34,[-847.88,11.03,-847.71,10.44,-847.54,10.48,-847.71,11.08]],[6.3,1.34,[-847.28,8.87,-846.02,4.36,-845.85,4.41,-847.11,8.92]],[5.07,4.2,[-841.03,17.74,-844.05,21.44,-836.69,27.46,-833.66,23.75]],[6.22,1.22,[-844.43,14.51,-846.4,16.93,-846.54,16.81,-844.56,14.4]],[6.17,1.22,[-847.42,18.18,-847.89,18.76,-848.03,18.64,-847.56,18.07]],[4.72,10.2,[-883.43,43.46,-881.89,37.8,-892.5,34.9,-894.05,40.57]],[5.76,1.53,[-880.86,44.53,-880.59,43.52,-880.41,43.57,-880.69,44.58]],[5.81,1.53,[-880.16,41.96,-879.13,38.19,-878.95,38.23,-879.98,42.01]],[4.62,4.2,[-885.06,54.59,-883.26,48.26,-893.84,45.25,-895.64,51.58]],[4.5,4.2,[-890.33,59.82,-888.18,55.47,-895.31,51.94,-897.46,56.28]],[5.56,1.73,[-888.11,61.31,-886.75,58.58,-886.59,58.66,-887.94,61.39]],[5.6,1.73,[-886.03,57.13,-885.64,56.34,-885.48,56.42,-885.87,57.21]],[4.47,7.2,[-898.33,64.57,-895.04,58.64,-898.51,56.71,-901.8,62.64]],[5.45,1.42,[-892.19,68.37,-891.23,66.64,-891.07,66.73,-892.04,68.46]],[5.5,1.42,[-889.77,64.01,-888.56,61.83,-888.41,61.92,-889.62,64.1]],[5.49,1.57,[-890.45,65.33,-889.8,64.16,-889.75,64.19,-890.4,65.36]],[4.33,4.2,[-884.28,69.23,-886.8,74.43,-877.94,78.72,-875.42,73.52]],[4.28,7.2,[-900.2,81.73,-894.99,73.29,-902.25,68.81,-907.46,77.24]],[4.19,7.2,[-905.08,91.3,-900.85,83.28,-907.21,79.93,-911.44,87.95]],[3.96,10.2,[-911.7,109.87,-910.09,105.77,-917.14,103,-918.75,107.1]],[3.9,10.2,[-914.04,114.58,-912.41,111.19,-918.48,108.28,-920.1,111.67]],[3.87,4.2,[-904.23,113.73,-906.78,117.48,-901.87,120.83,-899.31,117.07]],[4.94,1.43,[-906.07,112.05,-906.85,113.19,-907,113.09,-906.22,111.95]],[4.92,1.43,[-907.76,114.53,-909.02,116.38,-909.17,116.28,-907.91,114.43]],[3.6,7.2,[-925.88,134.05,-922.91,130.27,-927.52,126.64,-930.49,130.42]],[5.07,4.05,[-798.08,35.51,-795.85,32.16,-802.05,28.02,-804.28,31.37]],[5.41,4.2,[-786.07,10.84,-769.42,16.35,-767.3,9.93,-783.95,4.43]],[5.47,10.2,[-743.09,29.47,-737.63,31.08,-734.61,20.81,-740.07,19.21]],[5.36,7.81,[-739.12,43.95,-742.05,42.96,-745.3,52.58,-742.37,53.57]],[6.45,1.21,[-736.91,38.52,-737.67,38.27,-737.61,38.1,-736.85,38.35]],[6.45,1.21,[-739.2,37.75,-740.5,37.31,-740.44,37.14,-739.14,37.58]],[3.76,10.15,[-853.72,139.68,-861.99,134.13,-867.23,141.94,-858.96,147.48]],[3.8,7.2,[-858.28,131.52,-855.05,127.22,-860,123.5,-863.24,127.8]],[4.87,1.69,[-855.29,134.21,-853.3,131.57,-853.16,131.68,-855.15,134.32]],[4.9,1.69,[-852.33,130.27,-851.64,129.35,-851.49,129.46,-852.18,130.38]],[3.83,10.2,[-855.59,134.32,-851.86,129.79,-854.7,127.45,-858.43,131.98]],[3.76,4.2,[-840.67,137.11,-843.43,141.98,-837.08,145.58,-834.32,140.71]],[4.9,1.5,[-847.22,133,-847.68,133.8,-847.83,133.71,-847.38,132.91]],[4.86,1.5,[-848.48,135.21,-850.33,138.48,-850.48,138.39,-848.63,135.12]],[3.91,4.2,[-851.37,129,-849.38,126.41,-852.06,124.34,-854.06,126.93]],[3.85,7.1,[-854.8,126.67,-852.71,123.98,-857.17,120.52,-859.26,123.21]],[3.92,10.2,[-848.88,124.88,-844.46,119.04,-853.23,112.4,-857.65,118.24]],[3.95,10.2,[-831.3,120.76,-833.52,124.77,-825.99,128.95,-823.76,124.94]],[5.02,1.65,[-837.03,117.18,-838.06,119.03,-838.21,118.94,-837.19,117.09]],[4.99,1.65,[-838.84,120.44,-839.59,121.8,-839.75,121.71,-839,120.36]],[3.96,7.2,[-849.95,113.75,-846.41,108.87,-855.33,102.42,-858.86,107.31]],[5,1.33,[-844.76,117.94,-842.85,115.29,-842.71,115.4,-844.62,118.04]],[5.05,1.33,[-841.9,113.98,-840.82,112.48,-840.67,112.59,-841.76,114.08]],[4.1,4.2,[-837.1,107.05,-835.05,103.94,-841.61,99.63,-843.65,102.74]],[4.18,4.05,[-832.2,99.38,-829.84,95.63,-834.37,92.78,-836.73,96.52]],[4.22,7.2,[-836.4,91.7,-832.06,86.32,-836.72,82.55,-841.07,87.93]],[5.21,1.23,[-831.18,96.36,-830.28,95.25,-830.14,95.36,-831.04,96.48]],[5.29,1.23,[-828.4,92.92,-826.4,90.44,-826.26,90.56,-828.26,93.03]],[5.26,1.38,[-829.29,94.1,-828.45,93.06,-828.4,93.1,-829.24,94.14]],[4.26,10.2,[-829.17,94.08,-826.68,90.2,-831.78,86.94,-834.26,90.82]],[4.33,7.95,[-817.5,86.21,-819.98,90.34,-810.55,96,-808.07,91.87]],[4.4,7.76,[-811.21,81.78,-813.8,88.26,-803.58,92.34,-800.99,85.86]],[5.49,1.16,[-814.77,79.98,-815.1,80.82,-815.27,80.75,-814.93,79.91]],[5.39,1.16,[-816.21,83.61,-817.61,87.11,-817.78,87.05,-816.38,83.54]],[5.44,1.31,[-815.71,82.21,-816.21,83.46,-816.26,83.43,-815.77,82.19]],[4.42,7.2,[-821.38,81.01,-818.78,76.46,-823.98,73.49,-826.58,78.03]],[4.42,4.2,[-827.08,76.72,-824.85,73.17,-830.74,69.47,-832.97,73.02]],[4.5,7.2,[-825.96,71.05,-819.43,61.92,-826.15,57.11,-832.68,66.24]],[5.48,1.62,[-819.88,75.82,-819.3,75,-819.15,75.11,-819.74,75.93]],[5.6,1.62,[-817.55,72.56,-812.95,66.13,-812.8,66.23,-817.4,72.67]],[5.51,1.77,[-818.37,73.79,-817.59,72.7,-817.54,72.74,-818.32,73.83]],[4.56,10.2,[-805.49,65.53,-810.11,73.95,-802.56,78.09,-797.94,69.67]],[4.66,10.2,[-812.53,64.3,-809.35,59.15,-816.15,54.96,-819.33,60.11]],[4.79,7.83,[-797.91,59.54,-799.5,62.15,-793.14,66.04,-791.54,63.43]],[5.81,1.33,[-801.73,56.8,-802.51,58.1,-802.67,58,-801.88,56.71]],[5.77,1.33,[-803.36,59.48,-803.68,60.01,-803.84,59.92,-803.51,59.39]],[4.76,7.93,[-809.11,57.96,-804.6,50.28,-812.24,45.79,-816.75,53.47]],[4.91,10.2,[-804.16,48.81,-800.91,43.36,-806.25,40.19,-809.49,45.63]],[4.92,4.2,[-810.72,44.94,-807.45,39.46,-810.77,37.47,-814.05,42.95]],[4.99,4.2,[-800.79,42.18,-797.98,38.3,-805.34,32.97,-808.15,36.86]],[5.05,4.2,[-784.5,38.81,-788.16,47.75,-780.28,50.97,-776.63,42.03]],[6.07,1.3,[-791.1,35.74,-793.57,41.79,-793.74,41.72,-791.27,35.67]],[5.98,1.3,[-794.71,44.57,-795.02,45.32,-795.18,45.25,-794.88,44.5]],[6,1.45,[-794.2,43.18,-794.7,44.42,-794.76,44.4,-794.25,43.16]],[5.06,10.2,[-789.41,36.86,-792.2,43.25,-789.21,44.55,-786.42,38.17]],[5.22,4.2,[-782.54,23.22,-786.08,31.54,-780.61,33.87,-777.06,25.55]],[5.42,10.2,[-768.54,16.86,-760.94,19.37,-758.66,12.49,-766.26,9.98]],[5.6,4.2,[-749.14,21.92,-743.58,23.93,-739.84,13.59,-745.4,11.58]],[5.36,4.2,[-742.75,41.85,-746.89,40.49,-750.34,50.93,-746.2,52.3]],[6.46,1.66,[-740.66,36.63,-743.15,35.81,-743.09,35.63,-740.6,36.46]],[6.44,1.66,[-744.69,35.3,-745.46,35.04,-745.41,34.87,-744.63,35.13]],[4.87,4.2,[-775.73,67.49,-773.91,61.52,-783.79,58.51,-785.61,64.47]],[4.98,4.05,[-758.68,53.62,-763.57,65.05,-753.46,69.38,-748.57,57.94]],[5.06,10.2,[-772.45,53.17,-771,49.91,-776.64,47.4,-778.09,50.66]],[4.46,4.2,[-776.03,101.8,-781.23,114.56,-772.06,118.3,-766.86,105.54]],[4.3,10.2,[-791.39,106.06,-788.9,100.11,-798.02,96.28,-800.52,102.23]],[5.3,1.38,[-789.13,107.39,-788.64,106.21,-788.47,106.28,-788.97,107.46]],[5.38,1.38,[-787.48,103.44,-786.36,100.79,-786.2,100.86,-787.31,103.51]],[5.34,1.53,[-788,104.82,-787.48,103.59,-787.43,103.61,-787.95,104.85]],[4.47,10.91,[-786.99,95.71,-785.89,91.8,-789.94,90.65,-791.04,94.56]],[5.46,1.27,[-785.07,96.62,-784.78,95.57,-784.6,95.62,-784.9,96.67]],[5.48,1.27,[-784.33,94.01,-783.78,92.03,-783.6,92.08,-784.16,94.06]],[4.46,4.2,[-793.37,94.95,-791.48,90.02,-796.07,88.26,-797.96,93.19]],[4.52,7.2,[-772.41,91.25,-774.59,97.52,-769.39,99.33,-767.21,93.05]],[4.58,7.1,[-786.92,86.13,-785.67,82.68,-793.66,79.8,-794.91,83.25]],[4.62,7.2,[-769.93,81.03,-772.67,90.05,-765.58,92.2,-762.85,83.18]],[4.64,7.9,[-786.02,81.55,-783.6,75.27,-790.46,72.63,-792.88,78.91]],[4.67,4.05,[-780.39,80.49,-779.29,75.84,-782.96,74.97,-784.07,79.62]],[4.76,10.77,[-783.8,73.25,-781.81,67.01,-786.93,65.38,-788.92,71.61]],[5.75,1.16,[-777.95,75.48,-777.69,74.69,-777.52,74.75,-777.77,75.54]],[5.84,1.16,[-776.78,71.83,-775.74,68.58,-775.57,68.64,-776.61,71.89]],[5.79,1.31,[-777.18,73.26,-776.77,71.98,-776.72,72,-777.13,73.28]],[5,7.2,[-773.96,57.62,-772.46,54.1,-779.22,51.21,-780.72,54.73]],[5.11,10.15,[-769,49.34,-766.08,42.35,-772.34,39.73,-775.26,46.73]],[5.15,7.2,[-756.62,42.07,-759.97,52.51,-753.78,54.49,-750.43,44.06]],[6.21,1.43,[-759.88,40.66,-761.92,47.03,-762.09,46.97,-760.05,40.6]],[6.12,1.43,[-762.84,49.88,-763.44,51.76,-763.61,51.7,-763.01,49.83]],[6.16,1.58,[-762.44,48.46,-762.84,49.73,-762.9,49.72,-762.49,48.44]],[5.26,7.2,[-765.8,38.69,-762.6,31.17,-769.63,28.18,-772.82,35.7]],[5.66,10.84,[-755.37,11.24,-752.34,3.47,-756.36,1.91,-759.39,9.68]],[5.71,7.1,[-759.9,9.56,-756.97,1.79,-765.68,-1.49,-768.61,6.28]],[6.34,4.2,[-745.84,-36.15,-742.84,-43.55,-753.03,-47.69,-756.03,-40.29]],[7.27,1.22,[-739.23,-33.08,-738.95,-33.77,-738.78,-33.7,-739.06,-33.01]],[7.32,1.22,[-737.82,-36.55,-735.96,-41.13,-735.79,-41.07,-737.65,-36.48]],[7.3,1.37,[-738.33,-35.16,-737.83,-36.4,-737.77,-36.38,-738.27,-35.14]],[6.35,10.2,[-736.79,-40.59,-733.24,-48.31,-738.49,-50.73,-742.04,-43]],[6.57,4.05,[-727.2,-48.55,-719.62,-47.04,-718.75,-51.4,-726.32,-52.92]],[4.22,7.86,[-726.05,135.09,-716.21,139.93,-712.46,132.32,-722.3,127.47]],[5.07,1.2,[-729.91,142.13,-726.54,143.78,-726.62,143.95,-729.99,142.29]],[5.02,1.2,[-723.85,145.11,-719.44,147.28,-719.52,147.44,-723.93,145.27]],[5.04,1.35,[-725.2,144.5,-724,145.09,-724.03,145.15,-725.23,144.55]],[3.96,10.2,[-722.04,160.84,-727.5,158.3,-732.13,168.28,-726.68,170.81]],[4.96,1.38,[-718.69,154.45,-719.31,154.17,-719.24,154,-718.62,154.29]],[4.99,1.38,[-720.78,153.48,-724.78,151.63,-724.71,151.46,-720.7,153.32]],[3.99,10.2,[-728.84,158.44,-733.52,156.21,-738.25,166.14,-733.57,168.37]],[5.01,1.58,[-725.03,151.24,-725.87,150.84,-725.79,150.68,-724.95,151.08]],[5.04,1.58,[-727.33,150.14,-730.34,148.71,-730.27,148.55,-727.26,149.98]],[3.86,7.2,[-710.92,165.73,-717.04,162.52,-718.78,165.84,-712.67,169.05]],[3.69,7.2,[-699.87,172.15,-707.06,168.51,-708.58,171.5,-701.39,175.15]],[4.66,1.23,[-696.43,166.14,-697.04,165.83,-696.96,165.67,-696.35,165.97]],[4.75,1.23,[-699.72,164.47,-704.24,162.18,-704.16,162.02,-699.63,164.31]],[4.69,1.38,[-698.37,165.09,-699.57,164.49,-699.54,164.44,-698.35,165.04]],[6.81,4.2,[-967.61,-4.19,-964.88,-12.25,-971.41,-14.46,-974.14,-6.4]],[6.9,10.2,[-956.2,-5.78,-957.8,-2.38,-951.13,.76,-949.53,-2.64]],[7.81,1.74,[-960.07,-7.99,-960.36,-7.38,-960.53,-7.45,-960.24,-8.07]],[7.77,1.74,[-961.05,-5.91,-961.97,-3.96,-962.14,-4.03,-961.22,-5.99]],[7.31,10.15,[-939.09,-33.59,-940.9,-25.14,-935.1,-23.9,-933.29,-32.35]],[8.22,1.29,[-946.76,-35.59,-947.75,-30.96,-947.93,-31,-946.94,-35.63]],[7.99,1.29,[-948.38,-28.03,-948.72,-26.46,-948.89,-26.5,-948.56,-28.07]],[8.05,1.44,[-948.12,-29.49,-948.4,-28.18,-948.46,-28.19,-948.18,-29.5]],[4.92,10.2,[-983.07,89.94,-984.79,84.8,-993.61,87.74,-991.9,92.88]],[5.01,10.98,[-986.71,83.33,-988.81,78.18,-996.36,81.27,-994.25,86.41]],[6.09,1.69,[-984.56,82.83,-985.87,79.63,-985.71,79.56,-984.4,82.76]],[6.16,1.69,[-986.49,78.13,-986.93,77.03,-986.77,76.96,-986.32,78.06]],[5.13,4.2,[-977.22,68.26,-977.07,72.37,-966.82,71.99,-966.97,67.88]],[6.31,1.28,[-981.34,68.06,-981.28,69.68,-981.46,69.68,-981.52,68.07]],[6.27,1.28,[-981.22,71.3,-981.16,72.87,-981.34,72.88,-981.4,71.3]],[5.39,7.2,[-979.81,56.67,-977.98,62.7,-971.18,60.64,-973.01,54.61]],[6.56,1.42,[-985.52,58.03,-985.14,59.28,-985.31,59.33,-985.69,58.08]],[6.45,1.42,[-984.27,62.15,-983.49,64.74,-983.66,64.79,-984.44,62.21]],[6.5,1.57,[-984.75,60.75,-984.36,62.03,-984.42,62.05,-984.81,60.77]],[5.64,4.2,[-989.83,48.53,-985.08,55.59,-975.95,49.45,-980.7,42.39]],[6.72,7.2,[-969.61,15.61,-972.44,23.1,-962.15,26.99,-959.32,19.49]],[7.65,1.42,[-972.08,14.3,-972.45,15.3,-972.62,15.24,-972.24,14.24]],[7.54,1.42,[-973.51,18.11,-975.16,22.45,-975.32,22.39,-973.68,18.05]],[7.62,1.57,[-973.04,16.71,-973.51,17.96,-973.57,17.94,-973.09,16.69]],[6.71,4.2,[-973.5,6.32,-972.14,2.61,-978.03,.46,-979.38,4.16]],[6.73,10.2,[-971.39,2.14,-969.04,-3.3,-975.81,-6.22,-978.16,-.78]],[7,4.2,[-952.86,-14.59,-955.5,-8.23,-948.93,-5.5,-946.29,-11.85]],[7.92,1.52,[-956.03,-16.29,-956.74,-14.57,-956.91,-14.64,-956.19,-16.36]],[7.83,1.52,[-957.9,-11.8,-958.94,-9.29,-959.11,-9.36,-958.06,-11.87]],[7.86,1.67,[-957.37,-13.18,-957.89,-11.95,-957.95,-11.97,-957.43,-13.21]],[6.9,7.2,[-962.14,-21.72,-959.03,-29.62,-965.85,-32.31,-968.97,-24.42]],[7.99,1.35,[-959.85,-20.44,-958.56,-23.72,-958.39,-23.66,-959.68,-20.38]],[8.04,1.35,[-957.45,-26.51,-956.48,-28.99,-956.31,-28.92,-957.29,-26.45]],[8.03,1.5,[-957.95,-25.12,-957.46,-26.36,-957.4,-26.34,-957.89,-25.1]],[7.02,10.15,[-958.63,-30.76,-954.46,-41.21,-961.41,-43.98,-965.58,-33.53]],[7.34,7.2,[-954.53,-43.04,-952,-49.83,-955.43,-51.1,-957.96,-44.32]],[8.35,1.58,[-949.51,-40.8,-948.01,-44.82,-947.84,-44.76,-949.34,-40.74]],[8.47,1.58,[-946.96,-47.64,-946.74,-48.24,-946.57,-48.18,-946.79,-47.57]],[8.44,1.73,[-947.43,-46.23,-946.96,-47.49,-946.91,-47.47,-947.37,-46.21]],[7.58,7.2,[-943.61,-53.93,-941.38,-62.19,-947.66,-63.89,-949.89,-55.63]],[7.84,7.1,[-950.51,-56.88,-948.71,-63,-952.5,-64.11,-954.29,-58]],[7.67,10.2,[-935.13,-61.95,-936.09,-57.54,-929.49,-56.11,-928.54,-60.53]],[4.92,10.96,[-727.24,82.04,-726.18,79.05,-731.65,77.12,-732.7,80.1]],[6.08,1.47,[-722.18,84.2,-721.96,83.58,-721.79,83.64,-722.01,84.26]],[6.1,1.47,[-721.42,82.05,-720.89,80.55,-720.72,80.61,-721.25,82.11]],[4.56,10.2,[-956.41,88.44,-956.65,79.77,-967.65,80.07,-967.4,88.75]],[4.45,10.89,[-949.58,83.49,-940.43,83.56,-940.35,72.56,-949.5,72.49]],[4.42,7.99,[-937.81,90.9,-946.83,91.11,-946.7,96.58,-937.68,96.36]],[4.43,4.2,[-932.7,80.95,-923.6,81.63,-923.11,75.08,-932.21,74.4]],[5.41,1.67,[-933.26,83.8,-931.67,83.92,-931.69,84.1,-933.27,83.98]],[5.36,1.67,[-928.68,84.14,-923.47,84.53,-923.48,84.71,-928.69,84.32]],[5.37,1.82,[-930.16,84.08,-928.82,84.18,-928.83,84.24,-930.16,84.14]],[4.36,7.2,[-926.77,90.01,-933.29,89.29,-934,95.69,-927.48,96.41]],[4.28,4.2,[-920.45,81.53,-912.93,86.16,-907.89,77.96,-915.41,73.34]],[5.33,1.35,[-922.1,83.54,-919.6,85.08,-919.69,85.23,-922.19,83.69]],[5.28,1.35,[-917.04,86.65,-913.98,88.53,-914.08,88.69,-917.14,86.8]],[5.29,1.5,[-918.33,85.92,-917.19,86.62,-917.22,86.67,-918.36,85.97]],[3.33,10.2,[-850.02,177.56,-840.53,185.75,-836.15,180.68,-845.64,172.49]],[3.43,4.2,[-852.99,170.35,-849.04,173.25,-844.29,166.78,-848.24,163.88]],[4.37,1.71,[-855.31,172.91,-853.79,174.03,-853.9,174.17,-855.42,173.06]],[4.37,1.71,[-852.49,174.99,-850.8,176.23,-850.91,176.37,-852.59,175.13]],[3.52,4.2,[-858.05,160.5,-851.08,166.12,-846.26,160.14,-853.23,154.53]],[4.4,1.61,[-863.11,166.23,-858.66,169.81,-858.78,169.95,-863.22,166.37]],[4.38,1.61,[-856.33,171.69,-855.6,172.28,-855.71,172.42,-856.44,171.83]],[4.38,1.76,[-857.51,170.8,-856.47,171.64,-856.51,171.69,-857.55,170.85]],[3.39,7.2,[-860.92,167.84,-856.89,170.71,-853.36,165.74,-857.39,162.88]],[3.56,10.78,[-864.86,157.59,-862.31,159.22,-859.6,154.97,-862.15,153.34]],[3.43,4.2,[-872.35,159.05,-868.76,161.53,-866.68,158.5,-870.27,156.03]],[3.45,7.87,[-876.21,155.55,-873.24,157.97,-869.27,153.09,-872.23,150.67]],[3.48,4.2,[-883.11,152.02,-876.79,144.01,-882.81,139.26,-889.13,147.27]],[4.2,4.2,[-802.53,114.1,-810.47,109.38,-814.31,115.85,-806.38,120.56]],[5.28,1.21,[-799.26,109.29,-800.12,108.78,-800.03,108.63,-799.17,109.14]],[5.29,1.21,[-802.7,107.25,-807.8,104.21,-807.71,104.06,-802.61,107.09]],[5.3,1.36,[-801.4,107.96,-802.55,107.28,-802.52,107.22,-801.37,107.91]],[4.98,4.91,[-877.13,29.96,-874.34,20.85,-884.86,17.63,-887.65,26.75]],[5.49,10.2,[-874.76,19.31,-871.09,1.04,-875,.25,-878.67,18.53]],[5.54,7.2,[-858.78,1.16,-860.38,7.6,-857.08,8.42,-855.48,1.98]],[5.32,1.37,[-864.89,-.72,-865.7,2.52,-865.88,2.48,-865.07,-.76]],[5.83,1.37,[-866.42,5.44,-866.66,6.4,-866.84,6.35,-866.6,5.39]],[5.31,1.52,[-866.12,3.99,-866.44,5.29,-866.5,5.27,-866.17,3.97]],[5.49,7.2,[-872.25,-3.72,-868.39,-16.27,-876.03,-18.62,-879.89,-6.07]],[5.49,10.2,[-871.73,-20.9,-868.46,-23.76,-871.6,-27.35,-874.87,-24.49]],[6.47,1.55,[-869.91,-18.3,-868.86,-19.22,-868.74,-19.08,-869.79,-18.16]],[6.1,1.55,[-867.64,-20.29,-866.12,-21.62,-866,-21.49,-867.53,-20.15]],[5.94,4.2,[-869.48,-26.27,-866.17,-28.86,-869.58,-33.21,-872.89,-30.62]],[6.07,1.37,[-867.18,-22.77,-866.18,-23.55,-866.07,-23.41,-867.07,-22.63]],[5.99,1.37,[-864.91,-24.55,-863.32,-25.79,-863.21,-25.65,-864.8,-24.41]],[6.26,10.2,[-865.49,-30.02,-862.76,-31.85,-865.58,-36.06,-868.31,-34.23]],[7.59,1.36,[-864.13,-27.36,-863.08,-28.06,-862.98,-27.91,-864.03,-27.21]],[5.2,1.36,[-861.73,-28.96,-860.82,-29.58,-860.72,-29.43,-861.63,-28.81]],[4.69,7.77,[-851.85,-25.42,-853.69,-21,-843.53,-16.78,-841.69,-21.2]],[4.33,1.58,[-856.06,-27.55,-857.12,-25,-857.29,-25.07,-856.23,-27.62]],[4.11,1.58,[-857.74,-23.5,-858.17,-22.48,-858.33,-22.54,-857.91,-23.57]],[6.22,4.2,[-861.62,-33.09,-858.9,-35.89,-865.54,-42.32,-868.26,-39.52]],[4.43,4.05,[-848,-32.91,-850.11,-26.92,-839.73,-23.27,-837.62,-29.26]],[3.92,1.66,[-851.72,-34.59,-852.38,-32.69,-852.55,-32.75,-851.88,-34.65]],[3.93,1.66,[-853.38,-29.86,-854.06,-27.94,-854.23,-28,-853.55,-29.92]],[3.72,1.81,[-852.94,-31.27,-853.38,-30.01,-853.44,-30.03,-852.99,-31.29]],[5.82,10.15,[-855.98,-40.39,-852.4,-44.53,-855.63,-47.33,-859.21,-43.19]],[6.79,10.2,[-785.76,-76.61,-772.36,-80.28,-773.79,-85.47,-787.19,-81.79]],[6.52,10.2,[-773.85,-64.99,-791.64,-58.53,-789.91,-53.79,-772.13,-60.25]],[7.68,1.61,[-774.52,-67.86,-788.26,-62.86,-788.33,-63.03,-774.58,-68.02]],[7.59,1.61,[-791.08,-61.84,-792.96,-61.16,-793.02,-61.33,-791.15,-62.01]],[7.62,1.76,[-789.71,-62.39,-790.97,-61.93,-790.99,-61.99,-789.73,-62.45]],[6.77,4.05,[-796.5,-73.61,-790.28,-74.92,-791.53,-80.89,-797.76,-79.58]],[7.58,1.38,[-795.45,-66.92,-792.73,-67.49,-792.7,-67.32,-795.41,-66.74]],[7.65,1.38,[-789.8,-68.11,-788.54,-68.38,-788.5,-68.2,-789.76,-67.93]],[7.63,1.53,[-791.24,-67.76,-789.93,-68.03,-789.91,-67.97,-791.22,-67.7]],[6.54,7.1,[-798.75,-64.56,-793.38,-65.97,-794.64,-70.79,-800.02,-69.38]],[6.39,4.2,[-796.76,-54.9,-804.28,-52.27,-801.74,-44.99,-794.21,-47.62]],[7.5,1.29,[-797.48,-58.04,-798.31,-57.74,-798.37,-57.91,-797.54,-58.21]],[7.44,1.29,[-801.14,-56.76,-805.67,-55.18,-805.73,-55.35,-801.2,-56.93]],[7.48,1.44,[-799.76,-57.29,-801.03,-56.85,-801.05,-56.91,-799.78,-57.35]],[6.47,7.2,[-815.31,-60.34,-810.19,-61.16,-811.24,-67.73,-816.36,-66.91]],[7.37,1.3,[-815.3,-58.07,-812.07,-58.59,-812.04,-58.41,-815.27,-57.89]],[7.43,1.3,[-810.47,-58.84,-809.49,-59,-809.46,-58.82,-810.44,-58.66]],[6.36,4.2,[-805.04,-52.35,-808.74,-51.58,-807.82,-47.18,-804.13,-47.95]],[7.4,1.17,[-805.13,-54.48,-807.26,-54.03,-807.3,-54.21,-805.17,-54.65]],[7.39,1.17,[-808.85,-53.7,-809.51,-53.56,-809.55,-53.74,-808.89,-53.88]],[6.14,10.2,[-829.45,-44.14,-827.66,-48.92,-834.53,-51.5,-836.32,-46.71]],[6.07,7.91,[-830.43,-38.66,-829.25,-42.77,-839.52,-45.74,-840.71,-41.63]],[5.9,7.2,[-820.43,-30.28,-825.18,-25.88,-819.52,-19.77,-814.77,-24.17]],[6.68,4.2,[-833.96,-78.02,-832.11,-82.73,-835.33,-84,-837.19,-79.29]],[6.12,10.15,[-836.99,-64.92,-832.02,-75.11,-838.02,-78.04,-842.99,-67.84]],[6.53,7.82,[-844.02,-55.47,-841.73,-57.99,-846.14,-62.01,-848.44,-59.5]],[5.48,1.59,[-842.61,-53.7,-841.62,-54.79,-841.48,-54.67,-842.47,-53.58]],[5.06,1.59,[-840.53,-55.98,-839.84,-56.74,-839.7,-56.62,-840.39,-55.86]],[6.27,10.15,[-851.28,-45.22,-846.95,-51.01,-849.6,-53,-853.94,-47.21]],[5.51,4.76,[-822.87,-5.58,-826.28,-3.17,-824.04,-.02,-820.64,-2.43]],[6.66,1.67,[-824.71,-8.78,-825.83,-7.98,-825.93,-8.13,-824.81,-8.92]],[6.64,1.67,[-827.15,-7.05,-828.68,-5.96,-828.79,-6.11,-827.25,-7.19]],[5.48,4.2,[-817.67,-3.96,-821.86,-.66,-817.84,4.45,-813.65,1.16]],[5.56,7.82,[-820.04,-7.62,-822.59,-5.72,-820.24,-2.57,-817.69,-4.47]],[6.7,1.68,[-822.03,-10.88,-823.35,-9.89,-823.46,-10.04,-822.14,-11.02]],[6.67,1.68,[-824.65,-8.92,-825.14,-8.55,-825.25,-8.7,-824.76,-9.07]],[5.59,4.2,[-815.61,-9.11,-819.01,-6.43,-813.3,.82,-809.9,-1.86]],[6.73,1.35,[-818.64,-13.52,-820.13,-12.34,-820.25,-12.48,-818.75,-13.66]],[6.7,1.35,[-821.41,-11.33,-822.58,-10.41,-822.7,-10.55,-821.52,-11.47]],[5.83,7.2,[-814.17,-25.68,-807.71,-28.72,-809.63,-32.79,-816.09,-29.75]],[6,7.2,[-815.45,-30.85,-808.85,-34.87,-811.19,-38.71,-817.79,-34.68]],[5.96,10.2,[-786.01,-30.72,-795.14,-25.08,-792.93,-21.5,-783.8,-27.13]],[6.99,1.38,[-787.4,-33.64,-793.81,-29.68,-793.91,-29.83,-787.49,-33.79]],[6.92,1.38,[-796.37,-28.1,-797.13,-27.63,-797.22,-27.78,-796.46,-28.25]],[6.94,1.53,[-795.13,-28.92,-796.27,-28.22,-796.3,-28.27,-795.16,-28.97]],[6.08,10.2,[-781.43,-34.39,-785.68,-31.39,-782.8,-27.32,-778.55,-30.32]],[7.18,1.29,[-784.01,-38.66,-785.74,-37.44,-785.85,-37.59,-784.12,-38.81]],[7.04,1.29,[-787.07,-36.5,-788.84,-35.26,-788.94,-35.4,-787.17,-36.65]],[7.86,7.1,[-1006.1,-.64,-998.36,8.77,-992.25,3.75,-999.99,-5.66]],[7.09,7.2,[-995.74,10.45,-992.92,13.92,-987.3,9.35,-990.12,5.89]],[7.22,7.88,[-986.87,30.95,-999.04,16.99,-1006.5,23.5,-994.33,37.46]],[3.45,10.2,[-993.48,155.34,-1008.67,160.3,-1005.7,169.39,-990.51,164.44]],[3.68,4.05,[-991.61,141.67,-985.34,138.87,-989.46,129.66,-995.73,132.47]],[3.52,7.1,[-978.93,146.3,-986.27,151.14,-983.47,155.4,-976.12,150.56]],[4.71,1.6,[-980.66,143.04,-983.26,144.75,-983.36,144.6,-980.76,142.88]],[4.66,1.6,[-985.77,146.4,-988.59,148.26,-988.69,148.11,-985.86,146.25]],[4.69,1.75,[-984.56,145.54,-985.68,146.28,-985.71,146.23,-984.59,145.49]],[4.02,4.2,[-952.88,131.54,-956.12,135.34,-948.69,141.67,-945.45,137.87]],[3.75,7.2,[-950.66,127.22,-953.18,130.57,-944.49,137.11,-941.97,133.77]],[4.23,4.85,[-943.78,119.28,-948.85,126.78,-942.31,131.19,-937.24,123.7]],[5.01,1.74,[-947.9,116.07,-950.39,119.75,-950.54,119.65,-948.05,115.97]],[5.05,1.74,[-952.07,122.23,-953.36,124.14,-953.51,124.04,-952.22,122.13]],[5.06,1.89,[-951.28,120.98,-952.03,122.09,-952.08,122.06,-951.33,120.95]],[4.01,10.2,[-947.07,110.65,-947.11,115.27,-938.39,115.34,-938.35,110.72]],[5.16,1.69,[-950.36,110.28,-950.38,113,-950.56,113,-950.54,110.27]],[5.11,1.69,[-950.39,114.62,-950.4,115.59,-950.58,115.59,-950.57,114.62]],[4.19,7.2,[-957.28,110.05,-957.15,104.28,-965.26,104.1,-965.4,109.86]],[4.11,4.2,[-945.92,103.19,-945.85,109.31,-937.4,109.21,-937.48,103.09]],[5.31,1.34,[-950.19,102.89,-950.17,104.81,-950.35,104.81,-950.37,102.89]],[5.24,1.34,[-950.15,106.43,-950.11,109.71,-950.29,109.71,-950.33,106.43]],[4.3,10.2,[-948.26,98.4,-948.11,102.36,-937.12,101.94,-937.27,97.98]],[4.34,4.2,[-956.45,102.06,-957.23,93.98,-967.01,94.92,-966.23,103]],[4.67,10.91,[-955.52,78.99,-955.61,74.39,-966.61,74.61,-966.52,79.21]],[4.93,7.2,[-957.23,65.02,-957.34,60.58,-968.34,60.85,-968.23,65.29]],[5.49,7.2,[-958.58,36.45,-962.05,32.82,-966.61,37.18,-963.14,40.81]],[6.05,4.93,[-924.06,-16.17,-929.7,.3,-921.55,3.09,-915.91,-13.37]],[7.22,1.38,[-928.81,-18.16,-932.54,-7.29,-932.71,-7.34,-928.98,-18.22]],[7.03,1.38,[-933.51,-4.45,-934.68,-1.04,-934.85,-1.09,-933.68,-4.51]],[7.07,1.53,[-933.08,-5.86,-933.51,-4.6,-933.57,-4.62,-933.13,-5.88]],[8.53,7.2,[-943.87,-85.33,-942.36,-88.32,-948.21,-91.29,-949.73,-88.29]],[9.21,1.52,[-937.19,-81.56,-936.84,-82.26,-936.67,-82.18,-937.03,-81.47]],[9.29,1.52,[-936.1,-83.7,-935.36,-85.18,-935.2,-85.1,-935.94,-83.62]],[3.24,4.2,[-969.23,167.23,-965.3,161.74,-968.72,159.29,-972.65,164.78]],[4.22,1.72,[-967.24,169.09,-965.21,166.25,-965.06,166.36,-967.1,169.19]],[4.32,1.72,[-963.46,163.81,-962.9,163.03,-962.75,163.13,-963.32,163.92]],[4.27,1.87,[-964.28,165.04,-963.5,163.96,-963.45,163.99,-964.23,165.08]],[3.15,4.2,[-959.35,171.76,-962.84,176.58,-958.94,179.4,-955.45,174.58]],[3.18,10.91,[-972.71,172.66,-969.81,169.09,-973.8,165.85,-976.69,169.42]],[3.05,7.2,[-977.54,180.54,-972.46,174.4,-977.58,170.16,-982.67,176.3]],[2.91,7.2,[-969.02,181.02,-979.3,194.62,-972.54,199.73,-962.26,186.13]],[2.81,8.02,[-998.29,196.31,-995.82,193.64,-1000.76,189.08,-1003.23,191.75]],[3.79,1.58,[-994.21,200.55,-993.05,199.3,-992.92,199.42,-994.08,200.68]],[3.83,1.58,[-991.96,198.11,-991.27,197.36,-991.13,197.48,-991.82,198.23]],[2.77,10.87,[-996.33,203.4,-993.81,199.78,-996.96,197.59,-999.48,201.2]],[3.9,10.2,[-966.95,117.21,-967.8,124.06,-960.61,124.95,-959.76,118.1]],[5.12,1.48,[-974.19,115.97,-974.5,118.43,-974.68,118.41,-974.37,115.94]],[5.05,1.48,[-974.87,121.41,-975.13,123.5,-975.31,123.48,-975.05,121.39]],[5.08,1.63,[-974.74,119.93,-974.9,121.26,-974.96,121.26,-974.8,119.93]]],n6:[[.48,7.2,[-928.6,470.65,-933.36,480.9,-928.3,483.25,-923.54,473]],[1.7,1.54,[-934.44,467.56,-937.8,474.8,-937.96,474.72,-934.6,467.48]],[1.58,1.54,[-939.06,477.52,-939.49,478.44,-939.66,478.37,-939.23,477.44]],[1.6,1.69,[-938.49,476.16,-939.05,477.37,-939.11,477.35,-938.54,476.13]],[.29,4.2,[-958.81,496.25,-949.33,481.4,-958.61,475.48,-968.08,490.33]],[.15,7.1,[-967.79,509.36,-963.35,502.67,-969.47,498.62,-973.9,505.31]],[-.46,7.2,[-954.12,548.33,-942.23,555.02,-938.15,547.77,-950.03,541.08]],[-.46,7.2,[-946.08,562.85,-955.35,558.45,-959.95,568.12,-950.67,572.53]],[-.65,10.82,[-930.99,576.57,-936.28,572.63,-942.48,580.95,-937.19,584.89]],[.33,1.37,[-926.67,571.36,-928.45,570.04,-928.34,569.89,-926.56,571.21]],[.39,1.37,[-930.85,568.24,-932.52,567,-932.42,566.85,-930.74,568.1]],[.36,1.52,[-929.63,569.09,-930.71,568.29,-930.67,568.24,-929.6,569.04]],[-.82,10.15,[-1079.05,551.1,-1079.94,554.63,-1071.61,556.75,-1070.72,553.22]],[.18,1.65,[-1083.86,549.52,-1084.24,551.03,-1084.42,550.98,-1084.03,549.47]],[.16,1.65,[-1084.64,552.6,-1084.93,553.72,-1085.1,553.67,-1084.82,552.55]],[-1.54,10.78,[-1090.06,638.37,-1097.03,635.7,-1098.4,639.28,-1091.43,641.95]],[-.38,1.64,[-1087.73,633.26,-1090.61,632.16,-1090.55,631.99,-1087.66,633.09]],[-.4,1.64,[-1093.41,631.08,-1095.35,630.34,-1095.29,630.17,-1093.35,630.92]],[-.4,1.79,[-1092.01,631.57,-1093.26,631.09,-1093.24,631.03,-1091.99,631.51]],[-1.26,7.2,[-1097.71,599.11,-1099.02,601.87,-1093.4,604.53,-1092.09,601.77]],[-1.22,4.2,[-1093.98,593.9,-1095.29,597.85,-1091.14,599.22,-1089.83,595.27]],[-.18,1.6,[-1096.6,592.66,-1096.83,593.35,-1097,593.29,-1096.77,592.6]],[-.19,1.6,[-1097.34,594.89,-1098.13,597.28,-1098.3,597.22,-1097.51,594.83]],[-.94,7.9,[-1082.32,560.87,-1084.61,565.77,-1074.64,570.43,-1072.35,565.53]],[.1,1.28,[-1086.71,558.43,-1086.98,559.01,-1087.14,558.93,-1086.88,558.36]],[.08,1.28,[-1087.67,560.48,-1089.3,563.97,-1089.46,563.89,-1087.83,560.4]],[-1.01,4.2,[-1098.52,568.59,-1092.58,550.41,-1103.04,547,-1108.97,565.17]],[-.8,4.2,[-1089.95,546.99,-1088.13,542.39,-1098.35,538.33,-1100.18,542.93]],[-.76,4.05,[-1078.33,536.05,-1080.62,544.94,-1069.97,547.69,-1067.68,538.8]],[-.65,4.83,[-1072.6,523.95,-1076.3,534.18,-1065.96,537.92,-1062.25,527.69]],[-.51,7.2,[-1079.68,513.42,-1077.5,506.45,-1083.77,504.49,-1085.95,511.46]],[-.35,7.2,[-1068.41,503.56,-1066.02,495.13,-1076.6,492.14,-1078.99,500.56]],[-.13,4.9,[-1060.02,495.48,-1057.92,489.82,-1067.82,486.14,-1069.93,491.8]],[-.14,10.92,[-1051.51,492.29,-1053.09,497.31,-1046.47,499.4,-1044.88,494.38]],[.04,4.2,[-1055.72,478.55,-1053.75,473.42,-1058.97,471.41,-1060.94,476.54]],[1.07,1.27,[-1053.51,479.77,-1052.78,477.86,-1052.61,477.93,-1053.34,479.84]],[1.1,1.27,[-1052.19,476.35,-1051.29,474,-1051.12,474.06,-1052.03,476.42]],[.74,7.2,[-1030.98,426.96,-1027.78,428.73,-1025.6,424.79,-1028.8,423.02]],[1.59,1.5,[-1034.42,432.45,-1033.49,432.97,-1033.58,433.13,-1034.51,432.61]],[1.53,1.5,[-1032.08,433.75,-1030.61,434.57,-1030.7,434.72,-1032.16,433.91]],[1.51,10.77,[-1140.84,472.22,-1142.54,476.14,-1132.46,480.53,-1130.75,476.61]],[1.12,7.2,[-1144.3,458.52,-1138.79,447.59,-1146.91,443.49,-1152.43,454.42]],[1.63,7.2,[-1141.57,476.74,-1143.79,481.03,-1134.02,486.08,-1131.8,481.79]],[1.4,7.2,[-1138.77,468.1,-1140.18,471.5,-1133.43,474.3,-1132.02,470.9]],[2.14,1.23,[-1140.74,466.91,-1141.05,467.66,-1141.21,467.59,-1140.9,466.84]],[2.2,1.23,[-1141.67,469.15,-1142.41,470.95,-1142.58,470.88,-1141.83,469.09]],[1.3,4.2,[-1135.3,463.19,-1137.25,467.65,-1130.07,470.78,-1128.12,466.32]],[2.06,1.21,[-1138.54,461.39,-1139.58,463.78,-1139.75,463.71,-1138.7,461.32]],[2.16,1.21,[-1140.23,465.26,-1140.77,466.49,-1140.93,466.42,-1140.4,465.19]],[1.22,10.98,[-1134.32,458.11,-1135.85,461.18,-1129.41,464.37,-1127.89,461.3]],[2.05,1.29,[-1135.9,456.93,-1136.45,458.04,-1136.62,457.96,-1136.07,456.85]],[1.99,1.29,[-1137.17,459.49,-1137.74,460.63,-1137.9,460.55,-1137.34,459.41]],[1.2,7.2,[-1129.78,454.6,-1131.28,458.05,-1121.7,462.22,-1120.19,458.77]],[2.06,1.19,[-1133.24,452.7,-1133.9,454.22,-1134.07,454.14,-1133.41,452.63]],[1.99,1.19,[-1134.55,455.7,-1135.03,456.8,-1135.19,456.73,-1134.71,455.63]],[1.24,10.15,[-1127.7,443.61,-1131.28,451.87,-1122.3,455.76,-1118.72,447.5]],[1.71,10.2,[-1142.23,442.47,-1140.98,436.86,-1145.93,435.75,-1147.18,441.36]],[2.18,1.46,[-1138.56,443.65,-1137.91,440.75,-1137.74,440.79,-1138.39,443.69]],[2.23,1.46,[-1137.56,439.17,-1137.15,437.36,-1136.98,437.4,-1137.38,439.21]],[1.6,7.2,[-1130.01,415.86,-1131.37,422.56,-1126.78,423.49,-1125.42,416.8]],[2.62,10.2,[-1146.14,416.73,-1143.47,407.11,-1149.62,405.41,-1152.29,415.03]],[2.3,10.81,[-1126.71,399.85,-1128.21,404.11,-1121.41,406.51,-1119.91,402.25]],[3.11,1.66,[-1129.87,398.37,-1130.42,399.91,-1130.59,399.85,-1130.04,398.31]],[3.09,1.66,[-1130.96,401.44,-1131.61,403.29,-1131.78,403.23,-1131.13,401.38]],[2.37,10.92,[-1137.64,392.36,-1137.22,387.26,-1142.29,386.84,-1142.71,391.94]],[2.48,7.2,[-1137.28,385.47,-1132.85,370.58,-1138.68,368.84,-1143.11,383.73]],[.78,7.89,[-981.31,457.4,-984.28,463.27,-976.02,467.45,-973.04,461.58]],[.58,7.9,[-991.12,474.78,-994.75,482.6,-991.91,483.91,-988.28,476.09]],[.18,4.2,[-1019.59,497.67,-1017.64,492.58,-1027.9,488.63,-1029.86,493.72]],[1.38,1.4,[-1013.26,500.48,-1012.37,498.17,-1012.21,498.24,-1013.1,500.55]],[1.35,1.4,[-1011.79,496.66,-1011.05,494.74,-1010.89,494.81,-1011.62,496.72]],[-1.12,4.05,[-1049.06,603.91,-1053.12,611.26,-1043.49,616.58,-1039.43,609.23]],[-1.29,7.2,[-1054.1,614.66,-1059.54,627.84,-1049.37,632.03,-1043.93,618.85]],[.02,1.59,[-1056.23,613.4,-1059.58,621.51,-1059.74,621.44,-1056.4,613.33]],[-.16,1.59,[-1060.72,624.28,-1061.94,627.23,-1062.1,627.16,-1060.89,624.21]],[-.15,1.74,[-1060.2,622.89,-1060.71,624.13,-1060.77,624.11,-1060.26,622.87]],[-1.86,7.2,[-1102.3,674.26,-1099.33,666.94,-1105.73,664.34,-1108.7,671.67]],[-.68,1.24,[-1095.45,677.42,-1095.1,676.57,-1094.94,676.64,-1095.28,677.49]],[-.58,1.24,[-1093.98,673.79,-1092.21,669.45,-1092.05,669.51,-1093.81,673.86]],[-.65,1.39,[-1094.49,675.18,-1093.98,673.94,-1093.93,673.96,-1094.43,675.21]],[-1.11,4.2,[-1018.25,621.35,-1022.26,619.31,-1025.74,626.15,-1021.73,628.19]],[-1.04,4.05,[-994.05,618.42,-989.11,621.24,-985.42,614.78,-990.35,611.96]],[-1.04,7.94,[-1037.98,601.78,-1029.05,605.86,-1024.93,596.84,-1033.87,592.76]],[-1.16,10.79,[-1008.21,626.95,-1012.47,625.44,-1014.99,632.56,-1010.72,634.07]],[-.14,1.71,[-1007.09,624.83,-1008.42,624.36,-1008.36,624.19,-1007.03,624.66]],[-.13,1.71,[-1009.95,623.82,-1012.01,623.09,-1011.95,622.92,-1009.89,623.65]],[-1.22,10.15,[-997.12,632.67,-1002.45,629.85,-1006.44,637.38,-1001.11,640.21]],[-1.99,4.2,[-933.74,643.57,-939.02,649.62,-930.74,656.86,-925.45,650.81]],[-1.76,4.2,[-937.87,632.46,-935.89,629.46,-940.19,626.63,-942.16,629.64]],[-1.48,7.2,[-917.04,630.95,-922.9,637.77,-917.34,642.53,-911.49,635.71]],[-.61,1.53,[-923.02,625.36,-924.28,626.82,-924.41,626.7,-923.16,625.24]],[-.67,1.53,[-926.23,629.09,-929.33,632.71,-929.47,632.59,-926.37,628.98]],[-.66,1.68,[-925.3,627.94,-926.18,628.96,-926.22,628.92,-925.35,627.9]],[-1.28,10.15,[-937.77,616.64,-929.62,606.63,-937.27,600.41,-945.41,610.42]],[-1.3,10.2,[-910.78,615.38,-913.72,619.8,-908.55,623.24,-905.61,618.82]],[-.39,1.74,[-915.27,611.98,-917.2,614.89,-917.35,614.79,-915.42,611.88]],[-.43,1.74,[-918.1,616.24,-918.59,616.98,-918.74,616.88,-918.25,616.14]],[-1.24,4.2,[-905.42,609.24,-909.11,614.48,-900.12,620.81,-896.43,615.58]],[-.27,1.28,[-909.84,605.7,-910.67,606.88,-910.82,606.78,-909.99,605.6]],[-.42,1.28,[-912.4,609.34,-913.93,611.51,-914.08,611.4,-912.55,609.23]],[-.37,1.43,[-911.59,608.1,-912.36,609.19,-912.41,609.16,-911.64,608.06]],[-1.55,7.2,[-902.49,603.17,-905.18,606.79,-901.03,609.88,-898.34,606.26]],[-1.39,10.15,[-897.66,596.69,-900.98,601.51,-891.92,607.75,-888.6,602.93]],[-1.19,4.2,[-908.22,590.83,-903.19,583.67,-907.07,580.94,-912.1,588.1]],[-.33,1.45,[-905.23,593.36,-903.83,591.37,-903.68,591.48,-905.08,593.47]],[-.32,1.45,[-902.1,588.92,-899.79,585.63,-899.64,585.73,-901.96,589.02]],[-.32,1.6,[-902.91,590.16,-902.14,589.06,-902.09,589.1,-902.86,590.19]],[-.53,7.2,[-1015.31,570.69,-1023.66,566.45,-1027.02,573.06,-1018.67,577.3]],[.51,1.57,[-1011.73,564.4,-1013.8,563.35,-1013.72,563.19,-1011.64,564.24]],[.52,1.57,[-1016.48,561.99,-1020.7,559.85,-1020.62,559.69,-1016.39,561.83]],[.54,1.72,[-1015.13,562.62,-1016.33,562.01,-1016.3,561.96,-1015.11,562.56]],[-.56,4.05,[-986.38,579.77,-994.11,577.68,-995.22,581.8,-987.49,583.89]],[-.61,10.15,[-982.84,571.55,-974.36,575.33,-971.59,569.11,-980.07,565.34]],[-.72,4.2,[-1006.88,591.03,-1019.46,587.97,-1022.06,598.66,-1009.48,601.72]],[-.71,10.15,[-996.09,585.09,-998.38,590.01,-991.01,593.43,-988.72,588.51]],[.53,10.77,[-1019.17,458.65,-1007.54,463.17,-1004.86,456.25,-1016.48,451.74]],[1.37,1.53,[-1021.71,464.22,-1016.55,466.22,-1016.62,466.39,-1021.77,464.39]],[1.38,1.53,[-1013.76,467.31,-1009.43,468.99,-1009.49,469.16,-1013.82,467.48]],[1.38,1.68,[-1015.16,466.82,-1013.91,467.3,-1013.93,467.36,-1015.18,466.88]],[-1.13,4.2,[-932.61,595,-927.67,597.95,-922.03,588.51,-926.97,585.56]],[-.98,4.2,[-942.82,599.65,-946.32,596.75,-951.29,602.74,-947.79,605.65]],[-.88,7.2,[-947.92,587.55,-943.7,590.88,-940.33,586.59,-944.54,583.27]],[-.9,4.2,[-951.19,602.98,-957.32,598.36,-963.93,607.15,-957.81,611.76]],[.08,1.21,[-946.77,597.68,-947.32,597.27,-947.21,597.13,-946.66,597.54]],[.14,1.21,[-949.71,595.47,-953.46,592.65,-953.35,592.51,-949.6,595.32]],[.08,1.36,[-948.5,596.32,-949.57,595.51,-949.53,595.47,-948.46,596.27]],[-1.88,10.97,[-951.75,652.11,-958.86,647.46,-963.78,654.99,-956.67,659.64]],[-1.58,7.1,[-967.81,645.55,-976.13,641.68,-980.77,651.66,-972.45,655.52]],[-1.23,7.94,[-968.76,627.09,-966.01,629.74,-961.98,625.56,-964.73,622.91]],[-.42,1.31,[-973.43,631.43,-971.87,632.94,-971.99,633.07,-973.56,631.56]],[-.48,1.31,[-970.7,634.06,-970.18,634.57,-970.3,634.7,-970.83,634.19]],[-1.41,4.05,[-976.84,640.87,-984.02,637.5,-988.7,647.45,-981.51,650.83]],[-2.42,7.1,[-864.05,600.15,-867.54,604.08,-862.5,608.57,-859,604.64]],[-2.23,4.2,[-856.67,603.11,-863.15,610.18,-859.1,613.89,-852.62,606.82]],[-2.42,4.2,[-878.45,607.04,-870.73,596.46,-875.22,593.18,-882.94,603.77]],[-2.07,7.2,[-885.03,603.77,-877.73,594.56,-881.23,591.78,-888.53,601]],[-2.52,7.2,[-868.46,606.67,-872.3,612.95,-868.46,615.3,-864.62,609.02]],[-2.37,7.2,[-868.03,615.54,-870.91,618.8,-862.7,626.03,-859.83,622.76]],[-1.48,1.27,[-871.91,611.65,-873.44,613.39,-873.58,613.27,-872.05,611.54]],[-1.48,1.27,[-874.51,614.61,-875.25,615.45,-875.39,615.33,-874.65,614.49]],[-2.46,4.2,[-882.05,613.64,-879.29,608.99,-885.09,605.55,-887.85,610.19]],[-2.15,7.2,[-894.38,616.07,-891.24,612.1,-895.54,608.71,-898.67,612.68]],[-1.55,1.19,[-888.22,621.39,-887.39,620.34,-887.25,620.45,-888.08,621.5]],[-1.51,1.19,[-886.39,619.07,-884.65,616.87,-884.51,616.98,-886.25,619.18]],[-2.44,7.81,[-873.14,623.09,-878.77,630.22,-872.13,635.47,-866.5,628.34]],[-1.55,1.46,[-877.17,619.46,-877.72,620.16,-877.86,620.04,-877.31,619.35]],[-1.56,1.46,[-879.58,622.51,-883.24,627.13,-883.38,627.02,-879.72,622.4]],[-1.55,1.61,[-878.7,621.32,-879.53,622.37,-879.58,622.33,-878.75,621.28]],[-2.75,4.05,[-882.59,631.28,-884.5,634.49,-880.64,636.79,-878.73,633.58]],[-2.62,10.2,[-893.13,631.76,-890.74,627.45,-897.78,623.53,-900.18,627.84]],[-2.53,10.2,[-878.09,635.44,-879.98,637.99,-876.07,640.89,-874.18,638.34]],[-1.64,1.36,[-884.03,630.61,-884.9,631.78,-885.05,631.67,-884.18,630.5]],[-1.64,1.36,[-885.87,633.08,-886.34,633.72,-886.48,633.61,-886.01,632.98]],[-2.69,7.1,[-886.04,634.84,-888.33,638.32,-879.75,643.98,-877.45,640.5]],[-2.69,10.2,[-889.12,639.05,-891.95,643,-883.4,649.14,-880.57,645.19]],[-2.72,7.2,[-905.92,649.69,-899.92,640.27,-904.62,637.27,-910.63,646.69]],[-1.76,1.43,[-904.5,651.01,-904.08,650.34,-903.92,650.44,-904.35,651.11]],[-1.72,1.43,[-902.46,647.81,-898.12,641,-897.97,641.1,-902.31,647.91]],[-1.75,1.58,[-903.22,649.09,-902.5,647.96,-902.45,647.99,-903.17,649.12]],[-2.84,10.93,[-892.97,647.67,-897.08,654.75,-892.61,657.34,-888.51,650.26]],[-2.82,10.2,[-911.63,662.22,-905.38,653.78,-912.04,648.86,-918.28,657.3]],[-2.34,10.2,[-856.81,589.98,-860.25,594.28,-852.37,600.58,-848.94,596.28]],[-2.15,10.2,[-860.51,578.92,-858.73,576.05,-864.12,572.72,-865.89,575.59]],[-2.14,7.2,[-854.87,570.72,-851.86,566.62,-856.77,563.02,-859.78,567.12]],[-1.63,4.94,[-854.27,551.66,-851.52,547.77,-856.48,544.26,-859.23,548.15]],[.92,7.2,[-851.48,394.11,-848.94,388.05,-857.88,384.3,-860.42,390.35]],[.85,7.78,[-854.32,400.12,-851.92,394.99,-860.45,391,-862.85,396.12]],[.51,4.2,[-867.91,447.28,-871.25,445.75,-874.59,453.04,-871.25,454.56]],[1.54,1.43,[-866.23,444.44,-867.75,443.74,-867.67,443.58,-866.15,444.27]],[1.55,1.43,[-869.22,443.07,-870.2,442.62,-870.13,442.45,-869.14,442.9]],[.39,10.15,[-860.47,448.34,-866.81,446.1,-869.2,452.86,-862.86,455.1]],[.14,10.82,[-849.95,454.1,-859.25,449.97,-863.71,460.02,-854.42,464.15]],[.73,7.2,[-890.58,433.94,-894.95,432.33,-897.53,439.31,-893.16,440.93]],[.73,7.98,[-889.89,426.53,-884.29,429,-879.85,418.93,-885.45,416.47]],[.7,4.2,[-885.62,435.76,-888.99,434.21,-890.93,438.39,-887.56,439.95]],[.59,7.94,[-876.27,442.65,-880.81,441.08,-882.05,444.67,-877.5,446.24]],[.98,10.15,[-1041.55,397.54,-1039.37,392.89,-1043.77,390.83,-1045.95,395.48]],[.87,7.1,[-1041.17,403.77,-1039.26,400.12,-1047.55,395.78,-1049.46,399.42]],[-1.8,10.2,[-883.8,580.03,-878.39,583.37,-874.68,577.36,-880.08,574.02]],[-2.02,8.04,[-875.89,584.88,-871.95,587.69,-867.49,581.44,-871.43,578.63]],[1.24,7.2,[-1109.78,423.56,-1110.72,426.89,-1101.85,429.41,-1100.9,426.08]],[1.09,7.2,[-1117.29,420.04,-1115.37,416.33,-1118.58,414.68,-1120.49,418.38]],[1.3,10.87,[-1102.33,413.57,-1102.99,417.63,-1092.23,419.39,-1091.57,415.33]],[2.2,1.21,[-1107.81,412.31,-1107.97,413.26,-1108.14,413.23,-1107.99,412.28]],[2.11,1.21,[-1108.23,414.86,-1108.59,417.06,-1108.77,417.04,-1108.41,414.83]],[1.2,4.2,[-1113.52,407.27,-1112.25,403.88,-1117.92,401.76,-1119.19,405.14]],[1.38,4.2,[-1102.9,404.53,-1104.18,409.37,-1093.55,412.19,-1092.27,407.35]],[2.26,1.49,[-1104.83,403.65,-1105.17,404.95,-1105.34,404.9,-1105,403.61]],[2.21,1.49,[-1105.59,406.51,-1106.29,409.17,-1106.47,409.12,-1105.76,406.47]],[1.38,7.2,[-1110.98,397.12,-1109.59,392.92,-1116.27,390.71,-1117.66,394.91]],[2.39,1.74,[-1109.22,398.08,-1108.34,395.41,-1108.17,395.46,-1109.05,398.13]],[2.47,1.74,[-1107.83,393.87,-1107.61,393.21,-1107.44,393.27,-1107.66,393.93]],[1.46,4.85,[-1097.09,397.14,-1096.47,400.85,-1092.9,400.25,-1093.52,396.54]],[2.37,1.72,[-1103.11,397.8,-1102.93,398.89,-1103.1,398.92,-1103.29,397.83]],[2.21,1.72,[-1102.66,400.49,-1102.37,402.21,-1102.54,402.24,-1102.83,400.52]],[1.53,10.2,[-1109.18,391.74,-1107.58,388.33,-1114.87,384.91,-1116.47,388.32]]],n7:[[4.41,6.2,[-749.91,118.41,-746.78,110.56,-756.95,106.51,-760.07,114.35]],[5.41,2.4,[-747.52,119.35,-747.46,119.18,-747.29,119.25,-747.36,119.41]],[5.43,2.4,[-746.78,117.48,-746.71,117.31,-746.54,117.38,-746.61,117.54]],[5.46,2.4,[-746,115.52,-745.93,115.35,-745.76,115.42,-745.83,115.58]],[5.49,2.4,[-745.22,113.56,-745.15,113.39,-744.98,113.46,-745.05,113.62]],[5.51,2.4,[-744.47,111.69,-744.4,111.52,-744.24,111.59,-744.3,111.75]],[6.37,6.2,[-694.06,-12.7,-691.76,-29.15,-720.67,-33.2,-722.98,-16.75]],[7.98,.45,[-701.95,-62.01,-701.51,-70.55,-692.97,-70.11,-693.41,-61.57]],[7.98,3.4,[-699.94,-63.82,-699.7,-68.54,-694.98,-68.29,-695.23,-63.58]],[8.02,1.05,[-686.04,-58.25,-686.41,-66.22,-686.23,-66.23,-685.86,-58.26]],[8.15,1.05,[-686.57,-69.64,-686.92,-77.23,-686.74,-77.24,-686.39,-69.64]],[5.1,3.9,[-721.27,69.77,-720.48,66.47,-726.99,64.91,-727.78,68.22]],[4.37,4.05,[-753.86,128.56,-750.45,121.51,-759.36,117.2,-762.77,124.24]],[4.84,10.2,[-731.23,87.82,-728.77,83.02,-734.64,80,-737.11,84.8]],[4.64,4.2,[-740.48,101.07,-738,96.17,-744.91,92.67,-747.39,97.57]],[4.98,10.2,[-735.84,73.97,-732.29,64.61,-742.58,60.7,-746.13,70.07]],[4.9,10.15,[-737.9,80.84,-736.23,76.14,-746.59,72.46,-748.26,77.16]],[5.15,4.05,[-721.85,65.27,-717.01,52.4,-727.31,48.53,-732.14,61.4]],[5.92,10.2,[-722.59,35.62,-715.77,15.77,-726.17,12.2,-732.99,32.05]],[6.08,10.15,[-713.27,.75,-708.72,-9.95,-718.85,-14.25,-723.39,-3.55]],[5.87,7.1,[-718.22,14.3,-715.84,8.71,-724.49,5.02,-726.87,10.61]],[7.11,7.2,[-688.58,-41.7,-687.45,-57.14,-698.42,-57.94,-699.55,-42.51]],[5.04,10.2,[-702.71,75.48,-705.18,80.02,-698.69,83.56,-696.21,79.02]],[5.12,7.85,[-702.79,68.51,-704.72,73.3,-694.52,77.41,-692.59,72.62]],[6.33,7.2,[-673.41,-9.77,-676.9,-1.51,-669.16,1.75,-665.67,-6.5]],[6.57,10.2,[-657.81,-24.6,-662.18,-14.41,-656.53,-11.98,-652.15,-22.18]],[6.64,4.94,[-664.09,-28.11,-665.38,-24.55,-662.25,-23.42,-660.96,-26.98]],[7.01,7.91,[-664.79,-59.07,-666.18,-53.44,-662.74,-52.59,-661.35,-58.23]],[6.78,7.2,[-666.82,-52.7,-667.96,-45.78,-662.95,-44.95,-661.82,-51.87]],[7.23,4.2,[-673.41,-86.06,-670.85,-73.69,-661.09,-75.72,-663.65,-88.08]],[4.99,7.2,[-724.83,77.53,-723.78,74.35,-729.09,72.59,-730.14,75.77]],[6.13,1.61,[-720.36,79.38,-720.08,78.52,-719.91,78.58,-720.19,79.44]],[6.16,1.61,[-719.57,76.99,-719.09,75.53,-718.92,75.59,-719.4,77.04]],[5.61,7.1,[-687.94,35.57,-691.93,43.31,-688.77,44.94,-684.78,37.19]],[5.76,5,[-686,29.33,-688.28,33.97,-680.22,37.93,-677.94,33.29]],[5.85,10.97,[-683.24,25.73,-685.14,29.33,-680.92,31.56,-679.01,27.96]],[7.06,1.66,[-690.39,21.54,-691.09,22.86,-691.25,22.78,-690.55,21.46]],[7.01,1.66,[-691.85,24.29,-692.63,25.76,-692.79,25.68,-692.01,24.21]],[5.6,3.45,[-711.13,35.78,-709.79,32.15,-712.98,30.97,-714.32,34.6]],[5.73,3.45,[-708.39,28.34,-707.12,24.92,-710.31,23.74,-711.57,27.16]],[5.78,3.45,[-707.1,24.86,-706.12,22.21,-709.31,21.03,-710.29,23.68]],[5.82,3.45,[-706.1,22.15,-704.72,18.44,-707.91,17.26,-709.29,20.98]],[5.88,3.45,[-704.7,18.38,-703.36,14.75,-706.55,13.57,-707.89,17.2]],[5.95,3.45,[-703.34,14.7,-702.15,11.46,-705.34,10.28,-706.53,13.52]],[6,3.45,[-702.13,11.4,-700.71,7.59,-703.9,6.41,-705.31,10.23]],[6.07,3.45,[-700.69,7.53,-699.69,4.81,-702.88,3.63,-703.88,6.35]],[6.14,3.45,[-699,2.86,-698.47,.65,-701.78,-.14,-702.31,2.07]],[5.92,3.45,[-683.7,22.12,-684.7,24.83,-681.51,26.01,-680.51,23.29]],[5.97,3.45,[-682.44,18.71,-683.67,22.06,-680.49,23.24,-679.25,19.89]],[4.53,3.45,[-720.55,110.37,-722.6,113.76,-719.69,115.52,-717.64,112.13]],[4.62,3.45,[-717.41,105.17,-719.18,108.1,-716.27,109.86,-714.5,106.93]],[4.73,10.2,[-698.05,98.96,-693.27,101.7,-689.29,94.75,-694.08,92.01]],[5.58,1.73,[-700.44,102.42,-697.2,104.28,-697.29,104.43,-700.53,102.58]],[5.54,1.73,[-695.79,105.08,-695.05,105.51,-695.14,105.66,-695.88,105.24]],[4.58,10.2,[-692.38,104.25,-686.74,107.32,-683.76,101.86,-689.4,98.78]],[5.52,1.5,[-693.86,106.23,-692.43,107.01,-692.52,107.17,-693.95,106.39]],[5.46,1.5,[-689.8,108.45,-687.6,109.64,-687.69,109.8,-689.89,108.6]],[5.49,1.65,[-691.12,107.78,-689.95,108.42,-689.98,108.47,-691.15,107.83]],[4.37,7.1,[-690.17,123.57,-696.09,120.46,-701.2,130.2,-695.28,133.31]],[4.61,10.15,[-681.72,104.71,-679.23,106.42,-675.9,101.58,-678.39,99.86]],[5.44,1.48,[-686.05,110.37,-685.14,111,-685.24,111.15,-686.15,110.52]],[5.41,1.48,[-683.8,111.92,-682.98,112.48,-683.08,112.63,-683.91,112.07]],[4.42,4.05,[-685.2,109.57,-682.66,111.35,-679.56,106.93,-682.1,105.15]],[4.29,4.2,[-679.05,125.75,-684.25,123.45,-687.46,130.71,-682.26,133.02]],[5.3,1.57,[-677.04,122.08,-678.61,121.39,-678.53,121.22,-676.96,121.92]],[5.33,1.57,[-680.09,120.73,-682.88,119.5,-682.8,119.33,-680.01,120.57]],[4.24,10.2,[-671.36,116.67,-664.69,120.68,-659.02,111.25,-665.69,107.24]],[5.26,1.46,[-672.75,118.3,-670.09,119.9,-670.19,120.05,-672.85,118.45]],[5.21,1.46,[-667.52,121.44,-665.48,122.67,-665.57,122.83,-667.62,121.6]],[5.23,1.61,[-668.82,120.72,-667.67,121.41,-667.7,121.47,-668.85,120.78]],[4.91,10.2,[-659.02,87.45,-665.05,84.65,-669.68,94.63,-663.64,97.43]],[5.94,1.35,[-655.36,80.38,-656.1,80.04,-656.03,79.87,-655.28,80.22]],[5.98,1.35,[-658.83,78.78,-662.03,77.29,-661.95,77.13,-658.75,78.61]],[5.96,1.5,[-657.46,79.35,-658.68,78.79,-658.65,78.74,-657.44,79.3]],[5.1,7.86,[-674.86,78.95,-680.35,76.73,-683.89,85.52,-678.4,87.73]],[6.13,1.27,[-671.65,71.93,-675.45,70.4,-675.39,70.23,-671.58,71.77]],[6.17,1.27,[-676.96,69.79,-677.79,69.46,-677.72,69.29,-676.89,69.63]],[5.3,7.2,[-683.38,57.4,-674.83,61.79,-670.79,53.92,-679.34,49.53]],[6.24,1.64,[-684.65,59.12,-681.42,60.78,-681.5,60.94,-684.74,59.28]],[6.2,1.64,[-678.75,62.15,-675.48,63.83,-675.56,63.99,-678.83,62.31]],[6.22,1.79,[-680.09,61.52,-678.9,62.13,-678.92,62.18,-680.12,61.57]],[5.44,7.2,[-691.81,51.7,-683.29,56.24,-679.84,49.77,-688.36,45.23]],[5.93,7.2,[-656.84,17.45,-644.36,23.21,-640.42,14.67,-652.9,8.91]],[5.96,7.1,[-672.68,26.35,-676.83,24.74,-678.72,29.6,-674.57,31.21]],[6.83,4.78,[-630.73,-29.69,-621.77,-27.25,-618.89,-37.87,-627.85,-40.3]],[6.47,10.2,[-635.31,-13.07,-642.97,-16.77,-647.21,-7.99,-639.56,-4.29]],[7.25,1.25,[-633.86,-15.27,-638.54,-17.53,-638.46,-17.7,-633.78,-15.44]],[7.3,1.25,[-641.24,-18.84,-642.15,-19.28,-642.07,-19.44,-641.16,-19]],[7.3,1.4,[-639.88,-18.24,-641.09,-18.82,-641.06,-18.88,-639.86,-18.3]],[6.29,10.15,[-647.24,-32.27,-635.79,-26.98,-632.49,-34.12,-643.94,-39.41]],[6.47,7.2,[-646.54,-20.18,-650.71,-22.07,-655.24,-12.04,-651.06,-10.16]],[6.94,4.2,[-655.56,-45.35,-651.17,-44.09,-649.32,-50.58,-653.7,-51.84]],[7.5,1.21,[-657.99,-38.11,-657.13,-37.86,-657.18,-37.69,-658.04,-37.94]],[7.51,1.21,[-655.57,-37.42,-652.94,-36.66,-652.99,-36.49,-655.62,-37.24]],[7.13,7.2,[-650.26,-58.32,-653.68,-58.59,-653.99,-54.49,-650.57,-54.23]],[7.12,4.2,[-655.1,-59.07,-658.82,-59.04,-658.8,-55.35,-655.08,-55.37]],[7.12,4.2,[-710.98,-89.68,-715.01,-88.08,-710.94,-77.86,-706.91,-79.46]],[7.05,10.2,[-715.1,-87.05,-720.88,-85.34,-718.18,-76.17,-712.4,-77.87]],[6.97,4.2,[-722.19,-84.59,-727.57,-82.92,-724.31,-72.41,-718.93,-74.09]],[6.26,3,[-717.14,58.38,-717.35,58.74,-717.77,58.74,-717.98,58.38,-717.76,58.01,-717.35,58.02]],[7.03,3,[-684.92,17.06,-685.13,17.42,-685.56,17.42,-685.76,17.06,-685.55,16.69,-685.13,16.69]],[7.65,3,[-673.23,-26.28,-673.44,-25.92,-673.86,-25.92,-674.07,-26.28,-673.86,-26.65,-673.44,-26.64]],[7.99,2.2,[-683.62,-58.09,-683.79,-57.92,-683.96,-58.09,-683.79,-58.26]],[6.7,2.2,[-705.55,29.78,-705.72,29.95,-705.89,29.78,-705.72,29.61]]],n8:[[7.74,8.6,[-684.31,-115.32,-680.22,-122.12,-686.7,-126.02,-690.79,-119.23]],[7.32,10.2,[-684.07,-85.71,-687.1,-100.46,-692.29,-99.4,-689.26,-84.65]],[7.65,7.1,[-690.9,-83.8,-696.13,-97.74,-699.8,-96.36,-694.57,-82.43]],[7.9,4.6,[-678.88,-123.53,-675.34,-131.14,-685.31,-135.79,-688.85,-128.17]],[8.21,10.15,[-673.48,-136.88,-672.29,-143.7,-683.13,-145.58,-684.31,-138.76]],[8.37,13.2,[-671.19,-144.58,-670.03,-149.9,-680.78,-152.24,-681.94,-146.93]],[8.48,7.83,[-669.37,-150.62,-667.87,-156.09,-678.48,-158.99,-679.98,-153.53]],[8.63,4.05,[-667.51,-157.42,-665.21,-163.13,-675.41,-167.24,-677.71,-161.53]],[8.93,10.15,[-664.91,-174.37,-662.98,-180.41,-672.12,-183.32,-674.05,-177.28]],[9.18,7.2,[-660.44,-181.82,-659.19,-187.99,-668.72,-189.92,-669.97,-183.75]],[9.41,10.2,[-658.42,-194.14,-657.12,-199.35,-665.54,-201.46,-666.85,-196.25]],[9.6,7.2,[-655.9,-199.76,-654.86,-204.92,-665.64,-207.1,-666.69,-201.94]],[9.76,7.94,[-654.78,-207.06,-653.91,-213.01,-664.79,-214.61,-665.67,-208.65]],[10.32,7.1,[-654.74,-214.97,-653.6,-223.54,-664.5,-224.99,-665.64,-216.43]],[11.9,4.2,[-653.29,-238.49,-652.62,-243.46,-663.52,-244.93,-664.19,-239.95]],[12.69,7.2,[-648.29,-243.42,-646.92,-253.32,-657.81,-254.83,-659.18,-244.93]],[13.3,13.2,[-683.33,-258.42,-682.14,-266.58,-693.03,-268.16,-694.21,-260]],[12.57,13.2,[-686.82,-244.86,-685.4,-256.37,-696.32,-257.72,-697.74,-246.2]],[7.66,4.8,[-669.94,-103.58,-669.83,-99.91,-658.83,-100.25,-658.95,-103.92]],[7.78,4.7,[-665.44,-110.93,-666.34,-105.31,-655.47,-103.58,-654.58,-109.2]],[7.9,10.2,[-663.8,-116.17,-664.67,-111.73,-654.91,-109.82,-654.04,-114.25]],[8.11,4.2,[-657.89,-129.92,-660.44,-122.06,-649.98,-118.66,-647.43,-126.51]],[8.27,4.5,[-654.56,-135.63,-656.22,-129.62,-645.62,-126.69,-643.96,-132.7]],[8.42,4.2,[-656.61,-145.78,-658.66,-138.95,-648.12,-135.79,-646.07,-142.62]],[9.89,4.05,[-643.83,-213.37,-644.66,-209.07,-637.47,-207.67,-636.64,-211.97]],[9.74,7.1,[-637.02,-208.58,-638.34,-200.34,-627.48,-198.6,-626.16,-206.85]],[9.49,11.04,[-638.67,-197.1,-639.09,-188.8,-628.1,-188.25,-627.68,-196.55]],[8.95,5.05,[-640.15,-169.76,-641.38,-161.97,-630.51,-160.26,-629.28,-168.05]],[13.01,7.1,[-635.02,-255.65,-637.34,-237.87,-630.98,-237.04,-628.66,-254.82]],[11.36,4.2,[-638.85,-234.52,-640.57,-224.08,-630.93,-222.49,-629.21,-232.92]],[9.63,4.05,[-642.46,-202.31,-642.73,-197.71,-639.35,-197.51,-639.08,-202.11]],[10.68,1.57,[-646.52,-202.9,-646.67,-200.31,-646.85,-200.32,-646.7,-202.91]],[10.54,1.57,[-646.77,-198.69,-646.83,-197.6,-647.01,-197.61,-646.95,-198.7]],[7.59,7.2,[-691.74,-107.17,-687.37,-115.24,-695.64,-119.71,-700,-111.64]],[7.2,7.85,[-702.14,-94.9,-710.21,-90.45,-705.73,-82.32,-697.66,-86.77]],[7.31,7.2,[-722.04,-105.47,-718.06,-102.53,-712.41,-110.2,-716.39,-113.14]],[8.18,1.38,[-727.21,-99.05,-725.2,-97.57,-725.31,-97.42,-727.32,-98.9]],[8.1,1.38,[-723.9,-96.6,-722.67,-95.7,-722.77,-95.55,-724.01,-96.46]],[8.19,1.65,[-711.6,-92.18,-713.4,-91.46,-713.47,-91.63,-711.66,-92.35]],[8.14,1.65,[-714.91,-90.86,-716.27,-90.32,-716.34,-90.49,-714.98,-91.03]],[8.14,1.36,[-715.78,-90.6,-717.25,-90.17,-717.3,-90.34,-715.83,-90.78]],[8.08,1.36,[-718.81,-89.71,-722.24,-88.7,-722.29,-88.87,-718.86,-89.88]],[7.14,7.2,[-730.44,-99.95,-720.85,-97.07,-719.22,-102.48,-728.81,-105.37]],[8.03,1.67,[-723.01,-88.38,-724.47,-87.92,-724.52,-88.09,-723.06,-88.55]],[7.98,1.67,[-726.01,-87.44,-729.06,-86.49,-729.11,-86.66,-726.07,-87.61]],[8.84,4.2,[-631.54,-147.83,-635.83,-148.81,-637.99,-139.33,-633.7,-138.35]],[8.94,10.2,[-606.07,-141.65,-617.65,-143.32,-619.21,-132.43,-607.63,-130.76]],[10.08,1.72,[-605.38,-143.93,-611.75,-144.85,-611.72,-145.02,-605.36,-144.11]],[10.02,1.72,[-614.72,-145.27,-617.66,-145.7,-617.64,-145.87,-614.69,-145.45]],[10.03,1.87,[-613.24,-145.11,-614.57,-145.3,-614.56,-145.36,-613.24,-145.17]],[9.12,7.1,[-605.75,-150.36,-600.12,-150.27,-600.04,-155.55,-605.66,-155.64]],[10.44,10.89,[-583.82,-208.58,-594.97,-209.08,-595.47,-198.1,-584.32,-197.59]],[11.53,1.23,[-583.38,-210.49,-586.34,-210.62,-586.34,-210.8,-583.37,-210.67]],[11.46,1.23,[-589.34,-210.76,-595.23,-211.03,-595.22,-211.21,-589.33,-210.94]],[11.51,1.38,[-587.86,-210.74,-589.2,-210.8,-589.2,-210.86,-587.86,-210.8]],[10.22,7.2,[-602.22,-207.79,-615.98,-207.86,-616.02,-200.4,-602.26,-200.33]],[11.39,1.43,[-601.85,-212.75,-608.9,-212.78,-608.9,-212.96,-601.85,-212.93]],[11.3,1.43,[-611.9,-212.8,-616.31,-212.82,-616.31,-213,-611.9,-212.98]],[11.32,1.58,[-610.42,-212.84,-611.76,-212.85,-611.76,-212.91,-610.42,-212.9]],[10.56,7.2,[-615.23,-224.34,-600.04,-223.32,-599.38,-233.08,-614.58,-234.09]],[11.36,1.4,[-615.84,-220.52,-604.74,-219.78,-604.75,-219.6,-615.85,-220.34]],[11.43,1.4,[-601.75,-219.58,-599.94,-219.46,-599.96,-219.28,-601.76,-219.4]],[11.42,1.55,[-603.23,-219.63,-601.89,-219.54,-601.89,-219.48,-603.23,-219.57]],[10.28,10.2,[-628.82,-222.09,-620.67,-220.73,-619.14,-229.86,-627.29,-231.22]],[10.15,4.2,[-619.18,-214.38,-635.06,-215.27,-635.43,-208.64,-619.55,-207.75]],[8.42,3,[-670.23,-85.89,-670.44,-85.53,-670.86,-85.53,-671.07,-85.89,-670.85,-86.26,-670.44,-86.26]],[8.58,2.2,[-683.77,-102.99,-683.94,-102.82,-684.11,-102.99,-683.94,-103.16]],[8.74,2.2,[-672.45,-112.22,-672.62,-112.05,-672.79,-112.22,-672.62,-112.39]],[8.96,2.2,[-669.04,-122.87,-669.21,-122.7,-669.38,-122.87,-669.21,-123.04]],[9.16,2.2,[-674.31,-136.69,-674.48,-136.52,-674.65,-136.69,-674.48,-136.86]],[9.44,2.2,[-661.9,-144.73,-662.07,-144.56,-662.24,-144.73,-662.07,-144.9]],[9.68,2.2,[-658.33,-155.66,-658.5,-155.49,-658.67,-155.66,-658.5,-155.83]],[9.86,2.2,[-664.03,-169.28,-664.2,-169.11,-664.37,-169.28,-664.2,-169.45]],[10.11,2.2,[-652.18,-178.14,-652.35,-177.97,-652.52,-178.14,-652.35,-178.31]],[10.37,2.2,[-649.35,-189.28,-649.52,-189.11,-649.69,-189.28,-649.52,-189.45]],[11.27,2.2,[-640.97,-223.1,-641.14,-222.93,-641.31,-223.1,-641.14,-223.27]],[12.29,2.2,[-648.5,-235.95,-648.67,-235.78,-648.84,-235.95,-648.67,-236.12]],[13.08,2.2,[-637.65,-246,-637.82,-245.83,-637.99,-246,-637.82,-246.17]],[14.04,2.2,[-636,-257.38,-636.17,-257.21,-636.34,-257.38,-636.17,-257.55]],[15.14,2.2,[-643.55,-270.09,-643.72,-269.92,-643.89,-270.09,-643.72,-270.26]],[15.28,.6,[-634.85,-274.12,-628.76,-276.66,-633.15,-279.96]],[15.58,3,[-633.72,-277.57,-631.93,-278.22,-631.28,-276.43,-633.07,-275.78]]],r1:[[14.43,10.2,[-14.62,-84.22,-15.49,-89.98,-25.87,-88.41,-25,-82.65]],[14.34,10.2,[-13.8,-78.82,-14.61,-84.18,-24.99,-82.61,-24.18,-77.25]],[14.18,7.2,[-13.02,-73.62,-13.8,-78.78,-24.18,-77.21,-23.4,-72.05]],[14.05,7.3,[-12.11,-67.62,-13.01,-73.58,-23.39,-72.01,-22.49,-66.05]],[13.95,4.3,[-11.05,-60.62,-12.1,-67.58,-22.49,-66.01,-21.44,-59.05]],[13.88,3.95,[-10.48,-56.82,-11.05,-60.58,-18.96,-59.39,-18.39,-55.63]],[13.84,4.07,[-9.85,-52.62,-10.47,-56.78,-18.38,-55.59,-17.76,-51.43]],[13.78,4.19,[-9.06,-47.42,-9.84,-52.58,-17.75,-51.39,-16.97,-46.23]],[13.72,7.2,[-8.4,-43.02,-9.05,-47.38,-19.44,-45.81,-18.78,-41.45]],[13.68,7.2,[-7.64,-38.02,-8.39,-42.98,-18.77,-41.41,-18.02,-36.45]],[13.63,4,[-6.98,-33.62,-7.64,-37.98,-16.53,-36.64,-15.88,-32.28]],[13.59,4,[-6.34,-29.42,-6.97,-33.58,-15.87,-32.24,-15.24,-28.08]],[13.52,4,[-5.74,-25.42,-6.34,-29.38,-15.24,-28.04,-14.64,-24.08]],[13.35,7.25,[-3.94,-13.52,-4.55,-17.58,-14.94,-16.01,-14.32,-11.95]],[13.32,13.3,[-2.98,-7.12,-3.94,-13.48,-14.32,-11.91,-13.36,-5.55]],[13.24,10.2,[-2.48,-3.87,-2.97,-7.08,-13.35,-5.51,-12.87,-2.3]],[13.09,13.2,[-.12,11.78,-1,5.97,-11.38,7.54,-10.5,13.35]],[13.01,10.2,[.74,17.48,-.12,11.82,-10.5,13.39,-9.64,19.05]],[12.95,6.8,[1.57,22.98,.75,17.52,-9.64,19.09,-8.81,24.55]],[12.86,10.3,[2.63,29.98,1.58,23.02,-8.81,24.59,-7.76,31.55]],[12.79,7.7,[3.44,35.38,2.63,30.02,-7.75,31.59,-6.94,36.95]],[12.75,4.1,[4.2,40.38,3.45,35.42,-8.42,37.21,-7.67,42.17]],[12.67,4.4,[4.95,45.38,4.2,40.42,-4.7,41.76,-3.95,46.72]],[12.57,10.2,[5.86,51.38,4.96,45.42,-5.42,46.99,-4.52,52.95]],[12.5,10.2,[6.7,56.98,5.86,51.42,-4.52,52.99,-3.68,58.55]],[12.41,13.2,[7.73,63.78,6.71,57.02,-3.67,58.59,-2.65,65.35]],[12.27,10.2,[8.85,71.18,7.74,63.82,-2.65,65.39,-1.53,72.75]],[12.15,10.2,[9.94,78.38,8.85,71.22,-1.53,72.79,-.45,79.95]],[12.05,19.2,[10.57,82.58,9.94,78.42,-.44,79.99,.19,84.15]],[11.98,10.2,[11.23,86.98,10.58,82.62,.19,84.19,.85,88.55]],[11.92,13.2,[11.9,91.38,11.24,87.02,.86,88.59,1.52,92.95]],[11.85,10.2,[12.5,95.38,11.9,91.42,1.52,92.99,2.12,96.95]],[11.76,13.2,[13.11,99.38,12.51,95.42,2.13,96.99,2.72,100.95]],[11.68,19.2,[13.8,103.98,13.11,99.42,-8.64,102.7,-7.95,107.26]],[11.62,4,[14.38,107.84,13.81,104.02,5.9,105.21,6.47,109.03]],[11.55,4.06,[14.97,111.7,14.39,107.88,6.48,109.07,7.06,112.89]],[11.49,4.12,[15.55,115.56,14.97,111.74,7.06,112.93,7.64,116.75]],[11.41,4,[16.13,119.42,15.56,115.6,7.65,116.79,8.22,120.61]],[11.34,4.06,[16.72,123.28,16.14,119.46,8.23,120.65,8.8,124.47]],[11.28,4.12,[17.3,127.14,16.72,123.32,8.81,124.51,9.39,128.33]],[11.21,4,[17.88,131,17.3,127.18,9.39,128.37,9.97,132.19]],[11.11,7.2,[20.45,147.98,19.3,140.42,8.92,141.99,10.06,149.55]],[11.15,13.2,[21.2,152.98,20.45,148.02,10.07,149.59,10.82,154.55]],[11.18,16.2,[21.73,156.48,21.21,153.02,10.82,154.59,11.35,158.05]],[11.19,7.2,[22.56,161.98,21.73,156.52,11.35,158.09,12.18,163.55]],[11.18,19.2,[23.47,167.98,22.56,162.02,12.18,163.59,13.08,169.55]],[11.16,3.9,[23.92,170.98,23.47,168.02,16.55,169.06,17,172.03]],[11.12,17,[26.03,184.98,23.92,171.02,12.06,172.81,14.17,186.77]],[15.35,3,[-10.82,-82.69,-10.52,-82.69,-10.52,-82.39,-10.82,-82.39]],[14.87,3,[-7.2,-58.69,-6.9,-58.69,-6.9,-58.39,-7.2,-58.39]],[14.6,3,[-3.42,-33.69,-3.12,-33.69,-3.12,-33.39,-3.42,-33.39]],[14.28,3,[.35,-8.69,.65,-8.69,.65,-8.39,.35,-8.39]],[14.02,3,[3.67,13.31,3.97,13.31,3.97,13.61,3.67,13.61]],[13.76,3,[7.15,36.31,7.45,36.31,7.45,36.61,7.15,36.61]],[13.41,3,[10.62,59.31,10.92,59.31,10.92,59.61,10.62,59.61]],[12.99,3,[14.24,83.31,14.54,83.31,14.54,83.61,14.24,83.61]],[12.62,3,[17.57,105.31,17.87,105.31,17.87,105.61,17.57,105.61]],[12.24,3,[20.89,127.31,21.19,127.31,21.19,127.61,20.89,127.61]],[12.15,3,[24.21,149.31,24.51,149.31,24.51,149.61,24.21,149.61]],[12.14,3,[27.83,173.31,28.13,173.31,28.13,173.61,27.83,173.61]]]},gone:{n1:[[-904.5,160.4,-895.3,167.8,-887.7,158.4,-896.9,151],[-952,209,-939.2,218.9,-933,211.1,-945.8,201.1],[-1016.6,209.3,-1021.6,216.9,-1015,221.2,-1014.1,219.8,-1008.4,223.5,-1004.3,217.3],[-990.7,179.2,-996.4,185,-986.5,194.6,-980.9,188.8],[-935.1,179.4,-942.2,188.7,-929.8,198.2,-922.7,188.9],[-911.9,173.1,-920.1,181.1,-911.3,190.1,-903.1,182.1],[-990.9,241.8,-995.4,251.8,-987.9,255.1,-983.5,245.1],[-987.7,237.7,-990.8,244.4,-984.2,247.4,-981.1,240.7],[-923.5,187.3,-930.9,195.3,-923.7,201.8,-916.4,193.7],[-944.6,190.2,-950.5,197.8,-932.8,211.2,-926.9,203.5],[-953.5,230.5,-965.2,224.3,-968.9,231.3,-957.7,237.2,-955.9,234.1,-954.9,233.1],[-977.8,167.9,-984.9,176.5,-977.3,182.8,-970.2,174.2],[-1010.7,159.3,-1009.3,163.7,-1009,163.6,-1008,166,-1008.4,166.2,-1008.2,166.8,-1001,164.4,-999.4,169,-988.5,165.5,-992.5,153.3],[-969.1,157.1,-974.9,165.2,-968.8,169.4,-963.1,161.4],[-978.5,144.1,-988.5,150.7,-983.9,157.6,-973.9,151],[-999.9,167.9,-1002.2,162.2,-1008.4,164.6,-1006.1,170.4],[-948.6,227.4,-943.7,221.1,-951.3,215.3,-956.2,221.6],[-997.8,131.7,-992.4,143.7,-983.2,139.7,-988.7,127.6],[-953,129.3,-958.4,135.5,-948.5,143.9,-943.2,137.7],[-950.9,125,-955.4,130.9,-944.2,139.3,-939.7,133.5],[-927.7,124.4,-932.7,130.7,-925.3,136.5,-920.3,130.3],[-981.5,194.9,-972.2,201.9,-960,185.8,-969.4,178.8],[-965,220.2,-955.2,225.3,-950.6,216.4,-960.3,211.3],[-929.8,217.2,-920.8,225.4,-915.7,219.8,-924.7,211.6],[-933.5,232.9,-931.9,230.6,-932.2,230.4,-929,225.9,-928.6,226.2,-927.8,225.1,-935.4,219.7,-941.1,227.4],[-987.8,249.6,-978.5,254.5,-975.5,248.7,-984.8,243.9],[-990.2,254.6,-980.4,259.6,-976.8,252.6,-986.6,247.6],[-985.3,246.7,-974.9,251.8,-971.8,245.4,-982.2,240.4],[-988.1,239.9,-982,242.6,-981.6,241.7,-978,243.3,-975.6,238,-985.3,233.7],[-985,199.1,-979.3,203.6,-974.5,197.6,-980.3,193.1],[-990.8,180.4,-985.7,185.2,-979.8,179,-984.9,174.2],[-978.9,169.6,-972.5,174.9,-967.6,168.9,-974,163.6],[-965.1,176.9,-958.6,181.6,-953.2,174.2,-959.7,169.6],[-1004.6,192.7,-1003.9,191.9,-997.4,196.9,-998.5,198.3,-998.2,198.6,-993.6,193.6,-1000.8,186.8,-1005.5,191.8],[-1000.2,188.3,-989.8,197.2,-985.1,191.8,-995.4,182.9],[-991.6,199.4,-997.4,195.4,-998.1,196.4,-997.4,196.9,-1000.1,200.5,-1000.6,200.1,-1000.9,200.4,-998.1,202.9,-998.8,203.7,-995.9,205.6],[-1017.2,224.1,-1012,227.6,-1007.9,221.7,-1013,218.1],[-1018.1,240.1,-1012.4,231.8,-1020.9,225.9,-1024.3,230.8,-1024,231,-1026.4,234.5],[-909.7,353.4,-909.6,353.2,-910.4,352.8,-906.4,346,-905.7,346.5,-904.8,345,-917.5,337.7,-922.4,346.1],[-930.1,373.6,-933.9,380,-916.8,390.1,-913,383.7],[-1021.6,322.8,-1026.5,333.2,-1017.3,337.4,-1012.4,327.1],[-1024.9,341.2,-1028.5,348.7,-1020.4,352.5,-1022.3,356.3,-1016.3,359.1,-1010.9,347.8],[-1012.1,312.6,-1015.9,319.5,-1007.4,324.1,-1003.6,317.2],[-944.2,341.7,-937.3,346,-929.9,334.2,-934.9,331.2,-935.4,332.2,-937.6,331.2],[-994.2,255.4,-998.6,264.5,-985.7,270.6,-981.4,261.5],[-1004.8,294.1,-1012.8,301.5,-1007.4,307.2,-999.4,299.8],[-994.9,365.9,-978.3,373.8,-973.6,363.9,-974,363.7,-974.1,364,-985.7,359,-985.4,358.4,-990.2,356.1],[-906.6,375.7,-892.5,382.8,-887.8,373.7,-902,366.6],[-906.5,373.5,-910.1,380.3,-895,388.2,-891.4,381.3],[-933.9,374,-919.6,382.3,-914.3,373.1,-928.6,364.9],[-1008.1,347.6,-1008.8,349.5,-997.6,354.3,-991.9,341.4,-1003.9,336.2,-1006.3,342.2,-1006.5,342.1,-1009,348],[-1010.6,358.2,-1002.2,362.4,-997.6,353,-1005.9,348.9],[-1003.9,361.5,-993.7,366.6,-989.6,358.6,-999.8,353.5],[-963.4,374.4,-955,378.6,-951.3,371.1,-959.7,367],[-964.7,371.3,-969.4,379.8,-960.3,384.8,-955.6,376.3],[-980.4,373.3,-968.3,379.5,-965.2,373.5,-977.3,367.2],[-994.9,285.4,-986.7,289.1,-983.4,281.8,-991.6,278.1],[-1007.1,282.1,-994.4,287.3,-990.7,278.3,-1003.4,273.1],[-1012,292.5,-995,299.7,-991,290.2,-1007.9,283.1],[-920.2,371.7,-917.7,367.2,-918.6,366.7,-916.7,363.4,-926,358.3,-930.4,366.2],[-923.9,356.6,-917.3,360.5,-912.3,352,-919,348.2],[-914.5,359.6,-914.2,359.1,-906.7,363.4,-907,363.9,-906.6,364.2,-902.8,357.6,-914.5,350.8,-918.4,357.4],[-914.7,337.8,-903.4,344.8,-899.3,338,-901.9,336.4,-900.9,334.8,-909.6,329.5],[-1028.8,362.5,-1018.2,366.4,-1014.7,357.1,-1019.3,355.4,-1017.9,351.4,-1023.9,349.2],[-1021.4,334,-1025.9,343.3,-1012.1,349.9,-1009.1,343.9,-1008,340.4],[-996.9,321.1,-986.6,326.5,-977.3,309.1,-987.6,303.7],[-982.2,256.9,-974.7,260.9,-971.9,255.6,-979.4,251.6],[-861.2,176.1,-873.7,191.8,-860.5,202.1,-848,186.4],[-784,121.7,-788.4,129.4,-775.1,136.8,-770.8,129.1],[-787.1,127.3,-795.3,140.3,-788,145,-779.7,131.9],[-775.2,156.5,-779.7,165.3,-770.8,169.9,-766.3,161.1],[-809.2,176.3,-803.7,180.3,-803.5,180,-797.5,183.6,-793.4,178.1,-804.6,170],[-813,175.3,-817,182.5,-810,186.3,-806,179.2],[-823.1,191.5,-807.7,200.9,-804.7,196,-807.1,194.5,-805.8,192.4,-806.4,192,-807.2,193.1,-810.8,190.7,-810.2,189.7,-818.8,184.5],[-827.5,201.1,-833.9,208.4,-822.8,218.3,-816.3,211],[-845.8,170.3,-852.7,178.2,-840.8,188.5,-833.9,180.5],[-860.3,160.7,-850.9,168.3,-847.3,163.9,-848.2,163.2,-845.1,159,-853.4,152.3],[-771.8,131.6,-780.3,142.4,-772.3,148.6,-763.8,137.8],[-800.5,162.4,-805.3,170.7,-794.5,176.9,-789.7,168.6],[-796.7,182.5,-795.4,183.2,-794.9,182.5,-790.8,185.3,-791.1,185.7,-785.8,188.6,-782,181.9,-785,180.2,-782.4,175.5,-790.3,171.1],[-821.9,194.3,-827.8,203.2,-814,212.3,-808,203.5],[-807.9,203,-812,208.9,-802.3,215.4,-798.3,209.6],[-797.7,242.4,-805.8,236.7,-813.2,247.2,-805.6,253.4],[-846.1,224.4,-852.5,233.2,-846.1,237.8,-839.7,229],[-850.5,198,-858.3,208.5,-852.5,212.7,-844.8,202.2],[-805.2,194.4,-809,201.8,-798.6,207.1,-794.8,199.7],[-798,144.6,-803.7,152.7,-785.9,164.9,-780.2,156.7],[-858.3,242.5,-863.1,249.1,-856.7,253.8,-851.9,247.2],[-872.7,201.2,-880.1,210.8,-863.7,223.2,-856.4,213.6],[-887.9,228,-884.7,230.3,-885.4,231.4,-875.8,237.3,-869.8,227.6,-878.9,222,-879.2,222.4,-882.3,220.5,-882.1,220.1,-882.8,219.7],[-881.6,216.7,-880.4,217.4,-880,216.8,-876.9,218.7,-879,222.1,-867.8,229.6,-862.7,222.1,-878.3,211.8],[-826.3,162.2,-830.3,169.1,-822.8,173.5,-818.8,166.5],[-883.1,137.1,-883.2,137.2,-882.7,137.6,-889.4,146.5,-890.1,146,-891.4,147.5,-882.8,154.2,-874.5,143.7],[-874.8,234.4,-880.9,244.3,-874.3,248.4,-868.2,238.5],[-848.5,189.2,-852.6,195.6,-843.1,201.6,-839,195.2],[-867.6,255,-859.2,260.9,-853.6,253.3,-862,247.3],[-847.6,247.4,-848.2,247,-843.8,240.9,-843.1,241.3,-842.4,240.3,-845.7,237.7,-845.3,237.3,-850.2,233.7,-857,242.9,-848.8,248.9],[-832.8,217.6,-824,224.1,-820.7,219.8,-822.3,218.6,-820.8,216.5,-827.9,211.2],[-835.3,220.1,-826.7,227.4,-822.6,222.6,-831.2,215.3],[-841.7,215,-834,221.6,-829.5,216.4,-837.2,209.8],[-844.5,219.9,-838.4,225.3,-833.3,219.7,-839.4,214.3],[-839.7,224,-829.7,231.4,-824.9,225,-834.9,217.5],[-821.4,228.5,-820,226.5,-817.2,228.5,-816.1,227,-817.2,226.3,-814.7,222.5,-813.5,223.3,-813,222.6,-820.9,217.1,-826.5,225],[-819.9,186.9,-811.5,192.2,-807.9,186.5,-816.4,181.2],[-812.8,174.1,-807,178.1,-802.3,171.4,-808.2,167.4],[-784.6,187.1,-791.4,183.4,-792,184.5,-790.8,185.3,-792.5,187.8,-793.5,187.2,-794.8,189.5,-792.1,191,-791.7,190.3,-788.4,192.3,-788.7,192.8,-788,193.2],[-792.4,193.4,-793.3,192.8,-791.7,190.3,-790.8,190.9,-790.1,189.7,-797.3,185.3,-799.1,188.2,-799.5,188,-801.2,190.8,-793.6,195.4],[-780.7,176.1,-785.1,183.8,-780.8,186.2,-776.1,178.6],[-791.4,173.2,-783.7,177.7,-779.9,171.4,-777,173.1,-773.3,166.8,-783.9,160.6],[-784.3,162.6,-777.8,166.2,-772.7,157,-779.2,153.4],[-776.5,152.1,-769.4,156.7,-763.5,147.8,-770.6,143.1],[-790.2,144.2,-782.1,149.2,-773.8,135.9,-781.8,130.9],[-862.4,131.9,-862.7,132.4,-862.1,132.9,-866,137.8,-866.3,137.7,-865.3,138.4,-868.6,142.9,-859.7,148.9,-859.1,148,-857.9,148.7,-851.5,139.2],[-860.7,132.2,-855.3,136.5,-849.6,129.6,-854.9,125.2],[-870.7,153.8,-874.8,159.8,-868.9,164.6,-864.5,158.1],[-872.5,148.4,-878.9,156.3,-873.5,160.9,-867,152.9],[-861.8,161.4,-857.4,154.5,-858.5,153.8,-859.1,154.8,-862.2,152.9,-861.5,151.9,-862.7,151.1,-867.1,158.1],[-863.2,168.2,-856.5,172.9,-851.1,165.4,-857.8,160.7],[-859,172.8,-853.1,177.1,-849.3,171.9,-855.3,167.6],[-842.5,167,-843.5,166.3,-843,165.7,-843.2,165.6,-843.8,166.4,-848.2,163.2,-847.6,162.4,-848.6,161.7,-855.2,170.7,-848.7,175.5],[-835.2,182.5,-829.7,175.8,-835,171.4,-835.5,172.1,-842.8,166.8,-847.5,172.5],[-834.3,184.1,-829.1,187.4,-825.5,180.6,-827.8,179.2,-829.2,179.1,-829.2,178.3,-830.1,177.7],[-828.8,172.6,-827,172.7,-824.8,169.7,-830.2,165.7,-830.4,165.9,-831.7,165,-832,165.5,-831.1,166.1,-835.5,172.1,-836.4,171.4,-837.5,172.8,-830.8,177.8,-829,175.3],[-827.2,161.2,-827.8,162.1,-826.3,163.1,-823,157.9,-824.1,157.3,-823.6,156.3,-826.2,154.7,-826.4,155.1,-833.7,151,-833.2,150.1,-833.5,149.9,-837.4,155.9,-836.9,156.3,-836.2,155.2],[-819.5,166.6,-816.1,160.7,-817.6,159.8,-818.2,160.7,-824.1,157.3,-823.6,156.4,-824.3,156,-827.7,161.9],[-810,149.4,-819.4,143.7,-821.8,147.3,-822.6,146.8,-823.1,147.5,-822.3,148,-824.8,152.2,-815.2,158],[-844.6,143.2,-843.9,142,-836.8,146,-837.5,147.2,-836.5,147.7,-832.1,140.1,-841.2,135,-845.6,142.6],[-809.1,133.9,-803.1,137.4,-798.7,129.9,-804.7,126.4],[-812.1,139.2,-805.4,143,-801.3,136,-808.1,132.2],[-811.4,130.2,-812,131.1,-815.3,129.2,-815.4,129.3,-814.6,129.9,-817.6,134.8,-818.4,134.3,-818.7,134.9,-815.2,137.1,-815.4,137.4,-809.9,140.6,-805.8,133.4],[-807.1,135.2,-803,128.9,-808.5,125.4,-812,131.1,-813.2,130.4,-813.6,131],[-884,252.2,-876.4,240.8,-887.1,233.8,-890.6,238.5,-885,242.2,-889,248.3,-890.3,247.5,-890.6,247.9],[-884,238,-877.2,241.9,-873.7,235.7,-880.4,231.9],[-862,206,-856.4,210.1,-850.7,202.4,-856.3,198.3],[-808,238.2,-800.4,243.5,-796.2,237.7,-803.8,232.3],[-850.9,270.3,-861.5,283.2,-849.2,293.3,-838.6,280.4],[-843.7,254.7,-842.6,255.5,-846,260.6,-847.4,259.7,-848.9,261.8,-840.2,268.1,-834.4,260.1,-843.1,253.9],[-815.4,249.9,-821.2,258.1,-810.5,265.4,-804.8,257.1],[-841.2,320.6,-850.5,312.8,-856.4,319.8,-844.5,329.7,-841,325.4,-843.5,323.3],[-824.4,339,-820.7,331.3,-834.9,321.2,-841.5,330.3,-826.1,341.4],[-880.7,277.6,-887.6,288.2,-872.6,297.9,-865.7,287.3],[-871.6,291.9,-875.6,298.5,-867.9,303.1,-864,296.5],[-860,292.3,-864.2,298.7,-854.1,305.2,-849.9,298.8],[-885.9,370.9,-882.8,365,-890.3,360.6,-893.7,366.3],[-901.5,360.2,-904.4,366.6,-888.2,374,-885.2,367.6],[-872.8,260.4,-862.2,268.5,-856.5,261.1,-867.1,252.9],[-879.6,349.5,-875.9,342.2,-883.6,338.4,-884,339.1,-883.2,339.5,-885.7,344,-886.2,343.7,-887.3,345.7],[-874.4,365.1,-866.6,369.3,-863.1,362.9,-870.9,358.7],[-875.7,319.1,-864.6,326.7,-860.5,320.8,-871.6,313.1],[-883.3,317.9,-877.1,323,-870.1,314.7,-876.3,309.6],[-880.8,304.4,-873.7,309.1,-868.4,301.1,-875.5,296.4],[-884.9,300.3,-878.8,304.5,-874.1,297.7,-880.2,293.5],[-891.2,296,-884,301.8,-878,294.4,-885.2,288.6],[-850.8,315.4,-842.5,321.2,-840.1,317.9,-835.8,320.9,-830.9,314,-843.6,305.1],[-844.2,322.8,-837.9,327.6,-832.8,321,-839.1,316.1],[-897.1,306.5,-901.7,315.8,-887.8,322.6,-883.3,313.2],[-1019.3,116.9,-1017.6,130.9,-1008.3,129.8,-1008.7,126.5,-1004.7,126,-1006,115.3],[-1020.1,119.9,-1030.3,123.3,-1027.4,132.2,-1017.1,128.8],[-1003.3,134.6,-992.1,131,-995,122.2,-996.6,122.6,-998.8,113.3,-1009.1,116.6],[-993.4,93.3,-992.1,92.8,-991.4,94.4,-980.8,90.9,-983.6,82.7,-995.1,86.5,-993.8,89.4,-994.6,89.7],[-955.1,78.1,-970.8,78.6,-970.4,90.4,-954.8,90],[-965.4,66.2,-978.9,66.7,-978.6,74,-965.2,73.5],[-974.5,59.4,-974.4,67,-955.6,66.6,-955.8,58.9],[-969.9,73.1,-969.8,80.9,-953.9,80.6,-954,72.8],[-955.8,92.2,-968.8,93.5,-967.7,104.7,-954.7,103.5],[-966.8,102.5,-967,111.4,-955.7,111.7,-955.5,102.7],[-960.6,127.4,-958.1,125.6,-957.2,124.6,-956.2,116.1,-968.2,114.6,-969.7,126.3],[-948.5,89.5,-948.3,98.2,-936,97.9,-936.2,89.3],[-948.7,109,-948.7,116.9,-936.8,117,-936.7,109.1],[-934.4,82.4,-922.1,83.3,-921.4,74,-932.4,73.7,-932.3,72.8,-933.7,72.7],[-902.8,66.7,-909.7,77.8,-899.7,83.9,-892.8,72.8],[-918,100.9,-920.8,108,-910.2,112.2,-907.3,105.2],[-947.5,101.6,-947.4,110.9,-935.8,110.8,-935.9,101.5],[-934.7,87.1,-935.8,97.1,-926.1,98.2,-925,88.2],[-949.9,96.9,-949.6,104,-935.5,103.5,-935.7,96.3],[-944.2,117.1,-951.1,127.2,-941.9,133.4,-935,123.3],[-912.5,117.1,-909.6,110.7,-919.2,106.2,-922.2,112.4],[-915.9,71.2,-922.7,82.1,-912.4,88.3,-905.7,77.4],[-951,63.3,-951.2,85.1,-938.8,85.2,-938.7,63.4],[-899.1,54.5,-904,63.3,-897.7,66.7,-892.9,58],[-907.9,77.8,-913.6,88.6,-904.4,93.4,-898.7,82.6],[-997.7,82.2,-997.1,81.9,-994.3,88.2,-984.6,84.2,-988,76.1,-998.5,80.4],[-909,117.9,-901.5,123,-897.1,116.7,-904.6,111.5],[-948.1,425.6,-961.6,416.3,-968.3,428.9,-956.2,437.2],[-923.7,440.4,-919.3,433,-929,427.2,-933.5,434.5],[-934.5,423.2,-947.3,414.9,-949.2,417.8,-952.3,415.8,-955.7,421,-939.9,431.3],[-903,452.1,-902.1,450.6,-898.5,441.9,-913.4,433.8,-917.2,440.8,-910.5,444.5,-912,447.2],[-905.3,382.9,-909.1,388.7,-899.2,395.1,-895.4,389.3],[-961.6,416.2,-954.2,421.2,-952.5,418.7,-948.8,421.2,-944.7,415.2,-955.9,407.8],[-951.4,425.3,-957.2,434.1,-930.4,451.7,-925,442.6],[-946.9,400.1,-939.4,404.8,-934.8,397.6,-942.4,392.9],[-982.1,403.7,-975.2,407.1,-971.8,400.3,-978.7,396.9],[-980.4,391.9,-971.3,395.7,-968,387.8,-977.1,384],[-1013.9,420.2,-1014.7,419.8,-1013.2,416.5,-1012.2,416.9,-1016.9,414.8,-1016.3,413.4,-1031,406.3,-1034.1,412.6,-1014.7,422],[-1016,415.3,-1016.9,414.8,-1014.8,410,-1013.8,410.4,-1013,408.7,-1014.2,408.2,-1014.7,409.4,-1019.2,407.5,-1017.9,404.4,-1016.6,405,-1016,403.6,-1022.8,400.5,-1027.5,410.9,-1016.2,415.9],[-773.4,89.2,-776.6,98.5,-768.4,101.4,-767.3,98.3,-768.2,97.8,-766.1,93.5,-765.7,93.7,-765.2,92.1],[-812.1,79.7,-815.9,89.2,-803.7,94,-802.3,90.5,-798.6,91.9,-796.3,86],[-786.7,98.9,-800.6,93,-804.7,102.6,-790.7,108.4],[-783.5,115.8,-779.1,118,-764.6,123.9,-765.3,123.5,-761.4,115.5,-761.2,115.6,-759.5,111.5,-761.3,110.8,-761.5,111.2,-765,109.7,-762.9,104.6,-776.6,99],[-819.9,59.6,-820.3,60.2,-825.4,57.1,-824.8,56.2,-826.6,54.9,-834.9,66.6,-825.6,73.2,-817.2,61.5],[-810.3,64.3,-819.9,59.9,-825.9,73.1,-816.6,77.3,-813.8,72],[-791.4,70.6,-795,79.8,-785.1,83.6,-781.5,74.4],[-787.6,65.5,-774.7,69.5,-771.9,60.5,-783.6,56.9,-787,64.8,-787.3,64.7],[-818,84,-822.2,90.9,-808.7,99,-804.5,92.2],[-863.3,106.1,-849.6,116,-844.2,108.5,-847.8,105.9,-848.6,106.9,-858.7,99.8],[-861.9,103.8,-868,111.8,-858,119.7,-858.1,119.9,-847.6,127.8,-843.6,121.5,-849.6,116.9,-847.8,114.5],[-842,97.4,-845.9,103.2,-836.3,109.5,-832.5,103.7],[-865.5,128.1,-858,133.7,-852.8,126.9,-859.6,121.8,-864,127.3,-864.6,126.9],[-856.3,127.2,-850.7,131.5,-846.8,126.4,-852.3,122.1],[-854.5,128.9,-850.5,123.7,-857.4,118.3,-858.3,119.4,-858,119.7,-861.2,123.7],[-824.9,130.3,-825.8,129.7,-822.7,124.8,-822.1,125.2,-830.5,120.2,-830.2,119.6,-831.9,118.6,-835.7,125.4,-825.4,131.1],[-804.2,130.4,-801,124.7,-806.3,121.6,-809.7,127.4],[-805.8,122.7,-800.3,113.5,-811,107.2,-815.9,115.3,-806,121.1,-806.7,122.2],[-836.1,93.9,-829.8,86.1,-837,80.3,-837.8,81.4,-837.2,81.8,-842.6,88.7],[-836.5,91.3,-828.7,96.3,-824.5,89.7,-832.2,84.8],[-838.9,97,-831.7,101.6,-827.6,95.1,-834.9,90.6],[-826.6,78.9,-822.6,72.7,-831.2,67.3,-834,71.7,-832.6,72.7,-833.8,74.4],[-824.5,71.3,-828.8,78.6,-820,83.6,-816,76.2],[-817.6,54.3,-816.9,54.7,-820.3,60.2,-821,59.8,-821.5,60.6,-811.3,66.9,-806.7,58.9,-816.6,52.8],[-793,95.7,-785.9,97.7,-783.9,90.7,-791,88.7],[-800,94.1,-792.4,97,-789.4,89.1,-797,86.2],[-812.3,74.6,-801.9,80.2,-795.8,69,-806.1,63.4],[-786,80.8,-779.2,82.4,-777.4,74.6,-784.1,73.1],[-786,88.2,-783.6,81.7,-794.3,77.9,-795,79.4,-795.2,79.3,-797,84.2],[-782.8,75.2,-779.8,66,-786.6,63.8,-787,64.8,-788.3,64.3,-790.9,72.6],[-790.6,62.1,-798.8,57.9,-799,58.3,-798.2,58.7,-800.1,62,-801,61.5,-801.7,62.7,-800,63.7,-799.3,62.7,-792.1,67.3,-789.8,63.6,-791,63.1],[-888.9,75.2,-877.2,80.8,-873.3,72.8,-885,67.1],[-899.7,97.6,-889.2,102.8,-880.4,84.8,-890.9,79.6],[-869.5,399.4,-878,395.7,-892.3,428,-883.7,431.7],[-849.2,394.5,-861.2,388.9,-864.5,395.8,-861.7,397,-862.2,398.2,-852.9,402.6],[-850.1,396.4,-846.1,387.5,-858.7,382.2,-862.5,391.2],[-893.1,439.2,-886.8,442,-883.5,434.9,-889.7,432],[-898,440.8,-897.7,440.2,-892.1,442.6,-888.5,433,-895.9,430.3,-899.6,440.3],[-891.2,398.9,-880.4,404.6,-875.6,395.4,-886.3,389.7],[-765.2,146,-770.6,154.9,-763.9,159,-757.2,150.9],[-761.5,149.3,-756.2,141.6,-757.3,140.9,-757.6,141.2,-765,135.6,-770.3,143.2],[-1037,372.2,-1040.8,380.6,-1031.5,384.7,-1027.7,376.3],[-1048.4,291.6,-1053.8,301.8,-1045.7,306,-1040.3,295.9],[-1050.3,278.9,-1053.3,288.4,-1042.7,291.6,-1039.8,282.2],[-1041.7,311.6,-1051.2,306.1,-1055.4,313.2,-1045.7,318.8],[-1039.8,252.4,-1045.6,263.7,-1043.4,265.5,-1036.8,268.8,-1030.8,257],[-1033.3,294.5,-1033.2,294.3,-1028.1,295.4,-1028.2,295.8,-1027.5,295.9,-1025.4,287.4,-1032.2,285.7,-1034.3,294.3],[-1032.8,376.3,-1029.8,369.1,-1031.8,368.3,-1032.4,369.5,-1038.8,366.4,-1038.4,365.6,-1040.7,364.7,-1043.7,371.9],[-1035.3,375.6,-1025.4,379.9,-1021.5,372.8,-1031.8,368.5,-1032.4,369.5,-1032.7,369.4],[-1047.8,281.4,-1038.6,285.7,-1033.2,274.1,-1042.4,269.9],[-1125.1,258.6,-1129.3,266.3,-1121.1,270.7,-1116.9,263.1],[-1132.9,278.1,-1135.2,284.4,-1130.3,286.2,-1131.5,289.3,-1122.4,292.7,-1118.9,283.4],[-1102.3,305.3,-1101.9,304.2,-1102.2,304.2,-1101.3,301.5,-1100.8,301.6,-1099.1,297.3,-1107.4,292.8,-1113.8,290.3,-1117.4,299.4],[-1126,310,-1129.7,318.1,-1120,322.5,-1116.3,314.4],[-1081.4,255.7,-1085.2,263.5,-1068.2,271.6,-1064.4,263.7],[-1131.8,373.1,-1131.1,369.4,-1139.8,366.9,-1145.1,384.8,-1136.1,387.5],[-1125.2,380.9,-1113.1,386.6,-1109.8,379.8,-1122,374.1],[-1115.9,367.7,-1119.3,379.1,-1107.3,382.5,-1105.8,377.3,-1110.5,375.9,-1108.8,369.8],[-1094.8,370,-1100.5,379.5,-1092.7,384.1,-1087,374.6],[-1101.1,357.3,-1091.1,361.2,-1088.1,353.5,-1091.2,352.1,-1090.9,351.5,-1097.8,348.9],[-1097.1,342.9,-1077.5,350.8,-1074,342.4,-1074.5,342.2,-1073.8,340.4,-1092.9,332.6],[-1118.3,347.3,-1119.8,356.9,-1104.7,359.3,-1103.2,349.6],[-1116,298.4,-1119.4,305.6,-1104.9,312.3,-1101.5,305.1],[-1093.3,320.9,-1101.2,317.5,-1104.7,325.4,-1096.5,329],[-1108.5,311.7,-1112.6,321.6,-1103.7,325.3,-1099.5,315.3],[-1102.4,257.9,-1106.1,265.3,-1093.2,271.6,-1089.5,264.2],[-1092.4,284.5,-1096.1,290.6,-1094.4,291.5,-1094.8,292.2,-1083.8,298.8,-1079.8,292.1],[-1084.9,267.8,-1085.7,269.5,-1084.5,270.1,-1087.2,275.3,-1077.5,279.9,-1074.2,273],[-1047.8,269.1,-1058.8,264,-1063,272.8,-1052,277.9],[-1067.3,284.2,-1071.5,293.2,-1057.1,299.9,-1052.8,290.9],[-1076.7,301.2,-1064,307.9,-1063.4,306.8,-1063.9,306.5,-1061.5,302,-1061,302.2,-1060,300.4,-1072.7,293.7],[-1125.1,270.1,-1128.7,278.8,-1118.3,283,-1114.8,274.2],[-1079.8,276.2,-1081.6,279.9,-1084.7,278.4,-1088.2,285.4,-1078.1,290.5,-1072.6,279.8],[-1061.4,271.5,-1065.3,278.4,-1054.6,284.2,-1050.8,277.3],[-1133.1,330.4,-1120,336.7,-1116.3,329.2,-1129.4,322.9],[-1091,354.3,-1090.2,352.6,-1091.2,352.1,-1090,349.5,-1089,350,-1088.2,348.2,-1096.3,344.6,-1099.1,350.7],[-1090.5,350.4,-1090,349.5,-1086.4,351.2,-1086.7,351.9,-1084.5,352.7,-1082.1,346.5,-1091.1,343.1,-1093.5,349.3],[-1090.8,335.8,-1080.2,340.7,-1075.6,330.8,-1086.1,325.9],[-1085.3,324.1,-1078.4,327.3,-1074.4,318.6,-1081.3,315.5],[-1090.5,325.4,-1084.5,328.2,-1079.3,317.1,-1085.4,314.3],[-1051.9,329.9,-1048.7,321.4,-1064.7,315.3,-1065.3,317,-1064.3,317.3,-1066.4,322.8,-1067.4,322.4,-1067.9,323.8],[-1119.5,356.6,-1121.6,366.4,-1105.7,369.9,-1103.6,360],[-1149.9,319.4,-1134.3,324.6,-1130.6,313.8,-1146.2,308.6],[-1131.4,325,-1119.3,329.6,-1116.3,321.8,-1128.5,317.2],[-1123.4,269.8,-1115.4,274,-1110.9,265.5,-1118.9,261.3],[-1107.5,269.6,-1098.7,273.9,-1095.6,267.5,-1104.4,263.2],[-1028.1,374.5,-1025.2,376.3,-1021.8,370,-1024.8,368.5],[-1031.4,384.9,-1025.2,373.7,-1035.9,367.8,-1042,379],[-1038.9,252.2,-1050,246.2,-1055.4,256.1,-1049.7,260.5,-1044.9,263.1],[-1031,240.8,-1034.5,248.1,-1031.9,249.4,-1032.7,251.1,-1026.3,254.1,-1021.9,245.1],[-1047.3,216.7,-1046.3,209.4,-1055,208.2,-1055.1,208.6,-1055.5,208.5,-1056,212.7,-1056.5,212.6,-1056.9,215.3],[-1045.4,245,-1035.2,250.1,-1031.1,242.1,-1034.2,240.5,-1034.7,241.4,-1039.9,238.7,-1039.5,237.9,-1041.4,237],[-1041.2,188.6,-1054.1,180.7,-1059,188.7,-1046,196.7],[-1036.5,197.5,-1040.3,204.7,-1031.9,209,-1028.1,201.9],[-1056.5,147.7,-1048.1,154.4,-1044.6,156.4,-1035.6,145.1,-1047.1,136],[-1047.3,250.8,-1037.6,254.7,-1034.7,247.6,-1044.4,243.6],[-1046.9,203.7,-1054.9,202.1,-1055.2,203.1,-1053.9,203.4,-1055.1,208.6,-1055.5,208.5,-1055.6,209.9,-1048.5,211.3],[-1075.5,213.8,-1074.2,210.2,-1073.8,210.4,-1072,206.9,-1080.9,202.5,-1081.5,203.7,-1080.3,204.3,-1082.3,207.8,-1083.3,207.2,-1084.4,209.4],[-1070.4,232,-1075.3,239.7,-1068.1,244.3,-1063.2,236.7],[-1111.6,202.7,-1099,208.2,-1094.4,197.7,-1104.1,193.5,-1104.9,194.8,-1107.4,193.3],[-1095.5,241.6,-1099.1,248.6,-1088.2,254.1,-1084.6,247],[-1113.4,236.5,-1116.5,245.9,-1106.3,249.1,-1103.3,239.7],[-1116.4,232.1,-1108.5,235.8,-1107.4,233.4,-1108.2,232.7,-1105.8,229.6,-1113.6,226.1],[-1059.9,253.4,-1063.5,250.9,-1069.5,248.6,-1074.2,260.9,-1064.3,264.6],[-1081.4,203.7,-1080.3,204.3,-1080.8,205.2,-1072.9,209.5,-1069.3,202.9,-1078.3,198],[-1085.5,168.2,-1089.9,178.1,-1083,181.2,-1078.5,171.3],[-1070.7,194.5,-1068.1,191.3,-1067.1,192.1,-1064.6,189,-1066,188,-1067.5,187.2,-1067.4,186.9,-1070.4,184.6,-1075.3,190.9],[-1060.6,192.3,-1062,195,-1061.2,195.5,-1063.5,199,-1055.7,203,-1053.9,203.4,-1054,203.9,-1052.3,204.8,-1047.7,196.1,-1057.5,191,-1058.7,193.3],[-1083.7,211.1,-1087.8,217.7,-1081.6,221.4,-1077.6,214.7],[-1061.4,155.9,-1068.6,168.9,-1058.9,174.2,-1051.7,161.2],[-1064.6,228.2,-1067.2,234.4,-1058.7,238,-1056.1,231.8],[-1091.7,219.9,-1095.5,226.7,-1085.2,232.4,-1081.4,225.5],[-1062.4,216.6,-1064.5,225,-1054.5,227.5,-1052.3,219.1],[-1083.1,150.2,-1075.7,155.3,-1069.9,147,-1076.4,142.5,-1078.6,145.7,-1079.5,145.1],[-1070.3,136.6,-1072.3,139.7,-1073.2,139.1,-1076,144.5,-1065.4,149.9,-1060.9,141.4],[-1064.8,246.3,-1060,250.3,-1054.7,244,-1059.5,240],[-1076.7,181.5,-1067.6,186.6,-1062.2,177.2,-1071.4,172.1],[-1092.1,215.8,-1085.4,219.4,-1081.5,212.2,-1088.2,208.6],[-1083.8,203.3,-1083.5,202.6,-1080.3,204.3,-1080.7,205,-1079.5,205.6,-1075.9,199.1,-1082.6,195.4,-1086.2,201.9],[-1093.6,221.8,-1086.1,226.1,-1082.2,219.4,-1089.6,215.1],[-1088.3,224.9,-1081.8,228.1,-1078.2,220.8,-1084.7,217.6],[-1077.6,229.5,-1075.4,224.8,-1076.6,224.3,-1075.9,222.4,-1080.7,220.1,-1083.8,226.5],[-1073.1,230.2,-1073.9,229.8,-1072.2,226,-1076.6,224.3,-1076.2,223.3,-1077.2,222.7,-1080.2,228.5,-1073.9,231.8],[-1072.6,238.8,-1068.7,232.1,-1073.9,229.8,-1073.3,228.6,-1074.4,228,-1078.7,235.3],[-1083.2,232.6,-1076.4,236.7,-1072.7,230.6,-1079.4,226.5],[-1069.5,242.8,-1063.3,248.4,-1057.1,241.7,-1063.3,236],[-1087.3,246.7,-1078.1,251.5,-1076.3,248,-1077.1,247.5,-1075.2,244.2,-1074.5,244.7,-1073.9,243.5,-1079,239.8,-1082.6,237.9],[-1118.6,257.7,-1108.2,259.9,-1106.5,251.6,-1116.8,249.4],[-1116.3,251.7,-1107,254.3,-1105,247.3,-1114.4,244.7],[-1101.4,253.2,-1095.5,256.3,-1094.7,254.6,-1089.9,257.1,-1087.3,252.2,-1097.9,246.6],[-1092.2,257.3,-1084.3,261.3,-1078.7,250.5,-1086.7,246.5],[-1086.9,176.5,-1090.8,174.5,-1091.5,175.6,-1095.5,173.2,-1095,172.4,-1096.9,171.5,-1099.3,176.3,-1097.3,177.4,-1099,180.7,-1091.1,184.7],[-1098.3,198.7,-1093.8,190.7,-1101.2,186.6,-1101.5,187.3,-1100.7,187.8,-1104.9,194.8,-1105.5,194.4,-1105.6,194.7],[-1100,196.8,-1091.2,200.8,-1087.1,192,-1095.9,188],[-1040.9,125.7,-1036.6,133.6,-1028.4,129.2,-1032.7,121.3],[-1041.2,414.4,-1044.8,421.8,-1035.7,426.2,-1032.1,418.8],[-1045.9,376.8,-1049.6,384.8,-1045.8,386.5,-1047.3,389.8,-1039,393.6,-1033.8,382.3],[-1048.2,393.6,-1051.6,400.1,-1039.9,406.2,-1036.5,399.8],[-1044.5,388.7,-1048.1,396.3,-1040.8,399.6,-1037.2,392.1],[-1044.4,430.3,-1035.6,434.9,-1032.1,428.4,-1040.9,423.7],[-1051.6,433.5,-1035.9,442.2,-1031.6,434.5,-1047.3,425.8],[-1037.7,410.5,-1031.5,413.2,-1029,407.7,-1035.2,404.9],[-1040.8,415.9,-1034,419.1,-1030.4,411.4,-1037.1,408.2],[-1033.2,427.6,-1027.1,430.9,-1023.4,424.2,-1029.4,420.9],[-1036.4,406.6,-1029.8,409.6,-1024.6,398.3,-1031.2,395.3],[-1065.9,401.6,-1068.2,410.3,-1049,416.9,-1047.9,409.7],[-1073.4,415.7,-1075,425.9,-1054.8,429,-1053.2,418.8],[-1118.8,399.7,-1121.3,406.1,-1112.6,409.3,-1110.2,402.9],[-1117.3,388.7,-1119.7,395.9,-1110,399.1,-1107.6,391.9],[-1115.6,382.8,-1118.6,389.1,-1108.4,393.9,-1105.4,387.6],[-1127.7,397.8,-1130.3,405.1,-1120.4,408.6,-1117.9,401.3],[-1073.1,425.7,-1076.7,432.6,-1061.6,440.5,-1056.1,430.3,-1068.4,423.8,-1070.2,427.2],[-1104,402.6,-1106.1,410.5,-1090.4,414.7,-1088.3,406.7],[-1110.9,421.6,-1112.7,428,-1100.8,431.4,-1098.9,425],[-1096.4,378.8,-1101.3,387.4,-1090.5,393.6,-1085.5,385.1],[-1119.3,412.5,-1122.7,419.1,-1116.6,422.2,-1113.2,415.6],[-1103.6,411.7,-1104.8,419,-1090.9,421.2,-1089.7,414],[-1098.9,395.8,-1097.8,402.7,-1091.1,401.6,-1092.2,394.7],[-1123.5,415.6,-1132,413.8,-1133,418.6,-1132.8,423.9,-1125.5,425.4],[-1084.4,443.4,-1068.3,449.7,-1063.6,437.8,-1079.7,431.5],[-765.7,65.9,-754.2,70.8,-753.4,69,-749,70.8,-743.6,58.3,-759.5,51.5],[-726.3,84.1,-724.1,78.1,-732.6,75.1,-734.3,79.9,-728.4,82.9,-728.6,83.2],[-764.5,94.2,-764.4,93.6,-765.5,93.2,-762,84,-761.5,84.2,-760.9,82.1,-771,79.1,-774.7,91.1],[-1142.2,334.7,-1142.8,345.4,-1135.6,345.8,-1135,335.1],[-1149.9,329.2,-1140.8,331.7,-1138,321.4,-1147,318.9],[-971.7,489.9,-957.7,498.8,-952.7,490.9,-947,481,-960.4,472.4],[-987,475.8,-992,472.3,-994.9,477.5,-997.7,483.5,-990.5,485],[-969.9,496.4,-976.1,505.8,-967.3,511.5,-961.1,502.2],[-1021.2,459.6,-1006.7,465.2,-1002.8,455.3,-1017.4,449.7],[-982.5,455,-987.2,463.6,-975.3,469.6,-970.9,460.9],[-923.1,455.6,-913,461.3,-905.7,448.6,-915.8,442.9],[-935.5,481.7,-927.5,485.3,-921.4,472.2,-929.4,468.5],[-874.2,441.7,-881.8,439,-884.1,445.7,-876.5,448.3],[-870.9,454,-870.6,453.3,-861.9,457.1,-858.4,447.4,-864.3,445.3,-865.3,448.3,-868.9,447.1,-871.2,453.8],[-875.4,453.2,-872.7,454.5,-873.1,455.5,-871.8,456,-870.6,453.3,-869.2,453.9,-865.8,446.5,-872.1,443.6,-876.7,453.8,-875.9,454.2],[-855.2,461.8,-852.2,463.1,-851.8,462.2,-852.7,461.8,-848.7,453.4,-848,453.7,-847.8,453.3,-860.1,447.9,-863.9,456.4,-863.1,456.7,-868.2,467.6,-868.7,467.3,-869.5,469.2,-860.3,473.3],[-1050,444.1,-1055,452.7,-1043.7,459.2,-1039.2,450.4],[-1058.2,448.2,-1052.4,450.9,-1048.9,443.4,-1054.7,440.7],[-1033.2,488.7,-1032.5,488.9,-1034.1,493.1,-1021.2,497.9,-1021.5,498.6,-1018.7,499.7,-1015.6,491.7,-1031.9,485.4],[-1041.1,493.2,-1051.6,489.9,-1053.2,492.2,-1055.4,498.9,-1044.1,502.5],[-1142.2,474.6,-1146,481.7,-1125.1,492.5,-1121.4,485.4],[-1065.9,485.1,-1066,485.4,-1068.9,484.6,-1072,492.7,-1059.6,497.3,-1056.4,493,-1055,489.2],[-1085.4,451,-1088.5,459.9,-1076.1,464.2,-1073,455.3],[-1128.5,441.5,-1133.3,452.7,-1126.7,455.6,-1125.1,452,-1119.9,454.3,-1116.6,446.7],[-1147.1,433.9,-1149.1,442.6,-1141,444.3,-1139.1,435.6],[-1141.5,406,-1149.8,403.7,-1150.9,408.1,-1151.9,407.8,-1153.9,414.9,-1151.8,416.1,-1152.2,416.7,-1145,418.7],[-1154.4,455.2,-1154.2,454.7,-1144.4,459.3,-1144.7,460,-1143.7,460.6,-1139.4,453.8,-1136,447.2,-1147.6,441.4,-1148.8,443.7,-1148.1,444.1,-1152.2,450.3,-1154.6,455.1],[-1129.3,472.9,-1127.1,468,-1128.1,467.5,-1126.8,465.1,-1136.1,461.1,-1139.4,468.5],[-1142.3,472.4,-1132.6,476.4,-1129.9,470,-1139.6,466],[-1144.6,477,-1124.5,485.7,-1121.5,478.9,-1141.7,470.1],[-1072.1,474.8,-1063.8,478.2,-1060.4,470.1,-1068.7,466.7],[-1064.8,465,-1050.2,470.6,-1046.5,461.2,-1061.1,455.6],[-1138,461.9,-1128.7,466.5,-1125.7,460.6,-1135,456],[-1120.9,464.3,-1120.3,463,-1121.1,462.6,-1119.1,458.7,-1118.5,459,-1118.1,457.9,-1130.6,452.5,-1133.4,458.9],[-1136.1,394.1,-1134.4,385.9,-1143.8,385.1,-1144.4,393.4],[-1081.9,489,-1085.2,500.5,-1067.3,505.5,-1064,494],[-1059.9,469.4,-1063,477.5,-1054.8,480.6,-1051.7,472.5],[-1079.8,453,-1070.3,456.9,-1066.6,447.8,-1076.1,444],[-896,49.8,-899.6,57,-889.6,62,-886,54.7],[-972,52.6,-981.8,55.6,-979,64.7,-972.5,62.5,-969.1,61.9],[-736.7,159.1,-736.1,159.5,-739.2,164.3,-742.5,171.4,-734.9,175,-726.7,157.7,-734.3,154.1],[-747.7,152.6,-741.2,156.9,-740.9,156.4,-740.4,156.8,-735.8,150.1,-742.8,145.4],[-736.5,173.9,-728.1,177.7,-719.9,160.1,-728.3,156.2],[-746.6,166,-746,165.1,-746.3,164.9,-739.9,155,-746.8,150.9,-753.5,161.8],[-727.6,-54.8,-729.1,-47.3,-718.4,-45.2,-716.9,-52.7],[-761.2,-40.7,-745,-34.1,-740.7,-44.4,-742.4,-45.1,-743.1,-43.7,-755.9,-49.9,-755.6,-50.5,-756.9,-51],[-736,-38.5,-731.1,-49.1,-739.3,-52.8,-739.5,-52.4,-738.9,-52.1,-743.1,-43.7,-743.4,-43.8,-744.2,-42.2],[-742.6,26,-736.9,10.3,-738.6,9.5,-738.3,8.9,-745.1,6.5,-747.8,14.8,-748.2,14.6,-751.2,22.9],[-756.6,11.5,-767.3,8,-770.7,18.3,-760.1,21.8],[-745.1,30.6,-736.6,33,-736,31.3,-736.5,31.1,-732.6,19.7,-741.2,17.3],[-770.5,26.1,-774.9,36.6,-764.9,40.8,-760.5,30.3],[-747.9,38.5,-752.5,52.3,-745.3,54.6,-740.7,40.8],[-757.7,40.1,-762,53.6,-752.7,56.5,-748.4,43],[-761.5,10.6,-753.7,13.6,-749.6,2.8,-750.9,2.3,-751.1,2.8,-753.8,2.5,-753.7,1.2,-757.2,-.1],[-754.9,.9,-762,-1.8,-762.1,-1.7,-766.7,-3.3,-767,-2.4,-766.2,-2.1,-769,6.2,-770.2,5.8,-770.7,7.2,-759,11.6],[-747.3,53.6,-741.4,55.6,-737.1,42.9,-743.1,40.9],[-717.5,130.7,-717.1,130,-717.4,129.8,-714.8,124.2,-714.1,124.5,-713.3,122.9,-721.8,118.4,-726,126.2],[-896.6,42.8,-899.3,52.2,-884,56.6,-881.3,47.2],[-784.9,2.4,-788.1,11.9,-768.4,18.3,-765.3,8.9],[-785.4,36.8,-790.2,48.6,-779.4,53,-774.5,41.1],[-894.1,32.8,-896.5,41.5,-882.3,45.4,-879.9,36.7],[-873.4,25.8,-872.3,19.8,-887.1,15.3,-890.9,27.4,-875.4,32.2],[-876.3,-1.6,-880.6,19.8,-873.2,21.3,-868.9,-.2],[-859.9,-.8,-862.3,8.8,-855.9,10.3,-853.5,.8],[-837.8,8.8,-843.9,15.7,-835.1,23.4,-829,16.5],[-854.7,30.7,-859.9,36.2,-846.3,49,-841.1,43.5],[-797.6,41.8,-795.6,38.1,-805.7,30.8,-810.4,37.2,-799.8,44.9],[-835.8,13.5,-822.3,27,-813.3,18.1,-826.9,4.6],[-835.9,29,-836.5,28.5,-833.5,24.9,-832.9,25.3,-832.4,24.7,-833.4,23.7,-832.4,22.7,-841.2,15.5,-846.3,21.7,-836.5,29.7],[-802.2,49.8,-812.8,43.6,-813.2,44.4,-812.5,44.9,-817.4,53.7,-818.4,53.1,-818.7,53.6,-816.9,54.7,-817.1,55.1,-808.4,60.2],[-811.7,46.2,-803.5,51,-798.7,42.8,-804.9,39.2,-806.1,41.3,-808.1,40.1],[-810.2,47.1,-805.3,38.9,-811.3,35.3,-815.9,43,-812.5,44.9,-812.8,45.5],[-806.5,31.8,-797.7,37.7,-793.6,31.7,-802.5,25.8],[-777.4,47.6,-768.1,51.4,-763.9,41.5,-773.2,37.7],[-780.2,51.5,-771.7,55.3,-768.9,49.1,-777.5,45.3],[-782.8,55.6,-773.1,59.7,-770.4,53.3,-780,49.1],[-794.3,44.1,-788.4,46.6,-784.3,37.3,-790.2,34.8],[-788.2,32.4,-779.8,35.9,-775,24.7,-783.4,21.1],[-858.3,9.4,-851.2,11.4,-848.7,2.3,-855.8,.4],[-824.1,-.9,-818.1,6.7,-811.4,1.4,-817.4,-6.2],[-830,3.5,-824.2,10.4,-816.7,4.1,-822.5,-2.7],[-999.5,14,-1008.1,21.4,-1006,23.7,-1008.7,26,-995.1,41.6,-988.8,36.2,-990.5,34.2,-985.6,30],[-990,4,-999.7,-7.9,-1008.6,-.7,-998.8,11.1],[-972.3,8.5,-968.9,2.1,-979,-1.6,-981.4,5.1],[-970.5,13.6,-974.5,24,-959,29.9,-955,19.4],[-962,30.6,-968.9,37.1,-963.2,43,-956.3,36.5],[-992.1,48.1,-985.5,57.8,-973.2,49.5,-977.1,44.4,-976.9,44.2,-979.8,39.8],[-989.9,3.7,-998.8,10.8,-993.5,16.4,-985,9.6],[-877.1,-20.6,-881.9,-5,-871.2,-1.7,-866.4,-17.3],[-827.3,-41.6,-826.5,-45.2,-824.4,-49.4,-835.4,-53.5,-838.4,-45.8],[-830.7,-24.3,-829.9,-28.2,-849,-34.9,-852.2,-25.9,-832.5,-19.1],[-852.7,-27.5,-855.8,-20.1,-835,-11.5,-831.9,-18.9],[-872.2,-28.9,-871.9,-28.6,-876,-25,-876.3,-25.4,-877.1,-24.6,-871.9,-18.7,-866.2,-23.6,-871.4,-29.6],[-809.9,-69.5,-818.2,-68.2,-816.6,-58.5,-808.4,-59.8],[-865.1,-38.3,-870.5,-34.7,-865.9,-27.8,-860.5,-31.4],[-874.4,-31.5,-871.9,-28.6,-872.7,-27.8,-869.8,-24.1,-863.9,-28.6,-869.3,-35.4],[-846.2,-64.3,-850.7,-59.4,-843.9,-53.2,-839.5,-58.1],[-849.9,-55.2,-856.2,-46.9,-850.9,-43,-844.7,-51.3],[-836.2,-86.1,-839.3,-78.4,-833.1,-76,-830,-83.6],[-828.3,-36.4,-826.9,-43.4,-839.8,-47.5,-842.9,-40.6],[-786.9,-74.7,-770.4,-79.2,-772.7,-87.4,-776.6,-86.4,-776.4,-85.7,-784.9,-83.7,-785,-84,-789.2,-82.9],[-799.7,-80.8,-797.7,-71.7,-788.4,-73.7,-790.3,-82.8],[-806.3,-53.3,-802.7,-43,-792.2,-46.6,-795.8,-56.9],[-808.9,-34.9,-818.2,-30.5,-814.9,-23.6,-805.6,-28],[-772.9,-67,-793.7,-59.5,-790.8,-51.8,-770.1,-59.3],[-810.6,-52.8,-809,-45.3,-802.2,-46.7,-803.8,-54.2],[-810.7,-40.9,-820,-35.2,-816,-28.7,-806.6,-34.3],[-785.5,-32.9,-797.3,-25.6,-793.4,-19.3,-781.6,-26.6],[-781.1,-36.6,-787.9,-31.8,-783.2,-25.1,-776.3,-29.9],[-815.3,-11.3,-821.3,-6.7,-813.6,3.1,-807.6,-1.6],[-865.6,-44.6,-870.5,-39.5,-861.6,-30.8,-856.6,-35.9],[-800.5,-72.8,-800.4,-72.2,-803.4,-71.8,-800.8,-62,-793.1,-64,-790.5,-65.2,-793,-74.8],[-845.1,-67.1,-836.2,-62.8,-829.9,-75.9,-838.8,-80.1],[-861.5,-43,-855.8,-38.2,-850.1,-44.7,-855.8,-49.6],[-841.5,6.3,-838.3,-2,-839.4,-.6,-843.6,-3.7,-843.5,-3.9,-850.5,-6.6,-853.8,1.7],[-850.2,-13.1,-842.7,-7.6,-838.6,-13.2,-846,-18.7],[-844.8,-9.7,-841.4,-6.8,-840.9,-7.4,-836.6,-4.3,-837.4,-3.3,-837,-3,-834.3,-6.1,-833.6,-9.4,-840.2,-15],[-843.1,-2.9,-843,-3.2,-843.6,-3.7,-840.9,-7.4,-840.6,-7.2,-839.6,-8.8,-848.1,-13.8,-851.6,-7.9],[-824.8,-6.1,-820.6,-.3,-815.4,-4.1,-819.7,-9.8],[-828.5,-3.5,-824.4,2.2,-818.4,-2.1,-822.5,-7.8],[-820.1,-32.7,-827.7,-25.7,-819.6,-17,-811.5,-23.6],[-938,-56.3,-934.7,-55.6,-934.3,-56.5,-930.9,-55.2,-931.1,-54.8,-928.3,-54.2,-926.6,-61.8,-936.4,-63.9],[-941.9,-51.8,-938.4,-63.1,-948.8,-65.8,-951.9,-54.5],[-972.4,-16.5,-976.2,-5.4,-966.7,-2.2,-961.3,-12.7],[-960,-43.4,-953.6,-41,-949.9,-50.8,-956.4,-53.1],[-953.6,-66.1,-956.3,-56.9,-949.4,-54.9,-946.7,-64.1],[-940.3,-35.5,-942.8,-23.9,-933.9,-22,-931.4,-33.6],[-950.3,-32.6,-954.5,-15.9,-947,-14.1,-942.8,-30.8],[-959.9,-1.6,-950.7,2.7,-950.5,2.3,-950.2,2.4,-947.4,-3.4,-956.9,-7.9],[-953.7,-16.7,-957.6,-7.4,-948.1,-3.4,-944.2,-12.7],[-966.8,-34.4,-971,-23.5,-961.2,-19.7,-957,-30.5],[-976.6,-8.3,-980.3,.1,-970.2,4.4,-966,-3.7],[-931.7,1.3,-920.5,5.1,-913.9,-14.4,-925.1,-18.2],[-952.1,-51.6,-955.6,-41.3,-947.9,-38.7,-945.9,-42.9,-943.8,-48.8],[-967.7,-32.6,-957.7,-28.7,-952.4,-42.1,-962.3,-46],[-940.2,-89,-940.8,-89.3,-941.1,-88.8,-947.7,-91.7,-947.3,-92.6,-947.7,-92.8,-948.2,-91.9,-949.4,-92.5,-951.9,-87.6,-943.2,-83.2],[-720.9,166.5,-712.6,170.3,-712.8,170.8,-712.3,171.1,-712.2,170.8,-711.9,170.9,-708.8,165.1,-717.7,160.4],[-710.4,171.6,-707.7,172.8,-708,173.6,-700.7,177.3,-697.7,171.4,-707.7,166.4],[-715.5,142.1,-712.8,136.7,-716.2,135,-714.3,131.2,-717.4,129.8,-716.7,128.4,-723,125.3,-728.2,135.8],[-707.8,134.4,-711.8,132.6,-711.3,131.6,-711.8,131.4,-712.1,132.2,-715.7,130.6,-718.9,137.1,-710.9,140.8],[-1017.8,119.4,-1020.4,114.7,-1030.6,119.7,-1027.6,124.9],[-1034.1,210.3,-1038.8,217.6,-1027.3,225.1,-1026.8,224.2,-1024.2,225.8,-1020,219.3],[-1020,169.1,-1023.9,169.5,-1025,166.2,-1033.2,166.4,-1034,168.7,-1039.2,169.2,-1038.9,172.3,-1041.9,172.5,-1041.5,177.8,-1035.4,177.2,-1035.1,180.6,-1024.5,179.7,-1024.7,177.5,-1019.4,177],[-1031.8,187.6,-1035.9,193.3,-1024,201.7,-1019.9,195.9],[-1019.2,240.3,-1027.7,236.3,-1028.2,237.2,-1031.8,234.7,-1032.5,236.3,-1032.1,236.5,-1034.7,241.4,-1034.9,241.3,-1035.2,241.8,-1022.6,247.6],[-1035,364.3,-1030.8,366.3,-1030.9,366.6,-1023.3,370.8,-1019.8,364.4,-1031.5,358],[-1024.3,564.3,-1029.2,573.8,-1018,579.4,-1013.2,570],[-969.5,568.3,-980.9,563.3,-985.1,572.7,-974,578.4],[-1008.6,638.1,-1003.7,640.3,-1003.8,640.6,-1000.4,642.3,-995,632,-1003.1,627.7],[-937.5,598.2,-947.7,610.7,-937.5,618.8,-927.4,606.4],[-946.5,594.5,-953.5,603,-947.6,607.9,-940.6,599.4],[-917.1,644.7,-909.9,636.3,-915.3,631.8,-914.6,631,-917.2,628.7,-925.2,638],[-967.2,608.9,-958.5,615.4,-948.9,602.7,-957.7,596.2],[-944.8,581,-950.6,588.4,-947.1,591.1,-943.3,592.9,-938.1,586.3],[-944.7,581.3,-936.8,587.1,-928.7,576.2,-936.6,570.4],[-914.3,588.5,-907.8,593,-901,583.3,-907.5,578.7],[-907.4,607.1,-900.7,612.1,-896.1,605.9,-902.8,601],[-915.9,620.2,-908.1,625.4,-903.4,618.4,-911.2,613.2],[-903.2,620.6,-902.7,620,-899,623.5,-893.4,615.7,-905.8,607,-911.3,614.9],[-962.1,568.9,-949.9,574.6,-943.9,562.1,-956.1,556.4],[-940.6,624.4,-944.4,630.1,-937.4,634.7,-933.7,629],[-971,627.1,-965.9,632,-959.7,625.5,-964.8,620.7],[-991,609.8,-996.2,619,-988.5,623.4,-983.2,614.2],[-1020.6,586,-1024.4,601.4,-1008.7,605.2,-1004.9,589.9],[-996.8,583,-1000.5,590.8,-990.2,595.5,-986.6,587.7],[-995.2,575.7,-997.2,582.9,-986.4,585.9,-984.4,578.6],[-1023,617.2,-1027.9,626.9,-1021,630.3,-1016.1,620.6],[-1013.4,623.4,-1017,633.5,-1009.7,636.1,-1006.2,626],[-927.1,582.7,-935.4,596.6,-927.2,600.3,-919.4,587.3],[-941.7,557.2,-936.2,547.2,-951,539.7,-956.3,548.9],[-1049.7,601.8,-1055.3,611.9,-1037.4,621.7,-1031.8,611.6],[-1055,612.6,-1061.6,628.7,-1047.8,634.4,-1041.1,618.3],[-1034.7,590.7,-1040.3,603,-1028.6,608.8,-1022.8,596],[-1098,633.6,-1100.1,640.3,-1090.4,644.1,-1088.3,637.3],[-1086.7,566.5,-1074,572.5,-1072.5,569.5,-1072.2,569.6,-1069.9,564.9,-1083.1,558.8],[-1088.7,549.2,-1085.1,541.9,-1104.9,534,-1108,541.6],[-1124,538.5,-1131,559.7,-1097.6,570.6,-1090.6,549.4],[-1073.7,521.8,-1079.5,534.7,-1065,540,-1060.1,526.8],[-1080.2,549.2,-1081.9,555.8,-1070.5,558.7,-1068.8,552.1],[-1082.6,546.1,-1048.1,555,-1046.4,548.1,-1057.2,545.3,-1057.1,544.9,-1057.6,544.8,-1056.3,540.1,-1079.5,534.1],[-1095,591.9,-1097.3,598.9,-1090.2,601.2,-1087.8,594.3],[-1098.5,597,-1101.2,602.6,-1092.7,606.6,-1090,601],[-1031.7,408.8,-1025,411.7,-1020.7,401.7,-1027.4,398.8],[-1088,512.5,-1078.6,515.4,-1075.5,505.4,-1084.8,502.5],[-885.4,622.4,-881.9,617.3,-890,610.9,-897.6,620.3,-888.3,627.6],[-865.3,581.1,-871.8,576.4,-878.8,586.2,-871.7,590.1],[-881.1,616.1,-876.3,608.9,-885.6,603.4,-890,610.7],[-857,587.8,-862.5,594.5,-852.1,602.8,-846.7,596],[-856.8,600.9,-865.4,610.3,-859,616.1,-850.4,606.7],[-869,604.5,-874.5,613.5,-867.9,617.5,-862.4,608.5],[-877,610.1,-868.6,596.1,-875.5,591,-885.2,604.1],[-868.1,613.3,-873.2,618.9,-862.6,628.3,-857.6,622.6],[-873.4,620.9,-881,630.5,-871.8,637.7,-864.2,628.1],[-878.4,633.2,-882.2,638.3,-875.8,643.1,-871.9,638],[-861.5,548.5,-853.9,553.9,-849.3,547.4,-856.8,542.1],[-857.1,560.8,-862,567.5,-853.5,573.7,-849.7,566.3],[-877.9,585.6,-872.5,576.8,-878,573.5,-878.5,574.2,-881,572.4,-886,580.6],[-892.4,634,-888.4,626.9,-898.4,621.4,-899.3,623.1,-898.1,624.2,-901.3,627.7,-899.6,629.3,-900,629.8],[-890.8,601.3,-884.8,606,-875.5,594.3,-881.5,589.6],[-903.2,601.9,-889.8,611.1,-884.6,603.7,-898,594.5],[-886.7,635,-880.1,639,-876.5,633,-883.1,629.1],[-890.6,638.8,-879.3,646.2,-875.2,640,-886.5,632.6],[-864.2,597.9,-869.8,604.2,-862.4,610.8,-856.7,604.5],[-864.6,570.5,-868.1,576.1,-860,581.1,-856.5,575.5],[-900.9,612.9,-894.1,618.3,-889,611.8,-895.8,606.5],[-1101.4,676.3,-1097.2,666.1,-1106.6,662.3,-1107.1,663.5,-1106.7,663.7,-1109.1,668.4,-1110.8,672.6],[-912.4,646.7,-920.5,657.6,-911.3,664.4,-903.1,653.4],[-905.1,635.1,-912.8,647.2,-905.4,651.9,-897.7,639.8],[-919.5,653.9,-920.2,654.8,-924.2,652,-923.3,650.6,-923.9,651.3,-926.8,649.2,-926.6,648.9,-929.1,647.1,-928.8,646.8,-931.4,644.8,-930.8,644,-933.9,641.3,-941.3,649.8,-926.4,662.7,-919,654.3],[-958.8,645.3,-966.1,655.4,-956.1,661.9,-949.8,650.5],[-984.8,635.4,-994.6,656.1,-984.4,660.8,-974.7,640.1],[-984.2,660.5,-982.1,662.1,-975.8,665,-975.2,664.2,-974.9,664.5,-965.7,644.8,-976.9,639.6,-986.5,660.1,-984.6,661],[-878.3,644.8,-890.4,636.2,-894.4,643.2,-883.1,651.3],[-899.3,655.3,-892,659.5,-886.3,649.7,-893.6,645.5]],n7:[[-616.1,-235.7,-614.6,-235.4,-615.7,-230,-616.4,-230.2,-616.9,-222.9,-598.6,-221.6,-597.7,-234.6],[-638.3,-210.4,-640.2,-199,-624.7,-196.5,-624.1,-200.3,-623.7,-200.2,-623.3,-202.7,-621.1,-202.3,-620.2,-207.5],[-625.9,-189.4,-624.6,-189.4,-624.4,-193.1,-623.4,-193,-623.2,-197.9,-640.2,-198.8,-640.8,-187.3,-626.2,-186.5],[-643.2,-160.8,-637.6,-160,-636.9,-164.4,-635.2,-164.1,-635.9,-159.5,-627,-158.1,-625.8,-165.3,-627.2,-165.5,-626.8,-169.3,-641.5,-171.6],[-639.1,-236.5,-630.1,-235.5,-626.8,-256.2,-636.4,-257.3],[-630.7,-220.3,-619.4,-218.9,-617.4,-230.4,-625.9,-232.1,-625.8,-232.5,-628.6,-233],[-626.2,-234.7,-633.2,-235.8,-634.4,-228.4,-641.3,-229.5,-642.5,-222.5,-628.6,-219.9],[-596.5,-210.7,-597.2,-196.4,-582.8,-195.8,-582.1,-210.1],[-622.6,-206.3,-622.2,-210.8,-617.8,-210.5,-617.5,-215.7,-633.2,-216.8,-633.3,-215.1,-634.8,-215.2,-635.1,-212.9,-636.5,-213,-637.2,-207.1],[-617.6,-209.5,-617.6,-198.8,-600.7,-198.7,-600.6,-209.4],[-632.5,-136.4,-629.6,-149,-637,-150.7,-639.9,-138.1],[-619.9,-139.1,-618.6,-138.8,-622.1,-123.7,-622.5,-120.9,-607.7,-118.8,-604.3,-143,-619,-145.1],[-607.4,-148.8,-598.5,-148.7,-598.5,-149.2,-599.6,-149.5,-598.5,-153.8,-598.4,-157.1,-607.2,-157.3],[-622.6,-210.6,-623.2,-204.4,-615.4,-203.6,-614.8,-209.8],[-626,-42.5,-628.7,-43.4,-632.7,-28.6,-620.6,-25.3,-616.6,-40.2,-625.9,-42.7],[-635.3,-24.3,-630.4,-34.9,-637.8,-37.6,-637.6,-38.2,-644.8,-41.5,-649.5,-31.2],[-700,-259.2,-682,-256.6,-680.3,-267.9,-698.3,-270.5],[-646.5,-207.8,-636.2,-205.8,-634.8,-213.2,-635,-213.3,-635.1,-212.9,-639.9,-213.4,-639.8,-214.2,-645.1,-215.2],[-694.5,-129,-677.3,-121,-675.3,-125.2,-673.1,-131.8,-689.5,-139.5],[-690.8,-138.3,-672,-135,-670.3,-145,-689.1,-148.2],[-686.5,-155.1,-688.3,-146.7,-669.5,-142.6,-666.7,-150.8],[-667.6,-148.5,-665.2,-157,-682.2,-161.7,-684.6,-153.1],[-666.3,-155.2,-662.8,-163.9,-680.2,-170.9,-683.7,-162.2],[-641.1,-123.8,-638.5,-132.9,-655.7,-137.6,-658.2,-128.5],[-640.8,-131.9,-637.8,-141.8,-657.7,-147.8,-660.7,-137.9],[-644,-204,-644.4,-196.2,-637.8,-195.8,-637.4,-203.6],[-663.9,-172.4,-661,-181.4,-673.1,-185.3,-676.1,-176.2],[-671.9,-182.5,-658.6,-179.8,-656.4,-189,-670,-191.8],[-668.8,-195.1,-657.3,-192.2,-655.2,-200.5,-666.7,-203.4],[-670.1,-201,-654.3,-197.8,-652.6,-206.1,-668.4,-209.3],[-653.4,-205.2,-652.1,-214.4,-672.2,-217.3,-673.6,-208.2],[-673.2,-215.8,-653.4,-213.2,-651.8,-224.9,-671.6,-227.5],[-666.1,-238.6,-651.9,-236.7,-650.8,-244.8,-665,-246.7],[-662.2,-243.7,-646.9,-241.6,-645.1,-254.7,-660.3,-256.8],[-701,-245,-685.5,-243.1,-683.6,-257.8,-699.2,-259.7],[-668.2,-104,-646.3,-100.5,-644.8,-109.3,-646.8,-109.6,-646.9,-109,-654.5,-110,-654.4,-110.8,-666.8,-112.8],[-672.1,-71.8,-659.2,-74.5,-662.4,-89.9,-675.3,-87.3],[-662.8,-98.5,-662.4,-99.9,-658.2,-98.7,-656.4,-98.7,-656.6,-105.6,-671.6,-105.1,-671.4,-98.3],[-668.1,-52.3,-661.6,-50.7,-659.4,-59.4,-666,-61],[-669.8,-44.5,-661.6,-43.1,-660,-53.2,-668.1,-54.5],[-648.9,-46.2,-649.9,-46.5,-648.6,-50.4,-647.8,-50.2,-647.6,-50.7,-648.8,-50.9,-648.6,-52,-654.8,-53.8,-655.7,-50.8,-655.9,-48.3,-656.4,-48.3,-657.5,-44.3,-650.1,-42.1],[-658.7,-26.7,-658.9,-26.1,-657.7,-25.6,-660,-20.6,-661.1,-21.1,-662.2,-18.5,-660.9,-18,-662.8,-13.6,-660.1,-12.7,-660.3,-11.9,-660.1,-11.8,-659.7,-12.7,-656.3,-11.2,-656.7,-10.3,-656.4,-10.2,-655.9,-11.6,-655.1,-11.3,-650,-23],[-656.6,-10.6,-656.3,-10.5,-655.9,-11.6,-652.8,-10.5,-653.3,-9.1,-653,-9,-652.8,-9.5,-651.3,-8.8,-649.5,-12.8,-648.4,-12.2,-644.4,-21,-651.5,-24.2,-657.2,-11.6,-656.3,-11.2],[-732.4,-98.9,-719.8,-95.1,-717.2,-103.5,-729.9,-107.4],[-666.6,-110.5,-653.7,-107.9,-653.3,-109.8,-654.5,-110,-653.8,-115,-652.3,-114.8,-652.2,-115.5,-665,-118],[-701.5,-97,-712.4,-91.1,-706.4,-80.2,-695.5,-86.1],[-704.2,-60.9,-691.2,-60.2,-690.7,-71.2,-703.6,-71.9,-703.1,-70.8,-703.8,-70.4],[-725.4,-70.6,-724.9,-70,-716.8,-72.5,-721.1,-86.6,-729.6,-84],[-719.4,-51.3,-691.9,-50.9,-691.7,-62.2,-718.9,-62.6,-719.2,-62],[-694,-59.2,-694.8,-48.7,-707.9,-49.7,-708.5,-41.6,-687.1,-40,-685.7,-58.6],[-714,-89,-722.9,-86.4,-719.3,-74.2,-710.4,-76.8],[-717.1,-89,-711.8,-75.8,-704.8,-78.5,-710.1,-91.7],[-701.9,-97.3,-695.5,-80.4,-688.8,-82.9,-695.2,-99.8],[-694.2,-100.6,-690.5,-82.8,-682.2,-84.5,-685.9,-102.3],[-690,-30.5,-722,-35,-724.8,-15.4,-692.7,-10.9],[-725.1,-3.8,-721.6,-2.2,-722.1,-1.3,-712.4,2.8,-706.6,-10.8,-719.7,-16.3],[-643.7,-18.9,-649,-7.9,-646.9,-7,-647.2,-6.2,-647,-6.1,-646.8,-6.7,-641.2,-4.1,-641.5,-3.5,-638.8,-2.2,-633.2,-13.8],[-664.4,-5.4,-666.5,-6.2,-665.6,-8.2,-674.3,-11.8,-679,-.7,-668.3,3.8],[-662.7,-21.9,-660.4,-26.8,-659.5,-26.4,-658.9,-28,-665.1,-30.1,-667.4,-23.6],[-649.1,-52.5,-648.5,-59.8,-655.2,-60.3,-655.6,-54.2,-655.3,-54.1,-655.4,-53],[-659.9,-53.7,-659.8,-54.6,-655.3,-54.1,-655.4,-53.8,-653.5,-53.8,-653.5,-60.7,-660.4,-60.6,-660.4,-53.7],[-696.2,-121.9,-702.2,-111,-691.2,-105,-685.2,-115.9],[-710.8,-111,-711.2,-110.5,-715,-113.4,-714.6,-113.8,-715.7,-114.6,-715.9,-114.3,-717,-115,-717.1,-114.9,-716.5,-114.5,-722.5,-105.7,-723.4,-106.3,-724.3,-105.1,-717.7,-100.3,-710.2,-110.5],[-693,-118.7,-682.7,-112.5,-676.9,-122,-687.2,-128.2],[-662.5,-121,-645.6,-115.6,-642,-126.4,-658.9,-131.9],[-682.6,58.4,-677.7,49.1,-679.8,48,-679.8,48.2,-687.5,45.3,-687,44.1,-689,43.1,-694,52.4],[-694.1,44,-688.1,47.1,-687.2,45.4,-687.5,45.3,-684.5,37.4,-683.3,37.9,-682.6,36.5,-688.6,33.4],[-690.4,34.7,-684.6,37.6,-684.5,37.4,-679.2,39.4,-675.8,32.6,-686.7,27.2],[-679.8,48.2,-680.3,48,-685.5,58.1,-674.1,63.9,-670.8,57.5,-672.4,56.7,-670.2,52.4,-679.6,47.6],[-667.4,98.6,-663.3,100.5,-656.9,86.7,-665.8,82.5,-672.2,96.3,-669.9,97.4,-669.8,97.1],[-749.4,69.8,-752.2,77.5,-736.9,82.9,-734.2,75.2],[-737.6,95.8,-745.6,91.9,-745.1,90.8,-745.6,90.5,-749.3,97.9,-743.3,101.1,-743.4,101.4,-739.8,103.2,-735.8,95.5,-737.1,94.8],[-706.8,74.2,-693.4,79.6,-693.3,79.4,-693.9,79,-691.6,75.1,-690.3,71.8,-703.7,66.4],[-681.2,74.7,-682,76.6,-680.9,77.1,-684.4,84.6,-685.1,84.3,-686,86.4,-678.6,89.4,-674,80.7,-673.9,80.8,-672.8,78.1],[-681.6,101.2,-682,101,-682.8,102.3,-688.6,98.8,-687.9,97.7,-690,96.6,-694.6,104.9,-686.1,109.5],[-673.6,117.2,-664.1,122.8,-659.9,115.7,-660.6,115.4,-659,112.1,-658,112.6,-657.5,111.8,-658.8,111.2,-657.6,108.5,-665.6,103.9],[-713.7,7.9,-724.2,3.4,-725.6,6.4,-726.6,5.9,-729,11.5,-717.4,16.4],[-748.9,70.7,-734.9,76,-730.2,63.7,-744.2,58.4],[-744.7,109.7,-757.8,104.4,-762.2,115.2,-749,120.5],[-680.8,30.5,-673.7,33.3,-670.6,25.4,-677.8,22.7],[-687.3,30,-680.3,33.7,-676.8,27.3,-683.9,23.6],[-641.5,12.4,-641.7,12.9,-652.1,8.3,-651.8,7.6,-653.7,6.8,-657.3,14.6,-655.1,15.7,-656.8,19.2,-643.6,25.3,-638.3,13.9],[-673.7,101.2,-677.9,98.3,-678.8,100.2,-680.1,99.5,-683.9,105.1,-678.8,108.6],[-687.4,110,-682.3,113.6,-677.3,106.5,-682.5,102.9],[-703.2,94.8,-707,101.7,-696.2,107.8,-692.3,100.7],[-692.7,103.9,-687.1,94.1,-694.7,89.9,-700.2,99.6],[-691.9,130.2,-688,122.9,-696.8,118.3,-705.9,135.8,-704.8,136.4,-704.1,135.2,-698,138.3,-693.4,129.5],[-685.1,121.4,-689.6,131.5,-681.4,135.1,-676.9,124.9],[-685.5,139.7,-681.8,132.8,-694,126.5,-699.7,137.4,-693.1,140.7,-693.6,141.7,-691.6,142.7,-689.1,137.8]],r1:[[-17.4,-78.3,-19.3,-88,-26.3,-86.7,-25.9,-84.9,-32.1,-83.7,-31.5,-80.8,-30,-81.1,-29.3,-77.1,-30.7,-76.9,-30.5,-75.7],[-16.6,-78.1,-19.5,-77.9,-18.9,-66.3,-10.7,-66.7,-12,-75,-12.4,-80.6,-16.7,-80.3],[-21.9,-90.7,-19.4,-80,-12.3,-81.7,-14.8,-92.4],[-8.3,-52.4,-9.7,-60.6,-19.9,-53.5,-15.6,-47.4],[-19.8,-57.2,-16.8,-53.4,-10,-58.7,-13,-62.5],[-9.5,-59.5,-10.7,-67.1,-19.7,-66.9,-19.5,-59.3],[-7,-44.2,-8.1,-50.8,-18.5,-50.5,-18.3,-43.8],[-5.5,-34.6,-6.6,-41.6,-15.6,-41,-15.2,-33.9],[-19.2,-39.8,-18,-27.1,-16.7,-27.2,-16.5,-23.1,-17.6,-23,-17.5,-21.3,-3.5,-22.5,-5.9,-37.1,-12.9,-36.4,-13.3,-40.4],[-14.3,30.9,-2.1,29.7,-2.4,26.5,2.7,26,1.5,13.1,-5.3,13.7,-5.2,15.4,-15.7,16.4],[-3,44.9,-3.1,43.5,4.1,43.3,3.7,32.2,-15.5,32.8,-15.3,36,-15.7,36,-15.5,41.5,-15.1,41.5,-15.2,45.3],[-4.7,55.4,-4.6,60.5,-5.2,60.5,-4.3,60.5,-4,61.8,2.1,61.7,2,60.4,4,60.3,3.9,54,-5.3,54.2,-5.3,55.5],[-4.4,61.2,-4,61.1,-3.8,65.9,-4.3,65.9,-4.3,68,3.6,67.9,3.5,60.6,-4.4,60.7],[-2.8,66,-2.6,72.6,3.8,72.4,3.6,65.8],[9.1,64.4,8.3,58.6,1.2,58.7,1.4,67.7,6,67.6,5.9,64.5],[10.4,73.2,9.2,64.9,2,64.8,1.9,73.1],[10.1,70.6,-2.8,71.2,-2.7,74.8,-1.1,74.7,-1,78.4,-2.5,78.4,-2.4,82.6,-.9,82.5,-.8,82.8,11.8,82.3],[-6.6,90.5,-6.5,91.1,-5.9,91.1,-5.6,95.8,-6.1,95.8,-5.8,98.2,13.9,96.3,12.7,88.7],[13.8,95.8,-12.6,98.6,-12.1,103.2,-11.8,103.2,-11.5,109.1,-6,108.5,-5.8,110.5,12.6,108.5,12.5,106.9,15.4,106.6],[2.7,121.7,4,121.7,4.4,132.6,12.7,132.3,12.2,119.5,2.6,119.9],[17.9,123.2,16.6,114.7,9.2,115.4,10.8,132.3,18.6,131.6],[15.9,109.9,7.2,110.8,7.9,117.7,16.9,116.7],[28.1,180.9,25.5,166.7,14.2,167,14.5,181.2],[24.4,160.9,12.4,161.6,12.6,164.8,13.1,164.8,13.5,168.2,25.6,167.5],[21.4,145,13.3,145.8,14.1,153.1,22.7,152.2],[3.9,148.1,4.4,153.2,14.5,152.2,14,147.1],[22.9,152.7,15.3,153.3,15.9,160.3,23.9,159.6],[3,155,3.8,162.4,18.6,160.8,17.8,153.4]]},clear:{n1:[[-1056.3,333.2,-1047.2,337.3,-1038.9,319,-1037.4,314.9,-1026.2,276.8,-996.6,216.3,-994.7,213.6,-958.8,171,-966.4,164.5,-1002.6,207.6,-1005.3,211.4,-1035.5,273.1,-1046.9,311.7,-1048.1,315.1],[-982.8,264,-981.1,264.3,-979.6,263.5,-975.2,256,-975,254.5,-976.2,252.7,-984.6,247.8,-986.1,247.6,-987.9,248.8,-992,255.9,-992.2,257.4,-991.2,259.1],[-978.2,256.3,-976.5,256.6,-975,255.8,-971,248.7,-971.3,247.4,-972.1,246.5,-977.8,243.4,-979.1,243.6,-980,244.4,-983.8,251.4,-983,253.4],[-982.2,252.5,-980.3,252.8,-978.9,251.8,-972.8,241.6,-972.5,240.2,-973.5,238.3,-981.5,233.5,-983,233.2,-985,234.4,-991,244.4,-991.3,245.8,-990.2,247.8],[-972.1,252.3,-970.4,252.6,-968.9,251.8,-965.6,246.4,-965.5,244.6,-966.4,243.2,-973.6,238.9,-975.5,238.7,-977.1,239.8,-980,244.8,-980.2,246.6,-979.2,248],[-968.2,247.9,-966.5,248.2,-965,247.4,-961,240.8,-960.8,239,-961.8,237.6,-969.8,232.8,-971.8,232.5,-973.3,233.7,-977,240,-977.2,241.7,-976.2,243.2],[-967.7,239.5,-966.1,239.8,-964.5,239,-960.3,231.9,-960.1,230.4,-961.2,228.6,-968.4,224.3,-969.9,224.1,-971.7,225.3,-975.7,232,-975.9,233.5,-974.9,235.2],[-969.8,228.8,-968.2,229.4,-966.5,229,-959.2,220.9,-959.2,219.6,-959.7,218.5,-966.1,212.9,-967.3,212.8,-968.5,213.4,-975.6,221.3,-975.6,222.6,-975.1,223.7],[-958.1,229.3,-956.6,230.1,-954.9,229.7,-949.5,224.9,-948.9,223.3,-949.5,221.5,-955.7,214.6,-957.3,213.9,-959,214.4,-964,218.9,-964.8,220.7,-964.3,222.3],[-952.5,225.5,-951,226.3,-949.2,226,-944,221.3,-943.3,219.9,-943.9,217.8,-949.5,211.7,-950.8,211,-952.9,211.6,-957.8,216,-958.5,217.4,-958,219.3],[-948.6,217.7,-947.1,218.5,-945.3,218.2,-939.7,213.1,-939,211.5,-939.5,209.8,-946.4,202.2,-948.2,201.4,-950,202,-955.3,206.8,-956,208.4,-955.5,210.1],[-942.3,213.4,-940.7,214.2,-939,213.8,-934.4,209.7,-933.8,208.4,-934.4,206.3,-939.3,200.9,-940.6,200.2,-942.7,200.8,-947,204.6,-947.6,206,-947.1,207.9],[-937.7,209.8,-936.2,210.6,-934.5,210.2,-928.7,205.1,-928,203.9,-928.4,201.7,-933.3,196.3,-934.5,195.5,-936.7,196,-942.3,200.9,-943,202.2,-942.6,204.4],[-931.6,205.4,-930.1,206.3,-928.4,206.1,-923.8,202.5,-923,201.1,-923.5,199,-927.7,193.7,-929.1,193,-931.2,193.4,-935.4,196.8,-936.1,198.1,-935.8,200],[-927.2,202.1,-925.8,203,-924.1,202.9,-919.1,199.5,-918.2,197.7,-918.5,196.3,-924.4,187.8,-926.3,186.7,-927.7,187,-932.3,190.2,-933.4,192.1,-933.1,193.6],[-914.5,191.5,-913.1,192.5,-911.3,192.4,-905.4,188.3,-904.5,186.8,-904.8,185.1,-910.1,177.4,-911.8,176.4,-913.7,176.8,-919.2,180.6,-920,182.1,-919.8,183.9],[-911,185.3,-907.7,190,-905.9,190.9,-904.5,190.6,-900.7,188,-899.6,186.1,-900,184.6,-903.2,179.9,-905.1,178.9,-906.6,179.2,-910.7,182.1,-911.4,183.7],[-914.5,191.4,-912.4,194.2,-910.2,194.4,-903.9,190.1,-903.2,189,-903.3,187.5,-905.5,184.3,-906.6,183.8,-907.9,183.9,-914.2,188.2,-915,189.8],[-991.1,272.4,-989.4,272.6,-988,271.6,-983.2,261.2,-983.5,259.9,-984.3,258.9,-990.3,256.3,-991.7,256.7,-992.6,257.6,-997.2,267.8,-996.9,269.1,-996.1,270],[-988.4,284.4,-986.7,284.5,-985.3,283.6,-980.8,274.2,-980.7,272.7,-981.9,270.9,-989.4,267.4,-990.9,267.2,-992.7,268.4,-997,277.6,-997.2,279,-996,280.9],[-991.8,291.7,-990.1,291.8,-988.7,290.8,-985.2,283.6,-985.1,282.2,-986.3,280.3,-992.9,277.2,-994.4,277,-996.2,278.3,-999.5,285.3,-999.7,286.7,-998.4,288.5],[-995.4,299.9,-993.7,300,-992.3,299,-989.2,292.6,-989.2,291.1,-990.5,289.4,-998.1,285.9,-999.6,285.8,-1001.3,287.2,-1004.1,293.3,-1004.2,294.8,-1003,296.4],[-997.2,303.9,-995.5,304.1,-994.1,303.1,-992,298.7,-991.9,297.2,-993.3,295.5,-999,292.8,-1000.5,292.8,-1002.2,294.1,-1004.1,298.1,-1004.1,299.6,-1002.9,301.2],[-1001.9,310.1,-1000.2,310.2,-998.7,309.2,-995.4,302,-995.4,300.5,-996.7,298.8,-1004.3,295.4,-1005.8,295.3,-1007.5,296.7,-1010.6,303.5,-1010.6,305.1,-1009.4,306.6],[-1005.8,318.4,-1004.1,318.5,-1002.7,317.5,-999,308.9,-998.9,307.4,-1000.4,305.7,-1009.8,301.7,-1011.4,301.6,-1013,303.1,-1016.5,311.2,-1016.5,312.8,-1015.3,314.3],[-1007,326.6,-1005.3,326.7,-1003.9,325.7,-1000.7,318.4,-1000.7,316.9,-1002.1,315.2,-1009.7,312,-1011.2,311.9,-1012.9,313.4,-1015.8,320.3,-1015.9,321.8,-1014.6,323.3],[-1013.6,332.3,-1011.9,332.4,-1010.5,331.3,-1007.8,324.2,-1007.8,322.7,-1009.3,321.1,-1016.1,318.5,-1017.6,318.5,-1019.2,320,-1021.8,326.7,-1021.7,328.2,-1020.4,329.7],[-1013.9,340.8,-1012.2,340.7,-1010.9,339.6,-1008.3,331.7,-1008.4,330.2,-1010,328.7,-1018.8,325.8,-1020.3,325.9,-1021.8,327.5,-1024.3,334.9,-1024.1,336.4,-1022.8,337.9],[-1012.3,346.8,-1010.6,346.7,-1009.2,345.6,-1007.5,340.5,-1007.8,338.8,-1009,337.6,-1015.5,335.4,-1017.4,335.6,-1018.7,337.1,-1020.2,341.8,-1020,343.5,-1018.7,344.7],[-1017.9,351.2,-1016.2,351.1,-1014.9,350,-1012.8,343.6,-1012.9,342.4,-1014.3,340.7,-1020.5,338.7,-1021.8,338.7,-1023.5,340.2,-1025.4,346.3,-1025.4,347.6,-1023.9,349.2],[-1018.3,358.2,-1016.6,358.1,-1015.3,356.9,-1013,350.1,-1013.1,348.6,-1014.7,347.1,-1022.6,344.5,-1024.1,344.7,-1025.6,346.2,-1027.7,352.7,-1027.6,354.2,-1026.2,355.6],[-1025,368.5,-1023.1,368.7,-1021.7,367.6,-1016.2,356.9,-1015.9,355.5,-1017.1,353.6,-1026.2,348.8,-1027.7,348.6,-1029.7,349.9,-1035.1,360.4,-1035.4,361.9,-1034.2,363.8],[-1033.2,385,-1031.3,385.2,-1029.8,384.2,-1025,375.4,-1024.8,373.9,-1026.1,372.1,-1034.2,367.6,-1035.7,367.4,-1037.5,368.7,-1042.3,377.4,-1042.4,378.9,-1041.3,380.5],[-891.1,186.9,-891.8,186.4,-892.6,186.5,-915.7,202.4,-916.1,203.2,-915.8,204,-914.4,204.2,-891.4,188.3],[-894.4,207.5,-895.9,206.3,-898.1,206.6,-915.9,219,-916.7,220.6,-916.3,222.5,-914.7,223.7,-912.6,223.3,-894.9,210.9,-894,209.4],[-933,219.4,-934.5,218.7,-936.3,219,-941.2,223.4,-941.8,224.5,-941.3,226.7,-937,231.5,-935.8,232.1,-933.7,231.7,-929,227.4,-928.4,226.3,-928.8,224.1],[-937.2,223.8,-939,222.9,-940.7,223.4,-942.3,225.3,-942.2,227.3,-932.9,237.8,-931.5,238.4,-930,238.2,-928.1,236.3,-928.1,234.1],[-940.5,226.7,-942.2,225.9,-943.9,226.4,-948.2,230.3,-948.6,232.5,-939.1,243.4,-938,244,-936.8,244,-931.8,239.9,-931.2,238.8,-931.2,237.5],[-933.8,229,-935.3,228.2,-937,228.6,-940.3,231.5,-940.8,233.2,-940.3,234.6,-935.6,239.9,-933.6,240.7,-932.1,240.2,-929.2,237.6,-928.5,235.8,-929.1,234.3],[-947.8,231.6,-949.7,231,-951.3,231.7,-956.3,237.4,-956.8,239.3,-956,240.8,-947.6,248.2,-945.5,248.7,-944.2,248.1,-939.3,242.5,-938.7,240.4,-939.5,238.9],[-954.4,238.1,-955.2,238,-955.9,238.4,-983.4,289.8,-982.9,291.2,-982.1,291.3,-981.4,290.8,-953.9,239.5],[-943.5,240.9,-945.4,240.6,-946.9,241.6,-954.2,254.8,-953.9,256,-953.1,257,-943.9,262,-942.7,261.7,-941.7,260.9,-934.4,247.8,-934.7,246.5,-935.5,245.5],[-983.3,292.3,-985.3,292.3,-986.6,293.4,-997.3,317.2,-997.2,318.5,-996.3,319.7,-988.7,323,-987.2,322.8,-986.1,321.7,-975.4,297.9,-975.6,296.4,-976.5,295.5],[-994.4,316.8,-995.3,316.7,-995.9,317.3,-1004.5,339.2,-1004.4,340,-1003.8,340.6,-1002.4,340,-993.9,318.1],[-1002.8,337.4,-1004.5,337.4,-1005.8,338.6,-1007.6,343.8,-1007.2,345.7,-1006.1,346.7,-997.2,349.6,-995.1,349.3,-994.1,348.2,-992.5,343.4,-992.8,341.3,-994,340.3],[-1003.4,342.4,-1005.4,342.6,-1006.6,343.9,-1010.4,355.7,-1010,357.6,-1008.7,358.7,-993.4,363.6,-991.2,363.3,-990.2,362,-986.5,350.6,-986.8,348.4,-988.1,347.4],[-1016.4,372.2,-1017.2,371.9,-1017.9,372.4,-1026.1,387.2,-1026.1,388,-1025.5,388.6,-1024.1,388.2,-1016,373.4],[-990.6,194,-988.7,194.6,-987.1,193.8,-978.7,183.3,-978.7,182.1,-979.4,181,-987.2,174.8,-988.5,174.8,-989.5,175.4,-998,185.9,-998,187.2,-997.3,188.3],[-1011.8,227.9,-1010.1,228.1,-1008.6,227.1,-1005.1,220.1,-1004.9,218.7,-1006.1,216.8,-1012.7,213.6,-1014.1,213.4,-1016,214.6,-1019.3,221.4,-1019.5,222.8,-1018.3,224.7],[-1017.9,239.6,-1016.2,239.8,-1014.8,238.8,-1011.2,231.7,-1011.1,230.2,-1012.5,228.5,-1019.9,224.8,-1021.4,224.7,-1023.2,226.1,-1026.5,232.8,-1026.6,234.3,-1025.4,236],[-1021.9,247.7,-1019.9,247.8,-1018.6,246.7,-1014.7,238.7,-1014.6,236.9,-1015.9,235.5,-1025.2,231,-1026.9,230.9,-1028.4,232.2,-1032.2,240,-1032.2,241.8,-1031.1,243.2],[-1025.3,253.8,-1023.6,254,-1022.2,253,-1019,246.6,-1018.9,244.9,-1020.2,243.4,-1028.6,239.3,-1030.3,239.3,-1031.8,240.5,-1034.7,246.6,-1034.8,248.3,-1033.7,249.7],[-1028.7,261.1,-1027,261.3,-1025.5,260.3,-1021.9,253,-1021.8,251.5,-1023.1,249.8,-1030.6,246.1,-1032.1,246,-1033.8,247.4,-1037.2,254.3,-1037.3,255.8,-1036.1,257.4],[-1033.3,270.6,-1031.6,270.8,-1030.2,269.8,-1026.4,262.3,-1026.3,260.8,-1027.7,259.1,-1036.1,255,-1037.6,254.9,-1039.3,256.3,-1042.7,263.4,-1042.8,264.9,-1041.7,266.5],[-1041.4,292.3,-1039.4,292,-1038.3,290.7,-1033.9,274.8,-1034.5,273.6,-1035.5,272.9,-1046.6,270,-1047.7,270.5,-1048.5,271.5,-1052.8,287.5,-1052.3,288.6,-1051.3,289.4],[-1045.8,304.5,-1044.1,304.4,-1042.8,303.2,-1040.2,294.5,-1040.2,293.1,-1041.7,291.4,-1049.7,289.1,-1051.2,289.1,-1052.8,290.6,-1055.3,299.1,-1055.3,300.6,-1053.8,302.2],[-1051.1,325.8,-1049.5,325.9,-1048,324.9,-1044.1,315.5,-1044.5,314.3,-1045.4,313.4,-1052.8,310.4,-1054,310.8,-1054.8,311.7,-1058.6,320.9,-1057.6,322.8],[-1054.4,332,-1052.7,332.1,-1051.3,331.1,-1048.7,325.4,-1048.8,323.4,-1049.8,322.3,-1058.3,318.5,-1060.5,318.5,-1061.6,319.6,-1064,324.9,-1063.9,327,-1062.9,328.1],[-975.5,194.7,-977.1,194.1,-978.5,194.5,-982.9,200,-982.4,202.1,-978.1,205.4,-976.9,205.3,-975.8,204.7,-971.8,199.6,-972.3,197.4],[-1002.3,224.8,-1004,224.6,-1005.5,225.5,-1010.2,235,-1010.4,236.4,-1009.2,238.3,-1000.8,242.4,-999.4,242.6,-997.5,241.4,-993,232.2,-992.8,230.7,-994,228.9],[-1007.5,235.8,-1009.4,235.7,-1010.8,236.8,-1014.5,244.3,-1014.5,246,-1013.2,247.5,-1003.9,252,-1002.2,252,-1000.8,250.9,-997.2,243.6,-997.1,241.7,-998.2,240.3],[-1025.8,271.8,-1027.5,271.8,-1028.8,272.9,-1031.9,281.3,-1031.9,282.8,-1030.5,284.5,-1022.7,287.3,-1021.2,287.3,-1019.5,285.9,-1016.6,277.7,-1016.5,276.3,-1017.9,274.6],[-1028.7,280.7,-1030.4,280.8,-1031.7,282,-1034,289.7,-1034,291.1,-1032.5,292.8,-1025.7,294.7,-1024.5,294.7,-1022.8,293.2,-1020.6,285.7,-1020.7,284.2,-1022.2,282.6],[-924.9,141.4,-925.6,143,-925.1,144.7,-919,150.3,-917.6,150.8,-915.6,150,-909.3,143.2,-908.8,141.8,-909.5,139.8,-915.3,134.5,-916.7,133.9,-918.6,134.6],[-919,146.8,-919.7,148.4,-919.2,150.1,-913.5,155.5,-911.8,156,-910.1,155.3,-903.7,148.5,-903.2,146.8,-903.8,145.2,-909.2,140.1,-911,139.4,-912.7,140],[-913.4,152.1,-914.1,153.6,-913.6,155.3,-907.9,161.1,-906.5,161.7,-904.4,161,-897.9,154.3,-897.3,152.9,-898,150.9,-903.5,145.4,-904.9,144.9,-906.8,145.5],[-907.5,157.6,-908.2,159.1,-907.8,160.8,-902.4,166.2,-900.7,166.8,-898.9,166.1,-892.4,159.5,-891.8,157.8,-892.4,156.2,-897.5,151.1,-899.3,150.4,-901,151],[-921.1,156.7,-920.5,155.2,-921,153.5,-927.4,147.5,-928.8,147,-930.8,147.8,-937.2,154.6,-937.7,156,-936.9,158,-930.8,163.7,-929.4,164.2,-927.5,163.6],[-915.8,161.8,-915.1,160.3,-915.6,158.6,-921.1,153.4,-922.7,152.8,-924.5,153.6,-930.9,160.4,-931.4,162,-930.8,163.7,-925.6,168.6,-923.8,169.2,-922.2,168.6],[-909.9,167.7,-909.2,166.1,-909.7,164.4,-915.6,158.6,-917,158,-919,158.7,-925.6,165.3,-926.1,166.7,-925.4,168.8,-919.8,174.3,-918.4,174.9,-916.5,174.3],[-881.6,182.9,-882.3,184.7,-881.6,186.3,-865,201.2,-863.5,201.3,-862.4,200.7,-855.6,193,-855.6,191.5,-856.1,190.3,-872.7,175.5,-874,175.4,-875.3,176],[-881.4,203.7,-877,198.8,-876.8,196.6,-883.6,190,-884.7,189.5,-886,189.6,-891.2,194.9,-891.7,196.1,-891.6,197.3,-884.6,204.1,-882.9,204.4],[-864.9,197.9,-865.5,199.5,-865,201.1,-858.9,206.7,-857.5,207.3,-855.5,206.5,-849.2,199.6,-848.7,198.1,-849.5,196.1,-855.3,190.9,-856.7,190.4,-858.6,191],[-862.3,213.1,-861.6,211.5,-862.1,209.9,-868.6,203.9,-870,203.4,-872,204.2,-878.3,211.1,-878.8,212.5,-878,214.5,-871.8,220.1,-870.4,220.6,-868.5,220],[-1038.8,395.7,-1037.1,395.9,-1035.6,395,-1031.4,387.5,-1031.1,386.1,-1032.3,384.2,-1038.7,380.7,-1040.1,380.4,-1042,381.5,-1046,388.8,-1046.3,390.2,-1045.2,392.1],[-1048.4,412.6,-1046.7,412.9,-1045.2,412,-1040.9,404.4,-1040.8,402.9,-1042,401.1,-1050.2,396.6,-1051.7,396.4,-1053.4,397.7,-1057.5,405,-1057.6,406.5,-1056.5,408.1],[-1028.9,399.8,-1030.8,399.6,-1032.2,400.6,-1036.8,408.9,-1037,410.4,-1035.7,412.2,-1027.5,416.7,-1026,416.8,-1024.3,415.6,-1019.8,407.4,-1019.6,405.9,-1020.7,404.3],[-886.3,259.2,-884.4,259.6,-882.9,258.7,-870.7,241,-870.6,239.7,-871.3,238.4,-877.3,234.3,-878.8,234.3,-880.1,235.1,-892.3,252.8,-892.4,254,-891.7,255.4],[-894.7,270.5,-893,270.8,-891.4,270,-886.7,262.7,-886.4,261.2,-887.5,259.4,-895.4,254.3,-896.8,254.1,-898.7,255.2,-903.2,262.2,-903.5,263.7,-902.5,265.4],[-923.3,324.4,-922.4,324.5,-921.8,324,-912.5,306.2,-912.5,305.4,-913.1,304.8,-914.5,305.2,-923.7,323],[-911.3,301.3,-910.4,301.5,-909.8,301,-901.4,284.9,-901.9,283.6,-902.7,283.5,-903.4,284,-911.7,300],[-928.7,333.5,-927,333.7,-925.5,332.8,-921.4,325,-921.3,323.5,-922.6,321.8,-930.9,317.5,-932.4,317.4,-934.1,318.7,-937.9,326,-938.1,327.5,-936.9,329.2],[-937,350,-935.3,350.2,-933.8,349.3,-929.4,340.1,-929.7,338.9,-930.5,338,-937.3,334.8,-938.5,335.1,-939.5,335.9,-943.8,344.9,-942.8,346.9],[-946.9,369.1,-945.3,369.3,-943.8,368.4,-938.8,358.3,-939.1,357.1,-940,356.1,-946.8,352.9,-948,353.3,-948.9,354.1,-953.7,364,-952.8,366],[-970.2,409.9,-968.5,410.1,-967,409.2,-961.2,397.8,-961.6,396.6,-962.4,395.7,-970.9,391.5,-972.1,391.8,-973.1,392.7,-978.7,403.8,-978.4,405.1,-977.5,406],[-973.9,420.4,-972.2,420.6,-970.7,419.7,-966.4,411.5,-966.2,410,-967.5,408.3,-975.7,403.9,-977.2,403.8,-979,405,-983.1,412.8,-983.3,414.3,-982.1,416],[-981.4,434.5,-979.7,434.7,-978.2,433.8,-974.2,426.3,-973.9,424.8,-975.1,422.9,-981.5,419.5,-983,419.2,-984.9,420.4,-988.8,427.7,-989,429.1,-987.9,431],[-894.5,297.5,-896.2,297.3,-897.7,298.2,-901.9,306.2,-902.2,307.7,-901,309.6,-893.6,313.4,-892.2,313.6,-890.3,312.5,-886.2,304.7,-886,303.2,-887.1,301.3],[-901.2,310.4,-903.1,310.2,-904.5,311.3,-907.3,316.6,-907.2,318.8,-906.2,319.8,-896.1,325.1,-893.9,324.9,-893,324.1,-890.2,318.7,-890.3,316.5,-891.3,315.5],[-909.4,328.7,-911.1,328.4,-912.5,329.4,-916.6,337.1,-916.8,338.6,-915.5,340.4,-907.2,344.7,-905.7,344.8,-904,343.5,-900.1,336.1,-900,334.6,-901.1,333],[-910.6,340.4,-915.6,337.9,-916.8,337.8,-918,338.4,-922.9,347.4,-923,348.9,-922.5,350,-916.8,353.2,-915.5,353.2,-914.4,352.7,-909.4,343.4,-909.5,341.7],[-919.9,348,-921.6,347.8,-923.1,348.7,-927.4,356.9,-927.5,358.4,-926.2,360.1,-917.9,364.4,-916.4,364.6,-914.7,363.3,-910.6,355.4,-910.5,353.9,-911.6,352.3],[-921.2,358.6,-925.3,356.5,-926.5,356.5,-927.7,357,-931.3,363.6,-931.3,364.9,-930.8,366,-925.9,368.7,-924.7,368.7,-923.5,368.2,-920,361.6,-920.1,359.8],[-930.6,367.8,-932.3,367.6,-933.8,368.5,-939.2,379.2,-939,380.5,-938.3,381.5,-932.4,384.3,-931.2,384.1,-930,383.2,-924.7,372.6,-924.9,371.4,-925.7,370.4],[-951.9,408,-953.8,407.9,-955.2,408.9,-964.1,425.8,-963.9,427.3,-963.1,428.3,-956.7,431.6,-955.2,431.5,-954,430.5,-945.2,413.7,-945.4,412.2,-946.1,411.2],[-961.1,425.8,-963,425.6,-964.4,426.7,-968.9,435.1,-969,436.6,-967.8,438.3,-959.5,442.7,-958,442.9,-956.3,441.6,-951.9,433.3,-951.8,431.8,-952.9,430.2],[-886.8,283.5,-888.5,283.3,-890,284.2,-894.2,291.8,-894.4,293.3,-893.1,295.1,-884.9,299.5,-883.4,299.7,-881.7,298.5,-877.7,291.2,-877.5,289.7,-878.6,288],[-881.4,275.8,-883,275.4,-884.6,276.2,-889.6,284,-889.9,285.5,-888.8,287.3,-880.9,292.4,-879.4,292.6,-877.6,291.5,-872.8,284.1,-872.6,282.6,-873.5,280.8],[-873.1,270.5,-876.6,268.3,-877.6,268.4,-882.8,276.3,-882.7,277.3,-879,279.8,-878,279.7,-872.8,271.8],[-832.7,208.7,-834.3,208.2,-835.9,208.9,-841.3,215.8,-841.7,217.2,-840.8,219.2,-833.4,224.9,-831.9,225.3,-830,224.3,-824.9,217.7,-824.5,216.3,-825.3,214.5],[-827.8,202.4,-829.4,201.9,-831,202.5,-836.1,209,-836.5,210.4,-835.5,212.4,-828.1,218.1,-826.7,218.5,-824.7,217.5,-820,211.4,-819.6,210,-820.4,208.1],[-823.8,196.9,-825.5,196.5,-827.1,197.2,-831.1,202.8,-831.4,204.5,-830.6,206.1,-823,211.5,-821.1,211.9,-819.5,210.9,-815.7,205.6,-815.4,203.8,-816.2,202.3],[-819.8,188.5,-821.4,188.3,-822.9,189.1,-827.5,197.5,-827.6,199,-826.4,200.7,-818.2,205.2,-816.7,205.3,-814.9,204,-810.6,196.1,-810.5,194.6,-811.6,192.9],[-884.8,298.4,-885.2,300,-884.6,301.4,-880.4,304.5,-879.1,304.8,-877.1,303.9,-874,299.4,-873.7,298.1,-874.6,296.1,-878.5,293.4,-879.8,293.1,-881.6,293.8],[-860.9,323.2,-860.5,321.6,-861.3,320,-870.8,313.5,-872.1,313.4,-873.3,313.9,-876,317.9,-876,319.4,-875.2,320.7,-865.8,327,-864.5,327.1,-863.4,326.6],[-856.1,318,-856.7,319.6,-856.1,321.2,-845.5,329.9,-844.2,330,-843.1,329.4,-838.4,323.6,-838.4,322.4,-839.1,321,-849.5,312.6,-850.8,312.5,-851.9,313],[-844.1,320.9,-844.6,322.6,-844,324.2,-839.6,327.6,-838.4,328,-836.3,327.2,-832.8,322.6,-832.4,321.4,-833.2,319.4,-837.4,316.1,-838.6,315.7,-840.5,316.4],[-880.3,301.8,-880.7,303.5,-879.9,305.1,-874.9,308.4,-873.7,308.7,-871.7,307.8,-868.3,302.8,-868,301.5,-869,299.5,-873.8,296.3,-875.1,296,-876.9,296.8],[-875.7,296.7,-876,298.3,-875.2,299.9,-868.6,303.5,-867.3,303.3,-866.4,302.5,-863.5,297.1,-863.8,295.9,-864.6,294.9,-871,291.5,-873,292.3],[-870.6,316.8,-870,315.2,-870.6,313.5,-874.8,309.9,-876.5,309.5,-878.3,310.4,-883.2,316.3,-883.6,318,-882.9,319.6,-878.9,322.9,-877.1,323.4,-875.5,322.7],[-840.2,329.4,-840.7,331.3,-839.8,332.8,-828.3,340.8,-826.8,340.7,-825.8,340,-821.4,333.5,-821.5,332,-822.2,331,-833.7,323,-834.9,323,-836,323.6],[-995.1,363.9,-995.2,365.9,-994,367.2,-979,374.1,-977.6,373.7,-976.7,372.8,-973.1,364.8,-973.4,363.6,-974.4,362.5,-989.4,355.6,-990.6,355.8,-991.6,356.6],[-980.6,371.4,-980.8,373.1,-979.9,374.6,-969.4,379.9,-968.2,379.8,-967.1,379.1,-964.8,374.6,-965,373.1,-965.9,372,-976.2,366.8,-977.4,366.9,-978.5,367.6],[-967.6,389.6,-967.6,387.9,-968.6,386.5,-976.5,383.5,-977.7,383.9,-978.5,384.9,-980.9,391.3,-980.5,392.5,-979.5,393.4,-971.9,396.2,-970,395.1],[-969.2,377.4,-969.5,379.1,-968.6,380.6,-961.8,384.4,-960.4,384.7,-958.4,383.5,-955.3,377.9,-955.1,376.7,-956.3,374.7,-962.9,371.1,-964.3,370.8,-966.2,371.9],[-963.6,372.6,-963.8,374.3,-962.8,375.8,-955.6,379.1,-954.4,378.7,-953.5,377.8,-950.8,371.8,-951.1,370.5,-952,369.6,-959.1,366.5,-961,367.5],[-940.6,392.9,-942.2,392.5,-943.8,393.3,-947,398.4,-947.3,399.6,-946.3,401.6,-941,405,-939.8,405.2,-937.8,404.2,-934.7,399.3,-934.4,398.1,-935.4,396.1],[-1066.9,466.3,-1068.6,466.3,-1070,467.3,-1072.5,473.2,-1072.5,474.5,-1071.2,476.3,-1065.4,478.6,-1064.1,478.7,-1062.3,477.4,-1060,471.7,-1059.9,470.4,-1061.3,468.7],[-1077.8,464.7,-1075.9,464.5,-1074.7,463.3,-1072.5,456.9,-1072.8,454.9,-1073.9,453.9,-1083.7,450.6,-1085.8,450.8,-1086.8,452,-1089,458.1,-1088.7,460.3,-1087.6,461.3],[-1059.3,455.2,-1061.3,455.2,-1062.6,456.4,-1065.2,463.4,-1065,465.3,-1063.7,466.5,-1053.4,470.5,-1051.2,470.3,-1050.1,469.2,-1047.5,462.5,-1047.7,460.3,-1049,459.2],[-1072.1,457.2,-1070.4,457.3,-1069,456.2,-1066.2,449.4,-1066.2,447.9,-1067.7,446.3,-1074.6,443.6,-1076.1,443.6,-1077.7,445.1,-1080.2,451.4,-1080.2,452.9,-1078.9,454.5],[-1070.1,450.1,-1068.1,450,-1066.9,448.8,-1063.2,439.4,-1063.3,437.7,-1064.7,436.3,-1075.2,432.2,-1077,432.3,-1078.3,433.5,-1081.9,442.7,-1081.8,444.7,-1080.6,445.9],[-1048.4,444.3,-1050.1,444,-1051.6,444.8,-1055.1,450.7,-1055.2,452.5,-1054,454,-1046.1,458.6,-1044.4,458.7,-1042.9,457.7,-1039.7,452.2,-1039.5,450.3,-1040.5,448.8],[-1052.9,440.4,-1054.6,440.3,-1055.9,441.1,-1058.7,447.3,-1058.5,448.5,-1057.7,449.5,-1053.3,451.4,-1052.1,451.1,-1051.1,450.3,-1048.4,444.3,-1049.3,442.3],[-1063.4,440.7,-1061.5,440.9,-1060.1,439.8,-1055.9,431.9,-1055.8,430.2,-1056.9,428.8,-1066.9,423.5,-1068.8,423.3,-1070.2,424.4,-1074.3,432.1,-1074.5,434.1,-1073.4,435.5],[-1056.5,429.8,-1054.6,429.3,-1053.6,427.8,-1052.5,420.2,-1053.1,418.4,-1054.6,417.5,-1065.6,415.9,-1067.7,416.5,-1068.4,417.8,-1069.6,425.2,-1068.9,427.3,-1067.5,428.1],[-1045.5,425.7,-1047.2,425.4,-1048.7,426.3,-1051.9,431.9,-1051.9,433.9,-1050.8,435.2,-1041,440.5,-1038.9,440.7,-1037.7,439.7,-1034.8,434.5,-1034.7,432.3,-1035.8,431.1],[-1039.1,423.6,-1040.8,423.3,-1042.3,424.2,-1044.7,428.6,-1044.7,430.4,-1043.7,431.8,-1037.4,435.1,-1035.5,435.3,-1034,434,-1031.9,430,-1031.8,428.3,-1032.8,426.9],[-1051.1,417.2,-1049.1,417.1,-1047.9,415.8,-1045.9,410.1,-1046.4,407.9,-1047.6,407,-1058.3,403.4,-1060.5,403.8,-1061.3,404.8,-1063.2,410.6,-1062.8,412.8,-1061.6,413.6],[-1039.4,414.2,-1041.1,414,-1042.6,415,-1045.1,420.2,-1045.1,421.9,-1043.8,423.4,-1037.3,426.5,-1035.6,426.5,-1034.1,425.2,-1031.8,420.5,-1031.8,418.7,-1032.9,417.3],[-1035.3,408,-1037,407.8,-1038.4,408.8,-1041.2,415.3,-1040.9,416.5,-1040,417.4,-1034.7,419.6,-1033.4,419.2,-1032.6,418.3,-1029.9,412,-1030.9,410.1],[-881.4,349.7,-879.7,349.9,-878.3,349,-875.7,343.8,-875.5,342.6,-876.7,340.7,-882,338.1,-883.2,337.9,-885.1,339.2,-887.5,344.1,-887.7,345.3,-886.7,347.1],[-869.1,358.5,-870.7,358.3,-872.2,359.1,-874.6,363.4,-874.8,364.9,-873.5,366.7,-868.2,369.5,-866.7,369.7,-865,368.4,-862.9,364.5,-862.7,363,-863.8,361.4],[-888.5,370.5,-886.9,370.8,-885.5,370.2,-883.1,366.4,-882.9,364.9,-884.1,363.1,-888.6,360.4,-890.1,360.2,-891.8,361.2,-893.9,364.6,-894.1,366.1,-893,367.8],[-889.9,374.3,-888,374.3,-886.7,373.2,-884.8,369,-885.3,366.8,-896.5,361.4,-897.8,361.3,-898.9,361.8,-901.4,366.5,-901.5,367.8,-901,368.9],[-894.6,382.9,-892.7,383,-891.3,381.9,-887.9,375.2,-888,373.2,-889.1,371.9,-899.1,366.9,-901.2,366.9,-902.4,367.9,-905.7,374.4,-905.7,376.6,-904.6,377.9],[-897.4,388,-895.7,388.2,-894.3,387.3,-891.7,382.4,-891.9,380.4,-892.9,379.4,-902.8,374.3,-905.2,374.3,-906.1,375.2,-908.4,379.6,-908.3,381.9,-907.3,382.9],[-884.5,389.5,-886.2,389.3,-887.7,390.2,-891.4,397.2,-891.5,399,-890.4,400.4,-882.2,404.7,-880.3,404.9,-878.8,403.7,-875.3,397,-875.2,395.3,-876.3,393.9],[-901.5,394.8,-899.8,395.2,-898.3,394.4,-895.8,390.7,-895.6,388.7,-896.5,387.4,-903.5,382.9,-905.6,382.6,-906.9,383.4,-909.1,386.9,-909.4,389,-908.5,390.3],[-911.6,433.6,-913.5,433.4,-914.9,434.5,-919,441.9,-919.1,443.7,-917.9,445.2,-907.9,450.6,-906.2,450.7,-904.8,449.6,-900.8,442.4,-900.6,440.4,-901.7,439],[-926.2,440.1,-924.5,440.4,-922.9,439.6,-919.7,434.3,-919.6,432.6,-920.5,431.1,-927.2,427.1,-929.1,426.8,-930.7,427.9,-933.6,432.8,-933.8,434.6,-932.8,436],[-914,442.7,-915.9,442.5,-917.3,443.5,-923.2,453.7,-923.5,455.2,-922.4,457.1,-914.8,461.5,-913.4,461.8,-911.3,460.5,-905.6,450.5,-905.3,449.1,-906.4,447.1],[-933,451.2,-931.4,451.6,-929.8,450.8,-925.2,444,-925,442.3,-926.1,440.6,-935.5,434.4,-937.3,434.2,-938.8,435.1,-943,441.6,-943.4,443.5,-942.5,445],[-1094.6,378.7,-1096.3,378.4,-1097.8,379.3,-1101.5,385.7,-1101.7,387.5,-1100.7,388.9,-1092.3,393.7,-1090.4,394,-1088.8,392.8,-1085.4,386.7,-1085.2,385,-1086.2,383.5],[-1114.9,386.9,-1113.2,387,-1111.7,386,-1109.4,381.2,-1109.7,379.2,-1110.8,378.2,-1120.3,373.7,-1122.6,373.9,-1123.5,374.8,-1125.5,379.2,-1125.3,381.4,-1124.2,382.4],[-1092.9,369.9,-1094.6,369.5,-1096.1,370.4,-1100.9,378.8,-1100.6,380.1,-1099.8,381.1,-1093.3,384.6,-1092.1,384.3,-1091.1,383.5,-1086.5,375.2,-1087.4,373.2],[-1109.1,383.1,-1107.4,383,-1106.1,381.8,-1103.5,372.7,-1103.6,371.2,-1105.2,369.7,-1114.4,367.1,-1115.9,367.3,-1117.4,368.9,-1119.8,377.6,-1119.7,379.1,-1118.2,380.5],[-1107.4,370.5,-1105.5,370.1,-1104.5,368.8,-1102.9,361.5,-1103.4,359.6,-1104.9,358.7,-1115.7,356.3,-1117.8,356.8,-1118.7,358.1,-1120.2,365.1,-1119.7,367.2,-1118.3,368.1],[-1065.7,264.2,-1064,264.2,-1062.7,263.1,-1059.4,253.9,-1059.9,252.7,-1060.8,251.9,-1067.9,249.5,-1069.1,249.9,-1069.9,250.9,-1073.1,259.9,-1071.9,261.8],[-1048.6,246.8,-1050.3,246.6,-1051.8,247.5,-1055.7,254.7,-1055.9,256.2,-1054.6,258,-1047.7,261.7,-1046.2,261.9,-1044.4,260.6,-1040.7,253.8,-1040.5,252.3,-1041.6,250.6],[-1065.1,248.2,-1063.5,248.8,-1061.8,248.3,-1057.4,243.5,-1056.8,242.2,-1057.4,240,-1061.7,236.2,-1062.8,235.7,-1065,236.3,-1069.3,241.2,-1069.8,242.3,-1069.3,244.3],[-1039.6,236.8,-1041.3,236.6,-1042.7,237.5,-1045.7,243.4,-1045.7,245.2,-1044.5,246.6,-1036.8,250.4,-1035,250.4,-1033.7,249.4,-1030.9,243.9,-1030.8,241.9,-1031.9,240.6],[-1056.2,228.1,-1054.5,227.9,-1053.3,226.7,-1051.7,220.7,-1051.9,219.2,-1053.6,217.8,-1060.9,216,-1062.4,216.2,-1063.8,217.8,-1065.2,223.4,-1064.9,224.9,-1063.5,226.3],[-1096.1,348.5,-1097.7,348.4,-1099.1,349.5,-1101.5,355.7,-1101.5,357.2,-1100,358.8,-1092.7,361.6,-1091.2,361.6,-1089.6,360.1,-1087.4,354.3,-1087.4,352.8,-1088.7,351.3],[-1106.5,360,-1104.6,359.5,-1103.7,358.1,-1102.6,351.1,-1103.2,349.2,-1104.7,348.4,-1115.7,346.7,-1117.8,347.3,-1118.6,348.6,-1119.6,355.4,-1119,357.5,-1117.5,358.3],[-1094.5,344.3,-1096.2,344.2,-1097.7,345.2,-1099.5,349,-1099.4,350.8,-1098.1,352.2,-1092.6,354.7,-1090.9,354.7,-1089.5,353.5,-1088,350,-1087.9,348.1,-1089.1,346.8],[-1089.4,342.7,-1091.1,342.7,-1092.4,343.8,-1093.9,347.7,-1093.8,349.4,-1092.4,350.8,-1086.1,353.1,-1084.3,353,-1083.1,351.8,-1081.7,348.3,-1081.8,346.4,-1083,345.1],[-1091.1,332.3,-1093,332.3,-1094.3,333.5,-1097.5,341.3,-1097.4,343,-1096,344.4,-1085.5,348.6,-1083.8,348.5,-1082.5,347.4,-1079.4,339.8,-1079.4,337.8,-1080.6,336.5],[-1084.4,325.6,-1086.1,325.4,-1087.5,326.4,-1091.1,334.2,-1091.2,335.7,-1089.8,337.4,-1081.8,341.1,-1080.3,341.1,-1078.6,339.7,-1075.3,332.4,-1075.2,330.9,-1076.4,329.3],[-1099.1,328.9,-1097.4,329,-1096,328,-1093.4,322.3,-1093.3,321.1,-1094.6,319.3,-1099.6,317.1,-1100.9,317,-1102.7,318.3,-1105.1,323.8,-1105.2,325,-1104.1,326.7],[-1105.5,325.7,-1103.8,325.7,-1102.4,324.7,-1099.2,317.1,-1099.1,315.7,-1100.4,313.9,-1106.8,311.2,-1108.1,311.2,-1109.9,312.5,-1112.9,319.8,-1113.1,321.3,-1111.7,323.1],[-1083.6,314.1,-1085.2,313.9,-1086.7,314.9,-1091,324.3,-1090.9,325.5,-1090.1,326.6,-1085.6,328.7,-1084.1,328.4,-1083,327.4,-1078.9,318.3,-1079,317,-1079.7,316],[-1079.4,315.2,-1081.1,315.1,-1082.6,316.1,-1085.7,323.5,-1085.4,324.7,-1084.5,325.6,-1079.1,327.8,-1077.9,327.4,-1077,326.5,-1074,319.3,-1075,317.3],[-1085.6,298.9,-1083.7,299.1,-1082.3,298.1,-1079.5,293.5,-1079.6,291.5,-1080.6,290.4,-1090.1,284.7,-1092.5,284.6,-1093.5,285.4,-1096.2,289.8,-1096.2,292.1,-1095.2,293.2],[-1070.9,293.5,-1072.8,293.3,-1074.2,294.4,-1077,299.5,-1076.8,301.8,-1075.8,302.8,-1065.8,308.1,-1063.6,307.9,-1062.6,307.1,-1059.9,301.9,-1060,299.7,-1061.1,298.6],[-1080,290.7,-1078.3,290.9,-1076.8,290,-1072.5,281.6,-1072.2,280.2,-1073.4,278.3,-1080.9,274.5,-1082.4,274.2,-1084.3,275.4,-1088.4,283.6,-1088.7,285,-1087.5,286.9],[-1065.5,283.9,-1067.4,283.9,-1068.8,285,-1071.8,291.6,-1071.7,293.6,-1070.5,294.8,-1060.4,299.4,-1058.2,299.4,-1057.1,298.4,-1054.1,292,-1054.2,289.8,-1055.4,288.6],[-1079.3,280.1,-1077.6,280.3,-1076.1,279.3,-1073.8,274.6,-1073.9,272.6,-1074.9,271.5,-1083.1,267.6,-1085.3,267.6,-1086.4,268.6,-1088.5,272.9,-1088.4,275.1,-1087.4,276.2],[-1059.6,271.3,-1061.3,271.1,-1062.8,271.9,-1065.5,276.8,-1065.5,278.8,-1064.5,279.9,-1056.4,284.4,-1054.2,284.5,-1053.1,283.5,-1050.6,279.1,-1050.5,276.9,-1051.5,275.8],[-1070,271.8,-1068,271.9,-1066.7,270.8,-1064.1,265.3,-1064.3,263.1,-1065.4,262.1,-1075.6,257.3,-1077.8,257.5,-1078.7,258.4,-1081.3,263.9,-1081.1,266.1,-1080,267.1],[-1057,263.7,-1058.7,263.6,-1060.2,264.5,-1063.3,271.1,-1063.3,272.9,-1062.2,274.2,-1053.8,278.2,-1051.8,278.3,-1050.4,277,-1047.5,270.8,-1047.5,269,-1048.6,267.7],[-1042.6,243.3,-1044.3,243.2,-1045.7,244.3,-1047.7,249.2,-1047.6,250.9,-1046.3,252.3,-1039.2,255.1,-1037.5,255,-1036.2,253.8,-1034.4,249.4,-1034.4,247.4,-1035.6,246.1],[-1060.5,238.3,-1058.8,238.4,-1057.4,237.4,-1055.7,233.4,-1055.8,231.7,-1057.1,230.3,-1063,227.8,-1064.7,227.9,-1066,229.1,-1067.5,232.6,-1067.5,234.6,-1066.4,235.9],[-1032.3,210.3,-1034.2,209.9,-1035.7,210.9,-1038.9,216,-1039,218.2,-1038.1,219.3,-1028.6,225.4,-1026.4,225.5,-1025.4,224.7,-1022,219.6,-1022,217.4,-1022.9,216.3],[-1048.9,217.4,-1047.3,217.1,-1046.2,215.7,-1045.5,210.9,-1046,209.2,-1047.5,208.3,-1054.2,207.3,-1056.1,207.8,-1057.1,209.5,-1057.7,213.8,-1057.2,215.5,-1055.7,216.5],[-1050.2,212,-1048.5,211.7,-1047.3,210.4,-1046.2,205.2,-1046.4,204,-1048,202.5,-1053.4,201.4,-1054.7,201.6,-1056.2,203.2,-1057.2,208.2,-1057,209.4,-1055.6,210.8],[-1034.7,197.3,-1036.4,197.1,-1037.9,198,-1040.5,203,-1040.7,204.5,-1039.4,206.3,-1033.5,209.3,-1032,209.4,-1030.3,208.1,-1027.9,203.5,-1027.7,202,-1028.9,200.4],[-1054.1,205,-1052.4,205.2,-1050.9,204.3,-1047.4,197.7,-1047.4,196,-1048.4,194.6,-1057.6,189.8,-1059.6,189.6,-1061.1,190.9,-1064.3,197.1,-1064.3,198.8,-1063.3,200.2],[-1030,187.7,-1031.9,187.2,-1033.4,188.1,-1036,191.9,-1036,194.1,-1025.9,201.6,-1024.7,201.9,-1023.5,201.6,-1020.2,197.4,-1019.8,196.2,-1020.1,195],[-1047.8,196.7,-1045.9,197,-1044.4,196,-1040.9,190.3,-1040.8,188.3,-1041.9,187,-1051.4,181.2,-1053.5,181,-1054.7,181.9,-1058.1,187.4,-1058.4,189.6,-1057.3,190.9],[-1041,166.1,-1042.7,167,-1043.3,168.7,-1042.3,179.7,-1041.6,181.2,-1039.5,182,-1028.5,181,-1026.9,180.3,-1026.2,178.3,-1027.1,167.4,-1027.9,165.9,-1029.7,165.1],[-1093.6,220,-1093.9,221.7,-1093.1,223.2,-1086.8,226.5,-1085.6,226.3,-1084.6,225.5,-1081.8,220,-1082,218.8,-1082.9,217.8,-1089,214.6,-1091,215.5],[-1095.6,224.9,-1095.9,226.5,-1095,228.1,-1086.1,232.8,-1084.9,232.6,-1083.8,231.9,-1081,226.4,-1081.2,225.2,-1082.1,224,-1090.8,219.4,-1092.1,219.6,-1093.1,220.4],[-1088.5,223.1,-1088.7,224.7,-1087.7,226.2,-1083.4,228.4,-1081.9,228.5,-1080.2,227.2,-1077.9,222.5,-1077.8,220.9,-1079.1,219.2,-1083.1,217.3,-1084.6,217.2,-1086.2,218.4],[-1084,224.7,-1084.2,226.3,-1083.5,227.7,-1079.3,229.8,-1078,229.9,-1076.2,228.7,-1074.2,224.8,-1074.1,223.5,-1075.3,221.6,-1079,219.8,-1080.3,219.7,-1082,220.7],[-1080.4,226.7,-1080.6,228.4,-1079.9,229.7,-1074.5,232.2,-1072.6,231.3,-1070.5,226.6,-1070.8,225.4,-1071.7,224.5,-1076.6,222.3,-1078.6,223.3],[-1083.2,230.8,-1083.5,232.4,-1082.9,233.8,-1077.1,237.1,-1075.8,236.8,-1074.8,236,-1072.3,231.2,-1072.5,230,-1073.3,229,-1078.8,226.1,-1080.8,226.9],[-1078.8,233.4,-1079.1,235.1,-1078.2,236.6,-1074.3,239,-1072.8,239.2,-1071,238,-1068.2,233.2,-1068,231.7,-1069.2,229.9,-1072.8,227.8,-1074.3,227.6,-1076,228.6],[-1073.6,245.2,-1073.4,243.5,-1074.3,242,-1081.1,238.4,-1082.6,238.1,-1084.5,239.2,-1087.5,245,-1087.7,246.3,-1086.6,248.2,-1080,251.7,-1078.5,252,-1076.6,250.8],[-1078.5,252.4,-1078.3,250.7,-1079.2,249.2,-1085.1,246.2,-1086.8,246.1,-1088.3,247.4,-1092.5,255.6,-1092.6,257.4,-1091.5,258.8,-1086.1,261.6,-1084.1,261.7,-1082.8,260.6],[-1075.3,237.8,-1075.7,239.5,-1074.9,241,-1069.7,244.4,-1068.2,244.7,-1066.4,243.5,-1063.1,238.3,-1062.8,236.8,-1063.9,235,-1068.7,231.9,-1070.2,231.7,-1072,232.6],[-1064.6,244.5,-1065.2,246.1,-1064.7,247.5,-1061.7,250.2,-1060.2,250.7,-1058.3,249.8,-1054.8,245.7,-1054.4,244.3,-1055.1,242.4,-1057.8,240.1,-1059.3,239.7,-1061.1,240.4],[-1136,325.1,-1134.1,324.9,-1132.9,323.7,-1130.1,315.4,-1130.3,313.6,-1131.8,312.3,-1142.5,308.8,-1144.3,309,-1145.5,310.3,-1148.2,318.4,-1148,320.3,-1146.7,321.5],[-1126.7,316.8,-1128.4,316.8,-1129.8,317.9,-1131.9,323.4,-1131.6,325.3,-1130.5,326.4,-1121.1,330,-1118.9,329.8,-1117.9,328.7,-1115.9,323.6,-1116.1,321.4,-1117.2,320.4],[-1124.2,293.1,-1122.2,293,-1121,291.8,-1118.4,285,-1118.7,283,-1120,281.9,-1130.4,278,-1132.5,278.2,-1133.6,279.3,-1136.1,286,-1135.9,288.1,-1134.6,289.2],[-1120.1,283.3,-1118.4,283.4,-1117,282.3,-1114.4,275.8,-1114.5,274.1,-1115.9,272.7,-1123.5,269.7,-1125.3,269.8,-1126.6,271,-1129,277,-1129,279,-1127.8,280.3],[-1134.1,336.7,-1134.6,335,-1136,334.1,-1140.8,333.8,-1142.6,334.6,-1143.3,336,-1143.7,343.8,-1142.8,345.8,-1141.5,346.5,-1137.2,346.7,-1135.2,345.9,-1134.5,344.5],[-1127.6,322.7,-1129.6,322.6,-1130.9,323.7,-1133.4,329,-1133.2,330.9,-1132.1,331.9,-1121.9,336.8,-1119.7,336.6,-1118.8,335.7,-1116.4,330.7,-1116.6,328.5,-1117.6,327.5],[-1142.5,332.3,-1140.8,332.1,-1139.6,330.9,-1137.4,323.1,-1137.5,321.7,-1139,320.1,-1145.5,318.3,-1146.8,318.4,-1148.4,320,-1150.4,327.5,-1150.4,328.9,-1148.8,330.5],[-1123.9,309.9,-1125.6,309.7,-1127.1,310.7,-1129.8,316.6,-1129.8,318.1,-1128.4,319.8,-1121.6,322.9,-1120.1,322.9,-1118.4,321.5,-1116,316,-1115.9,314.5,-1117.1,312.9],[-1114.2,298.1,-1116.2,298.1,-1117.5,299.2,-1119.8,304.2,-1119.5,306.1,-1118.4,307.1,-1108.3,311.8,-1105.9,311.6,-1105,310.7,-1102.8,306,-1103.1,303.8,-1104.2,302.8],[-1112.1,289.9,-1114,290,-1115.3,291.2,-1117.9,297.8,-1117.6,299.7,-1116.4,300.9,-1106,304.9,-1103.9,304.8,-1102.8,303.7,-1100.3,297.3,-1100.5,295.1,-1101.7,294],[-1117.3,274.2,-1115.6,274.4,-1114.1,273.5,-1110.8,267.3,-1110.5,265.9,-1111.6,264,-1117.2,261,-1118.5,260.9,-1120.4,262,-1123.6,268.1,-1123.8,269.4,-1122.7,271.3],[-1122.9,270.9,-1121.2,271.1,-1119.7,270.2,-1116.7,264.7,-1116.5,263.2,-1117.8,261.4,-1123.5,258.4,-1125,258.2,-1126.7,259.5,-1129.5,264.6,-1129.7,266.1,-1128.6,267.8],[-1102.6,263,-1104.3,262.8,-1105.8,263.8,-1107.8,267.9,-1107.9,269.7,-1106.8,271.1,-1100.5,274.1,-1098.6,274.2,-1097.1,272.9,-1095.3,269.2,-1095.3,267.4,-1096.4,266],[-1100.6,257.7,-1102.5,257.6,-1103.9,258.6,-1106.4,263.9,-1106.2,265.8,-1105.1,266.8,-1095.1,271.8,-1092.7,271.7,-1091.8,270.8,-1089.4,265.8,-1089.5,263.6,-1090.6,262.6],[-1109.9,260.5,-1108.2,260.3,-1107,259,-1105.8,253.1,-1106.2,251.4,-1107.8,250.3,-1115.4,248.7,-1117.1,249.1,-1118.2,250.7,-1119.3,256.2,-1118.9,257.9,-1117.5,259],[-1108.8,254.9,-1107.1,254.7,-1105.8,253.5,-1104.5,248.8,-1104.8,247.1,-1106.1,246,-1112.6,244.1,-1114.6,244.4,-1115.8,245.9,-1116.9,250.2,-1116.6,251.9,-1115.3,253],[-1096.1,246.4,-1097.8,246.2,-1099.3,247.1,-1101.7,251.5,-1101.6,253.5,-1100.7,254.7,-1092.6,258.9,-1090.4,259,-1089.2,258,-1087.1,254,-1087.1,251.9,-1088,250.7],[-1093.7,241.4,-1095.4,241.2,-1096.9,242.1,-1099.4,247,-1099.3,249,-1098.3,250.1,-1090,254.3,-1087.9,254.3,-1086.7,253.3,-1084.5,248.9,-1084.4,246.7,-1085.4,245.5],[-1108.1,249.6,-1106.4,249.6,-1105.1,248.4,-1102.7,241.3,-1102.9,239.8,-1104.4,238.3,-1111.9,235.9,-1113.4,236.1,-1114.9,237.6,-1117,244.3,-1116.9,245.8,-1115.5,247.2],[-1110.3,236.1,-1108.6,236.2,-1107.2,235.2,-1105.4,231.3,-1105.4,229.6,-1106.7,228.1,-1112,225.7,-1113.7,225.7,-1115.2,227,-1116.8,230.5,-1116.7,232.3,-1115.6,233.6],[-1081.9,211,-1083.5,210.7,-1084.9,211.3,-1088.1,217,-1087.9,218.3,-1087.1,219.3,-1082.3,221.8,-1081.1,221.6,-1080.1,220.8,-1077.2,215.4,-1078.1,213.3],[-1086.3,208.4,-1088,208.2,-1089.4,208.9,-1092.5,215.2,-1092.2,216.4,-1091.4,217.3,-1086.1,219.9,-1084.9,219.6,-1083.9,218.7,-1081.1,212.8,-1082,210.8],[-1100.8,208.5,-1098.8,208.5,-1097.5,207.4,-1094,199.4,-1094.1,197.6,-1095.2,196.3,-1105.2,192,-1107.1,191.9,-1108.4,193.1,-1111.8,200.9,-1111.9,202.9,-1110.7,204.2],[-1079.1,202.3,-1080.8,202.1,-1082.3,203,-1084.7,207.8,-1084.7,209.5,-1083.5,211,-1077.1,214.1,-1075.4,214.2,-1074,213.1,-1071.8,208.7,-1071.7,206.8,-1072.8,205.4],[-1076.5,197.9,-1078.2,197.6,-1079.7,198.5,-1082.2,203,-1082.3,204.7,-1081.2,206.1,-1074.8,209.7,-1072.8,209.8,-1071.3,208.6,-1069.1,204.6,-1069,202.8,-1070,201.4],[-1100.1,198.9,-1098.5,199.1,-1096.9,198.2,-1093.7,192.5,-1093.4,191.1,-1094.5,189.1,-1099.5,186.4,-1100.7,186.2,-1102.7,187.3,-1105.8,193,-1106,194.3,-1105.1,196],[-1080.8,195.3,-1082.5,195.1,-1083.8,195.7,-1086.4,200.3,-1086.6,201.5,-1085.5,203.5,-1081.2,205.9,-1079.9,206.1,-1078,204.9,-1075.7,200.8,-1075.5,199.5,-1076.4,197.8],[-1093,201.1,-1091.3,201.2,-1089.9,200.2,-1086.9,193.8,-1086.7,192.4,-1087.9,190.5,-1094.3,187.6,-1095.5,187.5,-1097.4,188.7,-1100.3,195.1,-1100.5,196.4,-1099.2,198.2],[-1068.6,184.7,-1070.2,184.2,-1071.6,184.7,-1075.6,190.1,-1075.5,191.4,-1074.9,192.5,-1070.3,195.7,-1069,195.6,-1068,194.9,-1064.3,189.8,-1064.9,187.6],[-1092.9,184.9,-1091.2,185.1,-1089.8,184.2,-1086.7,178.1,-1086.6,176.4,-1087.7,175,-1095,171.3,-1097,171.1,-1098.4,172.2,-1101.2,177.9,-1101.4,179.8,-1100.3,181.2],[-1084.8,181.5,-1083.1,181.6,-1081.7,180.6,-1078,172.2,-1078.3,171,-1079.1,170,-1084.6,167.7,-1086,168.1,-1086.9,169,-1090.4,177.2,-1090.2,178.4,-1089.3,179.4],[-1069.5,171.9,-1071.2,171.7,-1072.7,172.5,-1076.8,179.7,-1077.1,181.1,-1076,183,-1069.4,186.8,-1068,187.1,-1066.1,186,-1062.1,179.1,-1061.8,177.6,-1062.9,175.7],[-1059.5,155.7,-1061.4,155.5,-1062.9,156.5,-1069,168.2,-1068.7,169.5,-1067.9,170.4,-1059.6,174.6,-1058.4,174.4,-1057.4,173.5,-1051.3,161.8,-1051.6,160.6,-1052.4,159.6],[-1077.5,155.3,-1075.9,155.7,-1074.3,155,-1070,148.9,-1069.5,147.5,-1070.4,145.5,-1075.6,141.8,-1076.8,141.5,-1078.9,142.4,-1083.1,148.5,-1083.4,149.7,-1082.5,151.7],[-1045.2,136.1,-1047.1,135.6,-1048.7,136.4,-1056.3,145.8,-1056.8,147.5,-1055.9,149.4,-1047.2,156.4,-1045.6,156.9,-1043.6,156,-1036.2,146.7,-1035.6,145.1,-1036.4,143.2],[-1004.8,116.7,-1005.8,115,-1007.4,114.5,-1017.9,115.8,-1019.4,116.5,-1020.1,118.6,-1018.8,129.5,-1018,131,-1015.9,131.7,-1005.5,130.4,-1004.2,129.7,-1003.4,127.8],[-1018.6,121.1,-1019.7,119.8,-1021.4,119.4,-1029.2,121.9,-1030.3,122.8,-1030.8,124.9,-1028.7,131.2,-1028,132.2,-1025.8,132.7,-1018.3,130.2,-1017.1,129.4,-1016.6,127.2],[-996.5,114.2,-997.8,112.7,-999.5,112.5,-1008.1,115.2,-1009.4,116.4,-1009.6,118.2,-1006.2,128.9,-1004.9,130.4,-1003,130.6,-994.6,127.9,-993.3,126.7,-993.1,124.9],[-1067.2,150.1,-1065.5,150.3,-1064,149.4,-1060.7,143,-1060.6,141.3,-1061.9,139.8,-1069.9,135.7,-1071.6,135.6,-1073,136.7,-1076.1,142.7,-1076.3,144.6,-1075.2,146],[-1031.1,122.1,-1032.3,121,-1034.1,120.9,-1040,124.1,-1041,125.1,-1041.2,127.3,-1038.2,132.9,-1037.2,133.7,-1035,133.9,-1029.1,130.7,-1028.3,129.8,-1028.2,127.6],[-842,305.6,-843.7,305.1,-845.3,305.8,-850.6,313.3,-850.9,314.8,-849.9,316.7,-841.5,322.6,-840,322.9,-838.1,321.8,-833.1,314.7,-832.8,313.2,-833.7,311.4],[-855.9,305.3,-854.3,305.6,-852.7,304.9,-849.8,300.4,-849.6,298.5,-850.5,297.2,-858.2,292.2,-860.3,292,-861.6,292.8,-864.2,296.9,-864.5,299.1,-863.6,300.3],[-851.1,293.1,-849.2,293.7,-847.6,292.9,-838.8,282.3,-838.2,280.9,-839,278.8,-847.7,271.6,-849,271.1,-851.2,271.9,-859.9,282.4,-860.5,283.8,-859.8,285.9],[-842,268,-840.4,268.5,-838.8,267.8,-834.4,261.8,-834,260.3,-835.1,258.4,-841.4,253.8,-842.9,253.5,-844.8,254.5,-848.9,260.1,-849.3,261.6,-848.4,263.4],[-813.6,249.9,-815.3,249.5,-816.9,250.2,-821.2,256.5,-821.5,258.2,-820.6,259.7,-812.3,265.4,-810.4,265.8,-808.8,264.8,-804.7,258.8,-804.5,257.1,-805.3,255.6],[-804.2,237.2,-805.9,236.8,-807.5,237.5,-813.6,246.5,-813.4,247.8,-812.7,248.8,-806.5,252.9,-805.2,252.7,-804.2,252,-798.2,243.2,-798.9,241.1],[-802,232.4,-803.6,232,-805.2,232.7,-808,236.6,-808.3,238.3,-807.4,239.8,-802.2,243.5,-800.3,243.9,-798.8,243,-796.3,239.5,-795.9,237.6,-796.7,236.1],[-820.4,230.4,-818.8,230.9,-817.2,230.2,-813.1,224.4,-812.6,223.1,-813.5,221,-819.2,217,-820.4,216.7,-822.5,217.6,-826.5,223.3,-826.9,224.5,-826,226.5],[-804.1,215.4,-802.5,215.8,-800.9,215.1,-798.2,211.2,-798,209.2,-798.8,208,-806.1,203,-808.3,202.7,-809.5,203.5,-811.9,207,-812.2,209.2,-811.4,210.5],[-800.4,207.3,-798.7,207.5,-797.2,206.6,-794.5,201.4,-794.5,199.4,-795.5,198.2,-803.4,194.2,-805.6,194.2,-806.7,195.2,-809.2,200,-809.2,202.2,-808.2,203.3],[-795.4,195.5,-793.8,195.8,-792.2,195,-789.9,191.3,-789.7,189.6,-790.9,188,-796,184.9,-797.8,184.7,-799.3,185.8,-801.3,189.1,-801.5,190.8,-800.6,192.3],[-789.8,193.4,-788.2,193.6,-786.8,192.9,-784.4,188.7,-784.2,187.5,-785.3,185.6,-789.7,183.1,-791,182.9,-792.9,184,-795,187.8,-795.2,189.1,-794.3,190.8],[-787.7,188.7,-785.7,188.9,-784.3,187.9,-779.3,179.1,-779,177.4,-780.2,175.6,-788.6,170.9,-790.1,170.7,-791.9,171.9,-796.9,180.8,-797.1,182.3,-796,184],[-782.6,179.6,-780.7,179.8,-779.3,178.8,-773.2,168.7,-772.9,167.3,-773.9,165.3,-782,160.4,-783.5,160.1,-785.5,161.3,-791.5,171.3,-791.8,172.7,-790.8,174.7],[-772.8,170,-771.1,170.2,-769.7,169.3,-766.3,162.8,-766,161.4,-767.2,159.5,-773.6,156.2,-774.8,156.1,-776.7,157.2,-780,163.7,-780.2,164.9,-779,166.8],[-779.6,166.3,-777.9,166.6,-776.4,165.7,-772.3,157.9,-772.5,156.6,-773.2,155.6,-778.3,153,-779.8,153.3,-780.7,154.1,-784.7,161.7,-784.5,163,-783.8,164],[-771.3,156.8,-769.6,157.1,-768.1,156.4,-763.1,148.5,-763.3,147.3,-764.1,146.2,-769.9,142.7,-771.1,142.9,-772.1,143.7,-776.9,151.4,-776.1,153.5],[-744.9,150.8,-746.6,150.5,-748.2,151.3,-753.8,160.8,-753.7,162.1,-753,163.2,-747.5,166.4,-746.3,166.2,-745,165.3,-739.5,156,-739.6,154.7,-740.3,153.6],[-763.3,149.3,-761.6,149.7,-760,148.9,-756.1,143.3,-755.8,141.8,-756.9,139.9,-763.3,135.5,-764.8,135.2,-766.7,136.3,-770.3,141.6,-770.6,143,-769.7,144.8],[-740.9,145.4,-742.6,145,-744.2,145.7,-747.7,150.9,-748,152.1,-747.1,154.1,-742.4,157.3,-741.1,157.7,-739.1,156.7,-735.7,151.7,-735.4,150.5,-736.2,148.7],[-865.3,253.1,-867.2,252.6,-868.7,253.4,-872.8,258.7,-873.1,260.7,-872.3,262,-864,268.4,-861.9,268.8,-860.5,268,-856.6,262.9,-856.2,260.8,-856.9,259.5],[-860.2,247.4,-861.8,246.9,-863.4,247.6,-867.6,253.3,-867.9,254.8,-866.9,256.7,-860.8,261,-859.4,261.3,-857.5,260.3,-853.6,255,-853.3,253.5,-854.2,251.7],[-856.4,242.6,-858,242.2,-859.7,242.8,-863.1,247.5,-863.5,248.7,-862.6,250.7,-858.4,253.8,-857.2,254.2,-855.2,253.3,-851.9,248.9,-851.5,247.7,-852.2,245.8],[-877.6,237.3,-875.7,237.6,-874.2,236.7,-869.7,229.2,-869.5,227.5,-870.6,225.9,-880.3,220,-882,219.8,-883.5,220.8,-887.9,228.1,-888.2,230,-887.2,231.4],[-848.3,233.8,-850,233.3,-851.6,234,-856.9,241.1,-857.3,242.4,-856.5,244.5,-850.6,248.8,-849.2,249.3,-847.2,248.5,-842.1,241.6,-841.6,240.2,-842.5,238.1],[-869.6,229.6,-867.9,229.9,-866.3,229.2,-862.7,223.8,-862.5,221.8,-863.5,220.4,-872.7,214.3,-874.9,214,-876.1,214.8,-879.5,219.9,-879.8,222,-878.8,223.4],[-844.3,224.5,-845.9,224.1,-847.5,224.7,-852.8,232.3,-852.8,233.5,-852.2,234.6,-847,238.1,-845.8,238.1,-844.5,237.3,-839.4,230,-839.4,228.7,-840.1,227.6],[-854.4,212.6,-852.8,213.1,-851.1,212.4,-844.6,203.4,-844.5,201.9,-845.1,200.7,-849.3,197.7,-850.8,197.7,-852.1,198.4,-858.5,207.3,-858.6,208.6,-858.1,209.7],[-844.9,201.6,-843.3,202,-841.7,201.2,-838.9,196.8,-838.7,194.8,-839.6,193.6,-846.7,189.1,-848.8,188.9,-850.1,189.7,-852.6,193.7,-852.9,195.9,-852,197.1],[-837,182.3,-835.2,182.9,-833.6,182.1,-829.8,177.5,-829.4,175.3,-830.2,174,-838.8,167,-841.2,166.6,-842.3,167.2,-846.1,171.9,-846.4,174.1,-845.6,175.3],[-814.6,181.2,-816.2,180.8,-817.8,181.6,-820.2,185.4,-820.2,187.2,-819.3,188.4,-813.3,192.2,-811.1,192.4,-809.9,191.6,-807.8,188.2,-807.7,186.2,-808.5,185],[-832.7,177.7,-831.1,178.2,-829.4,177.5,-824.5,170.4,-824.6,169.2,-825.3,168.1,-830.8,164.4,-832,164.5,-833.1,165.2,-837.9,172.1,-837.2,174.2],[-811.2,175.2,-812.9,174.9,-814.4,175.8,-817.2,180.8,-817.4,182.1,-816.3,184,-811.7,186.6,-810.5,186.8,-808.5,185.7,-805.8,180.8,-805.6,179.6,-806.5,177.8],[-824.6,173.6,-822.9,173.9,-821.4,173,-818.6,168.1,-818.4,166.6,-819.6,164.9,-824.7,162,-826.2,161.8,-828,163,-830.5,167.5,-830.7,169,-829.7,170.7],[-802.8,170.1,-804.7,169.6,-806.2,170.5,-809.4,174.8,-809.4,176.8,-808.6,178,-799.7,184.4,-797.4,184.6,-796.4,183.9,-793.4,179.8,-793.2,177.6,-794.1,176.4],[-806.3,167.5,-808,167,-809.4,167.6,-813.2,173.3,-813,174.6,-812.3,175.6,-807.7,178.5,-806.4,178.3,-805.4,177.6,-802,172.2,-802.7,170],[-821.3,166.7,-819.7,167,-818.1,166.1,-815.9,162.3,-815.8,160.6,-817,159,-822.7,155.8,-824.4,155.7,-825.9,156.7,-827.8,160.1,-828.1,162,-827,163.5],[-828.1,163.1,-826.5,163.5,-824.9,162.7,-822.2,158.5,-822.3,156.5,-823.2,155.4,-831.9,149.8,-834.1,149.7,-835.1,150.5,-837.5,154.3,-837.6,156.5,-836.6,157.6],[-798.7,162.2,-800.3,162,-801.9,162.8,-805.5,169,-805.6,170.8,-804.6,172.2,-796.3,177,-794.4,177.2,-792.9,176,-789.5,170.2,-789.4,168.5,-790.4,167],[-817,158,-815.3,158.4,-813.8,157.5,-809.8,151,-809.7,149.3,-810.8,147.7,-818.8,142.9,-820.5,142.8,-822,143.7,-825.7,149.8,-826,151.8,-825,153.2],[-796.2,144.6,-798.1,144.2,-799.6,145.1,-803.7,151.1,-803.9,153,-802.9,154.4,-793.8,160.7,-791.6,161,-790.3,160.2,-786.4,154.4,-786.1,152.3,-787,150.9],[-807.7,142.8,-806.1,143.1,-804.7,142.4,-801.5,136.3,-801.7,135.1,-802.6,134.1,-807.4,131.7,-808.6,132,-809.6,132.8,-812.5,138.5,-811.6,140.6],[-811.7,140.7,-810.1,141,-808.5,140.1,-805.6,135.1,-805.4,133.3,-806.4,131.9,-813,128.1,-814.9,127.9,-816.3,128.9,-819.1,133.5,-819.3,135.5,-818.3,136.9],[-808.9,135.3,-807.3,135.6,-805.9,135,-802.9,130.6,-802.6,129.4,-803.6,127.4,-807.8,124.6,-809,124.3,-811,125.3,-813.7,129.4,-814,130.6,-813.2,132.4],[-804.9,137.5,-803.3,137.8,-801.9,137.1,-798.3,130.8,-798.4,129.6,-799.1,128.5,-803.7,126,-805,126.1,-806,126.8,-809.5,133,-808.8,135.1],[-773.7,137.8,-773.4,135.8,-774.4,134.4,-780.2,130.7,-782.2,130.6,-783.5,131.6,-789.4,141,-789.7,143.2,-788.8,144.4,-783.2,148,-781,148.2,-779.6,147.2],[-785.2,127.3,-787.1,126.9,-788.6,127.9,-795.7,139.4,-795.6,140.6,-794.9,141.7,-788.9,145.3,-787.4,145.2,-786.4,144.4,-779.3,132.9,-779.4,131.6,-780.1,130.5],[-806,130.6,-804.4,130.8,-803,130.1,-800.8,126.3,-800.6,124.8,-801.8,123,-806,120.7,-807.5,120.5,-809.2,121.6,-811.1,125.1,-811.3,126.6,-810.2,128.2],[-764,139.6,-763.5,137.7,-764.2,136.2,-770.1,131.6,-772,131.2,-773.5,132.1,-780.1,140.5,-780.6,142.7,-779.8,144,-774.2,148.4,-772,148.9,-770.6,148],[-770.7,130.9,-770.4,129.3,-771.3,127.8,-783.2,121.3,-784.4,121.4,-785.4,122.1,-788.8,128.4,-788.5,129.9,-787.7,130.9,-776,137.2,-774.8,137.1,-773.7,136.3],[-720,118.2,-721.6,118,-723.1,118.9,-726.2,124.6,-726.3,126.1,-725.1,127.8,-719.1,131,-717.6,131.1,-715.8,129.8,-713,124.6,-712.9,123,-714,121.4],[-852.9,31,-854.4,30.3,-856.1,30.8,-859.8,34.7,-860.2,36.7,-859.5,38,-851.2,45.7,-849,46.2,-847.9,45.6,-844.5,42,-844.1,39.9,-844.8,38.6],[-889.1,79.4,-891,79.3,-892.4,80.4,-900.2,96.7,-899.9,98.2,-899,99.1,-890.1,103.2,-888.9,103,-887.7,102,-879.9,85.7,-880.1,84.4,-881.1,83.3],[-844.6,-7.7,-842.9,-7.2,-841.3,-7.9,-838.6,-11.6,-838.3,-13.3,-839.1,-14.8,-844.2,-18.6,-846.1,-19,-847.7,-18,-850.2,-14.7,-850.5,-13,-849.7,-11.5],[-839.1,-3.7,-837.5,-3.1,-835.8,-3.7,-833,-6.9,-832.6,-8.5,-833.4,-10.3,-838.2,-14.3,-839.9,-14.8,-841.5,-14.1,-843.9,-11.2,-844.5,-9.4,-843.8,-7.8],[-845,-2.8,-843.3,-2.5,-841.8,-3.4,-839.5,-7.2,-839.3,-8.9,-840.3,-10.4,-846.3,-13.9,-848.2,-14.2,-849.8,-13,-851.8,-9.6,-851.9,-7.8,-850.9,-6.4],[-820.7,-2.2,-822.2,-3.1,-823.9,-2.8,-829.4,1.8,-830.2,3,-829.8,5.2,-825.8,10,-824.7,10.7,-822.5,10.3,-817.1,5.8,-816.4,4.7,-816.8,2.5],[-843.3,6.7,-841.6,6.7,-840.2,5.6,-837.9,-.4,-838.1,-2.4,-839.2,-3.4,-848.8,-7,-851,-6.8,-852,-5.7,-854.1,-.1,-853.9,2,-852.8,3.1],[-825.1,5,-826.9,4.2,-828.6,4.8,-835.6,11.9,-836.2,13.5,-835.6,15.2,-827.5,23.2,-825.7,23.9,-823.9,23.2,-817.1,16.2,-816.5,14.6,-817.1,12.9],[-835.9,9.1,-837.5,8.5,-839.2,9,-843.7,14,-844.2,15.7,-843.5,17.3,-837,23.1,-835.1,23.7,-833.4,22.9,-829.2,18.2,-828.7,16.5,-829.4,14.9],[-853,11.9,-851.3,11.8,-850,10.6,-848.1,2.9,-848.7,1.7,-849.7,1,-855.2,-.2,-856.3,.3,-857.1,1.4,-858.9,8.9,-857.5,10.6],[-839.4,15.7,-841,15.1,-842.7,15.7,-846.2,20,-846.6,22,-845.9,23.3,-838.3,29.5,-836.2,30,-834.8,29.3,-831.6,25.3,-831.1,23.2,-831.8,21.9],[-884.1,46,-882.4,45.8,-881.1,44.6,-879.3,38.2,-879.8,36.3,-881.1,35.3,-891.9,32.4,-894,32.8,-894.9,34,-896.6,39.9,-896.2,42.1,-894.8,43.1],[-885.7,57.1,-883.8,56.9,-882.6,55.5,-880.7,48.7,-881.1,46.8,-882.5,45.8,-893.2,42.7,-895.3,43.1,-896.3,44.3,-898.2,50.9,-897.8,53.1,-896.4,54.1],[-891.4,62.2,-889.7,62.4,-888.3,61.4,-885.7,56.4,-885.7,54.6,-886.8,53.3,-894.2,49.6,-896.1,49.5,-897.6,50.7,-899.9,55.4,-899.9,57.1,-898.8,58.5],[-899.5,66.9,-897.9,67.1,-896.3,66.3,-892.5,58.9,-892.6,57.7,-893.4,56.7,-898.2,54.1,-899.5,54.3,-900.7,55.2,-904.4,62.3,-904.2,63.6,-903.5,64.6],[-883.2,66.9,-884.9,66.7,-886.4,67.7,-889.2,73.5,-889.2,75.5,-888.2,76.7,-879,81.1,-876.8,81.1,-875.7,80.1,-873.1,74.6,-873.1,72.4,-874.1,71.3],[-901.5,84,-899.9,84.3,-898.3,83.5,-892.7,74.6,-892.4,73.2,-893.4,71.2,-900.9,66.6,-902.3,66.2,-904.3,67.2,-909.7,75.9,-910.1,77.3,-909,79.3],[-906.2,93.6,-904.6,93.8,-903.1,92.9,-898.5,84.4,-898.3,83,-899.4,81.1,-906.1,77.6,-907.5,77.3,-909.4,78.5,-913.8,86.8,-914,88.2,-912.9,90.1],[-912.6,112.3,-910.9,112.3,-909.5,111.3,-907.6,106.5,-907.7,104.7,-908.9,103.5,-916.2,100.6,-918.2,100.6,-919.5,102,-921.3,106.4,-921.1,108.1,-919.9,109.4],[-915.1,116.9,-913.4,117.1,-912,116.1,-910,112.1,-910,110.3,-911.1,109,-917.4,105.9,-919.3,105.8,-920.8,107.1,-922.5,110.8,-922.6,112.5,-921.5,113.9],[-902.8,111.5,-904.5,111.1,-906.1,111.9,-909.1,116.2,-909.4,117.7,-908.3,119.6,-903.1,123.1,-901.6,123.4,-899.8,122.3,-897,118.3,-896.7,116.8,-897.6,115.1],[-927.4,136.1,-925.8,136.7,-924.2,136,-920.7,131.7,-920.3,130.2,-921.3,128.3,-926.1,124.4,-927.6,124,-929.5,125,-932.7,129,-933.1,130.5,-932.3,132.3],[-799.5,37.7,-797.8,38.1,-796.2,37.3,-793.6,33.4,-793.4,31.4,-794.2,30.1,-800.7,25.8,-802.8,25.5,-804.1,26.4,-806.5,30,-806.8,32.1,-805.9,33.4],[-788.6,10.1,-788.4,12,-787.1,13.2,-769.5,19,-768.3,18.7,-767.2,17.6,-764.7,10,-765.1,8.5,-766.2,7.6,-783.9,1.8,-785.3,2.2,-786.2,3.1],[-745.6,28.8,-745.5,30.5,-744.3,31.8,-738.1,33.6,-736.2,33.2,-735.2,31.9,-732.1,21.5,-732.5,19.3,-733.6,18.4,-739.4,16.7,-741.5,17.1,-742.5,18.4],[-736.6,44.7,-736.8,42.8,-738,41.6,-741.7,40.4,-743.8,41.1,-747.8,52,-747.8,53.3,-747.2,54.4,-742.7,56.2,-740.6,55.5],[-851.5,141.1,-851.2,139.2,-852.1,137.7,-860.6,131.9,-862.2,131.5,-864.1,132.6,-869.5,140.7,-869.8,142.2,-868.7,144.1,-860.2,149.8,-858.7,150.1,-857,149.1],[-859.8,133.6,-858.2,134.1,-856.5,133.5,-852.8,128.6,-852.4,127.1,-853.4,125.2,-858.6,121.3,-860.1,120.9,-862,121.9,-865.5,126.4,-865.8,127.9,-865,129.7],[-857.2,136.4,-855.6,136.9,-853.9,136.3,-849.4,130.5,-849.3,129.3,-849.8,128.1,-853.9,125,-855.2,124.9,-856.3,125.4,-860.9,131.2,-860.6,133.4],[-839.4,134.8,-841.1,134.5,-842.6,135.4,-845.8,140.9,-846,142.4,-844.8,144.2,-838.1,148,-836.6,148.1,-834.8,146.9,-831.9,141.8,-831.8,140.3,-832.8,138.6],[-852.9,131.1,-851.3,131.6,-849.9,131.1,-846.8,126.8,-847.4,124.7,-851.6,121.8,-853.8,122.4,-856.6,126.5,-856,128.6],[-856.3,128.8,-854.7,129.3,-853.1,128.6,-850.5,125.4,-850.1,123.7,-851.1,122,-855.8,118.3,-857.5,117.9,-859.1,118.7,-861.3,121.7,-861.8,123.5,-861,125.1],[-850.4,127,-848.5,127.5,-847,126.6,-842.2,120.4,-841.9,118.4,-842.8,117,-851.7,110.3,-853.8,109.9,-855.1,110.6,-859.8,116.7,-860.2,118.8,-859.3,120.3],[-830.1,118.5,-831.8,118.2,-833.3,119.1,-835.9,123.7,-835.9,125.7,-835,126.9,-827.2,131.3,-825,131.4,-823.9,130.4,-821.5,126.2,-821.3,124,-822.3,122.8],[-851.4,115.9,-849.8,116.3,-848.2,115.7,-844.2,110.2,-843.9,108.2,-844.8,106.8,-853.9,100.3,-856,99.9,-857.3,100.7,-861,105.8,-861.4,108,-860.4,109.4],[-838.5,109.3,-836.8,109.6,-835.2,108.9,-832.7,105.2,-832.6,103.2,-833.4,101.9,-840.2,97.4,-842.4,97.1,-843.6,98,-845.9,101.4,-846.1,103.5,-845.3,104.8],[-833.5,101.6,-831.9,102,-830.3,101.2,-827.5,96.8,-827.3,95.3,-828.4,93.5,-833.2,90.5,-834.7,90.2,-836.5,91.3,-839.1,95.4,-839.3,96.8,-838.3,98.6],[-838,93.8,-836.4,94.3,-834.7,93.7,-830,87.9,-829.5,86.6,-830.2,84.5,-835.3,80.4,-836.5,80,-838.6,80.7,-843.2,86.5,-843.7,87.7,-842.9,89.8],[-830.5,96.3,-828.9,96.7,-827.3,95.9,-824.4,91.4,-824.1,89.9,-825.2,88,-830.6,84.6,-832.1,84.4,-833.9,85.5,-836.6,89.6,-836.8,91.1,-835.9,92.9],[-816.2,84,-818.1,83.7,-819.6,84.7,-822.4,89.5,-822.3,91.5,-821.4,92.5,-811.7,98.4,-809.4,98.4,-808.5,97.6,-805.7,93,-805.7,90.8,-806.7,89.7],[-810.3,79.3,-812.2,79.4,-813.5,80.6,-816.3,87.5,-816.1,89.5,-814.8,90.7,-804.5,94.8,-802.3,94.6,-801.3,93.5,-798.6,86.8,-798.7,84.6,-800,83.5],[-822.6,83.3,-820.9,83.6,-819.4,82.7,-816.4,77.5,-816.2,76,-817.4,74.2,-822.9,71.1,-824.4,70.9,-826.2,72.1,-829,77,-829.1,78.5,-828.1,80.2],[-828.4,79,-826.8,79.3,-825.2,78.5,-822.5,74.3,-822.3,72.6,-823.3,71.1,-829.4,67.2,-831.3,66.9,-832.9,68,-835.3,71.9,-835.5,73.6,-834.6,75.1],[-827.4,73.2,-825.5,73.6,-824,72.8,-817.3,63.4,-816.8,62,-817.7,60,-824.7,55,-826.1,54.5,-828.2,55.5,-834.8,64.8,-835.3,66.2,-834.4,68.2],[-804.3,63.2,-806,63,-807.5,63.9,-812.4,72.8,-812.7,74.2,-811.6,76.1,-803.8,80.4,-802.3,80.7,-800.4,79.6,-795.6,70.9,-795.3,69.4,-796.5,67.5],[-813.8,66.5,-812.2,66.9,-810.6,66.1,-807,60.3,-806.8,58.5,-807.9,57,-815,52.6,-816.8,52.4,-818.2,53.4,-821.6,58.8,-821.9,60.7,-820.9,62.2],[-796.6,57.3,-798.3,57,-799.8,57.8,-801.9,61.3,-802,63,-801.1,64.2,-794.4,68.3,-792.3,68.5,-791.1,67.6,-789.2,64.6,-789.1,62.6,-790,61.4],[-810.4,60.2,-808.7,60.5,-807.2,59.7,-802.3,51.5,-802,49.9,-803.2,48.1,-811.1,43.4,-812.6,43.2,-814.5,44.4,-819.1,52.4,-819.3,53.9,-818.3,55.6],[-805.4,51.1,-803.8,51.4,-802.2,50.6,-798.6,44.6,-798.3,43.2,-799.4,41.3,-805.1,37.8,-806.4,37.6,-808.3,38.6,-811.8,44.5,-812.1,45.8,-811,47.7],[-812,47.2,-810.3,47.5,-808.8,46.7,-804.9,39.8,-805,38.6,-805.7,37.5,-810.4,34.9,-811.9,35.1,-812.9,35.9,-816.6,42.6,-816,44.7],[-802.3,44.3,-800.6,44.8,-799,44.1,-795.7,39.6,-795.5,37.6,-796.3,36.4,-803.9,30.8,-806,30.5,-807.3,31.2,-810.3,35.4,-810.7,37.5,-809.9,38.8],[-783.6,36.4,-785.3,36.3,-786.7,37.4,-790.6,46.8,-790.7,48.3,-789.4,50.1,-781.2,53.4,-779.8,53.5,-778,52.2,-774.2,43,-774.1,41.5,-775.4,39.7],[-788.4,34.5,-790.1,34.4,-791.5,35.4,-794.8,42.9,-794.6,44.2,-793.9,45.2,-789.5,47.1,-788,46.9,-787.1,46,-783.8,38.5,-784,37.2,-784.7,36.2],[-781.6,20.8,-783.3,20.7,-784.7,21.8,-788.7,31.8,-788.3,33,-787.3,33.8,-780.4,36.5,-779.2,36,-778.3,35.1,-774.5,25.3,-775.6,23.4],[-771,16.1,-771,17.8,-769.8,19.1,-761.7,21.9,-760.2,21.9,-758.6,20.4,-756.2,13.3,-756.2,11.8,-757.6,10.1,-765.5,7.5,-767,7.5,-768.6,8.9],[-751.6,21.1,-751.6,22.8,-750.5,24.1,-744.2,26.5,-742.2,26.2,-741.2,24.9,-737.4,14.4,-737.6,12.3,-738.7,11.2,-744.6,9.1,-746.7,9.3,-747.8,10.6],[-740.3,42.6,-740.3,40.9,-741.5,39.6,-746.6,37.9,-748.5,38.4,-749.3,39.6,-752.9,50.4,-752.4,52.5,-751.4,53.3,-746.8,54.8,-744.6,54.4,-743.7,53.2],[-776.4,70,-774.5,69.8,-773.3,68.5,-771.4,62,-771.7,60.1,-773.1,59.1,-783.1,56,-785.2,56.3,-786.2,57.5,-788.1,63.8,-787.8,65.9,-786.4,66.9],[-757.7,51.2,-759.6,51.2,-761,52.4,-766,64.1,-766.1,65.5,-764.6,67.4,-754.4,71.8,-753,71.9,-751.1,70.5,-746.2,58.9,-746,57.5,-747.3,55.7],[-773.5,55.6,-771.8,55.7,-770.3,54.7,-768.5,50.7,-768.6,49,-769.7,47.6,-775.6,45,-777.6,45,-779,46.3,-780.6,49.8,-780.5,51.6,-779.4,52.9],[-775.1,99.4,-777,99.4,-778.3,100.6,-783.7,113.6,-783.8,115.1,-782.4,116.9,-773,120.7,-771.5,120.9,-769.7,119.3,-764.4,106.5,-764.3,105,-765.6,103.2],[-792.3,108.5,-790.6,108.6,-789.2,107.5,-786.4,100.9,-786.5,99.1,-787.7,97.8,-797.1,93.9,-799,93.9,-800.3,95,-802.9,101.3,-802.9,103.2,-801.8,104.5],[-787.6,98.2,-785.9,98.1,-784.8,97.1,-783.3,92.3,-783.4,91,-784.9,89.4,-789.5,88.1,-790.7,88.2,-792.4,89.7,-793.6,94.1,-793.5,95.4,-792.2,96.9],[-794.2,97.4,-792.5,97.4,-791.2,96.3,-789,90.7,-788.9,89.4,-790.3,87.7,-795.4,85.8,-796.6,85.7,-798.4,87.1,-800.5,92.5,-800.5,93.8,-799.3,95.4],[-771.6,88.8,-773.3,88.8,-774.7,89.9,-777.1,96.7,-777.1,98.2,-775.7,99.9,-770,101.9,-768.7,101.8,-767,100.4,-764.7,93.7,-764.7,92.4,-765.9,90.8],[-787.7,88.6,-786.1,88.6,-784.7,87.5,-783.1,83.1,-783.6,81.1,-784.7,80.3,-793,77.3,-795.2,77.7,-796,78.7,-797.4,82.6,-797,84.8,-795.8,85.7],[-769.2,78.5,-770.9,78.6,-772.2,79.8,-775.2,89.4,-775.2,90.8,-773.7,92.5,-766.3,94.7,-764.8,94.7,-763.2,93.2,-760.3,83.9,-760.4,82.4,-761.9,80.8],[-786.9,84,-785.2,84,-783.8,82.9,-781.1,76,-781.1,74.5,-782.6,72.9,-789.8,70.1,-791.3,70.2,-792.9,71.6,-795.4,78.2,-795.4,79.7,-794,81.2],[-780.9,83,-779.2,82.8,-778.1,81.8,-776.8,75.2,-777.4,74.1,-778.4,73.4,-783.6,72.5,-784.7,73.1,-785.4,74.1,-786.6,80.3,-785.2,82],[-784.5,75.7,-782.8,75.7,-781.5,74.5,-779.3,66.5,-779.8,65.4,-780.8,64.6,-787.4,62.8,-788.6,63.3,-789.3,64.3,-791.5,72.1,-790.2,73.9],[-774.9,60,-773.2,60.1,-771.8,59.1,-770,54.9,-770.2,52.9,-771.2,51.8,-778.3,48.8,-780.4,48.9,-781.5,50,-783.1,53.8,-783,55.9,-782,57],[-769.9,51.8,-768.3,51.8,-766.8,50.8,-763.7,43.3,-763.5,41.9,-764.8,40.1,-771.6,37.2,-772.8,37.2,-774.6,38.5,-777.7,45.8,-777.8,47.2,-776.5,49],[-755.9,39.6,-757.6,39.6,-758.9,40.8,-762.5,53,-762,54.1,-761,54.9,-753.3,57.1,-752.2,56.5,-751.4,55.5,-747.9,43.6,-749.2,41.8],[-766.8,41.1,-765.1,41.2,-763.6,40.2,-760.2,32.1,-760,30.7,-761.4,28.9,-768.7,25.8,-770.1,25.6,-771.9,26.9,-775.2,34.7,-775.4,36.2,-774.1,38],[-756.3,13.7,-754.6,13.7,-753.2,12.6,-749.7,3.4,-750.1,2.2,-750.9,1.3,-756.4,-.7,-757.6,-.4,-758.7,.7,-762,9.7,-761.7,11,-760.8,11.9],[-760.8,12,-759.1,12,-757.7,10.9,-754.5,2.5,-754.5,1,-756,-.6,-765,-4,-766.5,-4,-768.1,-2.5,-771.1,5.6,-771.1,7.1,-769.8,8.6],[-746.8,-33.7,-744.8,-33.8,-743.5,-34.9,-740.3,-42.8,-740.4,-44.6,-741.6,-45.9,-752.1,-50.1,-754,-50.1,-755.4,-48.7,-758.5,-41,-758.4,-39.3,-757.2,-38],[-737.8,-38.2,-736.1,-38.1,-734.7,-39.1,-730.6,-48.5,-731,-49.7,-731.9,-50.6,-738.6,-53.3,-739.9,-52.9,-740.7,-52,-744.6,-42.8,-743.6,-40.9],[-729.8,-49,-729.5,-47.3,-728.2,-46.1,-719.1,-44.5,-718,-45,-717.2,-46,-716.2,-51.9,-716.7,-53,-718,-53.9,-726.8,-55.5,-728,-54.9,-728.7,-53.9],[-728.4,134,-728.5,135.9,-727.4,137.3,-717.3,142.3,-715.9,142.5,-714,141.3,-710.1,133.4,-709.9,132,-711.1,130.1,-721.2,125.1,-722.6,124.9,-724.5,126.1],[-719.7,161.9,-719.5,160.2,-720.5,158.7,-726.6,155.8,-728.6,156,-729.8,157.2,-734.5,167.2,-734.5,169.4,-733.5,170.5,-727.7,173.2,-725.6,173.2,-724.3,172],[-726.5,159.5,-726.4,157.6,-727.5,156.2,-732.9,153.7,-734.9,154,-735.8,155,-740.7,165.3,-740.5,167.5,-739.6,168.4,-734.5,170.8,-732.2,170.6,-731.2,169.5],[-708.6,166.9,-708.4,165.2,-709.3,163.7,-716.8,159.9,-718.1,160.1,-719.1,160.9,-721.4,165.6,-721.1,167.1,-720.2,168,-712.9,171.6,-710.8,170.9],[-697.5,173.3,-697.3,171.6,-698.3,170.1,-706.6,165.9,-707.9,166,-708.9,166.7,-711.1,171,-711.1,172.3,-710.2,173.5,-701.8,177.7,-700.6,177.6,-699.5,177],[-968.4,-1.7,-966.7,-1.8,-965.4,-2.9,-962.4,-11.5,-962.4,-12.9,-963.8,-14.6,-970.8,-17,-972.1,-17,-973.8,-15.5,-976.6,-7.2,-976.7,-5.7,-975.2,-4],[-955.1,-8.2,-956.8,-8.3,-958.3,-7.3,-960.3,-3.3,-960.2,-1.3,-959.1,-.1,-952.2,3.1,-950,3.1,-948.9,2.1,-947.2,-1.6,-947.2,-3.8,-948.2,-4.9],[-938.6,-36.1,-940.3,-35.9,-941.5,-34.6,-943.4,-24.4,-942.8,-23.3,-941.7,-22.7,-934.4,-21.4,-933.3,-22,-932.6,-23.1,-930.8,-33.1,-932.3,-34.7],[-982.2,92.4,-980.9,91.3,-980.5,89.6,-982.4,83.7,-983.9,82.4,-985.4,82.3,-994.5,85.3,-996,86.8,-996.1,88.3,-994.3,93.8,-992.8,95.3,-991.3,95.4],[-985.7,85.7,-984.4,84.6,-984.2,82.8,-986.5,77,-987.8,75.8,-989.7,75.8,-997.6,79,-998.8,80.3,-998.8,82.2,-996.5,87.6,-995.3,88.8,-993.5,88.9],[-977.4,65.7,-978.9,66.3,-979.8,67.8,-979.6,73,-978.4,74.6,-977,75,-966.5,74.6,-964.6,73.4,-964.2,72.2,-964.4,67.5,-965.6,65.7,-967,65.3],[-980.6,54.2,-982,55.2,-982.4,56.9,-980.4,63.7,-979.4,64.9,-977.3,65.2,-970.2,63,-969,62.1,-968.7,59.9,-970.6,53.6,-971.6,52.4,-973.5,52.1],[-991.3,46.4,-992.4,48,-992.1,49.8,-987.1,57.2,-985.6,58.1,-983.8,57.9,-974.5,51.6,-973.4,49.9,-973.8,48,-978.7,40.7,-980.2,39.8,-981.9,40.1],[-968.7,13.2,-970.7,13.2,-971.9,14.5,-975,22.4,-974.8,24.2,-973.6,25.4,-963,29.4,-961.1,29.4,-959.7,28,-956.8,20.2,-956.9,18.4,-958.2,17.2],[-974.3,8.8,-972.6,8.8,-971.3,7.7,-969.6,3.3,-969.8,1.5,-971.2,.2,-977.4,-2.1,-979.1,-1.9,-980.5,-.5,-981.9,3.5,-981.7,5.3,-980.5,6.5],[-972.4,4.6,-970.7,4.6,-969.2,3.6,-966.6,-2.5,-966.5,-4,-968,-5.7,-975,-8.7,-976.5,-8.7,-978.2,-7.3,-980.6,-1.6,-980.7,-.1,-979.4,1.5],[-951.9,-17,-953.6,-17.1,-955,-16,-958,-9,-958,-7.5,-956.6,-5.9,-949.7,-3,-948.2,-3,-946.6,-4.4,-943.8,-11.1,-943.8,-12.6,-945.1,-14.1],[-963,-19.3,-961.3,-19.2,-960,-20.3,-956.6,-28.7,-956.5,-30.2,-957.8,-31.9,-965,-34.8,-966.4,-34.9,-968.2,-33.5,-971.4,-25.3,-971.5,-23.9,-970.2,-22.1],[-959.5,-28.3,-957.6,-28.4,-956.3,-29.6,-951.9,-41.5,-952.3,-42.7,-953.3,-43.5,-961.7,-46.6,-962.9,-46.1,-963.7,-45.2,-968.2,-33.2,-967.7,-32.1,-966.8,-31.2],[-955.4,-40.6,-953.7,-40.6,-952.3,-41.7,-949.4,-49.9,-949.8,-51.1,-950.6,-52,-955.5,-53.7,-957,-53.2,-957.8,-52.2,-960.6,-44.2,-959.5,-42.3],[-944.2,-51.4,-942.5,-51.6,-941.3,-52.8,-938.8,-62.8,-939.4,-63.9,-940.5,-64.6,-948.2,-66.4,-949.4,-65.9,-950.1,-64.8,-952.4,-55,-951,-53.3],[-951.2,-54.4,-949.5,-54.5,-948.2,-55.7,-946.1,-63.3,-946.6,-64.5,-947.5,-65.3,-952.8,-66.7,-954,-66.3,-954.9,-65.1,-956.9,-57.7,-956.4,-56.5,-955.5,-55.7],[-934.6,-64.5,-936.3,-64.3,-937.5,-63,-938.7,-57.8,-938.3,-56.1,-936.9,-55.1,-930,-53.6,-928.1,-53.9,-927,-55.5,-926,-60.2,-926.4,-61.9,-927.7,-63],[-728.1,84.5,-726.4,84.5,-725,83.4,-723.7,79.7,-723.8,77.9,-725.3,76.6,-731,74.6,-732.8,74.8,-734.1,76.2,-735.3,79.7,-735,81.2,-733.8,82.5],[-956.3,91,-954.5,90.2,-953.8,88.6,-954.1,79.4,-954.9,77.9,-956.5,77.2,-967.8,77.5,-969.5,78.3,-970.3,80.1,-970,89.1,-969.2,90.6,-967.6,91.3],[-952.2,83.5,-951.4,85.3,-949.9,86.1,-940.2,86.2,-938.6,85.4,-937.8,83.6,-937.8,72.3,-938.5,70.7,-940.1,70,-949.5,69.9,-951.3,70.6,-952.1,72.2],[-935.2,90.8,-935.8,89.2,-937.4,88.3,-948.1,88.8,-949,89.7,-949.4,90.9,-949,97.9,-948.1,98.8,-946.9,99.2,-936.4,98.6,-935.1,96.8],[-935.3,80.8,-934.8,82.4,-933.4,83.5,-922.5,84,-921.5,83.2,-921,82.1,-920.7,74,-921.5,73,-922.7,72.5,-933.3,72,-934.7,73.7],[-924.2,90.2,-924.6,88.6,-926,87.5,-933.1,86.7,-934.5,87,-935.8,88.8,-936.6,95.7,-936.3,96.9,-934.5,98.2,-927.5,99,-926.3,98.7,-924.9,96.9],[-922.7,80.2,-923,81.9,-922.2,83.4,-914.1,88.5,-912.6,88.7,-910.7,87.6,-905.5,79.1,-905.3,77.6,-906.5,75.8,-914.3,71,-915.8,70.8,-917.5,71.8],[-852,175.9,-852.6,177.8,-851.9,179.4,-841.3,188.2,-839.8,188.3,-838.7,187.6,-833.7,181.5,-833.6,180.2,-834.3,178.9,-844.8,170,-846.1,169.9,-847.2,170.4],[-855.1,168.9,-855.6,170.5,-854.9,172.1,-850.4,175.5,-848.6,175.8,-847,174.8,-842.1,168.1,-841.7,166.4,-842.6,164.8,-846.7,161.7,-848.6,161.3,-850.2,162.1],[-860.1,158.9,-860.7,160.5,-860,162.2,-852.7,168.2,-851.3,168.7,-849.2,167.9,-844.2,161.7,-843.7,160.4,-844.4,158.3,-851.6,152.5,-853,151.9,-855.1,152.7],[-863.1,166.4,-863.5,168,-862.8,169.6,-858.2,173,-856.7,173.3,-854.8,172.3,-851.1,167,-850.8,165.6,-851.8,163.7,-856.1,160.6,-857.6,160.3,-859.4,161.2],[-867.1,156.2,-867.4,157.9,-866.7,159.5,-863.5,161.5,-861.7,161.8,-860.1,160.7,-857.3,156.1,-857.1,154.4,-857.8,153.1,-860.8,151.1,-862.7,150.8,-864.2,151.7],[-874.5,157.6,-874.9,159.3,-874.4,160.7,-869.1,164.1,-866.9,163.4,-864.1,158.8,-864.3,157.5,-865,156.5,-870,153.4,-872.1,154.2],[-878.3,154,-878.8,155.6,-878.2,157.2,-874.7,160.1,-873,160.6,-871.3,159.7,-867.1,154.5,-866.7,152.8,-867.4,151.2,-870.6,148.6,-872.5,148.1,-874.1,148.8],[-884.7,154.1,-882.8,154.6,-881.2,153.8,-874.7,145.6,-874.2,144.2,-875,142.1,-881.2,137.2,-882.6,136.7,-884.7,137.5,-891.2,145.7,-891.7,147.1,-890.9,149.1],[-800.3,115.4,-800,113.7,-800.8,112.2,-809.2,107.1,-810.6,106.8,-812.6,107.8,-816.6,114.6,-816.9,116,-815.9,117.9,-807.7,122.8,-806.2,123.2,-804.3,122.1],[-877.8,32.5,-875.9,32.3,-874.7,31,-871.8,21.4,-872,19.6,-873.5,18.4,-884.3,15.1,-886.1,15.3,-887.3,16.6,-890.2,26,-889.9,28,-888.7,29.2],[-875.2,21.9,-873.3,21.5,-872.3,20.1,-868.5,1,-868.8,-.2,-869.9,-1.3,-875,-2.4,-876.6,-1.8,-877.5,-.5,-881.3,18.5,-880.8,20,-879.9,20.8],[-858.2,-1.4,-859.9,-1.2,-861.1,.1,-863,8,-862.5,9.2,-861.5,10,-856.7,11,-855.3,10.3,-854.6,9.3,-852.9,1.6,-854.1,-.3],[-873,-1.2,-871,-1.4,-869.8,-2.7,-865.8,-16.8,-866.4,-17.9,-867.4,-18.7,-876.5,-21.2,-877.7,-20.6,-878.4,-19.6,-882.4,-5.6,-881.9,-4.4,-880.9,-3.7],[-873.6,-19.1,-872.2,-18.3,-870.7,-18.5,-866.6,-22,-865.9,-23.1,-866.3,-25.3,-869.8,-29.2,-870.9,-29.9,-873.1,-29.5,-876.8,-26.3,-877.4,-25.2,-877.1,-23.2],[-871.5,-24.6,-870,-23.7,-868.3,-23.9,-864.4,-27,-863.6,-28.3,-864.1,-30.4,-867.7,-35,-869,-35.8,-871.1,-35.3,-874.7,-32.5,-875.4,-31.2,-875.1,-29.2],[-867.6,-28.5,-866.2,-27.5,-864.7,-27.5,-861.1,-29.8,-860.3,-31.1,-860.6,-33.2,-863.6,-37.7,-864.8,-38.6,-866.8,-38.4,-870,-36.2,-870.8,-35,-870.6,-33],[-850.9,-27.8,-852.8,-27.8,-854.1,-26.7,-856.2,-21.5,-855.9,-19.6,-854.7,-18.6,-844.5,-14.4,-842.1,-14.6,-841.2,-15.5,-839.2,-20.4,-839.5,-22.6,-840.6,-23.6],[-863.4,-31.2,-861.8,-30.5,-860.1,-30.9,-856.7,-34.5,-856.4,-36.4,-857,-37.7,-863.9,-44.4,-866.1,-44.9,-867.2,-44.3,-870.3,-41.1,-870.8,-39,-870.1,-37.7],[-847.2,-35.4,-849.1,-35.3,-850.4,-34,-852.6,-27.5,-852.3,-25.6,-851,-24.5,-840.5,-20.8,-838.4,-21,-837.4,-22.2,-835.1,-28.5,-835.4,-30.6,-836.7,-31.7],[-857.6,-38.4,-856,-37.8,-854.4,-38.3,-849.9,-44,-849.9,-45.2,-850.5,-46.3,-855.1,-49.9,-856.3,-49.8,-857.4,-49.2,-861.7,-43.8,-861.3,-41.6],[-788.3,-75.9,-787,-74.3,-785.3,-74,-771,-78.1,-770,-79.2,-769.8,-80.5,-771.6,-86.9,-772.7,-87.8,-774.2,-88,-788.6,-84,-789.5,-83.1,-789.8,-81.6],[-771.4,-65.9,-772.7,-67.3,-774.5,-67.5,-793,-60.8,-794,-59.6,-794.2,-58.4,-792.1,-52.4,-791,-51.4,-789.3,-51.3,-770.8,-58,-769.8,-59.1,-769.5,-60.4],[-799,-73,-798.1,-71.6,-796.5,-71,-789.7,-72.4,-788.4,-73.1,-787.7,-75.2,-789,-81.7,-789.7,-82.7,-791.8,-83.5,-798.5,-82.1,-799.6,-81.4,-800.3,-79.3],[-801.2,-63.8,-800.3,-62.5,-798.6,-62,-792.5,-63.5,-791.4,-64.2,-790.8,-66.4,-792.2,-71.7,-792.9,-72.7,-795,-73.4,-800.9,-71.8,-802,-71.1,-802.6,-69.2],[-794.3,-55.8,-795.4,-57.1,-797.1,-57.5,-805.2,-54.7,-806.4,-53.8,-806.8,-51.7,-804.2,-44.1,-803.3,-42.9,-801.1,-42.5,-793.3,-45.2,-792.1,-46.1,-791.7,-48.2],[-817.9,-59.9,-817,-58.4,-815.4,-57.7,-809.5,-58.6,-808.2,-59.4,-807.6,-61.5,-808.7,-68.4,-809.5,-69.7,-811.6,-70.3,-817,-69.4,-818.3,-68.6,-819,-66.8],[-802.5,-52.9,-803.4,-54.4,-804.8,-54.9,-809.5,-54.1,-810.6,-53.4,-811.3,-51.3,-810.3,-46.4,-809.6,-45.3,-807.5,-44.6,-803.4,-45.5,-802.3,-46.1,-801.5,-48],[-830.3,-41.7,-828.6,-41.7,-827.2,-42.8,-825.1,-48.3,-825.3,-50,-826.5,-51.3,-833.7,-54,-835.6,-53.9,-836.9,-52.5,-838.8,-47.4,-838.7,-45.6,-837.5,-44.4],[-831.1,-36.1,-829.4,-36.3,-828.1,-37.5,-826.7,-42.6,-827.3,-44.4,-828.5,-45.3,-839,-48.3,-841.2,-47.7,-841.9,-46.7,-843.3,-42.1,-842.7,-40,-841.5,-39.1],[-818.6,-32.1,-820.1,-32.9,-821.8,-32.5,-827.1,-27.6,-827.8,-26,-827.1,-24.2,-821.2,-17.8,-819.6,-17.2,-817.9,-17.7,-813,-22.3,-812.2,-24.1,-812.7,-25.7],[-834.9,-75.6,-833.2,-75.5,-831.9,-76.4,-829.5,-82.8,-829.8,-84,-830.7,-84.9,-835.4,-86.6,-836.6,-86.3,-837.5,-85.4,-839.8,-79.2,-838.8,-77.2],[-838.1,-62.6,-836.1,-62.5,-834.8,-63.6,-829.4,-75.2,-829.8,-76.4,-830.7,-77.3,-838.1,-80.6,-839.3,-80.3,-840.2,-79.4,-845.6,-67.7,-844.6,-65.8],[-845.7,-53.5,-844.2,-52.9,-842.5,-53.4,-839.6,-56.4,-839.1,-58.1,-839.9,-59.9,-844.6,-64.1,-846.3,-64.6,-847.9,-63.9,-850.4,-61.2,-851,-59.4,-850.4,-57.8],[-852.8,-43.1,-851.2,-42.6,-849.5,-43.3,-844.5,-50.1,-844.4,-51.4,-844.9,-52.5,-848.7,-55.4,-850,-55.6,-851.3,-54.9,-856.4,-48.1,-856.5,-46.8,-856,-45.7],[-820.8,-7.1,-822.2,-8.1,-823.7,-8.1,-828.6,-4.3,-828.9,-3.1,-828.5,-1.9,-825.2,2.3,-824,2.6,-822.7,2.2,-818.3,-1.3,-818.3,-3.5],[-815.7,-5.6,-817.1,-6.5,-818.9,-6.3,-823.7,-2.5,-824.4,-1.2,-823.9,.9,-819.7,6.3,-818.4,7,-816.3,6.5,-811.8,3,-811.1,1.7,-811.5,-.2],[-818,-9.2,-819.4,-10.1,-820.9,-10.1,-824.3,-7.6,-825,-6.6,-824.8,-4.4,-822.2,-.8,-821.1,-.1,-818.9,-.3,-815.9,-2.5,-815.2,-3.6,-815.3,-5.6],[-813.6,-10.8,-815.1,-11.7,-816.8,-11.4,-820.8,-8.3,-821.6,-6.5,-821.2,-5,-815.3,2.5,-813.4,3.4,-811.9,3,-808.2,.1,-807.3,-1.8,-807.7,-3.3],[-816.5,-24.5,-815.3,-23.3,-813.5,-23.2,-805.8,-27,-805.2,-28.1,-805.2,-29.3,-807.9,-34.7,-809,-35.3,-810.5,-35.2,-818,-31.5,-818.6,-30.4,-818.6,-29.1],[-817.6,-29.4,-816.3,-28.4,-814.6,-28.4,-806.7,-33.3,-806.3,-34.5,-806.4,-35.8,-809.7,-40.8,-810.8,-41.3,-812.3,-41.1,-819.9,-36.2,-820.4,-35,-820.2,-33.8],[-783.8,-32.1,-785.2,-33.2,-786.9,-33.2,-797.1,-26.8,-797.7,-25.7,-797.6,-24.2,-794.7,-19.5,-793.3,-18.9,-791.8,-19.2,-781.8,-25.4,-781.3,-26.5,-781.3,-27.8],[-779.3,-35.9,-780.7,-36.9,-782.5,-36.8,-787.4,-33.4,-788.1,-32.3,-787.9,-30.1,-784.8,-25.6,-783.7,-24.9,-781.5,-25.1,-776.8,-28.4,-776.1,-29.4,-776.2,-31.4],[-1007.8,-2.6,-1008.7,-.9,-1008.3,.8,-999.4,11.2,-998.1,11.4,-996.9,10.9,-989.8,4.7,-989.7,3.5,-990.1,2.3,-999,-8.1,-1000.2,-8.3,-1001.4,-7.8],[-997.4,8.5,-998.3,9.9,-998,11.7,-994.8,15.8,-993.2,16.5,-991.5,16.1,-985.6,11.3,-984.7,9.6,-985.2,7.8,-988.3,4.1,-989.9,3.3,-991.6,3.7],[-985.1,32.9,-984.3,31.1,-984.7,29.4,-997.9,14.7,-999.4,14.4,-1000.6,14.9,-1008.8,22.3,-1009.1,23.8,-1008.6,25,-995.5,39.8,-994,40,-992.8,39.6],[-991,154.5,-992.3,153,-994,152.8,-1010.5,158.5,-1011.2,159.6,-1011.2,160.9,-1007.5,171.3,-1006.4,171.9,-1005.1,171.9,-988.6,166.2,-988,165.1,-988,163.9],[-994,142.8,-992.8,144,-991,144.2,-984.1,141.1,-982.9,139.8,-982.9,138,-987.1,128.5,-988.5,127.2,-990.5,127.3,-997,130.2,-998.2,131.5,-998.2,133.3],[-976.8,144.8,-978.2,143.8,-979.9,143.9,-988.4,149.7,-988.9,150.9,-988.7,152.1,-984.9,157.6,-983.5,158,-982.3,157.7,-974,152,-973.5,150.8,-973.7,149.6],[-951.2,129.5,-952.8,128.9,-954.5,129.5,-958.3,133.9,-958.7,135.8,-958,137.1,-950.3,143.7,-948.2,144.2,-946.9,143.5,-943.4,139.5,-942.9,137.4,-943.6,136.1],[-949.1,125.1,-950.8,124.6,-952.4,125.3,-955.5,129.4,-955.6,131.4,-954.8,132.6,-945.8,139.3,-943.6,139.6,-942.6,138.9,-939.7,135.1,-939.5,132.9,-940.4,131.7],[-942.4,117.1,-944,116.7,-945.6,117.4,-951,125.4,-951.5,126.8,-950.5,128.8,-943.7,133.4,-942.3,133.8,-940.3,132.9,-935.1,125.1,-934.6,123.7,-935.6,121.7],[-947.1,108,-948.7,108.6,-949.6,110.1,-949.7,115.5,-948.8,117.3,-947.4,117.9,-938.4,117.9,-936.4,117,-935.8,115.6,-935.7,110.7,-936.7,108.7,-938.1,108.1],[-957.3,112.7,-955.7,112.1,-954.7,110.6,-954.6,104.1,-955.3,102.5,-957,101.7,-965.5,101.5,-967.1,102.2,-967.8,103.8,-968,109.9,-967.3,111.7,-965.7,112.4],[-946,100.6,-947.6,101.2,-948.5,102.7,-948.4,109.6,-947.7,111.2,-946.1,111.9,-937.3,111.8,-935.5,111,-934.8,109.2,-934.9,102.8,-935.7,101.2,-937.3,100.5],[-948.4,95.8,-950.2,96.6,-950.9,98.2,-950.6,103,-949.2,104.7,-936.8,104.5,-935.6,104,-934.8,103.1,-934.7,97.6,-935.2,96.5,-936.1,95.6],[-956.1,104.6,-954.4,103.7,-953.8,102.1,-954.7,93.5,-955.6,92,-957.2,91.4,-967.3,92.3,-969,93.3,-969.6,95.1,-968.8,103.5,-967.9,105,-966.2,105.6],[-955.4,81.6,-953.6,80.8,-952.9,79.2,-953.1,73.8,-954.2,72.2,-955.6,71.8,-966.7,72,-968.8,73.2,-969.2,74.4,-969.1,79.5,-967.9,81.4,-966.5,81.8],[-957.1,67.6,-955.5,67,-954.7,65.5,-954.8,60,-955.9,58.4,-957.3,58,-968.7,58.3,-970.5,59.5,-970.9,60.7,-970.8,65.6,-969.6,67.5,-968.2,67.9],[-956.7,38.3,-956,36.8,-956.4,35.1,-960.4,30.8,-961.7,30.2,-963.8,30.9,-968.6,35.5,-969.2,36.9,-968.5,38.9,-964.8,42.8,-963.5,43.4,-961.5,42.9],[-923.3,-18.6,-925.2,-18.5,-926.4,-17.3,-932.3,.5,-931.8,1.9,-930.8,2.7,-921.4,5.7,-920.2,5.3,-919.2,4.2,-913.3,-13.5,-913.8,-14.9,-914.8,-15.7],[-945,-83,-943.3,-82.8,-941.8,-83.7,-939.9,-87.6,-940,-89.4,-941,-90.5,-947.1,-93.6,-949.3,-93.7,-950.4,-92.7,-952.2,-89.2,-952.1,-87.2,-951.1,-86.1],[-970.7,169.4,-969.1,169.8,-967.4,169.1,-962.8,162.3,-962.8,161.1,-963.4,160,-968.1,156.8,-969.4,156.8,-970.7,157.6,-975.2,164.2,-975.2,165.5,-974.5,166.6],[-957.9,169.6,-959.5,169.2,-961.1,169.9,-965.4,176.2,-965.3,177.5,-964.6,178.5,-959.3,182,-958,181.8,-957,181.1,-952.9,174.9,-953.5,172.8],[-974.3,174.7,-972.7,175.3,-971,174.7,-967.6,170.5,-967.2,169.3,-968,167.2,-972.4,163.7,-973.6,163.3,-975.7,164,-978.9,168,-979.3,169.2,-978.7,171.1],[-979.2,182.6,-977.5,183.1,-975.9,182.6,-970.4,176,-969.9,174.7,-970.6,172.6,-976.1,168,-977.3,167.6,-979.4,168.3,-984.7,174.7,-985.3,176,-984.5,178.1],[-967.5,178.9,-969.4,178.4,-970.9,179.3,-981.8,194,-981.8,195.5,-981.1,196.5,-973.2,202.2,-971.9,202.3,-970.6,201.5,-959.7,186.8,-959.8,185.3,-960.5,184.2],[-1e3,198.3,-998.4,198.9,-996.8,198.4,-993.7,195.2,-993.2,193.5,-994,191.8,-999.2,187,-1000.9,186.5,-1002.5,187.1,-1005.2,190,-1005.8,191.9,-1005.2,193.5],[-997.8,205.6,-996.1,206,-994.7,205.4,-991.2,200.1,-991.4,198.8,-992.1,197.8,-996.7,195,-997.9,195.2,-998.9,195.9,-1002.1,200.9,-1001.4,203],[-966.7,114.6,-968.3,115,-969.4,116.4,-970.4,124,-970,125.5,-968.2,126.6,-960.7,127.6,-959.2,127.1,-958,125.3,-957.2,118.2,-957.6,116.7,-959.2,115.6],[-927.6,468.3,-929.3,468.1,-930.7,469.1,-936,480.8,-935.7,482,-934.9,483,-928.4,485.9,-927.2,485.6,-926.1,484.6,-920.9,473.1,-921.2,471.9,-922,470.9],[-960.2,498.5,-958.2,498.8,-956.8,497.9,-946.7,481.6,-946.9,480.4,-947.7,479.4,-958.4,472.9,-959.7,473.1,-960.7,473.9,-970.7,490.1,-970.5,491.4,-969.7,492.4],[-969.2,511.6,-967.5,511.9,-965.9,511.2,-961.2,504.1,-960.7,502.7,-961.7,500.7,-968.1,496.4,-969.5,496,-971.5,497,-976.1,503.9,-976.5,505.3,-975.5,507.3],[-956.4,547.1,-956.6,549,-955.6,550.5,-942.3,557.6,-941.1,557.3,-940.1,556.5,-935.5,547.8,-935.8,546.6,-936.7,545.6,-950,538.5,-951.2,538.8,-952.2,539.6],[-943.7,563.9,-943.6,562,-944.7,560.6,-954.3,556.1,-956,555.9,-957.7,557.3,-962.3,567.1,-962.5,568.7,-961.1,570.4,-951.7,574.9,-950,575.1,-948.4,573.9],[-928.9,578.1,-928.4,576.2,-929.2,574.6,-934.9,570.4,-936.9,570.1,-938.3,571,-944.6,579.4,-945,581.6,-944.2,582.9,-938.7,587,-936.6,587.4,-935.1,586.5],[-1078.5,548.6,-1080.2,548.7,-1081.4,550,-1082.5,554.5,-1081.9,556.4,-1080.6,557.1,-1072,559.3,-1069.9,558.7,-1069.2,557.6,-1068.1,553.6,-1068.8,551.5,-1070,550.7],[-1087.6,639.2,-1087.6,637.5,-1088.7,636.2,-1097.1,633.1,-1098.3,633.4,-1099.2,634.3,-1101,639.4,-1100.5,640.8,-1099.6,641.6,-1091.4,644.6,-1089.4,643.5],[-1096.7,596.7,-1098.3,596.6,-1099.8,597.6,-1101.5,601.2,-1101.4,603,-1100.4,604.1,-1094.5,606.9,-1092.3,606.9,-1091.2,605.9,-1089.6,602.7,-1089.7,600.7,-1090.8,599.5],[-1093.2,591.4,-1094.9,591.5,-1096.1,592.4,-1097.8,597.3,-1097.8,598.5,-1096.3,600.2,-1091.7,601.8,-1090.4,601.7,-1088.8,600.3,-1087.3,595.8,-1087.3,594.6,-1088.5,593],[-1081.3,558.5,-1083.2,558.4,-1084.6,559.5,-1087.1,564.9,-1086.8,567.1,-1085.8,568.1,-1075.5,572.9,-1073.3,572.7,-1072.4,571.8,-1069.9,566.4,-1070.1,564.2,-1071.2,563.2],[-1099.3,571.1,-1097.3,570.9,-1096.1,569.6,-1090,550,-1090.5,548.8,-1091.5,548,-1103.5,544.4,-1104.6,545,-1105.5,546.1,-1111.5,565.6,-1111,566.8,-1110,567.6],[-1090.9,549.4,-1088.9,549.4,-1087.6,548.2,-1085.6,542.9,-1086,540.9,-1087.1,540,-1097.6,535.8,-1099.8,536.2,-1100.7,537.1,-1102.7,542.2,-1102.3,544.4,-1101.2,545.3],[-1077.7,533.5,-1079.7,533.8,-1080.8,535.2,-1083.2,544.5,-1082.9,546.3,-1081.5,547.4,-1070.6,550.2,-1068.6,549.9,-1067.5,548.4,-1065.1,539.2,-1065.4,537.5,-1066.8,536.4],[-1071.8,521.5,-1073.7,521.6,-1074.9,522.8,-1078.8,533.4,-1078.8,535,-1077.2,536.6,-1066.8,540.4,-1065.1,540.4,-1063.5,538.9,-1059.8,528.5,-1059.8,526.8,-1061.1,525.3],[-1080.4,515.9,-1078.7,515.8,-1077.4,514.7,-1075,507.2,-1075,505.7,-1076.5,504.1,-1083.2,501.9,-1084.5,502,-1086.2,503.5,-1088.4,510.7,-1088.4,512.2,-1087,513.9],[-1069.1,506.1,-1067.1,505.8,-1066,504.5,-1063.5,495.6,-1063.7,493.9,-1065.3,492.6,-1076.1,489.6,-1077.9,489.9,-1079,491.2,-1081.5,499.9,-1081.3,501.8,-1079.9,503],[-1060.9,497.9,-1059.2,497.9,-1057.8,496.8,-1055.4,490.5,-1055.7,488.5,-1057,487.4,-1067,483.7,-1069.1,483.9,-1070.2,485,-1072.4,490.9,-1072.2,493.1,-1070.9,494.2],[-1050.8,489.8,-1052.5,489.9,-1053.8,491,-1055.6,496.8,-1055.5,498.3,-1053.9,499.8,-1047,501.9,-1045.5,501.8,-1044,500.2,-1042.3,494.9,-1042.5,493.4,-1043.9,492],[-1056.6,481,-1054.9,481,-1053.5,479.9,-1051.2,474.1,-1051.2,472.8,-1052.6,471.1,-1058.3,468.9,-1059.5,468.9,-1061.3,470.2,-1063.4,475.8,-1063.5,477.1,-1062.1,478.9],[-1033.3,425.8,-1033.5,427.4,-1032.8,428.8,-1028.8,431.1,-1027.6,431.3,-1025.6,430.2,-1023.2,425.8,-1023,424.6,-1024.1,422.6,-1027.8,420.6,-1029,420.4,-1030.8,421.3],[-1139.9,469.8,-1141.6,469.7,-1143,470.7,-1145.1,475.6,-1144.7,477.5,-1143.6,478.5,-1133.3,483,-1131.1,482.7,-1130.2,481.8,-1128.3,477.4,-1128.6,475.2,-1129.7,474.2],[-1145.4,460.9,-1143.5,461,-1142.1,459.9,-1136.4,448.7,-1136.2,447.3,-1137.4,445.4,-1145.8,441.1,-1147.2,440.9,-1149.2,442.3,-1154.8,453.3,-1155,454.7,-1153.8,456.6],[-1140.4,474.4,-1142.4,474.3,-1143.8,475.3,-1146.3,480.3,-1146.1,482.3,-1145,483.3,-1135.2,488.4,-1132.8,488.4,-1131.8,487.5,-1129.4,482.8,-1129.5,480.5,-1130.6,479.5],[-1137.8,465.7,-1139.5,465.6,-1140.9,466.7,-1142.7,470.7,-1142.5,472.7,-1141.4,473.8,-1134.4,476.7,-1132.2,476.6,-1131.1,475.5,-1129.6,471.8,-1129.7,469.7,-1130.8,468.6],[-1134.3,460.8,-1136,460.7,-1137.4,461.7,-1139.7,466.8,-1139.7,468.6,-1138.3,470,-1130.9,473.3,-1129.1,473.2,-1127.8,472.1,-1125.7,467.3,-1125.7,465.4,-1126.9,464],[-1133.2,455.8,-1134.9,455.6,-1136.4,456.5,-1138.4,460.5,-1138.2,462.2,-1137.2,463.4,-1130.5,466.7,-1128.3,466.7,-1127.2,465.7,-1125.5,462.2,-1125.5,460.2,-1126.5,459.1],[-1128.8,452.2,-1130.5,452.1,-1131.9,453.1,-1133.8,457.5,-1133.5,459.5,-1132.4,460.4,-1122.5,464.7,-1120.3,464.4,-1119.4,463.5,-1117.7,459.6,-1118,457.4,-1119.1,456.4],[-1126.7,441.2,-1128.7,441.2,-1130,442.3,-1133.8,451.1,-1133.8,452.6,-1132.4,454.2,-1123.1,458.2,-1121.6,458.3,-1119.9,456.8,-1116.2,448.3,-1116.2,446.8,-1117.5,445.2],[-1142.7,445,-1141.1,444.8,-1139.8,443.5,-1138.4,437.2,-1138.6,435.9,-1140.2,434.4,-1145.6,433.2,-1146.9,433.3,-1148.4,434.9,-1149.8,441,-1149.6,442.3,-1148.2,443.7],[-1129.5,413.3,-1131.2,413.6,-1132.4,414.9,-1133.9,423.3,-1133.2,424.4,-1132.1,425,-1126,426,-1124.9,425.3,-1124.3,424.3,-1122.9,416.1,-1124.4,414.4],[-1146.8,419.3,-1145.1,419.1,-1143.8,417.9,-1140.9,406.5,-1141.5,405.4,-1142.5,404.7,-1150.2,402.9,-1151.3,403.4,-1152,404.5,-1154.8,415.6,-1153.5,417.4],[-1125.9,397.4,-1127.6,397.4,-1128.9,398.5,-1130.7,403.5,-1130.6,405.2,-1129.3,406.5,-1122.2,409,-1120.3,408.9,-1119,407.4,-1117.4,402.9,-1117.6,401.1,-1118.8,399.9],[-1137.8,395,-1136.2,394.5,-1135.1,393.1,-1134.6,387.2,-1134.9,386,-1136.8,384.7,-1142.3,384.2,-1143.6,384.6,-1144.9,386.4,-1145.3,392,-1145,393.2,-1143.4,394.4],[-1138,388,-1136,387.8,-1134.9,386.5,-1130.2,370.6,-1130.7,369.1,-1131.6,368.3,-1138.7,366.2,-1140.1,366.7,-1141.1,367.9,-1145.7,383.7,-1145.3,385.2,-1144.3,386],[-980.2,455.1,-981.9,454.9,-983.4,455.8,-986.7,462.3,-986.8,464.1,-985.5,465.6,-977,469.9,-975.2,469.9,-973.8,468.8,-970.7,462.7,-970.6,460.8,-971.6,459.4],[-990.1,472.4,-991.8,472.3,-993.2,473.2,-997.3,482.2,-997.2,483.5,-996.5,484.5,-992.3,486.5,-990.8,486.3,-989.7,485.2,-985.7,476.5,-985.8,475.2,-986.5,474.1],[-1020.5,500.1,-1018.5,500,-1017.3,498.8,-1015.1,493.3,-1015.5,491.1,-1016.7,490.2,-1027.2,486.1,-1029.4,486.5,-1030.2,487.5,-1032.4,493,-1032,495.2,-1030.8,496.1],[-1047.9,601.6,-1049.8,601.4,-1051.2,602.4,-1055.5,610.2,-1055.6,612,-1054.6,613.4,-1044.7,618.9,-1042.8,619.1,-1041.2,617.9,-1037,610.3,-1036.9,608.5,-1038,607.1],[-1053.2,612.2,-1055.1,612.3,-1056.4,613.4,-1062,626.9,-1062.1,628.4,-1060.8,630.1,-1050.3,634.5,-1048.9,634.6,-1047,633.1,-1041.5,619.8,-1041.4,618.3,-1042.7,616.6],[-1103.2,676.7,-1101.5,676.7,-1100.1,675.7,-1096.9,667.9,-1096.8,666.4,-1098.1,664.6,-1105,661.8,-1106.3,661.8,-1108,663.1,-1111.1,670.7,-1111.2,672.2,-1109.9,674],[-1015.9,622.5,-1015.7,620.8,-1016.6,619.3,-1021.3,616.9,-1023.1,616.8,-1024.5,617.9,-1028.1,625,-1028.2,627,-1027,628.4,-1022.7,630.6,-1020.9,630.7,-1019.5,629.6],[-996.3,617.2,-996.6,618.9,-995.8,620.4,-990.2,623.6,-988.7,623.8,-986.9,622.6,-983,615.8,-982.9,614.3,-984.1,612.6,-989.3,609.6,-990.8,609.4,-992.5,610.5],[-1040.4,600.8,-1040.4,602.7,-1039.3,604,-1029.9,608.3,-1028.4,608.4,-1026.7,607,-1022.5,597.7,-1022.4,596.2,-1023.8,594.5,-1033,590.3,-1034.5,590.2,-1036.1,591.5],[-1005.7,627.8,-1005.8,626.1,-1006.9,624.7,-1011.8,622.9,-1013.6,623.1,-1014.9,624.5,-1017.5,631.9,-1017.3,633.7,-1016.1,634.9,-1011.5,636.5,-1009.6,636.4,-1008.4,635.2],[-994.8,633.8,-994.6,632.2,-995.5,630.7,-1001.5,627.4,-1003.2,627.4,-1004.7,628.6,-1008.8,636.4,-1008.9,638.1,-1007.9,639.5,-1002.3,642.5,-1000.3,642.7,-998.9,641.6],[-932.1,641.6,-933.9,641,-935.5,641.7,-941.1,648.1,-941.6,649.8,-940.9,651.4,-932.4,658.9,-930.6,659.5,-929,658.8,-923.5,652.5,-922.9,650.6,-923.6,649],[-939.2,634.7,-937.6,635,-936,634.3,-933.6,630.7,-933.3,629.2,-934.4,627.3,-939,624.3,-940.5,624,-942.2,625,-944.5,628.4,-944.7,629.9,-943.8,631.7],[-915.4,628.9,-917,628.3,-918.6,628.9,-924.9,636.1,-925.5,637.5,-924.8,639.6,-919,644.5,-917.6,645.1,-915.5,644.4,-909.5,637.4,-908.9,636,-909.6,633.9],[-939.4,618.7,-937.5,619.2,-935.9,618.5,-927.6,608.2,-927,606.9,-927.8,604.8,-935.7,598.4,-937,597.8,-939.3,598.7,-947.5,608.8,-948,610.2,-947.2,612.3],[-909.4,613.2,-911,612.8,-912.6,613.5,-916,618.6,-916.3,620.1,-915.2,621.9,-909.8,625.5,-908.3,625.8,-906.4,624.7,-903.3,620,-903,618.6,-904,616.8],[-904,607.1,-905.9,606.7,-907.4,607.5,-911.4,613.2,-911.6,615.2,-910.7,616.6,-901.6,623,-899.4,623.3,-898.2,622.5,-894.3,617,-893.9,614.9,-894.9,613.5],[-901,601,-902.6,600.6,-904.2,601.2,-907.4,605.4,-907.8,606.7,-906.9,608.7,-902.4,612.1,-901.2,612.5,-899.1,611.6,-896.1,607.6,-895.7,606.4,-896.4,604.5],[-896.2,594.5,-897.9,594.1,-899.5,594.8,-903.3,600.3,-903.5,602.2,-902.5,603.6,-893.3,609.9,-891.2,610.3,-889.9,609.4,-886.4,604.4,-886.1,602.2,-887.1,600.8],[-909.7,593,-908,593.4,-906.4,592.7,-900.6,584.2,-900.7,583,-901.3,581.9,-906.5,578.4,-908,578.5,-909,579.2,-914.6,587.5,-914.6,588.8,-914,589.9],[-1013,571.8,-1012.8,570.1,-1013.7,568.6,-1022.5,564.1,-1024,563.9,-1025.9,565,-1029.4,571.9,-1029.6,573.4,-1028.4,575.3,-1019.8,579.6,-1018.4,579.9,-1016.5,578.7],[-983.9,580.4,-984,578.7,-985.2,577.4,-994.4,575.1,-995.6,575.6,-996.4,576.5,-997.8,582.1,-997.3,583.3,-996.1,584.2,-987.2,586.5,-986,586,-985.2,585],[-985.2,570.5,-985.4,572.2,-984.3,573.7,-974.2,577.9,-973,577.5,-972.1,576.6,-969,568.9,-969.4,567.7,-970.3,566.8,-980.3,562.7,-982.2,563.8],[-1004.3,591.6,-1004.7,589.7,-1006,588.6,-1018.9,585.4,-1020.4,585.5,-1021.9,587.1,-1024.6,598.1,-1024.5,599.6,-1022.7,601.2,-1010,604.3,-1008.6,604.2,-1007,602.6],[-995,582.7,-996.7,582.6,-998.2,583.6,-1000.8,589.1,-1000.8,590.9,-999.5,592.3,-991.9,595.9,-990.1,595.9,-988.8,594.8,-986.3,589.6,-986.3,587.6,-987.4,586.3],[-1021.6,457.8,-1021.6,459.7,-1020.3,461,-1007.2,465.8,-1006,465.3,-1005.2,464.3,-1002.3,455.9,-1002.7,454.8,-1003.7,453.9,-1016.8,449.2,-1018,449.6,-1018.8,450.6],[-934.9,593.7,-935.2,595.4,-934.4,596.9,-928.8,600.3,-926.8,600.4,-925.5,599.3,-919.8,589.8,-919.6,587.6,-920.5,586.4,-925.7,583.3,-927.9,583.1,-929.2,584.2],[-940.8,601.3,-940.2,599.7,-940.8,598,-944.9,594.6,-946.6,594.2,-948.3,595,-953.4,601.3,-953.9,603,-953.1,604.6,-949.4,607.7,-947.5,608.2,-946,607.5],[-950,586,-950.5,587.6,-949.9,589.2,-945.1,593.1,-943.9,593.5,-941.8,592.7,-938.1,588,-937.7,586.8,-938.5,584.7,-943.1,581.1,-944.3,580.7,-946.2,581.3],[-949.1,604.5,-948.6,602.6,-949.4,601.1,-956,596.1,-957.7,595.8,-959.4,596.8,-966.2,605.8,-966.5,607.5,-965.7,609.1,-959.3,613.9,-957.4,614.3,-955.9,613.5],[-949.5,653.5,-949.2,651.8,-949.9,650.3,-957.7,645.2,-959.1,644.9,-961,646,-966.1,653.8,-966.4,655.3,-965.3,657.1,-957.9,661.9,-956.4,662.2,-954.6,661.3],[-965.4,646.6,-965.4,644.7,-966.5,643.3,-975.3,639.2,-977,639.2,-978.4,640.4,-983.2,650.6,-983.2,652.6,-981.9,654,-973.3,658,-971.6,658,-970.2,656.8],[-970.7,625.3,-971.4,626.9,-970.9,628.6,-967.6,631.8,-966,632.3,-964.3,631.7,-960.1,627.3,-959.4,625.5,-960.1,623.7,-963.1,620.9,-964.8,620.3,-966.4,620.9],[-974.5,641.9,-974.4,640,-975.5,638.6,-983.2,635,-984.9,635.1,-986.3,636.2,-991.1,646.4,-991.1,648.3,-990,649.7,-982.6,653.2,-980.6,653.3,-979.3,652.2],[-862.4,598.2,-863.9,597.5,-865.6,598.1,-869.6,602.6,-870.1,604,-869.3,606,-864,610.7,-862.6,611.2,-860.6,610.3,-856.9,606.2,-856.4,604.7,-857.1,602.9],[-855,601.2,-856.5,600.5,-858.2,601,-865.6,609.3,-865.7,610.5,-865.2,611.7,-860,616.3,-858.7,616.5,-857.4,615.8,-850.2,607.7,-850,606.5,-850.5,605.3],[-879.9,609.2,-878,609.6,-876.5,608.8,-868.2,597.1,-868.2,595.8,-868.8,594.7,-874.6,590.7,-875.9,590.7,-877.2,591.4,-885.5,603.2,-885.5,604.4,-884.9,605.5],[-886.6,605.8,-885,606.4,-883.3,605.8,-875.3,595.5,-875.2,594,-875.7,592.9,-880.3,589.4,-881.8,589.2,-883.1,590,-891,600,-891.1,601.3,-890.7,602.5],[-867.2,604.4,-868.8,604.1,-870.4,604.9,-874.9,612.5,-874.8,613.8,-874.1,614.9,-868.9,617.9,-867.4,617.7,-866.4,616.9,-862,609.4,-862.2,608.2,-862.9,607.1],[-866.4,613.5,-867.9,612.9,-869.6,613.5,-873.2,617.5,-873.4,619.5,-872.7,620.7,-864.2,628.1,-862,628.5,-860.9,627.9,-857.7,624.3,-857.3,622.1,-858.1,620.8],[-883.3,615.9,-881.7,616.2,-880.1,615.4,-876.9,610.1,-876.7,608.6,-877.9,606.8,-884,603.2,-885.5,603,-887.3,604.2,-890.2,609.1,-890.4,610.6,-889.4,612.3],[-895.9,618.1,-894.3,618.7,-892.7,618.1,-889,613.5,-888.6,612.3,-889.4,610.2,-894.1,606.5,-895.3,606.1,-897.4,606.9,-900.9,611.3,-901.3,612.5,-900.7,614.4],[-871.6,621,-873.2,620.5,-874.8,621.1,-880.8,628.7,-881.4,630,-880.6,632.1,-873.7,637.5,-872.3,638.1,-870.3,637.3,-864.4,629.9,-863.9,628.5,-864.7,626.5],[-881.3,629,-883,628.7,-884.3,629.4,-886.9,633.4,-887.1,634.6,-886,636.6,-881.7,639.1,-880.5,639.4,-878.5,638.3,-876.4,634.7,-876.1,633.4,-877,631.6],[-894.3,634.1,-892.7,634.3,-891.1,633.4,-888.4,628.5,-888.2,626.7,-889.3,625.3,-896.6,621.2,-898.5,621,-899.9,622,-902.5,626.6,-902.7,628.6,-901.7,630],[-876.6,633.3,-878.2,632.8,-879.6,633.3,-882.2,636.7,-882.6,638.1,-881.6,640,-877.4,643.1,-875.9,643.5,-874.1,642.6,-871.9,639.7,-871.6,638.2,-872.4,636.4],[-884.7,632.6,-886.3,632.3,-887.9,633,-890.7,637.3,-890.7,639.3,-889.8,640.5,-881,646.3,-878.7,646.4,-877.7,645.6,-875.1,641.7,-875.1,639.5,-876,638.4],[-887.7,636.9,-889.5,636.5,-891.1,637.3,-894.3,641.9,-894.4,643.9,-893.5,645.1,-884.7,651.4,-882.5,651.6,-881.4,650.9,-878.3,646.5,-878.1,644.3,-879,643.1],[-907.3,651.9,-905.6,652.3,-904,651.5,-897.4,640.7,-897.4,639.5,-898.1,638.4,-904.2,634.7,-905.7,634.9,-906.7,635.7,-913.2,646.2,-913.1,647.5,-912.4,648.6],[-891.7,645.4,-893.4,645.1,-894.9,645.9,-899.7,654.7,-899.4,655.9,-898.6,656.9,-892.7,659.9,-891.5,659.7,-890.5,658.9,-885.9,650.3,-886.8,648.3],[-913.1,664.3,-911.2,664.8,-909.7,664,-903.3,655.3,-902.8,653.9,-903.6,651.8,-910.5,646.7,-911.9,646.3,-914,647.1,-920.4,655.8,-920.9,657.2,-920,659.2],[-855.2,587.9,-856.8,587.4,-858.5,588,-862.4,592.9,-862.8,594.8,-862.1,596.1,-853.9,602.6,-851.8,603.1,-850.5,602.4,-846.9,597.9,-846.4,595.7,-847.1,594.4],[-861.8,581.2,-860.2,581.5,-858.6,580.7,-856.4,577.2,-856.2,575.5,-857.3,573.9,-863,570.4,-864.7,570.2,-866.3,571.3,-868.2,574.4,-868.4,576.2,-867.5,577.7],[-856.4,572.9,-854.7,573.3,-853.1,572.6,-849.6,567.9,-849.3,566.5,-850.3,564.6,-855.4,560.8,-856.9,560.4,-858.8,561.4,-862,565.8,-862.4,567.3,-861.5,569.1],[-855.7,553.8,-854.1,554.3,-852.5,553.5,-849.3,549.1,-848.9,547.6,-850,545.7,-855.2,542,-856.7,541.7,-858.6,542.7,-861.5,546.9,-861.8,548.3,-860.9,550.1],[-852.4,396.5,-850.7,396.6,-849.3,395.6,-846.5,388.8,-846.5,387.1,-847.9,385.7,-857.1,381.8,-858.9,381.9,-860.3,383.2,-862.9,389.6,-862.8,391.3,-861.7,392.6],[-855.4,402.5,-853.7,402.6,-852.2,401.7,-849.5,395.9,-849.6,393.9,-850.6,392.8,-859.4,388.6,-861.6,388.7,-862.7,389.7,-865.2,395.1,-865.2,397.2,-864.2,398.4],[-865.5,448.3,-865.4,446.6,-866.4,445.2,-870.4,443.3,-872.4,443.4,-873.5,444.4,-877,452,-876.9,454.2,-875.9,455.3,-872.3,457,-870.1,456.9,-869,455.9],[-858,449.2,-858,447.5,-859.1,446.1,-866.2,443.6,-867.7,443.7,-869.2,445.2,-871.7,452.2,-871.6,453.7,-870.1,455.3,-863.5,457.6,-862,457.5,-860.5,456.2],[-847.6,455.1,-847.5,453.2,-848.7,451.8,-858.2,447.6,-859.9,447.5,-861.6,448.9,-866.1,459,-866.2,460.7,-864.8,462.4,-855.2,466.6,-853.7,466.7,-852.2,465.4],[-888.1,434.8,-888.1,433.1,-889.2,431.7,-894.3,429.8,-896,430,-897.3,431.2,-900,438.5,-899.9,440.4,-898.7,441.7,-894,443.4,-892.1,443.3,-890.8,442.1],[-892.3,425.5,-892.4,427.2,-891.4,428.7,-885.1,431.5,-883.1,431.3,-881.9,430.1,-877.4,419.9,-877.5,417.8,-878.6,416.7,-884.5,414.1,-886.6,414.1,-887.8,415.4],[-883.2,436.8,-883.1,435.1,-883.9,433.8,-888.1,431.8,-889.4,431.6,-891.2,432.9,-893.4,437.5,-893.5,438.8,-892.2,440.6,-888.4,442.4,-887.2,442.5,-885.5,441.5],[-873.8,443.4,-873.8,441.7,-874.7,440.5,-881.2,438.5,-882.4,439,-883.2,440,-884.6,445.1,-884.1,446.2,-883.1,447,-877.1,448.8,-875.2,447.5],[-1042.6,399.9,-1040.9,400.1,-1039.5,399.1,-1036.9,393.8,-1036.8,392.5,-1038,390.7,-1042.9,388.4,-1044.2,388.3,-1046,389.5,-1048.4,394.6,-1048.5,395.9,-1047.5,397.6],[-1042.3,406.1,-1040.6,406.3,-1039.1,405.4,-1036.8,400.9,-1037,398.9,-1038,397.8,-1046.6,393.4,-1048.8,393.5,-1049.7,394.4,-1051.9,398.4,-1051.7,400.7,-1050.7,401.7],[-886,578.7,-886.4,580.4,-885.6,581.9,-879.5,585.7,-878,585.9,-876.2,584.8,-872.3,578.5,-872.1,577,-873.3,575.2,-878.9,571.7,-880.4,571.4,-882.1,572.4],[-878,583.4,-878.5,585.1,-877.8,586.7,-873.2,589.9,-871.5,590.3,-870,589.4,-865.3,582.9,-864.9,581,-865.9,579.4,-870.1,576.4,-871.9,576.1,-873.4,576.9],[-1109.1,421,-1110.8,421.2,-1112.1,422.4,-1113.3,426.7,-1112.7,428.6,-1111.5,429.4,-1102.3,432,-1100.2,431.4,-1099.4,430.4,-1098.3,426.5,-1098.9,424.4,-1100.1,423.6],[-1118.4,422.4,-1116.7,422.6,-1115.4,421.9,-1112.8,416.3,-1113.8,414.3,-1118.6,412.1,-1119.8,412.4,-1120.8,413.3,-1123.1,418.4,-1122.1,420.4],[-1102,411,-1103.6,411.3,-1104.8,412.7,-1105.6,417.7,-1104.8,419.5,-1103.5,420.2,-1092.4,422,-1090.3,421.2,-1089.7,420.1,-1089,415.5,-1089.8,413.4,-1091.1,412.8],[-1114.4,409.7,-1112.7,409.7,-1111.3,408.6,-1109.7,404.5,-1109.9,402.8,-1111.3,401.5,-1117.3,399.2,-1119,399.4,-1120.3,400.6,-1121.6,404.3,-1121.6,406.2,-1120.3,407.5],[-1102.3,402,-1104.2,402.3,-1105.3,403.6,-1106.8,409.2,-1106.1,411.1,-1104.9,411.9,-1094,414.8,-1091.8,414.1,-1091.1,413.1,-1089.7,407.8,-1090.3,405.6,-1091.5,404.9],[-1111.7,399.6,-1110,399.5,-1108.7,398.4,-1107.1,393.5,-1107.3,391.8,-1108.7,390.5,-1115.7,388.2,-1117.4,388.4,-1118.6,389.7,-1120.1,394.1,-1120,396.1,-1118.7,397.3],[-1097.6,394.6,-1099.1,395.4,-1099.7,396.8,-1098.5,402.4,-1096.5,403.5,-1091.3,402.3,-1090.5,401.3,-1090.3,400.1,-1091.5,395,-1093.4,393.9],[-1110.2,394.1,-1108.5,394.3,-1107.1,393.3,-1105.1,389.2,-1105.2,387.2,-1106.2,386.1,-1113.8,382.5,-1116,382.6,-1117.1,383.6,-1118.8,387.3,-1118.8,389.4,-1117.8,390.6],[-1037.4,382,-1024.2,389.3,-1008.7,360.8,-998.6,330.3,-989.2,308.5,-968.8,265.5,-952.8,238.4,-950.7,236,-921.4,209.6,-888.7,187,-897.3,174.6,-930.6,197.7,-961.3,225.2,-965,229.6,-984.1,262,-1002.9,302.2,-1012.6,324.7,-1022.6,355],[-924.8,140.6,-931.6,148,-919.9,158.8,-891.3,186.9,-855.9,219.3,-849.1,211.9,-884.5,179.6,-913,151.6],[-982.1,434.6,-968.9,441.6,-935.1,378,-887.2,286.3,-867.9,256.3,-826.7,202.3,-824.2,198.3,-818.4,187.6,-831.6,180.5,-839,193.7,-856,215.6,-880.3,247.8,-902.1,282.2,-948.4,371],[-1048.5,413.6,-1039.7,418.4,-1024.3,390.4,-1033.1,385.6],[-1106.3,387.8,-1099.1,387.8,-1099.5,348.3,-1098.5,345.3,-1084.3,308.3,-1069.7,284.6,-1053.9,256.3,-1042.8,221.4,-1039.3,197.4,-1037.8,188.9,-1039.7,180.3,-1041.9,172.5,-1048.8,174.5,-1045,189.1,-1046.4,196.3,-1049.8,219.9,-1060.5,253.6,-1075.9,281.1,-1090.7,305.1,-1105.2,342.7,-1106.7,347.3],[-1096.4,223.5,-1100.4,229.5,-1060.6,256.1,-1036,276.1,-1031.4,270.6,-1056.4,250.2],[-896.2,288.5,-901,294.9,-862.5,323.6,-830,347,-825.3,340.5,-857.7,317.1],[-1135.2,336.3,-1129.4,332.7,-1131,330.4,-1130.7,328,-1105,265.4,-1096.6,238.3,-1094.8,226.5,-1088.3,208.1,-1076.7,183.1,-1058.7,151.9,-1064.6,148.5,-1082.6,179.8,-1094.6,205.5,-1101.4,224.8,-1103.2,236.7,-1111.3,263,-1137.3,326.2,-1137.6,331.8],[-1011.3,356,-1015.1,363.6,-954.3,394,-950.5,386.5],[-855.5,323.1,-861.9,319.7,-914,418.8,-934.1,453.2,-942,467.2,-935.7,470.8,-907.7,422.3],[-861.6,320.1,-855.8,322.7,-852.5,315.6,-835,284.1,-826.6,266,-810.8,238.5,-801.4,225.7,-761.2,161.3,-748.7,145.9,-753.6,141.9,-766.4,157.6,-806.7,222.1,-816.2,235.1,-832.3,263,-840.8,281.2,-858.2,312.7],[-882.7,176.3,-881.8,167.8,-883.2,159.6,-884.4,150.2,-885.3,148.6,-887.1,148.1,-888.5,148.9,-889.2,150.3,-888,160.3,-886.6,168.1,-887.4,175,-889,179.7,-888.9,180.6,-888.4,181.6,-886.7,182.4,-885,181.8,-884.3,180.8],[-888.9,187.2,-896.8,193.5,-910.1,202.8,-910.9,204.5,-910.3,206.2,-908.9,207,-907.1,206.5,-893.9,197.3,-886.1,191.1,-885.4,190.1,-885.2,189,-886.1,187.4,-887.8,186.8]],n7:[[-754,129.8,-735.9,140.8,-710.5,98.7,-697,55.6,-680.4,10.5,-667.5,-41.9,-666.4,-63.4,-669.1,-96.1,-690.2,-94.3,-687.6,-63.2,-688.5,-44.7,-700.5,3.8,-717.1,48.8,-729.7,89.7],[-685.6,-95.5,-673.9,-96.5,-673.9,-99.5,-670.8,-114,-654.8,-163.6,-640.9,-218,-640,-222.2,-632.5,-273.9,-644.2,-275.6,-651.6,-224.3,-652.4,-220.7,-666.2,-166.6,-682.1,-117.2,-685.7,-100.4],[-750.4,119.7,-749.4,119.7,-748.7,119.1,-745.4,110.9,-745.6,109.9,-746.2,109.3,-756.5,105.2,-757.6,105.3,-758.2,106,-761.4,113.9,-761.3,115,-760.6,115.6],[-694.2,-11.3,-693.2,-11.6,-692.7,-12.5,-690.4,-29,-690.8,-30.2,-691.5,-30.5,-720.5,-34.6,-721.7,-34.1,-722.1,-33.4,-724.4,-16.9,-723.9,-15.7,-723.2,-15.4],[-700,-62.4,-695.2,-62.2,-694.2,-62.6,-693.8,-63.4,-693.6,-68.2,-694,-69.3,-694.8,-69.7,-699.7,-69.9,-700.7,-69.5,-701.1,-68.7,-701.3,-63.6,-700.9,-62.8],[-721.6,71.1,-720.5,71,-719.9,70.2,-719.1,66.7,-719.5,65.5,-720.1,65.1,-726.7,63.5,-727.9,63.9,-729.2,68,-728.8,69.2,-728.1,69.6],[-754.4,129.8,-753.4,129.9,-752.7,129.3,-749.2,122.1,-749.1,121,-749.8,120.3,-758.8,115.9,-759.8,115.9,-760.6,116.6,-764,123.7,-764.1,124.7,-763.4,125.5],[-731.8,89.1,-730.8,89.2,-730.1,88.6,-727.5,83.5,-727.4,82.6,-728,81.8,-734,78.7,-735.1,78.7,-735.8,79.2,-738.4,84.2,-738.4,85.2,-737.9,86],[-741.1,102.3,-740,102.4,-739.3,101.8,-736.7,96.7,-736.7,95.6,-737.3,94.9,-744.3,91.4,-745.5,91.4,-746.1,91.9,-748.7,97,-748.7,98.1,-748,98.8],[-736.3,75.3,-735.3,75.2,-734.6,74.6,-731,65.1,-731,64,-731.8,63.3,-742.1,59.4,-743.2,59.4,-743.9,60.2,-747.4,69.6,-747.4,70.6,-746.7,71.4],[-738.3,82.2,-737.3,82.1,-736.6,81.4,-734.9,76.5,-735.2,75.2,-746.1,71.1,-747.5,71.4,-749.6,76.8,-749.3,78.1],[-722.3,66.6,-721.3,66.5,-720.6,65.9,-715.7,52.9,-715.6,52.1,-716.5,51.1,-726.8,47.2,-727.6,47.2,-728.6,48,-733.5,60.9,-733.5,61.7,-732.8,62.7],[-723,37,-722,36.9,-721.3,36.2,-714.4,15.5,-715.3,14.5,-726.4,10.8,-727.5,11.7,-734.4,32.3,-733.6,33.3],[-713.8,2.1,-712.7,2,-712,1.4,-707.4,-9.4,-707.4,-10.3,-708.1,-11.2,-718.3,-15.6,-719.2,-15.6,-720.1,-14.8,-724.7,-4.1,-724.7,-3.2,-724,-2.3],[-718.7,15.6,-717.7,15.6,-717,15,-714.5,9.1,-714.6,8.1,-715.3,7.4,-724,3.7,-725.1,3.8,-725.8,4.4,-728.2,10.1,-728.1,11.3,-727.4,11.9],[-688.7,-40.3,-687.7,-40.6,-687.2,-41.5,-686.1,-57.1,-686.2,-57.8,-687.3,-58.5,-698.3,-59.3,-699.1,-59.2,-699.8,-58.1,-700.9,-42.6,-700.8,-41.8,-699.8,-41.1],[-702.1,74.2,-703.1,74.1,-703.9,74.7,-706.5,79.5,-706.5,80.5,-705.9,81.2,-699.3,84.8,-698.2,84.9,-697.5,84.3,-695,79.7,-694.9,78.5,-695.5,77.8],[-702.3,67.2,-703.3,67.2,-704,67.9,-706.1,72.9,-705.8,74.2,-695,78.7,-693.6,78.5,-691.2,73,-691.5,71.7],[-672.9,-11.1,-673.9,-11.1,-674.6,-10.4,-678.2,-2,-678.2,-1.1,-677.5,-.2,-669.7,3.1,-668.8,3.1,-667.9,2.3,-664.4,-6,-664.3,-6.9,-665,-7.7],[-657.3,-25.9,-658.3,-25.9,-659,-25.3,-663.6,-14.3,-662.9,-13.2,-656.4,-10.6,-655.3,-11.4,-650.8,-22.3,-651.5,-23.4],[-663.6,-29.4,-664.6,-29.4,-665.3,-28.8,-666.7,-25,-666.7,-24.2,-666,-23.3,-661.9,-22.1,-661,-22.8,-659.6,-27.3,-660.4,-28.2],[-664.5,-60.4,-665.4,-60.3,-666.1,-59.7,-667.5,-53.1,-666.6,-52.1,-662.4,-51.2,-661.4,-52.1,-660,-58.6,-660.8,-59.5],[-666.6,-54.1,-667.6,-53.8,-668.2,-53.1,-669.3,-46,-669.2,-45.2,-668.3,-44.4,-663.1,-43.6,-662.4,-43.7,-661.6,-44.7,-660.4,-51.7,-660.5,-52.4,-661.5,-53.2],[-673.7,-87.4,-674.6,-86.8,-674.8,-85.9,-672.2,-73.4,-671.8,-72.7,-670.6,-72.3,-660.8,-74.4,-660.1,-74.7,-659.7,-76,-662.3,-88.4,-662.7,-89.1,-663.8,-89.5],[-725.2,78.9,-724.2,78.8,-723.5,78.1,-722.4,74.7,-722.6,73.6,-723.3,73,-728.7,71.3,-729.8,71.4,-730.4,72,-731.5,75.4,-731.3,76.5,-730.6,77.1],[-687.3,34.3,-688.4,34.2,-689.1,34.8,-693.3,43.1,-692.8,44.4,-689,46.3,-688.2,46.2,-687.6,45.7,-683.4,37.4,-683.9,36.1],[-685.4,28.1,-686.5,28,-687.2,28.6,-689.6,33.5,-689.5,34.7,-688.9,35.2,-680.8,39.2,-679.5,39.1,-679,38.6,-676.6,33.8,-676.7,32.6,-677.3,32],[-682.6,24.5,-683.5,24.4,-684.3,24.8,-686.4,28.8,-686.5,29.6,-685.8,30.6,-681.5,32.9,-680.6,32.9,-679.7,32.2,-677.7,28.5,-677.6,27.7,-678.2,26.8],[-711.6,37.1,-710.7,37.1,-709.9,36.5,-708.5,32.6,-708.4,31.8,-709.2,30.9,-713.3,29.6,-714.2,30.4,-715.7,34.9,-714.9,35.9],[-708.8,29.7,-707.9,29.7,-707.2,29.1,-705.8,25.4,-705.8,24.6,-706.5,23.7,-710.6,22.4,-711.6,23.1,-712.9,27.5,-712.2,28.4],[-707.6,26.2,-706.6,26.2,-705.9,25.6,-704.8,22.6,-704.8,21.8,-705.6,20.9,-709,19.7,-709.8,19.7,-710.6,20.5,-711.6,23.3,-711.6,24.1,-710.9,24.9],[-706.6,23.5,-705.6,23.5,-704.9,22.9,-703.4,18.9,-703.4,18.1,-704.1,17.2,-708.2,15.9,-709.2,16.6,-710.6,20.5,-710.7,21.3,-709.9,22.2],[-705.2,19.7,-704.2,19.7,-703.5,19.1,-702,15.2,-702,14.4,-702.7,13.5,-706.9,12.2,-707.8,13,-709.3,17.5,-708.5,18.5],[-703.8,16,-702.9,16,-702.1,15.4,-700.8,11.1,-701.5,10.2,-705.7,8.9,-706.6,9.7,-707.9,13.8,-707.1,14.8],[-702.6,12.7,-701.7,12.7,-700.9,12.1,-699.4,8.1,-699.3,7.3,-700.1,6.3,-704.2,5,-705.2,5.8,-706.6,9.8,-706.7,10.6,-705.9,11.5],[-701.1,8.9,-700.2,8.9,-699.5,8.3,-698.3,5.2,-698.4,4.4,-699.2,3.5,-702.5,2.3,-703.3,2.3,-704.2,3.1,-705.2,6,-705.2,6.8,-704.5,7.6],[-699.3,4.2,-698.4,4.1,-697.7,3.4,-697.1,.8,-697.3,-.1,-698.1,-.7,-701.6,-1.5,-702.5,-1.3,-703.1,-.6,-703.7,1.8,-703.5,2.8,-702.8,3.4],[-683.2,20.8,-684.2,20.8,-684.9,21.4,-686.1,24.5,-686,25.3,-685.2,26.1,-681.9,27.4,-681.1,27.3,-680.2,26.5,-679.2,23.6,-679.2,22.8,-679.9,22],[-682,17.4,-682.9,17.4,-683.6,18,-685,22.4,-684.3,23.3,-680.2,24.6,-679.2,23.9,-677.9,19.6,-678.6,18.6],[-719.9,109.2,-720.8,109,-721.6,109.4,-723.8,113.1,-724,113.8,-723.4,114.9,-719.6,116.9,-718.6,116.4,-716.2,112.1,-716.8,111],[-716.7,104,-717.6,103.8,-718.4,104.2,-720.6,108.2,-720,109.2,-716.2,111.3,-715.1,110.7,-713.1,106.9,-713.7,105.8],[-699.3,98.3,-699.4,99.3,-698.9,100.1,-693.8,103,-692.8,103,-692.1,102.4,-688.1,95.4,-688,94.3,-688.5,93.6,-693.4,90.8,-694.6,90.7,-695.3,91.3],[-693.6,103.6,-693.7,104.6,-693.2,105.4,-687.4,108.6,-686.5,108.7,-685.5,108,-682.5,102.5,-682.4,101.6,-683.1,100.6,-688.8,97.5,-689.7,97.4,-690.6,98],[-688.9,124.2,-688.8,123.2,-689.4,122.4,-695.6,119.2,-696.8,119.2,-697.3,119.8,-702.5,129.6,-702.4,130.9,-701.9,131.4,-695.9,134.6,-694.6,134.5,-694.1,134],[-682.9,103.9,-683.1,104.8,-682.7,105.7,-679.9,107.6,-678.8,107.8,-678.1,107.2,-674.7,102.3,-674.6,101.2,-675,100.5,-677.6,98.7,-678.8,98.5,-679.5,99],[-686.4,108.8,-686.6,109.7,-686.2,110.5,-683.3,112.6,-682.3,112.7,-681.6,112.3,-678.4,107.7,-678.2,106.6,-678.6,105.9,-681.3,104,-682.5,103.8,-683.2,104.2],[-677.8,126.3,-677.7,125.2,-678.4,124.5,-683.8,122.1,-684.9,122.2,-685.5,122.9,-688.8,130.2,-688.7,131.3,-688.1,132,-682.8,134.3,-681.6,134.3,-681,133.6],[-672.6,116,-672.7,117,-672.2,117.8,-665.3,121.9,-664.2,122,-663.5,121.4,-657.8,111.9,-657.7,110.8,-658.3,110.1,-665,106,-666.2,105.9,-666.9,106.5],[-657.7,88,-657.7,87,-658.3,86.2,-664.6,83.3,-665.8,83.5,-666.3,84,-671,94.1,-670.9,95.4,-670.3,95.9,-664.2,98.7,-662.9,98.6,-662.4,98],[-673.6,79.4,-673.6,78.4,-674.2,77.7,-680,75.4,-681,75.5,-681.6,76.2,-685.2,85,-685.1,86.2,-684.4,86.8,-678.9,89,-677.7,89,-677.1,88.3],[-684.6,56.8,-684.7,57.8,-684.1,58.6,-675.4,63,-674.5,63.2,-673.6,62.5,-669.5,54.5,-669.4,53.6,-670.1,52.7,-678.7,48.3,-679.6,48.2,-680.5,48.8],[-693.1,51.1,-693.2,52.1,-692.6,52.9,-683.9,57.5,-683.2,57.6,-682.1,56.9,-678.6,50.4,-678.4,49.6,-679.2,48.5,-687.7,44,-688.5,43.8,-689.5,44.5],[-658.1,16.9,-658.2,17.9,-657.5,18.7,-644.9,24.5,-644.1,24.6,-643.1,23.8,-639.1,15.2,-639,14.5,-639.8,13.4,-652.3,7.6,-653.1,7.5,-654.1,8.2],[-671.4,26.8,-671.3,25.9,-671.9,25.2,-676.5,23.4,-677.3,23.4,-678.1,24.2,-680.1,29.2,-680.1,30,-679.3,30.9,-674.9,32.6,-674.1,32.5,-673.3,31.8],[-632.1,-30,-631.9,-29,-631.2,-28.4,-622.1,-25.9,-621.1,-26,-620.4,-26.9,-617.5,-37.5,-617.7,-38.6,-618.5,-39.2,-627.5,-41.7,-628.5,-41.5,-629.2,-40.7],[-634,-12.5,-634,-13.5,-634.6,-14.3,-642.4,-18,-643.4,-18.1,-644.2,-17.4,-648.5,-8.6,-648.5,-7.5,-647.8,-6.7,-640.1,-3,-639.1,-3,-638.3,-3.7],[-648.5,-32.8,-648.6,-31.8,-647.9,-31.1,-635.7,-25.6,-634.6,-26.3,-631.1,-34.2,-631.9,-35.4,-644,-40.8,-645.1,-40.1],[-645.3,-19.6,-645.2,-20.7,-645.8,-21.4,-650.3,-23.4,-651.6,-23.2,-656.5,-12.6,-656.3,-11.2,-651.5,-8.8,-650.2,-9],[-656.9,-45.7,-656.8,-44.7,-656.1,-44,-651.4,-42.7,-650.4,-42.9,-649.8,-43.7,-648,-50.2,-648.2,-51.4,-648.8,-51.9,-653.3,-53.2,-654.5,-53,-655,-52.3],[-648.9,-58.2,-649.1,-59.1,-649.9,-59.7,-653.7,-60,-654.5,-59.7,-655.1,-58.7,-655.4,-54.5,-655.1,-53.7,-654.1,-53.1,-650.5,-52.8,-649.8,-53.1,-649.2,-54],[-653.7,-59.1,-654,-60,-654.8,-60.4,-658.9,-60.4,-659.6,-60.2,-660.2,-59.2,-660,-54.6,-658.9,-54,-654.3,-54.2,-653.7,-55.2],[-709.7,-90.2,-710.4,-91,-711.4,-91,-715.7,-89.3,-716.4,-88.2,-712.2,-77.3,-711.1,-76.5,-706.3,-78.2,-705.5,-79.3],[-713.8,-87.5,-714.4,-88.3,-715.4,-88.4,-721.4,-86.6,-722.2,-85.9,-722.2,-85,-719.5,-75.7,-718.7,-74.9,-717.8,-74.8,-712,-76.5,-711.1,-77.3,-711,-78.2],[-720.9,-85,-721.5,-85.8,-722.5,-86,-728.1,-84.2,-728.9,-83.3,-728.9,-82.5,-725.6,-72,-724.7,-71.1,-723.9,-71.1,-718.4,-72.8,-717.6,-73.7,-717.6,-74.5],[-685,-114.1,-684,-114,-683.2,-114.5,-679,-121.4,-678.8,-122.3,-679.5,-123.3,-686,-127.2,-686.9,-127.4,-687.9,-126.8,-692,-119.9,-692.2,-119,-691.6,-118.1],[-683.8,-84.3,-682.9,-84.9,-682.7,-85.9,-685.9,-101.1,-686.4,-101.7,-687.2,-101.9,-693,-100.6,-693.5,-100.1,-693.7,-99.3,-690.5,-84,-689.3,-83.2],[-690.4,-82.5,-689.6,-83.2,-689.5,-84.2,-694.9,-98.5,-695.6,-99,-696.4,-99.1,-700.5,-97.6,-701.1,-96.8,-701.2,-96,-695.8,-81.7,-695.2,-81.2,-694.3,-81],[-679.4,-122.2,-678.4,-122.2,-677.7,-122.8,-674,-130.7,-674.1,-131.7,-674.7,-132.4,-684.7,-137.1,-685.9,-137.1,-686.6,-136.4,-690.1,-128.7,-690.1,-127.6,-689.5,-126.9],[-673.7,-135.5,-672.7,-135.7,-672.1,-136.5,-670.9,-143.6,-671.2,-144.6,-672,-145.1,-682.9,-147,-684,-146.6,-684.5,-145.8,-685.7,-139,-685.4,-137.8,-684.6,-137.4],[-671.5,-143.2,-670.4,-143.4,-669.9,-144.1,-668.6,-149.7,-669,-150.9,-669.7,-151.3,-680.5,-153.6,-681.8,-153.2,-682.1,-152.6,-683.3,-147.1,-682.9,-146,-682.3,-145.6],[-669.7,-149.3,-668.7,-149.4,-668.1,-150.1,-666.5,-155.9,-666.8,-157,-667.5,-157.4,-678.1,-160.3,-679.4,-160,-679.8,-159.4,-681.4,-153.8,-681,-152.6,-680.4,-152.2],[-668,-156.1,-667,-156.1,-666.3,-156.8,-663.9,-162.7,-664.1,-163.9,-664.7,-164.4,-674.9,-168.5,-676.2,-168.4,-676.7,-167.8,-679,-162,-678.9,-160.7,-678.3,-160.2],[-665.3,-173,-664.3,-173.1,-663.6,-173.8,-661.6,-180.1,-661.8,-181.2,-662.5,-181.7,-671.7,-184.7,-672.9,-184.5,-673.4,-183.8,-675.4,-177.7,-675.2,-176.5,-674.5,-176],[-660.7,-180.4,-659.7,-180.7,-659.1,-181.4,-657.8,-187.8,-658.1,-188.9,-658.9,-189.4,-668.5,-191.3,-669.6,-191,-670.1,-190.2,-671.3,-184,-671.1,-182.9,-670.3,-182.4],[-658.7,-192.8,-657.7,-192.9,-657.1,-193.7,-655.7,-199.1,-656,-200.2,-656.8,-200.7,-665.2,-202.8,-666.4,-202.6,-666.9,-201.9,-668.2,-196.6,-668,-195.4,-667.2,-194.9],[-656.1,-198.4,-655.1,-198.6,-654.6,-199.3,-653.5,-204.8,-653.9,-205.9,-654.6,-206.3,-665.4,-208.5,-666.6,-208.1,-667,-207.4,-668.1,-202.1,-667.7,-201,-667,-200.6],[-655,-205.7,-653.9,-205.9,-653.4,-206.7,-652.5,-212.9,-653,-214,-653.7,-214.4,-664.6,-216,-665.8,-215.6,-666.2,-214.8,-667.1,-208.8,-666.6,-207.6,-665.9,-207.3],[-654.9,-213.6,-653.9,-213.9,-653.4,-214.6,-652.2,-223.4,-652.5,-224.4,-653.4,-224.9,-664.3,-226.4,-665.4,-226.1,-665.9,-225.2,-667,-216.6,-666.8,-215.6,-665.9,-215],[-653.4,-237.1,-652.4,-237.4,-651.9,-238.2,-651.2,-243.4,-651.8,-244.6,-663.4,-246.3,-664.7,-245.7,-665.6,-240,-665,-238.8],[-648.5,-242,-647.4,-242.3,-646.9,-243.1,-645.5,-253.2,-645.8,-254.2,-646.7,-254.7,-657.6,-256.2,-658.7,-255.9,-659.2,-255.1,-660.6,-245.1,-660.3,-244.1,-659.4,-243.5],[-683.5,-257,-682.5,-257.3,-682,-258.1,-680.7,-266.5,-681.1,-267.5,-681.9,-268,-692.9,-269.5,-694,-269.2,-694.4,-268.4,-695.6,-260.2,-695.2,-259.1,-694.4,-258.6],[-687,-243.5,-686,-243.8,-685.5,-244.6,-684,-256.2,-684.2,-257.1,-685.2,-257.8,-696.2,-259.1,-697.1,-258.9,-697.7,-257.9,-699.1,-246.3,-698.9,-245.4,-697.9,-244.8],[-670,-105,-671,-104.5,-671.3,-103.7,-671.2,-99.6,-670.3,-98.6,-658.6,-98.9,-657.5,-99.8,-657.6,-104.1,-658.5,-105.2],[-665.2,-112.3,-666.3,-112.1,-666.8,-111.3,-667.7,-105.4,-667.3,-104.3,-666.6,-103.9,-655.7,-102.2,-654.4,-102.6,-654.1,-103.3,-653.2,-109.1,-653.6,-110.2,-654.3,-110.6],[-663.6,-117.5,-664.6,-117.3,-665.1,-116.6,-666.1,-111.9,-665.6,-110.6,-655.1,-108.4,-653.8,-108.9,-652.6,-114.1,-653.2,-115.3],[-657.5,-131.3,-658.5,-131.2,-659.2,-130.5,-661.8,-122.4,-661.6,-121.3,-660.9,-120.7,-650.4,-117.3,-649.2,-117.5,-648.7,-118.2,-646.1,-126.1,-646.2,-127.3,-647,-127.8],[-654.2,-137,-655.3,-136.8,-655.9,-136.1,-657.6,-129.9,-657.3,-128.7,-656.6,-128.3,-646,-125.3,-644.7,-125.6,-644.3,-126.3,-642.6,-132.4,-642.9,-133.6,-643.6,-134],[-656.2,-147.1,-657.3,-147,-657.9,-146.3,-660,-139.2,-659.8,-138.2,-659.1,-137.6,-648.5,-134.4,-647.3,-134.6,-646.8,-135.4,-644.7,-142.2,-644.9,-143.4,-645.6,-144],[-643.6,-214.7,-644.6,-214.5,-645.2,-213.8,-646.1,-209.2,-645.7,-208.2,-645,-207.7,-637.7,-206.3,-636.6,-206.6,-636.1,-207.3,-635.3,-211.7,-635.6,-212.9,-636.3,-213.3],[-636.8,-210,-637.8,-209.7,-638.4,-208.9,-639.7,-200.4,-639.4,-199.4,-638.6,-199,-627.7,-197.2,-626.6,-197.6,-626.1,-198.3,-624.8,-206.7,-625.1,-207.8,-625.9,-208.2],[-638.6,-198.5,-639.6,-198.1,-640.1,-197.3,-640.5,-188.7,-640,-187.8,-639.2,-187.4,-628.1,-186.9,-627.1,-187.3,-626.7,-188.1,-626.3,-196.5,-626.7,-197.6,-627.6,-197.9],[-640,-171.1,-641,-170.9,-641.5,-170.1,-642.8,-162.1,-642.4,-161,-641.6,-160.6,-630.7,-158.9,-629.6,-159.2,-629.1,-160,-627.9,-167.9,-628.2,-169,-629,-169.4],[-634.9,-257,-635.9,-256.8,-636.4,-256,-638.7,-237.6,-638.4,-236.9,-637.7,-236.5,-630.8,-235.7,-630,-236,-629.6,-236.8,-627.3,-255,-627.6,-255.8,-628.3,-256.2],[-638.6,-235.9,-639.7,-235.7,-640.2,-234.9,-642,-224.3,-641.8,-223.4,-640.8,-222.7,-631.1,-221.1,-630.2,-221.3,-629.6,-222.2,-627.8,-232.7,-628,-233.6,-629,-234.3],[-642.4,-203.7,-643.3,-203.4,-643.8,-202.7,-644,-197.1,-642.9,-196.3,-638.8,-196.2,-638,-197.3,-637.8,-202.7,-638.7,-203.5],[-692.4,-105.9,-691.3,-105.8,-690.6,-106.4,-686.1,-114.6,-686,-115.5,-686.7,-116.5,-695,-121,-695.9,-121.1,-696.9,-120.4,-701.2,-112.3,-701.4,-111.4,-700.7,-110.4],[-700.9,-95.6,-701.8,-96.2,-702.7,-96.2,-710.9,-91.7,-711.5,-91,-711.5,-89.8,-706.9,-81.6,-706.2,-81,-705.1,-81.1,-697,-85.6,-696.4,-86.3,-696.4,-87.3],[-723.2,-106.3,-723.4,-105.3,-723,-104.4,-718.8,-101.3,-717.6,-101.2,-717,-101.7,-711.3,-109.4,-711.1,-110.7,-711.6,-111.3,-715.7,-114.3,-716.9,-114.5,-717.5,-114],[-731.8,-100.3,-731.7,-99.3,-731,-98.7,-720.6,-95.7,-719.6,-96.5,-717.8,-102.8,-718.8,-103.8,-729.1,-106.7,-730.1,-105.9],[-630.2,-147.5,-630.4,-148.6,-631.1,-149.2,-635.7,-150.2,-636.9,-149.7,-639.4,-139.5,-638.9,-138.3,-633.9,-137,-632.6,-137.4],[-604.7,-141.5,-604.9,-142.5,-605.7,-143,-617.5,-144.7,-618.4,-144.5,-619,-143.5,-620.6,-132.6,-620.4,-131.7,-619.4,-131,-607.8,-129.4,-606.9,-129.6,-606.2,-130.5],[-607.2,-150.4,-606.8,-149.4,-605.9,-149,-600.1,-148.9,-599.2,-149.2,-598.7,-150.2,-598.6,-155.7,-598.9,-156.4,-600,-156.9,-605.7,-157,-606.5,-156.7,-607.1,-155.8],[-582.4,-208.5,-582.8,-209.5,-583.6,-210,-594.9,-210.5,-595.8,-210.2,-596.4,-209.2,-596.9,-198.1,-596.6,-197.3,-595.6,-196.7,-584.4,-196.2,-583.5,-196.5,-582.9,-197.5],[-600.8,-207.8,-601.2,-208.8,-602.1,-209.2,-616.6,-209.1,-617.4,-208,-617.3,-199.7,-616.1,-199,-601.6,-199.1,-600.9,-200.2],[-616.6,-224.4,-616.3,-223.4,-615.5,-223,-599.5,-222,-598.7,-223.1,-598.1,-233.7,-599.3,-234.5,-615.2,-235.4,-616,-234.3],[-630.2,-222.3,-630,-221.3,-629.2,-220.7,-620.9,-219.3,-619.9,-219.6,-619.3,-220.5,-617.8,-229.7,-618,-230.7,-618.9,-231.2,-627.1,-232.6,-628.1,-232.4,-628.7,-231.5],[-617.8,-214.3,-618.1,-215.3,-619,-215.8,-635.5,-216.6,-636.4,-215.5,-636.8,-208.2,-636.3,-207.5,-635.5,-207.2,-619.1,-206.4,-618.2,-207.5]],r1:[[-29.5,-88.9,12.3,188.1,30.8,185.3,-11,-91.7]]},lanes:[[-1032.6,384.7,-1024.2,389.3,-1010.7,364.8,-1008.7,360.8,-998.6,330.3,-989.2,308.5,-970.6,268.8,-952.8,238.4,-950.7,236,-921.4,209.6,-888.7,187,-894.1,179.1,-927.2,202,-957.4,229.1,-960.6,232.8,-979.2,264.5,-997.9,304.5,-1007.5,326.8,-1017.6,357.1],[-1054.2,334.1,-1049.3,336.4,-1041,318.1,-1039.6,314.2,-1028.3,275.9,-998.6,215.2,-996.5,212.2,-960.5,169.5,-964.6,166,-1000.8,209,-1003.3,212.5,-1033.3,273.9,-1044.7,312.4,-1046,316],[-926.2,142.2,-930.1,146.4,-918.4,157.3,-889.9,185.4,-854.4,217.8,-850.5,213.5,-885.9,181.1,-914.4,153.1],[-979.9,435.8,-971.1,440.4,-937.3,376.8,-889.3,285,-870,254.9,-828.8,200.9,-826.4,197.1,-820.6,186.4,-829.4,181.7,-837,195.1,-854,217.1,-878.2,249.2,-897.8,279.7,-946.2,372.2],[-1046.5,414.7,-1041.8,417.3,-1026.3,389.3,-1031.1,386.7],[-1105.4,387.8,-1100,387.8,-1100.4,348.2,-1099.3,345,-1085.1,307.9,-1070.5,284.2,-1054.7,256,-1043.7,221.2,-1040.2,197.3,-1038.7,188.9,-1040.6,180.5,-1042.8,172.8,-1048,174.3,-1044.1,189.1,-1045.5,196.4,-1048.9,220.1,-1059.7,253.9,-1075.2,281.5,-1089.9,305.5,-1104.4,343.1,-1105.8,347.4],[-1097,224.3,-1099.8,228.7,-1060,255.3,-1035.3,275.4,-1032,271.4,-1057,251],[-896.8,289.3,-900.4,294.1,-861.9,322.8,-829.4,346.2,-825.9,341.4,-858.3,317.9],[-754,129.8,-735.9,140.8,-710.5,98.7,-697,55.6,-680.4,10.5,-667.5,-41.9,-666.4,-63.4,-669.1,-96.1,-690.2,-94.3,-687.6,-63.2,-688.5,-44.7,-700.5,3.8,-717.1,48.8,-729.7,89.7],[-685.6,-95.5,-673.9,-96.5,-673.9,-99.5,-670.8,-114,-654.8,-163.6,-640.9,-218,-640,-222.2,-632.5,-273.9,-644.2,-275.6,-651.6,-224.3,-652.4,-220.7,-666.2,-166.6,-682.1,-117.2,-685.7,-100.4],[-627.5,-277,-627.9,-278.9,-629,-280.5,-630.6,-281.6,-632.5,-282,-634.4,-281.6,-636,-280.5,-637.1,-278.9,-637.5,-277,-637.1,-275.1,-636,-273.5,-634.4,-272.4,-632.5,-272,-630.6,-272.4,-629,-273.5,-627.9,-275.1],[-16.1,-90.9,25.7,186.1,30.8,185.3,-11,-91.7]],park:[[10,-897.57,4.13,183.78,.666],[15,-985.46,2.99,280.27,5.22],[7,-912.11,3.9,214.62,5.749],[6,-903.03,3.96,210.17,5.649,3112312],[7,-957.59,3.37,257.15,5.469],[7,-958.5,3.31,263.58,5.219],[6,-962.76,3.21,271.83,5.263,3112312],[6,-961.62,3.16,278.38,5.1,3112312],[6,-956.35,3.24,272.69,5.355,3112312],[7,-972.4,3.04,286.59,5.32],[11,-975.26,3.09,274.87,.317],[15,-995.26,2.69,319.5,.358],[13,-1018.93,3.33,243.35,.205],[2,-941.38,2.51,356.08,.38,11116428],[7,-950.48,2.12,403.82,.488,14185516],[13,-925.36,2.75,330.04,.18],[9,-903.99,2.98,314.1,.38],[3,-962.77,2.11,424.08,3.621],[9,-955.96,2.27,411.24,3.632],[7,-946.56,2.34,394.3,3.643],[9,-936.77,2.55,375.05,3.645],[7,-929.72,2.61,362.26,3.627],[5,-922.86,2.81,348.32,3.588],[5,-918.38,2.83,339.7,3.659],[7,-908.74,3.05,321.93,3.601],[5,-884.26,3.53,276.46,3.736],[7,-858.72,3.94,239.94,3.818],[7,-840.93,4.15,216.55,3.815],[3,-793.77,6.18,28.18,.503],[9,-786.09,6.31,16.57,.828],[5,-750.75,6.47,24.97,1.979],[5,-734.82,6.45,32.6,2.051],[9,-725.75,6.42,36.94,2.015],[7,-844.67,4.9,130.68,3.678],[6,-833.51,5.06,113.43,3.675],[9,-811.68,5.52,75.87,3.607],[5,-804.15,5.74,61.87,3.631],[5,-789.39,6.14,34.4,3.633],[3,-779.95,6.32,20.2,4.416],[5,-768.15,6.42,23.08,5.149],[9,-753.68,6.46,31.11,5.176],[5,-735.8,6.43,39.67,5.145],[3,-721.06,6.39,46.72,5.14],[5,-783.13,5.55,89.38,.338],[5,-772.2,5.99,57.22,.325],[3,-758.04,6.57,16.4,.385],[9,-751.18,6.84,-1.91,.328],[9,-745.59,7.07,-16.82,.331],[5,-740.15,7.25,-31.32,.369],[3,-722.55,7.44,-44.53,1.681],[7,-710.54,7.54,-43.22,1.691],[7,-779.79,5.41,101.77,3.496],[9,-775.11,5.62,86.91,3.494],[9,-772.03,5.74,77.84,3.433],[6,-765.64,6,60.3,3.487],[3,-758.39,6.31,37.74,3.487],[3,-751.79,6.56,19.08,3.532],[3,-748.31,6.72,9.81,3.474],[5,-744.88,6.85,.66,3.537],[9,-740.52,7.02,-10.96,3.534],[7,-735,7.19,-24.69,3.496],[7,-727.31,7.39,-37.94,4.511],[3,-705.1,7.55,-35.24,4.873],[6,-706.04,5.66,98.21,2.117],[6,-712.84,5.66,103.09,5.197],[7,-734.18,5.12,139.01,2.007],[5,-717.59,4.98,147.94,2.072],[5,-700.42,4.79,156.85,2.087],[6,-738.81,5.1,145.11,5.154],[5,-716.32,4.92,156.24,5.224],[5,-734.97,5.25,131.52,3.668],[9,-729.93,5.36,123.18,3.68],[5,-718.11,5.65,103.63,3.686],[5,-710.25,5.91,84.83,3.47],[7,-705.52,6.12,70.72,3.469],[7,-695.75,6.59,41.6,3.469],[7,-690.59,6.81,27.64,3.52],[5,-676.52,7.53,-21.31,3.347],[6,-743.04,5.38,118.58,.545],[6,-708.32,6.62,35.38,.37],[10,-11.25,15.38,-83.98,1.425],[13,-11.07,15.36,-82.79,1.6],[13,-9.61,15.1,-73.39,1.261],[13,-9.52,15.08,-72.46,1.671],[11,-9.45,15.06,-71.4,1.265],[12,-1.24,14.35,-17.37,1.372],[11,-1.02,14.35,-16.42,1.319],[14,-.61,14.35,-13.27,1.533],[14,-.34,14.33,-11.83,1.328],[11,-.2,14.32,-10.81,1.302],[14,-.11,14.3,-9.38,1.328],[12,3.15,14.04,12.03,1.641],[12,3.32,14.02,13.19,1.297],[10,3.53,14,14.5,1.501],[12,3.92,13.98,17.75,1.346],[13,4.3,13.97,18.91,1.634],[10,4.99,13.9,23.21,1.63],[14,5.06,13.89,24.21,1.539],[11,5.16,13.87,25.66,1.67],[15,4.3,13.81,30.37,1.542],[15,4.5,13.81,30.97,1.442],[15,4.49,13.8,31.6,1.342],[15,4.68,13.8,32.2,1.542],[15,4.67,13.79,32.83,1.442],[15,4.87,13.78,33.42,1.342],[14,6.71,13.76,35.63,1.512],[11,6.91,13.75,36.68,1.479],[15,6.63,13.62,45.77,1.542],[15,6.82,13.61,46.37,1.442],[15,6.82,13.59,47,1.342],[15,7.01,13.58,47.6,1.542],[15,7,13.57,48.23,1.442],[12,9.14,13.53,51.63,1.705],[13,9.42,13.51,53.02,1.665],[13,9.65,13.49,54.23,1.448],[13,10,13.45,57.23,1.473],[12,10.24,13.44,58.3,1.698],[10,10.99,13.33,64.04,1.651],[11,11.22,13.31,65.47,1.581],[11,11.56,13.28,66.83,1.723],[11,12.22,13.21,71.42,1.364],[13,12.36,13.19,72.57,1.262],[13,12.63,13.16,73.99,1.723],[12,12.65,13.14,74.86,1.674],[10,12.88,13.12,75.82,1.514],[10,14.55,12.94,87.23,1.388],[11,14.63,12.92,88.64,1.355],[11,14.95,12.9,90.05,1.504],[13,15.81,12.78,95.63,1.491],[14,15.88,12.77,96.5,1.73],[13,16.5,12.72,99.62,1.569],[12,16.62,12.69,100.8,1.699],[11,16.68,12.67,102.02,1.482],[10,17.01,12.64,104.24,1.595],[11,17.32,12.62,105.49,1.646],[14,20.06,12.3,123.52,1.496],[13,20.14,12.28,124.53,1.525],[12,20.53,12.24,127.4,1.66],[14,20.73,12.22,128.27,1.246],[11,22.58,12.08,140.63,1.385],[13,22.81,12.09,141.68,1.414],[10,24.56,12.18,153.22,1.497],[10,24.75,12.18,154.36,1.31],[14,25.05,12.18,156.73,1.623],[14,25.27,12.18,157.59,1.254],[14,25.22,12.19,158.73,1.71],[13,25.76,12.18,162.25,1.555],[14,25.97,12.18,163.21,1.515],[12,26.03,12.18,164.11,1.317],[10,27.13,12.15,171.24,1.717],[11,27.38,12.15,172.62,1.287],[14,27.54,12.14,173.9,1.471],[14,27.74,12.13,175.02,1.401],[10,27.92,12.13,176.29,1.626],[14,28.15,12.12,177.68,1.418]],broad:[[-1304,-78,-629,676]],drains:[{w:.5,d:.45,p:[-1030.89,2.21,386.77,-1029.93,2.22,385.01,-1028.96,2.23,383.26,-1028,2.25,381.51,-1027.04,2.27,379.76,-1026.07,2.29,378.01,-1025.11,2.31,376.25,-1024.14,2.32,374.5,-1023.18,2.34,372.75,-1022.21,2.36,371,-1021.25,2.38,369.24,-1020.29,2.4,367.49,-1019.32,2.42,365.74,-1018.36,2.43,363.99,-1017.39,2.45,362.24,-1016.46,2.47,360.54,-1015.56,2.49,358.91,-1014.97,2.5,357.15,-1014.4,2.52,355.37,-1013.78,2.54,353.47,-1013.17,2.56,351.57,-1012.55,2.57,349.66,-1011.94,2.59,347.76,-1011.32,2.61,345.86,-1010.71,2.63,343.95,-1010.09,2.64,342.05,-1009.46,2.66,340.14,-1008.84,2.67,338.24,-1008.21,2.69,336.34,-1007.59,2.7,334.44,-1006.97,2.71,332.54,-1006.32,2.72,330.58,-1005.63,2.73,328.63,-1004.81,2.74,326.74,-1004.01,2.75,324.87,-1003.22,2.76,323.04,-1002.42,2.77,321.2,-1001.63,2.78,319.36,-1000.84,2.79,317.53,-1000.04,2.8,315.69,-999.25,2.82,313.86,-998.46,2.83,312.02,-997.67,2.84,310.18,-996.86,2.86,308.33,-996.05,2.87,306.48,-995.19,2.88,304.65,-994.34,2.9,302.83,-993.5,2.91,301.01,-992.65,2.93,299.2,-991.8,2.95,297.39,-990.96,2.96,295.58,-990.11,2.98,293.77,-989.26,3,291.95,-988.42,3.02,290.14,-987.57,3.03,288.33,-986.72,3.05,286.52,-985.87,3.07,284.71,-985.03,3.09,282.9,-984.18,3.11,281.08,-983.33,3.13,279.27,-982.49,3.15,277.46,-981.64,3.17,275.65,-980.79,3.19,273.84,-979.95,3.21,272.02,-979.1,3.23,270.21,-978.25,3.25,268.4,-977.39,3.27,266.56,-976.51,3.29,264.68,-975.52,3.31,262.87,-974.47,3.33,261.09,-973.44,3.35,259.37,-972.42,3.36,257.65,-971.4,3.39,255.93,-970.38,3.4,254.21,-969.36,3.42,252.49,-968.34,3.44,250.77,-967.32,3.46,249.05,-966.3,3.48,247.33,-965.28,3.5,245.61,-964.26,3.52,243.89,-963.24,3.54,242.17,-962.22,3.56,240.45,-961.19,3.58,238.73,-960.17,3.6,237.01,-959.1,3.62,235.2,-957.95,3.63,233.3,-956.5,3.65,231.66,-954.86,3.67,230.17,-953.37,3.69,228.83,-951.89,3.71,227.49,-950.4,3.72,226.15,-948.91,3.74,224.81,-947.43,3.76,223.47,-945.94,3.78,222.14,-944.45,3.8,220.8,-942.97,3.82,219.46,-941.48,3.83,218.12,-940,3.85,216.78,-938.51,3.87,215.44,-937.02,3.89,214.11,-935.54,3.9,212.77,-934.05,3.92,211.43,-932.57,3.94,210.09,-931.08,3.95,208.75,-929.59,3.97,207.41,-928.07,3.98,206.04,-926.52,4,204.65,-924.86,4.01,203.38,-923.14,4.03,202.19,-921.49,4.04,201.05,-919.85,4.06,199.91,-918.2,4.07,198.78,-916.56,4.08,197.64,-914.91,4.1,196.5,-913.27,4.12,195.36,-911.62,4.13,194.23,-909.98,4.15,193.09,-908.33,4.16,191.95,-906.69,4.18,190.81,-905.04,4.19,189.68,-903.4,4.2,188.54,-901.75,4.22,187.4,-900.11,4.23,186.26,-898.46,4.24,185.13,-896.82,4.25,183.99,-895.17,4.27,182.85,-893.53,4.28,181.71,-891.88,4.29,180.58],c:[[3.4,12],[18.3,20.2],[25.6,27.5],[28.2,40.3],[47.1,48.7],[80.4,84],[88,90.7],[92.8,94.3],[99.3,100.8],[109.5,111.9],[114.6,122.4],[123.4,126.4],[128.1,129.5],[136.2,139.7],[146.1,147.6],[153.6,155],[155.7,161.9],[166.5,170.1],[173.9,175.2],[178.7,181.2],[182.5,185.5],[194.5,197.3],[200.2,201.4],[206.6,208.2],[213.5,214.9],[217,221.3],[222,223.7],[226.5,232],[233.3,243.4],[253.2,255.1]]},{w:.5,d:.4,p:[-1099.63,5.99,244.87,-1099.34,6.04,243.91,-1099.06,6.07,242.96,-1098.77,6.08,242,-1098.48,6.1,241.04,-1098.19,6.16,240.08,-1097.88,6.16,239.07,-1097.58,6.15,238.05,-1097.27,6.15,237.03,-1097.02,6.18,236,-1096.9,6.27,234.94,-1096.78,6.26,233.88,-1096.67,6.24,232.83,-1096.56,6.17,231.83,-1096.45,6.22,230.84,-1096.35,6.23,229.84,-1096.25,6.21,228.93,-1096.15,6.23,228.01,-1096.06,6.28,227.1,-1095.77,6.3,226.23,-1095.46,6.32,225.36,-1095.15,6.36,224.5,-1094.84,6.38,223.63,-1094.5,6.36,222.69,-1094.17,6.36,221.74,-1093.84,6.38,220.8,-1093.5,6.35,219.86,-1093.17,6.35,218.91,-1092.84,6.38,217.97,-1092.5,6.34,217.03,-1092.17,6.32,216.09,-1091.84,6.35,215.14,-1091.5,6.34,214.2,-1091.17,6.37,213.26,-1090.83,6.36,212.32,-1090.5,6.32,211.37,-1090.18,6.33,210.46,-1089.85,6.32,209.54,-1089.53,6.3,208.63,-1089.19,6.29,207.72,-1088.79,6.3,206.83],c:[[.2,1.8],[10.5,11.8],[12.7,21.6],[25.5,26.8],[33,34.3]]},{w:.5,d:.4,p:[-1085.51,6.22,199.6,-1085.1,6.22,198.69,-1084.68,6.22,197.78,-1084.27,6.2,196.87,-1083.86,6.21,195.96,-1083.45,6.19,195.05,-1083.03,6.21,194.14,-1082.62,6.19,193.23,-1082.21,6.19,192.32,-1081.79,6.18,191.4,-1081.38,6.18,190.49,-1080.97,6.18,189.58,-1080.56,6.17,188.67,-1080.14,6.17,187.76,-1079.74,6.19,186.88],c:[[.2,1.8],[10.5,11.8]]},{w:.5,d:.4,p:[-1078.52,6.18,184.25,-1078.04,6.19,183.41,-1077.56,6.2,182.58,-1077.07,6.22,181.74,-1076.57,6.19,180.87,-1076.07,6.22,180.01,-1075.58,6.18,179.14,-1075.08,6.2,178.27,-1074.58,6.18,177.41,-1074.08,6.2,176.54,-1073.58,6.22,175.68,-1073.08,6.24,174.81,-1072.58,6.22,173.94,-1072.08,6.26,173.08],c:[[1.2,2.8],[10.5,11.8]]},{w:.5,d:.5,p:[-979.06,1.84,433.93,-978.6,1.93,433.05,-978.13,1.89,432.16,-977.66,1.94,431.28,-977.19,1.94,430.4,-976.72,1.94,429.51,-976.25,1.99,428.63,-975.78,1.95,427.75,-975.31,2.03,426.86,-974.84,1.95,425.98,-974.37,2.06,425.1,-973.91,2,424.21,-973.44,2.06,423.33,-972.97,2.04,422.45,-972.5,2.06,421.57,-972.03,2.11,420.68,-971.56,2.06,419.8,-971.09,2.16,418.92,-970.62,2.07,418.03,-970.15,2.02,417.15,-969.68,2.07,416.27,-969.22,2.08,415.38,-968.75,2.07,414.5,-968.28,2.12,413.62,-967.81,2.08,412.73,-967.34,2.16,411.85,-966.87,2.07,410.97,-966.4,2.19,410.08,-965.93,2.12,409.2,-965.46,2.18,408.32,-964.99,2.16,407.43,-964.53,2.18,406.55,-964.06,2.23,405.67,-963.59,2.19,404.78,-963.12,2.28,403.9,-962.65,2.2,403.02,-962.18,2.14,402.13,-961.71,2.2,401.25,-961.24,2.2,400.37,-960.77,2.2,399.48,-960.3,2.24,398.6,-959.84,2.2,397.72,-959.37,2.28,396.84,-958.9,2.2,395.95,-958.43,2.31,395.07,-957.96,2.24,394.19,-957.49,2.33,393.3,-957.02,2.32,392.42,-956.55,2.3,391.54,-956.08,2.32,390.65,-955.61,2.32,389.77,-955.15,2.32,388.89,-954.68,2.32,388,-954.21,2.32,387.12,-953.74,2.33,386.24,-953.27,2.33,385.35,-952.8,2.32,384.47,-952.33,2.37,383.59,-951.86,2.33,382.7,-951.39,2.41,381.82,-950.93,2.34,380.94,-950.46,2.44,380.05,-949.99,2.38,379.17,-949.52,2.44,378.29,-949.05,2.42,377.4,-948.58,2.43,376.52,-948.11,2.47,375.64,-947.65,2.44,374.77,-947.18,2.52,373.89,-946.72,2.43,373.01,-946.26,2.54,372.13,-945.8,2.48,371.25,-945.34,2.54,370.36,-944.88,2.52,369.48,-944.42,2.48,368.59,-943.96,2.43,367.7,-943.5,2.52,366.82,-943.04,2.44,365.93,-942.57,2.53,365.04,-942.11,2.49,364.15,-941.65,2.54,363.27,-941.19,2.54,362.38,-940.73,2.54,361.49,-940.27,2.58,360.61,-939.81,2.54,359.72,-939.34,2.62,358.83,-938.88,2.53,357.94,-938.42,2.65,357.06,-937.96,2.56,356.17,-937.5,2.64,355.28,-937.04,2.62,354.4,-936.58,2.65,353.51,-936.11,2.68,352.62,-935.65,2.64,351.73,-935.19,2.71,350.85,-934.73,2.63,349.96,-934.27,2.75,349.07,-933.81,2.67,348.19,-933.35,2.74,347.3,-932.88,2.72,346.41,-932.42,2.75,345.52,-931.96,2.77,344.64,-931.5,2.73,343.75,-931.04,2.66,342.86,-930.58,2.75,341.97,-930.11,2.69,341.09,-929.65,2.75,340.2,-929.19,2.75,339.31,-928.73,2.76,338.43,-928.27,2.79,337.54,-927.81,2.76,336.65,-927.35,2.83,335.76,-926.88,2.75,334.88,-926.42,2.87,333.99,-925.96,2.77,333.1,-925.5,2.87,332.22,-925.04,2.83,331.33,-924.58,2.87,330.44,-924.12,2.89,329.55,-923.65,2.86,328.67,-923.19,2.92,327.78,-922.73,2.86,326.89,-922.27,2.97,326.01,-921.81,2.88,325.12,-921.35,2.97,324.23,-920.89,2.93,323.34,-920.42,2.98,322.46,-919.96,2.99,321.57,-919.5,2.94,320.68,-919.04,2.88,319.8,-918.58,2.97,318.91,-918.12,2.9,318.02,-917.66,2.98,317.13,-917.19,2.96,316.25,-916.73,2.98,315.36,-916.27,3.01,314.47,-915.81,2.99,313.59,-915.35,3.05,312.7,-914.89,2.99,311.81,-914.42,3.08,310.92,-913.96,3,310.04,-913.5,3.1,309.15,-913.04,3.05,308.26,-912.58,3.1,307.38],c:[[3,4.3],[10.5,11.8],[18,19.3],[25.5,26.8],[33,34.3],[40.5,41.8],[46.2,56.8],[63,64.3],[70.5,71.8],[78,79.3],[85.5,86.8],[93,94.3],[100.5,101.8],[108,109.3],[115.5,116.8],[123,124.3],[130.5,131.8],[138,139.3]]},{w:.5,d:.5,p:[-908.43,3.21,299.39,-907.96,3.2,298.5,-907.5,3.21,297.62,-907.04,3.27,296.73,-906.58,3.2,295.84,-906.12,3.14,294.96,-905.66,3.22,294.07,-905.2,3.19,293.18,-904.73,3.23,292.29,-904.27,3.25,291.41,-903.81,3.22,290.52,-903.35,3.28,289.63,-902.89,3.24,288.75,-902.43,3.33,287.86,-901.96,3.25,286.97,-901.5,3.38,286.08,-901.04,3.31,285.2,-900.55,3.38,284.25,-900.06,3.42,283.3,-899.56,3.38,282.36,-899.06,3.38,281.42,-898.48,3.4,280.52,-897.91,3.45,279.62,-897.33,3.43,278.72,-896.79,3.39,277.88,-896.25,3.51,277.04,-895.71,3.45,276.2,-895.17,3.44,275.36,-894.63,3.46,274.52,-894.08,3.52,273.68,-893.54,3.47,272.84,-893,3.4,271.99,-892.46,3.54,271.15,-891.92,3.5,270.31,-891.38,3.49,269.47,-890.84,3.48,268.63,-890.3,3.56,267.79,-889.76,3.51,266.95,-889.22,3.63,266.11,-888.68,3.59,265.27,-888.13,3.57,264.42,-887.59,3.58,263.58,-887.05,3.65,262.74,-886.51,3.61,261.9,-885.97,3.54,261.06,-885.43,3.65,260.22,-884.89,3.62,259.38,-884.35,3.62,258.54,-883.81,3.6,257.7,-883.27,3.7,256.85,-882.73,3.63,256.01,-882.18,3.61,255.17,-881.64,3.66,254.33,-881.1,3.68,253.49,-880.56,3.66,252.65,-880.02,3.62,251.81,-879.45,3.73,250.92,-878.88,3.67,250.03,-878.31,3.79,249.15,-877.7,3.75,248.28,-877.07,3.76,247.44,-876.43,3.75,246.59,-875.8,3.72,245.75,-875.19,3.85,244.95,-874.59,3.8,244.16,-873.99,3.78,243.36,-873.38,3.78,242.56,-872.78,3.77,241.76,-872.18,3.9,240.97,-871.58,3.85,240.17,-870.97,3.83,239.37,-870.37,3.83,238.57,-869.77,3.81,237.78,-869.16,3.94,236.98],c:[[3,4.3],[10.5,11.8],[15.4,23.6],[25.5,26.8],[33,34.3],[40.5,41.8],[48,49.3],[55.5,56.8],[63,64.3],[70.5,71.8]]},{w:.5,d:.5,p:[-859.51,4.02,224.22,-858.91,4.02,223.42,-858.31,4.02,222.62,-857.7,3.99,221.82,-857.1,3.96,221.02,-856.5,4.07,220.23,-855.89,4.08,219.43,-855.29,4.09,218.63,-854.68,4.05,217.83,-854.08,4.01,217.02,-853.47,4.08,216.22,-852.86,4.09,215.42,-852.24,4.09,214.62,-851.62,4.13,213.82,-851,4.06,213.02,-850.39,4.18,212.23],c:[[3,4.3],[7.2,15.1]]},{w:.5,d:.5,p:[-838.14,4.35,196.42,-837.6,4.34,195.73,-837.06,4.29,195.04,-836.51,4.36,194.34,-836,4.38,193.63,-835.59,4.38,192.85,-835.17,4.38,192.08,-834.76,4.39,191.3,-834.28,4.4,190.42,-833.81,4.39,189.54,-833.33,4.46,188.66,-832.86,4.39,187.78,-832.38,4.5,186.9,-831.91,4.42,186.02,-831.43,4.52,185.14],c:[[0,8.1],[10.5,11.8]]},{w:3.2,d:.75,lip:0,p:[-886.6,4.22,180,-886.26,4.24,179.06,-885.93,4.29,178.12,-885.59,4.32,177.17,-885.26,4.35,176.23,-884.98,4.36,175.28,-884.87,4.37,174.28,-884.76,4.37,173.29,-884.66,4.39,172.29,-884.55,4.4,171.3,-884.45,4.41,170.31,-884.34,4.42,169.31,-884.23,4.43,168.32,-884.32,4.44,167.33,-884.49,4.45,166.34,-884.66,4.46,165.36,-884.83,4.47,164.37,-885.01,4.48,163.39,-885.18,4.49,162.4,-885.35,4.49,161.42,-885.52,4.5,160.43,-885.67,4.51,159.44,-885.8,4.52,158.45,-885.92,4.53,157.46,-886.05,4.52,156.47,-886.17,4.51,155.48,-886.3,4.52,154.48,-886.42,4.53,153.49,-886.55,4.55,152.5,-886.67,4.56,151.51,-886.8,4.58,150.52],c:[]},{w:3.2,d:.75,lip:0,p:[-887.6,4.19,189.2,-888.38,4.19,189.82,-889.16,4.19,190.45,-889.94,4.19,191.07,-890.72,4.19,191.7,-891.51,4.18,192.32,-892.29,4.17,192.94,-893.08,4.16,193.56,-893.86,4.15,194.18,-894.64,4.15,194.8,-895.43,4.14,195.42,-896.26,4.13,195.98,-897.08,4.12,196.55,-897.91,4.11,197.11,-898.74,4.1,197.67,-899.56,4.09,198.23,-900.39,4.09,198.8,-901.22,4.09,199.36,-902.04,4.09,199.92,-902.86,4.07,200.49,-903.67,4.07,201.08,-904.48,4.06,201.67,-905.29,4.04,202.26,-906.1,4.03,202.85,-906.9,4.03,203.44,-907.71,4.03,204.03,-908.52,4.02,204.62],c:[]}],gates:[[-1059.45,4.159999999999999,248.36,.834,1.34,1.53,1,2106410,1],[-1048.15,4.1,237.19,-2.031,1.34,1.59,0,3104666],[-1050.71,4.199999999999999,224.99,1.323,1.34,1.57,2,2106410],[-1098.45,3.68,343.41,-1.93,1.34,1.85,1,2106410],[-1095.73,3.8000000000000003,336.39,-1.956,1.36,1.55,0,4160082],[-1092.25,3.94,327.57,-2.005,1.36,1.51,2,6963248],[-1088.31,4.06,317.44,-2.007,1.36,1.32,0,2106410],[-1076.89,4.199999999999999,295.06,-2.055,1.34,1.54,1,6963248],[-1071.12,4.199999999999999,285.39,-2.004,1.36,1.69,1,2106410],[-1073.27,4.22,277.6,1.127,1.34,1.6,0,6963248],[-1050.89,4.1,244.99,-1.954,1.34,1.33,2,9080723],[-1054.69,4.1499999999999995,237.02,1.174,1.34,1.86,1,8006192],[-1040.03,4.409999999999999,199.88,-2.05,1.34,1.54,0,4160082],[-1048.19,4.3999999999999995,204.55,1.092,1.36,1.66,2,6963248],[-1037.24,4.5,187.1,-2.186,1.34,1.84,0,2106410],[-1091.17,6.319999999999999,227.65,-.525,1.34,1.76,2,4160082,1],[-1087.65,5.75,230.07,-.458,1.34,1.52,2,2106410,1],[-1083.92,5.17,232.51,-.457,1.34,1.39,0,8006192],[-1080.18,4.97,234.92,-.543,1.34,1.78,2,9080723],[-1076.79,4.8,237.26,-.529,1.34,1.57,0,2060152],[-843.81,2.8000000000000003,327.87,-.659,1.34,1.83,0,6963248],[-971.48,2.32,384.06,2.748,1.36,1.73,1,4160082],[-1072.78,.99,470.78,-1.96,1.34,1.78,2,2060152],[-1065.88,1.1700000000000002,459.18,-1.94,1.36,1.48,1,2060152],[-1056.83,1.3900000000000001,444.06,-2.011,1.34,1.35,1,9080723],[-875.14,2.52,360.47,-2.07,1.34,1.5,1,8006192],[-891.99,2.18,392.56,-2.058,1.36,1.73,1,3104666],[-916.27,1.95,436.98,-2.068,1.36,1.55,0,6963248],[-921.17,1.9300000000000002,445.33,-2.091,1.36,1.6,2,2060152],[-1137.42,4.6899999999999995,328.26,1.305,1.36,1.33,1,3104666],[-1120.23,4.6899999999999995,301.3,-2.006,1.34,1.64,0,9080723],[-1116.62,4.76,292.49,-1.945,1.36,1.56,1,6963248],[-1113.31,5.21,269.14,1.073,1.34,1.49,2,3104666,1],[-1100.09,5.85,248.93,-2.053,1.34,1.66,1,8006192],[-1098.61,6.01,243.9,-2.037,1.34,1.53,1,9080723],[-1102.78,6.119999999999999,235.21,1.14,1.34,1.4,0,8006192,1],[-1094.38,6.31,206.24,1.16,1.36,1.6,0,4160082],[-1086.77,6.239999999999999,203.71,-2.031,1.34,1.55,0,2106410],[-1084.39,6.18,198.58,-2.069,1.34,1.49,1,2106410],[-1091.79,6.279999999999999,199.95,1.066,1.34,1.57,0,4160082],[-1076.5,6.1,182.65,-2.234,1.34,1.67,2,4160082],[-1081.56,6.2299999999999995,179.46,1.144,1.36,1.58,2,2060152],[-1069.29,6.38,156.98,.961,1.36,1.74,1,9080723],[-1023.68,5.88,119.57,-2.822,1.36,1.56,0,2060152],[-1004.35,5.64,111.11,-2.831,1.36,1.73,0,8006192],[-1063.27,6.3999999999999995,147.53,1.094,1.36,1.33,1,2106410],[-847.48,3.06,306.63,-2.183,1.36,1.64,1,8006192],[-835.44,3.5100000000000002,268.81,.942,1.36,1.6,0,8006192],[-817.78,3.71,250.76,-2.171,1.36,1.77,2,2060152],[-807.47,3.93,233.5,-2.183,1.34,1.46,2,2060152],[-813.2,3.92,231.43,.956,1.36,1.59,0,4160082],[-789.46,4.42,195.01,1.02,1.34,1.3,1,8006192,1],[-782.83,4.51,184.5,1.056,1.36,1.66,2,9080723],[-776.81,4.6,174.79,1.033,1.36,1.66,0,8006192],[-765.22,4.88,156.94,.984,1.36,1.69,0,6963248],[-754.04,4.93,151.93,-2.119,1.36,1.46,1,4160082],[-757.5,5.02,147.19,.969,1.34,1.59,1,2060152],[-749.09,5.06,146.23,-2.168,1.34,1.78,0,2060152],[-870.17,3.84,254.78,-2.224,1.34,1.7,1,8006192],[-865.17,3.89,247.8,-2.194,1.34,1.82,1,3104666],[-861.55,3.89,243.06,-2.206,1.34,1.61,2,2060152],[-867.63,3.99,235.67,1.021,1.36,1.38,1,4160082],[-861.31,4.03,227.24,.984,1.34,1.7,2,6963248],[-848.52,4.13,225.75,-2.196,1.36,1.77,2,8006192],[-847,4.279999999999999,208.61,.936,1.36,1.55,1,9080723],[-840.64,4.449999999999999,200.65,1.006,1.34,1.59,0,2106410],[-829.18,4.5,181.79,.884,1.34,1.34,0,9080723],[-818.76,4.659999999999999,182.43,-2.132,1.34,1.56,0,4160082],[-811.4,4.76,169,-2.197,1.34,1.36,0,4160082],[-819.56,4.8,164.04,.999,1.34,1.62,1,4160082,1],[-807.19,4.869999999999999,161.03,-2.093,1.36,1.34,0,8006192],[-772.31,5.449999999999999,129.24,2.58,1.36,1.43,0,9080723,1],[-791.58,5.279999999999999,132.17,-2.137,1.36,1.68,2,6963248],[-728.87,5.4799999999999995,117.9,-2.06,1.34,1.58,2,2060152],[-858.74,6.17,30.51,-2.326,1.34,1.62,0,3104666],[-897.91,5.2299999999999995,91.85,-2.027,1.36,1.61,2,2060152],[-838.53,6.54,-3.46,1.037,1.34,1.34,2,9080723,1],[-835,6.42,3.82,-2.354,1.36,1.63,0,9080723],[-847.6,6.359999999999999,10.32,1.299,1.34,1.49,1,4160082],[-846.55,6.2299999999999995,16.98,-2.256,1.34,1.37,1,2106410],[-880.47,5.829999999999999,43.41,1.304,1.34,1.68,2,9080723],[-886.62,5.579999999999999,58.49,1.111,1.34,1.88,0,3104666],[-891.09,5.4799999999999995,66.55,1.064,1.36,1.57,1,9080723],[-907,4.989999999999999,113.26,-2.169,1.34,1.58,0,2106410],[-737.77,6.51,38.15,2.815,1.34,1.36,0,9080723],[-853.15,4.8999999999999995,131.5,.926,1.34,1.84,2,8006192,1],[-847.82,4.869999999999999,133.89,-2.087,1.34,1.65,0,8006192],[-838.19,5.05,119.11,-2.077,1.34,1.8,0,6963248],[-842.7,5.04,115.22,.945,1.34,1.48,2,2060152],[-830.13,5.27,95.19,.891,1.36,1.38,0,6963248],[-815.23,5.42,80.92,-1.951,1.36,1.31,1,6963248],[-819.15,5.52,74.93,.95,1.36,1.77,2,6963248],[-802.65,5.819999999999999,58.17,-2.119,1.34,1.48,2,3104666,1],[-793.7,6.04,41.89,-1.959,1.36,1.45,1,9080723],[-743.25,6.51,35.69,2.823,1.34,1.81,1,8006192],[-788.51,5.3999999999999995,106.11,1.173,1.36,1.53,2,4160082],[-784.66,5.52,95.45,1.295,1.34,1.42,2,8006192],[-777.57,5.819999999999999,74.58,1.262,1.36,1.31,1,3104666],[-762.04,6.17,47.14,-1.881,1.36,1.58,2,6963248],[-738.82,7.34,-33.87,1.185,1.36,1.37,1,6963248],[-726.45,5.06,143.92,-.458,1.36,1.35,1,6963248],[-719.4,5.02,154.03,2.707,1.34,1.53,1,6963248],[-725.96,5.079999999999999,150.71,2.697,1.34,1.73,0,6963248],[-697.13,4.72,165.69,2.673,1.36,1.38,1,6963248],[-960.5,7.829999999999999,-7.28,-2.011,1.34,1.89,2,2106410],[-947.86,8.38,-30.84,-1.782,1.36,1.44,2,9080723],[-985.85,6.13,79.47,1.959,1.34,1.84,2,4160082],[-981.36,6.3,69.82,-1.534,1.34,1.43,1,9080723],[-985.18,6.5,59.44,-1.277,1.36,1.57,1,9080723],[-972.58,7.579999999999999,15.41,-1.932,1.36,1.57,1,4160082],[-956.87,7.869999999999999,-14.47,-1.965,1.36,1.67,2,2106410],[-958.43,8.040000000000001,-23.82,1.195,1.36,1.5,0,6963248],[-947.88,8.38,-44.93,1.214,1.36,1.73,2,2060152],[-721.84,6.14,83.47,1.231,1.34,1.62,2,9080723],[-931.54,5.3999999999999995,84.01,-.075,1.36,1.82,0,3104666],[-919.52,5.34,85.22,-.552,1.36,1.5,2,3104666],[-853.73,4.43,174.18,-.634,1.34,1.86,0,3104666],[-858.61,4.4399999999999995,169.96,-.678,1.36,1.76,0,9080723,1],[-800.2,5.34,108.64,2.605,1.36,1.36,2,3104666],[-865.81,6.609999999999999,2.64,-1.815,1.36,1.52,0,6963248],[-868.7,6.72,-19.25,.719,1.34,1.7,1,2060152],[-866.02,6.699999999999999,-23.58,.664,1.34,1.52,1,6963248],[-862.92,6.449999999999999,-28.07,.591,1.34,1.51,1,8006192,1],[-857.25,5.5,-24.9,-1.964,1.34,1.73,2,3104666],[-852.51,4.619999999999999,-32.59,-1.909,1.36,1.81,1,3104666],[-788.42,7.68,-62.89,-2.793,1.36,1.76,1,4160082],[-792.58,7.64,-67.44,.208,1.36,1.53,0,2106410],[-798.47,7.489999999999999,-57.77,-2.806,1.36,1.44,1,6963248],[-811.92,7.4399999999999995,-58.53,.158,1.34,1.45,2,8006192],[-807.42,7.449999999999999,-54.08,-2.936,1.34,1.32,0,2106410],[-841.46,4.85,-54.84,.831,1.34,1.74,0,8006192,1],[-825.99,6.71,-7.97,-2.525,1.34,1.82,1,6963248],[-823.51,6.7299999999999995,-9.87,-2.5,1.34,1.83,0,4160082],[-820.29,6.77,-12.31,-2.474,1.34,1.5,0,3104666],[-793.97,6.9799999999999995,-29.67,-2.589,1.36,1.53,0,6963248],[-785.91,7.06,-37.42,-2.527,1.34,1.44,2,2106410],[-983.42,4.71,144.76,-2.559,1.36,1.75,1,9080723],[-950.54,5.06,119.82,-2.165,1.36,1.89,0,6963248],[-950.46,5.159999999999999,113.14,-1.579,1.34,1.84,2,6963248],[-950.25,5.29,104.95,-1.559,1.34,1.49,2,3104666],[-932.66,7.4399999999999995,-7.18,-1.901,1.36,1.53,1,2060152],[-936.7,9.270000000000001,-82.35,1.103,1.34,1.67,0,3104666],[-965.06,4.26,166.18,.949,1.36,1.87,1,3104666],[-992.9,3.85,199.25,.825,1.34,1.73,1,3104666],[-974.6,5.119999999999999,118.56,-1.694,1.36,1.63,0,9080723],[-937.93,1.6300000000000001,474.89,-2.006,1.36,1.69,2,9080723],[-928.51,.38,569.89,2.501,1.36,1.52,2,4160082],[-1084.36,.21,551.14,-1.82,1.34,1.8,0,9080723],[-1090.71,-.34,632.03,2.776,1.36,1.79,2,2106410],[-1096.95,-.15,593.46,-1.891,1.34,1.75,2,4160082],[-1087.11,.14,559.1,-2.008,1.34,1.43,0,6963248],[-1052.65,1.12,477.76,1.203,1.34,1.42,2,2106410],[-1033.41,1.58,433.11,-.506,1.34,1.65,1,6963248],[-1141.18,2.21,467.76,-1.964,1.34,1.38,2,2060152],[-1139.71,2.16,463.87,-1.983,1.34,1.36,1,3104666],[-1136.59,2.07,458.13,-2.031,1.34,1.44,0,3104666],[-1134.03,2.03,454.31,-1.982,1.34,1.34,0,4160082],[-1137.8,2.23,440.63,1.35,1.34,1.61,1,8006192],[-1130.54,3.15,400.02,-1.91,1.34,1.81,2,6963248],[-1012.25,1.4200000000000002,498.07,1.203,1.34,1.55,2,9080723],[-1059.7,-.05,621.6,-1.962,1.36,1.74,1,2060152],[-1094.98,-.6100000000000001,676.47,1.186,1.36,1.39,0,3104666],[-1008.53,-.09,624.23,2.802,1.34,1.86,2,4160082],[-924.43,-.6200000000000001,626.87,-2.28,1.36,1.68,0,9080723],[-917.35,-.35,614.96,-2.157,1.34,1.89,2,3104666],[-910.82,-.36,606.95,-2.185,1.36,1.43,2,2106410],[-903.68,-.27,591.3,.958,1.36,1.6,1,6963248],[-1013.89,.5800000000000001,563.21,2.672,1.36,1.72,1,9080723],[-1016.45,1.44,466.35,-.37,1.36,1.68,2,2060152],[-947.38,.13,597.12,2.496,1.36,1.36,1,2060152],[-971.82,-.42,633.09,-.767,1.34,1.46,2,2060152],[-873.59,-1.42,613.44,-2.293,1.34,1.42,2,6963248],[-887.24,-1.5,620.28,.902,1.34,1.34,1,4160082],[-877.87,-1.48,620.22,-2.24,1.36,1.61,1,2060152],[-885.05,-1.5699999999999998,631.85,-2.208,1.34,1.51,1,3104666],[-903.93,-1.69,650.27,1.003,1.36,1.58,1,3104666],[-867.84,1.59,443.61,2.712,1.34,1.58,0,4160082],[-1108.07,2.17,413.38,-1.733,1.34,1.36,1,6963248],[-1105.28,2.27,405.06,-1.83,1.34,1.64,2,2106410],[-1108.22,2.46,395.3,1.251,1.34,1.89,0,9080723],[-1102.98,2.2,399.04,-1.403,1.34,1.87,1,3104666],[-719.96,6.1899999999999995,78.42,1.251,1.34,1.76,2,6963248],[-691.23,7.069999999999999,22.95,-2.058,1.34,1.81,2,3104666],[-646.76,10.6,-200.17,-1.63,1.34,1.72,0,3104666],[-697.11,5.6,104.42,-.52,1.34,1.88,1,9080723],[-692.35,5.52,107.15,-.499,1.36,1.65,2,2106410],[-685.07,5.46,111.14,-.603,1.34,1.63,1,3104666,1],[-678.7,5.35,121.26,2.725,1.34,1.72,0,2060152],[-670.01,5.26,120.04,-.541,1.36,1.61,0,2106410],[-656.2,5.989999999999999,79.91,2.708,1.36,1.5,0,2060152],[-675.55,6.1899999999999995,70.27,2.758,1.34,1.42,2,8006192],[-681.33,6.25,60.91,-.474,1.36,1.79,1,4160082],[-638.63,7.26,-17.67,2.691,1.36,1.4,0,3104666],[-657.02,7.55,-37.75,-.279,1.34,1.36,0,6963248],[-725.14,8.15,-97.42,-.635,1.34,1.53,0,3104666,1],[-713.56,8.200000000000001,-91.48,-2.763,1.34,1.8,0,4160082],[-717.41,8.13,-90.21,-2.855,1.34,1.51,2,2106410],[-724.62,8.03,-87.96,-2.84,1.34,1.82,0,6963248],[-611.87,10.05,-144.95,2.999,1.36,1.87,0,8006192],[-586.48,11.5,-210.71,3.096,1.36,1.38,0,9080723],[-609.04,11.35,-212.86,3.137,1.36,1.58,2,6963248],[-604.61,11.39,-219.69,-.067,1.36,1.55,2,4160082]],paint:[[-1544,-318,-389,916]],paths:[{w:2,p:[-684.25,8.86,-95.95,-684.42,8.87,-98.31,-684.24,8.9,-100.65,-683.8,8.92,-102.97,-683.4,8.96,-104.93,-683.01,8.98,-106.89,-682.62,9.01,-108.85]},{w:2,p:[-681.82,9.08,-112.85,-681.39,9.11,-114.95,-680.75,9.14,-117.01,-680.08,9.18,-119.05,-679.46,9.22,-120.95,-678.84,9.26,-122.86,-678.22,9.3,-124.76,-677.6,9.33,-126.66,-676.98,9.37,-128.56,-676.36,9.41,-130.46,-675.74,9.45,-132.36,-675.12,9.49,-134.26,-674.5,9.54,-136.16,-673.88,9.58,-138.07,-673.25,9.62,-139.97,-672.63,9.66,-141.87,-672.01,9.71,-143.77,-671.39,9.75,-145.67,-670.77,9.79,-147.57,-670.15,9.83,-149.47,-669.53,9.87,-151.37,-668.91,9.92,-153.28,-668.29,9.96,-155.18,-667.67,10,-157.08,-667.05,10.04,-158.98,-666.43,10.08,-160.88,-665.83,10.12,-162.7]},{w:2,p:[-664.3,10.24,-168.28,-663.81,10.29,-170.22,-663.32,10.33,-172.15,-662.82,10.37,-174.09,-662.33,10.41,-176.03,-661.84,10.45,-177.97,-661.34,10.49,-179.91,-660.85,10.53,-181.85,-660.36,10.58,-183.78,-659.87,10.62,-185.72,-659.37,10.66,-187.66,-658.88,10.71,-189.6,-658.39,10.75,-191.54,-657.9,10.8,-193.48,-657.4,10.85,-195.41,-656.91,10.9,-197.35,-656.42,10.95,-199.29,-655.92,11,-201.23,-655.43,11.05,-203.17,-654.94,11.09,-205.11,-654.45,11.15,-207.04,-653.95,11.2,-208.98,-653.46,11.25,-210.92,-652.97,11.3,-212.86,-652.47,11.36,-214.8,-651.98,11.41,-216.74,-651.49,11.48,-218.67,-651.01,11.58,-220.55,-650.55,11.69,-222.35,-650.23,11.83,-224.19,-649.96,11.99,-226.03,-649.67,12.15,-228.01,-649.39,12.31,-229.99,-649.1,12.46,-231.97,-648.81,12.61,-233.95,-648.52,12.76,-235.93,-648.24,12.92,-237.91,-647.95,13.07,-239.89,-647.66,13.22,-241.87,-647.38,13.38,-243.85,-647.09,13.53,-245.83,-646.8,13.68,-247.81,-646.51,13.84,-249.79,-646.23,14,-251.76,-645.94,14.14,-253.74,-645.65,14.3,-255.72,-645.36,14.46,-257.7,-645.08,14.62,-259.68,-644.79,14.77,-261.66,-644.5,14.94,-263.64,-644.22,15.11,-265.62,-643.93,15.31,-267.6,-643.64,15.5,-269.58,-643.35,15.67,-271.56,-643.07,15.79,-273.54,-642.78,15.88,-275.52]},{w:2,p:[-675.26,8.86,-96.36,-675.43,8.87,-97.99,-675.31,8.9,-99.6,-674.97,8.92,-101.2,-674.58,8.96,-103.16,-674.19,8.98,-105.12,-673.79,9.01,-107.08,-673.4,9.04,-109.04,-673.03,9.08,-110.93,-672.67,9.11,-112.74,-672.1,9.14,-114.5,-671.53,9.18,-116.26,-670.91,9.22,-118.16,-670.29,9.26,-120.06,-669.67,9.3,-121.96,-669.05,9.33,-123.86,-668.42,9.37,-125.77,-667.8,9.41,-127.67,-667.18,9.45,-129.57,-666.56,9.49,-131.47,-665.94,9.54,-133.37,-665.32,9.58,-135.27,-664.7,9.62,-137.17,-664.08,9.66,-139.07,-663.46,9.71,-140.98,-662.84,9.75,-142.88,-662.22,9.79,-144.78,-661.6,9.83,-146.68,-660.97,9.87,-148.58,-660.35,9.92,-150.48,-659.73,9.96,-152.38,-659.11,10,-154.28,-658.49,10.04,-156.19,-657.87,10.08,-158.09,-657.22,10.12,-160.07]},{w:2,p:[-656.08,10.2,-164.08,-655.58,10.24,-166.06,-655.09,10.29,-168,-654.59,10.33,-169.94,-654.1,10.37,-171.87,-653.61,10.41,-173.81,-653.12,10.45,-175.75,-652.62,10.49,-177.69,-652.13,10.53,-179.63,-651.64,10.58,-181.57,-651.14,10.62,-183.5,-650.65,10.66,-185.44,-650.16,10.71,-187.38,-649.67,10.75,-189.32,-649.17,10.8,-191.26,-648.68,10.85,-193.2,-648.19,10.9,-195.13,-647.69,10.95,-197.07,-647.2,11,-199.01,-646.71,11.05,-200.95,-646.22,11.09,-202.89,-645.72,11.15,-204.83,-645.23,11.2,-206.76,-644.74,11.25,-208.7,-644.24,11.3,-210.64,-643.75,11.36,-212.58,-643.26,11.41,-214.52,-642.77,11.48,-216.46,-642.26,11.58,-218.46]},{w:2,p:[-641.05,11.99,-224.74,-640.77,12.15,-226.72,-640.48,12.31,-228.7,-640.19,12.46,-230.68,-639.91,12.61,-232.66,-639.62,12.76,-234.64,-639.33,12.92,-236.62,-639.04,13.07,-238.6,-638.76,13.22,-240.58,-638.47,13.38,-242.56,-638.18,13.53,-244.53,-637.89,13.68,-246.51,-637.61,13.84,-248.49,-637.32,14,-250.47,-637.03,14.14,-252.45,-636.75,14.3,-254.43,-636.46,14.46,-256.41,-636.17,14.62,-258.39,-635.88,14.77,-260.37,-635.6,14.94,-262.35,-635.31,15.11,-264.33,-635.02,15.31,-266.31,-634.73,15.5,-268.29,-634.45,15.67,-270.26,-634.16,15.79,-272.24,-633.87,15.88,-274.22]},{w:4.2,p:[-13.43,15.47,-90.43,-13.13,15.44,-88.45,-12.83,15.41,-86.47,-12.53,15.39,-84.49,-12.24,15.36,-82.52,-11.94,15.3,-80.54,-11.64,15.24,-78.56,-11.34,15.18,-76.58,-11.04,15.13,-74.6,-10.74,15.09,-72.63,-10.44,15.05,-70.65,-10.15,15.02,-68.67,-9.85,14.99,-66.69,-9.55,14.95,-64.72,-9.25,14.92,-62.74,-8.95,14.91,-60.76,-8.65,14.88,-58.78,-8.35,14.85,-56.81,-8.06,14.84,-54.83,-7.76,14.81,-52.85,-7.46,14.79,-50.87,-7.16,14.77,-48.9,-6.86,14.74,-46.92,-6.56,14.71,-44.94,-6.26,14.7,-42.96,-5.97,14.68,-40.99,-5.67,14.65,-39.01,-5.37,14.64,-37.03,-5.07,14.62,-35.05,-4.77,14.59,-33.08,-4.47,14.58,-31.1,-4.17,14.55,-29.12,-3.87,14.5,-27.14,-3.58,14.45,-25.17]},{w:4.2,p:[-2.38,14.35,-17.26,-2.08,14.35,-15.28,-1.78,14.36,-13.3,-1.49,14.33,-11.32,-1.19,14.3,-9.34,-.89,14.26,-7.37,-.59,14.23,-5.39,-.29,14.21,-3.41,.01,14.19,-1.43,.31,14.16,.54,.6,14.15,2.52,.9,14.14,4.5,1.2,14.11,6.48,1.5,14.09,8.45,1.8,14.07,10.43,2.1,14.04,12.41,2.4,14.01,14.39,2.69,13.99,16.36,2.99,13.98,18.34,3.29,13.95,20.32,3.59,13.92,22.3,3.89,13.89,24.27,4.19,13.86,26.25,4.49,13.83,28.23,4.79,13.81,30.21,5.08,13.8,32.18,5.38,13.77,34.16,5.68,13.76,36.14,5.98,13.75,38.12,6.28,13.72,40.09,6.58,13.68,42.07,6.88,13.65,44.05,7.17,13.61,46.03,7.47,13.57,48.01,7.77,13.55,49.98,8.07,13.53,51.96,8.37,13.5,53.94,8.67,13.47,55.92,8.97,13.45,57.89,9.26,13.41,59.87,9.56,13.36,61.85,9.86,13.34,63.83,10.16,13.31,65.8,10.46,13.26,67.78,10.76,13.23,69.76,11.06,13.21,71.74,11.35,13.17,73.71,11.65,13.12,75.69,11.95,13.09,77.67,12.25,13.06,79.65,12.55,13.01,81.62,12.85,12.99,83.6,13.15,12.98,85.58,13.44,12.94,87.56,13.74,12.91,89.53,14.04,12.88,91.51,14.34,12.84,93.49,14.64,12.79,95.47,14.94,12.76,97.44,15.24,12.72,99.42,15.54,12.68,101.4,15.83,12.65,103.38,16.13,12.63,105.35,16.43,12.59,107.33,16.73,12.55,109.31,17.03,12.52,111.29,17.33,12.49,113.27,17.63,12.44,115.24,17.92,12.41,117.22,18.22,12.38,119.2,18.52,12.34,121.18,18.82,12.3,123.15,19.12,12.28,125.13,19.42,12.25,127.11,19.72,12.21,129.09,20.01,12.15,131.06]},{w:4.2,p:[21.51,12.08,140.95,21.81,12.11,142.93,22.1,12.12,144.91,22.4,12.13,146.88,22.7,12.14,148.86,23,12.16,150.84,23.3,12.17,152.82,23.6,12.18,154.79,23.9,12.18,156.77,24.2,12.19,158.75,24.49,12.19,160.73,24.79,12.18,162.7,25.09,12.18,164.68,25.39,12.18,166.66,25.69,12.17,168.64,25.99,12.16,170.62,26.29,12.15,172.59,26.58,12.14,174.57,26.88,12.12,176.55,27.18,12.12,178.53,27.48,12.1,180.5,27.78,12.09,182.48,28.08,12.08,184.46]}]};for(let s of["hide","walls","gone","clear"])Object.assign(ie[s],Un[s]);var R0=Object.values(ie.hide).flat(),dt=(s,t,e,i)=>[s,e,t,e,t,i,s,i],Z1=["7,89,55,32","1,76,76,72","1,142,144,146","1,187,60,53","1,53,53,57","1,142,118,85","1,53,76,142","1,154,162,169","1,67,66,63"],j1=["1,232,232,232","1,152,152,154"],Fn=[[dt(241,251.5,-27.5,-14.5),0,null],[dt(258,271,-13,2),0,["0,160,128,102"]],[[-358,-262,-119,-241,-119,-221,-358,-243],18.68,null],[dt(-468.8,-452.5,-172,-161),0,null],[dt(-459,-404,-208,-172),0,["7,89,55,32","1,76,76,72"]],[[-459,-182,-436,-180,-433,-172.5,-423,-169.6,-409,-175,-402.5,-190,-409,-205,-421,-207.5,-434,-206,-434,-193,-459,-190],0,null,1],[dt(-452.5,-438,-179,-171),0,null,1],[dt(-463,-444,-188,-182),0,["7,89,55,32"]],[dt(-463,-448,-177,-166),0,Z1],[dt(-455,-415,-173.5,-167),0,Z1],[dt(-428,-416,-226,-216),0,["1,221,223,208","7,106,64,37"]],[dt(238.3,239.3,-33.7,-32.7),0,j1],[dt(316.7,317.7,-466.5,-465.5),0,j1]];for(let s of Object.values(ie.gone))for(let t of s)Fn.push([t,0,null]);var C0=Un.lanes||[];for(let s of C0)Fn.push([s,0,null,1]);var P0=Object.values(ie.clear||{}).flat(),I0=["mandir","masjid","temple","buddha","obelisk"],L0=[];for(let[s,t]of Object.entries(ie.walls))for(let[e,i,n,r]of t){let a=0,o=0,l=n.length/2;for(let c=0;c<l;c++)a+=n[c*2]/l,o+=n[c*2+1]/l;L0.push({shut:i>2&&I0.includes(s)?1:0,k:Math.floor(a/128)+"_"+Math.floor(o/128),y:e,h:i,v:n,up:r||0})}for(let s of Fn){let t=s[0].filter((i,n)=>!(n&1)),e=s[0].filter((i,n)=>n&1);s.b=[Math.min(...t),Math.max(...t),Math.min(...e),Math.max(...e)]}var K1=new Map,k0=(s,t)=>(Math.floor(s/32)+500)*1e3+Math.floor(t/32)+500;for(let s of P0){let t=s.filter((r,a)=>!(a&1)),e=s.filter((r,a)=>a&1),i=Math.max(...t),n=Math.max(...e);for(let r=Math.floor(Math.min(...t)/32);r<=Math.floor(i/32);r++)for(let a=Math.floor(Math.min(...e)/32);a<=Math.floor(n/32);a++){let o=k0(r*32,a*32),l=K1.get(o);l?l.push(s):K1.set(o,[s])}}var z0=[[[150,184,214],11],[[228,170,182],10],[[228,224,212],9],[[170,212,188],6],[[140,190,218],5],[[136,178,124],5],[[232,216,176],6],[[186,92,78],5],[[96,164,170],3],[[236,190,154],3],[[228,196,104],2],[[178,158,196],2],[[224,150,92],2]],Dh=z0.reduce((s,t)=>s+t[1],0);var J1=["mango","peepal","sal","neem","ashoka","coco","sissoo","banana","boug","clump"],$1=["hedge","shrub","kans","ball","thuja","creeper","weed"];var Ht=5;var D0=[...J1,...$1],Xh=Object.fromEntries(D0.map((s,t)=>[s,t]));var Yh=`vec3 fDir(vec2 g){vec2 e=g/${(Ht-1).toFixed(1)}*2.-1.;vec3 d=vec3((e.x+e.y)*.5,0.,(e.x-e.y)*.5);d.y=max(0.,1.-abs(d.x)-abs(d.z));return normalize(d);}
void axes(vec3 d,out vec3 r,out vec3 u){float l=length(d.xz);r=l<1e-4?vec3(1.,0.,0.):vec3(d.z,0.,-d.x)/l;u=cross(d,r);}
void frames(vec3 v,out vec2 a,out vec2 b,out vec2 c,out vec3 w){vec3 o=v/(abs(v.x)+abs(v.y)+abs(v.z));vec2 g=(vec2(o.x+o.z,o.x-o.z)*.5+.5)*${(Ht-1).toFixed(1)};a=min(floor(g),${(Ht-2).toFixed(1)});vec2 f=g-a;c=a+1.;if(f.x>f.y){b=a+vec2(1.,0.);w=vec3(1.-f.x,f.x-f.y,f.y);}else{b=a+vec2(0.,1.);w=vec3(1.-f.y,f.y-f.x,f.x);}}
vec2 sheetAt(float k,vec2 g){float n=k*${(Ht*Ht).toFixed(1)}+g.y*${Ht.toFixed(1)}+g.x;return vec2(mod(n,16.),floor(n/16.+.001));}`;var et=Math.PI,z=Math.PI/2,L=-z,Jh=[...[57.6,61,64.4,67.8,71.2,74.6,81.2].map((s,t)=>["IndianBus",s,757.9,t%3===1?et:0]),...[58,61.4,64.8,68.2,71.6].map((s,t)=>["IndianBus",s,770.9,t%4===2?0:et]),["IndianBus",76.4,784.4,z],["IndianBus",33.6,770,.38],["IndianBus",37.4,779.6,.4],["IndianBus",74,736,z],["IndianBus",59,726.7,z],["IndianBus",73,745.8,L],["IndianBus",60.6,736,z],["HiAce",81.6,768.6,0],["HiAce",84.2,768.4,et],...[706.6,708.6,710.6,712.7,714.7].map((s,t)=>[t%3===1?"AutoRickshaw":"TukTuk",90.2,s,z]),["TukTuk",100.5,709.2,2.2],["AutoRickshaw",98,708,2.2],...["Pulsar135","Vino","FZ16","RX100","Vino","TVS_Apache","Pulsar135","Vino"].map((s,t)=>[s,64.4+t%2*.2,540+t*1.05,L]),["HiAce",62,497.5,z],["HiAce",62,501,z],["TukTuk",131.2,540,0],["TukTuk",131.2,543.6,0],...["Vino","Pulsar135","FZ16","Vino","TVS_Apache","RX100","Vino","Pulsar135","Vino","FZ16","Pulsar135","TVS_Apache"].map((s,t)=>[s,27.9,-534.6-t*1.2,z+.3]),...[[-551.4,et],[-554.8,et],[-558.2,0],[-564,et]].map(([s,t])=>["TukTuk",s>-530?23.4+(s+509)*.128:27.6,s,t]),["IndianBus",320.6,-1149,.12],["HiAce",323.8,-1160,.1],["TVS_Apache",324.4,-1143.4,z],["Swift",331,-1108.6,.2],["Pulsar135",331.6,-1115,-z],["Scorpio",276.6,-1144.4,1.2],["IndianBus",273.6,-1151.2,z+.1],["TukTuk",328.6,-1101,.1],["TukTuk",367.4,-944,.27],["Pulsar135",383.4,-951.4,1.6],["TVS_Apache",384.9,-951.3,1.5],["Pulsar135",386.4,-951.4,1.6],["Swift",-658.5,-460.6,1.33],["Pulsar135",-670.4,-458.8,4.03],["TVS_Apache",-669.9,-459.9,4.13],["TVS_Apache",-673.7,-449.8,3.93],["Pulsar135",-665.7,-442.9,1.23],["HiAce",-654.9,-468.8,1.28],["TukTuk",-671.7,-432.5,1.03],...["Pulsar135","Vino","TVS_Apache","FZ16","Vino","RX100","Pulsar135","Vino","","","TVS_Apache","Vino","Pulsar135","FZ16","Vino","","Pulsar135","TVS_Apache","Vino"].map((s,t)=>[s,35.3+(t*1.35+4)*.111,-513+t*1.35,L+.12*(t%3-1)]).filter(s=>s[0]),...["Vino","Pulsar135","Vino","FZ16","TVS_Apache","Vino","RX100","Pulsar135"].map((s,t)=>[s,39.9+t*1.3*.111,-475.6+t*1.3,L+.1*(t%3-1)]),["TukTuk",28.1,-471.4,et],["TukTuk",27.6,-475.2,et]],$h=[["tea",83.4,788.6,L],["fruitcart",97.6,727.4,L],["newsstand",100.2,731.6,-.9],["juice",90,735.4,z],["panipuri",90,741,z],["tea",90,729.6,z],["cylinders",84.9,787.2,L],["fruitcart",329.6,-1144.8,-2.2],["bags",321.8,-1136.4,0],["litter",326,-1134,1],["litter",281,-1137,2],["oil",277.4,-1146.4,1],["gravel",282.8,-1125.6,0],["puddle",324,-1128,1.2],["tea",368.6,-960.6,1.8],["panipuri",-670.2,-439.5,4.3],["litter",-678.6,-435.7,0],["litter",22.4,-520,1],["litter",20,-541,2.4],["litter",18.4,-560,.3],["litter",29.4,-547,2],["litter",34.6,-497,1],["litter",22,-481,0],["litter",13,-480.6,2],["litter",27,-452,1],["bags",26.6,-478.6,z],["bin",88,744.5,z],["bin",84.6,753.4,L],["bags",58.6,717.4,et],["bags",66,717.6,2.8],["bags",73.6,717.3,et],["bags",62,733.5,0],["bags",70.8,743.6,.4],["bags",79,733.4,0],["bags",57,763.9,1],["ricebags",69.6,763.6,z],["bags",74.2,752.6,0],["sacks",80.4,717.6,et],["bags",102,734.6,0],["fruitcart",129.3,530,z],["tea",129.3,534.4,z],["bench",62.6,520,L],["bench",62.6,517,L],["bags",63.8,515.6,L],["bin",61,531.4,L],...[[57.6,762],[64.4,753.6],[71.2,763],[61.4,775],[68.2,767],[74.6,755],[60,727],[73,736.4],[66,746],[78,784]].map(([s,t],e)=>["oil",s,t,e*1.7]),...[[79,748],[88.4,752],[70,765],[92.6,721],[66,508]].map(([s,t],e)=>["puddle",s,t,e*2.1]),...[[60,719.5],[72,720],[66,734],[80,741.5],[58,765],[76,766],[84,756],[92,732],[99,724],[70,790.5],[106,711],[66,543],[130,528]].map(([s,t],e)=>["litter",s,t,e*1.3])],Qh=[...[46,49.4,54.2,58.6,62.8,66.2,70.4,74.6,78.8].map((s,t)=>[s+t%2*.4,716.6+t*7%3*.5,et+(t%3-1)*.4,t%4===1?"text":t%3===0?"talk":"wait"]),...[61.5,63,68,71.6,76,77.2].map((s,t)=>[s,733.1+t%2*.4,t%2?.5:-.4,t%2?"talk":"idle"]),...[59.8,66.4,69.8,77.6].map((s,t)=>[s,743.3,t-.5,t%2?"wait":"look"]),[56.2,764.4,.8,"talk"],[57.1,764.9,-2,"idle2"],[69.5,764.6,1.2,"fold"],[75.4,764.7,-1,"wait"],[92.4,729.8,L,"talk"],[92.2,735.8,L,"idle"],[92.3,741.6,L,"talk"],[101.4,733.4,2.6,"wait"],[96.2,711.4,L,"talk"],[96.9,712.2,-2.4,"idle2"],[130,501,z,"wait"],[130.2,502.2,z,"text"],[130.1,503.7,1.2,"idle"],[130,505.6,1.9,"fold"],[130,508,z,"look"],[60.6,522.4,L,"idle2"],[60.4,526,1.2,"talk"],[61.4,526.4,-1.9,"idle"],[60.4,540.5,L,"wait"],[60,512,2,"wait"],[373,-950,1.7,"talk"],[374.4,-949.4,-1.6,"talk"],[391,-953.6,-1.5,"text"],[407,-1010,2,"talk"],[408.3,-1010.4,-1.4,"talk"],[424,-1045,3,"idle"],[430,-1045.4,2.6,"talk"],[431,-1046,-.6,"talk"],[-681.3,-433.7,4.23,"look"],[-680.4,-435,4.13,"talk"],[-679.3,-437.6,4.33,"look"],[-671.6,-456.3,1.53,"look"],[-670.9,-452.9,4.03,"idle"],[-655.5,-464.7,1.13,"look"],[-655.8,-463.5,1.33,"talk"],[-658.6,-457.3,1.13,"look"],[-654.9,-474.3,2.63,"text"],[321.6,-1138.6,L,"wait"],[322.4,-1137.2,L-.3,"talk"],[321.9,-1135,L,"text"],[331.4,-1135.6,2.6,"idle"],[331.8,-1113,L,"look"],[274.4,-1143,.4,"talk"],[275.2,-1142.4,-2.4,"idle2"],[322.6,-1119,L,"wait"],[23.6,-480.6,L,"look"],[21.6,-481.8,0,"talk"],[21.3,-480.7,et,"talk"],[17,-481,L,"idle"],[13.4,-481.6,0,"look"],[13,-480.3,et,"talk"],[8.6,-481.4,z,"idle2"],[27.2,-482.6,L,"talk"],[37.4,-481,L,"wait"],[38.2,-479.6,-2,"text"],[36,-495,L,"talk"],[35.8,-494,et+.6,"talk"],[29,-445,z,"wait"],...[-499,-506,-515.5,-527,-533.4,-539,-544.2,-551,-562,-573,-586].map((s,t)=>[24.8+(s+484)*.128,s,t%3?L+.2*(t%5-2):z,t%4===1?"talk":t%3===0?"look":"idle2"]),...[-541,-546.4,-552,-557,-562.6].map((s,t)=>[29.9,s,t%2?z:L,t%2?"talk":"wait"])];var Q1={n:321,made:{"\u0938\u0941\u0928 \u091A\u093E\u0901\u0926\u0940 \u092A\u0938\u0932":[6,109],"\u0938\u093F\u0930\u0915 \u0921\u0938\u0928\u093E":[12,13,82,86,99],"\u092D\u093E\u0901\u0921\u093E \u092A\u0938\u0932":[20,54],\u091C\u094D\u0935\u0947\u0932\u0930\u094D\u0938:[43],"\u0932\u0941\u0917\u093E \u092A\u0938\u0932":[59,61,113,167,169,170],"\u092E\u093F\u0920\u093E\u0908 \u092A\u0938\u0932":[65],Jutta:[75,163],\u092B\u0930\u094D\u0928\u093F\u091A\u0930:[87,237],"\u091C\u0941\u0924\u094D\u0924\u093E \u092A\u0938\u0932":[105,143],"\u0928\u094D\u092F\u0942 \u0924\u0941\u0932\u0938\u0940 \u0936\u094D\u0930\u0943\u0902\u0917\u093E\u0930":[116],"\u092E\u094B\u092C\u093E\u0907\u0932 \u092A\u0938\u0932":[127,249,280,290],"\u0916\u093E\u091C\u093E \u0918\u0930":[151],"\u092E\u0947\u0921\u093F\u0915\u0932 \u0939\u0932":[180],\u092E\u0947\u0921\u093F\u0915\u0932:[181],\u0921\u0947\u0928\u094D\u091F\u0932:[183],"\u0914\u0937\u0927\u0940 \u092A\u0938\u0932":[197],\u0907\u092E\u094D\u092A\u094B\u0930\u093F\u092F\u092E:[230],\u0915\u092E\u094D\u092A\u094D\u092F\u0941\u091F\u0930:[261],"\u092C\u0938 \u091F\u093F\u0915\u091F":[274],\u0907\u0932\u0947\u0915\u094D\u091F\u094D\u0930\u094B\u0928\u093F\u0915\u094D\u0938:[288],"\u0915\u093F\u0930\u093E\u0928\u093E \u092A\u0938\u0932":[292],"\u092C\u093F\u091C\u0941\u0932\u0940 \u0938\u093E\u092E\u093E\u0928":[293],"\u0917\u0923\u092A\u0924\u093F \u092E\u093F\u0937\u094D\u0920\u093E\u0928 \u092D\u0923\u094D\u0921\u093E\u0930":[310]}};var ts=["win3","win2","wood2","slide","ribbon","vent","wdoor","sdoor","gdoor","shutter","shopglass","chgate","curtain","jali","gbars","gdiam","gsq","gfan","rtube","rbars","riron","rbal","rjali","clothes","dish","ac","meter","solar"],m9=Object.fromEntries(ts.map((s,t)=>[s,t]));var y9=new Set(Object.values(Q1.made).flat());var w7=new F,b7=new F,_7=new wt(0,0,0,"YXZ"),S7=new rt,E7=new _,T7=new _(1,1,1);var B0=(s,t,e)=>s<t?t:s>e?e:s,O0=s=>s-Math.round(s/6.28318531)*6.28318531;var _e="Trolley",pi=1.637;var Bn=1.736,H0=-.625,mi=Bn-H0,es=1.12;var is=1.38,ns=.96,ss=(s,t,e,i)=>{s.h=i;let n=Math.sin(i),r=Math.cos(i);return s.ax=t-n*(pi+mi),s.az=e-r*(pi+mi),s.spin=0,s.yA=void 0,s};function rs(s,t,e,i){let n=t-Math.sin(i)*pi,r=e-Math.cos(i)*pi,a=O0(Math.atan2(n-s.ax,r-s.az)-i),o=i+B0(a,-es,es),l=Math.sin(o),c=Math.cos(o),h=n-l*mi,f=r-c*mi;return s.spin=(s.spin+(h-s.ax)*l+(f-s.az)*c)%1e3,s.ax=h,s.az=f,s.h=o,s.fx=l,s.fz=c,s.x=n-l*Bn,s.z=r-c*Bn,s}function as(s){let t={writable:!0,configurable:!0,enumerable:!0},e=r=>{let a=Object.create(s);for(let o in r)Object.defineProperty(a,o,{...t,value:r[o]});return a},i=s.tr=e({type:_e,spec:N[_e],x:0,y:0,z:0,h:0,fx:0,fz:1,ax:0,az:0,yA:void 0,spin:0,pitch:0,roll:0,bob:0,gone:!1,size:1,blink:0,suit:null,pr:0,pg:0,pb:0}),n=i.suit=Lt(_e,s.no,"trailer");return[i.pr,i.pg,i.pb]=n.paint,i.of=s,i.box=e({type:_e,spec:N[_e],own:s,hl:is,hw:ns,hx:is,hz:ns,J:0,x:0,y:0,z:0,h:0,fx:0,fz:1,c:0,n:0}),ss(i,s.x,s.z,s.h),rs(i,s.x,s.z,s.h),i.y=s.y,i}var ne=64,os=63,gi=24;var Se=(s,t)=>s+Math.random()*(t-s);var G0={cycle:0,moto:0,auto:0,car:1,van:1,bus:2,truck:2,tractor:1},q7=Object.keys(q1).filter(s=>!N[s].car);var X7=[1/12,1/22,1/120,1/260];var V0=1,xi=class{constructor(t){let e=this.spec=N[t];this.id=V0++,this.type=t,this.kind=G0[e.kind],this.two=!!e.two,this.x=this.y=this.z=this.h=this.v=0,this.riders=e.two&&Math.random()<(t==="bike"?.08:.36)?2:1,this.braking=!1,this.blink=0,this.skip=!1,this.hl=e.len/2,this.hw=e.wid/2,this.hx=this.hl,this.hz=this.hw,this.fo=(e.len-e.base)/2,this.nS=this.kind===2?5:this.kind===1?3:2,this.c=0,this.n=0,this.fx=0,this.fz=1;for(let i of["rx","rz","sx","sz","lx","lz","hi","lo","rh","rl","vm","sl","na"])this[i]=new Float32Array(ne);this.nd=new Int16Array(ne),this.ed=new Int16Array(ne),this.rk=new Int16Array(ne),this.rd=new Int8Array(ne),this.near=[],this.fade=1,this.fd=0,this.nw=new Float32Array(ne),this.ax=new Float32Array(gi),this.az=new Float32Array(gi),this.ad=new Float32Array(gi),this.ai=new Int32Array(gi),this.J=0,this.occ=Math.random()<.45?3:1,this.temper=Se(.84,1.2),this.lane=Math.random(),this.jit=Se(-.35,.35),this.size=Se(.985,1.02),this.pitch=this.roll=this.bob=0,this.dive=0,this.spin=0,this.met(2),this.clear()}met(t,e){this.no=zn(this.type,this.id*4+t,this.spec.kind,n=>e?.some(r=>r!==this&&r.type===this.type&&r.suit?.ci===n));let i=this.suit=Lt(this.type,this.no,this.spec.kind);[this.pr,this.pg,this.pb]=i.paint,this.type==="AutoRickshaw"&&(this.pr=-1),this.type==="Tractor"&&!this.tr&&as(this)}clear(){this.back=0,this.out=0,this.wb=!1,this.head=-1,this.u=0,this.off=0,this.offV=0,this.want=0,this.acc=0,this.done=!1,this.pass=0,this.passOff=0,this.still=0,this.wait=0,this.go=-1,this.knot=0,this.stuck=0,this.nose=0,this.need=0,this.tt=0,this.blk=!1,this.polite=0,this.dq=0,this.held=0,this.hold=!1,this.shut=0,this.calm=0,this.wmax=5+Math.random()*3,this.hit=0,this.jolt=0,this.honkT=Se(2,9),this.stop=0,this.stopT=Se(8,45),this.node=-1,this.nodeD=99,this.inJ=!1,this.gone=!1,this.nd.fill(0),this.J=0,this.age=0,this.by=null,this.loose=null,this.lie=this.lift=this.angry=0,this.saw=this.look=null,this.shy=this.shyTo=this.gaze=this.sqT=this.tw=this.tip=this.cau=this.stay=0,this.sx0=1e9,this.sz0=0}at(t,e,i){let n=Math.floor(t),r=t-n,a=n&os,o=n+1&os;return i.x=this.sx[a]+(this.sx[o]-this.sx[a])*r+(this.lx[a]+(this.lx[o]-this.lx[a])*r)*e,i.z=this.sz[a]+(this.sz[o]-this.sz[a])*r+(this.lz[a]+(this.lz[o]-this.lz[a])*r)*e,i}};var kt=(s,t,e)=>s<t?t:s>e?e:s,Z=(s,t,e)=>s+(t-s)*e,vi=s=>(s=kt(s,0,1),s*s*(3-2*s)),ls=s=>s-6.283185*Math.round(s/6.283185),yi=s=>new Promise(t=>setTimeout(t,s)),cs=s=>259.4-.185*(s+66),Mi=(s,t)=>[t*(Math.sin(s*1.31)+.6*Math.sin(s*2.17+1)+.3*Math.sin(s*4.7+2)),t*(Math.sin(s*1.07+3)+.5*Math.sin(s*2.63)+.3*Math.sin(s*5.3+1))],hs=(s,t,e)=>{let i=s.length-1,n=kt(t,0,1)*i,r=Math.min(i-1,n|0),a=n-r,o=u=>s[kt(u,0,i)],l=o(r-1),c=o(r),h=o(r+1),f=o(r+2);for(let u=0;u<3;u++)e[u]=.5*(2*c[u]+(h[u]-l[u])*a+(2*l[u]-5*c[u]+4*h[u]-f[u])*a*a+(3*c[u]-l[u]-3*h[u]+f[u])*a*a*a);return e},wi=[{id:"opening",name:"The opening flight",secs:12.1,wait:0,start:s=>s.opening()},{id:"valley",name:"Over the valley",secs:14,ap:0,pose(s,t,e){let i=e.G.film.lib.title(4+s*1.8,e.tmp);t.p.set(i.x,i.y,i.z),t.l.set(i.x+i.fx*200,i.y+i.fy*200,i.z+i.fz*200),t.fov=44}},{id:"river",name:"Up the Tinau, under the bridge",secs:13,ap:0,pose(s,t){let e=hs([[-318,9.1,-196],[-312,9,-232],[-303,8.9,-272],[-285,9.4,-322],[-262,12,-376],[-236,20,-430]],s/13,[]),i=hs([[-300,10.5,-262],[-288,11,-310],[-262,14,-372],[-236,22,-440],[-218,28,-500],[-205,32,-560]],s/13,[]);t.p.set(...e),t.l.set(...i),t.fov=52,t.roll=Math.sin(s*.7)*.02}},{id:"bus",name:"Beside a bus",secs:12,ap:.012,start(s){s.who=s.put("IndianBus",2.6,-330,8.4,110)},pose(s,t,e,i){let n=e.who,r=vi(s/12);e.beside(t,n,Z(-3.6,-5.2,r),Z(1.3,2.3,r),Z(9.5,-1.5,r),i),e.look(t,n,0,1.7,Z(1.6,2.8,r)),t.fov=Z(44,52,r);let a=Mi(s,.02);t.l.x+=a[0],t.l.y+=a[1]}},{id:"bike",name:"Behind a motorbike",secs:12,ap:.02,start(s){s.who=s.put("Pulsar135",-.6,-330,11.5,190)},pose(s,t,e,i){let n=e.who,r=vi(s/12),a=Z(3.5,.35,r),o=Z(3.1,4.3,r);e.beside(t,n,-Math.sin(a)*o*.75,Z(.75,1.45,r),-Math.cos(a)*o,i),e.look(t,n,0,1.05,.25),t.fov=46;let l=Mi(s*1.3,.02);t.l.x+=l[0],t.l.y+=l[1]}},{id:"lens",name:"Long lens by the road",secs:10,ap:.09,start(s){s.who=s.put("Tata2515",-1.2,-138,8.2),s.put("Pulsar135",2.2,-122,8.6)},pose(s,t,e){let n=Mi(s*.8,.05),r=e.who;t.p.set(cs(-32)-.2,e.G.world.ground(cs(-32),-32)+1.15,-32);let a=Math.hypot(r.x-t.p.x,r.z-t.p.z),o=kt((a-9)/14,0,1);e.look(t,r,0,1.6,0),o<1?(e.hold??=t.l.clone(),t.l.lerpVectors(e.hold,t.l,o)):e.hold=void 0,t.l.x+=n[0],t.l.y+=n[1],t.f=kt(a-3,7,200),t.fov=13}},{id:"people",name:"People in the street",secs:10,ap:.036,wait:6,start(s){s.faces()},pose(s,t,e){let i=e.who,n=e.spot,r=n.a+n.d*(s/10-.5)*.75,a=Z(n.r,n.r*.82,vi(s/10));e.near.lerp(e.V.set(i.x,i.y+1.35*(i.scale||1),i.z),.03);let o=Mi(s,.012);t.p.set(e.near.x+Math.sin(r)*a,e.near.y+.12+o[1],e.near.z+Math.cos(r)*a),t.l.copy(e.near),t.l.x+=o[0],t.fov=30}},{id:"crane",name:"Crane over Traffic Chowk",secs:12,ap:0,start(s){s.put("IndianBus",2.6,-120,8),s.put("TukTuk",0,-80,7)},pose(s,t,e){let i=vi(s/12),n=e.G.world.ground(247,20);t.p.set(Z(246.5,240,i),n+Z(1.3,31,i*i*(2-i)),Z(16,52,i)),t.l.set(Z(247,238,i),n+Z(3.2,2,i),Z(-40,-62,i)),t.fov=Z(40,54,i)}},{id:"mine",name:"My own path",secs:0,ap:0,wait:0,pose(s,t,e){e.replay(s,t)}}],On={"1920 x 1080":[1920,1080],"1080 x 1920 (upright)":[1080,1920],"2560 x 1440":[2560,1440],"3840 x 2160":[3840,2160],"1280 x 720":[1280,720]},W0=`body.cine>*:not(#c):not(#cine),body.cine #hud{display:none!important}body.cine{background:#000}body.cine #c{object-fit:contain}
#cine{position:fixed;left:16px;top:16px;z-index:50;width:300px;max-height:calc(100vh - 32px);overflow:auto;background:#1a1536ee;color:#fffdf6;border-radius:10px;padding:14px;font:15px/1.35 system-ui,sans-serif}#cine h2{font:400 24px/1.1 var(--sign);margin:0 0 8px;color:var(--gold)}#cine .s{display:grid;gap:4px;margin:0 0 10px}
#cine button{font:inherit;text-align:left;color:inherit;background:#fffdf61c;border:0;border-radius:6px;padding:5px 10px;cursor:pointer}#cine button.now{background:var(--gold);color:#1a1536}#cine button:disabled{opacity:.45}#cine .go{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-top:10px}#cine .go button{text-align:center}#cine .rec{grid-column:1/3;background:var(--red);font-weight:700}
#cine label{display:grid;grid-template-columns:104px 1fr;align-items:center;gap:8px;margin:5px 0}#cine select,#cine input{font:inherit;width:100%;box-sizing:border-box;background:#fffdf6;color:#1a1536;border:0;border-radius:5px;padding:4px 6px}#cine p{margin:8px 0 0;min-height:20px;font-size:14px;opacity:.92}#cine.away{display:none}`,Hn=class{constructor(t,e){let i=t.THREE;this.G=t,this.game=e,this.on=!1,this.t=0,this.o={p:new i.Vector3,l:new i.Vector3,fov:50,f:0,roll:0},this.tmp={},this.V=new i.Vector3,this.near=new i.Vector3,this.eye={x:0,y:0,z:0},this.set={size:"1920 x 1080",fps:30,n:16,blur:180,ap:1,secs:"",slow:1},this.shot=wi[1];try{this.track=JSON.parse(localStorage.galliPath||"null")}catch{}let n=document.createElement("style");n.textContent=W0,document.head.append(n);let r=this.dom=document.createElement("div");r.id="cine";let a=(o,l,c)=>`<label><span>${l}</span><select data-k="${o}">${c.map(([h,f])=>`<option value="${h}"${h==this.set[o]?" selected":""}>${f}</option>`).join("")}</select></label>`;r.innerHTML=`<h2>Cinema</h2><div class="s">${wi.map(o=>`<button data-shot="${o.id}">${o.name}</button>`).join("")}</div><div class="s" id="mine" hidden><button data-a="fly">Fly the camera</button><button data-a="track">Record my path</button></div>${a("size","Picture",Object.keys(On).map(o=>[o,o]))}${a("fps","Pictures a second",[[24,24],[25,25],[30,30],[60,60]])}${a("n","Quality",[[1,"Test (no blur)"],[8,"Quick"],[16,"Good"],[32,"Very good"],[64,"Best, slow"]])}${a("blur","Motion blur",[[0,"None"],[90,"Short"],[180,"Like a film"],[300,"Long"]])}${a("ap","Soft background",[[0,"None"],[.5,"A little"],[1,"As planned"],[2,"A lot"]])}${a("slow","Speed",[[1,"Normal"],[.5,"Half"],[.25,"A quarter"]])}<label><span>Seconds</span><input data-k="secs" inputmode="decimal" placeholder="as planned"></label><div class="go"><button data-a="play">Preview</button><button data-a="still">Save a still</button><button class="rec" data-a="rec">Make the film</button><button data-a="hide">Hide this (H)</button><button data-a="out">Leave</button></div><p></p>`,r.addEventListener("click",o=>{let l=o.target.closest("button");if(l){if(l.dataset.shot){this.shot=wi.find(c=>c.id===l.dataset.shot),this.paint(),this.shot.id!=="mine"?this.play():(this.token={},this.done=null,this.game.stop(),this.game.run(),this.end(),this.say(this.track?"Preview shows your last path, or record a new one.":"Fly the camera, then press Enter to record."));return}this[{fly:"fly",track:"take",play:"play",still:"still",rec:"rec",hide:"hide",out:"leave"}[l.dataset.a]]()}}),r.addEventListener("change",o=>{let l=o.target.dataset.k;l&&(this.set[l]=l==="size"||l==="secs"?o.target.value:+o.target.value)});for(let o of["keydown","keyup","pointerdown"])r.addEventListener(o,l=>l.stopPropagation());addEventListener("keydown",o=>{!this.on||o.target.dataset?.k||(o.code==="KeyH"?(o.stopImmediatePropagation(),this.hide()):o.code==="Escape"?(o.stopImmediatePropagation(),this.busy?this.stop=!0:this.dom.classList.contains("away")?this.hide():this.leave()):this.flying&&o.code==="Enter"?(o.stopImmediatePropagation(),this.take()):this.flying||o.stopImmediatePropagation())},!0),document.body.append(r),this.paint()}say(t){this.dom.querySelector("p").textContent=t}paint(){for(let t of this.dom.querySelectorAll("[data-shot]"))t.classList.toggle("now",t.dataset.shot===this.shot.id);this.dom.querySelector("#mine").hidden=this.shot.id!=="mine";for(let t of this.dom.querySelectorAll("button,select,input"))t.disabled=this.busy&&t.dataset.a!=="rec";this.dom.querySelector("[data-a=rec]").textContent=this.busy?"Stop here":"Make the film",this.dom.querySelector("[data-a=track]").textContent=this.taking?"Stop recording (Enter)":"Record my path (Enter)"}hide(){this.dom.classList.toggle("away")}open(){if(this.on)return;let t=this.G.camera;this.on=!0,document.body.classList.add("cine"),this.dom.classList.remove("away"),this.home=t.mode==="free",t.craft&&t.free(!1),t.free(!0),this.G.input.lock(!0),this.say(this.game.best?"Pick a shot to see it.":"Fine shading was switched off to keep the game fast. For the best films, load the page again and open Cinema first."),this.shot.id!=="mine"&&this.play()}leave(){if(document.activeElement?.blur(),this.busy){this.stop=!0;return}this.end(),this.on=!1,this.clean(!1),this.flying=this.taking=!1,document.body.classList.remove("cine");let t=this.G;t.camera.cine=null,t.world.keep=null,t.input.lock(!1),t.camera.mode==="free"&&t.camera.free(!1),t.camera.first=!0,t.ui?.refresh?.()}clean(t){let e=this.G,i=t&&this.on&&this.shot.id!=="opening";e.jobs.draw.group&&(e.jobs.draw.group.visible=!i),e.player.root.visible=!(i&&this.shot.id!=="mine")}end(){let t=this.G;for(let e of this.cast||[])e.line=e.pace=void 0;this.cast=[],this.who=this.hold=void 0,t.film.on&&t.film.end(),t.camera.cine=null}begin(){this.end(),this.flying=this.taking=!1;let t=this.G,e=t.camera,i=this.shot;t.input.lock(!0),i.id!=="opening"&&e.mode!=="free"&&e.free(!0),this.t=0,this.o.roll=this.o.f=0,this.base=void 0,this.ap=i.ap||0,i.pose&&(e.cine=this,this.still_=!0)}async ready(t){let e=this.G,i=this.game,n=this.shot;if(this.begin(),n.id==="mine"&&!this.track)throw Error("Record a path first: fly the camera, then press Enter.");if(n.id==="opening")return n.start(this);let r=n.id==="bus"||n.id==="bike"?[285,-300]:n.id==="people"?[258,-60]:n.id==="lens"?[263,-90]:null;r?(this.o.p.set(r[0],e.world.ground(...r)+6,r[1]),this.o.l.set(r[0]-20,this.o.p.y-3,r[1]+60),this.fixed=!0):n.pose(0,this.o,this,0),await this.run(n.wait??4,r),this.fixed=!1,n.start?.(this),n.start&&await this.run(.4),this.t=0,this.hold=this.base=void 0}async run(t){let e=this.G,i=this.token,n=Math.round(t*30);for(let r=0;r<n;r++)if(this.still_=!0,this.game.tick(1/30),this.game.view(1/30),r%5===0&&(this.game.stream(),await this.tiles()),this.parts(1/30),r%6===0&&await yi(0),i!==this.token)throw this.old;this.still_=!1}async tiles(){let t=this.G.world;for(let e=0;e<600&&t.pending.size;e++)await yi(16),this.game.stream()}parts(t){let e=this.G;this.clean(!0),e.time+=t,e.world.t.value=e.time;for(let i of[e.traffic,e.crowd,e.life,e.jobs])i.frame(t)}put(t,e,i,n,r=40){for(let a of[0,9,-9,18,-18,28,40]){let o=this.put1(t,e,i+a,n,r);if(o)return o}throw Error("No room for the "+t+" just now. Try again.")}put1(t,e,i,n,r){let a=this.G,o=a.traffic,l=a.graph.nearest(259.4-.185*(i+66),i);if(!l||!l.e.one)return;let c=new xi(t);c.line=e,c.pace=n;for(let h of o.list.slice())if(!this.cast.includes(h)){let f=(h.x-l.x)*Math.sin(l.h)+(h.z-l.z)*Math.cos(l.h);Math.abs((h.x-l.x)*Math.cos(l.h)-(h.z-l.z)*Math.sin(l.h))<7&&f>-20&&f<r&&o.take(h)}if(o.place(c,l.e,Math.round(l.s/l.e.step),1,1))return c.v=n,c.off=c.want=kt(e,c.oa,c.ob),c.stopT=99,c.clearT=1,o.list.push(c),a.world.movers.add(c),this.cast.push(c),c}faces(){let t=this.G,e=t.world,i=t.crowd.list,n=-1e9;for(let r of i){if(r.state!=="still"||Math.hypot(r.x-258,r.z+60)>75||e.inside(r.x,r.y+1,r.z))continue;let a=0;for(let o of i)o!==r&&Math.hypot(o.x-r.x,o.z-r.z)<7&&a++;for(let o=0;o<6.28;o+=.4)for(let l of[3.4,4.6]){let c=!0;for(let u=-.45;u<=.45&&c;u+=.15)for(let d=.8;d<=l+.4;d+=.6)if(e.inside(r.x+Math.sin(o+u)*d,r.y+1.3,r.z+Math.cos(o+u)*d)||i.some(p=>p!==r&&Math.hypot(p.x-r.x-Math.sin(o+u)*d,p.z-r.z-Math.cos(o+u)*d)<.7)){c=!1;break}if(!c)continue;let h=Math.cos(ls(o-r.h)),f=a*.5+h*2+0-Math.hypot(r.x-258,r.z+60)*.02;f>n&&(n=f,this.who=r,this.spot={a:o,r:l,d:Math.random()<.5?1:-1})}}if(!this.who)throw Error("Nobody is standing well just now. Try again.");this.near.set(this.who.x,this.who.y+1.35*(this.who.scale||1),this.who.z)}opening(){let t=this.G,e=t.film,i=t.camera;i.mode==="free"&&i.free(!1),t.world.keep=e.path(),e.tt=5,t.spawn(),e.near={x:259.4,z:-66},e.open(!1),t.input.lock(!0)}beside(t,e,i,n,r,a){let o=this.base=this.base===void 0?e.h:this.base+ls(e.h-this.base)*(1-Math.exp(-2.5*a)),l=Math.sin(o),c=Math.cos(o);t.p.set(e.x+l*r-c*i*-1,e.y+n,e.z+c*r-l*i);let h=this.G.world;for(let f=0;f<10&&h.inside(t.p.x,t.p.y-.6,t.p.z);f++)t.p.x+=(e.x-t.p.x)*.1,t.p.z+=(e.z-t.p.z)*.1}look(t,e,i,n,r){let a=Math.sin(e.h),o=Math.cos(e.h);t.l.set(e.x+a*r+o*i,e.y+n,e.z+o*r-a*i)}frame(t){let e=this.G,i=e.cam,n=this.o,r=this.shot;if(this.clean(!this.flying),this.still_||(this.t+=t),!this.fixed){if(!this.still_&&!this.busy&&this.t>this.secs){this.done?.();return}r.pose(this.t,n,this,t)}i.up.set(0,1,0),i.position.copy(n.p),n.q?i.quaternion.copy(n.q):(i.lookAt(n.l),n.roll&&i.rotateZ(n.roll));let a=i.aspect<1?Math.min(75,n.fov*1.35):n.fov;Math.abs(i.fov-a)>.001&&(i.fov=a,i.updateProjectionMatrix());let o=this.eye,l=Math.min(.5,25/Math.max(1,n.p.distanceTo(n.l)));o.x=n.p.x+(n.l.x-n.p.x)*l,o.z=n.p.z+(n.l.z-n.p.z)*l,o.y=e.world.ground(o.x,o.z)??0;let c=e.camera;c.focus=o,c.fly.copy(n.p)}get secs(){let t=this.shot,e=parseFloat(this.set.secs);return t.id==="mine"?this.track?.length/this.track?.hz||0:e>0?Math.min(e,120):t.secs}fly(){this.end();let t=this.G;this.flying=!0,t.camera.mode!=="free"&&t.camera.free(!0),t.input.lock(!1),this.taking=!1,this.say("W A S D and mouse, E up, Q down. Enter starts and stops the recording. B takes the drone."),document.activeElement?.blur();let e=t.camera.frame;this.un??=(t.camera.frame=i=>{e.call(t.camera,i),this.on&&this.flying&&this.watch(i)},1),this.paint()}watch(t){let e=this.taking;if(!e)return;e.time+=t;let i=this.G.cam;for(;e.p.length/60<=e.time&&e.p.length<7200;)e.p.push([...i.position.toArray(),...i.quaternion.toArray(),i.fov])}take(){if(this.flying||this.fly(),!this.taking)return this.taking={time:0,p:[]},this.say("Recording. Enter stops it."),this.paint();let t=this.taking.p;if(this.taking=!1,this.paint(),t.length<60)return this.say("Too short. Fly for a second or more.");for(let n=1;n<t.length;n++){let r=0;for(let a=3;a<7;a++)r+=t[n][a]*t[n-1][a];if(r<0)for(let a=3;a<7;a++)t[n][a]*=-1}let e=[],i=14;for(let n=0;n<t.length;n+=2){let r=Array(8).fill(0),a=0;for(let o=-i;o<=i;o++){let l=t[kt(n+o,0,t.length-1)],c=Math.exp(-o*o/60);a+=c;for(let h=0;h<8;h++)r[h]+=l[h]*c}e.push(r.map(o=>+(o/a).toFixed(5)))}this.track={hz:30,length:e.length-1,p:e};try{localStorage.galliPath=JSON.stringify(this.track)}catch{}this.say(`Your path is ${(this.track.length/30).toFixed(1)} seconds long. Press Preview.`)}replay(t,e){let i=this.track,n=kt(t*i.hz,0,i.length-.001),r=n|0,a=n-r,o=i.p[r],l=i.p[r+1],c=h=>Z(o[h],l[h],a);e.q=(this.Q??=new this.G.THREE.Quaternion).set(c(3),c(4),c(5),c(6)).normalize(),e.p.set(c(0),c(1),c(2)),e.l.set(0,0,-30).applyQuaternion(e.q).add(e.p),e.fov=c(7)}async play(){if(this.busy)return;let t=this.token={};this.old??=Error("old"),this.o.q=null;try{if(this.say("Getting the street ready..."),this.game.stop(),await this.ready(),t!==this.token)return;this.game.run(),this.say(""),this.done=()=>{this.done=null,this.play()}}catch(e){if(t!==this.token)return;this.game.run(),this.say(e.message)}}gl(){if(this.Q3)return;let t=this.G.THREE,e=(i,n,r)=>{let a=new t.ShaderMaterial({uniforms:n,depthTest:!1,depthWrite:!1,blending:r?t.CustomBlending:t.NoBlending,blendSrc:t.OneFactor,blendDst:t.OneFactor,blendEquation:t.AddEquation,vertexShader:"varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}",fragmentShader:"varying vec2 u;"+i}),o=new t.Scene,l=new t.Mesh(new t.PlaneGeometry(2,2),a);return l.frustumCulled=!1,o.add(l),{m:a,s:o}};this.C3=new t.Camera,this.Q3=[e("uniform sampler2D a;uniform float k;void main(){vec3 c=texture2D(a,u).rgb;c=mix(c/12.92,pow((c+.055)/1.055,vec3(2.4)),step(.04045,c));gl_FragColor=vec4(c*k,k);}",{a:{value:null},k:{value:1}},!0),e("uniform sampler2D a;uniform float s;float r(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}void main(){vec3 c=texture2D(a,u).rgb;c=mix(c*12.92,1.055*pow(max(c,1e-5),vec3(1./2.4))-.055,step(.0031308,c));gl_FragColor=vec4(c+(r(gl_FragCoord.xy+s)-.5)/255.,1.);}",{a:{value:null},s:{value:0}})]}async picture(t,e=!0){let i=this.G,n=this.game,r=i.R,a=i.cam,o=i.THREE,l=this.set.n>=16&&this.ap*this.set.ap>.03?Math.max(e?48:96,this.set.n):this.set.n,c=r.domElement.width,h=r.domElement.height,f=e?t*this.set.blur/360:0,u=this.ap*this.set.ap,d=new o.Vector2(0,0);(!this.grab||this.grab.image.width!==c||this.grab.image.height!==h)&&(this.grab?.dispose(),this.sum?.dispose(),this.grab=new o.FramebufferTexture(c,h),this.grab.minFilter=this.grab.magFilter=o.NearestFilter,this.sum=new o.WebGLRenderTarget(c,h,{type:o.FloatType,depthBuffer:!1,minFilter:o.NearestFilter,magFilter:o.NearestFilter}));let p=v=>{if(v<2e-4){v&&n.view(.001);return}let w=Math.max(1,Math.ceil(v*60-1e-6));for(let M=0;M<w;M++)n.tick(v/w);n.view(v),this.parts(v)},m=r.autoClear,[x,g]=this.Q3;for(let v=0;v<l;v++){p(v?f/l:e?t-f*(l-1)/l:1e-5),v||(n.stream(),await this.tiles(),a.updateMatrixWorld());let w=a.projectionMatrix.elements,M=a.position.clone(),S=w[8],b=w[9],E=0,P=0;if(l>1&&(E=((v*.754877+.5)%1-.5)*2/c,P=((v*.56984+.5)%1-.5)*2/h),u>0&&l>1){let k=u*Math.sqrt((v+.5)/l),O=v*2.399963*(l>8?7:1),X=Math.cos(O)*k,$=Math.sin(O)*k,it=Math.max(.8,this.o.f||a.position.distanceTo(this.o.l));this.V.set(X,$,0).applyQuaternion(a.quaternion),a.position.add(this.V),w[8]-=X*w[0]/it,w[9]-=$*w[5]/it}if(w[8]-=E,w[9]-=P,a.projectionMatrixInverse.copy(a.projectionMatrix).invert(),a.updateMatrixWorld(),n.draw(),r.copyFramebufferToTexture(this.grab,d),a.position.copy(M),w[8]=S,w[9]=b,a.projectionMatrixInverse.copy(a.projectionMatrix).invert(),a.updateMatrixWorld(),r.setRenderTarget(this.sum),r.autoClear=!1,!v){let k=r.getClearAlpha();r.setClearAlpha(0);let O=r.getClearColor(new o.Color);r.setClearColor(0,0),r.clear(),r.setClearColor(O,k)}x.m.uniforms.a.value=this.grab,x.m.uniforms.k.value=1/l,r.render(x.s,this.C3),r.setRenderTarget(null),r.autoClear=m}g.m.uniforms.a.value=this.sum.texture,g.m.uniforms.s.value=(this.no=(this.no||0)+1)%64*5.588,r.render(g.s,this.C3)}dress(t){let e=this.G.q,i=this.game.speed;if(t){this.was={...e},this.game.stop();for(let a of["far","mid","near","objFar"])e[a]&&(e[a]=i.base[a]*1.5);e.part=i.base.part;let[n,r]=On[this.set.size];this.game.size(n,r,1),this.gl()}else Object.assign(e,this.was),this.game.size(),this.sum?.dispose(),this.grab?.dispose(),this.sum=this.grab=null,this.game.run();this.G.world.dirty=!0}save(t,e){let i=document.createElement("a");i.href=URL.createObjectURL(t),i.download=e,i.click(),setTimeout(()=>URL.revokeObjectURL(i.href),6e4),this.last=t}async still(){if(this.busy)return;this.busy=!0,this.token={},this.done=null,this.paint();let t=this.t,e=this.G.camera.cine||this.flying||this.G.film.on;try{e||await this.ready(),this.say("Taking the picture..."),this.dress(!0),this.flying&&(this.o.f=0,this.ap=0),this.still_=!0,await this.picture(1/this.set.fps,!1),await new Promise(n=>this.G.R.domElement.toBlob(r=>{this.save(r,`galli-${this.shot.id}.png`),n()})),this.say("Saved in your downloads.")}catch(i){console.error(i),this.say(i.message)}finally{this.dress(!1),this.still_=!1,this.busy=!1,this.t=t,this.paint(),this.flying||(this.done=()=>{this.done=null,this.play()})}}async rec(){if(this.busy){this.stop=!0;return}this.token={},this.done=null,this.busy=!0,this.stop=!1,this.o.q=null,this.paint();let t=this.G.sound?.ac,[e,i]=On[this.set.size],n=this.set.fps,r=[],a,o,l,c=!1,h=0;try{if(!window.VideoEncoder)throw Error("This browser cannot write films. Chrome and Edge can.");let f={codec:e*i>9e6?"avc1.640034":e*i>23e5?"avc1.640033":"avc1.64002a",width:e,height:i,framerate:n,bitrate:Math.round(e*i*n*(n>30?.3:.42)),bitrateMode:"variable",latencyMode:"quality",avc:{format:"avc"}};if(!(await VideoEncoder.isConfigSupported(f)).supported)throw Error("This computer cannot write a film of that size. Try a smaller one.");a=new VideoEncoder({output:(g,v)=>{v?.decoderConfig?.description&&(l=new Uint8Array(v.decoderConfig.description.slice?.(0)??v.decoderConfig.description));let w=new Uint8Array(g.byteLength);g.copyTo(w),r.push({data:w,key:g.type==="key"})},error:g=>o=g}),a.configure(f),await t?.suspend?.(),this.dress(!0),c=!0,this.say("Getting the street ready..."),await this.ready();let u=this.set.slow/n,d=Math.max(1,Math.round(this.secs*n/this.set.slow)),p=performance.now(),m=this.G.film;for(;h<d&&!this.stop&&!o&&!(this.shot.id==="opening"&&!m.on);h++){this.G.R.domElement.width!==e&&this.game.size(e,i,1),await this.picture(u);let g=new VideoFrame(this.G.R.domElement,{timestamp:Math.round(h*1e6/n),duration:Math.round(1e6/n)});for(a.encode(g,{keyFrame:h%n===0}),g.close();a.encodeQueueSize>3;)await yi(4);await yi(0);let v=(performance.now()-p)/(h+1)*(d-h-1)/1e3;this.say(`Picture ${h+1} of ${d}. About ${v>90?Math.round(v/60)+" minutes":Math.ceil(v)+" seconds"} left.`)}if(o)throw o;if(await a.flush(),a.close(),!r.length)throw Error("Nothing was filmed.");let x=Gn({w:e,h:i,fps:n,avcC:l},r);this.save(x,`galli-${this.shot.id}-${i}p.mp4`),this.say(`Saved in your downloads: ${(h/n).toFixed(1)} seconds, ${(x.size/1e6).toFixed(0)} MB. There is no sound in it.`)}catch(f){console.error(f),this.say(f.message||"That did not work.")}finally{c&&this.dress(!1),this.busy=!1,this.end(),this.paint(),t?.resume?.()}}},K7={SHOTS:wi},J7=(s,t)=>new Hn(s,t);export{Hn as Cinema,wi as SHOTS,J7 as default,K7 as lib};
/*! Bundled license information:

three/build/three.core.js:
three/build/three.module.js:
  (**
   * @license
   * Copyright 2010-2026 Three.js Authors
   * SPDX-License-Identifier: MIT
   *)
*/
