import { useEffect, useMemo, useState } from "react";
import { Geolocation } from "@capacitor/geolocation";
import { getPanchangForNow, mapPanchangResponse, PanchangApiError } from "./api/panchang.js";

const sections = [
  ["today", "◐", "Today"],
  ["sky", "✦", "Sky"],
  ["cal", "▦", "Calendar"],
  ["grahas", "☉", "Grahas"],
  ["eras", "◷", "Eras"],
  ["learn", "❂", "Learn"],
];

const nakshatras = [
  ["Ashwini","Ashvini Kumaras","Ketu","Horse head","Swift beginnings and healing"],
  ["Bharani","Yama","Venus","Yoni","Endurance, responsibility and transformation"],
  ["Krittika","Agni","Sun","Razor","Purification, clarity and courage"],
  ["Rohini","Brahma","Moon","Cart","Growth, beauty and nourishment"],
  ["Mrigashira","Soma","Mars","Deer head","Curiosity, searching and gentleness"],
  ["Ardra","Rudra","Rahu","Teardrop","Storms, renewal and insight"],
  ["Punarvasu","Aditi","Jupiter","Quiver","Return, restoration and abundance"],
  ["Pushya","Brihaspati","Saturn","Flower","Care, learning and nourishment"],
  ["Ashlesha","Nagas","Mercury","Serpent","Perception, depth and intuition"],
  ["Magha","Pitris","Ketu","Throne","Ancestry, legacy and authority"],
  ["Purva Phalguni","Bhaga","Venus","Hammock","Joy, creativity and relationships"],
  ["Uttara Phalguni","Aryaman","Sun","Bed","Commitment, friendship and patronage"],
  ["Hasta","Savitr","Moon","Hand","Skill, craft and resourcefulness"],
  ["Chitra","Tvashtar","Mars","Pearl","Design, brilliance and refinement"],
  ["Swati","Vayu","Rahu","Shoot","Independence, movement and flexibility"],
  ["Vishakha","Indra-Agni","Jupiter","Archway","Purpose, ambition and achievement"],
  ["Anuradha","Mitra","Saturn","Lotus","Friendship, devotion and cooperation"],
  ["Jyeshtha","Indra","Mercury","Earring","Protection, seniority and responsibility"],
  ["Mula","Nirriti","Ketu","Roots","Investigation, origins and release"],
  ["Purva Ashadha","Apas","Venus","Fan","Resolve, vitality and invigoration"],
  ["Uttara Ashadha","Vishvadevas","Sun","Elephant tusk","Enduring values and universal principles"],
  ["Shravana","Vishnu","Moon","Ear","Listening, learning and transmission"],
  ["Dhanishtha","Eight Vasus","Mars","Drum","Rhythm, resources and community"],
  ["Shatabhisha","Varuna","Rahu","Circle","Healing, inquiry and the unseen"],
  ["Purva Bhadrapada","Aja Ekapada","Jupiter","Front of a cot","Intensity, ideals and transformation"],
  ["Uttara Bhadrapada","Ahir Budhnya","Saturn","Back of a cot","Depth, stability and compassion"],
  ["Revati","Pushan","Mercury","Fish","Guidance, completion and safe journeys"],
];

const weekdays = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];
const weekdayLords = [["Ravi","Sun"],["Soma","Moon"],["Mangala","Mars"],["Budha","Mercury"],["Guru","Jupiter"],["Shukra","Venus"],["Shani","Saturn"]];
const initialPanchang = { status: "configuration", data: null, error: null, message: "Panchang values are unavailable until the app connects to its configured service." };

function localDateLabel(date) {
  // Treat the API's date-only sunrise-day label as a calendar date, not an instant.
  const value = new Date(`${date}T12:00:00Z`);
  return new Intl.DateTimeFormat("en-IN", { weekday: "long", day: "numeric", month: "long", year: "numeric", timeZone: "UTC" }).format(value);
}
function readSavedLocation() {
  try { return JSON.parse(localStorage.getItem("kd-loc") || "null"); } catch { return null; }
}
function solarTimesUtc(year,month,day,latitude,longitude){
  // NOAA-style solar-position approximation with apparent sunrise/sunset altitude.
  const rad=Math.PI/180, dayStart=Date.UTC(year,month-1,day), jd=2440587.5+dayStart/86400000;
  const calc=(hour)=>{
    const T=(jd+hour/24-2451545)/36525;
    const L0=((280.46646+T*(36000.76983+T*.0003032))%360+360)%360;
    const M=(357.52911+T*(35999.05029-.0001537*T))*rad;
    const e=.016708634-T*(.000042037+.0000001267*T);
    const C=Math.sin(M)*(1.914602-T*(.004817+.000014*T))+Math.sin(2*M)*(.019993-.000101*T)+Math.sin(3*M)*.000289;
    const omega=125.04-1934.136*T, lambda=(L0+C-.00569-.00478*Math.sin(omega*rad))*rad;
    const eps0=23+(26+((21.448-T*(46.815+T*(.00059-T*.001813)))/60))/60;
    const eps=(eps0+.00256*Math.cos(omega*rad))*rad;
    const decl=Math.asin(Math.sin(eps)*Math.sin(lambda));
    const y=Math.tan(eps/2)**2, L=L0*rad;
    const eq=4/rad*(y*Math.sin(2*L)-2*e*Math.sin(M)+4*e*y*Math.sin(M)*Math.cos(2*L)-.5*y*y*Math.sin(4*L)-1.25*e*e*Math.sin(2*M));
    return {decl,eq};
  };
  const lat=latitude*rad;
  const hourAngleFor=decl=>{
    const v=(Math.cos(90.833*rad)-Math.sin(lat)*Math.sin(decl))/(Math.cos(lat)*Math.cos(decl));
    return v < -1 || v > 1 ? null : Math.acos(v)/rad;
  };
  let noon=720-4*longitude, decl=calc(12).decl, ha=hourAngleFor(decl);
  for(let i=0;i<3&&ha!==null;i++){const q=calc(noon/60);decl=q.decl;ha=hourAngleFor(decl);if(ha!==null)noon=720-4*longitude-q.eq;}
  if(ha===null)return null;
  const make=minutes=>new Date(dayStart+minutes*60000);
  return {sunrise:make(noon-4*ha),sunset:make(noon+4*ha)};
}
function solarClock(date,timeZone){
  return new Intl.DateTimeFormat("en-IN",{timeZone,hour:"2-digit",minute:"2-digit",hour12:true}).format(date);
}
function solarDateParts(date,timeZone){
  const parts=new Intl.DateTimeFormat("en-CA",{timeZone,year:"numeric",month:"2-digit",day:"2-digit"}).formatToParts(date);
  const get=type=>Number(parts.find(part=>part.type===type).value);
  return {year:get("year"),month:get("month"),day:get("day")};
}

function limbLabel(limb) {
  return limb ? [limb.paksha, limb.name].filter(Boolean).join(" ") : "Pending validation";
}

function TodayScreen({ location, panchang, retry, openLocation }) {
  const ready = panchang.status === "success";
  const payload = ready ? mapPanchangResponse(panchang.data) : null;
  const timezone = location?.timezone || "Asia/Kolkata";
  const date = payload?.date ? localDateLabel(payload.date) : "Panchang date unavailable";
  const facts = [["Nakshatra", payload?.current?.nakshatra], ["Yoga", payload?.current?.yoga], ["Karana", payload?.current?.karana], ["Vara", payload?.current?.vara]];
  const solarTimezone = location?.timezone || Intl.DateTimeFormat().resolvedOptions().timeZone || "UTC";
  const solarParts = location && Number.isFinite(Number(location.lat)) && Number.isFinite(Number(location.lon)) ? solarDateParts(new Date(),solarTimezone) : null;
  const solar = solarParts ? solarTimesUtc(solarParts.year,solarParts.month,solarParts.day,Number(location.lat),Number(location.lon)) : null;
  return <section className="react-today">
    <header className="today-header"><div><div className="today-brand">कालदृष्टि</div><div className="today-date">{date}</div><div className="regional-date-block"><span className="regional-date-label">INDIAN NATIONAL CALENDAR · SHAKA</span><div className="regional-date">Shaka date unavailable</div><span className="demo-data-badge">Reference validation pending</span></div></div><button className="location-button" onClick={openLocation}>{location?.label || "Set location"} <span aria-hidden="true">▾</span></button></header>
    <section className="today-hero" aria-label="Current and Udaya Tithi"><div className="moon-orbit" aria-hidden="true"><span className="orbit orbit-one"/><span className="orbit orbit-two"/><span className="moon-placeholder"/></div><div className="tithi-info"><span className="today-kicker">CURRENT TITHI</span><strong className="current-tithi">{payload ? limbLabel(payload.current?.tithi) : "Unavailable"}</strong><span className="today-kicker udaya-kicker">UDAYA TITHI · SUNRISE</span><strong className="udaya-label">{payload ? limbLabel(payload.udaya?.tithi) : "Unavailable"}</strong></div></section>
    <section className="today-solar-preview" aria-label="Local sunrise and sunset"><div><span className="today-kicker">SUNRISE</span><strong>{solar ? solarClock(solar.sunrise,solarTimezone) : "Unavailable"}</strong></div><div><span className="today-kicker">SUNSET</span><strong>{solar ? solarClock(solar.sunset,solarTimezone) : "Unavailable"}</strong></div></section>
    <section className="today-facts" aria-label="Panchang details">{facts.map(([label, limb])=><article className="today-fact" key={label}><span>Current {label}</span><strong>{label==="Vara" ? limb?.name || "Unavailable" : limbLabel(limb)}</strong></article>)}</section>
    {payload?.warnings?.length > 0 && <section className="panchang-warnings" aria-label="Panchang calculation limitations"><strong>Calculation notes</strong><ul>{payload.warnings.map((warning,index)=><li key={warning.code || index}>{warning.message || warning.code}</li>)}</ul></section>}
    <section className="today-hora-preview"><div><span className="today-kicker">HORA</span><strong>Not available</strong></div><span className="demo-data-badge">Not yet integrated · no estimated values</span></section>
    <section className={`panchang-status panchang-status-${panchang.status}`} aria-live="polite"><p>{panchang.message}</p>{panchang.error && <p className="panchang-error-code">{panchang.error.code}{panchang.error.status ? ` · HTTP ${panchang.error.status}` : ""}</p>}{panchang.status !== "loading" && <button type="button" onClick={retry}>Retry Panchang</button>}</section>
  </section>;
}

function SkyScreen() {
  const [selected,setSelected] = useState(0);
  const item = nakshatras[selected];
  const point = (index) => { const a=(index/27)*Math.PI*2-Math.PI/2; return [Math.cos(a)*112,Math.sin(a)*112]; };
  return <section className="react-sky"><p className="sky-kicker">THE LUNAR MANSION</p><h1>Nakshatra wheel</h1><p className="sky-intro">Explore the traditional sequence of 27 Nakshatras. This is a reference explorer, not a live Moon-position calculation.</p><div className="sky-layout"><div className="wheel-panel"><svg className="react-nakshatra-wheel" viewBox="-150 -150 300 300" role="img" aria-label="Interactive diagram of 27 Nakshatras"><circle r="119" fill="none" stroke="rgba(226,190,117,.35)" strokeWidth="1"/><circle r="82" fill="rgba(255,255,255,.025)" stroke="rgba(255,255,255,.2)"/>{nakshatras.map((n,i)=>{const [x,y]=point(i);return <g key={n[0]} onClick={()=>setSelected(i)} role="button" tabIndex="0" aria-label={n[0]} onKeyDown={e=>{if(e.key==="Enter"||e.key===" "){e.preventDefault();setSelected(i);}}}><line x1="0" y1="0" x2={x} y2={y} stroke={i===selected?"#E8B75E":"rgba(255,255,255,.13)"} strokeWidth={i===selected?2:1}/><circle cx={x} cy={y} r={i===selected?7:4} fill={i===selected?"#E8B75E":"#A99BCB"}/></g>;})}<circle r="5" fill="#F4E3B0"/></svg><p className="wheel-hint">Select a point or a name to explore</p></div><div className="sky-details"><article className="sky-card current-star"><span className="sky-label">SELECTED NAKSHATRA · {selected+1}/27</span><h2>{item[0]}</h2><p>{item[4]}</p></article><article className="sky-card nakshatra-explorer"><span className="sky-label">TRADITIONAL ATTRIBUTES</span><h2>{item[0]}</h2><p>Deity: {item[1]}</p><p>Graha lord: {item[2]}</p><p>Symbol: {item[3]}</p></article></div></div><div className="nakshatra-list"><h2>Explore all 27</h2><div>{nakshatras.map((n,i)=><button key={n[0]} type="button" aria-pressed={selected===i} onClick={()=>setSelected(i)}>{i+1}. {n[0]}</button>)}</div></div><p className="learn-note">Traditional attributes can vary by textual lineage and regional practice.</p></section>;
}

function CalendarScreen() {
  const [month,setMonth] = useState(()=>new Date(new Date().getFullYear(),new Date().getMonth(),1));
  const days = useMemo(()=>{const offset=new Date(month.getFullYear(),month.getMonth(),1).getDay();const count=new Date(month.getFullYear(),month.getMonth()+1,0).getDate();return [...Array(offset).fill(null),...Array.from({length:count},(_,i)=>i+1)];},[month]);
  const label = new Intl.DateTimeFormat("en",{month:"long",year:"numeric"}).format(month);
  return <section className="react-calendar"><div className="calendar-month"><button type="button" aria-label="Previous month" onClick={()=>setMonth(new Date(month.getFullYear(),month.getMonth()-1,1))}>‹</button><h1>{label}</h1><button type="button" aria-label="Next month" onClick={()=>setMonth(new Date(month.getFullYear(),month.getMonth()+1,1))}>›</button></div><div className="calendar-weekdays">{["Sun","Mon","Tue","Wed","Thu","Fri","Sat"].map(d=><span key={d}>{d}</span>)}</div><div className="calendar-days">{days.map((d,i)=>d===null?<span className="calendar-blank" key={`blank-${i}`}/>:<article className="calendar-day" key={d}><strong>{d}</strong></article>)}</div><div className="calendar-note"><strong>Calendar data pending integration.</strong> No Tithi highlights or festival dates are invented. Gregorian month navigation is available as a calendar shell.</div></section>;
}

function GrahasScreen() {
  return <section className="react-grahas"><h1>Seven day-lords</h1><div className="graha-day-grid">{weekdayLords.map(([name,planet],i)=><article key={name} className="graha-day-card" style={{"--graha-color":["#E7B85F","#D9E6F2","#D77B5F","#77C7B4","#D9B66D","#C68ACB","#8792B5"][i]}}><i aria-hidden="true"/><div><strong lang="sa">{name}</strong><span>{weekdays[i]} · {planet}</span></div></article>)}</div><h2>Planetary Hora timetable <span className="prototype-badge">Pending integration</span></h2><p className="graha-note">The Hora duration and calculation convention have not been approved. Timings are intentionally not displayed.</p><div className="graha-summary-grid"><article className="graha-summary-card"><small>Current Hora</small><strong>Unavailable</strong><span>Awaiting approved calculation rules</span></article><article className="graha-summary-card"><small>Solar boundaries</small><strong>Unavailable</strong><span>Awaiting approved sunrise provider</span></article></div><p className="graha-note">Weekday associations are presented as traditional reference information, not live astronomical results.</p></section>;
}

function ErasScreen() {
  const eras=[["Kali Yuga","Traditional epoch: 3102 BCE"],["Vikrama Samvat","Traditional epoch: 57 BCE"],["Shaka Samvat","Traditional epoch: 78 CE"],["Kollam Era","Traditional epoch: 825 CE"]];
  return <section className="react-eras"><h1>Wheel of time</h1><article className="era-new-years"><small>Regional new-year traditions</small><div>{["Gudi Padwa · Maharashtra","Ugadi · Deccan","Vishu · Kerala","Puthandu · Tamil Nadu","Baisakhi · Punjab","Bohag Bihu · Assam"].map(x=><span key={x}>{x}</span>)}</div></article><div className="era-year-grid">{eras.map(([name,year])=><article className="era-year-card" key={name}><small>{name}</small><strong>{year}</strong></article>)}</div><p className="era-note">Epoch descriptions are simplified historical references. Calendar-year conversion and regional observance rules are not calculated here.</p></section>;
}

function LearnScreen() {
  const [angle,setAngle]=useState(60);
  const names=["Pratipada","Dwitiya","Tritiya","Chaturthi","Panchami","Shashthi","Saptami","Ashtami","Navami","Dashami","Ekadashi","Dwadashi","Trayodashi","Chaturdashi","Purnima"];
  const index=Math.floor(angle/12);
  const tithi=index===29?"Amavasya":names[index%15];
  const paksha=index<15?"Shukla":"Krishna";
  return <section className="react-learn"><h1>Tithi Lab</h1><div className="tithi-lab"><p>A Tithi is defined by each 12° of angular separation between the Sun and Moon. Move the Moon to explore the 30-part cycle.</p><svg className="tithi-model" viewBox="-70 -70 140 140" role="img" aria-label={`Illustrative angular separation: ${angle} degrees`}><circle r="50" fill="none" stroke="rgba(255,255,255,.18)" strokeDasharray="2 4"/><circle cy="-50" r="9" fill="#B388FF"/><line x1="0" y1="0" x2="0" y2="-50" stroke="#E8B75E" transform={`rotate(${angle})`}/><circle cy="-50" r="6" fill="#F4E3B0" transform={`rotate(${angle})`}/><circle r="5" fill="#3DF5A0"/></svg><label className="tithi-slider-label" htmlFor="tithi-angle">Illustrative Sun–Moon angle</label><input id="tithi-angle" type="range" min="0" max="359" value={angle} onChange={e=>setAngle(Number(e.target.value))}/><div className="tithi-output" aria-live="polite">{angle}° → {paksha} {tithi}</div></div><p className="learn-note">Educational model only. This slider does not calculate the live Moon position or today's Tithi.</p><h2>Masters of the sky</h2><details><summary>Aryabhata (born 476 CE)</summary><p>His Aryabhatiya presents mathematical methods for astronomy, including explanations of eclipses and Earth's rotation.</p></details><details><summary>Varahamihira (6th century CE)</summary><p>The Pancha-Siddhantika discusses five astronomical traditions and preserves important historical material.</p></details><details><summary>Bhaskaracharya (12th century CE)</summary><p>The Siddhanta Shiromani includes substantial work on planetary mathematics, timekeeping and eclipses.</p></details></section>;
}

function LocationDialog({ value, onClose, onSave, onLocate }) {
  const [label,setLabel]=useState(value?.label||"Pune");
  const [lat,setLat]=useState(value?.lat??"18.5204");
  const [lon,setLon]=useState(value?.lon??"73.8567");
  const [timezone,setTimezone]=useState(value?.timezone||"Asia/Kolkata");
  const [error,setError]=useState("");
  function submit(event){event.preventDefault();const latitude=Number(lat),longitude=Number(lon);if(!Number.isFinite(latitude)||latitude < -90||latitude>90||!Number.isFinite(longitude)||longitude < -180||longitude>180){setError("Enter valid latitude and longitude.");return;}try{new Intl.DateTimeFormat("en",{timeZone:timezone});}catch{setError("Enter a valid IANA timezone, such as Asia/Kolkata.");return;}onSave({label:label.trim()||"Selected location",lat:latitude,lon:longitude,timezone});}
  return <div className="location-dialog-backdrop" role="presentation" onMouseDown={e=>{if(e.target===e.currentTarget)onClose();}}><form className="location-dialog" onSubmit={submit} aria-labelledby="location-title"><button type="button" className="dialog-close" onClick={onClose} aria-label="Close location settings">×</button><h2 id="location-title">Your location</h2><p>Allow location access to calculate your local Panchang. Your coordinates are used to request sunrise and current sky calculations.</p><button type="button" className="use-current-location" onClick={onLocate}>◎ Use my current location</button><label>Location name<input value={label} onChange={e=>setLabel(e.target.value)} /></label><div className="location-coordinate-grid"><label>Latitude<input type="number" step="any" value={lat} onChange={e=>setLat(e.target.value)} required/></label><label>Longitude<input type="number" step="any" value={lon} onChange={e=>setLon(e.target.value)} required/></label></div><label>IANA timezone<input value={timezone} onChange={e=>setTimezone(e.target.value)} placeholder="Asia/Kolkata" required/></label>{error&&<p role="alert" className="panchang-error-code">{error}</p>}<div className="location-dialog-actions"><button type="button" onClick={onClose}>Cancel</button><button type="submit">Save location</button></div></form></div>;
}

export default function App() {
  const [active,setActive]=useState("today");
  const [location,setLocation]=useState(readSavedLocation);
  const [showLocation,setShowLocation]=useState(false);
  const [locationMessage,setLocationMessage]=useState("");
  const [panchang,setPanchang]=useState(initialPanchang);
  const [refresh,setRefresh]=useState(0);
  useEffect(()=>{
    const splash=document.getElementById("kd-boot-welcome");
    const dismiss=()=>{ if(splash){ splash.style.opacity="0"; splash.style.transition="opacity 180ms ease"; window.setTimeout(()=>splash.remove(),190); } };
    const timer=window.setTimeout(dismiss,2400);
    splash?.addEventListener("click",dismiss,{once:true});
    return ()=>{ window.clearTimeout(timer); splash?.removeEventListener("click",dismiss); };
  },[]);
  useEffect(()=>{const controller=new AbortController();setPanchang({status:"loading",data:null,error:null,message:"Checking Panchang availability…"});getPanchangForNow({location,timezone:location?.timezone,signal:controller.signal}).then(data=>setPanchang({status:"success",data,error:null,message:data.warnings?.length ? "Panchang loaded with calculation limitations noted below." : "Panchang loaded."})).catch(error=>{if(error.name==="AbortError")return;const detail=error instanceof PanchangApiError?{code:error.code,status:error.status,details:error.details}:{code:"API_ERROR",status:null};setPanchang({status:detail.code==="PANCHANG_DATE_UNAVAILABLE"||detail.code==="CONVENTION_NOT_APPROVED"?"unavailable":"configuration",data:null,error:detail,message:error.message});});return()=>controller.abort();},[location,refresh]);
  async function requestDeviceLocation(){
    setLocationMessage("Waiting for Android location permission…");
    try {
      const permission = await Geolocation.requestPermissions();
      if (permission.location !== "granted" && permission.coarseLocation !== "granted") {
        setLocationMessage("Location access was not granted. You can enter your location manually below or enable it in Android Settings.");
        return;
      }
      const position = await Geolocation.getCurrentPosition({ enableHighAccuracy:false, timeout:15000, maximumAge:300000 });
      const timezone = Intl.DateTimeFormat().resolvedOptions().timeZone || "Asia/Kolkata";
      saveLocation({ label:"Current location", lat:position.coords.latitude, lon:position.coords.longitude, timezone });
    } catch (error) {
      setLocationMessage(error?.message || "Could not get your location. Please enter it manually.");
    }
  }
  function saveLocation(next){localStorage.setItem("kd-loc",JSON.stringify(next));setLocation(next);setShowLocation(false);setLocationMessage("");}
  return <main className="app-preview"><div className="app-screen" key={active}>{active==="today"&&<TodayScreen location={location} panchang={panchang} retry={()=>setRefresh(x=>x+1)} openLocation={()=>setShowLocation(true)} />}{active==="sky"&&<SkyScreen/>}{active==="cal"&&<CalendarScreen/>}{active==="grahas"&&<GrahasScreen/>}{active==="eras"&&<ErasScreen/>}{active==="learn"&&<LearnScreen/>}</div><nav className="react-navigation" aria-label="Main navigation">{sections.map(([id,icon,label])=><button key={id} type="button" className={active===id?"active":""} aria-current={active===id?"page":undefined} onClick={()=>setActive(id)}><span aria-hidden="true">{icon}</span>{label}</button>)}</nav>{showLocation&&<><LocationDialog value={location} onClose={()=>setShowLocation(false)} onSave={saveLocation} onLocate={requestDeviceLocation}/>{locationMessage&&<div className="location-permission-message" role="status">{locationMessage}</div>}</>}</main>;
}
