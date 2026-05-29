import React, { useState, useEffect, useRef, useCallback, useMemo } from 'react';
import { getEmployees } from '../api/employees';
import { getTeams } from '../api/teams';
import EmployeeModal from '../components/EmployeeModal';
import TeamModal from '../components/TeamModal';
import { getMessages, saveMessages as saveMessagesAPI, askAgent, askTeamAgent } from '../api/chat';
import ReactMarkdown from 'react-markdown';
// ─── Constants ────────────────────────────────────────────────────────────────

const POSITION_LABELS = {
  intern: 'Intern', jr: 'Junior', sr: 'Senior',
  tl: 'Team Lead', manager: 'Manager', hod: 'Head of Dept',
};

const AI_MODEL_LABELS = {
  'openai-4o-mini':    'GPT-4o Mini',
  'gemini-2.5-pro':    'Gemini 2.5 Pro',
  'claude-sonnet-4.6': 'Claude Sonnet 4.6',
};

const MAX_OPEN_CHATS = 3;

// ─── Mock AI replies ───────────────────────────────────────────────────────────

const EMPLOYEE_REPLIES = [
  "Got it! I'll get started on that right away.",
  "Sure, I can handle that. Give me a moment to analyze the requirements.",
  "Understood. Based on my analysis, I'd suggest we approach this systematically.",
  "Great question! Let me break this down for you.",
  "I've reviewed the details. Here's my initial assessment...",
  "On it! I'll prioritize this and have an update for you shortly.",
  "Interesting task. I'll apply my expertise to deliver the best outcome.",
  "Acknowledged. I'm already processing this request.",
];

const TEAM_REPLIES = (teamName, members) => {
  const mentionMember = members?.[0]?.name || 'the team';
  return [
    `The ${teamName} team is on it! We'll coordinate internally and get back to you.`,
    `Thanks for reaching out. @${mentionMember} will take the lead on this one.`,
    `Understood! The team has been briefed. Expect an update shortly.`,
    `Great — we've discussed this internally. @${mentionMember} and I will handle it together.`,
    `The ${teamName} team acknowledges this. We're splitting the work for maximum efficiency.`,
    `Noted! @${mentionMember} is already looking into it. We'll sync up and report back.`,
  ];
};


// Chat messages are saved in chatting/*.json under keys like "employee_3" or "team_1"
function getChatKey(type, id) {
  return `${type}_${id}`;
}
// ─── Helpers ──────────────────────────────────────────────────────────────────

function formatTime(ts) {
  return new Date(ts).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
}

function randomReply(arr) {
  return arr[Math.floor(Math.random() * arr.length)];
}

function Avatar({ src, name, size = 38, radius = '50%' }) {
  return (
    <div style={{
      width: size, height: size, borderRadius: radius, flexShrink: 0,
      overflow: 'hidden', background: 'var(--color-tab-bg)',
      display: 'flex', alignItems: 'center', justifyContent: 'center',
      fontSize: size * 0.38,
    }}>
      {src
        ? <img src={src} alt={name} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
        : (name?.[0] || '?')}
    </div>
  );
}

// ─── @Mention Input ───────────────────────────────────────────────────────────

function MentionInput({ value, onChange, onSend, members }) {
  const [mentionQuery, setMentionQuery]   = useState('');
  const [mentionOpen, setMentionOpen]     = useState(false);
  const [mentionIndex, setMentionIndex]   = useState(0);
  const [cursorPos, setCursorPos]         = useState(0);
  const textareaRef = useRef();

  const filtered = members.filter((m) =>
    m.name.toLowerCase().includes(mentionQuery.toLowerCase())
  );

  const handleChange = (e) => {
    const val = e.target.value;
    const pos = e.target.selectionStart;
    onChange(val);
    setCursorPos(pos);

    // Detect @ mention
    const textBefore = val.slice(0, pos);
    const match = textBefore.match(/@(\w*)$/);
    if (match) {
      setMentionQuery(match[1]);
      setMentionOpen(true);
      setMentionIndex(0);
    } else {
      setMentionOpen(false);
    }
  };

  const insertMention = (member) => {
    const textBefore = value.slice(0, cursorPos);
    const textAfter  = value.slice(cursorPos);
    const atStart    = textBefore.lastIndexOf('@');
    const newText    = textBefore.slice(0, atStart) + `@${member.name} ` + textAfter;
    onChange(newText);
    setMentionOpen(false);
    setTimeout(() => textareaRef.current?.focus(), 0);
  };

  const handleKeyDown = (e) => {
    if (mentionOpen) {
      if (e.key === 'ArrowDown') { e.preventDefault(); setMentionIndex((i) => Math.min(i + 1, filtered.length - 1)); }
      if (e.key === 'ArrowUp')   { e.preventDefault(); setMentionIndex((i) => Math.max(i - 1, 0)); }
      if (e.key === 'Enter' && filtered[mentionIndex]) { e.preventDefault(); insertMention(filtered[mentionIndex]); return; }
      if (e.key === 'Escape') { setMentionOpen(false); return; }
    }
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      onSend();
    }
  };

  // Render mentions highlighted in preview
  const renderHighlighted = (text) => {
    const parts = text.split(/(@\w+)/g);
    return parts.map((part, i) =>
      part.startsWith('@')
        ? <span key={i} style={{ color: 'var(--color-primary)', fontWeight: 700 }}>{part}</span>
        : part
    );
  };

  return (
    <div style={{ position: 'relative', flex: 1 }}>
      {/* Mention popup */}
      {mentionOpen && filtered.length > 0 && (
        <div style={{
          position: 'absolute', bottom: '100%', left: 0, right: 0,
          background: 'white', border: '1.5px solid var(--color-border)',
          borderRadius: 12, boxShadow: 'var(--shadow-hover)',
          marginBottom: 6, maxHeight: 180, overflowY: 'auto', zIndex: 100,
        }}>
          {filtered.map((m, idx) => (
            <div
              key={m.id}
              onMouseDown={(e) => { e.preventDefault(); insertMention(m); }}
              style={{
                display: 'flex', alignItems: 'center', gap: '0.6rem',
                padding: '0.6rem 0.9rem', cursor: 'pointer',
                background: idx === mentionIndex ? 'var(--color-card)' : 'transparent',
                borderBottom: '1px solid var(--color-border)',
              }}
            >
              <Avatar src={m.photo_url} name={m.name} size={28} />
              <div>
                <div style={{ fontSize: '0.85rem', fontWeight: 600, color: 'var(--color-heading)' }}>{m.name}</div>
                <div style={{ fontSize: '0.72rem', color: 'var(--color-text)' }}>{POSITION_LABELS[m.position]}</div>
              </div>
            </div>
          ))}
        </div>
      )}
      <textarea
        ref={textareaRef}
        value={value}
        onChange={handleChange}
        onKeyDown={handleKeyDown}
        placeholder="Type a message… (@ to mention)"
        rows={1}
        style={{
          width: '100%', resize: 'none', border: 'none', outline: 'none',
          background: 'transparent', fontFamily: 'var(--font)',
          fontSize: '0.92rem', color: 'var(--color-strong)',
          lineHeight: 1.5, maxHeight: 100, overflowY: 'auto',
        }}
      />
    </div>
  );
}

// ─── Team Chat: deterministic color per employee name ────────────────────────
const EMPLOYEE_COLORS = [
  '#6C7FD8', '#5ECFB1', '#F5A623', '#E84C3D', '#9B59B6',
  '#1ABC9C', '#E67E22', '#2980B9', '#27AE60', '#C0392B',
];
function getEmployeeColor(name) {
  let hash = 0;
  for (let i = 0; i < name.length; i++) hash = name.charCodeAt(i) + ((hash << 5) - hash);
  return EMPLOYEE_COLORS[Math.abs(hash) % EMPLOYEE_COLORS.length];
}

// ─── Verbose Message Bubble (TL trace / orchestration steps) ──────────────────
function VerboseMessage({ msg }) {
  const [expanded, setExpanded] = useState(true);
  return (
    <div style={{ display: 'flex', gap: '0.4rem', alignItems: 'flex-start', padding: '0 0.25rem' }}>
      <div style={{ fontSize: '0.85rem', marginTop: 2, flexShrink: 0 }}>⚙️</div>
      <div
        style={{
          flex: 1, background: 'rgba(108,127,216,0.07)',
          border: '1px dashed rgba(108,127,216,0.3)', borderRadius: 8,
          padding: '0.35rem 0.6rem', fontSize: '0.75rem',
          color: '#6C7FD8', lineHeight: 1.4,
          cursor: 'pointer', userSelect: 'none',
        }}
        onClick={() => setExpanded(e => !e)}
      >
        <span style={{ fontWeight: 700, marginRight: '0.3rem' }}>{msg.sender_name}:</span>
        {expanded ? msg.text : msg.text.slice(0, 80) + (msg.text.length > 80 ? '…' : '')}
        <span style={{ marginLeft: '0.4rem', opacity: 0.5, fontSize: '0.65rem' }}>{expanded ? '▲ collapse' : '▼ expand'}</span>
      </div>
    </div>
  );
}

// ─── Single Chat Window ───────────────────────────────────────────────────────

function ChatWindow({ chat, onClose, onOpenDetail, index, isFullscreen, onToggleFullscreen }) {
  const { type, data } = chat;
  const chatKey = getChatKey(type, data.id);
  const isTeam = type === 'team';
  const members = isTeam ? (data.members_detail || []) : [];
  const teamLead = isTeam ? data.team_lead_detail : null;

  const [messages, setMessages] = useState([]);
  const [loadingMsgs, setLoadingMsgs] = useState(true);
  // Team-specific state
  const [teamMode, setTeamMode] = useState('mention'); // 'mention' | 'autonomous'
  const [teamLoading, setTeamLoading] = useState(false);
  const [teamLoadingText, setTeamLoadingText] = useState('Team Lead orchestrating');

  // Load messages from server JSON file on mount
  useEffect(() => {
    getMessages(chatKey)
      .then((res) => {
        const data = res.data;
        if (data.length > 0) {
          setMessages(data);
        } else {
          // Seed welcome message first time
          const now = Date.now();
          const teamName = chat.data.name;
          const tlName = chat.data.team_lead_detail?.name || 'Team Lead';
          const mock = isTeam ? [
            { id: 1, sender: 'ai', sender_name: tlName, sender_type: 'employee', text: `Hello! The ${teamName} team is ready. You can @mention a team member or switch to Autonomous Mode so the Team Lead can take charge.`, is_verbose: false, ts: now },
          ] : [
            { id: 1, sender: 'ai', text: `Hello! I'm ${chat.data.name}. How can I assist you today?`, ts: now },
          ];
          setMessages(mock);
          saveMessagesAPI(chatKey, mock).catch(() => {});
        }
      })
      .catch(() => {})
      .finally(() => setLoadingMsgs(false));
  }, [chatKey]);

  

  const [input, setInput]       = useState('');
  const [typing, setTyping]     = useState(false);
  const messagesEndRef = useRef();

  const mediaUrls = useMemo(() => {
    const urlRegex = /(https?:\/\/[^\s]+?\.(?:jpeg|jpg|gif|png|webp|mp4|webm|ogg))/gi;
    return input.match(urlRegex) || [];
  }, [input]);
  const nextId = useRef(messages.length + 10);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, typing]);

 const sendMessage = useCallback(async () => {
    const text = input.trim();
    if (!text) return;

    const userMsg = {
      id: nextId.current++, sender: 'user', sender_type: 'user',
      text, ts: Date.now(),
    };
    const updated = [...messages, userMsg];
    setMessages(updated);
    saveMessagesAPI(chatKey, updated).catch(() => {});
    setInput('');

    // Build conversation history (last 10 messages)
    const history = messages.slice(-10).map((m) => ({
      role: m.sender === 'user' ? 'user' : 'assistant',
      content: m.text,
    }));

    if (isTeam) {
      // ── TEAM CHAT ──────────────────────────────────────────────────────────
      setTeamLoading(true);
      try {
        // Parse @mentions against team member names
        let mentionedIds = [];
        let mentionedNames = [];
        if (teamMode === 'mention') {
          const allMemberOptions = [
            ...members,
            ...(teamLead ? [teamLead] : []),
          ];
          const textLower = text.toLowerCase();
          const mentionedMembers = allMemberOptions.filter(m => {
            const nameLower = m.name.toLowerCase();
            const firstNameLower = nameLower.split(' ')[0];
            return textLower.includes(`@${nameLower}`) || textLower.includes(`@${firstNameLower}`);
          });
          mentionedIds = mentionedMembers.map(m => m.id);
          mentionedNames = mentionedMembers.map(m => m.name);
        }

        const modeToRun = mentionedIds.length === 0 ? 'autonomous' : teamMode;
        if (modeToRun === 'autonomous') {
          setTeamLoadingText(teamMode === 'mention' ? `${teamLead ? teamLead.name : 'Team Lead'} is typing` : 'Team Lead orchestrating');
        } else {
          if (mentionedNames.length === 1) {
            setTeamLoadingText(`${mentionedNames[0]} is typing`);
          } else {
            setTeamLoadingText(`${mentionedNames.join(', ')} are typing`);
          }
        }

        const res = await askTeamAgent(
          chatKey,
          text,
          history,
          mentionedIds.length === 0 ? 'autonomous' : teamMode,
          mentionedIds,
          data.id,
        );

        const aiMessages = res.data.messages || [];
        // Assign IDs
        const stamped = aiMessages.map(m => ({ ...m, id: nextId.current++ }));
        const withReplies = [...updated, ...stamped];
        setMessages(withReplies);
        saveMessagesAPI(chatKey, withReplies).catch(() => {});
      } catch (err) {
        const errMsg = {
          id: nextId.current++, sender: 'ai', sender_type: 'employee',
          sender_name: 'System',
          text: 'Sorry, the team encountered an error. Please try again.',
          is_verbose: false, ts: Date.now(),
        };
        const withErr = [...updated, errMsg];
        setMessages(withErr);
        saveMessagesAPI(chatKey, withErr).catch(() => {});
      } finally {
        setTeamLoading(false);
      }
    } else {
      // ── INDIVIDUAL EMPLOYEE CHAT ───────────────────────────────────────────
      setTyping(true);
      try {
        const res = await askAgent(chatKey, text, history, data.id);
        const replyText = res.data.reply;
        const aiMsg = { id: nextId.current++, sender: 'ai', text: replyText, ts: Date.now() };
        const withReply = [...updated, aiMsg];
        setMessages(withReply);
        saveMessagesAPI(chatKey, withReply).catch(() => {});
      } catch (err) {
        const errMsg = {
          id: nextId.current++, sender: 'ai',
          text: 'Sorry, I encountered an error. Please try again.',
          ts: Date.now(),
        };
        const withErr = [...updated, errMsg];
        setMessages(withErr);
        saveMessagesAPI(chatKey, withErr).catch(() => {});
      } finally {
        setTyping(false);
      }
    }
  }, [input, messages, chatKey, isTeam, teamMode, members, teamLead, data.id]);


  // Render text with @mentions and visual media highlighted
  const renderText = (text, isUser) => {
    if (isUser) {
      const urlRegex = /(https?:\/\/[^\s]+?\.(?:jpeg|jpg|gif|png|webp|mp4|webm|ogg))/gi;
      const fragments = text.split(urlRegex);

      return fragments.map((fragment, i) => {
        if (fragment.match(urlRegex)) {
           const lower = fragment.toLowerCase();
           if (lower.match(/\.(jpeg|jpg|gif|png|webp)$/)) {
             return <img key={i} src={fragment} alt="attachment" style={{ maxWidth: '100%', borderRadius: 8, marginTop: '0.5rem', display: 'block' }} />;
           } else {
             return <video key={i} src={fragment} controls style={{ maxWidth: '100%', borderRadius: 8, marginTop: '0.5rem', display: 'block' }} />;
           }
        }
        
        // Handle mentions in normal text
        const allMemberNames = [...members.map(m => m.name), ...(teamLead ? [teamLead.name] : [])];
        let mentionParts = [fragment];
        if (allMemberNames.length > 0) {
          const namesToMatch = [];
          allMemberNames.forEach(name => {
            namesToMatch.push(name);
            if (name.includes(' ')) namesToMatch.push(name.split(' ')[0]);
          });
          namesToMatch.sort((a, b) => b.length - a.length);
          const escapeRegExp = (str) => str.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
          const namesPattern = namesToMatch.map(escapeRegExp).join('|');
          const mentionRegex = new RegExp(`(@(?:${namesPattern}))`, 'gi');
          mentionParts = fragment.split(mentionRegex);
        }

        return <span key={i}>{mentionParts.map((part, j) => 
          part.startsWith('@')
            ? <span key={j} style={{ color: 'rgba(255,255,255,0.9)', fontWeight: 700, background: 'rgba(255,255,255,0.2)', borderRadius: 4, padding: '0 2px' }}>{part}</span>
            : part
        )}</span>;
      });
    }

  // AI messages: full markdown rendering
  return (
    <ReactMarkdown
      components={{
        p: ({ children }) => <p style={{ margin: '0 0 0.5rem 0', lineHeight: 1.6 }}>{children}</p>,
        strong: ({ children }) => <strong style={{ fontWeight: 700, color: 'var(--color-heading)' }}>{children}</strong>,
        em: ({ children }) => <em style={{ fontStyle: 'italic' }}>{children}</em>,
        h1: ({ children }) => <h1 style={{ fontSize: '1rem', fontWeight: 700, color: 'var(--color-heading)', margin: '0.5rem 0 0.25rem' }}>{children}</h1>,
        h2: ({ children }) => <h2 style={{ fontSize: '0.95rem', fontWeight: 700, color: 'var(--color-heading)', margin: '0.5rem 0 0.25rem' }}>{children}</h2>,
        h3: ({ children }) => <h3 style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--color-heading)', margin: '0.4rem 0 0.2rem' }}>{children}</h3>,
        ul: ({ children }) => <ul style={{ margin: '0.25rem 0', paddingLeft: '1.25rem' }}>{children}</ul>,
        ol: ({ children }) => <ol style={{ margin: '0.25rem 0', paddingLeft: '1.25rem' }}>{children}</ol>,
        li: ({ children }) => <li style={{ margin: '0.15rem 0', lineHeight: 1.5 }}>{children}</li>,
        a: ({ href, children }) => (
          <a href={href} target="_blank" rel="noopener noreferrer"
            style={{ color: 'var(--color-primary)', textDecoration: 'underline', fontWeight: 600 }}>
            {children}
          </a>
        ),
        code: ({ inline, children }) => inline
          ? <code style={{ background: 'rgba(108,127,216,0.1)', padding: '0.1rem 0.35rem', borderRadius: 4, fontSize: '0.82rem', fontFamily: 'monospace' }}>{children}</code>
          : <pre style={{ background: 'var(--color-card)', border: '1px solid var(--color-border)', borderRadius: 8, padding: '0.65rem 0.85rem', overflowX: 'auto', fontSize: '0.82rem', fontFamily: 'monospace', margin: '0.4rem 0' }}><code>{children}</code></pre>,
        blockquote: ({ children }) => (
          <blockquote style={{ borderLeft: '3px solid var(--color-primary)', margin: '0.4rem 0', paddingLeft: '0.75rem', color: 'var(--color-text)', fontStyle: 'italic' }}>
            {children}
          </blockquote>
        ),
        hr: () => <hr style={{ border: 'none', borderTop: '1px solid var(--color-border)', margin: '0.5rem 0' }} />,
        img: ({ src, alt }) => <img src={src} alt={alt} style={{ maxWidth: '100%', borderRadius: 8, marginTop: '0.5rem' }} />,
      }}
    >
      {text}
    </ReactMarkdown>
  );
};


  const photoUrl  = type === 'employee' ? data.photo_url : null;
  const name      = type === 'employee' ? data.name : data.name;
  const subtitle  = type === 'employee'
    ? `${POSITION_LABELS[data.position] || data.position} · ${data.job_title}`
    : `${data.member_count ?? data.members_detail?.length ?? 0} members · AI Team`;

  // Position chats side by side
  const rightOffset = 16 + index * (380 + 12);

  return (
   <div style={isFullscreen ? {
      position: 'fixed',
      top: 64,           // below navbar
      left: 280,         // beside side panel
      right: 0,
      bottom: 0,
      width: 'auto',
      height: 'auto',
      background: 'white',
      border: 'none',
      borderRadius: 0,
      boxShadow: 'none',
      display: 'flex',
      flexDirection: 'column',
      zIndex: 800,
      overflow: 'hidden',
      animation: 'slideUp 0.22s ease',
    } : {
      position: 'fixed',
      bottom: 0,
      right: rightOffset,
      width: 368,
      height: 520,
      background: 'white',
      border: '1.5px solid var(--color-border)',
      borderRadius: '16px 16px 0 0',
      boxShadow: '0 -4px 32px rgba(30,37,87,0.14)',
      display: 'flex',
      flexDirection: 'column',
      zIndex: 800,
      overflow: 'hidden',
      animation: 'slideUp 0.22s ease',
    }}>

      {/* Header */}
      <div style={{
        display: 'flex', alignItems: 'center', gap: '0.65rem',
        padding: '0.75rem 1rem',
        background: 'linear-gradient(135deg, var(--color-heading) 0%, var(--color-primary) 100%)',
        color: 'white', flexShrink: 0,
      }}>
        {type === 'employee' ? (
          <Avatar src={photoUrl} name={name} size={36} />
        ) : (
          <div style={{ width: 36, height: 36, borderRadius: 10, background: 'rgba(255,255,255,0.2)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '1.1rem', flexShrink: 0 }}>
            👥
          </div>
        )}
        <div style={{ flex: 1, minWidth: 0 }}>
          <div style={{ fontWeight: 700, fontSize: '0.92rem', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
            {name}
          </div>
          <div style={{ fontSize: '0.72rem', opacity: 0.82, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
            {subtitle}
          </div>
        </div>
        {/* Fullscreen toggle */}
        <button
          onClick={() => onToggleFullscreen(getChatKey(chat.type, chat.data.id))}
          title={isFullscreen ? 'Exit fullscreen' : 'Fullscreen'}
          style={{ background: 'rgba(255,255,255,0.18)', border: 'none', borderRadius: 8, width: 30, height: 30, cursor: 'pointer', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'white', fontSize: '0.85rem', flexShrink: 0 }}
        >
          {isFullscreen ? '⛶' : '⛶'}
        </button>

        {/* Detail button */}
        <button
          onClick={() => onOpenDetail(chat)}
          title="View details"
          style={{ background: 'rgba(255,255,255,0.18)', border: 'none', borderRadius: 8, width: 30, height: 30, cursor: 'pointer', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'white', fontSize: '0.9rem', flexShrink: 0 }}
        >
          ⋯
        </button>
        {/* Close */}
        <button
          onClick={onClose}
          style={{ background: 'rgba(255,255,255,0.18)', border: 'none', borderRadius: 8, width: 30, height: 30, cursor: 'pointer', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'white', fontSize: '1rem', flexShrink: 0 }}
        >
          ✕
        </button>
      </div>

      {/* Mode Toggle for Team Chats */}
      {isTeam && (
        <div style={{ display: 'flex', gap: '0.4rem', padding: '0.5rem 1rem 0.4rem', background: 'white', flexShrink: 0, borderBottom: '1px solid var(--color-border)', flexWrap: 'wrap', alignItems: 'center' }}>
          <span style={{ fontSize: '0.72rem', color: 'var(--color-text)', fontWeight: 600 }}>Mode:</span>
          {['mention', 'autonomous'].map(m => (
            <button key={m} onClick={() => setTeamMode(m)} style={{
              fontSize: '0.72rem', padding: '0.25rem 0.65rem', borderRadius: 20,
              border: '1.5px solid',
              borderColor: teamMode === m ? 'var(--color-primary)' : 'var(--color-border)',
              background: teamMode === m ? 'var(--color-primary)' : 'transparent',
              color: teamMode === m ? 'white' : 'var(--color-text)',
              cursor: 'pointer', fontFamily: 'var(--font)', fontWeight: 600, transition: 'all 0.15s',
            }}>
              {m === 'mention' ? '💬 Mention' : '🤖 Autonomous'}
            </button>
          ))}
          <span style={{ fontSize: '0.65rem', color: '#aab0cc', flex: 1 }}>
            {teamMode === 'mention' ? '@mention a member → they respond' : 'Team Lead takes full control'}
          </span>
        </div>
      )}

      {/* Messages */}
      <div style={{
        flex: 1, overflowY: 'auto', padding: '0.75rem 1rem',
        display: 'flex', flexDirection: 'column', gap: '0.55rem',
        background: '#F8F9FF',
      }}>
        {loadingMsgs ? (
          <div style={{ textAlign: 'center', padding: '2rem', color: 'var(--color-text)', fontSize: '0.82rem' }}>Loading messages…</div>
        ) : messages.map((msg) => {
          const isUser = msg.sender === 'user';
          const isVerbose = msg.is_verbose === true;

          // Verbose/trace message bubble (TL orchestration steps)
          if (isVerbose) return <VerboseMessage key={msg.id} msg={msg} />;

          // Team chat: render each employee message with their own color/avatar
          if (isTeam && !isUser) {
            const empName = msg.sender_name || 'AI';
            const empColor = getEmployeeColor(empName);
            const empPhoto = msg.photo_url || null;
            return (
              <div key={msg.id} style={{ display: 'flex', flexDirection: 'row', alignItems: 'flex-end', gap: '0.45rem' }}>
                {empPhoto
                  ? <img src={empPhoto} alt={empName} style={{ width: 28, height: 28, borderRadius: '50%', objectFit: 'cover', border: `2px solid ${empColor}`, flexShrink: 0 }} />
                  : <div style={{ width: 28, height: 28, borderRadius: '50%', background: empColor, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.75rem', color: 'white', fontWeight: 700, flexShrink: 0, border: `2px solid ${empColor}` }}>{empName.charAt(0)}</div>
                }
                <div style={{ maxWidth: '72%' }}>
                  <div style={{ fontSize: '0.68rem', fontWeight: 700, color: empColor, marginBottom: '0.15rem', paddingLeft: '0.1rem' }}>{empName}</div>
                  <div style={{ padding: '0.5rem 0.75rem', borderRadius: '14px 14px 14px 4px', background: 'white', color: 'var(--color-strong)', fontSize: '0.875rem', lineHeight: 1.5, boxShadow: '0 1px 4px rgba(0,0,0,0.08)', border: `1px solid ${empColor}33`, borderLeft: `3px solid ${empColor}`, wordBreak: 'break-word' }}>
                    {renderText(msg.text, false)}
                  </div>
                  <div style={{ fontSize: '0.68rem', color: '#aab0cc', marginTop: '0.2rem' }}>{formatTime(msg.ts)}</div>
                </div>
              </div>
            );
          }

          // Standard bubble (user or individual employee)
          return (
            <div key={msg.id} style={{ display: 'flex', flexDirection: isUser ? 'row-reverse' : 'row', alignItems: 'flex-end', gap: '0.45rem' }}>
              {!isUser && (type === 'employee'
                ? <Avatar src={photoUrl} name={name} size={26} />
                : <div style={{ width: 26, height: 26, borderRadius: 8, background: 'var(--color-tab-bg)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.8rem', flexShrink: 0 }}>👥</div>
              )}
              <div style={{ maxWidth: '72%' }}>
                <div style={{ padding: '0.5rem 0.75rem', borderRadius: isUser ? '14px 14px 4px 14px' : '14px 14px 14px 4px', background: isUser ? 'linear-gradient(135deg, var(--color-primary), var(--color-primary-h))' : 'white', color: isUser ? 'white' : 'var(--color-strong)', fontSize: '0.875rem', lineHeight: 1.5, boxShadow: isUser ? '0 2px 8px rgba(108,127,216,0.25)' : '0 1px 4px rgba(0,0,0,0.08)', border: isUser ? 'none' : '1px solid var(--color-border)', wordBreak: 'break-word' }}>
                  {renderText(msg.text, isUser)}
                </div>
                <div style={{ fontSize: '0.68rem', color: '#aab0cc', marginTop: '0.2rem', textAlign: isUser ? 'right' : 'left' }}>{formatTime(msg.ts)}</div>
              </div>
            </div>
          );
        })}

        {/* Typing / Team Loading indicator */}
        {(typing || teamLoading) && (
          <div style={{ display: 'flex', alignItems: 'flex-end', gap: '0.45rem' }}>
            {isTeam
              ? <div style={{ width: 26, height: 26, borderRadius: 8, background: 'linear-gradient(135deg, var(--color-heading), var(--color-primary))', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.8rem' }}>🤖</div>
              : (type === 'employee' ? <Avatar src={photoUrl} name={name} size={26} /> : <div style={{ width: 26, height: 26, borderRadius: 8, background: 'var(--color-tab-bg)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.8rem' }}>👥</div>)
            }
            <div style={{ padding: '0.5rem 0.8rem', borderRadius: '14px 14px 14px 4px', background: 'white', border: '1px solid var(--color-border)', display: 'flex', gap: '0.3rem', alignItems: 'center' }}>
              {teamLoading && <span style={{ fontSize: '0.72rem', color: 'var(--color-primary)', fontWeight: 600, marginRight: '0.25rem' }}>{teamLoadingText}</span>}
              {[0, 1, 2].map((i) => (
                <div key={i} style={{ width: 6, height: 6, borderRadius: '50%', background: 'var(--color-primary)', opacity: 0.5, animation: `typingDot 1.2s ease infinite`, animationDelay: `${i * 0.2}s` }} />
              ))}
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Footer */}
      <div style={{
        padding: '0.6rem 0.85rem',
        borderTop: '1.5px solid var(--color-border)',
        background: 'white', flexShrink: 0,
        display: 'flex', flexDirection: 'column', gap: '0.5rem'
      }}>
        {/* Media Previews */}
        {mediaUrls.length > 0 && (
          <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap', overflowX: 'auto', paddingBottom: '0.2rem' }}>
            {mediaUrls.map((url, i) => {
               const isVideo = url.toLowerCase().match(/\.(mp4|webm|ogg)$/);
               return (
                 <div key={i} style={{ width: 50, height: 50, borderRadius: 8, overflow: 'hidden', border: '1px solid var(--color-border)', flexShrink: 0, position: 'relative' }}>
                   {isVideo ? (
                     <video src={url} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
                   ) : (
                     <img src={url} alt="preview" style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
                   )}
                 </div>
               )
            })}
          </div>
        )}
        <div style={{
          display: 'flex', alignItems: 'center', gap: '0.5rem',
          background: 'var(--color-card)',
          border: '1.5px solid var(--color-border)',
          borderRadius: 12, padding: '0.45rem 0.7rem',
        }}>
          {type === 'team' ? (
            <MentionInput
              value={input}
              onChange={setInput}
              onSend={sendMessage}
              members={members}
            />
          ) : (
            <textarea
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendMessage(); } }}
              placeholder="Type a message…"
              rows={1}
              style={{ flex: 1, resize: 'none', border: 'none', outline: 'none', background: 'transparent', fontFamily: 'var(--font)', fontSize: '0.92rem', color: 'var(--color-strong)', lineHeight: 1.5, maxHeight: 80, overflowY: 'auto' }}
            />
          )}

          {/* Voice icon */}
          <button title="Voice message" style={{ background: 'none', border: 'none', cursor: 'pointer', color: 'var(--color-text)', fontSize: '1.1rem', padding: '0 2px', display: 'flex', alignItems: 'center', flexShrink: 0 }}>
            🎤
          </button>

          {/* Send */}
          <button
            onClick={sendMessage}
            disabled={!input.trim()}
            style={{
              background: input.trim() ? 'var(--color-primary)' : 'var(--color-border)',
              border: 'none', borderRadius: 9, width: 32, height: 32,
              cursor: input.trim() ? 'pointer' : 'default',
              display: 'flex', alignItems: 'center', justifyContent: 'center',
              color: 'white', fontSize: '0.9rem', flexShrink: 0,
              transition: 'var(--transition)',
            }}
          >
            ➤
          </button>
        </div>
        {type === 'team' && (
          <div style={{ fontSize: '0.7rem', color: '#aab0cc', marginTop: '0.3rem', paddingLeft: '0.2rem' }}>
            Type @ to mention a team member
          </div>
        )}
      </div>
    </div>
  );
}

// ─── Main Meeting Room Page ───────────────────────────────────────────────────

export default function MeetingRoomPage() {
  const [employees, setEmployees] = useState([]);
  const [teams, setTeams]         = useState([]);
  const [loading, setLoading]     = useState(true);
  const [openChats, setOpenChats] = useState([]);   // max 3, each: { type, data }
  const [search, setSearch]       = useState('');
  const [detailTarget, setDetailTarget] = useState(null); // { type, data }
  const [fullscreenChat, setFullscreenChat] = useState(null); // chat key or null
  const [toast, setToast] = useState(null);

  const refreshData = useCallback(() => {
    return Promise.all([getEmployees(), getTeams()])
      .then(([empRes, teamRes]) => {
        const emps = empRes.data.results ?? empRes.data;
        const tms = teamRes.data.results ?? teamRes.data;
        setEmployees(emps);
        setTeams(tms);
        
        setOpenChats(prev => prev.map(chat => {
          if (chat.type === 'employee') {
            const fresh = emps.find(e => e.id === chat.data.id);
            return fresh ? { ...chat, data: fresh } : chat;
          } else {
            const fresh = tms.find(t => t.id === chat.data.id);
            return fresh ? { ...chat, data: fresh } : chat;
          }
        }));

        setDetailTarget(prev => {
          if (!prev) return prev;
          if (prev.type === 'employee') {
            const fresh = emps.find(e => e.id === prev.data.id);
            return fresh ? { ...prev, data: fresh } : prev;
          } else {
            const fresh = tms.find(t => t.id === prev.data.id);
            return fresh ? { ...prev, data: fresh } : prev;
          }
        });
      })
      .catch(() => {});
  }, []);

  useEffect(() => {
    refreshData().finally(() => setLoading(false));
  }, [refreshData]);

  const showToast = (msg) => {
    setToast(msg);
    setTimeout(() => setToast(null), 3000);
  };

  const openChat = (type, data) => {
    const key = getChatKey(type, data.id);
    // If already open, do nothing
    if (openChats.find((c) => getChatKey(c.type, c.data.id) === key)) return;

    setOpenChats((prev) => {
      const next = [...prev, { type, data }];
      // If more than 3, remove the oldest (first)
      if (next.length > MAX_OPEN_CHATS) next.shift();
      return next;
    });
  };

  const closeChat = (key) => {
    setOpenChats((prev) => prev.filter((c) => getChatKey(c.type, c.data.id) !== key));
  };

  const filteredEmployees = employees.filter((e) =>
    e.name.toLowerCase().includes(search.toLowerCase()) ||
    e.job_title.toLowerCase().includes(search.toLowerCase())
  );
  const filteredTeams = teams.filter((t) =>
    t.name.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <div style={{ display: 'flex', height: 'calc(100vh - 64px)', overflow: 'hidden' }}>

      {/* ── Side Panel ── */}
      <div style={{
        width: 280, flexShrink: 0,
        background: 'white',
        borderRight: '1.5px solid var(--color-border)',
        display: 'flex', flexDirection: 'column',
        overflow: 'hidden',
      }}>
        {/* Panel header */}
        <div style={{ padding: '1.25rem 1rem 0.75rem', borderBottom: '1px solid var(--color-border)' }}>
          <div style={{ fontWeight: 700, color: 'var(--color-heading)', fontSize: '1rem', marginBottom: '0.75rem' }}>
            💬 Meeting Room
          </div>
          {/* Search */}
          <div style={{ position: 'relative' }}>
            <span style={{ position: 'absolute', left: '0.7rem', top: '50%', transform: 'translateY(-50%)', fontSize: '0.85rem', color: 'var(--color-primary)', pointerEvents: 'none' }}>🔍</span>
            <input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search…"
              style={{ width: '100%', padding: '0.5rem 0.8rem 0.5rem 2.2rem', border: '1.5px solid var(--color-border)', borderRadius: 9, background: 'var(--color-card)', fontFamily: 'var(--font)', fontSize: '0.85rem', outline: 'none', boxSizing: 'border-box' }}
            />
          </div>
        </div>

        {/* Scrollable list */}
        <div style={{ flex: 1, overflowY: 'auto', padding: '0.75rem 0.75rem' }}>
          {loading ? (
            <div style={{ textAlign: 'center', padding: '2rem', color: 'var(--color-text)', fontSize: '0.85rem' }}>Loading…</div>
          ) : (
            <>
              {/* AI Employees section */}
              {filteredEmployees.length > 0 && (
                <>
                  <div style={{ fontSize: '0.7rem', fontWeight: 700, color: 'var(--color-text)', textTransform: 'uppercase', letterSpacing: '0.6px', padding: '0.2rem 0.4rem 0.4rem', marginBottom: '0.25rem' }}>
                    🤖 AI Employees ({filteredEmployees.length})
                  </div>
                  {filteredEmployees.map((emp) => {
                    const isOpen = !!openChats.find((c) => c.type === 'employee' && c.data.id === emp.id);
                    const isFired = emp.employment_status === 'fired';
                    return (
                      <button
                        key={emp.id}
                        onClick={() => !isFired && openChat('employee', emp)}
                        disabled={isFired}
                        style={{
                          display: 'flex', alignItems: 'center', gap: '0.65rem',
                          width: '100%', padding: '0.6rem 0.7rem',
                          border: isOpen ? '1.5px solid var(--color-primary)' : '1.5px solid transparent',
                          borderRadius: 10, cursor: isFired ? 'not-allowed' : 'pointer',
                          background: isOpen ? 'rgba(108,127,216,0.07)' : 'transparent',
                          marginBottom: '0.25rem', transition: 'all 0.15s',
                          opacity: isFired ? 0.45 : 1, textAlign: 'left',
                        }}
                        onMouseEnter={(e) => { if (!isOpen && !isFired) e.currentTarget.style.background = 'var(--color-card)'; }}
                        onMouseLeave={(e) => { if (!isOpen) e.currentTarget.style.background = 'transparent'; }}
                      >
                        <div style={{ position: 'relative', flexShrink: 0 }}>
                          <Avatar src={emp.photo_url} name={emp.name} size={34} />
                          {/* Online dot */}
                          {!isFired && (
                            <div style={{ position: 'absolute', bottom: 1, right: 1, width: 8, height: 8, borderRadius: '50%', background: '#5ECFB1', border: '1.5px solid white' }} />
                          )}
                        </div>
                        <div style={{ flex: 1, minWidth: 0 }}>
                          <div style={{ fontWeight: 600, fontSize: '0.85rem', color: 'var(--color-heading)', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                            {emp.name}
                          </div>
                          <div style={{ fontSize: '0.72rem', color: 'var(--color-text)', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                            {POSITION_LABELS[emp.position]} · {AI_MODEL_LABELS[emp.ai_model] || emp.ai_model}
                          </div>
                        </div>
                        {isOpen && (
                          <div style={{ width: 7, height: 7, borderRadius: '50%', background: 'var(--color-primary)', flexShrink: 0 }} />
                        )}
                      </button>
                    );
                  })}
                </>
              )}

              {/* AI Teams section */}
              {filteredTeams.length > 0 && (
                <>
                  <div style={{ fontSize: '0.7rem', fontWeight: 700, color: 'var(--color-text)', textTransform: 'uppercase', letterSpacing: '0.6px', padding: '0.75rem 0.4rem 0.4rem', marginBottom: '0.25rem' }}>
                    👥 AI Teams ({filteredTeams.length})
                  </div>
                  {filteredTeams.map((team) => {
                    const isOpen = !!openChats.find((c) => c.type === 'team' && c.data.id === team.id);
                    const isFired = team.status === 'fired';
                    return (
                      <button
                        key={team.id}
                        onClick={() => !isFired && openChat('team', team)}
                        disabled={isFired}
                        style={{
                          display: 'flex', alignItems: 'center', gap: '0.65rem',
                          width: '100%', padding: '0.6rem 0.7rem',
                          border: isOpen ? '1.5px solid #7BB8F5' : '1.5px solid transparent',
                          borderRadius: 10, cursor: isFired ? 'not-allowed' : 'pointer',
                          background: isOpen ? 'rgba(123,184,245,0.09)' : 'transparent',
                          marginBottom: '0.25rem', transition: 'all 0.15s',
                          opacity: isFired ? 0.45 : 1, textAlign: 'left',
                        }}
                        onMouseEnter={(e) => { if (!isOpen && !isFired) e.currentTarget.style.background = 'var(--color-card)'; }}
                        onMouseLeave={(e) => { if (!isOpen) e.currentTarget.style.background = 'transparent'; }}
                      >
                        <div style={{
                          width: 34, height: 34, borderRadius: 9, flexShrink: 0,
                          background: 'linear-gradient(135deg, #E8ECFF, #C8D4FF)',
                          display: 'flex', alignItems: 'center', justifyContent: 'center',
                          fontSize: '1rem',
                        }}>
                          👥
                        </div>
                        <div style={{ flex: 1, minWidth: 0 }}>
                          <div style={{ fontWeight: 600, fontSize: '0.85rem', color: 'var(--color-heading)', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                            {team.name}
                          </div>
                          <div style={{ fontSize: '0.72rem', color: '#1F6FB5', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                            {team.member_count ?? team.members_detail?.length ?? 0} members · AI Team
                          </div>
                        </div>
                        {isOpen && (
                          <div style={{ width: 7, height: 7, borderRadius: '50%', background: '#7BB8F5', flexShrink: 0 }} />
                        )}
                      </button>
                    );
                  })}
                </>
              )}

              {filteredEmployees.length === 0 && filteredTeams.length === 0 && (
                <div style={{ textAlign: 'center', padding: '2rem 1rem', color: 'var(--color-text)', fontSize: '0.85rem' }}>
                  No employees or teams found.
                </div>
              )}
            </>
          )}
        </div>

        {/* Max chat hint */}
        {openChats.length > 0 && (
          <div style={{ padding: '0.65rem 1rem', borderTop: '1px solid var(--color-border)', fontSize: '0.72rem', color: '#aab0cc', textAlign: 'center' }}>
            {openChats.length}/{MAX_OPEN_CHATS} chats open · oldest auto-closes at {MAX_OPEN_CHATS}
          </div>
        )}
      </div>

      {/* ── Main area ── */}
      <div style={{
        flex: 1, display: 'flex', alignItems: 'center', justifyContent: 'center',
        background: 'linear-gradient(135deg, #FAFBFF 0%, #EEF1FF 50%, #F5F0FF 100%)',
        position: 'relative', overflow: 'hidden',
      }}>
        {openChats.length === 0 ? (
          <div style={{ textAlign: 'center', color: 'var(--color-text)' }}>
            <div style={{ fontSize: '4rem', marginBottom: '1rem' }}>💬</div>
            <div style={{ fontSize: '1.2rem', fontWeight: 700, color: 'var(--color-heading)', marginBottom: '0.5rem' }}>
              Start a Meeting
            </div>
            <div style={{ fontSize: '0.9rem', maxWidth: 300 }}>
              Select an AI employee or team from the left panel to open a chat.
            </div>
            <div style={{ fontSize: '0.8rem', color: '#aab0cc', marginTop: '0.75rem' }}>
              You can have up to {MAX_OPEN_CHATS} conversations open simultaneously.
            </div>
          </div>
        ) : (
          <div style={{ fontSize: '0.85rem', color: '#aab0cc', userSelect: 'none' }}>
            {openChats.length} chat{openChats.length !== 1 ? 's' : ''} open
          </div>
        )}
      </div>

      {/* ── Floating chat windows ── */}
      {openChats.map((chat, idx) => {
        const key = getChatKey(chat.type, chat.data.id);
        const isFullscreen = fullscreenChat === key;
        // In fullscreen mode, only render the fullscreen chat
        if (fullscreenChat && !isFullscreen) return null;
        return (
          <ChatWindow
            key={key}
            chat={chat}
            index={idx}
            isFullscreen={isFullscreen}
            onToggleFullscreen={(k) => setFullscreenChat(fullscreenChat === k ? null : k)}
            onClose={() => {
              if (isFullscreen) setFullscreenChat(null);
              closeChat(key);
            }}
            onOpenDetail={setDetailTarget}
          />
        );
      })}

      {/* ── Detail modals ── */}
      {detailTarget?.type === 'employee' && (
        <EmployeeModal
          employee={detailTarget.data}
          onClose={() => setDetailTarget(null)}
          onRefresh={refreshData}
          onNotify={showToast}
        />
      )}
      {detailTarget?.type === 'team' && (
        <TeamModal
          team={detailTarget.data}
          onClose={() => setDetailTarget(null)}
          onRefresh={refreshData}
          onNotify={showToast}
        />
      )}

      {/* ── Toast Notification ── */}
      {toast && (
        <div style={{
          position: 'fixed', bottom: 30, left: '50%', transform: 'translateX(-50%)',
          background: '#27AE60', color: 'white', padding: '0.75rem 1.5rem',
          borderRadius: 8, fontSize: '0.9rem', fontWeight: 600,
          boxShadow: '0 4px 12px rgba(39,174,96,0.3)', zIndex: 9999,
          animation: 'slideUp 0.3s ease',
        }}>
          ✅ {toast}
        </div>
      )}

      {/* Inline keyframes */}
      <style>{`
        @keyframes typingDot {
          0%, 60%, 100% { transform: translateY(0); opacity: 0.4; }
          30% { transform: translateY(-4px); opacity: 1; }
        }
        @keyframes slideUp {
          from { transform: translateY(40px); opacity: 0; }
          to   { transform: translateY(0);    opacity: 1; }
        }
      `}</style>
    </div>
  );
}
