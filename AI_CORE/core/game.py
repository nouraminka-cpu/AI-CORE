GAME = """<!doctype html><meta charset="utf-8"><title>__NAME__</title>
<body style="background:#111;color:#eee;text-align:center;font-family:sans-serif">
<h3>__NAME__</h3><p>حرّك الفأرة وسجّل في مرمى الأعلى. <b id="s">0 - 0</b></p>
<canvas id="c" width="300" height="400" style="background:#173"></canvas>
<script>
const g=c.getContext("2d");let p=150,e=150,a=0,b=0,x,y,dx,dy;
function reset(d){x=150;y=200;dx=Math.random()<.5?-2:2;dy=d*__SPEED__}
c.onmousemove=m=>p=m.offsetX;reset(1);
setInterval(()=>{x+=dx;y+=dy;e+=Math.sign(x-e)*__ENEMY__;
if(x<8||x>292)dx=-dx;
if(dy>0&&y>372&&y<388&&Math.abs(x-p)<__PAD__){dy=-dy;dx=(x-p)/10}
if(dy<0&&y<28&&y>12&&Math.abs(x-e)<30){dy=-dy}
if(y<0){a++;reset(1)}if(y>400){b++;reset(-1)}
s.textContent=a+" - "+b;g.clearRect(0,0,300,400);g.fillStyle="#fff";
g.fillRect(p-__PAD__,380,__PAD__*2,8);g.fillRect(e-30,12,60,8);
g.beginPath();g.arc(x,y,8,0,7);g.fill()},16);
</script>"""


