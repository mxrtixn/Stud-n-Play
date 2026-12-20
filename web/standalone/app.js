FQ.define('page',function(require,module,exports){
'use client';
"use strict";
var __createBinding = (this && this.__createBinding) || (Object.create ? (function(o, m, k, k2) {
    if (k2 === undefined) k2 = k;
    var desc = Object.getOwnPropertyDescriptor(m, k);
    if (!desc || ("get" in desc ? !m.__esModule : desc.writable || desc.configurable)) {
      desc = { enumerable: true, get: function() { return m[k]; } };
    }
    Object.defineProperty(o, k2, desc);
}) : (function(o, m, k, k2) {
    if (k2 === undefined) k2 = k;
    o[k2] = m[k];
}));
var __setModuleDefault = (this && this.__setModuleDefault) || (Object.create ? (function(o, v) {
    Object.defineProperty(o, "default", { enumerable: true, value: v });
}) : function(o, v) {
    o["default"] = v;
});
var __importStar = (this && this.__importStar) || (function () {
    var ownKeys = function(o) {
        ownKeys = Object.getOwnPropertyNames || function (o) {
            var ar = [];
            for (var k in o) if (Object.prototype.hasOwnProperty.call(o, k)) ar[ar.length] = k;
            return ar;
        };
        return ownKeys(o);
    };
    return function (mod) {
        if (mod && mod.__esModule) return mod;
        var result = {};
        if (mod != null) for (var k = ownKeys(mod), i = 0; i < k.length; i++) if (k[i] !== "default") __createBinding(result, mod, k[i]);
        __setModuleDefault(result, mod);
        return result;
    };
})();
Object.defineProperty(exports, "__esModule", { value: true });
exports.default = Page;
const react_1 = __importStar(require("react"));
const lucide_react_1 = require("lucide-react");
const api_1 = require("@/lib/api");
const BRAND = 'Stud’n Play';
const modeData = {
    vocabulary: { name: 'Word Quest', subtitle: 'Build a correct sentence', detail: 'Arrange generated word tiles into meaningful English.', emoji: '🧩', xp: '70+ XP' },
    adventure: { name: 'Free Adventure', subtitle: 'Your choices matter', detail: 'Answer naturally and solve realistic situations.', emoji: '✨', xp: '110+ XP' },
    voice: { name: 'Voice Challenge', subtitle: 'Speak with confidence', detail: 'Answer aloud through your microphone.', emoji: '🎙️', xp: '155+ XP' }
};
const defaultStats = { xp: 0, weekly_xp: 0, rooms_completed: 0, words_learned: 0, rankings: { class: null, school: null, national: null } };
const countries = ['Morocco', 'France', 'Algeria', 'Tunisia', 'United States', 'United Kingdom', 'Canada', 'Spain', 'Germany', 'Other'];
function Logo({ small = false }) {
    return react_1.default.createElement("div", { className: 'brand ' + (small ? 'brand-small' : '') },
        react_1.default.createElement("img", { className: "stud-logo", src: "/assets/stud-logo.png", alt: "" }),
        react_1.default.createElement("span", { className: "brand-word" },
            "Stud’n ",
            react_1.default.createElement("span", null, "Play"),
            react_1.default.createElement("b", null, ".")));
}
function Avatar({ name, size = '' }) {
    return react_1.default.createElement("div", { className: 'avatar ' + size }, (0, api_1.initials)(name || 'Student'));
}
function Spinner({ label = 'Loading...' }) {
    return react_1.default.createElement("div", { className: "loading-screen" },
        react_1.default.createElement("div", { className: "pulse-ring" },
            react_1.default.createElement(lucide_react_1.Sparkles, { size: 25 })),
        react_1.default.createElement("div", null, label));
}
function Difficulty({ value }) {
    const level = value.startsWith('A') ? 'easy' : value.startsWith('B') ? 'medium' : 'advanced';
    return react_1.default.createElement("span", { className: 'difficulty difficulty-' + level },
        value,
        " \u00B7 ",
        level === 'easy' ? 'Beginner' : level === 'medium' ? 'Intermediate' : 'Advanced');
}
function Toast({ text, onClose }) {
    (0, react_1.useEffect)(() => { const t = setTimeout(onClose, 6000); return () => clearTimeout(t); }, [text, onClose]);
    return react_1.default.createElement("div", { className: "toast" },
        react_1.default.createElement(lucide_react_1.Info, { size: 18 }),
        react_1.default.createElement("span", null, text),
        react_1.default.createElement("button", { onClick: onClose, "aria-label": "Dismiss" },
            react_1.default.createElement(lucide_react_1.X, { size: 16 })));
}
function AuthPage({ onSuccess }) {
    const [tab, setTab] = (0, react_1.useState)('signup');
    const [busy, setBusy] = (0, react_1.useState)(false);
    const [error, setError] = (0, react_1.useState)('');
    const [form, setForm] = (0, react_1.useState)({ name: '', email: '', password: '', country: 'Morocco', institution: '', major: '', class_code: '' });
    const update = (key, value) => setForm(prev => ({ ...prev, [key]: value }));
    async function submit(e) {
        e.preventDefault();
        setBusy(true);
        setError('');
        try {
            await (0, api_1.post)(tab === 'login' ? '/auth/login' : '/auth/signup', tab === 'login' ? { email: form.email, password: form.password } : form);
            await onSuccess();
        }
        catch (err) {
            setError(err.message);
        }
        finally {
            setBusy(false);
        }
    }
    return react_1.default.createElement("main", { className: "auth-layout" },
        react_1.default.createElement("div", { className: "auth-left" },
            react_1.default.createElement("div", { className: "auth-top" },
                react_1.default.createElement(Logo, null),
                react_1.default.createElement("span", { className: "auth-top-tag" },
                    react_1.default.createElement("span", { className: "status-dot" }),
                    " Your adventure starts here")),
            react_1.default.createElement("div", { className: "auth-story" },
                react_1.default.createElement("span", { className: "eyebrow" },
                    react_1.default.createElement(lucide_react_1.Sparkles, { size: 15 }),
                    " THE FUTURE OF LEARNING ENGLISH"),
                react_1.default.createElement("h1", null,
                    "Don't just learn English.",
                    react_1.default.createElement("br", null),
                    react_1.default.createElement("em", null, "Live it.")),
                react_1.default.createElement("p", null, "Real-life adventures. Real conversations. A whole new way to grow your confidence \u2014 one room at a time."),
                react_1.default.createElement("div", { className: "auth-highlights" },
                    react_1.default.createElement("div", null,
                        react_1.default.createElement("div", { className: "highlight-icon purple" },
                            react_1.default.createElement(lucide_react_1.MessageCircle, { size: 20 })),
                        react_1.default.createElement("span", null,
                            react_1.default.createElement("strong", null, "Real conversations"),
                            react_1.default.createElement("small", null, "Stories that adapt to your choices"))),
                    react_1.default.createElement("div", null,
                        react_1.default.createElement("div", { className: "highlight-icon orange" },
                            react_1.default.createElement(lucide_react_1.Mic, { size: 20 })),
                        react_1.default.createElement("span", null,
                            react_1.default.createElement("strong", null, "Speak it out loud"),
                            react_1.default.createElement("small", null, "Voice-based challenges"))),
                    react_1.default.createElement("div", null,
                        react_1.default.createElement("div", { className: "highlight-icon green" },
                            react_1.default.createElement(lucide_react_1.Trophy, { size: 20 })),
                        react_1.default.createElement("span", null,
                            react_1.default.createElement("strong", null, "Rise on the leaderboard"),
                            react_1.default.createElement("small", null, "Compete with your campus"))))),
            react_1.default.createElement("div", { className: "auth-card-preview" },
                react_1.default.createElement("span", { className: "preview-float p-f1" }, "\u2708\uFE0F"),
                react_1.default.createElement("span", { className: "preview-float p-f2" }, "\u2615"),
                react_1.default.createElement("span", { className: "preview-float p-f3" }, "\uD83C\uDF93"),
                react_1.default.createElement("div", { className: "preview-badge" },
                    react_1.default.createElement("span", { className: "live-dot" }),
                    " LIVE SCENARIO"),
                react_1.default.createElement("strong", null, "Lost at the Airport"),
                react_1.default.createElement("p", null, "\u201CExcuse me, I think I've lost my luggage...\u201D"),
                react_1.default.createElement("div", { className: "preview-bottom" },
                    react_1.default.createElement("span", null,
                        react_1.default.createElement(lucide_react_1.Zap, { size: 15 }),
                        " +120 XP"),
                    react_1.default.createElement("span", null,
                        "REAL-LIFE PRACTICE ",
                        react_1.default.createElement(lucide_react_1.ChevronRight, { size: 15 })))),
            react_1.default.createElement("div", { className: "auth-foot" }, "\u00A9 2026 Stud’n Play \u00B7 Learn by living it.")),
        react_1.default.createElement("div", { className: "auth-right" },
            react_1.default.createElement("div", { className: "auth-form-wrap" },
                react_1.default.createElement("div", { className: "form-top-icon" },
                    react_1.default.createElement(lucide_react_1.WandSparkles, { size: 24 })),
                react_1.default.createElement("h2", null, tab === 'signup' ? 'Your next chapter starts here.' : 'Welcome back, explorer.'),
                react_1.default.createElement("p", null, tab === 'signup' ? 'Join the adventure and start speaking with confidence.' : 'Pick up where you left off and keep your streak going.'),
                react_1.default.createElement("div", { className: "auth-tabs" },
                    react_1.default.createElement("button", { className: tab === 'signup' ? 'selected' : '', onClick: () => { setTab('signup'); setError(''); } }, "Create account"),
                    react_1.default.createElement("button", { className: tab === 'login' ? 'selected' : '', onClick: () => { setTab('login'); setError(''); } }, "Sign in")),
                react_1.default.createElement("form", { onSubmit: submit, className: "auth-form" },
                    tab === 'signup' && react_1.default.createElement("div", { className: "field" },
                        react_1.default.createElement("label", null, "Your name"),
                        react_1.default.createElement("input", { value: form.name, onChange: e => update('name', e.target.value), placeholder: "Alex Morgan", autoComplete: "name", minLength: 2, maxLength: 70, required: true })),
                    react_1.default.createElement("div", { className: "field" },
                        react_1.default.createElement("label", null, tab === 'login' ? 'Email or admin username' : 'Email address'),
                        react_1.default.createElement("input", { type: tab === 'login' ? 'text' : 'email', value: form.email, onChange: e => update('email', e.target.value), placeholder: tab === 'login' ? 'student@email.com or Hamza' : 'you@university.edu', autoComplete: "username", required: true })),
                    react_1.default.createElement("div", { className: "field" },
                        react_1.default.createElement("label", null, "Password"),
                        react_1.default.createElement("input", { type: "password", value: form.password, onChange: e => update('password', e.target.value), placeholder: tab === 'signup' ? '8 characters minimum' : 'Enter your password', autoComplete: tab === 'signup' ? 'new-password' : 'current-password', minLength: 8, required: true })),
                    tab === 'signup' && react_1.default.createElement(react_1.default.Fragment, null,
                        react_1.default.createElement("div", { className: "field" },
                            react_1.default.createElement("label", null, "Country"),
                            react_1.default.createElement("div", { className: "select-wrap" },
                                react_1.default.createElement("select", { value: form.country, onChange: e => update('country', e.target.value) }, countries.map(c => react_1.default.createElement("option", { key: c }, c))),
                                react_1.default.createElement(lucide_react_1.ChevronDown, { size: 16 }))),
                        react_1.default.createElement("div", { className: "field" },
                            react_1.default.createElement("label", null, "University or school"),
                            react_1.default.createElement("input", { value: form.institution, onChange: e => update('institution', e.target.value), placeholder: "e.g. ESTBM, ENSIAS, EMI", list: "school-codes", required: true }),
                            react_1.default.createElement("datalist", { id: "school-codes" },
                                react_1.default.createElement("option", { value: "ESTBM" }),
                                react_1.default.createElement("option", { value: "ENSIAS" }),
                                react_1.default.createElement("option", { value: "EMI" })),
                            react_1.default.createElement("small", null, "Use the same institution abbreviation as your classmates, e.g. ESTBM, ENSIAS or EMI.")),
                        react_1.default.createElement("div", { className: "two-fields" },
                            react_1.default.createElement("div", { className: "field" },
                                react_1.default.createElement("label", null, "Major / program"),
                                react_1.default.createElement("input", { value: form.major, onChange: e => update('major', e.target.value), placeholder: "e.g. IDIA, GL, GI", list: "major-codes", required: true }),
                                react_1.default.createElement("datalist", { id: "major-codes" },
                                    react_1.default.createElement("option", { value: "IDIA" }),
                                    react_1.default.createElement("option", { value: "GL" }),
                                    react_1.default.createElement("option", { value: "GI" }))),
                            react_1.default.createElement("div", { className: "field" },
                                react_1.default.createElement("label", null,
                                    "Class code ",
                                    react_1.default.createElement("i", null, "optional")),
                                react_1.default.createElement("input", { value: form.class_code, onChange: e => update('class_code', e.target.value), placeholder: "CS-2026", maxLength: 40 }))),
                        react_1.default.createElement("div", { className: "form-note" },
                            react_1.default.createElement(lucide_react_1.ShieldCheck, { size: 17 }),
                            react_1.default.createElement("span", null, "School information is self-reported in this prototype. Official verification is not yet implemented."))),
                    error && react_1.default.createElement("div", { className: "error-box" },
                        react_1.default.createElement(lucide_react_1.Info, { size: 16 }),
                        error),
                    react_1.default.createElement("button", { className: "primary-btn auth-submit", disabled: busy }, busy ? react_1.default.createElement(react_1.default.Fragment, null,
                        react_1.default.createElement(lucide_react_1.Loader2, { className: "spin", size: 18 }),
                        " Working...") : react_1.default.createElement(react_1.default.Fragment, null,
                        tab === 'signup' ? 'Start my adventure' : 'Sign in to Stud’n Play',
                        react_1.default.createElement(lucide_react_1.ArrowRight, { size: 18 })))),
                react_1.default.createElement("p", { className: "auth-small" }, "Built for students who want to use English in the real world."))));
}
function RoomCard({ room, onOpen }) {
    return react_1.default.createElement("button", { className: 'room-card theme-' + room.color, onClick: onOpen },
        react_1.default.createElement("div", { className: "room-visual" },
            react_1.default.createElement("div", { className: "ambient-glow" }),
            react_1.default.createElement("div", { className: "visual-grid" }),
            react_1.default.createElement("span", { className: "visual-emoji" }, room.icon),
            react_1.default.createElement("span", { className: "room-category" },
                modeData[room.mode].emoji,
                " ",
                modeData[room.mode].name)),
        react_1.default.createElement("div", { className: "room-card-content" },
            react_1.default.createElement("div", { className: "room-card-title" },
                react_1.default.createElement("h3", null, room.title),
                react_1.default.createElement(lucide_react_1.ArrowRight, { size: 18 })),
            react_1.default.createElement("p", null, room.description),
            react_1.default.createElement("div", { className: "room-metadata" },
                react_1.default.createElement(Difficulty, { value: room.difficulty }),
                react_1.default.createElement("span", null,
                    react_1.default.createElement(lucide_react_1.Clock3, { size: 14 }),
                    room.minutes,
                    " min"))));
}
function StatCard({ label, value, icon, detail, tone }) {
    return react_1.default.createElement("div", { className: "stat-card" },
        react_1.default.createElement("div", { className: 'stat-icon ' + tone }, icon),
        react_1.default.createElement("span", { className: "stat-label" }, label),
        react_1.default.createElement("strong", null, value),
        react_1.default.createElement("small", null, detail));
}
function SideNav({ screen, navigate, me, onLogout, mobileOpen, closeMobile }) {
    const groups = [
        { heading: 'DISCOVER', items: [{ key: 'dashboard', label: 'Dashboard', icon: lucide_react_1.Home }, { key: 'rooms', label: 'Explore rooms', icon: lucide_react_1.Compass }, { key: 'leaderboard', label: 'Leaderboards', icon: lucide_react_1.Trophy }] },
        { heading: 'YOUR LEARNING', items: [{ key: 'vocabulary', label: 'My vocabulary', icon: lucide_react_1.BookOpen }, { key: 'settings', label: 'My profile', icon: lucide_react_1.Settings2 }] },
        ...(me.user.role === 'admin' ? [{ heading: 'ADMINISTRATION', items: [{ key: 'admin', label: 'Admin center', icon: lucide_react_1.ShieldCheck }] }] : [])
    ];
    return react_1.default.createElement(react_1.default.Fragment, null,
        react_1.default.createElement("div", { className: 'mobile-scrim ' + (mobileOpen ? 'visible' : ''), onClick: closeMobile }),
        react_1.default.createElement("aside", { className: 'sidebar ' + (mobileOpen ? 'mobile-open' : '') },
            react_1.default.createElement("div", { className: "sidebar-head" },
                react_1.default.createElement(Logo, null),
                react_1.default.createElement("button", { className: "mobile-close icon-button", onClick: closeMobile },
                    react_1.default.createElement(lucide_react_1.X, { size: 19 }))),
            react_1.default.createElement("div", { className: "sidebar-nav" }, groups.map(group => react_1.default.createElement("div", { key: group.heading, className: "nav-group" },
                react_1.default.createElement("span", { className: "nav-heading" }, group.heading),
                group.items.map(item => react_1.default.createElement("button", { key: item.key, className: 'nav-item ' + (screen === item.key || (item.key === 'rooms' && ['details', 'play'].includes(screen)) ? 'active' : ''), onClick: () => { navigate(item.key); closeMobile(); } },
                    react_1.default.createElement(item.icon, { size: 19 }),
                    item.label,
                    item.key === 'rooms' && react_1.default.createElement("span", { className: "nav-pill" }, "NEW")))))),
            react_1.default.createElement("div", { className: "sidebar-bottom" },
                react_1.default.createElement("div", { className: "sidebar-motivation" },
                    react_1.default.createElement("span", { className: "motivation-icon" }, "\u2726"),
                    react_1.default.createElement("strong", null, "Small steps, big progress."),
                    react_1.default.createElement("p", null, "Every conversation makes you more confident.")),
                react_1.default.createElement("div", { className: "sidebar-account" },
                    react_1.default.createElement(Avatar, { name: me.user.name }),
                    react_1.default.createElement("div", null,
                        react_1.default.createElement("strong", null, me.user.name),
                        react_1.default.createElement("small", null, me.user.major)),
                    react_1.default.createElement("button", { title: "Log out", className: "icon-button", onClick: onLogout },
                        react_1.default.createElement(lucide_react_1.LogOut, { size: 18 }))))));
}
function Page() {
    const [me, setMe] = (0, react_1.useState)(null);
    const [loading, setLoading] = (0, react_1.useState)(true);
    const [rooms, setRooms] = (0, react_1.useState)([]);
    const [features, setFeatures] = (0, react_1.useState)(null);
    const [adminConfig, setAdminConfig] = (0, react_1.useState)(null);
    const [adminOverview, setAdminOverview] = (0, react_1.useState)(null);
    const [adminBusy, setAdminBusy] = (0, react_1.useState)(false);
    const [adminPass, setAdminPass] = (0, react_1.useState)({ current: '', next: '', confirmation: '' });
    const [screen, setScreen] = (0, react_1.useState)('dashboard');
    const [mobileOpen, setMobileOpen] = (0, react_1.useState)(false);
    const [toast, setToast] = (0, react_1.useState)('');
    const [search, setSearch] = (0, react_1.useState)('');
    const [filter, setFilter] = (0, react_1.useState)('All rooms');
    const [chosenRoom, setChosenRoom] = (0, react_1.useState)(null);
    const [chosenTiles, setChosenTiles] = (0, react_1.useState)([]);
    const [speechReady, setSpeechReady] = (0, react_1.useState)(false);
    const [voiceProof, setVoiceProof] = (0, react_1.useState)('');
    const [style, setStyle] = (0, react_1.useState)('ranked');
    const [reviewQuestion, setReviewQuestion] = (0, react_1.useState)(null);
    const [reviewResult, setReviewResult] = (0, react_1.useState)(null);
    const [reviewBusy, setReviewBusy] = (0, react_1.useState)(false);
    const [levelFilter, setLevelFilter] = (0, react_1.useState)('All levels');
    const [answerCorrect, setAnswerCorrect] = (0, react_1.useState)(null);
    const [session, setSession] = (0, react_1.useState)(null);
    const [draft, setDraft] = (0, react_1.useState)('');
    const [sending, setSending] = (0, react_1.useState)(false);
    const [hint, setHint] = (0, react_1.useState)('');
    const [feedback, setFeedback] = (0, react_1.useState)('');
    const [muted, setMuted] = (0, react_1.useState)(false);
    const [recording, setRecording] = (0, react_1.useState)(false);
    const [micBusy, setMicBusy] = (0, react_1.useState)(false);
    const micGeneration = (0, react_1.useRef)(0);
    const [lbScope, setLbScope] = (0, react_1.useState)('school');
    const [lbPeriod, setLbPeriod] = (0, react_1.useState)('week');
    const [lbData, setLbData] = (0, react_1.useState)(null);
    const [lbBusy, setLbBusy] = (0, react_1.useState)(false);
    const chatBottom = (0, react_1.useRef)(null);
    const recognition = (0, react_1.useRef)(null);
    const recorder = (0, react_1.useRef)(null);
    (0, react_1.useEffect)(() => {
        if (screen !== 'play' || !me || !session) return;
        try { sessionStorage.setItem('stud-play-room:' + me.user.id, session.id); } catch {}
    }, [screen, me?.user.id, session?.id]);
    (0, react_1.useEffect)(() => {
        return () => {
            micGeneration.current++;
            const media = recorder.current;
            if (media?.state === 'recording') media.stop();
            try { recognition.current?.stop(); } catch {}
        };
    }, [screen, session?.id]);
    (0, react_1.useEffect)(() => { setRecording(false); setMicBusy(false); }, [screen, session?.id]);
    const loadAuth = (0, react_1.useCallback)(async () => {
        try {
            const data = await (0, api_1.api)('/me');
            setMe(data);
            const [roomList, capabilityData] = await Promise.all([(0, api_1.api)('/rooms'), (0, api_1.api)('/features')]);
            setRooms(roomList.rooms);
            setFeatures(capabilityData);
            try {
                const saved = sessionStorage.getItem('stud-play-room:' + data.user.id);
                if (saved) {
                    const result = await (0, api_1.api)('/sessions/' + encodeURIComponent(saved));
                    setSession(result.session);
                    setChosenRoom(result.room);
                    const last = result.session.feedback_log.at(-1);
                    setFeedback(last?.feedback || '');
                    setAnswerCorrect(last?.correct ?? null);
                    setScreen('play');
                }
            } catch (error) {
                if (error.status !== 404) setToast(error.message);
            }
        }
        catch (e) {
            if(e.status===401)setMe(null);else setToast(e.message);
        }
        finally {
            setLoading(false);
        }
    }, []);
    (0, react_1.useEffect)(() => { void loadAuth(); }, [loadAuth]);
    const refreshMe = (0, react_1.useCallback)(async () => { try {
        const data = await (0, api_1.api)('/me');
        setMe(data);
    }
    catch { /* authentication state handled elsewhere */ } }, []);
    (0, react_1.useEffect)(() => { if (screen === 'leaderboard' && me) {
        setLbBusy(true);
        (0, api_1.api)(`/leaderboards?scope=${lbScope}&period=${lbPeriod}`).then(setLbData).catch(e => setToast(e.message)).finally(() => setLbBusy(false));
    } }, [screen, lbScope, lbPeriod, me?.user.id]);
    (0, react_1.useEffect)(() => { chatBottom.current?.scrollIntoView({ behavior: 'smooth', block: 'end' }); }, [session?.history.length]);
    (0, react_1.useEffect)(() => {
        if (screen !== 'admin' || me?.user.role !== 'admin')
            return;
        setAdminBusy(true);
        Promise.all([(0, api_1.api)('/admin/config'), (0, api_1.api)('/admin/overview')])
            .then(([config, overview]) => { setAdminConfig(config); setAdminOverview(overview); })
            .catch(e => setToast(e.message)).finally(() => setAdminBusy(false));
    }, [screen, me?.user.id, me?.user.role]);
    async function updateAdminPassword(e) {
        e.preventDefault();
        if (adminPass.next !== adminPass.confirmation) {
            setToast('The new passwords do not match.');
            return;
        }
        setAdminBusy(true);
        try {
            await (0, api_1.post)('/admin/password', { current_password: adminPass.current, new_password: adminPass.next });
            setAdminPass({ current: '', next: '', confirmation: '' });
            setToast('Password updated. Please sign in again.');
            setMe(null);
            setSession(null);
            setScreen('dashboard');
            setAdminConfig(null);
            setAdminOverview(null);
        }
        catch (e) {
            setToast(e.message);
        }
        finally {
            setAdminBusy(false);
        }
    }
    function openRoom(room) { setStyle(room.mode === 'voice' && !features?.server_transcription ? 'practice' : 'ranked'); setVoiceProof(''); setChosenRoom(room); setChosenTiles([]); setSpeechReady(false); setAnswerCorrect(null); setScreen('details'); setSession(null); setHint(''); setFeedback(''); }
    async function startRoom() {
        if (!chosenRoom)
            return;
        setSending(true);
        try {
            const result = await (0, api_1.post)('/sessions/start', { room_id: chosenRoom.id, play_style: style });
            setSession(result.session);
            setScreen('play');
            setDraft('');
            setChosenTiles([]);
            setSpeechReady(false);
            setAnswerCorrect(null);
            setFeedback('');
            setHint('');
        }
        catch (e) {
            setToast(e.message);
        }
        finally {
            setSending(false);
        }
    }
    async function restoreSession(id, roomId) {
        try {
            const result = await (0, api_1.api)(`/sessions/${id}`);
            setSession(result.session);
            setChosenRoom(rooms.find(r => r.id === roomId) || result.room);
            setChosenTiles([]);
            setSpeechReady(false);
            setAnswerCorrect(null);
            setScreen('play');
        }
        catch (e) {
            setToast(e.message);
        }
    }
    async function send() {
        if (!session || session.status !== 'active' || sending)
            return;
        const wordMode = session.mode === 'vocabulary';
        if (wordMode && !chosenTiles.length)
            return;
        const actual = draft.trim();
        if (!wordMode && !actual)
            return;
        if (session.mode === 'voice' && !speechReady) {
            setToast('Record your answer using the microphone first.');
            return;
        }
        setSending(true);
        setHint('');
        try {
            const payload = wordMode ? { source: 'tiles', tile_ids: chosenTiles } : { source: session.mode === 'voice' ? 'speech' : 'text', text: actual, voice_proof: voiceProof };
            const res = await (0, api_1.post)(`/sessions/${session.id}/message`, {...payload, expected_turn:session.turns});
            setSession(res.session);
            setFeedback(res.feedback || '');
            setAnswerCorrect(res.correct);
            if (res.correct && wordMode)
                setChosenTiles([]);
            if (!wordMode) {
                setDraft('');
                setSpeechReady(false);
                setVoiceProof('');
            }
            if (res.notice)
                setToast(res.notice);
            if (res.session.mode === 'voice' && !muted)
                void speakReply(res.reply);
            if (res.session.status === 'completed')
                void refreshMe();
            if (res.session.status === 'expired')
                setToast('Turn limit reached. Try this situation again!');
        }
        catch (e) {
            setToast(e.message);
            try {
                const saved=await (0,api_1.api)(`/sessions/${session.id}`);
                if(saved.session.turns>session.turns){setSession(saved.session);setChosenTiles([]);setDraft('');setSpeechReady(false);setVoiceProof('');const last=saved.session.feedback_log.at(-1);setFeedback(last?.feedback||'');setAnswerCorrect(last?.correct??null);void refreshMe();setToast('Reconnected to your saved room progress.');}
            } catch { /* preserve answer for retry */ }
        }
        finally {
            setSending(false);
        }
    }
    async function askHint() {
        if (!session || session.status !== 'active' || sending)
            return;
        try {
            const res = await (0, api_1.post)(`/sessions/${session.id}/hint`, {});
            setHint(res.hint);
            setSession(current => current?.id === res.session.id && current.turns === res.session.turns ? res.session : current);
        }
        catch (e) {
            setToast(e.message);
        }
    }
    async function speakReply(text) {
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
            const w = window;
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
        let stream;
        let timer;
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
            const parts = [];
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
                    const res = await (0, api_1.api)('/voice/transcribe?session_id=' + encodeURIComponent(sessionId), { method: 'POST', body: form });
                    if (!current()) return;
                    setDraft(res.text);
                    setVoiceProof(res.voice_proof || '');
                    setSpeechReady(Boolean(res.text.trim()));
                    setToast('Transcription ready. Press Send to submit it.');
                } catch (error) {
                    if (!current()) return;
                    setToast(error.message);
                    if (session.play_style === 'practice' && error.status === 503) browserSpeech();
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
            if (current() && !permissionExpired) setToast(error.name === 'NotAllowedError'
                ? 'Microphone permission was denied. Allow access in browser settings and retry.'
                : 'No working microphone or compatible recording format was found.');
        } finally {
            clearTimeout(permissionTimer);
            if (current() && !permissionExpired) setMicBusy(false);
        }
    }
    async function logout() { try {
        await (0, api_1.post)('/auth/logout', {});
    }
    catch { /* reset UI anyway */ } setMe(null); setSession(null); setReviewQuestion(null); setReviewResult(null); setAdminConfig(null); setAdminOverview(null); setScreen('dashboard'); }
    const navigate = (destination) => { if (destination === 'admin' && me?.user.role !== 'admin')
        return; setScreen(destination); setMobileOpen(false); };
    async function beginReview() { setReviewBusy(true); setReviewResult(null); try {
        const res = await (0, api_1.post)('/reviews/start', {});
        setReviewQuestion(res.question);
        if (!res.question)
            setToast('All caught up! Come back when more words are due.');
    }
    catch (e) {
        setToast(e.message);
    }
    finally {
        setReviewBusy(false);
    } }
    async function submitReview(choice) { if (!reviewQuestion || reviewBusy)
        return; setReviewBusy(true); try {
        const res = await (0, api_1.post)('/reviews/answer', { id: reviewQuestion.id, choice });
        setReviewResult(res);
        setReviewQuestion(null);
        void refreshMe();
    }
    catch (e) {
        setToast(e.message);
    }
    finally {
        setReviewBusy(false);
    } }
    if (loading)
        return react_1.default.createElement(Spinner, { label: "Preparing your adventure..." });
    if (!me)
        return react_1.default.createElement(AuthPage, { onSuccess: loadAuth });
    const stats = me.stats;
    const due = (me.reviews || []).filter(w => w.due).length;
    const playerLevel = 1 + Math.floor(stats.xp / 300);
    const levelProgress = stats.xp % 300;
    const nextRoom = rooms.find(r => !me.recent.some(a => a.room_id === r.id && a.status === 'completed')) || rooms[0];
    const firstName = me.user.name.split(' ')[0];
    const filteredRooms = rooms.filter(room => (filter === 'All rooms' || room.mode === filter) && (levelFilter === 'All levels' || room.difficulty === levelFilter) && (room.title + ' ' + room.description + ' ' + room.category + ' ' + modeData[room.mode].name).toLowerCase().includes(search.toLowerCase()));
    const categories = [{ key: 'All rooms', label: 'All rooms' }, { key: 'vocabulary', label: '🧩 Word Quest' }, { key: 'adventure', label: '✨ Free Adventure' }, { key: 'voice', label: '🎙️ Voice Challenge' }];
    return react_1.default.createElement("div", { className: "app-shell" },
        react_1.default.createElement(SideNav, { screen: screen, navigate: navigate, me: me, onLogout: logout, mobileOpen: mobileOpen, closeMobile: () => setMobileOpen(false) }),
        react_1.default.createElement("div", { className: "main-shell" },
            react_1.default.createElement("header", { className: "topbar" },
                react_1.default.createElement("div", { className: "topbar-left" },
                    react_1.default.createElement("button", { className: "mobile-menu icon-button", onClick: () => setMobileOpen(true) },
                        react_1.default.createElement(lucide_react_1.Menu, { size: 23 })),
                    react_1.default.createElement("span", { className: "breadcrumb" },
                        "YOUR SPACE ",
                        react_1.default.createElement(lucide_react_1.ChevronRight, { size: 15 }),
                        " ",
                        react_1.default.createElement("strong", null, screen === 'details' ? 'Room details' : screen === 'play' ? 'In a room' : screen === 'rooms' ? 'Explore rooms' : screen === 'leaderboard' ? 'Leaderboards' : screen === 'vocabulary' ? 'Vocabulary' : screen === 'settings' ? 'My profile' : screen === 'admin' ? 'Admin center' : 'Dashboard'))),
                react_1.default.createElement("div", { className: "topbar-right" },
                    react_1.default.createElement("div", { className: "v4-streak", title: "Consecutive practice days" },
                        "\uD83D\uDD25 ",
                        stats.streak || 0),
                    react_1.default.createElement("div", { className: "topbar-xp" },
                        react_1.default.createElement(lucide_react_1.Zap, { size: 16 }),
                        react_1.default.createElement("strong", null,
                            (0, api_1.prettyXp)(stats.xp),
                            " XP")),
                    react_1.default.createElement("div", { className: "topbar-divider" }),
                    react_1.default.createElement(Avatar, { name: me.user.name, size: "avatar-sm" }),
                    react_1.default.createElement("span", { className: "topbar-first" }, firstName))),
            react_1.default.createElement("div", { className: "page-container" },
                screen === 'dashboard' && react_1.default.createElement(react_1.default.Fragment, null,
                    react_1.default.createElement("div", { className: "section-top" },
                        react_1.default.createElement("div", null,
                            react_1.default.createElement("div", { className: "eyebrow purple-text" },
                                react_1.default.createElement("span", { className: "mini-dot" }),
                                " YOUR JOURNEY"),
                            react_1.default.createElement("h1", { className: "page-title" },
                                "Hey, ",
                                firstName,
                                " ",
                                react_1.default.createElement("span", { className: "wave" }, "\uD83D\uDC4B")),
                            react_1.default.createElement("p", { className: "page-subtitle" }, "Ready for another adventure? Your English journey continues here.")),
                        react_1.default.createElement("div", { className: "today-pill" },
                            react_1.default.createElement("span", { className: "live-dot" }),
                            " KEEP THE MOMENTUM")),
                    react_1.default.createElement("section", { className: "hero-banner" },
                        react_1.default.createElement("div", { className: "hero-copy" },
                            react_1.default.createElement("div", { className: "hero-kicker" },
                                react_1.default.createElement(lucide_react_1.Sparkles, { size: 15 }),
                                " YOUR WORLD IS YOUR CLASSROOM"),
                            react_1.default.createElement("h2", null,
                                "Learn English by",
                                react_1.default.createElement("br", null),
                                react_1.default.createElement("em", null, "living the story.")),
                            react_1.default.createElement("p", null, "Step into everyday situations, make real decisions and grow your confidence one conversation at a time."),
                            react_1.default.createElement("button", { className: "hero-cta", onClick: () => navigate('rooms') },
                                "Explore adventures ",
                                react_1.default.createElement(lucide_react_1.ArrowRight, { size: 19 }))),
                        react_1.default.createElement("div", { className: "hero-art", "aria-hidden": "true" },
                            react_1.default.createElement("div", { className: "hero-orbit orbit-a" }),
                            react_1.default.createElement("div", { className: "hero-orbit orbit-b" }),
                            react_1.default.createElement("div", { className: "art-card art-card-back" },
                                react_1.default.createElement("span", null, "\u2708\uFE0F"),
                                react_1.default.createElement("strong", null, "Airport Trouble"),
                                react_1.default.createElement("small", null, "B1 \u00B7 Travel")),
                            react_1.default.createElement("div", { className: "art-card art-card-front" },
                                react_1.default.createElement("div", { className: "art-bubble" },
                                    react_1.default.createElement("span", null, "\uD83D\uDCAC")),
                                react_1.default.createElement("strong", null, "\u201CYou've got this!\u201D"),
                                react_1.default.createElement("small", null, "Conversations that feel real."),
                                react_1.default.createElement("div", { className: "art-progress" },
                                    react_1.default.createElement("i", null))),
                            react_1.default.createElement("div", { className: "hero-glow" }))),
                    react_1.default.createElement("section", { className: "stats-grid" },
                        react_1.default.createElement(StatCard, { label: "TOTAL EXPERIENCE", value: (0, api_1.prettyXp)(stats.xp), icon: react_1.default.createElement(lucide_react_1.Zap, { size: 22 }), detail: "Learning XP \u00B7 all activities", tone: "purple" }),
                        react_1.default.createElement(StatCard, { label: "ROOMS COMPLETED", value: stats.rooms_completed, icon: react_1.default.createElement(lucide_react_1.CheckCircle2, { size: 22 }), detail: "Real situations completed", tone: "green" }),
                        react_1.default.createElement(StatCard, { label: "WORDS PRACTICED", value: stats.words_learned, icon: react_1.default.createElement(lucide_react_1.BookOpen, { size: 22 }), detail: "Vocabulary practiced", tone: "orange" }),
                        react_1.default.createElement(StatCard, { label: "CAMPUS RANK", value: stats.rankings.school ? '#' + stats.rankings.school : '—', icon: react_1.default.createElement(lucide_react_1.Trophy, { size: 22 }), detail: "This week's leaderboard", tone: "blue" })),
                    react_1.default.createElement("div", { className: "v4-quest-grid" },
                        react_1.default.createElement("section", { className: "v4-level" },
                            react_1.default.createElement("div", { className: "v4-level-medal" },
                                "\u2726",
                                react_1.default.createElement("b", null, playerLevel)),
                            react_1.default.createElement("div", { className: "v4-level-body" },
                                react_1.default.createElement("span", { className: "section-eyebrow" }, "YOUR PLAYER LEVEL"),
                                react_1.default.createElement("h3", null, playerLevel >= 10 ? 'Trailblazer' : playerLevel >= 5 ? 'Explorer' : 'Rookie explorer'),
                                react_1.default.createElement("div", { className: "progress-track" },
                                    react_1.default.createElement("i", { style: { width: (levelProgress / 300 * 100) + '%' } })),
                                react_1.default.createElement("small", null,
                                    levelProgress,
                                    " / 300 XP to level ",
                                    playerLevel + 1,
                                    " \u00B7 ",
                                    stats.ranked_xp || 0,
                                    " ranked XP"))),
                        react_1.default.createElement("section", { className: "v4-daily" },
                            react_1.default.createElement("div", { className: "v4-card-head" },
                                react_1.default.createElement("span", null, "\uD83C\uDFAF"),
                                react_1.default.createElement("div", null,
                                    react_1.default.createElement("h3", null, "Daily quests"),
                                    react_1.default.createElement("small", null, "Resets at midnight UTC"))),
                            react_1.default.createElement("div", { className: "v4-task" },
                                react_1.default.createElement("span", null,
                                    (stats.completed_today || 0) >= 2 ? '✅' : '○',
                                    " Complete 2 adventures"),
                                react_1.default.createElement("b", null,
                                    Math.min(2, stats.completed_today || 0),
                                    "/2")),
                            react_1.default.createElement("div", { className: "v4-task" },
                                react_1.default.createElement("span", null,
                                    (stats.reviewed_today || 0) >= 3 ? '✅' : '○',
                                    " Review 3 words"),
                                react_1.default.createElement("b", null,
                                    Math.min(3, stats.reviewed_today || 0),
                                    "/3")),
                            react_1.default.createElement("button", { className: "text-link", onClick: () => navigate(due ? 'vocabulary' : 'rooms') },
                                "Continue quest ",
                                react_1.default.createElement(lucide_react_1.ArrowRight, { size: 15 }))),
                        react_1.default.createElement("section", { className: "v4-next" },
                            react_1.default.createElement("span", { className: "section-eyebrow" }, "NEXT UP"),
                            react_1.default.createElement("span", { className: "v4-next-icon" }, nextRoom?.icon || '🗺️'),
                            react_1.default.createElement("h3", null, nextRoom?.title || 'Discover a room'),
                            react_1.default.createElement("small", null, nextRoom ? modeData[nextRoom.mode].name + ' · ' + nextRoom.difficulty : 'Explore the world'),
                            react_1.default.createElement("button", { className: "v4-play", onClick: () => nextRoom && openRoom(nextRoom) },
                                "Play ",
                                react_1.default.createElement(lucide_react_1.Play, { size: 14, fill: "currentColor" })))),
                    react_1.default.createElement("section", { className: "v4-achievements" },
                        react_1.default.createElement("div", null,
                            react_1.default.createElement("span", { className: "section-eyebrow" }, "YOUR TROPHY CASE"),
                            react_1.default.createElement("h3", null, "Achievements")),
                        [{ icon: '🌱', name: 'First steps', earned: stats.rooms_completed > 0 }, { icon: '🗺️', name: 'Explorer', earned: (stats.unique_rooms || 0) >= 5 }, { icon: '🎙️', name: 'All-rounder', earned: (stats.modes_completed || 0) >= 3 }, { icon: '🔥', name: 'On a roll', earned: (stats.streak || 0) >= 3 }, { icon: '📚', name: 'Word keeper', earned: (stats.mastered || 0) >= 3 }].map(a => react_1.default.createElement("div", { title: a.earned ? 'Unlocked' : 'Not unlocked yet', className: 'v4-badge ' + (a.earned ? 'earned' : 'locked'), key: a.name },
                            react_1.default.createElement("span", null, a.icon),
                            react_1.default.createElement("small", null, a.name)))),
                    react_1.default.createElement("div", { className: "home-grid" },
                        react_1.default.createElement("section", { className: "featured-section" },
                            react_1.default.createElement("div", { className: "section-heading" },
                                react_1.default.createElement("div", null,
                                    react_1.default.createElement("span", { className: "section-eyebrow" }, "PICK YOUR NEXT CHALLENGE"),
                                    react_1.default.createElement("h2", null,
                                        "Featured adventures ",
                                        react_1.default.createElement("span", null, "\u2726"))),
                                react_1.default.createElement("button", { className: "text-link", onClick: () => navigate('rooms') },
                                    "View all rooms ",
                                    react_1.default.createElement(lucide_react_1.ArrowRight, { size: 17 }))),
                            react_1.default.createElement("div", { className: "featured-grid" }, ['vocabulary', 'adventure', 'voice'].map(m => rooms.find(r => r.mode === m)).filter((r) => Boolean(r)).map(room => react_1.default.createElement(RoomCard, { key: room.id, room: room, onOpen: () => openRoom(room) })))),
                        react_1.default.createElement("aside", { className: "right-column" },
                            react_1.default.createElement("div", { className: "progress-panel" },
                                react_1.default.createElement("div", { className: "panel-header" },
                                    react_1.default.createElement("div", { className: "panel-round-icon" },
                                        react_1.default.createElement(lucide_react_1.Target, { size: 20 })),
                                    react_1.default.createElement("span", null, "YOUR WEEKLY RANKED PROGRESS")),
                                react_1.default.createElement("h3", null,
                                    (0, api_1.prettyXp)(stats.weekly_xp),
                                    " ",
                                    react_1.default.createElement("span", null, "XP")),
                                react_1.default.createElement("p", null, "Every conversation brings you closer to fluency."),
                                react_1.default.createElement("div", { className: "progress-track" },
                                    react_1.default.createElement("i", { style: { width: Math.min(100, stats.weekly_xp / 1500 * 100) + '%' } })),
                                react_1.default.createElement("div", { className: "progress-label" },
                                    react_1.default.createElement("span", null,
                                        Math.min(100, Math.round(stats.weekly_xp / 1500 * 100)),
                                        "% of weekly goal"),
                                    react_1.default.createElement("strong", null, "1,500 XP"))),
                            react_1.default.createElement("div", { className: "mini-ranking" },
                                react_1.default.createElement("div", { className: "mini-ranking-head" },
                                    react_1.default.createElement(lucide_react_1.Trophy, { size: 18 }),
                                    " ",
                                    react_1.default.createElement("strong", null, "Your rankings")),
                                [['class', 'Class leaderboard'], ['school', 'University leaderboard'], ['national', 'National leaderboard']].map(([key, title]) => react_1.default.createElement("div", { className: "mini-rank-row", key: key },
                                    react_1.default.createElement("div", { className: "rank-symbol" }, key === 'class' ? '🎒' : key === 'school' ? '🎓' : '🌍'),
                                    react_1.default.createElement("span", null, title),
                                    react_1.default.createElement("strong", null, stats.rankings[key] ? '#' + stats.rankings[key] : '—'))),
                                react_1.default.createElement("button", { onClick: () => navigate('leaderboard'), className: "ranking-link" },
                                    "View leaderboard ",
                                    react_1.default.createElement(lucide_react_1.ArrowRight, { size: 16 }))))),
                    react_1.default.createElement("section", { className: "recent-section" },
                        react_1.default.createElement("div", { className: "section-heading" },
                            react_1.default.createElement("div", null,
                                react_1.default.createElement("span", { className: "section-eyebrow" }, "KEEP YOUR STREAK ALIVE"),
                                react_1.default.createElement("h2", null, "Recent activity"))),
                        me.recent.length === 0 ? react_1.default.createElement("div", { className: "empty-small" },
                            react_1.default.createElement("span", null, "\uD83C\uDF31"),
                            react_1.default.createElement("strong", null, "Every adventure begins with a first step."),
                            react_1.default.createElement("p", null, "Complete a room and your journey will appear here."),
                            react_1.default.createElement("button", { className: "subtle-btn", onClick: () => navigate('rooms') },
                                "Find your first room ",
                                react_1.default.createElement(lucide_react_1.ArrowRight, { size: 16 }))) : react_1.default.createElement("div", { className: "activity-list" }, me.recent.slice(0, 4).map(activity => react_1.default.createElement("button", { className: "activity-row", key: activity.id, onClick: () => restoreSession(activity.id, activity.room_id) },
                            react_1.default.createElement("div", { className: "activity-emoji" }, rooms.find(r => r.id === activity.room_id)?.icon || '🎮'),
                            react_1.default.createElement("div", null,
                                react_1.default.createElement("strong", null, activity.title),
                                react_1.default.createElement("small", null,
                                    activity.mode === 'adventure' ? 'Free adventure' : modeData[activity.mode].name,
                                    " \u00B7 ",
                                    activity.status)),
                            react_1.default.createElement("span", { className: "activity-xp" },
                                activity.xp_awarded ? `+${activity.xp_awarded} XP` : 'Continue',
                                " ",
                                react_1.default.createElement(lucide_react_1.ArrowRight, { size: 16 }))))))),
                screen === 'rooms' && react_1.default.createElement(react_1.default.Fragment, null,
                    react_1.default.createElement("div", { className: "section-top" },
                        react_1.default.createElement("div", null,
                            react_1.default.createElement("div", { className: "eyebrow purple-text" },
                                react_1.default.createElement(lucide_react_1.Compass, { size: 14 }),
                                " EXPLORE THE WORLD"),
                            react_1.default.createElement("h1", { className: "page-title" },
                                "Adventure library ",
                                react_1.default.createElement("span", { className: "title-spark" }, "\u2726")),
                            react_1.default.createElement("p", { className: "page-subtitle" }, "Real-world situations. Infinite possibilities. Where will you go today?")),
                        react_1.default.createElement("div", { className: "room-count" },
                            react_1.default.createElement(lucide_react_1.Layers3, { size: 18 }),
                            rooms.length,
                            " immersive rooms")),
                    react_1.default.createElement("div", { className: "path-grid" }, ['vocabulary', 'adventure', 'voice'].map(m => react_1.default.createElement("button", { key: m, onClick: () => setFilter(m), className: 'path-card ' + (filter === m ? 'path-selected' : '') },
                        react_1.default.createElement("span", { className: "path-icon" }, modeData[m].emoji),
                        react_1.default.createElement("strong", null, modeData[m].name),
                        react_1.default.createElement("small", null, modeData[m].detail),
                        react_1.default.createElement("span", { className: "path-count" },
                            rooms.filter(r => r.mode === m).length,
                            " rooms \u00B7 ",
                            modeData[m].xp)))),
                    react_1.default.createElement("div", { className: "explore-toolbar" },
                        react_1.default.createElement("div", { className: "search-box" },
                            react_1.default.createElement(lucide_react_1.Search, { size: 19 }),
                            react_1.default.createElement("input", { value: search, onChange: e => setSearch(e.target.value), placeholder: "Search adventures, places, skills..." })),
                        react_1.default.createElement("div", { className: "filter-count" },
                            react_1.default.createElement("select", { className: "v4-select", "aria-label": "Filter difficulty", value: levelFilter, onChange: e => setLevelFilter(e.target.value) }, ['All levels', 'A1', 'A2', 'B1', 'B2', 'C1', 'C2'].map(l => react_1.default.createElement("option", { key: l }, l))),
                            " \u00B7 ",
                            filteredRooms.length,
                            " rooms")),
                    react_1.default.createElement("div", { className: "category-scroll" }, categories.map(cat => react_1.default.createElement("button", { key: cat.key, onClick: () => setFilter(cat.key), className: 'category-pill ' + (filter === cat.key ? 'active' : '') }, cat.label))),
                    react_1.default.createElement("div", { className: "explore-grid" }, filteredRooms.map(room => react_1.default.createElement(RoomCard, { key: room.id, room: room, onOpen: () => openRoom(room) }))),
                    filteredRooms.length === 0 && react_1.default.createElement("div", { className: "empty-small" },
                        react_1.default.createElement(lucide_react_1.Search, { size: 32 }),
                        react_1.default.createElement("h3", null, "No matching adventures"),
                        react_1.default.createElement("p", null, "Try a different category or search term."),
                        react_1.default.createElement("button", { className: "subtle-btn", onClick: () => { setSearch(''); setFilter('All rooms'); setLevelFilter('All levels'); } }, "Clear filters"))),
                screen === 'details' && chosenRoom && react_1.default.createElement(react_1.default.Fragment, null,
                    react_1.default.createElement("button", { className: "back-link", onClick: () => navigate('rooms') },
                        react_1.default.createElement(lucide_react_1.ArrowLeft, { size: 17 }),
                        " Back to all adventures"),
                    react_1.default.createElement("div", { className: 'details-hero theme-' + chosenRoom.color },
                        react_1.default.createElement("div", { className: "details-hero-glow" }),
                        react_1.default.createElement("div", { className: "details-hero-text" },
                            react_1.default.createElement("span", { className: "details-kicker" },
                                react_1.default.createElement("span", { className: "live-dot" }),
                                " REAL-LIFE SIMULATION"),
                            react_1.default.createElement("h1", null, chosenRoom.title),
                            react_1.default.createElement("p", null, chosenRoom.description),
                            react_1.default.createElement("div", { className: "details-meta" },
                                react_1.default.createElement(Difficulty, { value: chosenRoom.difficulty }),
                                react_1.default.createElement("span", null,
                                    react_1.default.createElement(lucide_react_1.Clock3, { size: 16 }),
                                    " ",
                                    chosenRoom.minutes,
                                    " min"),
                                react_1.default.createElement("span", null,
                                    react_1.default.createElement(lucide_react_1.Globe2, { size: 16 }),
                                    " ",
                                    chosenRoom.category))),
                        react_1.default.createElement("div", { className: "details-emoji", "aria-hidden": "true" }, chosenRoom.icon)),
                    react_1.default.createElement("div", { className: "details-grid" },
                        react_1.default.createElement("div", null,
                            react_1.default.createElement("div", { className: "block-title" },
                                react_1.default.createElement("span", null, "01"),
                                react_1.default.createElement("div", null,
                                    react_1.default.createElement("h2", null,
                                        modeData[chosenRoom.mode].emoji,
                                        " ",
                                        modeData[chosenRoom.mode].name),
                                    react_1.default.createElement("p", null, "This situation was carefully chosen for this learning category. No mode selection is needed."))),
                            react_1.default.createElement("div", { className: "fixed-mode-panel" },
                                react_1.default.createElement("strong", null, modeData[chosenRoom.mode].subtitle),
                                react_1.default.createElement("p", null, modeData[chosenRoom.mode].detail),
                                react_1.default.createElement("span", null,
                                    react_1.default.createElement(lucide_react_1.Zap, { size: 16 }),
                                    " ",
                                    modeData[chosenRoom.mode].xp,
                                    " \u00B7 Rewards depend on difficulty, accuracy and hints")),
                            chosenRoom.mode === 'vocabulary' && react_1.default.createElement("div", { className: "details-instruction" },
                                react_1.default.createElement(lucide_react_1.Lightbulb, { size: 21 }),
                                react_1.default.createElement("p", null, "After entering, the app generates shuffled word tiles, including distractors. Choose the words in a natural order to form three clear, natural sentences. Incorrect sentences do not count.")),
                            chosenRoom.mode === 'adventure' && react_1.default.createElement("div", { className: "details-instruction" },
                                react_1.default.createElement(lucide_react_1.MessageCircle, { size: 21 }),
                                react_1.default.createElement("p", null, "Talk freely with the character. Incomplete, irrelevant or poorly structured answers won't finish your objective; the character asks you to try again.")),
                            chosenRoom.mode === 'voice' && react_1.default.createElement("div", { className: "details-instruction" },
                                react_1.default.createElement(lucide_react_1.Mic, { size: 21 }),
                                react_1.default.createElement("p", null, "Speak through your microphone to respond. The room checks whether your transcribed answer is complete and relevant. Pronunciation grading is not included yet. Ranked voice requires server transcription.")),
                            react_1.default.createElement("div", { className: "v4-style-picker" },
                                react_1.default.createElement("button", { className: style === 'practice' ? 'selected' : '', onClick: () => setStyle('practice') },
                                    react_1.default.createElement("span", null, "\uD83C\uDF31 Practice"),
                                    react_1.default.createElement("small", null, "Learn freely \u00B7 no ranking points")),
                                react_1.default.createElement("button", { disabled: chosenRoom.mode === 'voice' && !features?.server_transcription, className: style === 'ranked' ? 'selected' : '', onClick: () => setStyle('ranked') },
                                    react_1.default.createElement("span", null, "\uD83C\uDFC6 Ranked"),
                                    react_1.default.createElement("small", null, chosenRoom.mode === 'voice' && !features?.server_transcription ? 'Speaking practice only' : '2 hints · first win earns rank XP'))),
                            react_1.default.createElement("button", { className: "primary-btn launch-btn", disabled: sending, onClick: startRoom },
                                sending ? react_1.default.createElement(lucide_react_1.Loader2, { className: "spin", size: 20 }) : react_1.default.createElement(lucide_react_1.Play, { size: 19, fill: "currentColor" }),
                                " Enter this room ",
                                react_1.default.createElement(lucide_react_1.ArrowRight, { size: 19 }))),
                        react_1.default.createElement("aside", { className: "details-aside" },
                            react_1.default.createElement("div", { className: "aside-card" },
                                react_1.default.createElement("div", { className: "aside-title" },
                                    react_1.default.createElement(lucide_react_1.Target, { size: 20 }),
                                    " Your mission"),
                                react_1.default.createElement("p", null, "Complete these communication goals to finish the room and earn XP."),
                                react_1.default.createElement("div", { className: "mission-list" }, chosenRoom.objective_labels.map((text, i) => react_1.default.createElement("div", { key: i },
                                    react_1.default.createElement("span", null, String(i + 1).padStart(2, '0')),
                                    text)))),
                            react_1.default.createElement("div", { className: "aside-card aside-tip" },
                                react_1.default.createElement(lucide_react_1.Lightbulb, { size: 22 }),
                                react_1.default.createElement("strong", null, "Good to know"),
                                react_1.default.createElement("p", null, "Each type has its own learning rules. Wrong answers cost a little XP, but you can try again."))))),
                screen === 'play' && session && chosenRoom && react_1.default.createElement(react_1.default.Fragment, null,
                    react_1.default.createElement("div", { className: "play-header" },
                        react_1.default.createElement("button", { className: "back-link", onClick: () => navigate('rooms') },
                            react_1.default.createElement(lucide_react_1.ArrowLeft, { size: 17 }),
                            " Leave room"),
                        react_1.default.createElement("span", { className: "session-status" },
                            react_1.default.createElement("span", { className: "live-dot" }),
                            " ",
                            session.status === 'active' ? 'SESSION IN PROGRESS' : session.status === 'completed' ? 'ROOM COMPLETED' : 'SESSION ENDED')),
                    react_1.default.createElement("div", { className: "play-grid" },
                        react_1.default.createElement("div", { className: "chat-panel" },
                            react_1.default.createElement("div", { className: 'chat-scene theme-' + chosenRoom.color },
                                react_1.default.createElement("div", { className: "chat-scene-symbol" }, chosenRoom.icon),
                                react_1.default.createElement("div", null,
                                    react_1.default.createElement("div", { className: "chat-scene-tag" },
                                        "LIVE ROLEPLAY \u00B7 ",
                                        chosenRoom.category.toUpperCase()),
                                    react_1.default.createElement("h2", null, chosenRoom.title),
                                    react_1.default.createElement("p", null, chosenRoom.setting)),
                                react_1.default.createElement("div", { className: "chat-scene-mode" },
                                    modeData[session.mode].emoji,
                                    " ",
                                    modeData[session.mode].name)),
                            react_1.default.createElement("div", { className: "conversation" },
                                react_1.default.createElement("div", { className: "chat-start" },
                                    react_1.default.createElement("span", null, "\u2726"),
                                    " ",
                                    session.play_style.toUpperCase(),
                                    " SESSION ",
                                    react_1.default.createElement("span", null, "\u2726")),
                                session.context && react_1.default.createElement("div", { className: "v4-context" },
                                    react_1.default.createElement(lucide_react_1.Compass, { size: 16 }),
                                    react_1.default.createElement("div", null,
                                        react_1.default.createElement("strong", null, "Situation update"),
                                        react_1.default.createElement("p", null, session.context))),
                                session.history.map((msg, i) => react_1.default.createElement("div", { key: i, className: 'chat-line ' + (msg.role === 'user' ? 'mine' : 'npc') },
                                    msg.role === 'assistant' && react_1.default.createElement("div", { className: "npc-avatar" }, chosenRoom.icon),
                                    react_1.default.createElement("div", { className: "chat-bubble-wrap" },
                                        react_1.default.createElement("span", { className: "chat-author" }, msg.role === 'assistant' ? chosenRoom.npc : 'You'),
                                        react_1.default.createElement("div", { className: "chat-bubble" },
                                            msg.text,
                                            msg.role === 'assistant' && session.mode === 'voice' && react_1.default.createElement("button", { className: "bubble-audio", title: "Listen", onClick: () => void speakReply(msg.text) },
                                                react_1.default.createElement(lucide_react_1.Volume2, { size: 15 })))),
                                    msg.role === 'user' && react_1.default.createElement(Avatar, { name: me.user.name, size: "avatar-xs" }))),
                                sending && react_1.default.createElement("div", { className: "chat-line npc" },
                                    react_1.default.createElement("div", { className: "npc-avatar" }, chosenRoom.icon),
                                    react_1.default.createElement("div", { className: "typing-dots" },
                                        react_1.default.createElement("i", null),
                                        react_1.default.createElement("i", null),
                                        react_1.default.createElement("i", null))),
                                react_1.default.createElement("div", { ref: chatBottom })),
                            session.status === 'completed' ? react_1.default.createElement("div", { className: "session-complete" },
                                react_1.default.createElement("div", { className: "complete-icon" },
                                    react_1.default.createElement(lucide_react_1.Trophy, { size: 25 })),
                                react_1.default.createElement("div", null,
                                    react_1.default.createElement("strong", null, "Mission accomplished!"),
                                    react_1.default.createElement("p", null,
                                        "You earned ",
                                        react_1.default.createElement("b", null,
                                            "+",
                                            session.xp_awarded,
                                            " learning XP"),
                                        " \u00B7 ",
                                        react_1.default.createElement("b", null,
                                            "+",
                                            session.ranked_xp,
                                            " ranked XP"),
                                        ".")),
                                react_1.default.createElement("button", { className: "primary-btn", onClick: () => openRoom(chosenRoom) },
                                    "Play again ",
                                    react_1.default.createElement(lucide_react_1.RotateCcw, { size: 16 }))) :
                                session.status === 'expired' ? react_1.default.createElement("div", { className: "session-complete" },
                                    react_1.default.createElement("strong", null, "Time to try again!"),
                                    react_1.default.createElement("button", { className: "primary-btn", onClick: () => openRoom(chosenRoom) },
                                        "Restart ",
                                        react_1.default.createElement(lucide_react_1.RotateCcw, { size: 16 }))) :
                                    react_1.default.createElement("div", { className: "composer-wrap" },
                                        hint && react_1.default.createElement("div", { className: "hint-box" },
                                            react_1.default.createElement(lucide_react_1.Lightbulb, { size: 17 }),
                                            react_1.default.createElement("span", null, hint),
                                            react_1.default.createElement("button", { onClick: () => setHint('') },
                                                react_1.default.createElement(lucide_react_1.X, { size: 15 }))),
                                        feedback && react_1.default.createElement("div", { className: 'feedback-line ' + (answerCorrect === false ? 'feedback-wrong' : 'feedback-good') },
                                            react_1.default.createElement(lucide_react_1.Sparkles, { size: 15 }),
                                            " ",
                                            feedback),
                                        session.mode === 'vocabulary' && session.puzzle ? react_1.default.createElement("div", { className: "sentence-builder" },
                                            react_1.default.createElement("div", { className: "builder-heading" },
                                                react_1.default.createElement("strong", null,
                                                    "Step ",
                                                    session.puzzle.step,
                                                    "/",
                                                    session.puzzle.total,
                                                    " \u00B7 ",
                                                    session.puzzle.objective),
                                                react_1.default.createElement("span", null, "Build one complete sentence")),
                                            react_1.default.createElement("div", { className: "builder-answer", "aria-label": "Your sentence" }, chosenTiles.length === 0 ? react_1.default.createElement("span", { className: "builder-placeholder" }, "Tap the word tiles in the correct order...") : chosenTiles.map(id => { const tile = session.puzzle.tiles.find(t => t.id === id); return tile && react_1.default.createElement("button", { key: id, onClick: () => setChosenTiles(prev => prev.filter(x => x !== id)), className: "builder-used-tile" },
                                                tile.word,
                                                " ",
                                                react_1.default.createElement(lucide_react_1.X, { size: 12 })); })),
                                            react_1.default.createElement("div", { className: "builder-tiles" }, session.puzzle.tiles.filter(t => !chosenTiles.includes(t.id)).map(tile => react_1.default.createElement("button", { className: "builder-tile", title: tile.tip, key: tile.id, onClick: () => setChosenTiles(prev => [...prev, tile.id]), disabled: sending }, tile.word))),
                                            react_1.default.createElement("details", { className: "word-help" },
                                                react_1.default.createElement("summary", null,
                                                    react_1.default.createElement(lucide_react_1.HelpCircle, { size: 15 }),
                                                    " Understand these words"),
                                                react_1.default.createElement("div", { className: "word-help-grid" }, session.puzzle.tiles.filter((t, i, a) => a.findIndex(other => other.word.toLowerCase().replace(/[,.?!]/g, '') === t.word.toLowerCase().replace(/[,.?!]/g, '')) === i).map(t => react_1.default.createElement("div", { key: t.id },
                                                    react_1.default.createElement("strong", null, t.word),
                                                    react_1.default.createElement("span", null, t.tip))))),
                                            react_1.default.createElement("div", { className: "builder-actions" },
                                                react_1.default.createElement("button", { className: "tool-button", onClick: askHint, disabled: sending },
                                                    react_1.default.createElement(lucide_react_1.Lightbulb, { size: 17 }),
                                                    " Hint"),
                                                react_1.default.createElement("button", { className: "tool-button", onClick: () => setChosenTiles([]), disabled: sending || !chosenTiles.length },
                                                    react_1.default.createElement(lucide_react_1.RotateCcw, { size: 16 }),
                                                    " Clear"),
                                                react_1.default.createElement("button", { className: "send-builder", onClick: () => void send(), disabled: !chosenTiles.length || sending },
                                                    sending ? react_1.default.createElement(lucide_react_1.Loader2, { className: "spin", size: 17 }) : react_1.default.createElement(lucide_react_1.CheckCircle2, { size: 17 }),
                                                    " Check sentence"))) : react_1.default.createElement("div", { className: "composer" },
                                            react_1.default.createElement("textarea", { value: draft, onChange: e => { setDraft(e.target.value); if (session.mode === 'voice')
                                                    setSpeechReady(false); }, onKeyDown: e => { if (e.key === 'Enter' && !e.shiftKey) {
                                                    e.preventDefault();
                                                    void send();
                                                } }, maxLength: 1500, rows: 2, placeholder: session.mode === 'voice' ? 'Press Speak and record your answer...' : 'What would you say in this situation?', readOnly: session.mode === 'voice', disabled: sending }),
                                            react_1.default.createElement("div", { className: "composer-actions" },
                                                react_1.default.createElement("div", { className: "composer-left" },
                                                    react_1.default.createElement("button", { className: "tool-button", onClick: askHint, disabled: sending },
                                                        react_1.default.createElement(lucide_react_1.Lightbulb, { size: 17 }),
                                                        " Hint"),
                                                    session.mode === 'voice' && react_1.default.createElement("button", { className: 'tool-button ' + (recording ? 'recording' : ''), onClick: toggleMic, disabled: sending || micBusy },
                                                        recording ? react_1.default.createElement(lucide_react_1.MicOff, { size: 18 }) : react_1.default.createElement(lucide_react_1.Mic, { size: 18 }),
                                                        " ",
                                                        recording ? 'Stop recording' : 'Speak'),
                                                    session.mode === 'voice' && react_1.default.createElement("button", { className: "tool-button", onClick: () => { setMuted(!muted); window.speechSynthesis?.cancel(); } }, muted ? react_1.default.createElement(lucide_react_1.VolumeX, { size: 17 }) : react_1.default.createElement(lucide_react_1.Volume2, { size: 17 }))),
                                                react_1.default.createElement("button", { className: "send-button", onClick: () => void send(), disabled: !draft.trim() || sending || (session.mode === 'voice' && !speechReady), title: "Send answer" }, sending ? react_1.default.createElement(lucide_react_1.Loader2, { size: 19, className: "spin" }) : react_1.default.createElement(lucide_react_1.Send, { size: 18 })))),
                                        react_1.default.createElement("div", { className: "composer-footer" },
                                            react_1.default.createElement("span", null,
                                                react_1.default.createElement(lucide_react_1.LockKeyhole, { size: 12 }),
                                                " Mistakes are part of learning \u00B7 Accuracy affects XP"),
                                            react_1.default.createElement("span", null, session.mode === 'vocabulary' ? 'Tap words to build your sentence' : session.mode === 'voice' ? 'Use your microphone to answer' : 'Enter to send · Shift+Enter for new line'))),
                            session.status === 'completed' && react_1.default.createElement("section", { className: "v4-report" },
                                react_1.default.createElement("div", { className: "v4-card-head" },
                                    react_1.default.createElement("span", null, "\uD83C\uDFC5"),
                                    react_1.default.createElement("div", null,
                                        react_1.default.createElement("h3", null, "Your learning report"),
                                        react_1.default.createElement("small", null, "Review what you actually practised"))),
                                react_1.default.createElement("div", { className: "v4-report-stats" },
                                    react_1.default.createElement("div", null,
                                        react_1.default.createElement("b", null,
                                            session.achieved.length + ' / ' + session.objectives.length),
                                        react_1.default.createElement("small", null, "Objectives completed")),
                                    react_1.default.createElement("div", null,
                                        react_1.default.createElement("b", null, session.mistakes),
                                        react_1.default.createElement("small", null, "Retries")),
                                    react_1.default.createElement("div", null,
                                        react_1.default.createElement("b", null, session.hints),
                                        react_1.default.createElement("small", null, "Hints"))),
                                session.feedback_log?.some(row => row.coaching) && react_1.default.createElement("p", null, 'Focus next time: ' + Object.entries(session.feedback_log.reduce((counts, row) => { if (row.coaching) counts[row.coaching] = (counts[row.coaching] || 0) + 1; return counts; }, {})).map(([name, count]) => count > 1 ? name + ' (' + count + ')' : name).join(', ')),
                                session.feedback_log?.length > 0 && react_1.default.createElement("details", { open: true },
                                    react_1.default.createElement("summary", null, "Answer-by-answer feedback"),
                                    session.feedback_log.map((f, i) => react_1.default.createElement("div", { className: "v4-review-row", key: i },
                                        react_1.default.createElement("strong", null,
                                            f.correct ? '✓' : '↻',
                                            " ",
                                            f.objective),
                                        react_1.default.createElement("p", null, f.answer),
                                        react_1.default.createElement("small", null, f.feedback)))),
                                react_1.default.createElement("button", { className: "subtle-btn", onClick: () => navigate('vocabulary') },
                                    "Review vocabulary ",
                                    react_1.default.createElement(lucide_react_1.ArrowRight, { size: 16 })))),
                        react_1.default.createElement("aside", { className: "play-sidebar" },
                            react_1.default.createElement("div", { className: "play-side-card" },
                                react_1.default.createElement("div", { className: "side-card-title" },
                                    react_1.default.createElement(lucide_react_1.Target, { size: 19 }),
                                    " Mission objectives"),
                                react_1.default.createElement("p", null, "Complete each goal in its assigned learning activity."),
                                react_1.default.createElement("div", { className: "goal-list" }, session.objectives.map((goal, i) => react_1.default.createElement("div", { key: i, className: goal.done ? 'finished' : '' },
                                    react_1.default.createElement("span", { className: "goal-check" }, goal.done ? react_1.default.createElement(lucide_react_1.Check, { size: 14 }) : i + 1),
                                    react_1.default.createElement("span", null, goal.label)))),
                                react_1.default.createElement("div", { className: "goal-progress" },
                                    react_1.default.createElement("div", null,
                                        react_1.default.createElement("span", null, "Mission progress"),
                                        react_1.default.createElement("strong", null,
                                            session.achieved.length,
                                            "/",
                                            session.objectives.length)),
                                    react_1.default.createElement("div", { className: "progress-track" },
                                        react_1.default.createElement("i", { style: { width: (session.achieved.length / session.objectives.length * 100) + '%' } })))),
                            react_1.default.createElement("div", { className: "play-side-card quick-tips" },
                                react_1.default.createElement("div", { className: "side-card-title" },
                                    react_1.default.createElement(lucide_react_1.Sparkles, { size: 19 }),
                                    " Session details"),
                                react_1.default.createElement("div", { className: "session-meta-row" },
                                    react_1.default.createElement("span", null, "Turns"),
                                    react_1.default.createElement("strong", null,
                                        session.turns,
                                        " / ",
                                        session.max_turns)),
                                react_1.default.createElement("div", { className: "session-meta-row" },
                                    react_1.default.createElement("span", null, "Hints used"),
                                    react_1.default.createElement("strong", null, session.hints)),
                                react_1.default.createElement("div", { className: "session-meta-row" },
                                    react_1.default.createElement("span", null, "Incorrect answers"),
                                    react_1.default.createElement("strong", null, session.mistakes)),
                                react_1.default.createElement("div", { className: "session-meta-row" },
                                    react_1.default.createElement("span", null, "Difficulty"),
                                    react_1.default.createElement("strong", null, chosenRoom.difficulty)),
                                react_1.default.createElement("div", { className: "session-small-note" },
                                    react_1.default.createElement(lucide_react_1.Info, { size: 15 }),
                                    " Ranked: max two hints and one reward per room. Speaking feedback assesses transcribed meaning, not pronunciation.")),
                            react_1.default.createElement("div", { className: "side-encourage" },
                                "\uD83C\uDF31 ",
                                react_1.default.createElement("strong", null, "Progress over perfection"),
                                react_1.default.createElement("p", null, "Communicating clearly matters more than never making mistakes."))))),
                screen === 'leaderboard' && react_1.default.createElement(react_1.default.Fragment, null,
                    react_1.default.createElement("div", { className: "section-top" },
                        react_1.default.createElement("div", null,
                            react_1.default.createElement("div", { className: "eyebrow purple-text" },
                                react_1.default.createElement(lucide_react_1.Trophy, { size: 14 }),
                                " COMMUNITY & COMPETITION"),
                            react_1.default.createElement("h1", { className: "page-title" }, "The leaderboard \uD83C\uDFC6"),
                            react_1.default.createElement("p", { className: "page-subtitle" }, "Your first ranked win per room counts. See how you grow alongside other students."))),
                    react_1.default.createElement("div", { className: "leaderboard-layout" },
                        react_1.default.createElement("div", { className: "leaderboard-main" },
                            react_1.default.createElement("div", { className: "leaderboard-top" },
                                react_1.default.createElement("div", { className: "leaderboard-tabs" }, [['class', 'My class'], ['school', 'My school'], ['national', 'National']].map(([key, title]) => react_1.default.createElement("button", { key: key, className: lbScope === key ? 'selected' : '', onClick: () => setLbScope(key) }, title))),
                                react_1.default.createElement("div", { className: "leaderboard-period" },
                                    react_1.default.createElement("button", { className: lbPeriod === 'week' ? 'selected' : '', onClick: () => setLbPeriod('week') }, "This week"),
                                    react_1.default.createElement("button", { className: lbPeriod === 'all' ? 'selected' : '', onClick: () => setLbPeriod('all') }, "All time"))),
                            react_1.default.createElement("div", { className: "v4-your-rank" },
                                "Your position: ",
                                react_1.default.createElement("strong", null, lbData?.your_rank ? `#${lbData.your_rank}` : "Not ranked yet"),
                                " ",
                                react_1.default.createElement("span", null, "Top 100 displayed")),
                            react_1.default.createElement("div", { className: "leaderboard-note" },
                                react_1.default.createElement(lucide_react_1.Info, { size: 16 }),
                                " ",
                                lbData?.entries.some(e => e.is_demo) ? 'Demo students have seeded sample ranked XP and are visibly labeled DEMO. They only appear in matching school/class/country rankings.' : 'These rankings include real earned XP only.',
                                " School and class membership is self-reported."),
                            lbBusy ? react_1.default.createElement("div", { className: "table-loading" },
                                react_1.default.createElement(lucide_react_1.Loader2, { className: "spin" })) : lbData?.requires_class_code ? react_1.default.createElement("div", { className: "empty-small" },
                                react_1.default.createElement(lucide_react_1.GraduationCap, { size: 33 }),
                                react_1.default.createElement("h3", null, "Join a class to see its leaderboard"),
                                react_1.default.createElement("p", null, "Add a class code during registration. Classroom management is coming in a future release.")) : lbData?.entries.length === 0 ? react_1.default.createElement("div", { className: "empty-small" },
                                react_1.default.createElement(lucide_react_1.Trophy, { size: 32 }),
                                react_1.default.createElement("h3", null, "Be the first on the board"),
                                react_1.default.createElement("p", null, "Complete a ranked room to enter the competition."),
                                react_1.default.createElement("button", { className: "subtle-btn", onClick: () => navigate('rooms') },
                                    "Play a room ",
                                    react_1.default.createElement(lucide_react_1.ArrowRight, { size: 16 }))) : react_1.default.createElement("div", { className: "ranking-table" },
                                react_1.default.createElement("div", { className: "ranking-table-head" },
                                    react_1.default.createElement("span", null, "RANK / STUDENT"),
                                    react_1.default.createElement("span", null, "ROOMS"),
                                    react_1.default.createElement("span", null, "EXPERIENCE")),
                                lbData?.entries.map(entry => react_1.default.createElement("div", { className: 'ranking-table-row ' + (entry.id === me.user.id ? 'its-you' : ''), key: entry.id },
                                    react_1.default.createElement("div", { className: "ranking-person" },
                                        react_1.default.createElement("span", { className: 'rank-number ' + (entry.rank <= 3 ? 'rank-top' : '') }, entry.rank === 1 ? '🥇' : entry.rank === 2 ? '🥈' : entry.rank === 3 ? '🥉' : '#' + entry.rank),
                                        react_1.default.createElement(Avatar, { name: entry.name, size: "avatar-xs" }),
                                        react_1.default.createElement("div", null,
                                            react_1.default.createElement("strong", null,
                                                entry.name,
                                                " ",
                                                entry.id === me.user.id && react_1.default.createElement("span", { className: "you-tag" }, "YOU"),
                                                " ",
                                                entry.is_demo && react_1.default.createElement("span", { className: "demo-tag" }, "DEMO")),
                                            react_1.default.createElement("small", null,
                                                entry.institution,
                                                " \u00B7 ",
                                                entry.major,
                                                entry.class_code ? ' · ' + entry.class_code : ''))),
                                    react_1.default.createElement("span", { className: "ranking-rooms" }, entry.rooms_completed),
                                    react_1.default.createElement("span", { className: "ranking-xp" },
                                        react_1.default.createElement(lucide_react_1.Zap, { size: 15 }),
                                        (0, api_1.prettyXp)(entry.xp),
                                        " XP"))))),
                        react_1.default.createElement("aside", { className: "ranking-aside" },
                            react_1.default.createElement("div", { className: "ranking-summary" },
                                react_1.default.createElement("div", { className: "rank-globe" },
                                    react_1.default.createElement(lucide_react_1.Trophy, { size: 30 })),
                                react_1.default.createElement("span", null, "YOUR WEEKLY RANKED XP"),
                                react_1.default.createElement("strong", null, (0, api_1.prettyXp)(stats.weekly_xp)),
                                react_1.default.createElement("small", null, "Competitive points only"),
                                react_1.default.createElement("button", { onClick: () => navigate('rooms') },
                                    "Earn more XP ",
                                    react_1.default.createElement(lucide_react_1.ArrowRight, { size: 16 }))),
                            react_1.default.createElement("div", { className: "ranking-tip" },
                                react_1.default.createElement(lucide_react_1.ShieldCheck, { size: 22 }),
                                react_1.default.createElement("strong", null, "Fair play matters"),
                                react_1.default.createElement("p", null, "Ranked XP is awarded only once per room. Practice and repeated wins do not affect rankings. Stronger enrollment verification and abuse protection are required before a public launch."))))),
                screen === 'vocabulary' && react_1.default.createElement(react_1.default.Fragment, null,
                    react_1.default.createElement("div", { className: "section-top" },
                        react_1.default.createElement("div", null,
                            react_1.default.createElement("div", { className: "eyebrow purple-text" },
                                react_1.default.createElement(lucide_react_1.BookOpen, { size: 14 }),
                                " YOUR ENGLISH TOOLKIT"),
                            react_1.default.createElement("h1", { className: "page-title" },
                                "Word collection ",
                                react_1.default.createElement("span", null, "\uD83D\uDCD6")),
                            react_1.default.createElement("p", { className: "page-subtitle" }, "Words you've used during completed real-life adventures.")),
                        react_1.default.createElement("div", { className: "room-count" },
                            react_1.default.createElement(lucide_react_1.BookOpen, { size: 18 }),
                            me.vocabulary.length,
                            " practiced words")),
                    react_1.default.createElement("div", { className: "vocab-hero" },
                        react_1.default.createElement("div", { className: "vocab-hero-icon" }, "\uD83D\uDCDA"),
                        react_1.default.createElement("div", null,
                            react_1.default.createElement("span", { className: "section-eyebrow" }, "BUILD YOUR WORD POWER"),
                            react_1.default.createElement("h2", null, "Every new word unlocks a new world."),
                            react_1.default.createElement("p", null, "Practice words naturally inside conversations \u2014 context makes vocabulary stick.")),
                        react_1.default.createElement("button", { className: "primary-btn", onClick: () => navigate('rooms') },
                            "Find vocabulary rooms ",
                            react_1.default.createElement(lucide_react_1.ArrowRight, { size: 17 }))),
                    react_1.default.createElement("section", { className: "v4-review-panel" },
                        react_1.default.createElement("div", { className: "v4-card-head" },
                            react_1.default.createElement("span", null, "\uD83E\uDDE0"),
                            react_1.default.createElement("div", null,
                                react_1.default.createElement("h3", null, "Memory gym"),
                                react_1.default.createElement("small", null,
                                    due,
                                    " words due \u00B7 ",
                                    stats.mastered || 0,
                                    " at review level 3+"))),
                        reviewQuestion ? react_1.default.createElement("div", { className: "v4-review-question" },
                            react_1.default.createElement("h2", null,
                                "What does \u201C",
                                reviewQuestion.word,
                                "\u201D mean?"),
                            reviewQuestion.options.map(o => react_1.default.createElement("button", { key: o, disabled: reviewBusy, onClick: () => void submitReview(o) }, o))) : react_1.default.createElement(react_1.default.Fragment, null,
                            react_1.default.createElement("p", null, reviewResult ? (reviewResult.correct ? 'Correct! Your next review is scheduled. ' : 'Not quite. The definition is: ') + reviewResult.definition : 'Review words over time so they become easier to remember.'),
                            react_1.default.createElement("button", { className: "primary-btn", disabled: reviewBusy || due === 0, onClick: () => void beginReview() },
                                reviewBusy ? 'Loading…' : reviewResult ? 'Next word' : 'Start review',
                                " ",
                                react_1.default.createElement(lucide_react_1.ArrowRight, { size: 16 })))),
                    react_1.default.createElement("div", { className: "vocab-content" },
                        react_1.default.createElement("div", { className: "section-heading" },
                            react_1.default.createElement("div", null,
                                react_1.default.createElement("h2", null, "Your practiced vocabulary"),
                                react_1.default.createElement("p", { className: "muted-copy" }, "This is a practice log, not a verified mastery test."))),
                        me.vocabulary.length === 0 ? react_1.default.createElement("div", { className: "empty-small" },
                            react_1.default.createElement(lucide_react_1.BookOpen, { size: 34 }),
                            react_1.default.createElement("h3", null, "Your word collection is waiting"),
                            react_1.default.createElement("p", null, "Complete a Word Quest room to begin building your vocabulary."),
                            react_1.default.createElement("button", { className: "subtle-btn", onClick: () => navigate('rooms') },
                                "Browse rooms ",
                                react_1.default.createElement(lucide_react_1.ArrowRight, { size: 17 }))) : react_1.default.createElement("div", { className: "vocab-grid" }, me.vocabulary.map(word => react_1.default.createElement("div", { className: "vocab-item", key: word },
                            react_1.default.createElement("div", { className: "vocab-letter" }, word.slice(0, 1).toUpperCase()),
                            react_1.default.createElement("strong", null, word),
                            react_1.default.createElement("span", null,
                                react_1.default.createElement(lucide_react_1.CheckCircle2, { size: 15 }),
                                " ",
                                me.reviews?.find(w => w.word === word) ? `Review level ${me.reviews.find(w => w.word === word)?.level}/5` : 'Encountered'),
                            me.reviews?.find(w => w.word === word) && react_1.default.createElement("small", null, me.reviews.find(w => w.word === word)?.definition)))))),
                screen === 'settings' && react_1.default.createElement(react_1.default.Fragment, null,
                    react_1.default.createElement("div", { className: "section-top" },
                        react_1.default.createElement("div", null,
                            react_1.default.createElement("div", { className: "eyebrow purple-text" },
                                react_1.default.createElement(lucide_react_1.Settings2, { size: 14 }),
                                " YOUR ACCOUNT"),
                            react_1.default.createElement("h1", { className: "page-title" }, "My profile"),
                            react_1.default.createElement("p", { className: "page-subtitle" }, "Your personal information and learning identity."))),
                    react_1.default.createElement("div", { className: "settings-grid" },
                        react_1.default.createElement("div", { className: "settings-card" },
                            react_1.default.createElement("div", { className: "settings-heading" },
                                react_1.default.createElement(lucide_react_1.Users, { size: 20 }),
                                react_1.default.createElement("h2", null, "Account profile")),
                            react_1.default.createElement("div", { className: "account-profile" },
                                react_1.default.createElement(Avatar, { name: me.user.name }),
                                react_1.default.createElement("div", null,
                                    react_1.default.createElement("strong", null, me.user.name),
                                    react_1.default.createElement("small", null, me.user.role === 'admin' ? 'Administrator' : me.user.email))),
                            [['Country', me.user.country], ['University', me.user.institution], ['Program', me.user.major], ['Class code', me.user.class_code || 'Not set']].map(([k, v]) => react_1.default.createElement("div", { className: "setting-row", key: k },
                                react_1.default.createElement("span", null, k),
                                react_1.default.createElement("strong", null, v))),
                            react_1.default.createElement("div", { className: "setting-warning" },
                                react_1.default.createElement(lucide_react_1.Info, { size: 17 }),
                                " Profile editing and verified enrollment are planned extensions.")),
                        react_1.default.createElement("div", { className: "settings-card" },
                            react_1.default.createElement("div", { className: "settings-heading" },
                                react_1.default.createElement(lucide_react_1.LockKeyhole, { size: 20 }),
                                react_1.default.createElement("h2", null, "Account privacy")),
                            react_1.default.createElement("p", { className: "muted-copy" }, "Your account displays only your own profile and progress. Server configuration and credentials are never available in student accounts."),
                            react_1.default.createElement("div", { className: "setting-warning" },
                                react_1.default.createElement(lucide_react_1.ShieldCheck, { size: 17 }),
                                " Application administration is restricted to a dedicated administrator account."))),
                    react_1.default.createElement("div", { className: "info-footer" },
                        react_1.default.createElement(lucide_react_1.ShieldCheck, { size: 18 }),
                        react_1.default.createElement("span", null, "School names are self-reported in this prototype. The service should not be publicly deployed without further security review."))),
                screen === 'admin' && me.user.role === 'admin' && react_1.default.createElement(react_1.default.Fragment, null,
                    react_1.default.createElement("div", { className: "section-top" },
                        react_1.default.createElement("div", null,
                            react_1.default.createElement("div", { className: "eyebrow purple-text" },
                                react_1.default.createElement(lucide_react_1.ShieldCheck, { size: 14 }),
                                " RESTRICTED ACCESS"),
                            react_1.default.createElement("h1", { className: "page-title" },
                                "Admin center ",
                                react_1.default.createElement("span", { className: "title-spark" }, "\u2726")),
                            react_1.default.createElement("p", { className: "page-subtitle" }, "Welcome, Hamza. Administration settings are protected by server-side role checks.")),
                        react_1.default.createElement("div", { className: "room-count" },
                            react_1.default.createElement(lucide_react_1.LockKeyhole, { size: 18 }),
                            " Admin only")),
                    adminBusy && !adminConfig && react_1.default.createElement(Spinner, { label: "Loading private dashboard..." }),
                    react_1.default.createElement("section", { className: "stats-grid" },
                        react_1.default.createElement(StatCard, { label: "STUDENTS", value: (0, api_1.prettyXp)(adminOverview?.students ?? 0), icon: react_1.default.createElement(lucide_react_1.Users, { size: 22 }), detail: "Registered student accounts", tone: "purple" }),
                        react_1.default.createElement(StatCard, { label: "UNIVERSITIES", value: (0, api_1.prettyXp)(adminOverview?.schools ?? 0), icon: react_1.default.createElement(lucide_react_1.GraduationCap, { size: 22 }), detail: "Self-reported institutions", tone: "blue" }),
                        react_1.default.createElement(StatCard, { label: "COMPLETED ROOMS", value: (0, api_1.prettyXp)(adminOverview?.completed_rooms ?? 0), icon: react_1.default.createElement(lucide_react_1.CheckCircle2, { size: 22 }), detail: "All student challenges", tone: "green" }),
                        react_1.default.createElement(StatCard, { label: "TOTAL XP", value: (0, api_1.prettyXp)(adminOverview?.xp_awarded ?? 0), icon: react_1.default.createElement(lucide_react_1.Zap, { size: 22 }), detail: "Awarded XP events", tone: "orange" })),
                    react_1.default.createElement("div", { className: "settings-grid" },
                        react_1.default.createElement("div", { className: "settings-card" },
                            react_1.default.createElement("div", { className: "settings-heading" },
                                react_1.default.createElement(lucide_react_1.BrainCircuit, { size: 20 }),
                                react_1.default.createElement("h2", null, "Private AI configuration")),
                            react_1.default.createElement("div", { className: "provider-tile" },
                                react_1.default.createElement("div", { className: "provider-icon" },
                                    react_1.default.createElement(lucide_react_1.Sparkles, { size: 21 })),
                                react_1.default.createElement("div", null,
                                    react_1.default.createElement("strong", null, "Selected provider"),
                                    react_1.default.createElement("small", null, adminConfig?.selected_provider || 'Loading...'))),
                            adminConfig && [['Gemini API key', adminConfig.gemini_configured ? 'Configured · hidden' : 'Not configured'], ['Configured Gemini model', adminConfig.ai_runtime.configured_model || 'auto'], ['Optional OpenAI-compat API', adminConfig.ai_runtime.openai_compat_configured ? 'Configured · hidden' : 'Not configured'], ['Local Qwen via Ollama', adminConfig.ollama_model], ['Hugging Face MiniLM', adminConfig.local_status?.minilm || (adminConfig.huggingface_semantic ? 'Enabled' : 'Disabled')], ['Hugging Face Whisper', adminConfig.local_status?.whisper || (adminConfig.huggingface_whisper ? 'Enabled' : 'Disabled')], ['Hugging Face Kokoro', adminConfig.local_status?.kokoro || (adminConfig.huggingface_kokoro ? 'Enabled' : 'Disabled')], ['Last dialogue provider', adminConfig.ai_runtime.active_provider],
                                ['Last dialogue model', adminConfig.ai_runtime.active_model || '—'],
                                ['Verified models', adminConfig.ai_runtime.verified_models.join(', ') || '—'],
                                ['Discovered models', adminConfig.ai_runtime.listed_models.slice(0, 6).join(', ') || '—'],
                                ['Last successful inference', adminConfig.ai_runtime.last_success || '—'],
                                ['Inference latency (avg / p50 / p95)', adminConfig.ai_runtime.successes ? `${adminConfig.ai_runtime.average_ms} / ${adminConfig.ai_runtime.p50_ms ?? adminConfig.ai_runtime.average_ms} / ${adminConfig.ai_runtime.p95_ms ?? adminConfig.ai_runtime.average_ms} ms` : '—'],
                                ['AI fallbacks (rate)', `${adminConfig.ai_runtime.fallbacks} (${adminConfig.ai_runtime.fallback_rate_pct ?? 0}%)`],
                                ['Cloud tokens (in / out)', (adminConfig.ai_runtime.tokens_in || adminConfig.ai_runtime.tokens_out) ? `${adminConfig.ai_runtime.tokens_in ?? 0} / ${adminConfig.ai_runtime.tokens_out ?? 0}` : '—'],
                                ['Dialogue turns (AI / offline)', `${adminConfig.dialogue?.llm_turns ?? 0} / ${adminConfig.dialogue?.offline_turns ?? 0}`],
                                ['Clarifications / corrections', `${adminConfig.dialogue?.clarification ?? 0} / ${adminConfig.dialogue?.correction ?? 0}`],
                                ['Stalled / repetitions prevented', `${adminConfig.dialogue?.stalled ?? 0} / ${adminConfig.dialogue?.repetition_prevented ?? 0}`],
                                ['Active inference queue', adminConfig.workers ? `net ${adminConfig.workers['ai-network']?.active ?? 0}/${adminConfig.workers['ai-network']?.capacity ?? 4} · stt ${adminConfig.workers.whisper?.active ?? 0}/1 · tts ${adminConfig.workers.kokoro?.active ?? 0}/1` : '—'],
                                ['Voice avg latency (STT / TTS / cache)', adminConfig.voice_metrics ? `${adminConfig.voice_metrics.whisper_avg_ms} ms / ${adminConfig.voice_metrics.kokoro_avg_ms} ms / ${adminConfig.voice_metrics.kokoro_cache_hits} hits` : '—'],
                                ['Recent AI errors', adminConfig.ai_runtime.recent_errors.slice(-3).map(row => row.model + ' ' + row.error).join(', ') || '—'],
                                ['Loaded local models', Object.keys(adminConfig.local_loaded).filter(key => adminConfig.local_loaded[key]).join(', ') || '—'],
                                ['System resources', adminConfig.system ? `${adminConfig.system.rss_mb ?? '—'} MB RAM · ${adminConfig.system.cpu_cores ?? '—'} cores · ${adminConfig.system.disk_free_gb ?? '—'} GB free` : '—'],
                                ['Database health', (adminOverview?.database_ok ? 'OK' : 'Check required') + (adminConfig.system?.db_size_kb ? ` (${adminConfig.system.db_size_kb} KB)` : '')],
                                ['Active sign-in sessions', String(adminOverview?.active_sessions ?? '—')]].map(([k, v]) => react_1.default.createElement("div", { className: "setting-row", key: k },
                                react_1.default.createElement("span", null, k),
                                react_1.default.createElement("strong", null, v))),
                            react_1.default.createElement("div", { className: "setting-warning" },
                                react_1.default.createElement(lucide_react_1.LockKeyhole, { size: 17 }),
                                " API keys are never sent to the browser, even for Hamza. Edit server-side .env locally and restart to change providers.")),
                        react_1.default.createElement("div", { className: "settings-card" },
                            react_1.default.createElement("div", { className: "settings-heading" },
                                react_1.default.createElement(lucide_react_1.LockKeyhole, { size: 20 }),
                                react_1.default.createElement("h2", null, "Admin password")),
                            react_1.default.createElement("p", { className: "muted-copy" }, "Change the generated password. This signs out all current Hamza sessions."),
                            react_1.default.createElement("form", { className: "auth-form admin-password-form", onSubmit: updateAdminPassword },
                                react_1.default.createElement("div", { className: "field" },
                                    react_1.default.createElement("label", null, "Current password"),
                                    react_1.default.createElement("input", { type: "password", autoComplete: "current-password", value: adminPass.current, onChange: e => setAdminPass({ ...adminPass, current: e.target.value }), required: true })),
                                react_1.default.createElement("div", { className: "field" },
                                    react_1.default.createElement("label", null, "New strong password"),
                                    react_1.default.createElement("input", { type: "password", minLength: 20, autoComplete: "new-password", value: adminPass.next, onChange: e => setAdminPass({ ...adminPass, next: e.target.value }), required: true })),
                                react_1.default.createElement("div", { className: "field" },
                                    react_1.default.createElement("label", null, "Confirm new password"),
                                    react_1.default.createElement("input", { type: "password", minLength: 20, autoComplete: "new-password", value: adminPass.confirmation, onChange: e => setAdminPass({ ...adminPass, confirmation: e.target.value }), required: true })),
                                react_1.default.createElement("button", { className: "primary-btn", disabled: adminBusy },
                                    adminBusy ? 'Updating...' : 'Change admin password',
                                    " ",
                                    react_1.default.createElement(lucide_react_1.ArrowRight, { size: 17 })))))))),
        toast && react_1.default.createElement(Toast, { text: toast, onClose: () => setToast('') }));
}

});
FQ.mount();
