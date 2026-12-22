import { useEffect, useRef, useState } from "react";
import { getPanchangForNow, mapPanchangResponse, PanchangApiError } from "./api/panchang.js";

const sections = [
  ["today", "◐", "Today"],
  ["sky", "✦", "Sky"],
  ["cal", "▦", "Calendar"],
  ["grahas", "☉", "Grahas"],
  ["eras", "◷", "Eras"],
  ["learn", "❂", "Learn"],
];

const emptyToday = {
  date: "Loading date…",
  regionalDate: "",
  regionalNote: "",
  location: "Set location",
  moon: "",
  tithi: "—",
  tithiStatus: "Prototype estimate",
  tithiProgress: "0%",
  udaya: "",
  nakshatra: "—",
  yoga: "—",
  karana: "—",
  vara: "—",
  illumination: "—",
  pada: "—",
  lord: "—",
  subLord: "—",
  hora: "Set location",
};

const emptySky = {
  wheel: "",
  current: "—",
  description: "",
  explorerName: "—",
  deity: "",
  lord: "",
  symbol: "",
  pada: "",
  meaning: "",
  choices: [],
  stars: "",
};

const emptyCalendar = { month: "", days: [], details: "" };
const emptyGrahas = { orbit: "", days: [], current: "", currentTime: "", solarTimes: "", location: "", periods: [] };
const emptyEras = { wheel: "", years: [] };
const initialPanchangState = { status: "loading", data: null, error: null, message: "Requesting Panchang…" };

function readToday(document) {
  const text = (id) => document.getElementById(id)?.textContent?.trim() || "—";
  const moon = document.getElementById("moon");
  const progress = document.querySelector("#tp");
  return {
    date: text("dt"),
    regionalDate: text("regional-date") === "—" ? "" : text("regional-date"),
    regionalNote: text("regional-date-note") === "—" ? "" : text("regional-date-note"),
    location: text("loct"),
    moon: moon?.innerHTML || "",
    tithi: text("tn"),
    tithiStatus: text("ts"),
    tithiProgress: progress?.style.width || "0%",
    udaya: text("te"),
    nakshatra: text("nk"),
    yoga: text("yg"),
    karana: text("kr"),
    vara: text("vr"),
    illumination: text("il"),
    pada: text("pd"),
    lord: text("nl"),
    subLord: text("sb"),
    hora: text("hr"),
  };
}

function readSky(document) {
  const text = (id) => document.getElementById(id)?.textContent?.trim() || "—";
  const wheel = document.getElementById("wh");
  const choices = [...(document.querySelectorAll("#nks button") || [])].map((button) => ({
    label: button.textContent.trim(),
    index: button.dataset.nakSelect,
    selected: button.getAttribute("aria-pressed") === "true",
  }));
  const stars = document.querySelector("#s-sky .art");
  return {
    wheel: wheel?.innerHTML || "",
    current: text("wn"),
    description: text("wd"),
    explorerName: text("nkd-name"),
    deity: text("nkd-deity"),
    lord: text("nkd-lord"),
    symbol: text("nkd-symbol"),
    pada: text("nkd-pada"),
    meaning: text("nkd-meaning"),
    choices,
    stars: stars?.innerHTML || "",
  };
}

function readCalendar(document) {
  return {
    month: document.getElementById("mt")?.textContent?.trim() || "",
    days: [...(document.getElementById("cal")?.children || [])].map((cell, index) => cell.matches(".cell") ? ({
      day: cell.dataset.d,
      label: cell.querySelector("span")?.textContent?.trim() || "",
      festival: cell.querySelector(".festival-name")?.textContent?.trim() || "",
      className: cell.className,
    }) : ({ blank: true, day: `blank-${index}` })),
    details: document.getElementById("cd")?.innerHTML || "",
  };
}

function readGrahas(document) {
  const text = (id) => document.getElementById(id)?.textContent?.trim() || "";
  return {
    orbit: document.getElementById("orb")?.innerHTML || "",
    days: [...(document.querySelectorAll("#gl .card") || [])].map((card) => ({
      name: card.querySelector(".dv")?.textContent?.trim() || "",
      label: card.querySelector("small")?.textContent?.trim() || "",
      color: card.style.color,
      current: card.classList.contains("td"),
    })),
    current: text("hora-current"),
    currentTime: text("hora-current-time"),
    solarTimes: text("hora-solar-times"),
    location: text("hora-location"),
    periods: [...(document.querySelectorAll("#hora > div") || [])].map((period) => ({
      planet: period.querySelector("b")?.textContent?.trim() || "",
      kind: period.childNodes[1]?.textContent?.trim() || "",
      time: period.querySelector("small")?.textContent?.trim() || "",
      color: period.querySelector("i")?.style.background || "#b388ff",
      current: period.classList.contains("now"),
    })),
    noLocationMessage: document.querySelector("#hora .note")?.textContent?.trim() || "",
  };
}

function readEras(document) {
  return {
    wheel: document.getElementById("mnd")?.innerHTML || "",
    years: [...(document.querySelectorAll("#era .card") || [])].map((card) => ({
      name: card.querySelector("small")?.textContent?.trim() || "",
      year: card.querySelector("b")?.textContent?.trim() || "",
    })),
  };
}

function limbLabel(limb) {
  return limb ? [limb.paksha, limb.name].filter(Boolean).join(" ") : "Unavailable";
}

function TodayScreen({ data, panchang, refreshPanchang, openLegacyControl, timezone }) {
  const ready = panchang.status === "success";
  const payload = ready ? mapPanchangResponse(panchang.data) : null;
  const facts = [
    ["Nakshatra", payload?.current?.nakshatra],
    ["Yoga", payload?.current?.yoga],
    ["Karana", payload?.current?.karana],
    ["Vara", payload?.current?.vara],
  ];
  const unavailableText = panchang.status === "loading" ? "Loading Panchang…" : "Unavailable";

  return (
    <div className="react-today">
      <header className="today-header">
      <div>
          <div className="today-brand">कालदृष्टि</div>
          <div className="today-date">{data.date}</div>
          <div className="regional-date-block">
            <span className="regional-date-label">INDIAN NATIONAL CALENDAR · SHAKA</span>
            <div className="regional-date">{data.regionalDate || "Shaka date unavailable"}</div>
            {data.regionalNote && <div className="regional-date-note">{data.regionalNote}</div>}
            <span className="demo-data-badge">Prototype date · reference validation pending</span>
          </div>
        </div>
        <button className="location-button" onClick={() => openLegacyControl("locb")}>
          {data.location} <span aria-hidden="true">▾</span>
        </button>
      </header>

      <section className="today-hero" aria-label="Current and Udaya Tithi">
        <div className="moon-orbit" aria-hidden="true"><span className="orbit orbit-one" /><span className="orbit orbit-two" /><span className="moon-placeholder" /></div>
        <div className="tithi-info">
          <span className="today-kicker">CURRENT TITHI</span>
          <strong className="current-tithi">{payload ? limbLabel(payload.current?.tithi) : unavailableText}</strong>
          {payload?.current?.as_of && timezone && <p>As of {new Intl.DateTimeFormat(undefined, { dateStyle: "medium", timeStyle: "short", timeZone: timezone }).format(new Date(payload.current.as_of))} ({timezone})</p>}
          <span className="today-kicker udaya-kicker">UDAYA TITHI · SUNRISE</span>
          <strong className="udaya-label">{payload ? limbLabel(payload.udaya?.tithi) : unavailableText}</strong>
        </div>
      </section>

      <section className="today-facts" aria-label="Panchang details">
        {facts.map(([label, limb]) => (
          <article className="today-fact" key={label}>
            <span>Current {label}</span><strong>{label === "Vara" ? (limb?.name || (ready ? "Unavailable" : unavailableText)) : limbLabel(limb)}</strong>
          </article>
        ))}
      </section>

      <section className="today-hora-preview" aria-label="Current Hora preview">
        <div>
          <span className="today-kicker">CURRENT HORA</span>
          <strong>{data.hora || "Unavailable"}</strong>
        </div>
        <div className="today-hora-meta">
          <span className="demo-data-badge">Illustrative preview · not authoritative</span>
          <a href="#grahas" onClick={(event) => { event.preventDefault(); document.querySelector('.react-navigation button:nth-child(4)')?.click(); }}>View 24-period timetable <span aria-hidden="true">→</span></a>
        </div>
      </section>

      <section className={`panchang-status panchang-status-${panchang.status}`} aria-live="polite">
        <p>{panchang.message}</p>
        {panchang.error && <p className="panchang-error-code">{panchang.error.code}{panchang.error.status ? ` · HTTP ${panchang.error.status}` : ""}</p>}
        {payload?.warnings?.map((warning, index) => <p key={`${warning.code}-${index}`}>{warning.message}</p>)}
        {panchang.status !== "loading" && <button type="button" onClick={refreshPanchang}>Retry Panchang</button>}
      </section>
    </div>
  );
}

function SkyScreen({ data, chooseNakshatra }) {
  const wheelRef = useRef(null);

  useEffect(() => {
    const wheel = wheelRef.current;
    if (!wheel) return undefined;

    const selectSegment = (event) => {
      const segment = event.target.closest?.("[data-nak]");
      if (segment) chooseNakshatra(segment.dataset.nak, "wheel");
    };
    const selectSegmentByKey = (event) => {
      if (event.key !== "Enter" && event.key !== " ") return;
      const segment = event.target.closest?.("[data-nak]");
      if (!segment) return;
      event.preventDefault();
      chooseNakshatra(segment.dataset.nak, "wheel");
    };

    wheel.addEventListener("click", selectSegment);
    wheel.addEventListener("keydown", selectSegmentByKey);
    return () => {
      wheel.removeEventListener("click", selectSegment);
      wheel.removeEventListener("keydown", selectSegmentByKey);
    };
  }, [chooseNakshatra, data.wheel]);

  return (
    <section className="react-sky">
      <p className="sky-kicker">THE LUNAR MANSION</p>
      <h1>Nakshatra wheel</h1>
      <p className="sky-intro">The Moon is in <strong>{data.current}</strong>. Each Nakshatra is a 13°20′ segment of the ecliptic, divided into four padas.</p>
      <div className="sky-layout">
        <div className="wheel-panel">
          <svg
            className="react-nakshatra-wheel"
            ref={wheelRef}
            viewBox="-160 -160 320 320"
            aria-label="27 Nakshatras with the Moon’s position. Select a segment for details."
            dangerouslySetInnerHTML={{ __html: data.wheel }}
          />
          <p className="wheel-hint">Select a segment to explore a Nakshatra</p>
        </div>
        <div className="sky-details">
          <article className="sky-card current-star">
            <span className="sky-label">MOON’S POSITION</span>
            <h2>{data.current}</h2>
            <p>{data.description}</p>
          </article>
          <article className="sky-card nakshatra-explorer">
            <span className="sky-label">EXPLORE NAKSHATRA</span>
            <h2>{data.explorerName}</h2>
            <p>{data.deity}</p><p>{data.lord}</p><p>{data.symbol}</p><p>{data.pada}</p>
            <p className="nakshatra-meaning">{data.meaning}</p>
          </article>
        </div>
      </div>
      <div className="nakshatra-list" aria-label="Choose a Nakshatra">
        <h2>Explore all 27</h2>
        <div>{data.choices.map((choice) => (
          <button key={choice.index} type="button" aria-pressed={choice.selected} onClick={() => chooseNakshatra(choice.index, "list")}>
            {choice.label}
          </button>
        ))}</div>
      </div>
      <article className="sky-card saptarishi-card">
        <span className="sky-label">THE SEVEN SAGES</span>
        <h2>Saptarishi</h2>
        <svg className="saptarishi-art" viewBox="0 0 250 120" role="img" aria-label="Saptarishi constellation, the Big Dipper" dangerouslySetInnerHTML={{ __html: data.stars }} />
      </article>
    </section>
  );
}

function CalendarScreen({ data, updateMonth, selectDay }) {
  const weekdays = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];

  return (
    <section className="react-calendar">
      <div className="calendar-month">
        <button type="button" aria-label="Previous month" onClick={() => updateMonth("pv")}>‹</button>
        <h1>{data.month}</h1>
        <button type="button" aria-label="Next month" onClick={() => updateMonth("nx")}>›</button>
      </div>
      <div className="calendar-weekdays">{weekdays.map((day) => <span key={day}>{day}</span>)}</div>
      <div className="calendar-days" aria-label={data.month}>
        {data.days.map((day) => (
          day.blank ? <span className="calendar-blank" key={day.day} /> : (
            <button key={day.day} type="button" className={day.className} onClick={() => selectDay(day.day)} aria-label={`${day.day} ${data.month}${day.festival ? `, ${day.festival}` : ""}`}>
              {day.day}<span>{day.label}</span>{day.festival && <span className="festival-name">{day.festival}</span>}
            </button>
          )
        ))}
      </div>
      <div className="calendar-legend"><span><i className="ekadashi" />Ekadashi</span><span><i className="purnima" />Purnima</span><span><i className="amavasya" />Amavasya</span><span><i className="festival" />Festival</span></div>
      <article className="calendar-details" dangerouslySetInnerHTML={{ __html: data.details }} />
      <div className="calendar-note"><strong>Prototype · not connected to the Panchang API.</strong> Tithi highlights and festival dates are illustrative and are not authoritative observance dates.</div>
    </section>
  );
}

function GrahasScreen({ data }) {
  const currentHoraRef = useRef(null);
  useEffect(() => {
    const currentPeriod = currentHoraRef.current;
    const strip = currentPeriod?.parentElement;
    if (currentPeriod && strip) {
      strip.scrollTo({ left: currentPeriod.offsetLeft - strip.offsetLeft - 100, behavior: "smooth" });
    }
  }, [data.periods]);

  return (
    <section className="react-grahas">
      <h1>Seven day-lords</h1>
      <svg className="graha-orbit" viewBox="-150 -150 300 300" role="img" aria-label="Planets orbiting the Sun" dangerouslySetInnerHTML={{ __html: data.orbit }} />
      <div className="graha-day-grid">
        {data.days.map((day) => (
          <article key={day.label} className={`graha-day-card${day.current ? " current" : ""}`} style={{ "--graha-color": day.color }}>
            <i aria-hidden="true" />
            <div><strong lang="sa">{day.name}</strong><span>{day.label}</span></div>
          </article>
        ))}
      </div>
      <h2>Planetary Hora timetable <span className="prototype-badge">Prototype · not integrated</span></h2>
      <p className="graha-note">Hora is not connected to the v1 API. Its calculated times are illustrative and are not authoritative.</p>
      <div className="graha-summary-grid">
        <article className="graha-summary-card"><small>Current Hora</small><strong>{data.current || "Calculating…"}</strong><span>{data.currentTime}</span></article>
        <article className="graha-summary-card"><small>Local solar boundaries</small><strong>{data.solarTimes || "—"}</strong><span>{data.location}</span></article>
      </div>
      {data.periods.length ? (
        <div className="hora-periods" aria-label="Twenty-four planetary Hora periods">
          {data.periods.map((period, index) => (
            <article key={`${period.kind}-${index}`} ref={period.current ? currentHoraRef : null} className={`hora-period${period.current ? " current" : ""}`} style={{ "--hora-color": period.color }}>
              <i aria-hidden="true" />{period.kind}<strong>{period.planet}</strong><span>{period.time}</span>
            </article>
          ))}
        </div>
      ) : <p className="graha-note">{data.noLocationMessage || "Select a city to view the 24 location-based Hora periods."}</p>}
      <p className="graha-note">12 equal daytime Horas run from local sunrise to sunset, followed by 12 equal nighttime Horas until the next sunrise. The planetary sequence continues across sunset and midnight.</p>
      <p className="graha-note">Solar boundaries use an approximate solar-position calculation. Times are estimates, not an official Panchang or observatory feed.</p>
      <p className="graha-note">Every weekday is named after a graha. The orbit drawing is not to scale.</p>
    </section>
  );
}

function ErasScreen({ data }) {
  const newYearNames = ["Gudi Padwa, Maharashtra", "Ugadi, Karnataka and Andhra", "Vishu, Kerala", "Puthandu, Tamil Nadu", "Baisakhi, Punjab", "Bohag Bihu, Assam"];
  return (
    <section className="react-eras">
      <h1>Wheel of time</h1>
      <svg className="eras-wheel" viewBox="-150 -150 300 300" role="img" aria-label="Twelve Hindu months and six seasons" dangerouslySetInnerHTML={{ __html: data.wheel }} />
      <div className="era-year-grid">
        {data.years.map((year) => <article className="era-year-card" key={year.name}><small>{year.name}</small><strong>{year.year}</strong></article>)}
      </div>
      <article className="era-new-years">
        <small>One year, many new years</small>
        <div>{newYearNames.map((name) => <span key={name}>{name}</span>)}</div>
      </article>
      <p className="era-note">Year numbers are approximate and change at the Hindu new year in spring.</p>
    </section>
  );
}

function LearnScreen() {
  const [angle, setAngle] = useState(60);
  const tithis = ["Pratipada", "Dwitiya", "Tritiya", "Chaturthi", "Panchami", "Shashthi", "Saptami", "Ashtami", "Navami", "Dashami", "Ekadashi", "Dwadashi", "Trayodashi", "Chaturdashi"];
  const tithiIndex = Math.floor(angle / 12);
  const tithiName = tithiIndex === 29 ? "Amavasya" : tithiIndex === 14 ? "Purnima" : tithis[tithiIndex % 15];
  const paksha = tithiIndex < 15 ? "Shukla" : "Krishna";

  return (
    <section className="react-learn">
      <h1>Tithi Lab</h1>
      <div className="tithi-lab">
        <p>A tithi is the time the Moon takes to gain 12° on the Sun. Drag the Moon around the Sun and watch the tithi change.</p>
        <svg className="tithi-model" viewBox="-70 -70 140 140" role="img" aria-label={`Moon and Sun angle: ${angle} degrees`}>
          <circle r="50" fill="none" stroke="rgba(255,255,255,.18)" strokeDasharray="2 4" />
          <circle cy="-50" r="9" fill="#B388FF" style={{ filter: "drop-shadow(0 0 8px #B388FF)" }} />
          <line x1="0" y1="0" x2="0" y2="-50" stroke="rgba(61,245,160,.5)" transform={`rotate(${angle})`} />
          <circle cy="-50" r="6" fill="#F4E3B0" transform={`rotate(${angle})`} />
          <circle r="5" fill="#3DF5A0" />
        </svg>
        <label className="tithi-slider-label" htmlFor="tithi-angle">Angle between Moon and Sun</label>
        <input id="tithi-angle" type="range" min="0" max="359" value={angle} onChange={(event) => setAngle(Number(event.target.value))} />
        <div className="tithi-output" aria-live="polite">{angle}° → {paksha} {tithiName}</div>
      </div>
      <p className="learn-note">Explore the 30 tithis in a lunar month. This is an educational angle model, not a live Panchang calculation.</p>
      <h2>Masters of the sky</h2>
      <details><summary>Aryabhata (born 476 CE)</summary><p>In the Aryabhatiya he explained day and night through the Earth turning on its axis, and gave a method to compute eclipses from geometry rather than myth.</p></details>
      <details><summary>Varahamihira (505–587 CE)</summary><p>He compiled five earlier astronomical schools in the Pancha-Siddhantika, preserving knowledge that would otherwise be lost.</p></details>
      <details><summary>Bhaskaracharya (1114–1185 CE)</summary><p>His Siddhanta Shiromani covers planetary motion, eclipses and early ideas close to calculus for instantaneous speed.</p></details>
      <details><summary>Why do festival dates move?</summary><p>The Hindu calendar follows the Moon for months and the Sun for years. About every three years an extra month is added so festivals stay in their season. That is why Diwali shifts on the Gregorian calendar.</p></details>
    </section>
  );
}

function App() {
  const appFrame = useRef(null);
  const [activeSection, setActiveSection] = useState("today");
  const [showLegacyOverlay, setShowLegacyOverlay] = useState(false);
  const [frameReady, setFrameReady] = useState(false);
  const [todayData, setTodayData] = useState(emptyToday);
  const [skyData, setSkyData] = useState(emptySky);
  const [calendarData, setCalendarData] = useState(emptyCalendar);
  const [grahasData, setGrahasData] = useState(emptyGrahas);
  const [erasData, setErasData] = useState(emptyEras);
  const [panchangState, setPanchangState] = useState(initialPanchangState);
  const [panchangRefresh, setPanchangRefresh] = useState(0);
  const [selectedTimezone, setSelectedTimezone] = useState(null);

  function prepareAppFrame() {
    const document = appFrame.current?.contentDocument;
    if (!document || document.getElementById("react-navigation-bridge")) return;

    const bridgeStyles = document.createElement("style");
    bridgeStyles.id = "react-navigation-bridge";
    bridgeStyles.textContent = ".nav{display:none!important}main{padding-bottom:84px!important}#s-today,#s-sky,#s-cal,#s-grahas,#s-eras,#s-learn{display:none!important}";
    document.head.append(bridgeStyles);
    setFrameReady(true);
  }

  useEffect(() => {
    if (!frameReady) return undefined;
    const document = appFrame.current?.contentDocument;
    if (!document?.body) return undefined;

    const update = () => {
      setTodayData(readToday(document));
      setSkyData(readSky(document));
      setCalendarData(readCalendar(document));
      setGrahasData(readGrahas(document));
      setErasData(readEras(document));
      const locationDialog = document.getElementById("sw");
      const infoDialog = document.getElementById("nk-modal");
      if (activeSection === "today") {
        setShowLegacyOverlay(Boolean(locationDialog && !locationDialog.hidden) || Boolean(infoDialog && !infoDialog.hidden));
      }
    };

    update();
    const observer = new MutationObserver(update);
    observer.observe(document.body, { subtree: true, childList: true, characterData: true, attributes: true });
    return () => observer.disconnect();
  }, [activeSection, frameReady]);

  useEffect(() => {
    if (!frameReady) return undefined;
    const document = appFrame.current?.contentDocument;
    const appWindow = document?.defaultView;
    if (!appWindow) return undefined;

    const controller = new AbortController();
    setPanchangState({ status: "loading", data: null, error: null, message: "Requesting Panchang…" });
    let location = null;
    try {
      location = JSON.parse(appWindow.localStorage.getItem("kd-loc") || "null");
    } catch {
      location = null;
    }
    const timezone = location?.timezone || null;
    setSelectedTimezone(timezone);

    // The API needs the sunrise-based Panchang date. Do not guess it from the
    // wall-clock date or the legacy prototype sunrise approximation.
    getPanchangForNow({ location, timezone, panchangDate: null, signal: controller.signal })
      .then((data) => setPanchangState({ status: "success", data, error: null, message: "Panchang loaded from the v1 API." }))
      .catch((error) => {
        if (error.name === "AbortError") return;
        const detail = error instanceof PanchangApiError
          ? { code: error.code, status: error.status, details: error.details }
          : { code: "API_ERROR", status: null, details: null };
        if (detail.code === "CONVENTION_NOT_APPROVED") {
          setPanchangState({ status: "unavailable", data: null, error: detail, message: "Panchang values are unavailable until the team approves a calculation convention." });
        } else if (["LOCATION_REQUIRED", "TIMEZONE_REQUIRED", "INVALID_TIMEZONE", "PANCHANG_DATE_UNAVAILABLE"].includes(detail.code)) {
          setPanchangState({ status: "configuration", data: null, error: detail, message: error.message });
        } else {
          setPanchangState({ status: "error", data: null, error: detail, message: error.message || "Panchang could not be loaded." });
        }
      });

    return () => controller.abort();
  }, [frameReady, panchangRefresh, todayData.location]);

  function openLegacyControl(id) {
    const target = appFrame.current?.contentDocument?.getElementById(id);
    if (!target) return;
    setShowLegacyOverlay(true);
    window.requestAnimationFrame(() => target.click());
  }

  function openSection(section) {
    const sectionButton = appFrame.current?.contentDocument?.querySelector(
      `.nav button[data-s="${section}"]`,
    );
    if (!sectionButton) return;
    sectionButton.click();
    setActiveSection(section);
    setShowLegacyOverlay(false);
  }

  return (
    <main className="app-preview">
      <iframe
        className={`deployed-app ${["today", "sky", "cal", "grahas", "eras", "learn"].includes(activeSection) && !showLegacyOverlay ? "today-reference-hidden" : ""}`}
        src="/deployed-app.html"
        title="KalaDrishti app preview"
        ref={appFrame}
        onLoad={prepareAppFrame}
      />
      {activeSection === "today" && !showLegacyOverlay && (
        <TodayScreen data={todayData} panchang={panchangState} refreshPanchang={() => setPanchangRefresh((value) => value + 1)} openLegacyControl={openLegacyControl} timezone={selectedTimezone} />
      )}
      {activeSection === "sky" && !showLegacyOverlay && (
        <SkyScreen
          data={skyData}
          chooseNakshatra={(index) => {
            // The hidden reference app's SVG paths do not reliably receive
            // programmatic clicks, so use its working selector to update details.
            const selector = `#nks [data-nak-select="${index}"]`;
            appFrame.current?.contentDocument?.querySelector(selector)?.click();
          }}
        />
      )}
      {activeSection === "cal" && !showLegacyOverlay && (
        <CalendarScreen
          data={calendarData}
          updateMonth={(id) => appFrame.current?.contentDocument?.getElementById(id)?.click()}
          selectDay={(day) => appFrame.current?.contentDocument?.querySelector(`#cal [data-d="${day}"]`)?.click()}
        />
      )}
      {activeSection === "grahas" && !showLegacyOverlay && <GrahasScreen data={grahasData} />}
      {activeSection === "eras" && !showLegacyOverlay && <ErasScreen data={erasData} />}
      {activeSection === "learn" && !showLegacyOverlay && <LearnScreen />}
      <nav className="react-navigation" aria-label="Main navigation">
        {sections.map(([id, icon, label]) => (
          <button
            key={id}
            type="button"
            className={activeSection === id ? "active" : ""}
            aria-current={activeSection === id ? "page" : undefined}
            onClick={() => openSection(id)}
          >
            <span aria-hidden="true">{icon}</span>
            {label}
          </button>
        ))}
      </nav>
    </main>
  );
}

export default App;
