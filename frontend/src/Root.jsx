import { useState } from "react";
import App from "./App.jsx";

export default function Root() {
    const [token, setToken] = useState(localStorage.getItem("token"));
    const [mode, setMode] = useState("login");
    const [error, setError] = useState("");

    if (token) return <App />;

    async function submit(event) {
        event.preventDefault();
        setError("");
        const body = Object.fromEntries(new FormData(event.target));
        const reply = await fetch("/api/auth/" + mode, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(body),
        });
        const data = await reply.json().catch(() => ({}));
        if (!reply.ok) return setError(data.detail || "Request failed");
        localStorage.setItem("token", data.token);
        setToken(data.token);
    }

    return (
        <div className="login">
            <h2>{mode === "login" ? "Log in" : "Create account"}</h2>
            <form onSubmit={submit}>
                <input name="email" type="email" placeholder="Email" required />
                <input name="password" type="password" placeholder="Password (8+ characters)" required />
                <button className="send">Continue</button>
            </form>
            {error && <p className="error">{error}</p>}
            <button onClick={() => setMode(mode === "login" ? "register" : "login")}>
                {mode === "login" ? "No account? Register" : "Have an account? Log in"}
            </button>
        </div>
    );
}