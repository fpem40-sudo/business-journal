#!/usr/bin/env python3
"""Claude 앱(../index.html)을 구글 로그인 웹앱(dist/index.html)으로 바꿔 만든다.

화면과 기능은 ../index.html 하나만 고치고, 이 스크립트를 다시 돌리면 웹앱에도 반영된다.
  python3 build.py
"""
import pathlib, re, shutil

HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE / 'app-source.html' if (HERE / 'app-source.html').exists() else HERE.parent / 'index.html'
DIST = HERE.parent if (HERE / 'app-source.html').exists() else HERE / 'dist'

s = SRC.read_text(encoding='utf-8')


def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        raise SystemExit(f'찾는 부분이 {n}번 나와요 (기대 {count}번): {old[:80]!r}')
    s = s.replace(old, new)


# ---------- head: 앱 설치 정보 ----------
s = re.sub(r'<meta name="claude:search"[^>]*>\n', '', s)
rep('<title>Business Journal</title>', '''<title>Business Journal</title>
<meta name="description" content="H그룹 사업자를 위한 개인 사업 다이어리">
<meta name="theme-color" content="#e7ddcc">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icon-192.png">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="H Journal">
<meta name="apple-mobile-web-app-status-bar-style" content="default">''')

# ---------- 로그인 화면 스타일 ----------
rep('</style>\n</head>', '''#login{position:fixed;inset:0;z-index:60;background:var(--bg);display:grid;place-items:center;padding:24px;overflow:auto}
#login[hidden]{display:none}
.lg{width:100%;max-width:360px;text-align:center}
.lg .lgicon{width:88px;height:88px;border-radius:20px;display:block;margin:0 auto 22px;border:1px solid var(--line)}
.lg .hg2{color:color-mix(in srgb,var(--muted) 60%,var(--ink));font-style:italic;font-size:14px;letter-spacing:.02em;line-height:1.15;margin:0 0 3px}
.lg h1{font-family:'Montserrat','나눔스퀘어','NanumSquare',sans-serif;font-size:28px;font-weight:800;line-height:1.15;margin:0 0 28px;letter-spacing:-.01em}
.lg p{color:var(--muted);font-size:14px;line-height:1.6;margin:0 0 24px}
.gbtn{width:100%;display:flex;align-items:center;justify-content:center;gap:10px;min-height:50px;border-radius:6px;border:1px solid var(--line);background:var(--card);font:inherit;font-size:15px;font-weight:700;color:var(--ink);cursor:pointer}
.gbtn svg{width:20px;height:20px}
.gbtn:disabled{opacity:.6}
.lgerr{margin-top:16px;padding:12px 14px;border-radius:6px;background:var(--accs);font-size:14px;text-align:left;line-height:1.55}
.lgerr[hidden]{display:none}
.acct{display:flex;align-items:center;gap:10px}
.acct b{display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.acctl{margin:18px 2px 6px;font-size:13px;color:var(--muted)}
.acctc{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px 14px}
.acctc .grow{min-width:0}.acctc small{display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
</style>
</head>''')

rep('<div id="banner" hidden></div>', '''<div id="login" hidden><div class="lg">
<p class="hg2">H Group official</p><h1>Business Journal</h1>
<p>데일리 체크, 일정, 고객 관리, 본깨적을<br>내 구글 계정에 안전하게 쌓아 가세요.<br>내 기록은 나만 볼 수 있어요.</p>
<button class="gbtn" id="gLogin" type="button"><svg viewBox="0 0 48 48" aria-hidden="true"><path fill="#FFC107" d="M43.6 20.5H42V20H24v8h11.3C33.7 32.7 29.2 36 24 36c-6.6 0-12-5.4-12-12s5.4-12 12-12c3.1 0 5.8 1.2 7.9 3l5.7-5.7C34 6.1 29.3 4 24 4 12.9 4 4 12.9 4 24s8.9 20 20 20 20-8.9 20-20c0-1.3-.1-2.4-.4-3.5z"/><path fill="#FF3D00" d="M6.3 14.7l6.6 4.8C14.7 15.1 19 12 24 12c3.1 0 5.8 1.2 7.9 3l5.7-5.7C34 6.1 29.3 4 24 4 16.3 4 9.7 8.3 6.3 14.7z"/><path fill="#4CAF50" d="M24 44c5.2 0 9.9-2 13.4-5.2l-6.2-5.2C29.2 35.1 26.7 36 24 36c-5.2 0-9.6-3.3-11.3-8l-6.5 5C9.5 39.6 16.2 44 24 44z"/><path fill="#1976D2" d="M43.6 20.5H42V20H24v8h11.3c-.8 2.2-2.2 4.2-4.1 5.6l6.2 5.2C37 39.2 44 34 44 24c0-1.3-.1-2.4-.4-3.5z"/></svg>Google 계정으로 시작하기</button>
<div class="lgerr" id="lgErr" hidden></div>
</div></div>
<div id="banner" hidden></div>''')

# ---------- 저장소: Claude → Firebase ----------
old_boot = s[s.index('async function boot(){'):s.index('/* ---------- ui helpers ---------- */')]
new_boot = r'''let fbUser=null,unsubs=[];
const inApp=()=>/KAKAOTALK|Instagram|FBAN|FBAV|NAVER|Line\//i.test(navigator.userAgent);
function lgErr(t){const e=$('#lgErr');e.innerHTML=t;e.hidden=!t}
function showLogin(){
  $('#login').hidden=false;
  if(/KAKAOTALK/i.test(navigator.userAgent)){location.href='kakaotalk://web/openExternal?url='+encodeURIComponent(location.href)}
  if(inApp())lgErr('지금 열린 앱 안의 브라우저에서는 구글 로그인이 막혀 있어요.<br>화면의 <b>⋮</b> 또는 <b>공유</b> 메뉴에서 <b>다른 브라우저로 열기</b>(사파리·크롬)를 눌러 주세요.');
}
function resetData(){
  unsubs.forEach(f=>{try{f()}catch(e){}});unsubs=[];
  for(const k in timers){clearTimeout(timers[k].t);delete timers[k]}
  for(const k in overlay)delete overlay[k];
  S.settings=null;COLS.forEach(c=>S[c]={});loaded.clear();ready=false;
}
async function gLogin(){
  const b=$('#gLogin');b.disabled=true;lgErr('');
  const pv=new firebase.auth.GoogleAuthProvider();pv.setCustomParameters({prompt:'select_account'});
  const same=location.hostname===(window.FB_CONFIG||{}).authDomain;
  const mobile=/iPhone|iPad|iPod|Android/i.test(navigator.userAgent)||matchMedia('(display-mode: standalone)').matches||navigator.standalone;
  if(same&&mobile){try{await firebase.auth().signInWithRedirect(pv);return}catch(e){console.error(e);b.disabled=false}}
  try{await firebase.auth().signInWithPopup(pv)}
  catch(e){
    const c=e&&e.code||'';
    if(c==='auth/popup-blocked'||c==='auth/operation-not-supported-in-this-environment'){try{await firebase.auth().signInWithRedirect(pv);return}catch(e2){console.error(e2)}}
    if(c!=='auth/popup-closed-by-user'&&c!=='auth/cancelled-popup-request')lgErr(c==='auth/network-request-failed'?'인터넷 연결을 확인하고 다시 눌러 주세요.':c==='auth/unauthorized-domain'?'이 주소는 아직 로그인이 허용되지 않았어요. 관리자에게 알려 주세요.':'로그인하지 못했어요. 다시 눌러 주세요. ('+esc(c||'unknown')+')');
    console.error(e);
  }finally{b.disabled=false}
}
async function logout(){
  if(!await ask('로그아웃할까요? 기록은 계정에 그대로 남아 있어요.','로그아웃'))return;
  flushAll();
  closeModal();
  try{await Promise.race([firebase.firestore().waitForPendingWrites(),new Promise(r=>setTimeout(r,4000))])}catch(e){}
  await firebase.auth().signOut();
}
async function boot(){
  render();
  $('#gLogin').addEventListener('click',gLogin);
  const C=window.FB_CONFIG;
  if(!window.firebase||!C||!C.apiKey){$('#login').hidden=false;lgErr('앱 설정(firebase-config.js)이 아직 비어 있어요. 관리자에게 알려 주세요.');$('#gLogin').disabled=true;return}
  firebase.initializeApp(C);
  const fs=firebase.firestore(),au=firebase.auth();
  fs.settings({ignoreUndefinedProperties:true,merge:true});
  if(window.FB_EMULATOR){fs.useEmulator('127.0.0.1',8080);au.useEmulator('http://127.0.0.1:9099',{disableWarnings:true})}
  try{await fs.enablePersistence({synchronizeTabs:true})}catch(e){}
  au.getRedirectResult().catch(e=>{console.error(e);lgErr('로그인하지 못했어요. 다시 눌러 주세요.')});
  au.onAuthStateChanged(u=>{
    if(fbUser&&(!u||u.uid!==fbUser.uid))resetData();
    fbUser=u;
    if(!u){mode='loading';main.innerHTML='';showLogin();return}
    $('#login').hidden=true;lgErr('');
    db=fs;base='data/users/'+u.uid;mode='db';
    if(!unsubs.length){render();subscribe()}
  });
}

'''
s = s.replace(old_boot, new_boot)

# subscribe: 구독 해제 함수 보관
rep("db.collection(base+'/lists/'+col).onSnapshot(", "unsubs.push(db.collection(base+'/lists/'+col).onSnapshot(")
rep("banner('일부 기록을 불러오지 못했어요. 잠시 뒤 다시 열어 주세요.');refresh()});", "banner('일부 기록을 불러오지 못했어요. 잠시 뒤 다시 열어 주세요.');refresh()}));")
rep("db.doc(base+'/settings').onSnapshot(", "unsubs.push(db.doc(base+'/settings').onSnapshot(")
rep("loaded.add('settings');refresh()},err=>{console.error(err);loaded.add('settings');refresh()});", "loaded.add('settings');refresh()},err=>{console.error(err);loaded.add('settings');refresh()}));")

# 기기 저장(local) 대신 쓰는 경우는 없음: 안내 문구만 바꿔 둔다
rep("banner('Claude 계정 저장소에 연결하지 못해서, 지금은 이 기기에만 임시로 저장돼요. claude.ai에 로그인한 상태로 다시 열어 주세요.');",
    "banner('저장소에 연결하지 못해서, 지금은 이 기기에만 임시로 저장돼요. 인터넷 연결을 확인하고 다시 열어 주세요.');")

# 설정: 백업 안내 + 계정
rep("'모든 기록은 Claude 계정에 저장돼요. 로그아웃했다가 다시 들어와도, 다른 기기에서 열어도 그대로 있어요.'",
    "'모든 기록은 내 구글 계정에 저장돼요. 로그아웃했다가 다시 들어와도, 다른 기기에서 열어도 그대로 있어요. 내 기록은 나만 볼 수 있어요.'")
rep('<!--ACCT-->', '''${fbUser?`<p class="acctl">로그인된 계정</p><div class="acct acctc"><div class="grow"><b>${esc(fbUser.displayName||'')}</b><small class="meta">${esc(fbUser.email||'')}</small></div><button class="btn o sm" data-act="logout">로그아웃</button></div>`:''}''')
rep(' bkLoad:async()=>{', ' logout:()=>logout(),\n bkLoad:async()=>{')

# ---------- Firebase SDK ----------
rep('<script>\n{', '''<script src="vendor/firebase-app-compat.js"></script>
<script src="vendor/firebase-auth-compat.js"></script>
<script src="vendor/firebase-firestore-compat.js"></script>
<script src="firebase-config.js"></script>
<script>if(window.FB_CONFIG&&FB_CONFIG.authDomain&&location.protocol==='https:'&&location.hostname!==FB_CONFIG.authDomain)location.replace('https://'+FB_CONFIG.authDomain+'/'+location.search+location.hash)</script>
<script>
{''')

rep('boot();\n}\n</script>', '''boot();
if('serviceWorker' in navigator&&location.protocol==='https:')navigator.serviceWorker.register('sw.js').catch(()=>{});
}
</script>''')

# ---------- 새 버전 알림 ----------
import hashlib
VER = hashlib.sha1(s.encode('utf-8')).hexdigest()[:10]
rep('</style>\n</head>', '''#upd{position:fixed;left:50%;transform:translateX(-50%);bottom:calc(84px + env(safe-area-inset-bottom));z-index:70;background:var(--ink);color:var(--card);border:0;border-radius:999px;padding:12px 20px;font:inherit;font-size:14px;font-weight:700;white-space:nowrap;cursor:pointer}
#upd[hidden]{display:none}
</style>
</head>''')
rep('<div id="toast"', '<button id="upd" hidden onclick="location.reload()">새 버전이 있어요 · 눌러서 새로고침</button>\n<div id="toast"')
rep("navigator.serviceWorker.register('sw.js').catch(()=>{});", f"""navigator.serviceWorker.register('sw.js').catch(()=>{{}});
if(location.protocol==='https:'){{const BJ_VER='{VER}';const chk=()=>fetch('version.json?t='+Date.now(),{{cache:'no-store'}}).then(r=>r.json()).then(o=>{{if(o&&o.v&&o.v!==BJ_VER)document.getElementById('upd').hidden=false}}).catch(()=>{{}});
setTimeout(chk,5000);setInterval(chk,30*60*1000);document.addEventListener('visibilitychange',()=>{{if(!document.hidden)chk()}})}}""")

# 웹앱에는 Claude 앱 전용 파일 저장 기능이 없으므로 그 부분을 뺀다
import re as _re
s, _n = _re.subn(r"   if\(window\.claude&&typeof window\.claude\.use==='function'\)\{.*?\n(?=   let file=null;)", "", s, flags=_re.S)
assert _n == 1, 'downloads block not found'
assert 'claude' not in s.lower(), [m.start() for m in re.finditer('claude', s, re.I)][:5]

DIST.mkdir(exist_ok=True)
(DIST / 'index.html').write_text(s, encoding='utf-8')
(DIST / 'version.json').write_text('{"v":"%s"}\n' % VER, encoding='utf-8')
for f in (HERE / 'static').iterdir():
    if f.is_dir():
        shutil.copytree(f, DIST / f.name, dirs_exist_ok=True)
    else:
        shutil.copy2(f, DIST / f.name)
print('dist/index.html', len(s), 'bytes')
