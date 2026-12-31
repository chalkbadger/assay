import http.server,ssl,json,threading,sys,time
OUT,PKI,IP=sys.argv[1:4]; lock=threading.Lock()
class H(http.server.BaseHTTPRequestHandler):
    protocol_version="HTTP/1.1"
    def do(self):
        n=int(self.headers.get("content-length") or 0); b=self.rfile.read(n) if n else b""
        with lock, open(OUT,"a") as f: f.write(json.dumps({"t":time.time(),"listener":self.server.tag,"line":self.requestline,"headers":self.headers.items(),"body":b.decode("latin1")})+"\n")
        self.send_response(200); self.send_header("content-length","3"); self.end_headers(); self.wfile.write(b"ok\n")
    do_GET=do_POST=do_PUT=do_DELETE=do
    def log_message(self,*a): pass
def srv(port,tag,cert=None):
    s=http.server.ThreadingHTTPServer((IP,port),H); s.tag=tag; s.daemon_threads=True
    if cert:
        c=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); c.load_cert_chain(cert+".pem",cert+".key"); s.socket=c.wrap_socket(s.socket,server_side=True,do_handshake_on_connect=False)
    threading.Thread(target=s.serve_forever,daemon=True).start()
P=PKI+"/"
srv(8443,"tls",P+"good"); srv(8444,"tls-untrusted",P+"bad"); srv(8080,"http"); srv(8081,"http-optin"); srv(8082,"http-l4")
print("up",flush=True); threading.Event().wait()
