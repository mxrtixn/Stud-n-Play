'use client';

import React, {useEffect, useRef, useState, useCallback} from 'react';
import {
  ArrowLeft, ArrowRight, Award, BookOpen, BrainCircuit, Check, CheckCheck, CheckCircle2,
  ChevronDown, ChevronRight, Circle, Clock3, Compass, Flame, GraduationCap,
  Globe2, Headphones, HelpCircle, Home, Info, Layers3, Lightbulb, Loader2,
  LockKeyhole, LogOut, Menu, MessageCircle, Mic, MicOff, Play, RotateCcw,
  Search, Send, Settings2, ShieldCheck, Sparkles, Star, Target, Trophy, Users,
  Volume2, VolumeX, WandSparkles, X, Zap
} from 'lucide-react';
import {
  api, post, initials, prettyXp, type Mode, type Screen, type Room,
  type Me, type Session, type LeaderboardData, type AdminConfig, type Features, type AdminOverview, type ReviewQuestion
} from '@/lib/api';

const BRAND = 'Stud’n Play';
const modeData: Record<Mode, {name: string; subtitle: string; detail: string; emoji: string; xp: string}> = {
  vocabulary: {name: 'Word Quest', subtitle: 'Build a correct sentence', detail: 'Arrange generated word tiles into meaningful English.', emoji: '🧩', xp: '70+ XP'},
  adventure: {name: 'Free Adventure', subtitle: 'Your choices matter', detail: 'Answer naturally and solve realistic situations.', emoji: '✨', xp: '110+ XP'},
  voice: {name: 'Voice Challenge', subtitle: 'Speak with confidence', detail: 'Answer aloud through your microphone.', emoji: '🎙️', xp: '155+ XP'}
};
const defaultStats = {xp: 0, weekly_xp: 0, rooms_completed: 0, words_learned: 0, rankings: {class: null, school: null, national: null}};
const countries = ['Morocco','France','Algeria','Tunisia','United States','United Kingdom','Canada','Spain','Germany','Other'];

function Logo({small = false}: {small?: boolean}) {
  return <div className={'brand ' + (small ? 'brand-small' : '')}>
    <img className="stud-logo" src="/assets/stud-logo.png" alt=""/><span className="brand-word">Stud’n <span>Play</span><b>.</b></span>
  </div>;
}
function Avatar({name, size = ''}: {name: string; size?: string}) {
  return <div className={'avatar ' + size}>{initials(name || 'Student')}</div>;
}
function Spinner({label = 'Loading...'}: {label?: string}) {
  return <div className="loading-screen"><div className="pulse-ring"><Sparkles size={25}/></div><div>{label}</div></div>;
}
function Difficulty({value}: {value: string}) {
  const level = value.startsWith('A') ? 'easy' : value.startsWith('B') ? 'medium' : 'advanced';
  return <span className={'difficulty difficulty-' + level}>{value} · {level === 'easy' ? 'Beginner' : level === 'medium' ? 'Intermediate' : 'Advanced'}</span>;
}
function Toast({text, onClose}: {text: string; onClose: () => void}) {
  useEffect(() => {const t = setTimeout(onClose, 6000); return () => clearTimeout(t);},[text,onClose]);
  return <div className="toast"><Info size={18}/><span>{text}</span><button onClick={onClose} aria-label="Dismiss"><X size={16}/></button></div>;
}

function AuthPage({onSuccess}: {onSuccess: () => Promise<void>}) {
  const [tab, setTab] = useState<'login' | 'signup'>('signup');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [form, setForm] = useState({name:'',email:'',password:'',country:'Morocco',institution:'',major:'',class_code:''});
  const update = (key: string, value: string) => setForm(prev => ({...prev, [key]: value}));
  async function submit(e: React.FormEvent) {
    e.preventDefault(); setBusy(true); setError('');
    try {
      await post(tab === 'login' ? '/auth/login' : '/auth/signup', tab === 'login' ? {email:form.email,password:form.password} : form);
      await onSuccess();
    } catch(err) {setError((err as Error).message);}
    finally {setBusy(false);}
  }
  return <main className="auth-layout">
    <div className="auth-left">
      <div className="auth-top"><Logo/><span className="auth-top-tag"><span className="status-dot"/> Your adventure starts here</span></div>
      <div className="auth-story">
        <span className="eyebrow"><Sparkles size={15}/> THE FUTURE OF LEARNING ENGLISH</span>
        <h1>Don&apos;t just learn English.<br/><em>Live it.</em></h1>
        <p>Real-life adventures. Real conversations. A whole new way to grow your confidence — one room at a time.</p>
        <div className="auth-highlights">
          <div><div className="highlight-icon purple"><MessageCircle size={20}/></div><span><strong>Real conversations</strong><small>Stories that adapt to your choices</small></span></div>
          <div><div className="highlight-icon orange"><Mic size={20}/></div><span><strong>Speak it out loud</strong><small>Voice-based challenges</small></span></div>
          <div><div className="highlight-icon green"><Trophy size={20}/></div><span><strong>Rise on the leaderboard</strong><small>Compete with your campus</small></span></div>
        </div>
      </div>
      <div className="auth-card-preview">
        <span className="preview-float p-f1">✈️</span><span className="preview-float p-f2">☕</span><span className="preview-float p-f3">🎓</span>
        <div className="preview-badge"><span className="live-dot"/> LIVE SCENARIO</div>
        <strong>Lost at the Airport</strong><p>“Excuse me, I think I&apos;ve lost my luggage...”</p>
        <div className="preview-bottom"><span><Zap size={15}/> +120 XP</span><span>REAL-LIFE PRACTICE <ChevronRight size={15}/></span></div>
      </div>
      <div className="auth-foot">© 2026 Stud’n Play · Learn by living it.</div>
    </div>
    <div className="auth-right">
      <div className="auth-form-wrap">
        <div className="form-top-icon"><WandSparkles size={24}/></div>
        <h2>{tab === 'signup' ? 'Your next chapter starts here.' : 'Welcome back, explorer.'}</h2>
        <p>{tab === 'signup' ? 'Join the adventure and start speaking with confidence.' : 'Pick up where you left off and keep your streak going.'}</p>
        <div className="auth-tabs"><button className={tab === 'signup' ? 'selected' : ''} onClick={() => {setTab('signup');setError('');}}>Create account</button><button className={tab === 'login' ? 'selected' : ''} onClick={() => {setTab('login');setError('');}}>Sign in</button></div>
        <form onSubmit={submit} className="auth-form">
          {tab === 'signup' && <div className="field"><label>Your name</label><input value={form.name} onChange={e => update('name',e.target.value)} placeholder="Alex Morgan" autoComplete="name" minLength={2} maxLength={70} required/></div>}
          <div className="field"><label>{tab === 'login' ? 'Email or admin username' : 'Email address'}</label><input type={tab === 'login' ? 'text' : 'email'} value={form.email} onChange={e => update('email',e.target.value)} placeholder={tab === 'login' ? 'student@email.com or Hamza' : 'you@university.edu'} autoComplete="username" required/></div>
          <div className="field"><label>Password</label><input type="password" value={form.password} onChange={e => update('password',e.target.value)} placeholder={tab === 'signup' ? '8 characters minimum' : 'Enter your password'} autoComplete={tab === 'signup' ? 'new-password' : 'current-password'} minLength={8} required/></div>
          {tab === 'signup' && <>
            <div className="field"><label>Country</label><div className="select-wrap"><select value={form.country} onChange={e => update('country',e.target.value)}>{countries.map(c => <option key={c}>{c}</option>)}</select><ChevronDown size={16}/></div></div>
            <div className="field"><label>University or school</label><input value={form.institution} onChange={e => update('institution',e.target.value)} placeholder="e.g. ESTBM, ENSIAS, EMI" list="school-codes" required/><datalist id="school-codes"><option value="ESTBM"/><option value="ENSIAS"/><option value="EMI"/></datalist><small>Use the same institution abbreviation as your classmates, e.g. ESTBM, ENSIAS or EMI.</small></div>
            <div className="two-fields"><div className="field"><label>Major / program</label><input value={form.major} onChange={e => update('major',e.target.value)} placeholder="e.g. IDIA, GL, GI" list="major-codes" required/><datalist id="major-codes"><option value="IDIA"/><option value="GL"/><option value="GI"/></datalist></div><div className="field"><label>Class code <i>optional</i></label><input value={form.class_code} onChange={e => update('class_code',e.target.value)} placeholder="CS-2026" maxLength={40}/></div></div>
            <div className="form-note"><ShieldCheck size={17}/><span>School information is self-reported in this prototype. Official verification is not yet implemented.</span></div>
          </>}
          {error && <div className="error-box"><Info size={16}/>{error}</div>}
          <button className="primary-btn auth-submit" disabled={busy}>{busy ? <><Loader2 className="spin" size={18}/> Working...</> : <>{tab === 'signup' ? 'Start my adventure' : 'Sign in to Stud’n Play'}<ArrowRight size={18}/></>}</button>
        </form>
        <p className="auth-small">Built for students who want to use English in the real world.</p>
      </div>
    </div>
  </main>;
}

function RoomCard({room, onOpen}: {room: Room; onOpen: () => void}) {
  return <button className={'room-card theme-' + room.color} onClick={onOpen}>
    <div className="room-visual"><div className="ambient-glow"/><div className="visual-grid"/><span className="visual-emoji">{room.icon}</span><span className="room-category">{modeData[room.mode].emoji} {modeData[room.mode].name}</span></div>
    <div className="room-card-content"><div className="room-card-title"><h3>{room.title}</h3><ArrowRight size={18}/></div><p>{room.description}</p>
      <div className="room-metadata"><Difficulty value={room.difficulty}/><span><Clock3 size={14}/>{room.minutes} min</span></div>
    </div>
  </button>;
}

function StatCard({label, value, icon, detail, tone}: {label: string; value: string | number; icon: React.ReactNode; detail: string; tone: string}) {
  return <div className="stat-card"><div className={'stat-icon ' + tone}>{icon}</div><span className="stat-label">{label}</span><strong>{value}</strong><small>{detail}</small></div>;
}

function SideNav({screen, navigate, me, onLogout, mobileOpen, closeMobile}: {screen:Screen; navigate:(s:Screen)=>void;me:Me;onLogout:()=>void;mobileOpen:boolean;closeMobile:()=>void}) {
  const groups = [
    {heading:'DISCOVER', items:[{key:'dashboard' as Screen,label:'Dashboard',icon:Home},{key:'rooms' as Screen,label:'Explore rooms',icon:Compass},{key:'leaderboard' as Screen,label:'Leaderboards',icon:Trophy}]},
    {heading:'YOUR LEARNING',items:[{key:'vocabulary' as Screen,label:'My vocabulary',icon:BookOpen},{key:'settings' as Screen,label:'My profile',icon:Settings2}]},
    ...(me.user.role==='admin' ? [{heading:'ADMINISTRATION',items:[{key:'admin' as Screen,label:'Admin center',icon:ShieldCheck}]}] : [])
  ];
  return <><div className={'mobile-scrim ' + (mobileOpen ? 'visible' : '')} onClick={closeMobile}/><aside className={'sidebar ' + (mobileOpen ? 'mobile-open' : '')}>
    <div className="sidebar-head"><Logo/><button className="mobile-close icon-button" onClick={closeMobile}><X size={19}/></button></div>
    <div className="sidebar-nav">{groups.map(group => <div key={group.heading} className="nav-group"><span className="nav-heading">{group.heading}</span>{group.items.map(item => <button key={item.key} className={'nav-item ' + (screen === item.key || (item.key === 'rooms' && ['details','play'].includes(screen)) ? 'active' : '')} onClick={()=> {navigate(item.key);closeMobile();}}><item.icon size={19}/>{item.label}{item.key === 'rooms' && <span className="nav-pill">NEW</span>}</button>)}</div>)}</div>
    <div className="sidebar-bottom"><div className="sidebar-motivation"><span className="motivation-icon">✦</span><strong>Small steps, big progress.</strong><p>Every conversation makes you more confident.</p></div><div className="sidebar-account"><Avatar name={me.user.name}/><div><strong>{me.user.name}</strong><small>{me.user.major}</small></div><button title="Log out" className="icon-button" onClick={onLogout}><LogOut size={18}/></button></div></div>
  </aside></>;
}

export default function Page() {
  const [me, setMe] = useState<Me | null>(null);
  const [loading, setLoading] = useState(true);
  const [rooms, setRooms] = useState<Room[]>([]);
  const [features, setFeatures] = useState<Features | null>(null);
  const [adminConfig, setAdminConfig] = useState<AdminConfig | null>(null);
  const [adminOverview, setAdminOverview] = useState<AdminOverview | null>(null);
  const [adminBusy, setAdminBusy] = useState(false);
  const [adminPass, setAdminPass] = useState({current:'', next:'', confirmation:''});
  const [screen, setScreen] = useState<Screen>('dashboard');
  const [mobileOpen, setMobileOpen] = useState(false);
  const [toast, setToast] = useState('');
  const [search, setSearch] = useState('');
  const [filter, setFilter] = useState('All rooms');
  const [chosenRoom, setChosenRoom] = useState<Room | null>(null);
  const [chosenTiles, setChosenTiles] = useState<string[]>([]);
  const [speechReady, setSpeechReady] = useState(false);
  const [voiceProof,setVoiceProof]=useState('');
  const [style,setStyle]=useState<'ranked'|'practice'>('ranked');
  const [reviewQuestion,setReviewQuestion]=useState<ReviewQuestion|null>(null);
  const [reviewResult,setReviewResult]=useState<{correct:boolean;definition:string;level:number}|null>(null);
  const [reviewBusy,setReviewBusy]=useState(false);
  const [levelFilter,setLevelFilter]=useState('All levels');
  const [answerCorrect, setAnswerCorrect] = useState<boolean|null>(null);
  const [session, setSession] = useState<Session | null>(null);
  const [draft, setDraft] = useState('');
  const [sending, setSending] = useState(false);
  const [hint, setHint] = useState('');
  const [feedback, setFeedback] = useState('');
  const [muted, setMuted] = useState(false);
  const [recording, setRecording] = useState(false);
  const [micBusy, setMicBusy] = useState(false);
  const micGeneration = useRef(0);
  const [lbScope, setLbScope] = useState<'class'|'school'|'national'>('school');
  const [lbPeriod, setLbPeriod] = useState<'week'|'all'>('week');
  const [lbData, setLbData] = useState<LeaderboardData | null>(null);
  const [lbBusy, setLbBusy] = useState(false);
  const chatBottom = useRef<HTMLDivElement | null>(null);
  const recognition = useRef<{start:()=>void;stop:()=>void} | null>(null);
  const recorder = useRef<MediaRecorder | null>(null);

    useEffect(() => {
        if (screen !== 'play' || !me || !session) return;
        try { sessionStorage.setItem('stud-play-room:' + me.user.id, session.id); } catch {}
    }, [screen, me?.user.id, session?.id]);
    useEffect(() => {
        return () => {
            micGeneration.current++;
            const media = recorder.current;
            if (media?.state === 'recording') media.stop();
            try { recognition.current?.stop(); } catch {}
        };
    }, [screen, session?.id]);
    useEffect(() => { setRecording(false); setMicBusy(false); }, [screen, session?.id]);
  const loadAuth = useCallback(async () => {
    try {
      const data = await api<Me>('/me'); setMe(data);
      const [roomList, capabilityData] = await Promise.all([api<{rooms:Room[]}>('/rooms'), api<Features>('/features')]);
      setRooms(roomList.rooms); setFeatures(capabilityData);
            try {
                const saved = sessionStorage.getItem('stud-play-room:' + data.user.id);
                if (saved) {
                    const result = await api<{session:Session;room:Room}>('/sessions/' + encodeURIComponent(saved));
                    setSession(result.session);
                    setChosenRoom(result.room);
                    const last = result.session.feedback_log.at(-1);
                    setFeedback(last?.feedback || '');
                    setAnswerCorrect(last?.correct ?? null);
                    setScreen('play');
                }
            } catch (error) {
                if ((error as {status?:number}).status !== 404) setToast((error as Error).message);
            }
    } catch(e) {if ((e as {status?:number}).status===401) setMe(null); else setToast((e as Error).message);}
    finally {setLoading(false);}
  }, []);
  useEffect(() => {void loadAuth();},[loadAuth]);
  const refreshMe = useCallback(async () => {try {const data=await api<Me>('/me');setMe(data);}catch {/* authentication state handled elsewhere */}}, []);
  useEffect(() => {if (screen === 'leaderboard' && me) {setLbBusy(true);api<LeaderboardData>(`/leaderboards?scope=${lbScope}&period=${lbPeriod}`).then(setLbData).catch(e=>setToast(e.message)).finally(()=>setLbBusy(false));}},[screen,lbScope,lbPeriod,me?.user.id]);
  useEffect(() => {chatBottom.current?.scrollIntoView({behavior:'smooth',block:'end'});},[session?.history.length]);
  useEffect(() => {
    if (screen !== 'admin' || me?.user.role !== 'admin') return;
    setAdminBusy(true);
    Promise.all([api<AdminConfig>('/admin/config'), api<AdminOverview>('/admin/overview')])
      .then(([config, overview]) => {setAdminConfig(config); setAdminOverview(overview);})
      .catch(e=>setToast((e as Error).message)).finally(()=>setAdminBusy(false));
  },[screen,me?.user.id,me?.user.role]);
  async function updateAdminPassword(e: React.FormEvent) {
    e.preventDefault();
    if (adminPass.next !== adminPass.confirmation) {setToast('The new passwords do not match.');return;}
    setAdminBusy(true);
    try {
      await post('/admin/password', {current_password:adminPass.current, new_password:adminPass.next});
      setAdminPass({current:'',next:'',confirmation:''});
      setToast('Password updated. Please sign in again.');
      setMe(null); setSession(null); setScreen('dashboard'); setAdminConfig(null);setAdminOverview(null);
    } catch(e) {setToast((e as Error).message);}
    finally {setAdminBusy(false);}
  }

  function openRoom(room: Room) {setStyle(room.mode==='voice'&&!features?.server_transcription?'practice':'ranked');setVoiceProof('');setChosenRoom(room);setChosenTiles([]);setSpeechReady(false);setAnswerCorrect(null);setScreen('details');setSession(null);setHint('');setFeedback('');}
  async function startRoom() {
    if (!chosenRoom) return;
    setSending(true);
    try {const result = await post<{session:Session}>('/sessions/start',{room_id:chosenRoom.id,play_style:style});setSession(result.session);setScreen('play');setDraft('');setChosenTiles([]);setSpeechReady(false);setAnswerCorrect(null);setFeedback('');setHint('');}
    catch(e) {setToast((e as Error).message);}
    finally {setSending(false);}
  }
  async function restoreSession(id: string, roomId: string) {
    try {const result = await api<{session:Session;room:Room}>(`/sessions/${id}`);setSession(result.session);setChosenRoom(rooms.find(r=>r.id===roomId)||result.room);setChosenTiles([]);setSpeechReady(false);setAnswerCorrect(null);setScreen('play');}
    catch(e){setToast((e as Error).message);}
  }
  async function send() {
    if (!session || session.status !== 'active' || sending) return;
    const wordMode = session.mode === 'vocabulary';
    if (wordMode && !chosenTiles.length) return;
    const actual = draft.trim();
    if (!wordMode && !actual) return;
    if (session.mode === 'voice' && !speechReady) {setToast('Record your answer using the microphone first.');return;}
    setSending(true);setHint('');
    try {
      const payload = wordMode ? {source:'tiles',tile_ids:chosenTiles} : {source:session.mode==='voice'?'speech':'text',text:actual,voice_proof:voiceProof};
      const res = await post<{session:Session; reply:string; correct:boolean; feedback:string; notice?:string}>(`/sessions/${session.id}/message`,{...payload,expected_turn:session.turns});
      setSession(res.session);setFeedback(res.feedback || '');setAnswerCorrect(res.correct);
      if (res.correct && wordMode) setChosenTiles([]);
      if (!wordMode) {setDraft('');setSpeechReady(false);setVoiceProof('');}
      if (res.notice) setToast(res.notice);
      if (res.session.mode === 'voice' && !muted) void speakReply(res.reply);
      if (res.session.status === 'completed') void refreshMe();
      if (res.session.status === 'expired') setToast('Turn limit reached. Try this situation again!');
    } catch(e) {setToast((e as Error).message);
      try { const saved=await api<{session:Session}>(`/sessions/${session.id}`); if(saved.session.turns>session.turns){setSession(saved.session);setChosenTiles([]);setDraft('');setSpeechReady(false);setVoiceProof('');const last=saved.session.feedback_log.at(-1);setFeedback(last?.feedback||'');setAnswerCorrect(last?.correct??null);void refreshMe();setToast('Reconnected to your saved room progress.');} } catch {/* preserve answer for retry */}
    } finally {setSending(false);}
  }
  async function askHint() {
    if (!session || session.status !== 'active' || sending) return;
    try {const res = await post<{hint:string;session:Session}>(`/sessions/${session.id}/hint`,{});setHint(res.hint);setSession(current=>current?.id===res.session.id && current.turns===res.session.turns ? res.session : current);}catch(e){setToast((e as Error).message);}
  }
  async function speakReply(text: string) {
    if(muted)return;
    if(features?.server_speech){
      const controller=new AbortController();const timer=setTimeout(()=>controller.abort(),22000);
      let url='';
      try{const res=await fetch('/api/voice/speak',{method:'POST',credentials:'same-origin',signal:controller.signal,headers:{'Content-Type':'application/json'},body:JSON.stringify({text})});
        if(res.ok){const blob=await res.blob();url=URL.createObjectURL(blob);const audio=new Audio(url);audio.onended=audio.onerror=()=>URL.revokeObjectURL(url);await audio.play();return;}
      }catch{if(url)URL.revokeObjectURL(url);}finally{clearTimeout(timer);}
    }
    try{if('speechSynthesis' in window){window.speechSynthesis.cancel();const utterance=new SpeechSynthesisUtterance(text);utterance.lang='en-US';utterance.rate=.94;window.speechSynthesis.speak(utterance);}else setToast('Audio playback is unavailable in this browser.');}catch{setToast('Audio playback is unavailable in this browser.');}
  }
    async function toggleMic() {
        if (recording) {
            if (recorder.current?.state === 'recording') recorder.current.stop();
            else recognition.current?.stop();
            return;
        }
        if (micBusy || !session) return;
        if (!window.isSecureContext) {
            setToast('Remote microphone access needs trusted HTTPS. Ask the host to use HTTPS mode (LAN_SETUP.txt), or play a text room.');
            return;
        }
        setVoiceProof('');
        setSpeechReady(false);
        setDraft('');
        const generation = ++micGeneration.current;
        const current = () => generation === micGeneration.current;
        const sessionId = session.id;
        const browserSpeech = () => {
            type RecognitionResult = {results: ArrayLike<ArrayLike<{transcript:string}>>};
            type Recognition = {lang:string;interimResults:boolean;onresult:((e:RecognitionResult)=>void)|null;onerror:(()=>void)|null;onend:(()=>void)|null;start:()=>void;stop:()=>void};
            const w = window as Window & {SpeechRecognition?:new()=>Recognition;webkitSpeechRecognition?:new()=>Recognition};
            const Constructor = w.SpeechRecognition || w.webkitSpeechRecognition;
            if (!Constructor) {
                setToast('Browser speech recognition is unavailable. Try another browser or a text room.');
                return;
            }
            const r = new Constructor();
            r.lang = 'en-US';
            r.interimResults = false;
            r.onresult = e => {
                if (!current()) return;
                const sentence = Array.from(e.results).map(result => result[0]?.transcript || '').join(' ').trim();
                setDraft(sentence);
                setSpeechReady(Boolean(sentence));
                if (!sentence) setToast('No clear speech was detected. Try recording again.');
            };
            r.onerror = () => { if (current()) setToast('Browser recognition failed. Check microphone permissions and try again.'); };
            r.onend = () => { if (current()) setRecording(false); };
            recognition.current = r;
            try { r.start(); setRecording(true); }
            catch { setToast('Could not start browser recognition. Check microphone permissions.'); }
        };
        if (!features?.server_transcription || !window.MediaRecorder || !navigator.mediaDevices?.getUserMedia) {
            if (session.play_style === 'practice') browserSpeech();
            else setToast('This browser cannot verify the recording. Start a Practice attempt or use a compatible browser.');
            return;
        }
        setMicBusy(true);
        let stream: MediaStream | undefined;
        let timer: ReturnType<typeof setTimeout> | undefined;
        let failed = false;
        let permissionExpired = false;
        const permissionTimer = setTimeout(() => {
            permissionExpired = true;
            if (!current()) return;
            setMicBusy(false);
            setToast('Microphone permission timed out. Allow access and try again.');
        }, 12000);
        try {
            stream = await navigator.mediaDevices.getUserMedia({
                audio: { echoCancellation: true, noiseSuppression: true }
            });
            if (!current() || permissionExpired) {
                stream.getTracks().forEach(track => track.stop());
                return;
            }
            const mimeType = ['audio/webm;codecs=opus', 'audio/ogg;codecs=opus', 'audio/mp4']
                .find(type => MediaRecorder.isTypeSupported(type));
            const media = new MediaRecorder(stream, mimeType ? { mimeType } : undefined);
            const parts: BlobPart[] = [];
            const release = () => {
                clearTimeout(timer);
                stream?.getTracks().forEach(track => track.stop());
                if (recorder.current === media) recorder.current = null;
            };
            media.ondataavailable = e => { if (e.data.size) parts.push(e.data); };
            media.onerror = () => {
                failed = true;
                release();
                if (current()) { setRecording(false); setToast('Recording stopped unexpectedly. Check the microphone and try again.'); }
            };
            media.onstop = async () => {
                release();
                if (!current() || failed) return;
                setRecording(false);
                const blob = new Blob(parts, { type: media.mimeType || 'application/octet-stream' });
                if (!blob.size) { setToast('The recording was empty. Try again.'); return; }
                setMicBusy(true);
                const form = new FormData();
                form.append('audio', blob, 'recording');
                setToast('Transcribing your voice locally.');
                try {
                    const res = await api<{text:string;voice_proof:string}>('/voice/transcribe?session_id=' + encodeURIComponent(sessionId), { method: 'POST', body: form });
                    if (!current()) return;
                    setDraft(res.text);
                    setVoiceProof(res.voice_proof || '');
                    setSpeechReady(Boolean(res.text.trim()));
                    setToast('Transcription ready. Press Send to submit it.');
                } catch (error) {
                    if (!current()) return;
                    setToast((error as Error).message);
                    if (session.play_style === 'practice' && (error as {status?:number}).status === 503) browserSpeech();
                } finally {
                    if (current()) setMicBusy(false);
                }
            };
            recorder.current = media;
            media.start(500);
            setRecording(true);
            timer = setTimeout(() => { if (media.state === 'recording') media.stop(); }, 38000);
        } catch (error) {
            stream?.getTracks().forEach(track => track.stop());
            if (current() && !permissionExpired) setToast((error as Error).name === 'NotAllowedError'
                ? 'Microphone permission was denied. Allow access in browser settings and retry.'
                : 'No working microphone or compatible recording format was found.');
        } finally {
            clearTimeout(permissionTimer);
            if (current() && !permissionExpired) setMicBusy(false);
        }
    }
  async function logout() {try {await post('/auth/logout',{});}catch {/* reset UI anyway */}setMe(null);setSession(null);setReviewQuestion(null);setReviewResult(null);setAdminConfig(null);setAdminOverview(null);setScreen('dashboard');}
  const navigate = (destination:Screen) => {if(destination==='admin' && me?.user.role!=='admin') return;setScreen(destination);setMobileOpen(false);};

  async function beginReview(){setReviewBusy(true);setReviewResult(null);try{const res=await post<{question:ReviewQuestion|null}>('/reviews/start',{});setReviewQuestion(res.question);if(!res.question)setToast('All caught up! Come back when more words are due.');}catch(e){setToast((e as Error).message);}finally{setReviewBusy(false);}}
  async function submitReview(choice:string){if(!reviewQuestion||reviewBusy)return;setReviewBusy(true);try{const res=await post<{correct:boolean;definition:string;level:number}>('/reviews/answer',{id:reviewQuestion.id,choice});setReviewResult(res);setReviewQuestion(null);void refreshMe();}catch(e){setToast((e as Error).message);}finally{setReviewBusy(false);}}
  if (loading) return <Spinner label="Preparing your adventure..."/>;
  if (!me) return <AuthPage onSuccess={loadAuth}/>;
  const stats = me.stats;
  const due=(me.reviews||[]).filter(w=>w.due).length;
  const playerLevel=1+Math.floor(stats.xp/300);
  const levelProgress=stats.xp%300;
  const nextRoom=rooms.find(r=>!me.recent.some(a=>a.room_id===r.id&&a.status==='completed'))||rooms[0];
  const firstName = me.user.name.split(' ')[0];
  const filteredRooms = rooms.filter(room => (filter==='All rooms'||room.mode===filter) && (levelFilter==='All levels'||room.difficulty===levelFilter) && (room.title+' '+room.description+' '+room.category+' '+modeData[room.mode].name).toLowerCase().includes(search.toLowerCase()));
  const categories: {key:string;label:string}[] = [{key:'All rooms',label:'All rooms'},{key:'vocabulary',label:'🧩 Word Quest'},{key:'adventure',label:'✨ Free Adventure'},{key:'voice',label:'🎙️ Voice Challenge'}];

  return <div className="app-shell">
    <SideNav screen={screen} navigate={navigate} me={me} onLogout={logout} mobileOpen={mobileOpen} closeMobile={()=>setMobileOpen(false)}/>
    <div className="main-shell">
      <header className="topbar"><div className="topbar-left"><button className="mobile-menu icon-button" onClick={()=>setMobileOpen(true)}><Menu size={23}/></button><span className="breadcrumb">YOUR SPACE <ChevronRight size={15}/> <strong>{screen==='details'?'Room details':screen==='play'?'In a room':screen==='rooms'?'Explore rooms':screen==='leaderboard'?'Leaderboards':screen==='vocabulary'?'Vocabulary':screen==='settings'?'My profile':screen==='admin'?'Admin center':'Dashboard'}</strong></span></div>
        <div className="topbar-right"><div className="v4-streak" title="Consecutive practice days">🔥 {stats.streak||0}</div><div className="topbar-xp"><Zap size={16}/><strong>{prettyXp(stats.xp)} XP</strong></div><div className="topbar-divider"/><Avatar name={me.user.name} size="avatar-sm"/><span className="topbar-first">{firstName}</span></div></header>
      <div className="page-container">
        {screen==='dashboard' && <>
          <div className="section-top"><div><div className="eyebrow purple-text"><span className="mini-dot"/> YOUR JOURNEY</div><h1 className="page-title">Hey, {firstName} <span className="wave">👋</span></h1><p className="page-subtitle">Ready for another adventure? Your English journey continues here.</p></div><div className="today-pill"><span className="live-dot"/> KEEP THE MOMENTUM</div></div>
          <section className="hero-banner"><div className="hero-copy"><div className="hero-kicker"><Sparkles size={15}/> YOUR WORLD IS YOUR CLASSROOM</div><h2>Learn English by<br/><em>living the story.</em></h2><p>Step into everyday situations, make real decisions and grow your confidence one conversation at a time.</p><button className="hero-cta" onClick={()=>navigate('rooms')}>Explore adventures <ArrowRight size={19}/></button></div><div className="hero-art" aria-hidden="true"><div className="hero-orbit orbit-a"/><div className="hero-orbit orbit-b"/><div className="art-card art-card-back"><span>✈️</span><strong>Airport Trouble</strong><small>B1 · Travel</small></div><div className="art-card art-card-front"><div className="art-bubble"><span>💬</span></div><strong>“You&apos;ve got this!”</strong><small>Conversations that feel real.</small><div className="art-progress"><i/></div></div><div className="hero-glow"/></div></section>
          <section className="stats-grid"><StatCard label="TOTAL EXPERIENCE" value={prettyXp(stats.xp)} icon={<Zap size={22}/>} detail="Learning XP · all activities" tone="purple"/><StatCard label="ROOMS COMPLETED" value={stats.rooms_completed} icon={<CheckCircle2 size={22}/>} detail="Real situations completed" tone="green"/><StatCard label="WORDS PRACTICED" value={stats.words_learned} icon={<BookOpen size={22}/>} detail="Vocabulary practiced" tone="orange"/><StatCard label="CAMPUS RANK" value={stats.rankings.school?'#'+stats.rankings.school:'—'} icon={<Trophy size={22}/>} detail="This week's leaderboard" tone="blue"/></section>
          <div className="v4-quest-grid">
            <section className="v4-level"><div className="v4-level-medal">✦<b>{playerLevel}</b></div><div className="v4-level-body"><span className="section-eyebrow">YOUR PLAYER LEVEL</span><h3>{playerLevel>=10?'Trailblazer':playerLevel>=5?'Explorer':'Rookie explorer'}</h3><div className="progress-track"><i style={{width:(levelProgress/300*100)+'%'}}/></div><small>{levelProgress} / 300 XP to level {playerLevel+1} · {stats.ranked_xp||0} ranked XP</small></div></section>
            <section className="v4-daily"><div className="v4-card-head"><span>🎯</span><div><h3>Daily quests</h3><small>Resets at midnight UTC</small></div></div><div className="v4-task"><span>{(stats.completed_today||0)>=2?'✅':'○'} Complete 2 adventures</span><b>{Math.min(2,stats.completed_today||0)}/2</b></div><div className="v4-task"><span>{(stats.reviewed_today||0)>=3?'✅':'○'} Review 3 words</span><b>{Math.min(3,stats.reviewed_today||0)}/3</b></div><button className="text-link" onClick={()=>navigate(due?'vocabulary':'rooms')}>Continue quest <ArrowRight size={15}/></button></section>
            <section className="v4-next"><span className="section-eyebrow">NEXT UP</span><span className="v4-next-icon">{nextRoom?.icon||'🗺️'}</span><h3>{nextRoom?.title||'Discover a room'}</h3><small>{nextRoom?modeData[nextRoom.mode].name+' · '+nextRoom.difficulty:'Explore the world'}</small><button className="v4-play" onClick={()=>nextRoom&&openRoom(nextRoom)}>Play <Play size={14} fill="currentColor"/></button></section>
          </div>
          <section className="v4-achievements"><div><span className="section-eyebrow">YOUR TROPHY CASE</span><h3>Achievements</h3></div>{[{icon:'🌱',name:'First steps',earned:stats.rooms_completed>0},{icon:'🗺️',name:'Explorer',earned:(stats.unique_rooms||0)>=5},{icon:'🎙️',name:'All-rounder',earned:(stats.modes_completed||0)>=3},{icon:'🔥',name:'On a roll',earned:(stats.streak||0)>=3},{icon:'📚',name:'Word keeper',earned:(stats.mastered||0)>=3}].map(a=><div title={a.earned?'Unlocked':'Not unlocked yet'} className={'v4-badge '+(a.earned?'earned':'locked')} key={a.name}><span>{a.icon}</span><small>{a.name}</small></div>)}</section>
          <div className="home-grid"><section className="featured-section"><div className="section-heading"><div><span className="section-eyebrow">PICK YOUR NEXT CHALLENGE</span><h2>Featured adventures <span>✦</span></h2></div><button className="text-link" onClick={()=>navigate('rooms')}>View all rooms <ArrowRight size={17}/></button></div><div className="featured-grid">{(['vocabulary','adventure','voice'] as Mode[]).map(m=>rooms.find(r=>r.mode===m)).filter((r):r is Room=>Boolean(r)).map(room=><RoomCard key={room.id} room={room} onOpen={()=>openRoom(room)}/>)}</div></section>
          <aside className="right-column"><div className="progress-panel"><div className="panel-header"><div className="panel-round-icon"><Target size={20}/></div><span>YOUR WEEKLY RANKED PROGRESS</span></div><h3>{prettyXp(stats.weekly_xp)} <span>XP</span></h3><p>Every conversation brings you closer to fluency.</p><div className="progress-track"><i style={{width:Math.min(100,stats.weekly_xp/1500*100)+'%'}}/></div><div className="progress-label"><span>{Math.min(100,Math.round(stats.weekly_xp/1500*100))}% of weekly goal</span><strong>1,500 XP</strong></div></div><div className="mini-ranking"><div className="mini-ranking-head"><Trophy size={18}/> <strong>Your rankings</strong></div>{([['class','Class leaderboard'],['school','University leaderboard'],['national','National leaderboard']] as const).map(([key,title])=><div className="mini-rank-row" key={key}><div className="rank-symbol">{key==='class'?'🎒':key==='school'?'🎓':'🌍'}</div><span>{title}</span><strong>{stats.rankings[key] ? '#'+stats.rankings[key] : '—'}</strong></div>)}<button onClick={()=>navigate('leaderboard')} className="ranking-link">View leaderboard <ArrowRight size={16}/></button></div></aside></div>
          <section className="recent-section"><div className="section-heading"><div><span className="section-eyebrow">KEEP YOUR STREAK ALIVE</span><h2>Recent activity</h2></div></div>{me.recent.length===0?<div className="empty-small"><span>🌱</span><strong>Every adventure begins with a first step.</strong><p>Complete a room and your journey will appear here.</p><button className="subtle-btn" onClick={()=>navigate('rooms')}>Find your first room <ArrowRight size={16}/></button></div>:<div className="activity-list">{me.recent.slice(0,4).map(activity=><button className="activity-row" key={activity.id} onClick={()=>restoreSession(activity.id,activity.room_id)}><div className="activity-emoji">{rooms.find(r=>r.id===activity.room_id)?.icon||'🎮'}</div><div><strong>{activity.title}</strong><small>{activity.mode==='adventure'?'Free adventure':modeData[activity.mode].name} · {activity.status}</small></div><span className="activity-xp">{activity.xp_awarded?`+${activity.xp_awarded} XP`:'Continue'} <ArrowRight size={16}/></span></button>)}</div>}</section>
        </>}

        {screen==='rooms' && <>
          <div className="section-top"><div><div className="eyebrow purple-text"><Compass size={14}/> EXPLORE THE WORLD</div><h1 className="page-title">Adventure library <span className="title-spark">✦</span></h1><p className="page-subtitle">Real-world situations. Infinite possibilities. Where will you go today?</p></div><div className="room-count"><Layers3 size={18}/>{rooms.length} immersive rooms</div></div>
          <div className="path-grid">{(['vocabulary','adventure','voice'] as Mode[]).map(m=><button key={m} onClick={()=>setFilter(m)} className={'path-card '+(filter===m?'path-selected':'')}><span className="path-icon">{modeData[m].emoji}</span><strong>{modeData[m].name}</strong><small>{modeData[m].detail}</small><span className="path-count">{rooms.filter(r=>r.mode===m).length} rooms · {modeData[m].xp}</span></button>)}</div>
          <div className="explore-toolbar"><div className="search-box"><Search size={19}/><input value={search} onChange={e=>setSearch(e.target.value)} placeholder="Search adventures, places, skills..."/></div><div className="filter-count"><select className="v4-select" aria-label="Filter difficulty" value={levelFilter} onChange={e=>setLevelFilter(e.target.value)}>{['All levels','A1','A2','B1','B2','C1','C2'].map(l=><option key={l}>{l}</option>)}</select> · {filteredRooms.length} rooms</div></div>
          <div className="category-scroll">{categories.map(cat=><button key={cat.key} onClick={()=>setFilter(cat.key)} className={'category-pill '+(filter===cat.key?'active':'')}>{cat.label}</button>)}</div>
          <div className="explore-grid">{filteredRooms.map(room=><RoomCard key={room.id} room={room} onOpen={()=>openRoom(room)}/>)}</div>
          {filteredRooms.length===0&&<div className="empty-small"><Search size={32}/><h3>No matching adventures</h3><p>Try a different category or search term.</p><button className="subtle-btn" onClick={()=>{setSearch('');setFilter('All rooms');setLevelFilter('All levels');}}>Clear filters</button></div>}
        </>}

        {screen==='details' && chosenRoom && <>
          <button className="back-link" onClick={()=>navigate('rooms')}><ArrowLeft size={17}/> Back to all adventures</button>
          <div className={'details-hero theme-'+chosenRoom.color}><div className="details-hero-glow"/><div className="details-hero-text"><span className="details-kicker"><span className="live-dot"/> REAL-LIFE SIMULATION</span><h1>{chosenRoom.title}</h1><p>{chosenRoom.description}</p><div className="details-meta"><Difficulty value={chosenRoom.difficulty}/><span><Clock3 size={16}/> {chosenRoom.minutes} min</span><span><Globe2 size={16}/> {chosenRoom.category}</span></div></div><div className="details-emoji" aria-hidden="true">{chosenRoom.icon}</div></div>
          <div className="details-grid"><div><div className="block-title"><span>01</span><div><h2>{modeData[chosenRoom.mode].emoji} {modeData[chosenRoom.mode].name}</h2><p>This situation was carefully chosen for this learning category. No mode selection is needed.</p></div></div>
            <div className="fixed-mode-panel"><strong>{modeData[chosenRoom.mode].subtitle}</strong><p>{modeData[chosenRoom.mode].detail}</p><span><Zap size={16}/> {modeData[chosenRoom.mode].xp} · Rewards depend on difficulty, accuracy and hints</span></div>
            {chosenRoom.mode==='vocabulary'&&<div className="details-instruction"><Lightbulb size={21}/><p>After entering, the app generates shuffled word tiles, including distractors. Choose the words in a natural order to form three clear, natural sentences. Incorrect sentences do not count.</p></div>}
            {chosenRoom.mode==='adventure'&&<div className="details-instruction"><MessageCircle size={21}/><p>Talk freely with the character. Incomplete, irrelevant or poorly structured answers won't finish your objective; the character asks you to try again.</p></div>}
            {chosenRoom.mode==='voice'&&<div className="details-instruction"><Mic size={21}/><p>Speak through your microphone to respond. The room checks whether your transcribed answer is complete and relevant. Pronunciation grading is not included yet. Ranked voice requires server transcription.</p></div>}
            <div className="v4-style-picker"><button className={style==='practice'?'selected':''} onClick={()=>setStyle('practice')}><span>🌱 Practice</span><small>Learn freely · no ranking points</small></button><button disabled={chosenRoom.mode==='voice'&&!features?.server_transcription} className={style==='ranked'?'selected':''} onClick={()=>setStyle('ranked')}><span>🏆 Ranked</span><small>{chosenRoom.mode==='voice'&&!features?.server_transcription?'Speaking practice only':'2 hints · first win earns rank XP'}</small></button></div>
            <button className="primary-btn launch-btn" disabled={sending} onClick={startRoom}>{sending?<Loader2 className="spin" size={20}/>:<Play size={19} fill="currentColor"/>} Enter this room <ArrowRight size={19}/></button></div>
            <aside className="details-aside"><div className="aside-card"><div className="aside-title"><Target size={20}/> Your mission</div><p>Complete these communication goals to finish the room and earn XP.</p><div className="mission-list">{chosenRoom.objective_labels.map((text,i)=><div key={i}><span>{String(i+1).padStart(2,'0')}</span>{text}</div>)}</div></div><div className="aside-card aside-tip"><Lightbulb size={22}/><strong>Good to know</strong><p>Each type has its own learning rules. Wrong answers cost a little XP, but you can try again.</p></div></aside></div>
        </>}

        {screen==='play' && session && chosenRoom && <>
          <div className="play-header"><button className="back-link" onClick={()=>navigate('rooms')}><ArrowLeft size={17}/> Leave room</button><span className="session-status"><span className="live-dot"/> {session.status==='active'?'SESSION IN PROGRESS':session.status==='completed'?'ROOM COMPLETED':'SESSION ENDED'}</span></div>
          <div className="play-grid"><div className="chat-panel"><div className={'chat-scene theme-'+chosenRoom.color}><div className="chat-scene-symbol">{chosenRoom.icon}</div><div><div className="chat-scene-tag">LIVE ROLEPLAY · {chosenRoom.category.toUpperCase()}</div><h2>{chosenRoom.title}</h2><p>{chosenRoom.setting}</p></div><div className="chat-scene-mode">{modeData[session.mode].emoji} {modeData[session.mode].name}</div></div>
            <div className="conversation"><div className="chat-start"><span>✦</span> {session.play_style.toUpperCase()} SESSION <span>✦</span></div>{session.context&&<div className="v4-context"><Compass size={16}/><div><strong>Situation update</strong><p>{session.context}</p></div></div>}{session.history.map((msg,i)=><div key={i} className={'chat-line '+(msg.role==='user'?'mine':'npc')}>
                {msg.role==='assistant'&&<div className="npc-avatar">{chosenRoom.icon}</div>}
                <div className="chat-bubble-wrap"><span className="chat-author">{msg.role==='assistant'?chosenRoom.npc:'You'}</span><div className="chat-bubble">{msg.text}{msg.role==='assistant'&&session.mode==='voice'&&<button className="bubble-audio" title="Listen" onClick={()=>void speakReply(msg.text)}><Volume2 size={15}/></button>}</div></div>
                {msg.role==='user'&&<Avatar name={me.user.name} size="avatar-xs"/>}</div>)}{sending&&<div className="chat-line npc"><div className="npc-avatar">{chosenRoom.icon}</div><div className="typing-dots"><i/><i/><i/></div></div>}<div ref={chatBottom}/></div>
            {session.status==='completed'?<div className="session-complete"><div className="complete-icon"><Trophy size={25}/></div><div><strong>Mission accomplished!</strong><p>You earned <b>+{session.xp_awarded} learning XP</b> · <b>+{session.ranked_xp} ranked XP</b>.</p></div><button className="primary-btn" onClick={()=>openRoom(chosenRoom)}>Play again <RotateCcw size={16}/></button></div>:
             session.status==='expired'?<div className="session-complete"><strong>Time to try again!</strong><button className="primary-btn" onClick={()=>openRoom(chosenRoom)}>Restart <RotateCcw size={16}/></button></div>:
             <div className="composer-wrap">
              {hint&&<div className="hint-box"><Lightbulb size={17}/><span>{hint}</span><button onClick={()=>setHint('')}><X size={15}/></button></div>}
              {feedback&&<div className={'feedback-line '+(answerCorrect===false?'feedback-wrong':'feedback-good')}><Sparkles size={15}/> {feedback}</div>}
              {session.mode==='vocabulary'&&session.puzzle ? <div className="sentence-builder">
                <div className="builder-heading"><strong>Step {session.puzzle.step}/{session.puzzle.total} · {session.puzzle.objective}</strong><span>Build one complete sentence</span></div>
                <div className="builder-answer" aria-label="Your sentence">{chosenTiles.length===0?<span className="builder-placeholder">Tap the word tiles in the correct order...</span>:chosenTiles.map(id=>{const tile=session.puzzle!.tiles.find(t=>t.id===id);return tile&&<button key={id} onClick={()=>setChosenTiles(prev=>prev.filter(x=>x!==id))} className="builder-used-tile">{tile.word} <X size={12}/></button>;})}</div>
                <div className="builder-tiles">{session.puzzle.tiles.filter(t=>!chosenTiles.includes(t.id)).map(tile=><button className="builder-tile" title={tile.tip} key={tile.id} onClick={()=>setChosenTiles(prev=>[...prev,tile.id])} disabled={sending}>{tile.word}</button>)}</div>
                <details className="word-help"><summary><HelpCircle size={15}/> Understand these words</summary><div className="word-help-grid">{session.puzzle.tiles.filter((t,i,a)=>a.findIndex(other=>other.word.toLowerCase().replace(/[,.?!]/g,'')===t.word.toLowerCase().replace(/[,.?!]/g,''))===i).map(t=><div key={t.id}><strong>{t.word}</strong><span>{t.tip}</span></div>)}</div></details>
                <div className="builder-actions"><button className="tool-button" onClick={askHint} disabled={sending}><Lightbulb size={17}/> Hint</button><button className="tool-button" onClick={()=>setChosenTiles([])} disabled={sending||!chosenTiles.length}><RotateCcw size={16}/> Clear</button><button className="send-builder" onClick={()=>void send()} disabled={!chosenTiles.length||sending}>{sending?<Loader2 className="spin" size={17}/>:<CheckCircle2 size={17}/>} Check sentence</button></div>
              </div> : <div className="composer">
                <textarea value={draft} onChange={e=>{setDraft(e.target.value);if(session.mode==='voice')setSpeechReady(false);}} onKeyDown={e=>{if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();void send();}}} maxLength={1500} rows={2} placeholder={session.mode==='voice'?'Press Speak and record your answer...':'What would you say in this situation?'} readOnly={session.mode==='voice'} disabled={sending}/>
                <div className="composer-actions"><div className="composer-left"><button className="tool-button" onClick={askHint} disabled={sending}><Lightbulb size={17}/> Hint</button>{session.mode==='voice'&&<button className={'tool-button '+(recording?'recording':'')} onClick={toggleMic} disabled={sending || micBusy}>{recording?<MicOff size={18}/>:<Mic size={18}/>} {recording?'Stop recording':'Speak'}</button>}{session.mode==='voice'&&<button className="tool-button" onClick={()=>{setMuted(!muted);window.speechSynthesis?.cancel();}}>{muted?<VolumeX size={17}/>:<Volume2 size={17}/>}</button>}</div><button className="send-button" onClick={()=>void send()} disabled={!draft.trim()||sending||(session.mode==='voice'&&!speechReady)} title="Send answer">{sending?<Loader2 size={19} className="spin"/>:<Send size={18}/>}</button></div></div>}
              <div className="composer-footer"><span><LockKeyhole size={12}/> Mistakes are part of learning · Accuracy affects XP</span><span>{session.mode==='vocabulary'?'Tap words to build your sentence':session.mode==='voice'?'Use your microphone to answer':'Enter to send · Shift+Enter for new line'}</span></div>
             </div>}
          {session.status==='completed'&&<section className="v4-report"><div className="v4-card-head"><span>🏅</span><div><h3>Your learning report</h3><small>Review what you actually practised</small></div></div><div className="v4-report-stats"><div><b>{session.achieved.length} / {session.objectives.length}</b><small>Objectives completed</small></div><div><b>{session.mistakes}</b><small>Retries</small></div><div><b>{session.hints}</b><small>Hints</small></div></div>{session.feedback_log?.some(row=>row.coaching)&&<p>Focus next time: {Object.entries(session.feedback_log.reduce<Record<string,number>>((counts,row)=>{if(row.coaching) counts[row.coaching]=(counts[row.coaching]||0)+1;return counts;},{})).map(([name,count])=>count>1 ? name+' ('+count+')' : name).join(', ')}</p>}{session.feedback_log?.length>0&&<details open><summary>Answer-by-answer feedback</summary>{session.feedback_log.map((f,i)=><div className="v4-review-row" key={i}><strong>{f.correct?'✓':'↻'} {f.objective}</strong><p>{f.answer}</p><small>{f.feedback}</small></div>)}</details>}<button className="subtle-btn" onClick={()=>navigate('vocabulary')}>Review vocabulary <ArrowRight size={16}/></button></section>}
          </div><aside className="play-sidebar"><div className="play-side-card"><div className="side-card-title"><Target size={19}/> Mission objectives</div><p>Complete each goal in its assigned learning activity.</p><div className="goal-list">{session.objectives.map((goal,i)=><div key={i} className={goal.done?'finished':''}><span className="goal-check">{goal.done?<Check size={14}/>:i+1}</span><span>{goal.label}</span></div>)}</div><div className="goal-progress"><div><span>Mission progress</span><strong>{session.achieved.length}/{session.objectives.length}</strong></div><div className="progress-track"><i style={{width:(session.achieved.length/session.objectives.length*100)+'%'}}/></div></div></div>
            <div className="play-side-card quick-tips"><div className="side-card-title"><Sparkles size={19}/> Session details</div><div className="session-meta-row"><span>Turns</span><strong>{session.turns} / {session.max_turns}</strong></div><div className="session-meta-row"><span>Hints used</span><strong>{session.hints}</strong></div><div className="session-meta-row"><span>Incorrect answers</span><strong>{session.mistakes}</strong></div><div className="session-meta-row"><span>Difficulty</span><strong>{chosenRoom.difficulty}</strong></div><div className="session-small-note"><Info size={15}/> Ranked: max two hints and one reward per room. Speaking feedback assesses transcribed meaning, not pronunciation.</div></div>
            <div className="side-encourage">🌱 <strong>Progress over perfection</strong><p>Communicating clearly matters more than never making mistakes.</p></div>
          </aside></div>
        </>}

        {screen==='leaderboard'&&<>
          <div className="section-top"><div><div className="eyebrow purple-text"><Trophy size={14}/> COMMUNITY & COMPETITION</div><h1 className="page-title">The leaderboard 🏆</h1><p className="page-subtitle">Your first ranked win per room counts. See how you grow alongside other students.</p></div></div>
          <div className="leaderboard-layout"><div className="leaderboard-main"><div className="leaderboard-top"><div className="leaderboard-tabs">{([['class','My class'],['school','My school'],['national','National']] as const).map(([key,title])=><button key={key} className={lbScope===key?'selected':''} onClick={()=>setLbScope(key)}>{title}</button>)}</div><div className="leaderboard-period"><button className={lbPeriod==='week'?'selected':''} onClick={()=>setLbPeriod('week')}>This week</button><button className={lbPeriod==='all'?'selected':''} onClick={()=>setLbPeriod('all')}>All time</button></div></div>
            <div className="v4-your-rank">Your position: <strong>{lbData?.your_rank?`#${lbData.your_rank}`:"Not ranked yet"}</strong> <span>Top 100 displayed</span></div><div className="leaderboard-note"><Info size={16}/> {lbData?.entries.some(e=>e.is_demo)?'Demo students have seeded sample ranked XP and are visibly labeled DEMO. They only appear in matching school/class/country rankings.':'These rankings include real earned XP only.'} School and class membership is self-reported.</div>
            {lbBusy?<div className="table-loading"><Loader2 className="spin"/></div>:lbData?.requires_class_code?<div className="empty-small"><GraduationCap size={33}/><h3>Join a class to see its leaderboard</h3><p>Add a class code during registration. Classroom management is coming in a future release.</p></div>:lbData?.entries.length===0?<div className="empty-small"><Trophy size={32}/><h3>Be the first on the board</h3><p>Complete a ranked room to enter the competition.</p><button className="subtle-btn" onClick={()=>navigate('rooms')}>Play a room <ArrowRight size={16}/></button></div>:<div className="ranking-table"><div className="ranking-table-head"><span>RANK / STUDENT</span><span>ROOMS</span><span>EXPERIENCE</span></div>{lbData?.entries.map(entry=><div className={'ranking-table-row '+(entry.id===me.user.id?'its-you':'')} key={entry.id}><div className="ranking-person"><span className={'rank-number '+(entry.rank<=3?'rank-top':'')}>{entry.rank===1?'🥇':entry.rank===2?'🥈':entry.rank===3?'🥉':'#'+entry.rank}</span><Avatar name={entry.name} size="avatar-xs"/><div><strong>{entry.name} {entry.id===me.user.id&&<span className="you-tag">YOU</span>} {entry.is_demo&&<span className="demo-tag">DEMO</span>}</strong><small>{entry.institution} · {entry.major}{entry.class_code ? ' · ' + entry.class_code : ''}</small></div></div><span className="ranking-rooms">{entry.rooms_completed}</span><span className="ranking-xp"><Zap size={15}/>{prettyXp(entry.xp)} XP</span></div>)}</div>}
          </div><aside className="ranking-aside"><div className="ranking-summary"><div className="rank-globe"><Trophy size={30}/></div><span>YOUR WEEKLY RANKED XP</span><strong>{prettyXp(stats.weekly_xp)}</strong><small>Competitive points only</small><button onClick={()=>navigate('rooms')}>Earn more XP <ArrowRight size={16}/></button></div><div className="ranking-tip"><ShieldCheck size={22}/><strong>Fair play matters</strong><p>Ranked XP is awarded only once per room. Practice and repeated wins do not affect rankings. Stronger enrollment verification and abuse protection are required before a public launch.</p></div></aside></div>
        </>}

        {screen==='vocabulary'&&<>
          <div className="section-top"><div><div className="eyebrow purple-text"><BookOpen size={14}/> YOUR ENGLISH TOOLKIT</div><h1 className="page-title">Word collection <span>📖</span></h1><p className="page-subtitle">Words you&apos;ve used during completed real-life adventures.</p></div><div className="room-count"><BookOpen size={18}/>{me.vocabulary.length} practiced words</div></div>
          <div className="vocab-hero"><div className="vocab-hero-icon">📚</div><div><span className="section-eyebrow">BUILD YOUR WORD POWER</span><h2>Every new word unlocks a new world.</h2><p>Practice words naturally inside conversations — context makes vocabulary stick.</p></div><button className="primary-btn" onClick={()=>navigate('rooms')}>Find vocabulary rooms <ArrowRight size={17}/></button></div>
          <section className="v4-review-panel"><div className="v4-card-head"><span>🧠</span><div><h3>Memory gym</h3><small>{due} words due · {stats.mastered||0} at review level 3+</small></div></div>{reviewQuestion?<div className="v4-review-question"><h2>What does “{reviewQuestion.word}” mean?</h2>{reviewQuestion.options.map(o=><button key={o} disabled={reviewBusy} onClick={()=>void submitReview(o)}>{o}</button>)}</div>:<><p>{reviewResult?(reviewResult.correct?'Correct! Your next review is scheduled. ':'Not quite. The definition is: ')+reviewResult.definition:'Review words over time so they become easier to remember.'}</p><button className="primary-btn" disabled={reviewBusy||due===0} onClick={()=>void beginReview()}>{reviewBusy?'Loading…':reviewResult?'Next word':'Start review'} <ArrowRight size={16}/></button></>}</section>
          <div className="vocab-content"><div className="section-heading"><div><h2>Your practiced vocabulary</h2><p className="muted-copy">This is a practice log, not a verified mastery test.</p></div></div>{me.vocabulary.length===0?<div className="empty-small"><BookOpen size={34}/><h3>Your word collection is waiting</h3><p>Complete a Word Quest room to begin building your vocabulary.</p><button className="subtle-btn" onClick={()=>navigate('rooms')}>Browse rooms <ArrowRight size={17}/></button></div>:<div className="vocab-grid">{me.vocabulary.map(word=><div className="vocab-item" key={word}><div className="vocab-letter">{word.slice(0,1).toUpperCase()}</div><strong>{word}</strong><span><CheckCircle2 size={15}/> {me.reviews?.find(w=>w.word===word)?`Review level ${me.reviews.find(w=>w.word===word)?.level}/5`:'Encountered'}</span>{me.reviews?.find(w=>w.word===word)&&<small>{me.reviews.find(w=>w.word===word)?.definition}</small>}</div>)}</div>}</div>
        </>}

        {screen==='settings'&&<>
          <div className="section-top"><div><div className="eyebrow purple-text"><Settings2 size={14}/> YOUR ACCOUNT</div><h1 className="page-title">My profile</h1><p className="page-subtitle">Your personal information and learning identity.</p></div></div>
          <div className="settings-grid"><div className="settings-card"><div className="settings-heading"><Users size={20}/><h2>Account profile</h2></div><div className="account-profile"><Avatar name={me.user.name}/><div><strong>{me.user.name}</strong><small>{me.user.role==='admin'?'Administrator':me.user.email}</small></div></div>{[['Country',me.user.country],['University',me.user.institution],['Program',me.user.major],['Class code',me.user.class_code||'Not set']].map(([k,v])=><div className="setting-row" key={k}><span>{k}</span><strong>{v}</strong></div>)}<div className="setting-warning"><Info size={17}/> Profile editing and verified enrollment are planned extensions.</div></div>
          <div className="settings-card"><div className="settings-heading"><LockKeyhole size={20}/><h2>Account privacy</h2></div><p className="muted-copy">Your account displays only your own profile and progress. Server configuration and credentials are never available in student accounts.</p><div className="setting-warning"><ShieldCheck size={17}/> Application administration is restricted to a dedicated administrator account.</div></div></div>
          <div className="info-footer"><ShieldCheck size={18}/><span>School names are self-reported in this prototype. The service should not be publicly deployed without further security review.</span></div>
        </>}

        {screen==='admin'&&me.user.role==='admin'&&<>
          <div className="section-top"><div><div className="eyebrow purple-text"><ShieldCheck size={14}/> RESTRICTED ACCESS</div><h1 className="page-title">Admin center <span className="title-spark">✦</span></h1><p className="page-subtitle">Welcome, Hamza. Administration settings are protected by server-side role checks.</p></div><div className="room-count"><LockKeyhole size={18}/> Admin only</div></div>
          {adminBusy&&!adminConfig&&<Spinner label="Loading private dashboard..."/>}
          <section className="stats-grid">
            <StatCard label="STUDENTS" value={prettyXp(adminOverview?.students??0)} icon={<Users size={22}/>} detail="Registered student accounts" tone="purple"/>
            <StatCard label="UNIVERSITIES" value={prettyXp(adminOverview?.schools??0)} icon={<GraduationCap size={22}/>} detail="Self-reported institutions" tone="blue"/>
            <StatCard label="COMPLETED ROOMS" value={prettyXp(adminOverview?.completed_rooms??0)} icon={<CheckCircle2 size={22}/>} detail="All student challenges" tone="green"/>
            <StatCard label="TOTAL XP" value={prettyXp(adminOverview?.xp_awarded??0)} icon={<Zap size={22}/>} detail="Awarded XP events" tone="orange"/>
          </section>
          <div className="settings-grid">
            <div className="settings-card"><div className="settings-heading"><BrainCircuit size={20}/><h2>Private AI configuration</h2></div><div className="provider-tile"><div className="provider-icon"><Sparkles size={21}/></div><div><strong>Selected provider</strong><small>{adminConfig?.selected_provider||'Loading...'}</small></div></div>
              {adminConfig&&[['Gemini API key',adminConfig.gemini_configured?'Configured · hidden':'Not configured'],['Configured Gemini model',adminConfig.ai_runtime.configured_model||'auto'],['Optional OpenAI-compat API',adminConfig.ai_runtime.openai_compat_configured?'Configured · hidden':'Not configured'],['Local Qwen via Ollama',adminConfig.ollama_model],['Hugging Face MiniLM',adminConfig.local_status?.minilm||(adminConfig.huggingface_semantic?'Enabled':'Disabled')],['Hugging Face Whisper',adminConfig.local_status?.whisper||(adminConfig.huggingface_whisper?'Enabled':'Disabled')],['Hugging Face Kokoro',adminConfig.local_status?.kokoro||(adminConfig.huggingface_kokoro?'Enabled':'Disabled')], ['Last dialogue provider', adminConfig.ai_runtime.active_provider],
                                ['Last dialogue model', adminConfig.ai_runtime.active_model || '—'],
                                ['Verified models', adminConfig.ai_runtime.verified_models.join(', ') || '—'],
                                ['Discovered models', adminConfig.ai_runtime.listed_models.slice(0, 6).join(', ') || '—'],
                                ['Last successful inference', adminConfig.ai_runtime.last_success || '—'],
                                ['Inference latency (avg / p50 / p95)', adminConfig.ai_runtime.successes ? `${adminConfig.ai_runtime.average_ms} / ${adminConfig.ai_runtime.p50_ms ?? adminConfig.ai_runtime.average_ms} / ${adminConfig.ai_runtime.p95_ms ?? adminConfig.ai_runtime.average_ms} ms` : '—'],
                                ['AI fallbacks (rate)', `${adminConfig.ai_runtime.fallbacks} (${adminConfig.ai_runtime.fallback_rate_pct ?? 0}%)`],
                                ['Cloud tokens (in / out)', adminConfig.ai_runtime.tokens_in || adminConfig.ai_runtime.tokens_out ? `${adminConfig.ai_runtime.tokens_in ?? 0} / ${adminConfig.ai_runtime.tokens_out ?? 0}` : '—'],
                                ['Dialogue turns (AI / offline)', `${adminConfig.dialogue?.llm_turns ?? 0} / ${adminConfig.dialogue?.offline_turns ?? 0}`],
                                ['Clarifications / corrections', `${adminConfig.dialogue?.clarification ?? 0} / ${adminConfig.dialogue?.correction ?? 0}`],
                                ['Stalled / repetitions prevented', `${adminConfig.dialogue?.stalled ?? 0} / ${adminConfig.dialogue?.repetition_prevented ?? 0}`],
                                ['Active inference queue', adminConfig.workers ? `net ${adminConfig.workers['ai-network']?.active ?? 0}/${adminConfig.workers['ai-network']?.capacity ?? 4} · stt ${adminConfig.workers.whisper?.active ?? 0}/1 · tts ${adminConfig.workers.kokoro?.active ?? 0}/1` : '—'],
                                ['Voice avg latency (STT / TTS / cache)', adminConfig.voice_metrics ? `${adminConfig.voice_metrics.whisper_avg_ms} ms / ${adminConfig.voice_metrics.kokoro_avg_ms} ms / ${adminConfig.voice_metrics.kokoro_cache_hits} hits` : '—'],
                                ['Recent AI errors', adminConfig.ai_runtime.recent_errors.slice(-3).map(row => row.model + ' ' + row.error).join(', ') || '—'],
                                ['Loaded local models', Object.keys(adminConfig.local_loaded).filter(key => adminConfig.local_loaded[key]).join(', ') || '—'],
                                ['System resources', adminConfig.system ? `${adminConfig.system.rss_mb ?? '—'} MB RAM · ${adminConfig.system.cpu_cores ?? '—'} cores · ${adminConfig.system.disk_free_gb ?? '—'} GB free` : '—'],
                                ['Database health', (adminOverview?.database_ok ? 'OK' : 'Check required') + (adminConfig.system?.db_size_kb ? ` (${adminConfig.system.db_size_kb} KB)` : '')],
                                ['Active sign-in sessions', String(adminOverview?.active_sessions ?? '—')]].map(([k,v])=><div className="setting-row" key={k}><span>{k}</span><strong>{v}</strong></div>)}
              <div className="setting-warning"><LockKeyhole size={17}/> API keys are never sent to the browser, even for Hamza. Edit server-side .env locally and restart to change providers.</div>
            </div>
            <div className="settings-card"><div className="settings-heading"><LockKeyhole size={20}/><h2>Admin password</h2></div><p className="muted-copy">Change the generated password. This signs out all current Hamza sessions.</p>
              <form className="auth-form admin-password-form" onSubmit={updateAdminPassword}>
                <div className="field"><label>Current password</label><input type="password" autoComplete="current-password" value={adminPass.current} onChange={e=>setAdminPass({...adminPass,current:e.target.value})} required/></div>
                <div className="field"><label>New strong password</label><input type="password" minLength={20} autoComplete="new-password" value={adminPass.next} onChange={e=>setAdminPass({...adminPass,next:e.target.value})} required/></div>
                <div className="field"><label>Confirm new password</label><input type="password" minLength={20} autoComplete="new-password" value={adminPass.confirmation} onChange={e=>setAdminPass({...adminPass,confirmation:e.target.value})} required/></div>
                <button className="primary-btn" disabled={adminBusy}>{adminBusy?'Updating...':'Change admin password'} <ArrowRight size={17}/></button>
              </form>
            </div>
          </div>
        </>}
      </div>
    </div>
    {toast&&<Toast text={toast} onClose={()=>setToast('')}/>}
  </div>;
}
