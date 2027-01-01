(function () {
  'use strict';
  const DATA_FILES = {hindi:'data/utsav-hindi-delhi-2027.json',marathi:'data/utsav-maharashtra-2027.json',kannada:'data/utsav-kannada-bengaluru-2027.json',tamil:'data/utsav-tamil-chennai-2027.json',malayalam:'data/utsav-malayalam-thiruvananthapuram-2027.json'};
  let dataCache = {}, loadingKey = null;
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
  function dataKey(profile){if(!profile)return null;if(profile.id==='telugu'){const loc=location();return loc&&loc.state==='Andhra Pradesh'?'telugu-ap':'telugu-ts';}return profile.id;}
  function dataPath(profile){const key=dataKey(profile);return key==='telugu-ap'?'data/utsav-telugu-vijayawada-2027.json':key==='telugu-ts'?'data/utsav-telugu-hyderabad-2027.json':DATA_FILES[key]||null;}
  function profileHasData(profile){const key=dataKey(profile);return !!key&&!!dataCache[key]&&Array.isArray(dataCache[key].events);}
  function scopeText(){
    const loc=location(), profile=activeProfile();
    if(!loc) return 'Choose a city or use GPS to suggest the right regional calendar. You can always change the tradition manually.';
    const place=[loc.name,loc.state].filter(Boolean).join(', ');
    if(!profile) return 'We could not confidently suggest a regional calendar for '+place+'. Choose one manually.';
    if(profileHasData(profile)) return profile.name+' selected for '+place+'. Showing the '+dataCache[dataKey(profile)].referenceLocation.city+' 2027 reference. Dates are preliminary; local ritual timing may vary.';
    const rollout=['hindi','kannada','tamil','telugu','malayalam'];
    if(rollout.includes(profile.id)) return profile.name+' selected for '+place+'. No regional dataset is available for this selected location yet. No dates from another region are substituted.';
    return profile.name+' suggested for '+place+'. Its regional festival dataset is not connected yet. We will not substitute dates from another region.';
  }
  function updateScope(){
    const loc=location(), profile=activeProfile(), intro=document.querySelector('.utsav-intro .note');
    const kicker=document.querySelector('.utsav-kicker');
    const homeHeading=document.querySelector('#s-today .today-festivals .card.wide > small');
    if(intro) intro.textContent=scopeText();
    const heading=document.querySelector('#s-utsav .utsav-intro h2');
    if(heading) heading.textContent=profile?profile.native:'उत्सव दर्शन';
    const introNote=document.querySelector('#s-utsav .utsav-intro .note');
    if(introNote) introNote.textContent=profile ? 'Explore festivals, tithis and observances from the selected regional calendar. The reference city and source are shown with each event; local customs may differ.' : 'Choose a location or calendar tradition to explore regional observances. Unsupported regions are never filled with another region’s dates.';
    if(kicker) kicker.textContent=(profile?profile.name.toUpperCase():'INDIAN REGIONAL CALENDARS')+' · '+(calendarMode==='auto'?'AUTO':'MANUAL');
    if(homeHeading) homeHeading.textContent=profile?'UPCOMING · '+profile.name.toUpperCase():'UPCOMING OBSERVANCES · आगामी पर्व';
    const status=$('utsav-coverage-status');
    if(status) status.textContent=profileHasData(profile) ? '2027 festival reference · '+dataCache[dataKey(profile)].referenceLocation.city+' · preliminary' : profile ? 'No dataset connected for this profile/location' : 'Select a location or calendar tradition';
  }
  function createCustomPicker({id,label,items,value,onChange}) {
    const wrap=document.createElement('div');wrap.className='utsav-setting-row kd-picker';wrap.dataset.picker=id;
    const labelEl=document.createElement('span');labelEl.className='kd-picker-label';labelEl.textContent=label;
    const trigger=document.createElement('button');trigger.type='button';trigger.className='kd-picker-trigger';trigger.setAttribute('aria-haspopup','listbox');trigger.setAttribute('aria-expanded','false');
    const valueEl=document.createElement('span');valueEl.className='kd-picker-value';
    const chevron=document.createElement('span');chevron.className='kd-picker-chevron';chevron.setAttribute('aria-hidden','true');chevron.textContent='⌄';
    trigger.append(valueEl,chevron);
    const menu=document.createElement('div');menu.className='kd-picker-menu';menu.setAttribute('role','listbox');menu.id=id+'-options';trigger.setAttribute('aria-controls',menu.id);
    let selected=value;
    function render(){
      const active=items.find(item=>item.value===selected)||items[0];
      valueEl.textContent=active.label;trigger.setAttribute('aria-label',label+': '+active.label);
      menu.innerHTML='';
      items.forEach((item,index)=>{
        const option=document.createElement('button');option.type='button';option.className='kd-picker-option';option.setAttribute('role','option');option.setAttribute('aria-selected',String(item.value===selected));option.textContent=item.label;option.dataset.value=item.value;
        option.addEventListener('click',()=>{if(selected!==item.value){selected=item.value;render();onChange(selected);}close();trigger.focus();});
        menu.appendChild(option);
      });
    }
    function open(){document.querySelectorAll('.kd-picker.is-open').forEach(other=>{if(other!==wrap){other.classList.remove('is-open');other.querySelector('.kd-picker-trigger')?.setAttribute('aria-expanded','false');}});wrap.classList.add('is-open');trigger.setAttribute('aria-expanded','true');const current=menu.querySelector('[aria-selected="true"]');if(current)current.focus();}
    function close(){wrap.classList.remove('is-open');trigger.setAttribute('aria-expanded','false');}
    trigger.addEventListener('click',()=>wrap.classList.contains('is-open')?close():open());
    trigger.addEventListener('keydown',event=>{if(event.key==='ArrowDown'||event.key==='Enter'||event.key===' '){event.preventDefault();open();}});
    menu.addEventListener('keydown',event=>{
      const options=[...menu.querySelectorAll('.kd-picker-option')],index=options.indexOf(document.activeElement);
      if(event.key==='Escape'){event.preventDefault();close();trigger.focus();}
      else if(event.key==='ArrowDown'||event.key==='ArrowUp'){event.preventDefault();options[Math.max(0,Math.min(options.length-1,index+(event.key==='ArrowDown'?1:-1)))].focus();}
      else if(event.key==='Home'||event.key==='End'){event.preventDefault();(event.key==='Home'?options[0]:options[options.length-1]).focus();}
    });
    wrap.append(labelEl,trigger,menu);render();
    return {element:wrap,setValue(next){selected=next;render();},close};
  }
  function installCalendarPicker(){
    const intro=document.querySelector('.utsav-intro');if(!intro||$('utsav-calendar-settings'))return;
    const panel=document.createElement('div');panel.id='utsav-calendar-settings';panel.className='utsav-calendar-settings';
    const modeItems=[{value:'auto',label:'Automatic · based on location'},{value:'manual',label:'Choose manually'}];
    if(!manualCalendar)manualCalendar='marathi';
    const modePicker=createCustomPicker({id:'utsav-calendar-mode',label:'Calendar selection',items:modeItems,value:calendarMode,onChange:value=>{calendarMode=value;profilePicker.element.hidden=value!=='manual';refresh();}});
    const profilePicker=createCustomPicker({id:'utsav-calendar-profile',label:'Calendar tradition',items:profiles.map(p=>({value:p.id,label:p.name+' · '+p.native})),value:manualCalendar,onChange:value=>{manualCalendar=value;refresh();}});
    profilePicker.element.hidden=calendarMode!=='manual';
    panel.append(modePicker.element,profilePicker.element);
    const status=document.createElement('div');status.className='utsav-coverage-status';status.id='utsav-coverage-status';status.setAttribute('aria-live','polite');panel.appendChild(status);
    intro.appendChild(panel);
    document.addEventListener('click',event=>{if(!panel.contains(event.target))panel.querySelectorAll('.kd-picker.is-open').forEach(picker=>{picker.classList.remove('is-open');picker.querySelector('.kd-picker-trigger')?.setAttribute('aria-expanded','false');});});
  }
  function categoryLabel(category){
    return ({festival:'Festival',purnima:'Purnima',amavasya:'Amavasya',jayanti:'Jayanti',vrat:'Vrat',observance:'Observance'})[category]||'Observance';
  }
  function card(event,index){
    const d=localDate(event.date);
    const summary=event.description||'A regional observance. Check the selected calendar source for tradition-specific details.';
    const active=$('utsav-detail')&&$('utsav-detail').dataset.eventId===event.id;
    return '<button type="button" class="utsav-item" data-utsav-index="'+index+'" aria-pressed="'+String(!!active)+'"><span class="utsav-date"><b>'+d.getDate()+'</b><small>'+d.toLocaleDateString('en-IN',{month:'short'})+'</small></span><span class="utsav-item-copy"><strong>'+esc(event.name)+'</strong><span class="mr-name">'+esc(event.native||event.mr||'')+'</span><span class="utsav-meta">'+esc(event.tithi||'Tithi not supplied')+' · '+categoryLabel(event.category)+'</span><span class="utsav-summary">'+esc(summary)+'</span></span></button>';
  }
  function details(event){
    const target=$('utsav-detail'); if(!target)return;
    const data=calendarData||{},ref=data.referenceLocation||{},source=data.source||{};
    const sourceUrl=event.sourceUrl||source.url||'';
    const status=event.sourceStatus||'preliminary';
    target.dataset.eventId=event.id||'';
    target.innerHTML='<div class="utsav-detail-heading"><div><b>'+esc(event.name)+'</b><div class="mr-name">'+esc(event.native||event.mr||'')+'</div></div><span class="utsav-status">'+esc(status==='preliminary'?'PRELIMINARY REFERENCE':status.toUpperCase())+'</span></div><div class="utsav-detail-facts"><span><small>REFERENCE DATE</small><strong>'+dateText(event.date)+'</strong></span><span><small>OBSERVANCE TYPE</small><strong>'+categoryLabel(event.category)+'</strong></span><span><small>PANCHANG CONTEXT</small><strong>'+esc(event.tithi||'Not supplied by source')+'</strong></span><span><small>REFERENCE LOCATION</small><strong>'+esc([ref.city,ref.state].filter(Boolean).join(', ')||'Not specified')+'</strong></span></div><p class="utsav-description">'+esc(event.description||'The source does not provide a detailed explanation for this entry.')+'</p><p class="utsav-caution">This is a calendar reference date, not a calculated puja muhurta or guaranteed local observance date. Local sunrise, tithi rules and sampradaya may affect observance.</p>'+(sourceUrl?'<a class="utsav-source" href="'+esc(sourceUrl)+'" target="_blank" rel="noopener noreferrer">Source: '+esc(source.name||'Calendar reference')+' ↗</a>':'<span class="utsav-source">Source attribution is not available in this data pack.</span>');
  }
  function renderLists(){
    const profile=activeProfile(), available=profileHasData(profile);
    calendarData=available?dataCache[dataKey(profile)]:null;
    const list=$('utsav-list'), home=$('today-utsav-list');
    if(!available){
      const message=profile?profile.name+' is selected. No regional festival sample is connected for this location yet. No dates from another region are being shown.':'Choose a location to identify a regional calendar, or select a tradition manually.';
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
  function renderSelectedDayFestivals(){
    const target=$('calendar-selected-festivals');if(!target)return;
    if(!calendarData){target.innerHTML='<div class="calendar-festival-empty">Select a supported regional calendar to see festivals for this date.</div>';return;}
    const iso=sel.getFullYear()+'-'+String(sel.getMonth()+1).padStart(2,'0')+'-'+String(sel.getDate()).padStart(2,'0');
    const matches=calendarData.events.filter(event=>event.date===iso);
    if(!matches.length){target.innerHTML='<div class="calendar-festival-empty">No festival or observance is listed for this selected date in the current regional reference.</div>';return;}
    const ref=calendarData.referenceLocation||{},source=calendarData.source||{};
    target.innerHTML='<div class="calendar-festival-heading">FESTIVALS & OBSERVANCES</div>'+matches.map(event=>'<article class="calendar-festival"><strong>'+esc(event.name)+'</strong>'+(event.native||event.mr?'<span class="calendar-festival-native">'+esc(event.native||event.mr)+'</span>':'')+(event.tithi?'<span class="calendar-festival-tithi">'+esc(event.tithi)+'</span>':'')+(event.description?'<p>'+esc(event.description)+'</p>':'')+'<small>PRELIMINARY REFERENCE · '+esc([ref.city,ref.state].filter(Boolean).join(', ')||'Regional calendar')+'</small></article>').join('')+(source.url?'<a class="calendar-festival-source" href="'+esc(source.url)+'" target="_blank" rel="noopener noreferrer">Source: '+esc(source.name||'Calendar reference')+' ↗</a>':'');
  }
  function renderCalendar(){
    const cal=$('cal'); if(!cal)return;
    cal.querySelectorAll('.festival-dot').forEach(dot=>dot.remove());
    cal.querySelectorAll('.cell').forEach(cell=>{cell.classList.remove('has-utsav');cell.removeAttribute('title');});
    calendarData=profileHasData(activeProfile())?dataCache[dataKey(activeProfile())]:null;
    if(calendarData)cal.querySelectorAll('.cell').forEach(cell=>{
      const day=String(Number(cell.dataset.d)).padStart(2,'0');
      const iso=cur.getFullYear()+'-'+String(cur.getMonth()+1).padStart(2,'0')+'-'+day;
      const matches=calendarData.events.filter(e=>e.date===iso); if(!matches.length)return;
      cell.classList.add('has-utsav');
      const dot=document.createElement('span');dot.className='festival-dot';dot.textContent=matches.length>1?matches.length+' events':matches[0].mr;cell.appendChild(dot);
      cell.title=matches.map(e=>e.name+' — '+(e.native||e.mr||'')).join('\n');
    });
    renderSelectedDayFestivals();
  }
  function revealDetails(){
    const target=$('utsav-detail');if(!target)return;
    target.classList.remove('kd-detail-enter');
    void target.offsetWidth;
    target.classList.add('kd-detail-enter');
    target.scrollIntoView({behavior:window.matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth',block:'start'});
  }
  function clearSelectedDetails(){
    const target=$('utsav-detail');
    if(target){target.textContent='Select an observance below to explore its date, Panchang context and source.';delete target.dataset.eventId;}
  }
  async function refresh(){clearSelectedDetails();const profile=activeProfile(),key=dataKey(profile),path=dataPath(profile);if(key&&path&&!dataCache[key]&&loadingKey!==key){loadingKey=key;try{const response=await fetch(path,{cache:'no-cache'});if(!response.ok)throw new Error('HTTP '+response.status);const data=await response.json();if(!Array.isArray(data.events))throw new Error('Invalid regional data');dataCache[key]=data;}catch(error){console.error('[Utsav Darshan]',error);}finally{loadingKey=null;}}renderLists();renderCalendar();}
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
      calendarData=dataCache[dataKey(activeProfile())];const item=calendarData.events[Number(button.dataset.utsavIndex)];if(item){details(item);renderLists();revealDetails();}
      if($('s-utsav')&&!$('s-utsav').classList.contains('on')&&typeof activateScreen==='function')activateScreen('utsav');
    });
    const nav=document.querySelector('.nav button[data-s="utsav"]');if(nav)nav.addEventListener('click',refresh);
    const todayNav=document.querySelector('.nav button[data-s="today"]');if(todayNav)todayNav.addEventListener('click',refresh);
    const cal=$('cal');if(cal)cal.addEventListener('click',e=>{
      const cell=e.target.closest('.cell');if(!cell||!profileHasData(activeProfile()))return;
      const iso=cur.getFullYear()+'-'+String(cur.getMonth()+1).padStart(2,'0')+'-'+String(Number(cell.dataset.d)).padStart(2,'0');
      const item=calendarData.events.find(x=>x.date===iso);if(item){details(item);renderLists();revealDetails();}
    });
    // Location can be resolved asynchronously after GPS permission is granted.
    // Re-render regional calendar selection only after the canonical location state is saved.
    window.addEventListener('kaladrishti:locationchange',()=>{setTimeout(refresh,0);});
    const locationButton=$('locb');if(locationButton)locationButton.addEventListener('click',()=>setTimeout(refresh,0));
    const sheet=$('sw');if(sheet)sheet.addEventListener('click',()=>setTimeout(refresh,0));
  }
  async function init(){
    installCalendarPicker();bind();
    const original=window.cal;if(typeof original==='function')window.cal=function(){original();renderCalendar();};
    refresh();
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();