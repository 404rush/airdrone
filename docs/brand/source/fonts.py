import base64
import os
F=os.environ.get('FONTS_DIR','node_modules')+'/'
def b64(p): return base64.b64encode(open(F+p,'rb').read()).decode()
def ff(name,path,extra=''): return f"@font-face{{font-family:'{name}';src:url(data:font/woff2;base64,{b64(path)});font-weight:100 900;font-stretch:50% 200%;{extra}}}"
CSS=''.join([
 ff('Anybody','@fontsource-variable/anybody/files/anybody-latin-standard-normal.woff2'),
 ff('AnybodyI','@fontsource-variable/anybody/files/anybody-latin-standard-italic.woff2'),
 ff('Archivo','@fontsource-variable/archivo/files/archivo-latin-standard-normal.woff2'),
 ff('Bricolage','@fontsource-variable/bricolage-grotesque/files/bricolage-grotesque-latin-standard-normal.woff2'),
 ff('Unbounded','@fontsource/unbounded/files/unbounded-latin-800-normal.woff2'),
 ff('BigSh','@fontsource/big-shoulders-display/files/big-shoulders-display-latin-900-normal.woff2'),
 "@font-face{font-family:B612;font-weight:400;src:url(data:font/woff2;base64,%s)}"%b64('@fontsource/b612/files/b612-latin-400-normal.woff2'),
 "@font-face{font-family:B612;font-weight:700;src:url(data:font/woff2;base64,%s)}"%b64('@fontsource/b612/files/b612-latin-700-normal.woff2'),
 "@font-face{font-family:Hiero;src:url(data:font/woff2;base64,%s)}"%b64('@fontsource/noto-sans-egyptian-hieroglyphs/files/noto-sans-egyptian-hieroglyphs-egyptian-hieroglyphs-400-normal.woff2'),
 "@font-face{font-family:B612M;src:url(data:font/woff2;base64,%s)}"%b64('@fontsource/b612-mono/files/b612-mono-latin-400-normal.woff2'),
])
