"""Frame the poster from the animated walk by the quay."""
import av,subprocess
with av.open('work/clips/92-pier.mp4') as f:
    frame=next(im for im in f.decode(video=0) if im.time>=1.8)
    subprocess.run(['node','source/poster.cjs'],input=frame.to_ndarray(format='rgba').tobytes(),check=True)
