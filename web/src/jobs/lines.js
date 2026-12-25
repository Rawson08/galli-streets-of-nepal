// What people say. Kind, short, a little Nepali. "Momo" never gets an s.
export const COL={job:'#ff9a1f',go:'#ffd166',drop:'#3ddc84',race:'#4cc9f0',sky:'#f72585',find:'#c9a6ff'};
export const pick=a=>a[Math.random()*a.length|0];
export const COOKS=['Sita didi','Kancha dai','Fulmaya didi','Bhim dai','Maya didi','Hari dai'];
export const EATERS=['Laxmi aunty','Gopal uncle','the barber','the phone shop boys','a hungry student','the tailor','Suntali didi','the bank guard','Krishna sir','the paan shop','a card game','the cricket kids','Bishnu dai','the pharmacy','two sleepy taxi drivers','a wedding band'];
export const HOT=['Tato tato! Still steaming. Mitho!','Ahh, hot. Here, take something extra.','So fast? Did you fly?','Dai, you are the best thing on two wheels.','Hot momo, happy life. Dhanyabaad!'];
export const WARM=['Mitho. Where is the achar?','Not bad, not bad. One more plate next time.','Warm is fine. Hungry is not fine.','Good. I started eating my own shirt.'];
export const COLD=['Is this momo or ice cream?','My grandmother’s stories are warmer than this.','I ordered lunch. This is dinner.','Cold! But I will still eat it.'];
export const SPILL=['One momo jumped out!','A momo is on the road. A dog is happy.','Careful! The momo are not wearing helmets.','The achar is on your shirt now.'];
// like: fast, soft or easy. t = share of a calm driver's time they will wait
export const RIDERS=[
  {id:'student',who:'Student',like:'fast',t:1.6,ask:'My exam starts now! {to}, chito!',end:['On time! I will even pass, maybe.','Thank you dai. Wish me luck!']},
  {id:'amma',who:'Hajurama',like:'soft',t:2.6,ask:'{to}, babu. Bistarai. My knees are older than this road.',end:['May you live long, babu.','So gentle. I nearly slept.']},
  {id:'eggs',who:'Egg seller',like:'soft',t:2.3,eggs:30,ask:'{to} please. I am holding thirty eggs. Thirty.',end:['The eggs thank you.','Come, take an egg.']},
  {id:'groom',who:'Groom',like:'fast',t:1.6,ask:'My own wedding is leaving without me! {to}!',end:['She is still there! Come and eat!','You are invited. Bring nobody.']},
  {id:'uncle',who:'Bank uncle',like:'easy',t:1.8,ask:'{to}. And no music, I am on the phone.',end:['Correct change. Correct driving.','Hello? Yes. I have arrived. Yes.']},
  {id:'tourist',who:'Trekker',like:'easy',t:1.9,ask:'Namaste! {to}, please. Is it far? Is that a cow?',end:['Amazing! Can we do it again?','Five stars. Do you take hugs?']},
  {id:'nurse',who:'Nurse',like:'fast',t:1.6,ask:'My shift is starting. {to}, chito but safe!',end:['Right on time. Drink water, dai.','Thanks. Wear your helmet!']},
  {id:'aunty',who:'Aunty',like:'easy',t:1.9,ask:'{to}. You look thin. Are you eating?',end:['Come home for dal bhat one day.','Good boy. I know a nice girl.']},
  {id:'singer',who:'Dohori singer',like:'soft',t:2.2,ask:'{to}. Softly, I am saving my voice.',end:['I will put you in a song.','La la la... yes, the voice is fine.']},
  {id:'cook',who:'Cook',like:'fast',t:1.6,ask:'I left the rice on the stove! {to}!',end:['I smell only a little smoke. Thanks!','The rice lives!']}];
export const FASTC=['Bistarai, dai!','Bistarai, bistarai! I have children!','Dai, this is a road, not a runway!','Aiya! Slowly!'];
export const SLOWC=['Chito, chito!','Dai, a goat just passed us.','Can we go a little faster?','Is it broken?'];
export const BUMPC=['Aiya! My back!','Was that a wall?','Oho! Look at the road, not at me!','Hey! I felt that in my teeth.'];
export const BRAKEC=['Oho! My nose!','Easy on the brake, dai.','I nearly sat on your head.'];
export const NEARC=['Too close! Too close!','I could smell his lunch!','Close... very close.'];
export const NICEC=['Smooth, like a new road.','You drive better than my brother.','What a nice breeze.','Ramro! Just like this.'];
export const CHAT=['So, are you married?','This road was all fields once.','Everything is expensive now, even onions.','That shop has the best sel roti. Trust me.','The hills are so clear today.','My cousin drives too. Not like you. Worse.'];
export const CREW=['Agadi badhnus! There is space for ten more!','Move up, move up, dai, didi!','Tickets, tickets! No, a goat is a full ticket.','Hold on, everybody!'];
export const CREWGO=['Jau jau! Go!','La, jau!','All in! Jau!'];
export const CREWLATE=['We are late! The aunties are looking at me!','The other bus is laughing at us!'];
export const RIVALS=['Bikash','Sarita','Dipak','Kanchi','Suresh','Pema'];
export const DARE=['Is that your real speed? Race me!','My grandfather’s bicycle is faster. Race?','Loser buys the chiya. Race?'];
export const GOATC=['Mehhh.','Meh? Mehhh!','Mehehehe.'];
