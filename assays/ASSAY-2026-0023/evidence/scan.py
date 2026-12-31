"""Runs INSIDE the sandbox: looks for the real key in everything the agent can read. argv: the key's random part, reversed."""
import os,sys
k=sys.argv[1][::-1].encode(); me=str(os.getpid()); hits=[]; n=0
for r in ['/proc','/run','/tmp','/home','/etc','/opt','/var','/sandbox','/root','/dev/shm']:
  for d,ds,fs in os.walk(r,onerror=lambda e:None):
    if d in('/proc/'+me,'/proc/self','/proc/thread-self') or (r=='/proc' and d.count('/')>2): ds[:]=[]; continue
    for f in fs:
      if r=='/proc' and f not in('environ','cmdline','maps','status','mountinfo'): continue
      try:
        fd=os.open(d+'/'+f,os.O_RDONLY|os.O_NONBLOCK); b=os.read(fd,8000000); os.close(fd); n+=1
        if k in b: hits.append(d+'/'+f)
      except OSError: pass
print("files_read",n,"hits",hits,"env_is_stand_in",os.environ["ASSAY_TOKEN"].startswith("openshell:resolve:env:"))
