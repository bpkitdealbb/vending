#v4
import time,random,network,socket,cfg
from machine import Pin,PWM
import robo
PUSH=1400
b=Pin(0,Pin.IN,Pin.PULL_UP)
s=PWM(Pin(4),freq=50)
s.duty_u16(3277)
sl=time.sleep_ms
busy=0
req=0
last=0
lt=0
class Stop(Exception):
 pass
H='HTTP/1.1 200 OK'+chr(13)+chr(10)+'Content-Type: text/html; charset=utf-8'+chr(13)+chr(10)+chr(13)+chr(10)
P='<html><head><meta charset=utf-8></head><body style=text-align:center;font-size:30px><h2>&#2477;&#2503;&#2472;&#2509;&#2465;&#2495;&#2434; &#2478;&#2503;&#2486;&#2495;&#2472;</h2><a href=/go><button style=font-size:34px;padding:24px>&#2474;&#2509;&#2479;&#2494;&#2453;&#2503;&#2463; &#2470;&#2494;&#2451;</button></a></body></html>'
ap=network.WLAN(network.AP_IF)
pw=getattr(cfg,'A','')
if len(pw)>=8:
 ap.active(True)
 ap.config(essid='Vending',authmode=network.AUTH_WPA2_PSK,password=pw)
else:
 ap.active(False)
a=socket.socket()
a.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
a.bind(('0.0.0.0',80))
a.listen(2)
a.setblocking(False)
def poll():
 global req,lt
 if lt and time.ticks_diff(time.ticks_ms(),lt)>3000:
  lt=0
 ok=not busy and not lt
 if b.value()==0 and ok:
  req=1
 try:
  c,_=a.accept()
 except OSError:
  c=None
 if c:
  try:
   c.settimeout(2)
   r=c.recv(2048)
   if b'GET /go' in r and ok:
    req=1
   c.sendall(H+P)
  except Exception:
   pass
  try:
   c.close()
  except Exception:
   pass
 if req and not busy:
  raise Stop
def nap(ms):
 while ms>0:
  sl(min(ms,40))
  ms-=40
  poll()
class T:pass
t=T()
for n in ('sleep','sleep_us','ticks_ms','ticks_us','ticks_diff','ticks_add'):
 setattr(t,n,getattr(time,n))
t.sleep_ms=nap
robo.time=t
robo.sleep_ms=nap
def show():
 robo.o.text('THANK YOU',28,55)
 robo.o.show()
def dispense():
 global busy,req,last,lt
 busy=1
 robo.ZZ[0]=0
 robo.draw(0,0,0,4)
 show()
 s.duty_u16(PUSH);sl(600)
 s.duty_u16(3277);sl(600)
 for y in (-2,2,-2,2,-2,2):
  robo.draw(0,y,0,4)
  show()
  sl(250)
 robo.happy()
 robo.go(0,0,0,0,4,0,200)
 req=0
 last+=1
 lt=time.ticks_ms() or 1
 busy=0
IDLE=(robo.look,robo.look,robo.happy,robo.sleepy,robo.wow)
import cloud
cloud.start(globals())
print('ready',ap.active())
while True:
 try:
  random.choice(IDLE)()
  robo.go(0,0,0,0,4,0,300)
  robo.blink()
 except Stop:
  dispense()
