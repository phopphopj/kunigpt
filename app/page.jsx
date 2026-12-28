"use client";
import { useState } from "react";
export default function Home() {
  const [draft, setDraft] = useState("");
  return <main className="shell">
    <header className="header">
      <div className="wordmark"><span className="mark" aria-hidden="true"><i/><i/><i/></span>kuni<span className="muted">gpt</span></div>
      <div className="status"><span className="dot"/> engine offline</div>
    </header>
    <section className="stage">
      <div className="hero">
        <div className="model"><span className="model-dot"/> kuzushi 1 <span className="preview">preview</span></div>
        <h1>what's on<br/> your mind?</h1>
        <p>your space for thinking, learning and creating.</p>
      </div>
      <div className="composer">
        <label className="sr-only" htmlFor="message">message</label>
        <textarea id="message" placeholder="ask anything" rows={3} maxLength={4000} value={draft} onChange={e=>setDraft(e.target.value)}/>
        <div className="composer-footer">
          <span>{draft.length}/4000</span>
          <button type="button" disabled title="AI engine not connected" aria-label="Send message">↑</button>
        </div>
      </div>
      <p className="notice">ai responses are unavailable until the engine is connected.</p>
    </section>
    <footer className="footer"><span>kunigpt</span><span>development preview</span></footer>
  </main>;
}