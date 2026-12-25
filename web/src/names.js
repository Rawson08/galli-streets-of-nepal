// Words painted on vehicles, as plain lists: change them here and every bus, truck and van shows the new ones. All companies are made up.
// Routes: ends of the board, the towns between, and what kind of vehicle runs them. A route system can read the same list.
export const ROUTES=[
  {a:'बुटवल',b:'काठमाडौँ',en:'Butwal - Kathmandu',via:['सुनवल','बर्दघाट','नारायणगढ','मुग्लिन'],by:'coach'},{a:'बुटवल',b:'पोखरा',en:'Butwal - Pokhara',via:['पाल्पा','वालिङ','स्याङ्जा'],by:'coach'},
  {a:'सुनौली',b:'काठमाडौँ',en:'Sunauli - Kathmandu',via:['भैरहवा','बुटवल','नारायणगढ'],by:'coach'},{a:'बुटवल',b:'नेपालगञ्ज',en:'Butwal - Nepalgunj',via:['चन्द्रौटा','भालुवाङ','कोहलपुर'],by:'coach'},
  {a:'बुटवल',b:'नारायणगढ',en:'Butwal - Narayangadh',via:['सुनवल','बर्दघाट','कावासोती'],by:'bus'},{a:'बुटवल',b:'पाल्पा',en:'Butwal - Palpa',via:['दोभान','तानसेन'],by:'bus'},
  {a:'बुटवल',b:'दाङ',en:'Butwal - Dang',via:['चन्द्रौटा','लमही','घोराही'],by:'bus'},{a:'बुटवल',b:'गुल्मी',en:'Butwal - Gulmi',via:['पाल्पा','रिडी','तम्घास'],by:'bus'},
  {a:'बुटवल',b:'भैरहवा',en:'Butwal - Bhairahawa',via:['योगीकुटी','मणिग्राम','ड्राइभर टोल'],by:'city'},{a:'बुटवल',b:'लुम्बिनी',en:'Butwal - Lumbini',via:['मणिग्राम','भैरहवा'],by:'city'},
  {a:'बुटवल',b:'सुनवल',en:'Butwal - Sunwal',via:['मोतीपुर','भुमही'],by:'city'},{a:'बुटवल',b:'सालझण्डी',en:'Butwal - Saljhandi',via:['मुर्गिया','जितगढी'],by:'city'},
  {a:'बसपार्क',b:'मिलनचोक',en:'Bus Park - Milanchok',via:['ट्राफिकचोक','हस्पिटललाइन'],by:'town'},{a:'बसपार्क',b:'देवीनगर',en:'Bus Park - Devinagar',via:['राजमार्गचौराहा'],by:'town'},
  {a:'बुटवल',b:'काठमाडौँ',en:'Butwal - Kathmandu night',via:['रात्री सेवा'],by:'coach'},{a:'रिजर्भ',b:'',en:'Reserved',via:[],by:'any'}];
export const COMPANY=['हतारको छैन','उडन्ते गोरु','ढुकुर डिलक्स','टुक्रुक्क ट्राभल्स','कोइली लाइन','झिल्के नाथे','गफाडी एक्सप्रेस','फूलपाती यातायात','चिल गाडी','तीन तारे','गल्ली एक्सप्रेस','मन्द मुस्कान','सुस्त सुस्त','जुनकीरी नाइट','घाम छाया','हावा कावा'];
export const SLOGAN=['फेरि भेटौँला','शुभ यात्रा','हेर्ने तर नजिस्कने','HORN PLEASE','विस्तारै जाऔँ','घर कुर्दैछ','ढिलो होस्, सुरक्षित होस्','सधैँ हाँसौँ','बाटो लामो छ','SLOW DRIVE LONG LIFE','आमाको आशीर्वाद','सपना ठूलो','मायाको चिनो','KEEP DISTANCE','पिर नगर्नु','नेपाल मेरो देश'];
export const FIXED={school:'विद्यालय बस',schoolE:'SCHOOL BUS',amb:'AMBULANCE',ambN:'एम्बुलेन्स',pol:'प्रहरी',polE:'POLICE',elec:'ELECTRIC',elecN:'विद्युतीय',taxi:'TAXI',taxiN:'ट्याक्सी',tour:'TOURIST',nosmoke:'धुम्रपान निषेध',stop:'STOP',care:'बालबालिका छन्',emer:'आकस्मिक ढोका',power:'POWER'};
