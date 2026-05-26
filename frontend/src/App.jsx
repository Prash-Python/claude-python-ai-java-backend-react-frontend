import { useEffect, useRef, useState } from 'react';

const BACKEND_URL = import.meta.env.VITE_BACKEND_URL || 'http://localhost:8080';

function newSessionId() {
  return 'sess-' + Math.random().toString(36).slice(2, 10);
}

export default function App() {
  const [sessionId] = useState(newSessionId);
  const [messages, setMessages] = useState([
    {
      from: 'agent',
      text: "Hi! I'm your booking assistant. Tell me where you'd like to fly, when, and how many seats.",
    },
  ]);
  const [input, setInput] = useState('');
  const [slots, setSlots] = useState({});
  const [busy, setBusy] = useState(false);
  const endRef = useRef(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  async function send() {
    const text = input.trim();
    if (!text || busy) return;
    setInput('');
    setMessages((m) => [...m, { from: 'user', text }]);
    setBusy(true);
    try {
      const resp = await fetch(`${BACKEND_URL}/api/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ sessionId, message: text }),
      });
      const data = await resp.json();
      setMessages((m) => [...m, { from: 'agent', text: data.reply }]);
      if (data.slots) setSlots(data.slots);
    } catch (err) {
      setMessages((m) => [
        ...m,
        { from: 'agent', text: `Error reaching backend: ${err.message}` },
      ]);
    } finally {
      setBusy(false);
    }
  }

  function onKey(e) {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      send();
    }
  }

  return (
    <div className="app">
      <header>
        <h1>Airline Booking Assistant</h1>
        <span className="session">session: {sessionId}</span>
      </header>

      <main>
        <section className="chat">
          <div className="messages">
            {messages.map((m, i) => (
              <div key={i} className={`msg ${m.from}`}>
                <span className="who">{m.from === 'user' ? 'You' : 'Agent'}</span>
                <p>{m.text}</p>
              </div>
            ))}
            <div ref={endRef} />
          </div>
          <div className="composer">
            <input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={onKey}
              placeholder="e.g. I want to fly from Delhi to Mumbai tomorrow for 2 people"
              disabled={busy}
            />
            <button onClick={send} disabled={busy || !input.trim()}>
              {busy ? 'Sending...' : 'Send'}
            </button>
          </div>
        </section>

        <aside className="slots">
          <h2>Booking slots</h2>
          <ul>
            {['source', 'destination', 'travel_date', 'seats', 'passenger_name'].map((k) => (
              <li key={k}>
                <strong>{k}:</strong> {slots[k] ?? <em>missing</em>}
              </li>
            ))}
          </ul>
        </aside>
      </main>
    </div>
  );
}
