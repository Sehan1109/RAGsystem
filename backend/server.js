const express = require("express");
const multer = require("multer");

const RAG_URL = process.env.RAG_URL || "http://127.0.0.1:8000";
const PORT = process.env.PORT || 5000;

const auth = require("./auth");
const app = express();
app.use(express.json());
const upload = multer({
    storage: multer.memoryStorage(),
    limits: { fileSize: 10 * 1024 * 1024 }, // 10 MB
});
app.use("/api/auth", auth.router);
app.use("/api", auth.requireAuth);

// FastAPI ekata request eka yawala, reply eka ehemama ewanawa
async function forward(res, path, options) {
    try {
        const reply = await fetch(RAG_URL + path, options);
        res.status(reply.status).json(await reply.json());
    } catch (error) {
        console.error(error);
        res.status(502).json({ detail: "RAG engine is not reachable" });
    }
}

app.get("/api/documents", (req, res) => forward(res, "/documents"));

app.post("/api/documents", upload.single("file"), (req, res) => {
    if (!req.file) return res.status(400).json({ detail: "No file uploaded" });
    const name = Buffer.from(req.file.originalname, "latin1").toString("utf8");
    const form = new FormData();
    form.append("file", new Blob([req.file.buffer]), name);
    return forward(res, "/documents", { method: "POST", body: form });
});

app.delete("/api/documents/:name", (req, res) =>
    forward(res, "/documents/" + encodeURIComponent(req.params.name), { method: "DELETE" })
);

app.post("/api/chat", (req, res) =>
    forward(res, "/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(req.body),
    })
);

// File eka loku nam wage errors
app.use((error, req, res, next) => {
    const status = error.code === "LIMIT_FILE_SIZE" ? 413 : 400;
    res.status(status).json({ detail: error.message });
});

app.listen(PORT, () => console.log(`Backend running on http://localhost:${PORT}`));