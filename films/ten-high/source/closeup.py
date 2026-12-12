"""Export a silent widescreen study of the moving dryer bed without lettering."""
from fractions import Fraction
import av

path='work/out/Dryer-cutaway.mp4'
with av.open(path,'w',options={'movflags':'+faststart'}) as out:
    out.metadata.update(title='Ten High · Inside the dryer',artist='IndustrialData.org')
    view=out.add_stream('libx264',rate=24)
    view.codec_context.width=1536
    view.codec_context.height=648
    view.codec_context.pix_fmt='yuv420p'
    view.codec_context.options={'preset':'fast','crf':'16','threads':'4'}
    index=0
    for name,start,stop in [('inside',0,85),('flow',85,216),('blade',0,168)]:
        with av.open('work/clips/'+name+'-final.mp4') as src:
            for j,frame in enumerate(src.decode(video=0)):
                if j>=stop:break
                if j<start:continue
                frame.pts=index
                frame.time_base=Fraction(1,24)
                frame.pict_type=av.video.frame.PictureType.NONE
                out.mux(view.encode(frame))
                index+=1
    out.mux(view.encode())
with av.open(path) as src:
    frames=[f.time for f in src.decode(video=0)]
    assert frames==[i/24 for i in range(384)]
    print(path, len(frames),'frames')
