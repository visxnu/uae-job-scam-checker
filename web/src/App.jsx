import { useEffect, useRef, useState } from "react";
import { NORMAL, RISKY } from "./examples.js";
import { splitMessage } from "./marks.js";
import { GOVERNMENT, sourceLink } from "./sources.js";
import en from "./text/en.json";
import hi from "./text/hi.json";
import ml from "./text/ml.json";

const LANGUAGES = { en, hi, ml };

export default function App() {
  const [language, setLanguage] = useState("en");
  const [message, setMessage] = useState("");
  const [askGemini, setAskGemini] = useState(false);
  const [config, setConfig] = useState({ second_look: false, max_chars: 5000 });
  const [result, setResult] = useState(null);
  const [status, setStatus] = useState("idle"); // idle, checking, failed
  const resultHeading = useRef(null);
  const t = LANGUAGES[language];

  useEffect(() => {
    fetch("/api/config")
      .then((reply) => (reply.ok ? reply.json() : Promise.reject()))
      .then(setConfig)
      .catch(() => {}); // the defaults are enough to use the page
  }, []);

  useEffect(() => {
    document.documentElement.lang = language;
  }, [language]);

  useEffect(() => {
    if (result) resultHeading.current?.focus();
  }, [result]);

  async function check(event) {
    event.preventDefault();
    setStatus("checking");
    try {
      const reply = await fetch("/api/check", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message, second_look: askGemini }),
      });
      if (!reply.ok) throw new Error();
      setResult(await reply.json());
      setStatus("idle");
    } catch {
      setStatus("failed");
    }
  }

  return (
    <main>
      <header>
        <p className="name">{t.name}</p>
        <div className="languages" role="group" aria-label={t.language}>
          {Object.entries(LANGUAGES).map(([code, text]) => (
            <button key={code} type="button" lang={code} aria-pressed={code === language} onClick={() => setLanguage(code)}>
              {text.languageName}
            </button>
          ))}
        </div>
      </header>

      {result ? (
        <Result t={t} message={message} result={result} heading={resultHeading} onBack={() => setResult(null)} />
      ) : (
        <form onSubmit={check}>
          <h1>{t.title}</h1>
          <p className="intro">{t.intro}</p>
          <label htmlFor="message">{t.messageLabel}</label>
          <textarea
            id="message"
            rows={10}
            maxLength={config.max_chars}
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            aria-describedby="privacy"
          />
          <p id="privacy" className="small">{t.privacy}</p>
          {config.second_look && (
            <label className="choice">
              <input type="checkbox" checked={askGemini} onChange={(e) => setAskGemini(e.target.checked)} />
              <span>
                {t.askGemini}
                <span className="small">{t.askGeminiDetail}</span>
              </span>
            </label>
          )}
          <div className="actions">
            <button className="main" disabled={!message.trim() || status === "checking"}>
              {status === "checking" ? t.checking : t.check}
            </button>
            <button type="button" className="plain" onClick={() => setMessage(RISKY)}>{t.tryRisky}</button>
            <button type="button" className="plain" onClick={() => setMessage(NORMAL)}>{t.tryNormal}</button>
          </div>
          <p role="alert">{status === "failed" && t.failed}</p>
        </form>
      )}

      <footer className="small">{t.limits}</footer>
    </main>
  );
}

function Result({ t, message, result, heading, onBack }) {
  const verdict = result.signs.length === 0 && !result.readable ? "unreadable" : result.level;
  return (
    <div className="result">
      <section className="verdict">
        <h1 ref={heading} tabIndex={-1}>{t.verdict[verdict].title}</h1>
        <p className="intro">{t.verdict[verdict].text}</p>
        {!result.readable && verdict !== "unreadable" && <p>{t.partlyUnreadable}</p>}
        {result.second_look === "unavailable" && <p>{t.geminiUnavailable}</p>}
      </section>

      <section className="letter" aria-label={t.yourMessage}>
        <p dir="auto">
          {splitMessage(message, result.signs).map((part, i) =>
            part.numbers ? (
              <mark key={i} className={result.signs[part.numbers[0] - 1].level}>
                {part.text}
                {part.numbers.map((n) => (
                  <a key={n} className={result.signs[n - 1].level} href={`#sign-${n}`} aria-label={t.signs[result.signs[n - 1].id].title}>{n}</a>
                ))}
              </mark>
            ) : (
              part.text
            ),
          )}
        </p>
        <button type="button" className="plain" onClick={onBack}>{t.back}</button>
      </section>

      <div className="reasons">
        {result.signs.length > 0 && (
          <section>
            <h2>{t.reasonsTitle}</h2>
            <ol className="signs">
              {result.signs.map((sign, i) => (
                <li key={sign.id} id={`sign-${i + 1}`} className={sign.level}>
                  <h3>{t.signs[sign.id].title}</h3>
                  <p>{t.signs[sign.id].why}</p>
                  <p className="small">
                    {sign.found_by === "gemini" && `${t.foundByGemini} `}
                    {sourceLink(sign) ? (
                      <a href={sourceLink(sign)} target="_blank" rel="noreferrer">{t.source[sign.source]}</a>
                    ) : (
                      t.source.general
                    )}
                  </p>
                </li>
              ))}
            </ol>
          </section>
        )}
        <section>
          <h2>{t.nextTitle}</h2>
          <ul className="next">
            {t.next.map((step) => <li key={step}>{step}</li>)}
          </ul>
          <p className="small">
            <a href={GOVERNMENT} target="_blank" rel="noreferrer">{t.officialTips}</a>
          </p>
        </section>
      </div>
    </div>
  );
}
