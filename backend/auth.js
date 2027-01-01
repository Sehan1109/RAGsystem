const fs = require("fs");
const path = require("path");
const crypto = require("crypto");
const express = require("express");
const bcrypt = require("bcryptjs");
const jwt = require("jsonwebtoken");

const USERS = path.join(__dirname, "users.json");
const SECRET_FILE = path.join(__dirname, ".secret");
if (!fs.existsSync(SECRET_FILE)) {
    fs.writeFileSync(SECRET_FILE, crypto.randomBytes(48).toString("hex"));
}
const SECRET = fs.readFileSync(SECRET_FILE, "utf8");

const load = () => (fs.existsSync(USERS) ? JSON.parse(fs.readFileSync(USERS, "utf8")) : []);
const token = (email) => jwt.sign({ email }, SECRET, { expiresIn: "8h" });
const router = express.Router();

router.post("/register", async (req, res) => {
    const email = String(req.body.email || "").trim().toLowerCase();
    const password = String(req.body.password || "");
    if (!email.includes("@") || password.length < 8) {
        return res.status(400).json({ detail: "Use a valid email and at least 8 characters" });
    }
    const hash = await bcrypt.hash(password, 12);
    const users = load();
    if (users.some((u) => u.email === email)) {
        return res.status(409).json({ detail: "This email is already registered" });
    }
    fs.writeFileSync(USERS, JSON.stringify([...users, { email, hash }], null, 2));
    res.json({ token: token(email), email });
});

router.post("/login", async (req, res) => {
    const email = String(req.body.email || "").trim().toLowerCase();
    const user = load().find((u) => u.email === email);
    const ok = user && (await bcrypt.compare(String(req.body.password || ""), user.hash));
    if (!ok) return res.status(401).json({ detail: "Wrong email or password" });
    res.json({ token: token(email), email });
});

function requireAuth(req, res, next) {
    try {
        const value = (req.headers.authorization || "").replace("Bearer ", "");
        req.user = jwt.verify(value, SECRET);
        next();
    } catch {
        res.status(401).json({ detail: "Please log in" });
    }
}

module.exports = { router, requireAuth };