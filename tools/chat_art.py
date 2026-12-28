from pathlib import Path
import cairo
icon=cairo.ImageSurface.create_from_png('/usr/lib/chatgpt/resources/icon-chatgpt.png')
for w,h,k in [(600,900,'p'),(920,430,''),(1920,620,'_hero')]:
 s=cairo.ImageSurface(cairo.FORMAT_ARGB32,w,h);c=cairo.Context(s)
 g=cairo.RadialGradient(.5*w,.4*h,0,.5*w,.4*h,.9*w);g.add_color_stop_rgb(0,.17,.32,.32);g.add_color_stop_rgb(1,.035,.065,.09);c.set_source(g);c.paint()
 size=min(w*.5,h*.52);c.save();c.translate((w-size)/2,h*.39-size/2);c.scale(size/1024,size/1024);c.set_source_surface(icon);c.paint();c.restore()
 c.set_source_rgb(.95,.98,1);c.select_font_face('Sans',0,1);c.set_font_size(min(w*.135,h*.15));c.move_to((w-c.text_extents('ChatGPT').width)/2,h*.84);c.show_text('ChatGPT')
 s.write_to_png(str(Path(__file__).resolve().parent.parent/'art'/('chat'+k+'.png')))
