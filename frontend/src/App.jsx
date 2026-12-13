function App() {
  return (
    <main className="page">
      <section className="welcome" aria-labelledby="page-title">
        <p className="eyebrow">IKS App · Frontend foundation</p>
        <h1 id="page-title">The React workspace is ready to grow.</h1>
        <p className="intro">
          This starter confirms the browser app can be built with React. The
          project screens will be added after the UI/UX handoff is approved.
        </p>
        <div className="notice" role="note">
          <strong>Foundation only</strong>
          <p>
            No Panchang values, location behavior, or backend connection are
            included here. The HTML prototype remains a visual reference, and
            the location API document is still a draft.
          </p>
        </div>
      </section>
      <footer className="footer">
        IKS App · React web starter
      </footer>
    </main>
  );
}

export default App;
