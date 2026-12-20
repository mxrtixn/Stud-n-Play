export type Mode = 'vocabulary' | 'adventure' | 'voice';
export type Screen = 'dashboard' | 'rooms' | 'leaderboard' | 'vocabulary' | 'settings' | 'details' | 'play' | 'admin';
export type Room = {
  id: string; title: string; category: string; difficulty: string; minutes: number;
  icon: string; color: string; npc: string; setting: string; description: string;
  intro: string; vocabulary: string[]; objective_labels: string[]; mode: Mode;
};
export type Profile = {
  id: string; name: string; email: string; country: string; institution_id: string;
  institution: string; major: string; class_code: string; created_at: string; role: 'student' | 'admin'; is_demo: boolean;
};
export type Stats = {xp: number; weekly_xp: number; rooms_completed: number; words_learned: number;
  ranked_xp?:number; streak?:number; completed_today?:number; unique_rooms?:number; modes_completed?:number; reviewed_today?:number; mastered?:number; rankings: {class: number | null; school: number | null; national: number | null}};
export type Activity = {id: string; room_id: string; title: string; mode: Mode; status: string; xp_awarded: number; created_at: string};
export type Me = {user: Profile; stats: Stats; recent: Activity[]; vocabulary: string[]; reviews?: ReviewWord[]};
export type Dialogue = {role: 'user' | 'assistant'; text: string};
export type Session = {
  play_style: "practice"|"ranked"; ranked_xp:number; context:string; verified_turns:number; feedback_log:{answer:string;feedback:string;correct:boolean;objective:string;coaching?:string}[]; id: string; room_id: string; mode: Mode; status: string; turns: number; hints: number;
  xp_awarded: number; selected_words: string[]; used_words: string[]; achieved: number[];
  mistakes: number; speech_turns: number; puzzle: {objective: string; tiles:{id:string;word:string;tip:string}[]; hint:string; explanation:string; step:number; total:number} | null;
  objectives: {label: string; done: boolean}[]; history: Dialogue[]; max_turns: number;
};
export type Entry = {id: string; name: string; major: string; institution: string; class_code: string; xp: number; rooms_completed: number; rank: number; is_demo: boolean};
export type LeaderboardData = {scope: string; period: string; entries: Entry[]; you: string; requires_class_code: boolean; self_reported: boolean; your_rank?:number|null};
export type AdminConfig = {
  version?: string;
  dialogue?: {
    clarification: number; stalled: number; correction: number;
    repetition_prevented?: number; filtered_acknowledgment?: number;
    llm_turns?: number; offline_turns?: number;
  };
  selected_provider: string; gemini_configured: boolean; ollama_model: string;
  ai_runtime: {
    active_provider: string; active_model: string | null; configured_model?: string;
    verified_models: string[]; listed_models: string[]; last_success: string | null;
    successes: number; average_ms: number; p50_ms?: number; p95_ms?: number;
    fallbacks: number; fallback_rate_pct?: number; requests_total?: number;
    tokens_in?: number; tokens_out?: number;
    openai_compat_configured?: boolean;
    recent_errors: { model: string; error: string; at?: string }[];
  };
  local_loaded: Record<string, boolean>;
  local_status?: Record<string, string>;
  voice_metrics?: { whisper_runs: number; whisper_avg_ms: number; kokoro_runs: number; kokoro_avg_ms: number; kokoro_cache_hits: number };
  workers?: Record<string, { active?: number; capacity?: number; timeouts?: number; busy_rejections?: number }>;
  system?: { rss_mb?: number | null; cpu_cores?: number; disk_free_gb?: number | null; db_size_kb?: number; demo_users_enabled?: boolean; security_notice?: string };
  huggingface_semantic: boolean; huggingface_whisper: boolean; huggingface_kokoro: boolean; note: string;
};

export async function api<T>(path: string, options: RequestInit = {}): Promise<T> {
  const controller = new AbortController();
  const timeout = path.includes('/voice/transcribe') ? 55000 : path.includes('/message') ? 13000 : 18000;
  const timer = setTimeout(() => controller.abort(), timeout);
  try {
    const response = await fetch('/api' + path, {
      ...options, signal: controller.signal, credentials: 'same-origin',
      headers: options.body instanceof FormData ? options.headers : {'Content-Type':'application/json', ...(options.headers || {})}, cache:'no-store'
    });
    const ct = response.headers.get('content-type') || '';
    const data = ct.includes('application/json') ? await response.json() : await response.text();
    if (!response.ok) {
      const d = typeof data === 'object' && data ? data.detail : data;
      const message = typeof d === 'string' ? d : Array.isArray(d) ? d.map(x=>x.msg).join('; ') : 'Server busy. Please try again.';
      throw Object.assign(new Error(message || 'Server busy. Please try again.'), {status:response.status});
    }
    return data as T;
  } catch (e) {
    if (controller.signal.aborted) throw new Error('The request took too long. Your saved progress is safe; try again.');
    if (e instanceof TypeError) throw new Error('Connection interrupted. Check the network and try again.');
    throw e;
  } finally {clearTimeout(timer);}
}

export const post = <T>(url: string, data: unknown) => api<T>(url, {method: 'POST', body: JSON.stringify(data)});

export function initials(name: string) {
  return name.trim().split(/\s+/).slice(0,2).map(x => x.charAt(0).toUpperCase()).join('');
}
export const prettyXp = (n: number) => new Intl.NumberFormat('en-US').format(n);

export type Features = {server_transcription: boolean; server_speech: boolean};
export type AdminOverview = {database_ok:boolean;active_sessions:number;students: number; schools: number; completed_rooms: number; xp_awarded: number};

export type ReviewWord = {word:string;definition:string;level:number;due_at:string;due:boolean};
export type ReviewQuestion = {id:string;word:string;options:string[]};
