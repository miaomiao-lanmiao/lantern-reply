"""Build the playable's 18-second gameplay edit at 30 fps with original audio and SRT."""
from pathlib import Path
import numpy as np, math,os,base64,subprocess
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,fftconvolve
from playwright.sync_api import sync_playwright
os.chdir(Path(__file__).resolve().parent)
rate=48000
rng=np.random.default_rng(3331)
y=np.zeros((18*rate,2))
def tone(t0,note,length,amp,pl=0.,voice='glass'):
 t=np.arange(round(rate*length))/rate
 f=440*2**((note-69)/12)
 a=2*np.pi*f*t
 if voice=='glass':
  x=.69*np.sin(a+.42*np.cos(3.003*a)*np.exp(-t*38))+.23*np.sin(2.002*a)*np.exp(-4*t)+.165*np.sin(4.01*a)*np.exp(-10*t)
  x*=np.exp(-2.0*t)*np.minimum(t/.004,1)
 elif voice=='keys':
  x=np.sin(a+.27*np.sin(1.006*a)*np.exp(-t*9))+.63*np.sin(a*1.002)+.43*np.sin(a*2.004)*np.exp(-3*t)+.22*np.sin(3.03*a)*np.exp(-t*8)
  x+=rng.normal(size=len(t))*.039*np.exp(-t*90)
  x*=np.exp(-t*1.72)*np.minimum(t/.008,1)
 elif voice=='pad':
  x=sum(np.sin(a*(1+i*.002)+rng.uniform(-2.,2.)+.12*np.sin(t*11+.1*i))+.14*np.sin(a*2*(1+i*.003)) for i in [-1,0,1])
  x*=np.sin(t/length*np.pi)**2
 elif voice=='bass':
  x=np.sin(a+.13*np.sin(a*2))+.21*np.sin(a*2.01);x*=np.minimum(t/.036,1)*np.exp(-1.6*t)
 start=round(t0*rate);stop=min(start+len(t),len(y))
 if stop<=start:return
 x*=np.minimum(1,(t[-1]-t)/.12)*amp
 y[start:stop]+=x[:stop-start,None]*np.array([np.sqrt(1-pl),np.sqrt(1+pl)])
# Ebb and flow against the jetty
wave=np.arange(18*rate)/rate
for k in (0,1):
 for lo,hi,amp in [(67,245,.053),(500,5300,.012),(4700,13800,.004)]:
  x=sosfilt(butter(2,[lo,hi],fs=rate,btype='bandpass',output='sos'),rng.normal(size=len(y)))
  y[:,k]+=x*amp*(.76+.4*np.sin(wave*.97+k*.45)+.13*np.sin(wave*2.7))
for pos,ch in enumerate([[38,53,57,60,64],[34,53,57,62,65],[41,52,57,60,67],[36,52,55,60,64],[38,53,57,60,65],[34,53,57,62,65],[36,52,55,60,67],[41,53,57,60,67],[41,53,57,60,65]]):
 start=pos*2
 tone(start,ch[0],2.27,.12,0,'bass')
 for j,n in enumerate(ch[1:]):
  tone(start+j*.046,n,3,.021,[-.49,.42,-.22,.3][j],'pad')
 for i in range(4):
  n=ch[1+(i+pos)%4]
  tone(start+i*.5,n+12*(i==2),1.8,.046 if i else .055,[0,-.31,.18,.28][i],'keys')
for t,n in [(0.41,74),(1.25,76),(1.52,77),(2.55,74),(4.00,67),(4.5,74),(5.09,72),(5.35,69),(7,71),(7.32,74),(8.59,76),(9.17,79),(10.24,77),(10.51,76),(11.01,74),(12,74),(12.19,77),(12.4,81),(12.59,84),(13.44,81),(14.31,79),(15.06,76),(16.08,77)]:
 tone(t,n,2.01,.094 if t in (4,7,12) else .057,.33*np.sin(t),'glass')
for at in (4,7,12):
 x=sosfilt(butter(2,[740,4600],fs=rate,btype='bandpass',output='sos'),rng.normal(size=round(rate*.095)))
 y[round(at*rate):round(at*rate)+len(x)]+=x[:,None]*np.exp(-np.arange(len(x))/(.015*rate))[:,None]*.12
for j in range(2):
 ir=rng.normal(size=rate)*np.exp(-np.arange(rate)*5./rate)
 ir[:967]=0;ir/=np.linalg.norm(ir)
 y[:,j]+=.19*fftconvolve(y[:,j],ir)[:len(y)]
y*=np.minimum(1,(18-wave)/1.06)[:,None]*np.minimum(1,wave/.1)[:,None]
y=.80*y/np.max(abs(y))
wavfile.write('score.wav',rate,(y*32767).astype(np.int16))
lines=[(0,3.53,'三面镜子，怎么把光送回灯塔？','Three mirrors. One lighthouse.'),(3.6,6.52,'点一下，光就能转弯。','Tap once to turn the beam.'),(6.62,9.06,'再让它向左走。','Turn it left.'),(9.2,11.61,'最后一面，该往哪边？','Which way for the last mirror?'),(11.78,14.22,'向上！','Up!'),(14.4,17.73,'看，灯塔回信了。','Look! A signal from the lighthouse.')]
def ts(t):return '00:00:%02d,%03d'%(int(t),round((t-int(t))*1000))
for i,name in ((2,'harbor.srt'),(3,'harbor-en.srt')):
 Path(name).write_text('\n\n'.join(f'{n+1}\n{ts(z[0])} --> {ts(z[1])}\n{z[i]}' for n,z in enumerate(lines))+'\n',encoding='utf-8-sig')
overlay=r"""lines=>{
const reset=document.querySelector('#reset');document.querySelector('#sound').click();
const cv=document.createElement("canvas");cv.width=1080;cv.height=1920;
const d=cv.getContext("2d"),gl=document.querySelector("canvas");
const button=document.querySelectorAll("button.mirror");
const pts=[[536,950],[536,640],[180,640]];
let move=0;
window.paintFrame=n=>{
 let t=n/30;
 window.callback(t*1000);
 let click=[4,7,12];
 if(move<3&&n===click[move]*30){button[move].click();move++}
 window.callback(t*1000);
 d.setTransform(1,0,0,1,0,0);
 d.save();
 let focus=Math.max(0,1-Math.abs(t-4.04)/1.25);focus=focus*focus*(3-2*focus);
 let k=1+.25*focus;
 d.translate(804,1425);d.scale(k,k);d.translate(-804,-1425);
 d.drawImage(gl,0,0);
 d.scale(1.5,1.5);
 for(let j=0;j<3;j++){
  let [x,y]=pts[j],w=t-click[j];
  if(w<-.56||w>.69)continue;
  d.save();d.globalAlpha=w<=0?Math.min(1,(w+.56)/.26):Math.max(0,1-w/.65);
  d.strokeStyle="#fdffed";d.lineWidth=3.4;d.fillStyle="#fffcdf4a";
  d.beginPath();d.arc(x+18,y+20,w<0?21-w*19:21+w*99,0,Math.PI*2);d.fill();d.stroke();
  d.restore()
 }
 d.restore();
 d.scale(1.5,1.5);
 let grad=d.createLinearGradient(0,995,0,1230);
 grad.addColorStop(0,'#03182200');grad.addColorStop(.39,'#061a2aff');grad.addColorStop(1,'#051828ff');d.fillStyle=grad;d.fillRect(0,995,720,285);
 d.textAlign='center';d.textBaseline='middle';
 let sub=lines.find(L=>L[0]<=t&&L[1]>t)
 if(sub){
  d.font='bold 36px "Microsoft YaHei",sans-serif';d.fillStyle='#fff3c6';d.fillText(sub[2],360,1092,614);
  d.font='25px Bahnschrift,Arial,sans-serif';d.fillStyle='#bdebdc';d.fillText(sub[3],360,1144,590);
 }
 d.font='19px "Microsoft YaHei"';d.fillStyle='#8dbfc3';d.fillText('原创玩法实录    /    AI 辅助制作',360,1221);
 d.fillStyle='#11384a';d.fillRect(0,1272,720,8);d.fillStyle='#ffc35e';d.fillRect(0,1272,720*t/18,8);
 if(t>17.55){d.fillStyle='rgba(1,13,23,'+Math.min(1,(t-17.55)*2.28)+')';d.fillRect(0,0,720,1280)}
 return cv.toDataURL('image/jpeg',.95).split(',')[1]
}
}"""
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='msedge',headless=True)
 page=b.new_page(viewport={'width':720,'height':1280},offline=True)
 page.add_init_script("window.requestAnimationFrame=cb=>{window.callback=cb;return 1}")
 page.goto(Path('index.html').resolve().as_uri())
 page.evaluate(overlay,lines)
 enc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','image2pipe','-framerate','30','-vcodec','mjpeg','-i','-','-i','score.wav','-vf','scale=out_color_matrix=bt709:in_range=full:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','17','-preset','fast','-maxrate','3100k','-bufsize','4650k','-threads','5','-c:a','aac','-ar','48000','-b:a','192k','-movflags','+faststart','harbor.mp4'],stdin=subprocess.PIPE)
 for j in range(540):
  enc.stdin.write(base64.b64decode(page.evaluate("k=>window.paintFrame(k)",j)))
 enc.stdin.close()
 assert enc.wait()==0
 assert '已点亮' in page.locator('#readout').text_content()
 b.close()
print('render done',Path('harbor.mp4').stat().st_size)

