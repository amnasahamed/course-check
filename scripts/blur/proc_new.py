# blur windows + 2-pass loudnorm + H.264 MP4 for the new iPhone clips
import sys,json,subprocess,re,os
src,out,wins=sys.argv[1],sys.argv[2],json.loads(sys.argv[3])
W,H=1080,1920
# pass 1 loudness
r=subprocess.run(['ffmpeg','-nostdin','-hide_banner','-i',src,'-vn','-af','loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr
m=json.loads(r[r.rindex('{'):r.rindex('}')+1])
af=(f"highpass=f=80,loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
    f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
if wins:
    boxes=''.join(f",drawbox=x={x}:y={y}:w={w}:h={h}:color=white:t=fill:enable='between(t,{a},{b})'" for a,b,(x,y,w,h) in wins)
    fc=(f"[0:v]scale={W}:{H},setsar=1,split[a][b];color=black:s={W}x{H}:r=30,format=gray{boxes}[m0];"
        f"[m0]trim=duration=99999[m];[b]scale={W//4}:{H//4},boxblur=12:3,scale={W}:{H}[bl];[bl][m]alphamerge[ov];[a][ov]overlay=shortest=1,format=yuv420p[v]")
    vmap=['-filter_complex',fc,'-map','[v]']
else:
    vmap=['-vf',f'scale={W}:{H},setsar=1,format=yuv420p','-map','0:v:0']
cmd=['ffmpeg','-nostdin','-v','error','-y','-i',src]+vmap+['-map','0:a:0','-af',af,'-ar','48000','-ac','2','-c:a','aac','-b:a','160k',
     '-c:v','libx264','-preset','veryfast','-crf','21','-r','30','-movflags','+faststart','-map_metadata','-1',out+'.tmp.mp4']
subprocess.run(cmd,check=True); os.replace(out+'.tmp.mp4',out); print('OK',out)
