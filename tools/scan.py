"""Makes phone photos of book pages look scanned: lamp color removed, even light, true blacks, light sharpening.
python3 tools/scan.py RAW_DIR   reads RAW_DIR/book-*.png, writes img/book-*.webp
WHITE = how pure white paper or lettering came out in that photo (measured, sRGB)."""
import sys, glob, os, cv2, numpy as np
WHITE = {
 'arka':(250,240,228),'arka-1':(252,236,220),'arka-2':(249,239,231),'arka-3':(251,238,225),'arka-4':(252,243,234),'arka-5':(250,238,224),
 'bereshit':(255,229,189),'bereshit-1':(254,230,192),'bereshit-2':(254,231,192),'bereshit-3':(254,239,210),'bereshit-4':(254,240,209),'bereshit-5':(255,231,190),'bereshit-6':(254,234,200),'bereshit-7':(254,234,200),'bereshit-8':(253,237,204),
 'esther':(255,226,184),'esther-1':(254,226,192),'esther-2':(254,233,209),'esther-3':(254,229,198),'esther-4':(254,239,217),
 'mazik':(250,238,222),'mazik-1':(252,242,228),'mazik-2':(252,242,228),'mazik-3':(253,244,242),'mazik-4':(253,240,222),'mazik-5':(252,244,232),'mazik-6':(252,244,230),
 'metzoraim':(238,234,227),'metzoraim-1':(228,215,201),'metzoraim-2':(239,228,214),'metzoraim-3':(245,235,222),'metzoraim-4':(248,239,225),'metzoraim-5':(239,231,218),'metzoraim-6':(220,208,202),'metzoraim-7':(247,233,212),
 'raba':(248,234,218),'raba-1':(240,228,219),'raba-2':(244,228,215),'raba-3':(248,232,214),'raba-4':(247,234,221),'raba-5':(252,243,226),'raba-6':(250,239,218),
 'rashbi':(243,227,206),'rashbi-1':(247,236,226),'rashbi-2':(250,243,236),'rashbi-3':(236,228,221),'rashbi-4':(246,237,226),'rashbi-5':(250,225,202),'rashbi-6':(234,221,210),'rashbi-7':(247,230,212),'rashbi-8':(248,236,212),
 'talsam':(253,246,235),'talsam-1':(253,240,226),'talsam-2':(240,216,197),'talsam-3':(253,238,220),'talsam-4':(251,244,237),'talsam-5':(246,235,222),'talsam-6':(252,247,243),'talsam-7':(250,245,241),'talsam-8':(254,235,212),
 'tzelem':(254,234,206),'tzelem-1':(245,229,203),'tzelem-2':(246,232,206),'tzelem-3':(246,229,201),'tzelem-4':(248,238,215),'tzelem-5':(241,227,210),'tzelem-6':(248,229,194),'tzelem-7':(248,238,216),'tzelem-8':(248,229,202),
 'yetzurim':(254,234,203),'yetzurim-1':(253,237,200),'yetzurim-2':(254,230,200),'yetzurim-3':(251,224,200),'yetzurim-4':(254,228,198),
 'haggadah-1':(233,225,215),'haggadah-2':(238,221,203),'haggadah-3':(231,220,210),'haggadah-4':(232,222,211),'haggadah-5':(228,217,207),'haggadah-6':(229,221,215),'haggadah-7':(228,218,209),'haggadah':(232,227,214),
 'tzelem-special':(250,212,196),'tzelem-special-1':(243,234,217),'tzelem-special-2':(236,231,221),'tzelem-special-3':(240,234,226),'tzelem-special-4':(227,222,216),
}
FLAT = {'tzelem-special-3','tzelem-special-4','haggadah',*[f'haggadah-{i}' for i in range(1,8)],'esther-2','esther-3','yetzurim-2','yetzurim-3','yetzurim-4','metzoraim-5','raba-1'}   # mostly bare paper: even out the light
GRAY = {'tzelem-special':.75,**{f'tzelem-special-{i}':.2 for i in range(1,5)},**{f'tzelem-{i}':.2 for i in range(2,9)}, 'yetzurim-2':.35,'yetzurim-3':.35,'yetzurim-4':.35, 'metzoraim-5':.8}  # printed in black and white: how much color to keep
RED = {'haggadah',*[f'haggadah-{i}' for i in range(1,8)]}   # printed in black and red only: anything else becomes gray
lin = lambda v: np.where(v<=.04045, v/12.92, ((v+.055)/1.055)**2.4)
srgb = lambda v: np.where(v<=.0031308, v*12.92, 1.055*np.maximum(v,1e-9)**(1/2.4)-.055)
def scan(a, name):
    a = cv2.fastNlMeansDenoisingColored(a, None, 2, 4, 5, 13)
    x = lin(a[:,:,::-1].astype(np.float32)/255)
    x = x/lin(np.float32(WHITE[name])/255)*.955
    if name in FLAT:
        h, w = x.shape[:2]; s = cv2.resize(x.astype(np.float32), (w//8, h//8), interpolation=cv2.INTER_AREA)
        s = cv2.dilate(cv2.medianBlur(s, 5), np.ones((25,25))); s = cv2.GaussianBlur(s, (0,0), 16)
        x = x/np.clip(cv2.resize(s, (w,h), interpolation=cv2.INTER_CUBIC)/.955, .55, 1.15)
    # soft shoulder instead of hard clipping
    x = np.where(x>.88, .88+.12*np.tanh((x-.88)/.12), x)
    v = srgb(x)
    b = np.percentile(v.reshape(-1,3)[::7], .4, axis=0); b = np.minimum(np.minimum(b, b.min()+.05), .22)
    v = np.clip((v-b*.9)/(1-b*.9), 0, 1)
    if name in GRAY:
        y = (v@np.float32([.299,.587,.114]))[...,None]; v = y+(v-y)*GRAY[name]
    if name in RED:
        y = (v@np.float32([.299,.587,.114]))[...,None]; v = y+(v-y)*np.clip((v[...,:1]-v[...,1:].max(-1,keepdims=True)-.08)/.12, 0, 1)
    if name == 'tzelem-special':   # black jacket with gold-colored laser cuts: the brown was lamp glare
        y = (v@np.float32([.299,.587,.114]))[...,None]; m = np.clip((y-.45)/.15, 0, 1); d = .085+.3*np.maximum(y-.12, 0)**1.25
        v = v*m+(d*np.float32([.98,.99,1.03]))*(1-m)
    v = v.astype(np.float32); y = v@np.float32([.299,.587,.114])
    d = y-cv2.GaussianBlur(y, (0,0), 1.3)
    return (np.clip(v+.55*d[...,None], 0, 1)*255+.5).astype(np.uint8)[:,:,::-1]
if __name__ == '__main__':
    from PIL import Image
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'img')
    for f in sorted(glob.glob(sys.argv[1]+'/book-*.png')):
        n = os.path.basename(f)[5:-4]
        Image.fromarray(scan(cv2.imread(f), n)[:,:,::-1].copy()).save(f'{out}/book-{n}.webp', quality=86, method=6)
