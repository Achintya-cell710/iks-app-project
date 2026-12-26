(function () {
  'use strict';
  const DATA_URL = 'data/utsav-maharashtra-2027.json';
  const $ = id => document.getElementById(id);
  let calendarData = null, activeFilter = 'all', calendarMode = 'auto', manualCalendar = '';
  const profiles = [
    {id:'hindi',name:'Hindi Panchang',native:'हिन्दी पंचांग',language:'Hindi',states:['Delhi','Uttar Pradesh','Uttarakhand','Madhya Pradesh','Bihar','Chhattisgarh','Jharkhand','Haryana','Rajasthan','Himachal Pradesh']},
    {id:'marathi',name:'Marathi Panchang',native:'मराठी पंचांग',language:'Marathi',states:['Maharashtra']},
    {id:'kannada',name:'Kannada Panchang',native:'ಕನ್ನಡ ಪಂಚಾಂಗ',language:'Kannada',states:['Karnataka']},
    {id:'gujarati',name:'Gujarati Calendar',native:'ગુજરાતી પંચાંગ',language:'Gujarati',states:['Gujarat']},
    {id:'tamil',name:'Tamil Calendar',native:'தமிழ் நாள்காட்டி',language:'Tamil',states:['Tamil Nadu']},
    {id:'telugu',name:'Telugu Panchangam',native:'తెలుగు పంచాంగం',language:'Telugu',states:['Andhra Pradesh','Telangana']},
    {id:'malayalam',name:'Malayalam Calendar',native:'മലയാളം കലണ്ടർ',language:'Malayalam',states:['Kerala']},
    {id:'bengali',name:'Bengali Panjika',native:'বাংলা পঞ্জিকা',language:'Bengali',states:['West Bengal','Tripura']},
    {id:'odia',name:'Odia Panji',native:'ଓଡ଼ିଆ ପଞ୍ଜିକା',language:'Odia',states:['Odisha']},
    {id:'assamese',name:'Assamese Panjika',native:'অসমীয়া পঞ্জিকা',language:'Assamese',states:['Assam']},
    {id:'punjabi',name:'Punjabi Calendar',native:'ਪੰਜਾਬੀ ਕੈਲੰਡਰ',language:'Punjabi',states:['Punjab']},
    {id:'kashmiri',name:'Kashmiri Calendar',native:'کٲشُر کیلنڈر',language:'Kashmiri',states:['Jammu and Kashmir']}
  ];
  const localDate = iso => { const [y,m,d]=iso.split('-').map(Number); return new Date(y,m-1,d,12); };
  const dateText = iso => localDate(iso).toLocaleDateString('en-IN',{weekday:'long',day:'numeric',month:'long',year:'numeric'});
  const esc = value => String(value==null?'':value).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  function location(){ return typeof currentLocation!=='undefined'&&currentLocation?currentLocation:null; }
  function autoProfile(){
    const loc=location(); if(!loc||!loc.state) return null;
    return profiles.find(p=>p.states.includes(loc.state)) || null;
  }
  function activeProfile(){
    return calendarMode==='manual' ? profiles.find(p=>p.id===manualCalendar) : autoProfile();
  }
  function profileHasData(profile){ return !!profile&&profile.id==='marathi'&&!!calendarData; }
  function scopeText(){
    const loc=location(), profile=activeProfile();
    if(!loc) return 'Choose a city or use GPS to suggest the right regional calendar. You can always change the tradition manually.';
    const place=[loc.name,loc.state].filter(Boolean).join(', ');
    if(!profile) return 'We could not confidently suggest a regional calendar for '+place+'. Choose one manually.';
    if(profileHasData(profile)) return profile.name+' selected for '+place+'. This preview uses a curated 2027 Pune reference; local tithi and sunrise variations are not yet calculated.';
    const rollout=['hindi','kannada','tamil','telugu','malayalam'];
    if(rollout.includes(profile.id)) return profile.name+' selected for '+place+'. The 2027 regional source framework is connected; festival dates are being added and cross-checked. No dates from another region are substituted.';
    return profile.name+' suggested for '+place+'. Its regional festival dataset is not connected yet. We will not substitute dates from another region.';
  }
  function updateScope(){
    const loc=location(), profile=activeProfile(), intro=document.querySelector('.utsav-intro .note');
    const kicker=document.querySelector('.utsav-kicker');
    const homeHeading=document.querySelector('#s-today .today-festivals .card.wide > small');
    if(intro) intro.textContent=scopeText();
    if(kicker) kicker.textContent=(profile?profile.name.toUpperCase():'INDIAN REGIONAL CALENDARS')+' · '+(calendarMode==='auto'?'AUTO':'MANUAL');
    if(homeHeading) homeHeading.textContent=profileHasData(profile)?'UPCOMING IN MAHARASHTRA · पुढील सण':profile?'UPCOMING · '+profile.name.toUpperCase():'UPCOMING OBSERVANCES · आगामी पर्व';
    const status=$('utsav-coverage-status');
    if(status) status.textContent=profileHasData(profile)
      ? 'Festival data available · Maharashtra · Pune reference · 2027'
      : profile ? (['hindi','kannada','tamil','telugu','malayalam'].includes(profile.id) ? '2027 source framework connected · festival dates in preparation' : 'Regional profile recognised · festival data not connected') : 'Select a location or calendar tradition';
  }
  function installCalendarPicker(){
    const intro=document.querySelector('.utsav-intro'); if(!intro||$('utsav-calendar-settings')) return;
    const panel=document.createElement('div'); panel.id='utsav-calendar-settings'; panel.className='utsav-calendar-settings';
    panel.innerHTML='<div class="utsav-setting-row"><label for="utsav-calendar-mode">Calendar selection</label><select id="utsav-calendar-mode"><option value="auto">Automatic · based on location</option><option value="manual">Choose manually</option></select></div><div class="utsav-setting-row" id="utsav-manual-row" hidden><label for="utsav-calendar-profile">Calendar tradition</label><select id="utsav-calendar-profile">'+profiles.map(p=>'<option value="'+p.id+'">'+esc(p.name)+' · '+esc(p.native)+'</option>').join('')+'</select></div><div class="utsav-coverage-status" id="utsav-coverage-status" aria-live="polite"></div>';
    intro.appendChild(panel);
    const mode=$('utsav-calendar-mode'), choice=$('utsav-calendar-profile'), row=$('utsav-manual-row');
    mode.value=calendarMode; choice.value=manualCalendar||'marathi';
    mode.addEventListener('change',()=>{calendarMode=mode.value;row.hidden=calendarMode!=='manual';refresh();});
    choice.addEventListener('change',()=>{manualCalendar=choice.value;refresh();});
    row.hidden=calendarMode!=='manual';
  }
  function card(event,index){
    const d=localDate(event.date);
    return '<button type="button" class="utsav-item" data-utsav-index="'+index+'"><span class="utsav-date"><b>'+d.getDate()+'</b><small>'+d.toLocaleDateString('en-IN',{month:'short'})+'</small></span><span><strong>'+esc(event.name)+'</strong><span class="mr-name">'+esc(event.mr)+'</span><span class="utsav-meta">'+esc(event.tithi)+' · '+esc(event.category.toUpperCase())+'</span></span></button>';
  }
  function details(event){
    const target=$('utsav-detail'); if(!target)return;
    target.innerHTML='<b>'+esc(event.name)+'</b><div class="mr-name">'+esc(event.mr)+'</div><div class="utsav-meta">'+dateText(event.date)+' · '+esc(event.tithi)+'</div><p class="note" style="margin:10px 0 0">'+esc(event.description)+'</p>';
  }
  function renderLists(){
    if(!calendarData)return;
    const profile=activeProfile(), available=profileHasData(profile);
    const list=$('utsav-list'), home=$('today-utsav-list');
    if(!available){
      const message=profile?profile.name+' is selected. Its verified regional festival data is not available in this preview yet. No dates from another region are being shown.':'Choose a location to identify a regional calendar, or select a tradition manually.';
      if(list)list.innerHTML='<div class="utsav-empty">'+esc(message)+'</div>';
      if(home)home.innerHTML='<div class="utsav-empty">'+esc(message)+'</div>';
      updateScope(); return;
    }
    const items=calendarData.events.map((event,index)=>({event,index})).filter(x=>activeFilter==='all'||x.event.category===activeFilter);
    if(list)list.innerHTML=items.length?items.map(x=>card(x.event,x.index)).join(''):'<div class="utsav-empty">No observances in this category.</div>';
    if(home){
      const today=new Date();today.setHours(0,0,0,0);
      const upcoming=calendarData.events.map((event,index)=>({event,index})).filter(x=>localDate(x.event.date)>=today).slice(0,3);
      home.innerHTML=upcoming.length?upcoming.map(x=>card(x.event,x.index)).join(''):'<div class="utsav-empty">No upcoming entries in this sample calendar.</div>';
    }
    updateScope();
  }
  function renderCalendar(){
    const cal=$('cal'); if(!cal)return;
    cal.querySelectorAll('.festival-dot').forEach(dot=>dot.remove());
    cal.querySelectorAll('.cell').forEach(cell=>cell.classList.remove('has-utsav'));
    if(!profileHasData(activeProfile())||!calendarData)return;
    cal.querySelectorAll('.cell').forEach(cell=>{
      const day=String(Number(cell.dataset.d)).padStart(2,'0');
      const iso=cur.getFullYear()+'-'+String(cur.getMonth()+1).padStart(2,'0')+'-'+day;
      const matches=calendarData.events.filter(e=>e.date===iso); if(!matches.length)return;
      cell.classList.add('has-utsav');
      const dot=document.createElement('span');dot.className='festival-dot';dot.textContent=matches[0].mr;cell.appendChild(dot);
      cell.title=matches.map(e=>e.name+' — '+e.mr).join('\n');
    });
  }
  function clearSelectedDetails(){
    const target=$('utsav-detail');
    if(target) target.textContent='Choose an observance from the currently selected calendar to see its details.';
  }
  function refresh(){clearSelectedDetails();renderLists();renderCalendar();}
  function bind(){
    const filters=$('utsav-filters');
    if(filters)filters.addEventListener('click',e=>{
      const button=e.target.closest('[data-utsav-filter]');if(!button)return;
      activeFilter=button.dataset.utsavFilter;
      filters.querySelectorAll('[data-utsav-filter]').forEach(b=>b.setAttribute('aria-pressed',String(b===button)));
      renderLists();
    });
    document.addEventListener('click',e=>{
      const button=e.target.closest('[data-utsav-index]');if(!button||!profileHasData(activeProfile()))return;
      const item=calendarData.events[Number(button.dataset.utsavIndex)];if(item)details(item);
      if($('s-utsav')&&!$('s-utsav').classList.contains('on')&&typeof activateScreen==='function')activateScreen('utsav');
    });
    const nav=document.querySelector('.nav button[data-s="utsav"]');if(nav)nav.addEventListener('click',refresh);
    const cal=$('cal');if(cal)cal.addEventListener('click',e=>{
      const cell=e.target.closest('.cell');if(!cell||!profileHasData(activeProfile()))return;
      const iso=cur.getFullYear()+'-'+String(cur.getMonth()+1).padStart(2,'0')+'-'+String(Number(cell.dataset.d)).padStart(2,'0');
      const item=calendarData.events.find(x=>x.date===iso);if(item)details(item);
    });
    // Location can be resolved asynchronously after GPS permission is granted.
    // Re-render regional calendar selection only after the canonical location state is saved.
    window.addEventListener('kaladrishti:locationchange',refresh);
    const locationButton=$('locb');if(locationButton)locationButton.addEventListener('click',()=>setTimeout(refresh,0));
    const sheet=$('sw');if(sheet)sheet.addEventListener('click',()=>setTimeout(refresh,0));
  }
  async function init(){
    installCalendarPicker();bind();
    try{
      const response=await fetch(DATA_URL,{cache:'no-cache'});if(!response.ok)throw new Error('HTTP '+response.status);
      calendarData=await response.json();if(!calendarData||!Array.isArray(calendarData.events))throw new Error('Invalid festival data');
      const original=window.cal;if(typeof original==='function')window.cal=function(){original();renderCalendar();};
      refresh();
    }catch(error){
      const message='Utsav Darshan data could not be loaded. Refresh the page to try again.';
      if($('utsav-list'))$('utsav-list').textContent=message;
      if($('today-utsav-list'))$('today-utsav-list').textContent=message;
      console.error('[Utsav Darshan]',error);
    }
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();