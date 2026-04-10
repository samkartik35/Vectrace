import { useState, useEffect, useCallback } from 'react';
import axios from 'axios';
import './index.css';

const API = 'http://127.0.0.1:8000';
const SID = 'frontend_user';

const CONCEPT_PATH = [
  { id:'K-08', name:'Scalars vs Vectors',      emoji:'📏' },
  { id:'K-09', name:'Vector Addition',         emoji:'➕' },
  { id:'K-10', name:'Unit Vectors',            emoji:'📍' },
  { id:'K-11', name:'Position Vector',         emoji:'📌' },
  { id:'K-12', name:'Displacement',            emoji:'↗️' },
  { id:'K-02', name:'Velocity & Accel',        emoji:'⚡' },
  { id:'K-13', name:'Inst. Velocity',          emoji:'⏱️' },
  { id:'K-14', name:'Avg Acceleration',        emoji:'📐' },
  { id:'K-15', name:'Inst. Acceleration',      emoji:'🎯' },
  { id:'K-16', name:'Uniform Motion',          emoji:'🚶' },
  { id:'K-17', name:'Uniformly Accel. Motion', emoji:'🚀' },
  { id:'K-01', name:'SUVAT Equations',         emoji:'📝' },
  { id:'K-05', name:'Motion Graphs',           emoji:'📊' },
  { id:'K-06', name:'Relative Motion',         emoji:'🚂' },
  { id:'K-04', name:'Free Fall',               emoji:'🌍' },
  { id:'K-03', name:'H/V Independence',        emoji:'↔️' },
  { id:'K-18', name:'Time of Flight',          emoji:'⏰' },
  { id:'K-19', name:'Maximum Height',          emoji:'⛰️' },
  { id:'K-20', name:'Horizontal Range',        emoji:'📏' },
  { id:'K-07', name:'Projectile Motion',       emoji:'🏹' },
];

const BADGE_DEFS = {
  first_answer:     { icon:'🚀', name:'First Step',  desc:'Submitted your first answer' },
  first_correct:    { icon:'⭐', name:'Spark',        desc:'Got your first correct answer' },
  recovery:         { icon:'💪', name:'Comeback',     desc:'Completed recovery mode' },
  streak_3:         { icon:'🔥', name:'On Fire',      desc:'3-session practice streak' },
  persistence:      { icon:'🔁', name:'Persistent',   desc:'Kept going after 3 wrong answers' },
  explorer:         { icon:'🧭', name:'Explorer',     desc:'Attempted every concept' },
  mastered_concept: { icon:'🏅', name:'Expert',       desc:'Mastered a concept (80%+)' },
  reflector:        { icon:'🔍', name:'Reflector',    desc:'Reflected on a mistake' },
};

const ALONE_STATS = [
  '72% of students also find this concept tricky at first.',
  'Most students need several attempts before this one clicks.',
  'Even top students struggled here initially.',
  'This is one of the harder parts of Kinematics. Keep going.',
];

const REFLECTION_OPTIONS = [
  { id: 'formula_selection', label: '📐 Formula selection', weights: { correct: 0, conceptual_error: 1.0, procedural_error: 0.0, guess: 0.0 } },
  { id: 'vector_direction',  label: '↔️ Vector direction / sign', weights: { correct: 0, conceptual_error: 0.6, procedural_error: 0.4, guess: 0.0 } },
  { id: 'calculation',       label: '🔢 Calculation mistake', weights: { correct: 0, conceptual_error: 0.0, procedural_error: 1.0, guess: 0.0 } },
  { id: 'not_sure',          label: '🤷 Not sure what went wrong', weights: { correct: 0, conceptual_error: 0.0, procedural_error: 0.0, guess: 1.0 } },
];

const INIT_CLUSTERS = [
  { name: 'Vectors', label: 'Vectors & Components' },
  { name: 'Velocity', label: 'Velocity & Displacement' },
  { name: 'Acceleration', label: 'Acceleration' },
  { name: 'Equations of Motion', label: 'Equations of Motion' },
  { name: 'Motion Graphs', label: 'Motion Graphs' },
  { name: 'Projectile Motion', label: 'Projectile Motion' },
];

function useLS(key, init) {
  const [v, sv] = useState(() => { try { const s=localStorage.getItem(key); return s?JSON.parse(s):init; } catch{return init;} });
  const set = x => { const n=typeof x==='function'?x(v):x; sv(n); try{localStorage.setItem(key,JSON.stringify(n));}catch{} };
  return [v, set];
}


/* ── Initialization Flow ─────────────────────────────────────── */
function InitializationFlow({ onComplete }) {
  const [ratings, setRatings] = useState({});
  const [loading, setLoading] = useState(false);

  const handleSubmit = async () => {
    setLoading(true);
    try {
      const ratingList = INIT_CLUSTERS.map(c => ({ cluster_name: c.name, rating: ratings[c.name] || 0 }));
      await axios.post(`${API}/initialize`, { student_id: SID, ratings: ratingList });
      onComplete();
    } catch { onComplete(); }
    setLoading(false);
  };

  return (
    <div className="init-flow">
      <div className="init-header">
        <span style={{fontSize:'3rem'}}>✨</span>
        <h2>Welcome to VecTrace</h2>
        <p>Set your starting levels to launch your AI path.</p>
      </div>
      <div className="init-clusters">
        {INIT_CLUSTERS.map(c => (
          <div key={c.name} className="init-cluster">
            <div className="init-cluster-label">{c.label}</div>
            <div className="init-rating-row">
              {[0,1,2,3,4,5].map(v => (
                <button key={v} className={`init-dot ${(ratings[c.name]??-1)===v?'active':''}`} onClick={() => setRatings(p=>({...p, [c.name]:v}))}>{v}</button>
              ))}
            </div>
          </div>
        ))}
      </div>
      <button className="submit-btn" style={{width:'100%', marginBottom:'15px'}} onClick={handleSubmit} disabled={loading}>{loading ? '⏳ Booting Neural Path…' : 'Start Journey →'}</button>
      <button className="next-btn" style={{background:'transparent', border:'none', color:'var(--text-muted)'}} onClick={onComplete}>Skip mapping</button>
    </div>
  );
}


/* ── Sub-components ──────────────────────────────────────────── */
function GrowthMap({ profile }) {
  const nodes = profile?.concept_nodes ?? {};
  return (
    <div>
      <p className="section-title">Your Concept Journey</p>
      <p className="section-sub">Follow the nodes. Each is a specific skill mapped by the engine.</p>
      <div className="growth-list">
        {CONCEPT_PATH.map(c => {
          const node = nodes[c.id]; const m = node?.mastery ?? 0.5; const pct = Math.round(m*100);
          let st = { border: 'var(--border-subtle)', ring: '#60a5fa', color: '#93c5fd', label: 'Learning' };
          if (m >= 0.7) st = { border: 'rgba(168, 85, 247, 0.5)', ring: 'var(--neon-purple)', color: '#d8b4fe', label: 'Advanced' };
          else if (m >= 0.4) st = { border: 'rgba(59, 130, 246, 0.4)', ring: 'var(--neon-blue)', color: '#93c5fd', label: 'Proficient' };
          else if (node?.attempts > 0) st = { border: 'rgba(16, 185, 129, 0.4)', ring: 'var(--neon-green)', color: '#a7f3d0', label: 'Beginner' };
          
          return (
            <div key={c.id} className="gnode" style={{ borderColor: st.border }}>
              <div className="gnode-left">
                <span className="gnode-emoji">{c.emoji}</span>
                <div>
                  <div className="gnode-name">{c.name}</div>
                  <div className="gnode-status" style={{color: st.color}}><span className="status-dot" style={{background: st.ring}}/> {st.label}</div>
                </div>
              </div>
              <div className="gnode-right">
                <div className="gnode-pct" style={{color: st.color}}>{pct}%</div>
                <div className="gnode-bar-track"><div className="gnode-bar-fill" style={{width:`${pct}%`, background: st.ring}} /></div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

function ProgressChart({ history }) {
  if (!history || history.length < 2) return <div style={{padding:'40px', textAlign:'center', color:'var(--text-muted)'}}>📉 Complete more questions to unlock graph.</div>;
  const W=540, H=180, PL=44, PT=12, PR=12, PB=28, iW=W-PL-PR, iH=H-PT-PB;
  const sessions = history.slice(-12); const xStep = iW / Math.max(sessions.length-1, 1);
  const COLORS = { 'K-01':'#a855f7','K-02':'#ec4899','K-03':'#3b82f6','K-04':'#10b981','K-05':'#14b8a6','K-06':'#f59e0b','K-07':'#f43f5e' };
  return (
    <div>
      <p className="section-title">Mastery Trajectory</p>
      <svg viewBox={`0 0 ${W} ${H}`} style={{width:'100%', background:'var(--bg-glass)', borderRadius:'16px', padding:'20px'}}>
        {[0,25,50,75,100].map(p => {
          const y = PT + iH*(1-p/100);
          return <g key={p}><line x1={PL} y1={y} x2={W-PR} y2={y} stroke="rgba(255,255,255,0.05)" strokeDasharray="3 3"/><text x={PL-4} y={y+4} textAnchor="end" fontSize="9" fill="var(--text-muted)">{p}%</text></g>;
        })}
        {sessions.map((_,i) => <text key={i} x={PL+i*xStep} y={H-6} textAnchor="middle" fontSize="9" fill="var(--text-muted)">{i+1}</text>)}
        {CONCEPT_PATH.slice(0,7).map(c => {
          const pts = sessions.map((s,i) => `${PL+i*xStep},${PT+iH*(1-(s.snapshot?.[c.id]??0.5))}`);
          return (
            <g key={c.id}>
              <polyline points={pts.join(' ')} fill="none" stroke={COLORS[c.id]} strokeWidth="2" opacity="0.8"/>
              {pts.map((pt,i) => <circle key={i} cx={pt.split(',')[0]} cy={pt.split(',')[1]} r="3" fill={COLORS[c.id]}/>)}
            </g>
          );
        })}
      </svg>
    </div>
  );
}

function BadgePanel({ earned }) {
  return (
    <div>
      <p className="section-title">Achievements</p>
      <div className="badge-grid">
        {Object.entries(BADGE_DEFS).map(([id, def]) => {
          const ok = earned.includes(id);
          return (
            <div key={id} className={`badge-card ${ok?'earned':'locked'}`}>
              <div className="badge-icon">{ok ? def.icon : '🔒'}</div>
              <div className="badge-name">{def.name}</div>
              <div className="badge-desc">{ok ? def.desc : 'Keep learning'}</div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

function ReflectionPrompt({ questionId, onSubmit }) {
  const [selected, setSelected] = useState(null);
  const handleSubmit = async () => {
    if(!selected) return;
    const optWeight = REFLECTION_OPTIONS.find(o=>o.id===selected)?.weights || { conceptual_error:0, procedural_error:0, guess:0, correct:0 };
    try { await axios.post(`${API}/reflect`, { student_id: SID, question_id: questionId, confusion_area: selected, weights: optWeight }); } catch {}
    onSubmit(selected);
  };
  return (
    <div className="reflection-prompt">
      <div className="refl-header"><span>🔍 What went wrong? Help the AI adapt.</span></div>
      <div className="refl-options">
        {REFLECTION_OPTIONS.map(opt => <button key={opt.id} className={`refl-btn ${selected===opt.id?'active':''}`} onClick={()=>setSelected(opt.id)}>{opt.label}</button>)}
      </div>
      <button className="refl-submit" onClick={handleSubmit} disabled={!selected}>Save Reflection</button>
    </div>
  );
}

function LearningPath({ rec, onRefresh, switchToQuiz }) {
  const [loading, setLoading] = useState(false);
  const refresh = async () => { setLoading(true); await onRefresh(); setLoading(false); };
  if (!rec) return <div style={{textAlign:'center', padding:'40px'}}><p>Answer questions to generate Path.</p><button className="submit-btn" onClick={switchToQuiz}>Start Quiz</button></div>;
  
  return (
    <div>
      <div style={{display:'flex',justifyContent:'space-between',marginBottom:'20px'}}>
        <h3 className="section-title">AI Learning Path</h3>
        <button className="pill-btn" onClick={refresh} title="Refresh">{loading?'⏳':'↻'}</button>
      </div>
      <div style={{background:'rgba(168,85,247,0.1)', padding:'20px', borderRadius:'16px', marginBottom:'20px', border:'1px solid rgba(168,85,247,0.3)'}}>
        <strong>AI Analysis:</strong> <span style={{color:'var(--text-muted)'}}>{rec.summary.replace(/\*\*/g, '')}</span>
      </div>
      {rec.path.map((item, i) => (
        <div key={item.concept_id} className="lp-card">
          <div className="lp-card-top">
            <div className="lp-card-left">
              <span className="lp-rank">#{i+1}</span>
              <span style={{fontSize:'1.5rem'}}>{item.emoji}</span>
              <div><div className="lp-name">{item.name}</div><div style={{color:'var(--neon-blue)', fontSize:'0.85rem', fontWeight:'600'}}>{item.status.replace('_',' ')}</div></div>
            </div>
            <div className="lp-mastery-ring">{Math.round(item.mastery*100)}%</div>
          </div>
          <p className="lp-reason">{item.reason}</p>
          <div className="lp-approach"><span className="lp-approach-label">Approach</span>{item.approach}</div>
        </div>
      ))}
    </div>
  );
}

/* ── Main App ───────────────────────────────────────────────── */
export default function App() {
  const [initialized, setInitialized] = useLS('vt_initialized', false);
  const [streak, setStreak]         = useLS('vt_streak', { date:null, count:0 });
  const [badges, setBadges]         = useLS('vt_badges', []);
  const [history, setHistory]       = useLS('vt_history', []);
  const [totalDone, setTotalDone]   = useLS('vt_total', 0);
  const [sesCorrect, setSesCorrect] = useLS('vt_scorrect', 0);

  const [questions, setQuestions]   = useState([]);
  const [concepts, setConcepts]     = useState({});
  const [currentQ, setCurrentQ]     = useState(null);
  const [selOpt, setSelOpt]         = useState(null);
  const [phase, setPhase]           = useState('answering');
  const [result, setResult]         = useState(null);
  const [profile, setProfile]       = useState(null);
  const [loading, setLoading]       = useState(false);
  const [consWrong, setConsWrong]   = useState(0);
  const [inRecovery, setInRecovery] = useState(false);
  const [activeTab, setActiveTab]   = useState('quiz');
  const [nextQId, setNextQId]       = useState(null);
  const [rec, setRec]               = useState(null);
  const [showReflection, setShowReflection] = useState(false);

  const fetchRec = useCallback(async () => { try { const r = await axios.get(`${API}/recommend/${SID}`); setRec(r.data); } catch {} }, []);

  useEffect(() => { if (activeTab === 'journey' || activeTab === 'aipath') fetchRec(); }, [activeTab, fetchRec]);

  useEffect(() => {
    Promise.all([axios.get(`${API}/questions`), axios.get(`${API}/concepts`), axios.get(`${API}/profile/${SID}`).catch(()=>({data:null}))])
      .then(([qr, cr, pr]) => {
        const qs = [...qr.data].sort(()=>Math.random()-0.5);
        setQuestions(qs); setConcepts(cr.data); setCurrentQ(qs[0]);
        if(pr.data) setProfile(pr.data);
      }).catch(console.error);
  }, []);

  const handleSubmit = async () => {
    if (!selOpt || loading) return;
    setLoading(true);
    try {
      const res = await axios.post(`${API}/submit_answer`, { student_id: SID, question_id: currentQ.id, selected_option: selOpt });
      const r = res.data;
      setResult(r); setPhase('answered');
      setTotalDone(t=>t+1);
      if (totalDone===0) setBadges(b=>[...new Set([...b, 'first_answer'])]);
      if (r.next_question_id) setNextQId(r.next_question_id);
      axios.get(`${API}/profile/${SID}`).then(pr => {
        setProfile(pr.data);
        const sn={}; Object.entries(pr.data.concept_nodes??{}).forEach(([k,n])=>sn[k]=n.mastery);
        setHistory(h=>[...h, {date:new Date().toISOString(), snapshot:sn}].slice(-50));
      });

      if (!r.is_correct) setShowReflection(true);
      if (r.is_correct) {
        setSesCorrect(s=>s+1); setConsWrong(0); setInRecovery(false);
      } else {
        setConsWrong(c=>c+1);
      }
    } catch {}
    setLoading(false);
  };

  const goNext = () => {
    setShowReflection(false);
    if (consWrong >= 3 && !inRecovery) { setInRecovery(true); setPhase('recovery'); return; }
    let q = nextQId ? questions.find(x=>x.id===nextQId) : null;
    if (!q) {
      const pool = questions.filter(x=>x.id!==currentQ?.id);
      q = inRecovery ? pool.filter(x=>x.difficulty==='easy')[0] || pool[0] : pool[Math.floor(Math.random()*pool.length)];
    }
    if (q) setCurrentQ(q);
    setSelOpt(null); setResult(null); setPhase('answering'); setNextQId(null);
  };

  const TABS = [
    { id:'quiz',     icon:'⚡', label:'Quiz'     },
    { id:'journey',  icon:'🗺️', label:'Journey'  },
    { id:'aipath',   icon:'🤖', label:'AI Path'  },
    { id:'progress', icon:'📈', label:'Progress' },
    { id:'badges',   icon:'🏅', label:'Badges'   },
  ];

  if (!initialized) return <div className="app-container"><InitializationFlow onComplete={() => setInitialized(true)} /></div>;
  if (!currentQ) return <div className="loading-screen">Loading Matrix…</div>;

  return (
    <div className="app-container">
      <div className="header">
        <div className="title-group">
          <h1><span>⚛️</span> VecTrace</h1>
          <p>Cognitive Architecture Core</p>
        </div>
      </div>

      <div className="tab-nav">
        {TABS.map(t => (
          <button key={t.id} className={`tab-btn ${activeTab===t.id?'active':''}`} onClick={()=>setActiveTab(t.id)}>
            {t.icon} {t.label}
          </button>
        ))}
      </div>

      {activeTab==='quiz' && (
        <div className="tab-content">
          {phase==='recovery' && (
            <div style={{textAlign:'center', padding:'40px'}}>
              <h2>🔄 Quick Reset</h2><p>Let's drop the difficulty to rebuild momentum.</p>
              <button className="submit-btn" onClick={()=>{setConsWrong(0);goNext();}}>Continue</button>
            </div>
          )}

          {phase!=='recovery' && (
            <>
              {inRecovery && <div className="recovery-indicator">🔄 Recovery Mode Active</div>}
              <div className="question-meta">
                <span className="q-id">{currentQ.id}</span>
                {currentQ.concept_tags?.map(t => <span key={t} className="concept-chip">{concepts[t]?.name??t}</span>)}
                <span className="diff-chip">{currentQ.difficulty}</span>
              </div>
              <div className="question-card">{currentQ.text}</div>
              <div className="options-grid">
                {currentQ.options.map(o => {
                  let c='option-btn';
                  if(phase==='answering' && selOpt===o.id) c+=' selected';
                  else if(phase==='answered') {
                    if(o.id===currentQ.correct_option) c+=' correct';
                    else if(selOpt===o.id) c+=' wrong';
                  }
                  return (
                    <button key={o.id} className={c} onClick={()=>phase==='answering'&&setSelOpt(o.id)} disabled={phase==='answered'}>
                      <span className="option-letter">{o.id}</span>{o.text}
                    </button>
                  );
                })}
              </div>

              {phase==='answering' && (
                <div className="action-row"><button className={`submit-btn ${!selOpt?'disabled':''}`} onClick={handleSubmit} disabled={!selOpt||loading}>Initialize Check</button></div>
              )}

              {phase==='answered' && result && (
                <div className={`feedback-card ${result.is_correct?'correct':'incorrect'}`}>
                  <div className="feedback-header">{result.is_correct ? '✅ System Confirmed' : '🚨 System Alert'}</div>
                  <div className="feedback-text">{result.feedback}</div>
                  {showReflection && !result.is_correct && <ReflectionPrompt questionId={currentQ.id} onSubmit={(area)=>{setShowReflection(false);}} />}
                  <button className="next-btn" onClick={goNext}>{consWrong>=3&&!inRecovery ? 'Start Recovery' : 'Next Node →'}</button>
                </div>
              )}
            </>
          )}
        </div>
      )}

      {activeTab==='journey' && <div className="tab-content"><GrowthMap profile={profile} /></div>}
      {activeTab==='aipath' && <div className="tab-content"><LearningPath rec={rec} onRefresh={fetchRec} switchToQuiz={()=>setActiveTab('quiz')} /></div>}
      {activeTab==='progress' && <div className="tab-content"><ProgressChart history={history} /></div>}
      {activeTab==='badges' && <div className="tab-content"><BadgePanel earned={badges} /></div>}
    </div>
  );
}
