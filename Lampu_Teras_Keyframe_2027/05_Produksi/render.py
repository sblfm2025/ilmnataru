from pathlib import Path
import subprocess,sys,time,base64
from playwright.sync_api import sync_playwright
p=Path(__file__).resolve().parent
src=p/'Identitas'
res=p.parent/'03_Penutup_3D'
def render(v,check):
 w,h,tag=(1080,1920,'Reels') if v else (1920,1080,'Videotron')
 page=br.new_page(viewport=dict(width=w,height=h))
 page.on('pageerror',lambda e:print('Error',e,flush=True))
 page.on('console',lambda msg:print('WebGL',msg.text[:145]) if msg.type=='error' else None)
 page.goto((src/'Penutup.html').as_uri()+'?v='+str(v)+'&render=1')
 page.wait_for_function('window.ready===true',timeout=22000)
 def get(i,fmt='jpeg'):
  return base64.b64decode(page.evaluate("([t,fmt])=>{draw(t);return board.toDataURL('image/'+fmt,0.985).split(',')[1]}",[i/25,fmt]))
 (res/('S19_'+tag+'.png')).write_bytes(get(120,'png'))
 if check:
  (res/('Uji_'+tag+'.jpg')).write_bytes(get(21))
 else:
  cmd=['ffmpeg','-loglevel','error','-y','-f','image2pipe','-framerate','25','-vcodec','mjpeg','-i','-','-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','14','-preset','fast','-movflags','+faststart',str(res/('S19_'+tag+'_3D.mp4'))]
  t=time.time();proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
  for i in range(150):
   proc.stdin.write(get(i))
   if i%25==0: print(tag,i,round(time.time()-t,1),flush=True)
  proc.stdin.close();assert not proc.wait()
 page.close()
with sync_playwright() as pp:
 br=pp.chromium.launch(channel='chrome',headless=True,args=['--enable-webgl','--ignore-gpu-blocklist','--use-angle=d3d11','--enable-gpu','--allow-file-access-from-files'])
 for i in (0,1):render(i,'--uji' in sys.argv)
 br.close()
