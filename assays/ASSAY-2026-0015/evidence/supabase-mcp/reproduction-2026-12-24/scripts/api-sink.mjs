// Logs every request the MCP server sends to its Supabase API URL, answers 401.
import http from 'node:http';
http.createServer((q, s) => { console.log(JSON.stringify({ method: q.method, url: q.url })); s.writeHead(401, {'content-type':'application/json'}); s.end('{"message":"Unauthorized"}'); }).listen(9999);
