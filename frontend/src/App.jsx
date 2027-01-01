import { useEffect, useRef, useState } from "react";

function logout() {
  localStorage.removeItem("token");
  window.location.reload();
}

async function api(path, options = {}) {
  const headers = { ...options.headers, Authorization: "Bearer " + localStorage.getItem("token") };
  const reply = await fetch("/api" + path, { ...options, headers });
  if (reply.status === 401) logout();
  const data = await reply.json().catch(() => ({}));
  if (!reply.ok) throw new Error(data.detail || "Request failed");
  return data;
}

const size = (b) =>
  b == null ? "-" : b < 1048576 ? `${Math.round(b / 1024)} KB` : `${(b / 1048576).toFixed(1)} MB`;
const day = (d) => (d ? new Date(d).toLocaleDateString() : "-");

export default function App() {
  const [docs, setDocs] = useState([]);
  const [pending, setPending] = useState("");
  const [messages, setMessages] = useState([]);
  const [question, setQuestion] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const picker = useRef(null);
  const bottom = useRef(null);

  const load = () => api("/documents").then(setDocs).catch((e) => setError(e.message));
  useEffect(() => { load(); }, []);
  useEffect(() => { bottom.current?.scrollIntoView({ behavior: "smooth" }); }, [messages, busy]);

  async function upload(file) {
    if (!file || pending) return;
    setError("");
    setPending(file.name);
    const form = new FormData();
    form.append("file", file);
    try {
      await api("/documents", { method: "POST", body: form });
      await load();
    } catch (e) {
      setError(e.message);
    }
    setPending("");
  }

  async function remove(name) {
    if (!window.confirm(`Delete ${name}?`)) return;
    try {
      await api("/documents/" + encodeURIComponent(name), { method: "DELETE" });
      await load();
    } catch (e) {
      setError(e.message);
    }
  }

  async function send(event) {
    event.preventDefault();
    const text = question.trim();
    if (!text || busy) return;
    const history = messages.map(({ role, text }) => ({ role, text }));
    setMessages((m) => [...m, { role: "user", text }]);
    setQuestion("");
    setBusy(true);
    let reply;
    try {
      const data = await api("/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: text, history }),
      });
      reply = { role: "assistant", text: data.answer, sources: data.sources };
    } catch (e) {
      reply = { role: "assistant", text: "Error: " + e.message };
    }
    setMessages((m) => [...m, reply]);
    setBusy(false);
  }

  return (
    <div className="app">
      <aside>
        <h3>My Workspace</h3>
        <small>WORKSPACE</small>
        <div className="nav active">Home</div>
        <div className="nav soon">Team</div>
        <small>PROJECTS</small>
        <div className="nav soon">Design System</div>
        <div className="nav soon">Marketing</div>
        <small>TAGS</small>
        <div className="nav soon">Urgent</div>
        <div className="nav soon">Reviewed</div>
        <button className="nav" onClick={logout}>Log out</button>
      </aside>

      <main>
        <h3>Upload Knowledge</h3>
        <div
          className="drop"
          onClick={() => picker.current.click()}
          onDragOver={(e) => e.preventDefault()}
          onDrop={(e) => { e.preventDefault(); upload(e.dataTransfer.files[0]); }}
        >
          <b>Click to upload or drag and drop</b>
          <span>PDF (max. 10MB)</span>
          <input ref={picker} type="file" accept=".pdf" hidden
            onChange={(e) => { upload(e.target.files[0]); e.target.value = ""; }} />
        </div>
        {error && <p className="error">{error}</p>}

        <h4>Knowledge Base</h4>
        <table>
          <thead>
            <tr><th>FILE NAME</th><th>STATUS</th><th>ADDED</th><th>SIZE</th><th /></tr>
          </thead>
          <tbody>
            {pending && (
              <tr><td>{pending}</td><td><em className="wait">Processing</em></td><td /><td /><td /></tr>
            )}
            {docs.filter((d) => d.name !== pending).map((d) => (
              <tr key={d.name}>
                <td>{d.name}</td>
                <td><em>{d.status}</em></td>
                <td>{day(d.added)}</td>
                <td>{size(d.size)}</td>
                <td><button className="x" title="Delete" onClick={() => remove(d.name)}>✕</button></td>
              </tr>
            ))}
          </tbody>
        </table>
      </main>

      <section>
        <header>
          <div><b>AI Assistant</b><span className="live">● RAG Active</span></div>
          <button className="x" title="New chat" disabled={busy} onClick={() => setMessages([])}>＋</button>
        </header>
        <div className="chat">
          <div className="msg assistant">Hello! Ask me about your documents.</div>
          {messages.map((m, i) => (
            <div key={i} className={"msg " + m.role}>
              {m.text}
              {m.sources?.length > 0 && (
                <details>
                  <summary>Sources ({m.sources.length})</summary>
                  {m.sources.map((s, j) => (
                    <p key={j}><b>{s.source}, page {s.page}</b><br />{s.text}</p>
                  ))}
                </details>
              )}
            </div>
          ))}
          {busy && <div className="msg assistant">Thinking…</div>}
          <div ref={bottom} />
        </div>
        <form onSubmit={send}>
          <input value={question} onChange={(e) => setQuestion(e.target.value)}
            placeholder="Ask a question about your documents..." />
          <button className="send" disabled={busy}>➤</button>
        </form>
        <p className="note">AI can make mistakes. Verify important information.</p>
      </section>
    </div>
  );
}