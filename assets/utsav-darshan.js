/* Utsav Darshan — curated Maharashtra observances for 2027.
   Calendar dates reference: Drik Panchang Marathi Calendar, Pune.
   This list is intentionally separate from the prototype Panchang astronomy engine. */
(() => {
'use strict';
const EVENTS=[
['2027-01-03','Saphala Ekadashi','सफला एकादशी','vrat','Pausha · Krishna Ekadashi','A Vishnu observance on Krishna Paksha Ekadashi.'],
['2027-01-15','Makara Sankranti','मकर संक्रांती','festival','Sun enters Makara','Solar transition marking Uttarayana in the traditional calendar.'],
['2027-01-18','Pausha Putrada Ekadashi','पौष पुत्रदा एकादशी','vrat','Pausha · Shukla Ekadashi','A traditional Ekadashi vrata.'],
['2027-01-22','Shakambhari Purnima','शाकंभरी पौर्णिमा','purnima','Pausha · Shukla Purnima','Full-moon observance associated with Shakambhari Devi.'],
['2027-02-02','Shattila Ekadashi','षट्तिला एकादशी','vrat','Magha · Krishna Ekadashi','A traditional Ekadashi vrata associated with sesame.'],
['2027-02-06','Mauni Amavasya','मौनी अमावस्या','amavasya','Magha · Krishna Amavasya','New-moon observance traditionally associated with silence and spiritual practice.'],
['2027-02-10','Ganesha Jayanti','गणेश जयंती','jayanti','Magha · Shukla Chaturthi','A Maharashtra-observed birth anniversary of Shri Ganesha.'],
['2027-02-11','Vasant Panchami','वसंत पंचमी','festival','Magha · Shukla Panchami','Welcomes spring and is associated with Saraswati.'],
['2027-02-17','Jaya Ekadashi','जया एकादशी','vrat','Magha · Shukla Ekadashi','A traditional Ekadashi vrata.'],
['2027-02-21','Magha Purnima','माघ पौर्णिमा','purnima','Magha · Shukla Purnima','Full-moon observance in the month of Magha.'],
['2027-03-06','Maha Shivaratri','महाशिवरात्री','festival','Phalguna · Krishna Chaturdashi','Night-long observance dedicated to Lord Shiva.'],
['2027-03-08','Somavati Amavasya','सोमवती अमावस्या','amavasya','Phalguna · Krishna Amavasya','Amavasya falling on a Monday.'],
['2027-03-18','Amalaki Ekadashi','आमलकी एकादशी','vrat','Phalguna · Shukla Ekadashi','A traditional Ekadashi vrata associated with the amla tree.'],
['2027-03-21','Holi / Holika Dahan','होळी / होलिका दहन','festival','Phalguna · Purnima','Festival of colours, with Holika Dahan observed on the preceding evening.'],
['2027-03-22','Dhulivandan','धुळवड','festival','Phalguna · Krishna Pratipada','The colour-play day following Holika Dahan in the Marathi tradition.'],
['2027-04-02','Papamochani Ekadashi','पापमोचनी एकादशी','vrat','Chaitra · Krishna Ekadashi','A traditional Ekadashi vrata.'],
['2027-04-07','Gudi Padwa','गुढीपाडवा','festival','Chaitra · Shukla Pratipada','Marathi New Year and the beginning of Chaitra Shukla Paksha.'],
['2027-04-07','Chaitra Navratri Begins','चैत्र नवरात्रारंभ','festival','Chaitra · Shukla Pratipada','Nine-night observance beginning on Chaitra Shukla Pratipada.'],
['2027-04-15','Rama Navami','राम नवमी','festival','Chaitra · Shukla Navami','Celebration of the birth of Shri Rama.'],
['2027-04-17','Kamada Ekadashi','कामदा एकादशी','vrat','Chaitra · Shukla Ekadashi','A traditional Ekadashi vrata.'],
['2027-04-20','Hanuman Jayanti','हनुमान जयंती','jayanti','Chaitra · Shukla Purnima','Hanuman birth observance in the Marathi calendar.'],
['2027-04-20','Chaitra Purnima','चैत्र पौर्णिमा','purnima','Chaitra · Shukla Purnima','Full-moon tithi of the Chaitra month.'],
['2027-05-08','Parashurama Jayanti','परशुराम जयंती','jayanti','Vaishakha · Shukla Tritiya','Traditional birth anniversary of Parashurama.'],
['2027-05-09','Akshaya Tritiya','अक्षय्य तृतीया','festival','Vaishakha · Shukla Tritiya','A widely observed auspicious day in the Hindu calendar.'],
['2027-05-16','Mohini Ekadashi','मोहिनी एकादशी','vrat','Vaishakha · Shukla Ekadashi','A traditional Ekadashi vrata.'],
['2027-05-18','Narasimha Jayanti','नृसिंह जयंती','jayanti','Vaishakha · Shukla Chaturdashi','Commemorates the manifestation of Lord Narasimha.'],
['2027-05-20','Buddha Purnima','बुद्ध पौर्णिमा','purnima','Vaishakha · Shukla Purnima','Buddha Purnima, also known as Vaishakha Purnima.'],
['2027-06-04','Shani Jayanti','शनि जयंती','jayanti','Vaishakha · Krishna Amavasya','Traditional birth observance of Shani.'],
['2027-06-14','Nirjala Ekadashi','निर्जला एकादशी','vrat','Jyeshtha · Shukla Ekadashi','A traditional Ekadashi vrata; fasting practices vary.'],
['2027-06-18','Vat Purnima Vrat','वट पौर्णिमा व्रत','vrat','Jyeshtha · Shukla Purnima','A prominent Maharashtra vrata observed by many married women.'],
['2027-07-14','Devshayani Ekadashi','देवशयनी एकादशी','vrat','Ashadha · Shukla Ekadashi','Marks the traditional beginning of Chaturmas.'],
['2027-07-18','Guru Purnima','गुरु पौर्णिमा','purnima','Ashadha · Shukla Purnima','A day to honour teachers and spiritual guides.'],
['2027-08-06','Nag Panchami','नाग पंचमी','festival','Shravana · Shukla Panchami','Traditional worship of Nagas.'],
['2027-08-12','Shravana Putrada Ekadashi','श्रावण पुत्रदा एकादशी','vrat','Shravana · Shukla Ekadashi','A traditional Ekadashi vrata.'],
['2027-08-17','Narali Purnima','नारळी पौर्णिमा','purnima','Shravana · Shukla Purnima','A coastal Maharashtra festival marking the seasonal transition for fishing communities.'],
['2027-08-17','Raksha Bandhan','रक्षाबंधन','festival','Shravana · Shukla Purnima','Celebration of the bond between siblings.'],
['2027-08-25','Krishna Janmashtami','श्रीकृष्ण जन्माष्टमी','festival','Shravana · Krishna Ashtami','Celebration of the birth of Shri Krishna.'],
['2027-08-31','Pola','पोळा','festival','Shravana · Amavasya','Maharashtra festival honouring working cattle.'],
['2027-09-03','Hartalika Teej','हरतालिका तृतीया','vrat','Bhadrapada · Shukla Tritiya','A vrata dedicated to Goddess Parvati, widely observed in Maharashtra.'],
['2027-09-04','Ganesh Chaturthi','गणेश चतुर्थी','festival','Bhadrapada · Shukla Chaturthi','Beginning of the major Maharashtra Ganesh festival.'],
['2027-09-14','Ganesh Visarjan / Anant Chaturdashi','गणेश विसर्जन / अनंत चतुर्दशी','festival','Bhadrapada · Shukla Chaturdashi','The traditional concluding immersion day of the public Ganesh festival.'],
['2027-09-15','Bhadrapada Purnima','भाद्रपद पौर्णिमा','purnima','Bhadrapada · Shukla Purnima','Full-moon tithi of Bhadrapada.'],
['2027-09-30','Navratri Begins','नवरात्रारंभ','festival','Ashwina · Shukla Pratipada','Beginning of Sharad Navratri.'],
['2027-10-07','Durga Ashtami','दुर्गाष्टमी','festival','Ashwina · Shukla Ashtami','Eighth day of Sharad Navratri.'],
['2027-10-09','Vijayadashami / Dasara','विजयादशमी / दसरा','festival','Ashwina · Shukla Dashami','Celebration of the victory of good over evil.'],
['2027-10-14','Kojagiri Purnima','कोजागिरी पौर्णिमा','purnima','Ashwina · Shukla Purnima','Autumn full-moon observance, widely celebrated in Maharashtra.'],
['2027-10-27','Dhanteras','धनत्रयोदशी','festival','Ashwina · Krishna Trayodashi','First major day in the Diwali festival sequence.'],
['2027-10-28','Narak Chaturdashi','नरक चतुर्दशी','festival','Ashwina · Krishna Chaturdashi','A Diwali observance associated with the defeat of Narakasura.'],
['2027-10-29','Lakshmi Pujan / Diwali Amavasya','लक्ष्मीपूजन / दिवाळी अमावस्या','festival','Ashwina · Krishna Amavasya','Main Lakshmi Pujan night in the Maharashtra calendar.'],
['2027-10-30','Bali Pratipada','बलिप्रतिपदा','festival','Kartika · Shukla Pratipada','A key day of the Diwali period in Maharashtra.'],
['2027-10-31','Bhau Beej','भाऊबीज','festival','Kartika · Shukla Dwitiya','Celebration of the bond between brothers and sisters.'],
['2027-11-10','Devutthana Ekadashi','देवउठनी एकादशी','vrat','Kartika · Shukla Ekadashi','Marks the traditional end of Chaturmas.'],
['2027-11-11','Tulasi Vivah','तुळशी विवाह','festival','Kartika · Shukla Dwadashi','Ceremonial marriage of Tulasi and Vishnu.'],
['2027-11-14','Kartika Purnima','कार्तिक पौर्णिमा','purnima','Kartika · Shukla Purnima','Full-moon observance of Kartika.'],
['2027-11-20','Kalabhairav Jayanti','कालभैरव जयंती','jayanti','Kartika · Krishna Ashtami','Traditional observance dedicated to Kalabhairava.'],
['2027-11-24','Utpanna Ekadashi','उत्पन्ना एकादशी','vrat','Margashirsha · Krishna Ekadashi','A traditional Ekadashi vrata.'],
['2027-12-04','Champa Shashthi','चंपाषष्ठी','festival','Margashirsha · Shukla Shashthi','Important Maharashtra observance dedicated to Khandoba.'],
['2027-12-09','Gita Jayanti / Mokshada Ekadashi','गीता जयंती / मोक्षदा एकादशी','jayanti','Margashirsha · Shukla Ekadashi','Commemorates the teaching of the Bhagavad Gita.'],
['2027-12-13','Dattatreya Jayanti','दत्त जयंती','jayanti','Margashirsha · Shukla Purnima','Traditional birth anniversary of Dattatreya.']
].map(([date,name,mr,type,tithi,about])=>({date,name,mr,type,tithi,about}));
let activeFilter='all';
const $=s=>document.querySelector(s);
const dateObj=iso=>new Date(iso+'T12:00:00');
function itemMarkup(x,i){const d=dateObj(x.date);return '<button type="button" class="utsav-item" data-utsav-index="'+i+'"><span class="utsav-date"><b>'+d.getDate()+'</b><small>'+d.toLocaleDateString('en-IN',{month:'short'})+'</small></span><span><strong>'+x.name+'</strong><span class="mr-name">'+x.mr+'</span><span class="utsav-meta">'+x.tithi+' · '+x.type.toUpperCase()+'</span></span></button>'}
function detailMarkup(x){const d=dateObj(x.date);return '<b>'+x.name+' · '+x.mr+'</b><div class="utsav-meta">'+d.toLocaleDateString('en-IN',{weekday:'long',day:'numeric',month:'long',year:'numeric'})+' · '+x.tithi+'</div><p class="note" style="margin:8px 0 0">'+x.about+'</p>'}
function renderList(){const root=$('#utsav-list');if(root){const filtered=EVENTS.map((x,i)=>({...x,index:i})).filter(x=>activeFilter==='all'||x.type===activeFilter);root.innerHTML=filtered.length?filtered.map(x=>itemMarkup(x,x.index)).join(''):'<div class="utsav-empty">No entries in this category for the curated 2027 list.</div>'}const home=$('#today-utsav-list');if(home){const today=new Date();today.setHours(0,0,0,0);const upcoming=EVENTS.map((x,i)=>({...x,index:i})).filter(x=>dateObj(x.date)>=today).slice(0,3);home.innerHTML=upcoming.length?upcoming.map(x=>itemMarkup(x,x.index)).join(''):'<div class="utsav-empty">No upcoming dates in the current curated list.</div>'}}
function renderCalendar(){const grid=$('#cal');if(!grid||typeof cur==='undefined')return;grid.querySelectorAll('.cell').forEach(cell=>{const day=String(+cell.dataset.d).padStart(2,'0'),iso=cur.getFullYear()+'-'+String(cur.getMonth()+1).padStart(2,'0')+'-'+day,events=EVENTS.filter(x=>x.date===iso);if(events.length){cell.classList.add('has-utsav');const dot=document.createElement('i');dot.className='festival-dot';dot.textContent=events[0].mr;cell.appendChild(dot);cell.setAttribute('aria-label',cell.getAttribute('aria-label')+', '+events.map(x=>x.name).join(', '))}});const chosen=sel.getFullYear()+'-'+String(sel.getMonth()+1).padStart(2,'0')+'-'+String(sel.getDate()).padStart(2,'0'),dayEvents=EVENTS.filter(x=>x.date===chosen),card=$('#cd');if(card&&dayEvents.length){const box=document.createElement('div');box.className='utsav-detail';box.innerHTML='<b>उत्सव दर्शन</b>'+dayEvents.map(x=>'<div style="margin-top:8px"><strong>'+x.name+'</strong><span class="mr-name">'+x.mr+'</span><small>'+x.tithi+'</small></div>').join('');card.appendChild(box)}}
function refresh(){renderList();renderCalendar()}
const originalCal=cal;
cal=function(){originalCal();renderCalendar()};
$('#utsav-filters')?.addEventListener('click',e=>{const b=e.target.closest('[data-utsav-filter]');if(!b)return;activeFilter=b.dataset.utsavFilter;$('#utsav-filters').querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));renderList()});
document.addEventListener('click',e=>{const b=e.target.closest('[data-utsav-index]');if(!b)return;const x=EVENTS[+b.dataset.utsavIndex];if(typeof activateScreen==='function'&&!$('#s-utsav').classList.contains('on'))activateScreen('utsav');const detail=$('#utsav-detail');if(detail)detail.innerHTML=detailMarkup(x)});
refresh();
})();
