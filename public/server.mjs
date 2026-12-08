// Minimal static player server: Range support, no-store caching, client log sink.
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const LOG = path.join(ROOT, "..", "out", "client-log.txt");

const MIME = {
  ".html": "text/html; charset=utf-8",
  ".mp4": "video/mp4",
  ".m4a": "audio/mp4",
  ".txt": "text/plain; charset=utf-8",
  ".json": "application/json",
  ".vtt": "text/vtt",
};

const log = (line) => {
  const entry = `[${new Date().toISOString()}] ${line}`;
  console.log(entry);
  try {
    fs.mkdirSync(path.dirname(LOG), { recursive: true });
    fs.appendFileSync(LOG, entry + "\n");
  } catch {}
};

const server = http.createServer((req, res) => {
  const url = new URL(req.url, "http://localhost");

  if (req.method === "POST" && url.pathname === "/log") {
    let body = "";
    req.on("data", (c) => (body += c));
    req.on("end", () => {
      log(`CLIENT ${body.slice(0, 1500)}`);
      res.writeHead(204);
      res.end();
    });
    return;
  }

  if (req.method !== "GET" && req.method !== "HEAD") {
    res.writeHead(405);
    res.end();
    return;
  }

  let p = decodeURIComponent(url.pathname);
  if (p === "/") p = "/index.html";
  const file = path.normalize(path.join(ROOT, p));
  if (!file.startsWith(ROOT)) {
    res.writeHead(403);
    res.end();
    return;
  }

  fs.stat(file, (err, st) => {
    if (err || !st.isFile()) {
      log(`404 ${p} ua=${(req.headers["user-agent"] || "").slice(0, 120)}`);
      res.writeHead(404, { "Content-Type": "text/plain" });
      res.end("not found");
      return;
    }

    const mime = MIME[path.extname(file)] || "application/octet-stream";
    const base = {
      "Content-Type": mime,
      "Accept-Ranges": "bytes",
      "Cache-Control": "no-store, no-cache, must-revalidate",
    };

    const range = req.headers.range;
    const m = range && /^bytes=(\d*)-(\d*)$/.exec(range);
    if (m) {
      let s = m[1] ? parseInt(m[1], 10) : 0;
      let e = m[2] ? parseInt(m[2], 10) : st.size - 1;
      if (!m[1] && m[2]) s = Math.max(0, st.size - e);
      e = Math.min(e, st.size - 1);
      if (s > e || s >= st.size) {
        res.writeHead(416, { "Content-Range": `bytes */${st.size}` });
        res.end();
        return;
      }
      res.writeHead(206, {
        ...base,
        "Content-Range": `bytes ${s}-${e}/${st.size}`,
        "Content-Length": e - s + 1,
      });
      if (req.method === "HEAD") {
        res.end();
        return;
      }
      fs.createReadStream(file, { start: s, end: e }).pipe(res);
      return;
    }

    res.writeHead(200, { ...base, "Content-Length": st.size });
    if (req.method === "HEAD") {
      res.end();
      return;
    }
    fs.createReadStream(file).pipe(res);
  });
});

server.listen(8080, "0.0.0.0", () => {
  console.log("player server listening on 0.0.0.0:8080");
  log("server started");
});
