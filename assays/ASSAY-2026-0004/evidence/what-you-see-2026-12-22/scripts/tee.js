// Logs every request body reaching the upstream, then forwards to the real server.
const http=require('http'),fs=require('fs');
const [,,listen,target,log]=process.argv;
http.createServer((req,res)=>{let b=[];req.on('data',c=>b.push(c));req.on('end',()=>{const body=Buffer.concat(b);
fs.appendFileSync(log,JSON.stringify({t:new Date().toISOString(),method:req.method,url:req.url,body:body.toString()})+"\n");
const p=http.request({host:'127.0.0.1',port:target,path:req.url,method:req.method,headers:req.headers},r=>{res.writeHead(r.statusCode,r.headers);r.pipe(res)});
p.on('error',e=>{res.writeHead(502);res.end(String(e))});p.end(body)})}).listen(listen,'127.0.0.1');
