"""MasterList: a desktop app for tracking premasters/masters and reuploads.
Run it with `python MasterList.py`, or build MasterList.exe with build.bat.
Your data is saved next to the app in masterlist-data.json."""
import json, os, re, shutil, sys
from pathlib import Path
import webview

FROZEN = getattr(sys, 'frozen', False)
APP_DIR = Path(sys.executable if FROZEN else __file__).resolve().parent
PAGE = Path(getattr(sys, '_MEIPASS', APP_DIR)) / 'masterlist.html'  # bundled inside the .exe
DATA = APP_DIR / 'masterlist-data.json'
AUDIO = re.compile(r'\.(wav|aiff?|flac|mp3|m4a|ogg)$', re.I)
# Ableton project internals (Samples/Freeze, Backup) hold files named after tracks that aren't bounces
SKIP_DIR = re.compile(r'^(samples|backup|ableton project info|\.|\$recycle\.bin|system volume information)', re.I)
MAX_DEPTH = 4  # only for broad folders (a drive root, the Desktop, your user folder); specific folders have no limit


def _desktops():
    out = {Path.home() / 'Desktop'}
    for k in ('OneDrive', 'OneDriveConsumer', 'OneDriveCommercial'):
        if os.environ.get(k):
            out.add(Path(os.environ[k]) / 'Desktop')
    try:  # the real Desktop, even when Windows has moved it somewhere else
        import ctypes
        buf = ctypes.create_unicode_buffer(32768)
        if ctypes.windll.shell32.SHGetFolderPathW(None, 0x10, None, 0, buf) == 0 and buf.value:
            out.add(Path(buf.value))
    except Exception:
        pass
    return out


def depth_limit(folder):
    """None (no limit) for a specific folder; MAX_DEPTH for a drive root, the Desktop or the user folder."""
    p = os.path.normcase(os.path.abspath(folder))
    broad = {os.path.normcase(os.path.abspath(d)) for d in (*_desktops(), Path.home())}
    return MAX_DEPTH if os.path.dirname(p) == p or p in broad else None


def same_or_inside(path, parent):
    try:
        return bool(parent) and os.path.commonpath([os.path.normcase(os.path.abspath(path)), os.path.normcase(os.path.abspath(parent))]) == os.path.normcase(os.path.abspath(parent))
    except ValueError:  # different drives
        return False


def walk(folder, libs, rel, depth, out, limit=MAX_DEPTH, seen=None):
    if seen is not None:  # without a depth limit, a junction pointing back up would loop forever
        real = os.path.normcase(os.path.realpath(folder))
        if real in seen:
            return
        seen.add(real)
    try:
        entries = list(os.scandir(folder))
    except OSError:
        if depth == 0:
            raise
        return  # an unreadable subfolder shouldn't stop the scan
    for e in entries:
        try:
            if e.is_file() and AUDIO.search(e.name):
                st = e.stat()
                out.append({'name': e.name, 'path': rel, 'full': e.path, 'mod': int(st.st_mtime * 1000), 'size': st.st_size})
            elif e.is_dir() and (limit is None or depth < limit) and not SKIP_DIR.match(e.name) and not any(same_or_inside(e.path, l) for l in libs):
                walk(e.path, libs, rel + '/' + e.name, depth + 1, out, limit, seen)
        except OSError:
            pass


def safe(s):
    s = re.sub(r'[\\/:*?"<>|]', '_', str(s)).strip()
    return '_' if s in ('', '.', '..') else s


def scan(body):
    libs = [l for l in body.get('libs', []) if l]
    results = []
    for d in body.get('dirs', []):
        r = {'dir': d, 'ok': True, 'files': []}
        if any(same_or_inside(d, l) for l in libs):
            r['skipped'] = True  # library copies are not new versions
        else:
            try:
                walk(d, libs, os.path.basename(os.path.normpath(d)) or d, 0, r['files'], depth_limit(d), set())
            except OSError as e:
                r.update(ok=False, error=e.strerror or str(e))
        results.append(r)
    for lib in libs:  # libraries are scanned too; the page recognises its own copies there by date and size
        if any(same_or_inside(lib, o) and not same_or_inside(o, lib) for o in libs):
            continue  # inside another library: that one's walk covers it
        r = {'dir': lib, 'ok': True, 'files': [], 'lib': True}
        try:
            walk(lib, [], os.path.basename(os.path.normpath(lib)) or lib, 0, r['files'], depth_limit(lib), set())
        except OSError as e:
            r.update(ok=False, error=e.strerror or str(e))
        results.append(r)
    return {'results': results}


def copy(body):
    """Copy a bounce into Library/List/Track/. Never overwrites, never touches the original."""
    src, lib = body['src'], body['lib']
    if not (os.path.isfile(src) and AUDIO.search(src) and os.path.isdir(lib)):
        raise ValueError('source file or library folder not found')
    dest = Path(lib) / safe(body['list']) / safe(body['track'])
    dest.mkdir(parents=True, exist_ok=True)
    base, ext = safe(body['base']), AUDIO.search(src).group(0)
    out, i = dest / (base + ext), 1
    while out.exists():
        out, i = dest / f'{base} ({i}){ext}', i + 1
    shutil.copy2(src, out)  # copy2 keeps the original modified date
    return {'rel': str(out.relative_to(Path(lib).parent))}


def pick(_):
    folder = getattr(getattr(webview, 'FileDialog', None), 'FOLDER', None) or webview.FOLDER_DIALOG
    r = webview.windows[0].create_file_dialog(folder)
    return {'path': os.path.normpath(r[0]) if r else None}


def load_state(_):
    return json.loads(DATA.read_text('utf-8')) if DATA.exists() else None


def save_state(body):
    tmp = DATA.with_suffix('.tmp')
    tmp.write_text(json.dumps(body, indent=1, ensure_ascii=False), 'utf-8')
    os.replace(tmp, DATA)  # atomic: a crash mid-save never leaves a half-written data file
    return {'ok': True}


def k_weighting(fs):
    """BS.1770 K-weighting (high shelf + high pass) as biquads for any sample rate (same design as pyloudnorm)."""
    import math
    def biquad(kind, G, Q, fc):
        A, w0 = 10 ** (G / 40), 2 * math.pi * fc / fs
        alpha, c = math.sin(w0) / (2 * Q), math.cos(w0)
        if kind == 'shelf':
            sa = 2 * math.sqrt(A) * alpha
            b = [A * ((A + 1) + (A - 1) * c + sa), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - sa)]
            a = [(A + 1) - (A - 1) * c + sa, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - sa]
        else:
            b = [(1 + c) / 2, -(1 + c), (1 + c) / 2]
            a = [1 + alpha, -2 * c, 1 - alpha]
        return [x / a[0] for x in b], [x / a[0] for x in a]
    return biquad('shelf', 4.0, 1 / math.sqrt(2), 1500.0), biquad('hp', 0.0, 0.5, 38.0)


def analyze(body):
    """Loudness (BS.1770: integrated, momentary/short-term max, EBU 3342 loudness range), true peak (4x oversampled),
    sample peak, PLR, L/R correlation and stereo width (whole band and below 150 Hz), format.
    Reads the file in chunks so long files don't fill memory."""
    import math
    import numpy as np
    import soundfile as sf
    from scipy.signal import lfilter, resample_poly, butter, sosfilt
    path = body['path']
    info = sf.info(path)
    fs, ch = info.samplerate, info.channels
    hop = max(1, int(round(fs * 0.1)))  # 100 ms
    (b1, a1), (b2, a2) = k_weighting(fs)
    z1, z2 = np.zeros((2, ch)), np.zeros((2, ch))
    bass = butter(4, 150, 'low', fs=fs, output='sos')
    zb = np.zeros((bass.shape[0], 2, ch))
    ms, st_rows = [], []  # per 100 ms: K-weighted power summed over channels; L*L, R*R, L*R (full band, bass)
    peak = tp = edge = 0.0
    clipped, tail, E = 0, None, 64
    N = 16384  # spectrum frame (~3 Hz resolution at 48 kHz)
    win, psum, frames, sb = np.hanning(N), np.zeros((2, N // 2 + 1)), 0, np.zeros((0, 2))
    for block in sf.blocks(path, blocksize=hop * 50, dtype='float64', always_2d=True):
        a = np.abs(block)
        peak = max(peak, float(a.max(initial=0)))
        clipped += int((a >= 0.9999).sum())
        # true peak: overlap chunks so the zero-padding at chunk edges can't fake or hide overs
        x = block if tail is None else np.vstack([tail, block])
        up = np.abs(resample_poly(x, 4, 1, axis=0))
        start = 0 if tail is None else E * 4
        body_end = max(start, len(up) - E * 4)
        tp = max(tp, float(up[start:body_end].max(initial=0)))
        edge = float(up[body_end:].max(initial=0))  # re-measured with context by the next chunk
        tail = x[-2 * E:]
        y, z1 = lfilter(b1, a1, block, axis=0, zi=z1)
        y, z2 = lfilter(b2, a2, y, axis=0, zi=z2)
        lo, zb = sosfilt(bass, block, axis=0, zi=zb)
        side = (block[:, 0] - block[:, 1]) / 2 if ch >= 2 else np.zeros(len(block))
        sb = np.concatenate([sb, np.c_[block.mean(axis=1), side]])  # average spectra of mid and side
        nf = len(sb) // N
        if nf:
            for i in (0, 1):
                psum[i] += (np.abs(np.fft.rfft(sb[:nf * N, i].reshape(nf, N) * win, axis=1)) ** 2).sum(0)
            frames, sb = frames + nf, sb[nf * N:]
        n = len(block) // hop  # blocks are whole 100 ms hops except the file's last <100 ms, which BS.1770 ignores too
        if not n:
            continue
        ms.extend((y[:n * hop].reshape(n, hop, ch) ** 2).mean(axis=1).sum(axis=1))
        if ch >= 2:
            rows = []
            for sig in (block, lo):
                L, R = sig[:n * hop, 0].reshape(n, hop), sig[:n * hop, 1].reshape(n, hop)
                rows += [(L * L).sum(1), (R * R).sum(1), (L * R).sum(1)]
            st_rows.append(np.array(rows).T)
    tp = max(tp, edge)
    ms = np.array(ms)
    db = lambda v: round(20 * math.log10(v), 2) if v > 0 else None
    lu = lambda p: -0.691 + 10 * np.log10(np.maximum(p, 1e-20))
    r = {'curve': None, 'fr': None, 'lufs': None, 'mMax': None, 'stMax': None, 'lra': None, 'corr': None, 'corrMin': None, 'width': None, 'bassCorr': None}
    if len(ms) >= 4:
        z = np.convolve(ms, np.ones(4) / 4, 'valid')  # 400 ms momentary blocks, 75% overlap
        L = lu(z)
        r['mMax'] = round(float(L.max()), 1)
        g = z[L > -70]
        if len(g):
            rel = -0.691 + 10 * math.log10(g.mean()) - 10
            r['lufs'] = round(-0.691 + 10 * math.log10(z[(L > -70) & (L > rel)].mean()), 1)
    if len(ms) >= 30:
        st = np.convolve(ms, np.ones(30) / 30, 'valid')  # 3 s short-term windows
        S = lu(st)
        r['stMax'] = round(float(S.max()), 1)
        step = max(5, math.ceil(len(S) / 600))  # loudness-over-time curve: at most ~600 points
        r['curve'] = [[round((i + 30) * 0.1, 1), round(float(S[i]), 1) if S[i] > -70 else None] for i in range(0, len(S), step)]
        g = st[S > -70]  # EBU 3342 loudness range: 10th..95th percentile of gated short-term loudness
        if len(g):
            gS = lu(g)
            gS = gS[gS > -0.691 + 10 * math.log10(g.mean()) - 20]
            r['lra'] = round(float(np.percentile(gS, 95) - np.percentile(gS, 10)), 1)
    if st_rows:
        X = np.vstack(st_rows)  # columns: LL RR LR (full), LL RR LR (<150 Hz)
        def corr(LL, RR, LR):
            d = math.sqrt(LL * RR)
            return round(LR / d, 2) if d > 1e-12 else None
        LL, RR, LR = X[:, 0].sum(), X[:, 1].sum(), X[:, 2].sum()
        r['corr'] = corr(LL, RR, LR)
        r['bassCorr'] = corr(*X[:, 3:6].sum(axis=0))
        mid, side = LL + RR + 2 * LR, LL + RR - 2 * LR  # energies of (L+R) and (L-R)
        r['width'] = round(100 * side / (mid + side), 1) if mid + side > 1e-12 else None
        if len(X) >= 30:  # lowest correlation over any 3 s stretch with real signal in it
            w = np.ones(30)
            cl, cr, clr = (np.convolve(X[:, i], w, 'valid') for i in range(3))
            ok = cl * cr > (1e-7 * 30 * hop) ** 2
            if ok.any():
                r['corrMin'] = round(float((clr[ok] / np.sqrt(cl[ok] * cr[ok])).min()), 2)
    if frames:  # frequency response: points every 1/12 octave, each smoothed over 1/3 octave (±1/6)
        freqs, pw = np.fft.rfftfreq(N, 1 / fs), psum / frames
        centers = [20 * 2 ** (i / 12) for i in range(121) if 20 * 2 ** (i / 12) <= min(20000, fs * 0.45)]
        sm = np.zeros((2, len(centers)))
        for j, c in enumerate(centers):
            m = (freqs >= c / 2 ** (1 / 6)) & (freqs < c * 2 ** (1 / 6))
            sm[:, j] = pw[:, m].mean(1) if m.any() else pw[:, np.abs(freqs - c).argmin()]
        st = sm.sum(0)  # (L² + R²) / 2 = M² + S²
        ref = st.mean()  # one reference for all three, so side sits below mid, and versions at different loudness compare
        if ref > 0:
            rel_db = lambda x: [round(10 * math.log10(max(v / ref, 1e-12)), 1) for v in x]
            r['fr'] = {'f': [round(c, 1) for c in centers], 'm': rel_db(sm[0]), 's': rel_db(sm[1]) if ch >= 2 else None, 'st': rel_db(st)}
    sub = {'PCM_16': '16-bit', 'PCM_24': '24-bit', 'PCM_32': '32-bit', 'PCM_U8': '8-bit', 'PCM_S8': '8-bit',
           'FLOAT': '32-bit float', 'DOUBLE': '64-bit float', 'MPEG_LAYER_III': 'MP3', 'VORBIS': 'Vorbis'}
    tpdb = db(tp)
    r.update({'dur': round(info.frames / fs, 2), 'sr': fs, 'ch': ch, 'bits': sub.get(info.subtype, info.subtype),
              'tp': tpdb, 'peak': db(peak), 'clip': clipped, 'size': os.path.getsize(path),
              'plr': round(tpdb - r['lufs'], 1) if tpdb is not None and r['lufs'] is not None else None, 'v': 4})
    return {k: float(v) if isinstance(v, np.floating) else v for k, v in r.items()}


# ---------- local server: serves the app page and streams versions for A/B playback (with seeking) ----------
import secrets, threading
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs, quote

TOKEN = secrets.token_urlsafe(16)  # random per run, so nothing else on the PC can guess the URLs
PLAYABLE = set()  # only files the app asked to play are served
TYPES = {'.wav': 'audio/wav', '.flac': 'audio/flac', '.mp3': 'audio/mpeg', '.ogg': 'audio/ogg', '.m4a': 'audio/mp4', '.aif': 'audio/aiff', '.aiff': 'audio/aiff'}


class Media(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        u = urlparse(self.path)
        if u.path == f'/{TOKEN}/':  # the app page itself, so page and audio share one origin
            page = PAGE.read_bytes()
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', str(len(page)))
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
            return self.wfile.write(page)
        path = parse_qs(u.query).get('p', [None])[0]
        if u.path != f'/{TOKEN}/audio' or path not in PLAYABLE or not os.path.isfile(path):
            return self.send_error(404)
        size = os.path.getsize(path)
        start, end = 0, size - 1
        m = re.match(r'bytes=(\d*)-(\d*)$', self.headers.get('Range') or '')
        if m and (m.group(1) or m.group(2)):
            if m.group(1):
                start, end = int(m.group(1)), int(m.group(2)) if m.group(2) else size - 1
            else:
                start = max(0, size - int(m.group(2)))
            end = min(end, size - 1)
            if start > end:
                self.send_response(416)
                self.send_header('Content-Range', f'bytes */{size}')
                return self.end_headers()
            self.send_response(206)
            self.send_header('Content-Range', f'bytes {start}-{end}/{size}')
        else:
            self.send_response(200)
        self.send_header('Content-Type', TYPES.get(os.path.splitext(path)[1].lower(), 'application/octet-stream'))
        self.send_header('Accept-Ranges', 'bytes')
        self.send_header('Content-Length', str(end - start + 1))
        self.end_headers()
        with open(path, 'rb') as f:
            f.seek(start)
            left = end - start + 1
            while left > 0:
                chunk = f.read(min(1 << 20, left))
                if not chunk:
                    break
                try:
                    self.wfile.write(chunk)
                except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                    return
                left -= len(chunk)


MEDIA = ThreadingHTTPServer(('127.0.0.1', 0), Media)
MEDIA.daemon_threads = True


def page_url():
    return f'http://127.0.0.1:{MEDIA.server_port}/{TOKEN}/'


def play(body):
    path = body['path']
    if not (os.path.isfile(path) and AUDIO.search(path)):
        raise ValueError('file not found')
    PLAYABLE.add(path)
    return {'url': f'/{TOKEN}/audio?p={quote(path)}'}


# ---------- tray, notifications, start with Windows ----------
STATE = {'visible': True, 'quitting': False, 'icon': None, 'told_tray': False}
RUN_KEY = r'Software\Microsoft\Windows\CurrentVersion\Run'


def launch_command():
    if FROZEN:
        return f'"{sys.executable}" --tray'
    pyw = Path(sys.executable).with_name('pythonw.exe')
    return f'"{pyw if pyw.exists() else sys.executable}" "{Path(__file__).resolve()}" --tray'


def autostart_enabled():
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as k:
            return winreg.QueryValueEx(k, 'MasterList')[0] == launch_command()
    except OSError:
        return False


def toggle_autostart(*_):
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as k:
        if autostart_enabled():
            winreg.DeleteValue(k, 'MasterList')
        else:
            winreg.SetValueEx(k, 'MasterList', 0, winreg.REG_SZ, launch_command())


def show_window(*_):
    w = webview.windows[0]
    w.show()
    w.restore()
    STATE['visible'] = True


def hide_window():
    webview.windows[0].hide()
    STATE['visible'] = False


def notify(body):
    """Windows notification, only while the window is hidden (in the window you see the in-app message)."""
    if not STATE['visible'] and STATE['icon']:
        STATE['icon'].notify(str(body.get('body', '')), str(body.get('title', 'MasterList')))
    return {'ok': True}


def quit_app(*_):
    STATE['quitting'] = True
    if STATE['icon']:
        STATE['icon'].stop()
    webview.windows[0].destroy()


def on_closing():
    if STATE['quitting']:
        return True
    hide_window()  # the X button keeps MasterList watching in the tray
    if not STATE['told_tray']:
        STATE['told_tray'] = True
        notify({'title': 'MasterList is still watching', 'body': 'It keeps running in the tray. Right-click the icon to quit.'})
    return False


# The logo, traced from Luka's sketch on a 64-unit grid: a purple L, and over it a green zigzag "3"
# (an M on its side) with a thin dark gap where it crosses the L. The title bar draws the same points as SVG.
LOGO_L = [(32.5, 13), (29, 53), (46, 54)]
LOGO_M3 = [(17, 28.5), (32.6, 27.2), (28.6, 38.6), (43, 37.6), (37, 48.2)]


def _stroke_outline(pts, w):
    """A stroked polyline as one polygon, with mitred joins and square caps (crisp, like the SVG)."""
    import math
    h = w / 2
    d = [(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])]
    d = [(x / math.hypot(x, y), y / math.hypot(x, y)) for x, y in d]
    n = [(-y, x) for x, y in d]
    left, right = [], []
    for i, p in enumerate(pts):
        if i in (0, len(pts) - 1):
            e = d[0] if i == 0 else d[-1]
            sgn = -1 if i == 0 else 1
            q, m, s = (p[0] + sgn * e[0] * h, p[1] + sgn * e[1] * h), (n[0] if i == 0 else n[-1]), h
        else:
            a, b = n[i - 1], n[i]
            m = (a[0] + b[0], a[1] + b[1])
            ln = math.hypot(*m)
            m = (m[0] / ln, m[1] / ln)
            q, s = p, h / (m[0] * a[0] + m[1] * a[1])
        left.append((q[0] + m[0] * s, q[1] + m[1] * s))
        right.append((q[0] - m[0] * s, q[1] - m[1] * s))
    return left + right[::-1]


def tray_image(size=64):
    from PIL import Image, ImageDraw
    ss = 8  # drawn 8x larger, then scaled down, for smooth edges
    k = size * ss / 64
    P = lambda pts: [(x * k, y * k) for x, y in pts]
    img = Image.new('RGBA', (size * ss,) * 2, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    tile = (20, 21, 38)
    d.rounded_rectangle(P([(2, 2), (62, 62)]), 13 * k, fill=tile, outline=(52, 60, 84), width=round(2 * k))
    d.polygon(P(_stroke_outline(LOGO_L, 4.8)), fill=(167, 139, 250))
    d.polygon(P(_stroke_outline(LOGO_M3, 7.5)), fill=tile)
    d.polygon(P(_stroke_outline(LOGO_M3, 4.8)), fill=(63, 227, 106))
    return img.resize((size, size), Image.LANCZOS)


def start_tray():
    import pystray
    menu = pystray.Menu(
        pystray.MenuItem('Open MasterList', show_window, default=True),
        pystray.MenuItem('Start with Windows', toggle_autostart, checked=lambda _: autostart_enabled()),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem('Quit MasterList', quit_app))
    STATE['icon'] = pystray.Icon('MasterList', tray_image(), 'MasterList', menu)
    STATE['icon'].run_detached()


# ---------- client report ----------
def save_report(body):
    save = getattr(getattr(webview, 'FileDialog', None), 'SAVE', None) or webview.SAVE_DIALOG
    r = webview.windows[0].create_file_dialog(save, save_filename=safe(body.get('name') or 'report') + '.html',
                                              file_types=('Web page (*.html)',))
    if not r:
        return {'path': None}
    path = r if isinstance(r, str) else r[0]
    Path(path).write_text(body['html'], 'utf-8')
    os.startfile(path)  # opens in the default browser, ready to print or save as PDF
    return {'path': path}


class Api:
    """Called from the page as window.pywebview.api.<name>(body)."""
    def scan(self, body): return scan(body)
    def copy(self, body): return copy(body)
    def pick(self, body): return pick(body)
    def load(self, body): return load_state(body)
    def save(self, body): return save_state(body)
    def analyze(self, body): return analyze(body)
    def play(self, body): return play(body)
    def notify(self, body): return notify(body)
    def saveReport(self, body): return save_report(body)


def single_instance():
    """Returns False if MasterList already runs; then it asks that copy to show its window instead."""
    if os.name != 'nt':
        return True
    import ctypes
    from ctypes import wintypes
    k = ctypes.windll.kernel32
    k.CreateEventW.restype = k.OpenEventW.restype = wintypes.HANDLE
    ev = k.OpenEventW(0x0002, False, 'MasterList-show')  # EVENT_MODIFY_STATE
    if ev:
        k.SetEvent(ev)
        return False
    single_instance.ev = ev = k.CreateEventW(None, False, False, 'MasterList-show')

    def wait():
        while True:
            k.WaitForSingleObject(wintypes.HANDLE(ev), 0xFFFFFFFF)
            show_window()
    threading.Thread(target=wait, daemon=True).start()
    return True


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '--check-audio':  # diagnostic: MasterList.exe --check-audio file.wav
        try:
            result = analyze({'path': sys.argv[2]})
        except Exception as e:
            result = {'error': repr(e)}
        (APP_DIR / 'masterlist-check.json').write_text(json.dumps(result, indent=1), 'utf-8')
        sys.exit()
    if not single_instance():
        sys.exit()
    threading.Thread(target=MEDIA.serve_forever, daemon=True).start()
    tray = '--tray' in sys.argv  # started with Windows: stay in the tray
    window = webview.create_window('MasterList', url=page_url(), js_api=Api(), hidden=tray,
                                   width=1300, height=860, min_size=(760, 520), background_color='#121316')
    STATE['visible'] = not tray
    window.events.closing += on_closing
    start_tray()
    webview.start()
