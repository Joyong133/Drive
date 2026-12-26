import sys; from PIL import Image
o=sys.argv[1]; c=int(sys.argv[2]); fs=sys.argv[3:]; im=[Image.open(f).convert('RGB') for f in fs]; w,h=im[0].size; s=float(1600/c/w); w2,h2=int(w*s),int(h*s)
r=(len(im)+c-1)//c; S=Image.new('RGB',(w2*c,h2*r)); [S.paste(i.resize((w2,h2),Image.LANCZOS),((k%c)*w2,(k//c)*h2)) for k,i in enumerate(im)]; S.save(o,quality=90)
