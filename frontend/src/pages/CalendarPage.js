import React, { useState, useEffect } from 'react';

// ─── Constants ────────────────────────────────────────────────────────────────

const DAYS_OF_WEEK = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
const MONTH_NAMES  = [
  'January','February','March','April','May','June',
  'July','August','September','October','November','December',
];

const PLATFORM_COLORS = {
  facebook: '#1877F2',
  instagram: '#E1306C',
  youtube: '#FF0000',
  threads: '#000000',
  linkedin: '#0A66C2',
  default: '#6C7FD8'
};

const TYPE_LABELS = {
  posted:    { label: 'Posted',    bg: 'rgba(94,207,177,0.12)', text: '#3BAF8E'  },
  scheduled: { label: 'Scheduled', bg: 'rgba(245,166,35,0.12)', text: '#F5A623'  },
  meeting:   { label: 'Meeting',   bg: 'rgba(108,127,216,0.12)', text: '#6C7FD8' },
  task:      { label: 'Task',      bg: 'rgba(94,207,177,0.12)',  text: '#3BAF8E' },
  deadline:  { label: 'Deadline',  bg: 'rgba(232,93,117,0.12)',  text: '#E85D75' },
};

// ─── Helpers ──────────────────────────────────────────────────────────────────

function getDaysInMonth(year, month) {
  return new Date(year, month + 1, 0).getDate();
}

function getFirstDayOfWeek(year, month) {
  return new Date(year, month, 1).getDay();
}

function toDateStr(year, month, day) {
  return `${year}-${String(month + 1).padStart(2, '0')}-${String(day).padStart(2, '0')}`;
}

function isToday(year, month, day) {
  const t = new Date();
  return t.getFullYear() === year && t.getMonth() === month && t.getDate() === day;
}

function formatPlatformName(platform) {
  if (!platform) return 'Social';
  return platform.charAt(0).toUpperCase() + platform.slice(1);
}

// ─── Mini Event Pill ──────────────────────────────────────────────────────────

function EventPill({ event, onClick }) {
  const platform = event.platform ? event.platform.toLowerCase() : 'default';
  const color = PLATFORM_COLORS[platform] || PLATFORM_COLORS.default;
  
  return (
    <div
      onClick={(e) => { e.stopPropagation(); onClick(event); }}
      title={`${event.time} — ${event.title}`}
      style={{
        background: color + '22',
        borderLeft: `3px solid ${color}`,
        borderRadius: '0 5px 5px 0',
        padding: '2px 6px',
        fontSize: '0.68rem',
        fontWeight: 600,
        color: color,
        whiteSpace: 'nowrap',
        overflow: 'hidden',
        textOverflow: 'ellipsis',
        cursor: 'pointer',
        marginBottom: 2,
        transition: 'opacity 0.15s',
        lineHeight: 1.4,
      }}
      onMouseEnter={(e) => e.currentTarget.style.opacity = '0.75'}
      onMouseLeave={(e) => e.currentTarget.style.opacity = '1'}
    >
      {event.status === 'scheduled' ? '⏳ ' : ''}{event.title}
    </div>
  );
}

// ─── Event Detail Modal ───────────────────────────────────────────────────────

function EventModal({ event, onClose }) {
  if (!event) return null;
  const statusKey = event.status || event.type || 'task';
  const typeInfo = TYPE_LABELS[statusKey] || TYPE_LABELS.task;
  const platform = event.platform ? event.platform.toLowerCase() : 'default';
  const color = PLATFORM_COLORS[platform] || PLATFORM_COLORS.default;

  return (
    <div
      onClick={onClose}
      style={{
        position: 'fixed', inset: 0, background: 'rgba(30,37,87,0.18)',
        display: 'flex', alignItems: 'center', justifyContent: 'center',
        zIndex: 900, backdropFilter: 'blur(2px)',
      }}
    >
      <div
        onClick={(e) => e.stopPropagation()}
        style={{
          background: 'white', borderRadius: 18,
          boxShadow: '0 12px 48px rgba(30,37,87,0.18)',
          padding: '1.75rem 2rem', minWidth: 320, maxWidth: 450,
          border: '1.5px solid var(--color-border)',
          animation: 'modalIn 0.2s ease',
        }}
      >
        {/* Color bar */}
        <div style={{ width: '100%', height: 5, borderRadius: 4, background: color, marginBottom: '1.25rem' }} />

        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '1rem' }}>
          <h3 style={{ margin: 0, fontSize: '1.1rem', fontWeight: 700, color: 'var(--color-heading)', lineHeight: 1.3, flex: 1 }}>
            {event.title}
          </h3>
          <button
            onClick={onClose}
            style={{ background: 'var(--color-card)', border: 'none', borderRadius: 8, width: 30, height: 30, cursor: 'pointer', fontSize: '1rem', color: 'var(--color-text)', flexShrink: 0, marginLeft: '0.75rem' }}
          >✕</button>
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.875rem', color: 'var(--color-text)' }}>
            <span>📅</span>
            <span>{event.date}</span>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.875rem', color: 'var(--color-text)' }}>
            <span>🕐</span>
            <span>{event.time}</span>
          </div>
          {event.platform && (
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.875rem', color: 'var(--color-text)' }}>
              <span>🌐</span>
              <span style={{ fontWeight: 600, color: color }}>{formatPlatformName(event.platform)}</span>
            </div>
          )}
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <span style={{ fontSize: '0.875rem', color: 'var(--color-text)' }}>🏷</span>
            <span style={{
              fontSize: '0.75rem', fontWeight: 700, padding: '2px 10px',
              borderRadius: 20, background: typeInfo.bg, color: typeInfo.text,
            }}>
              {typeInfo.label}
            </span>
          </div>

          {event.content && (
            <div style={{ marginTop: '0.5rem', paddingTop: '0.5rem', borderTop: '1px solid var(--color-border)' }}>
              <div style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--color-text)', marginBottom: '0.3rem' }}>Content:</div>
              <div style={{ fontSize: '0.85rem', color: 'var(--color-strong)', lineHeight: 1.5, background: 'var(--color-card)', padding: '0.5rem', borderRadius: 8, whiteSpace: 'pre-wrap' }}>
                {event.content}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

// ─── Main Calendar Page ───────────────────────────────────────────────────────

export default function CalendarPage() {
  const today     = new Date();
  const todayStr  = toDateStr(today.getFullYear(), today.getMonth(), today.getDate());

  const [currentYear,  setCurrentYear]  = useState(today.getFullYear());
  const [currentMonth, setCurrentMonth] = useState(today.getMonth());
  const [selectedDay,  setSelectedDay]  = useState(null);
  const [activeEvent,  setActiveEvent]  = useState(null);
  const [filterType,   setFilterType]   = useState('all');
  const [events,       setEvents]       = useState([]);

  useEffect(() => {
    // Fetch social posts from the new backend API
    const fetchPosts = async () => {
      try {
        const res = await fetch('/api/chat/social_posts/', {
          headers: {
            'Authorization': 'Token ' + localStorage.getItem('token') // Adjust based on auth logic
          }
        });
        if (res.ok) {
          const data = await res.json();
          // Map backend format to event format
          const formatted = data.map((post, index) => {
            return {
              id: `post_${index}`,
              date: post.schedule_date || post.date,
              time: post.schedule_time || post.time,
              title: `${formatPlatformName(post.platform)} Post`,
              type: 'social',
              status: post.status, // 'posted' or 'scheduled'
              platform: post.platform,
              content: post.content,
              color: PLATFORM_COLORS[post.platform.toLowerCase()] || PLATFORM_COLORS.default
            };
          });
          setEvents(formatted);
        }
      } catch (e) {
        console.error("Failed to fetch social posts", e);
      }
    };
    fetchPosts();
  }, []);

  const daysInMonth  = getDaysInMonth(currentYear, currentMonth);
  const firstDayOfWk = getFirstDayOfWeek(currentYear, currentMonth);

  const filteredEvents = filterType === 'all'
    ? events
    : events.filter(e => e.status === filterType);

  const eventsForDay = (day) => {
    const ds = toDateStr(currentYear, currentMonth, day);
    return filteredEvents.filter(e => e.date === ds);
  };

  const selectedDayStr  = selectedDay ? toDateStr(currentYear, currentMonth, selectedDay) : null;
  const selectedEvents  = selectedDay ? eventsForDay(selectedDay) : [];

  const prevMonth = () => {
    if (currentMonth === 0) { setCurrentYear(y => y - 1); setCurrentMonth(11); }
    else setCurrentMonth(m => m - 1);
    setSelectedDay(null);
  };
  const nextMonth = () => {
    if (currentMonth === 11) { setCurrentYear(y => y + 1); setCurrentMonth(0); }
    else setCurrentMonth(m => m + 1);
    setSelectedDay(null);
  };
  const goToday = () => {
    setCurrentYear(today.getFullYear());
    setCurrentMonth(today.getMonth());
    setSelectedDay(today.getDate());
  };

  // Build calendar grid cells
  const totalCells = Math.ceil((firstDayOfWk + daysInMonth) / 7) * 7;
  const cells = Array.from({ length: totalCells }, (_, i) => {
    const day = i - firstDayOfWk + 1;
    return (day >= 1 && day <= daysInMonth) ? day : null;
  });

  // Stats for this month
  const monthEvents = filteredEvents.filter(e => {
    if (!e.date) return false;
    const [y, m] = e.date.split('-');
    return parseInt(y) === currentYear && parseInt(m) - 1 === currentMonth;
  });

  const countByPlatform = (platform) => {
    return monthEvents.filter(e => e.platform && e.platform.toLowerCase() === platform).length;
  };

  const fbCount = countByPlatform('facebook');
  const igCount = countByPlatform('instagram');
  const ytCount = countByPlatform('youtube');
  const thCount = countByPlatform('threads');
  const liCount = countByPlatform('linkedin');
  const totalCount = monthEvents.length;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: 'calc(100vh - 64px)', overflow: 'hidden', background: 'linear-gradient(135deg, #FAFBFF 0%, #EEF1FF 50%, #F5F0FF 100%)' }}>

      {/* ── Page Header ── */}
      <div style={{ padding: '1.25rem 1.75rem 0.75rem', flexShrink: 0 }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '0.75rem' }}>
          <div>
            <h1 style={{ margin: 0, fontSize: '1.4rem', fontWeight: 800, color: 'var(--color-heading)' }}>
              📅 Calendar
            </h1>
            <div style={{ fontSize: '0.82rem', color: 'var(--color-text)', marginTop: 2 }}>
              Social Media Posts · Scheduled & Posted
            </div>
          </div>

          {/* Filter pills */}
          <div style={{ display: 'flex', gap: '0.4rem', flexWrap: 'wrap' }}>
            {[
              ['all', 'All', '#6C7FD8'], 
              ['posted', 'Posted', '#3BAF8E'], 
              ['scheduled', 'Scheduled', '#F5A623']
            ].map(([type, label, color]) => (
              <button
                key={type}
                onClick={() => setFilterType(type)}
                style={{
                  padding: '0.35rem 0.85rem', borderRadius: 20, border: '1.5px solid',
                  borderColor: filterType === type ? color : 'var(--color-border)',
                  background: filterType === type ? color + '18' : 'white',
                  color: filterType === type ? color : 'var(--color-text)',
                  fontWeight: filterType === type ? 700 : 500,
                  fontSize: '0.78rem', cursor: 'pointer', transition: 'all 0.15s',
                  fontFamily: 'var(--font)',
                }}
              >
                {label}
              </button>
            ))}
          </div>
        </div>

        {/* Stats bar - updated with Social Media platforms */}
        <div style={{ display: 'flex', gap: '0.75rem', marginTop: '0.9rem', flexWrap: 'wrap' }}>
          {[
            { label: 'Total This Month', value: totalCount, icon: '📅', color: 'var(--color-heading)' },
            { label: 'Facebook', value: fbCount, icon: '📘', color: PLATFORM_COLORS.facebook },
            { label: 'Instagram', value: igCount, icon: '📸', color: PLATFORM_COLORS.instagram },
            { label: 'YouTube', value: ytCount, icon: '▶️', color: PLATFORM_COLORS.youtube },
            { label: 'Threads', value: thCount, icon: '🧵', color: PLATFORM_COLORS.threads },
            { label: 'LinkedIn', value: liCount, icon: '💼', color: PLATFORM_COLORS.linkedin },
          ].map(stat => (
            <div key={stat.label} style={{
              background: 'white', border: '1.5px solid var(--color-border)',
              borderRadius: 12, padding: '0.55rem 1rem',
              display: 'flex', alignItems: 'center', gap: '0.5rem',
            }}>
              <span style={{ fontSize: '1rem' }}>{stat.icon}</span>
              <span style={{ fontWeight: 800, fontSize: '1.1rem', color: stat.color }}>{stat.value}</span>
              <span style={{ fontSize: '0.75rem', color: 'var(--color-text)' }}>{stat.label}</span>
            </div>
          ))}
        </div>
      </div>

      {/* ── Main Body ── */}
      <div style={{ flex: 1, display: 'flex', gap: '1rem', padding: '0.75rem 1.75rem 1.25rem', overflow: 'hidden', minHeight: 0 }}>

        {/* ── Calendar Grid ── */}
        <div style={{
          flex: 1, display: 'flex', flexDirection: 'column', minWidth: 0,
          background: 'white', border: '1.5px solid var(--color-border)',
          borderRadius: 16, overflow: 'hidden',
        }}>
          {/* Month nav */}
          <div style={{
            display: 'flex', alignItems: 'center', justifyContent: 'space-between',
            padding: '0.9rem 1.25rem', borderBottom: '1.5px solid var(--color-border)',
            flexShrink: 0,
          }}>
            <button
              onClick={prevMonth}
              style={{ background: 'var(--color-card)', border: '1.5px solid var(--color-border)', borderRadius: 9, width: 34, height: 34, cursor: 'pointer', fontSize: '0.9rem', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--color-heading)' }}
            >‹</button>

            <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
              <span style={{ fontWeight: 800, fontSize: '1.05rem', color: 'var(--color-heading)' }}>
                {MONTH_NAMES[currentMonth]} {currentYear}
              </span>
              <button
                onClick={goToday}
                style={{ padding: '0.3rem 0.8rem', borderRadius: 8, border: '1.5px solid var(--color-border)', background: 'var(--color-card)', fontFamily: 'var(--font)', fontSize: '0.78rem', fontWeight: 600, color: 'var(--color-primary)', cursor: 'pointer', transition: 'all 0.15s' }}
                onMouseEnter={e => e.currentTarget.style.background = 'rgba(108,127,216,0.08)'}
                onMouseLeave={e => e.currentTarget.style.background = 'var(--color-card)'}
              >
                Today
              </button>
            </div>

            <button
              onClick={nextMonth}
              style={{ background: 'var(--color-card)', border: '1.5px solid var(--color-border)', borderRadius: 9, width: 34, height: 34, cursor: 'pointer', fontSize: '0.9rem', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--color-heading)' }}
            >›</button>
          </div>

          {/* Day-of-week headers */}
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(7, 1fr)', flexShrink: 0, borderBottom: '1px solid var(--color-border)' }}>
            {DAYS_OF_WEEK.map(d => (
              <div key={d} style={{ padding: '0.5rem 0', textAlign: 'center', fontSize: '0.72rem', fontWeight: 700, color: 'var(--color-text)', textTransform: 'uppercase', letterSpacing: '0.5px' }}>
                {d}
              </div>
            ))}
          </div>

          {/* Day cells */}
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(7, 1fr)', flex: 1, overflow: 'hidden' }}>
            {cells.map((day, idx) => {
              if (!day) return <div key={idx} style={{ background: '#FAFBFF', borderRight: '1px solid var(--color-border)', borderBottom: '1px solid var(--color-border)' }} />;

              const dayEvents   = eventsForDay(day);
              const todayCell   = isToday(currentYear, currentMonth, day);
              const selectedCell = selectedDay === day;
              const isWeekend   = (idx % 7 === 0 || idx % 7 === 6);
              const MAX_VISIBLE  = 3;
              const extraCount   = dayEvents.length - MAX_VISIBLE;

              return (
                <div
                  key={idx}
                  onClick={() => setSelectedDay(day === selectedDay ? null : day)}
                  style={{
                    padding: '0.35rem 0.4rem',
                    borderRight: '1px solid var(--color-border)',
                    borderBottom: '1px solid var(--color-border)',
                    cursor: 'pointer', transition: 'background 0.12s',
                    background: selectedCell ? 'rgba(108,127,216,0.07)' : isWeekend ? '#FAFBFF' : 'white',
                    outline: selectedCell ? '2px solid var(--color-primary)' : 'none',
                    outlineOffset: -2,
                    overflow: 'hidden', minHeight: 0,
                    display: 'flex', flexDirection: 'column',
                  }}
                  onMouseEnter={e => { if (!selectedCell) e.currentTarget.style.background = 'var(--color-card)'; }}
                  onMouseLeave={e => { if (!selectedCell) e.currentTarget.style.background = isWeekend ? '#FAFBFF' : 'white'; }}
                >
                  {/* Day number */}
                  <div style={{
                    width: 26, height: 26, borderRadius: '50%', flexShrink: 0,
                    display: 'flex', alignItems: 'center', justifyContent: 'center',
                    marginBottom: 2,
                    background: todayCell ? 'var(--color-primary)' : 'transparent',
                    color: todayCell ? 'white' : isWeekend ? '#aab0cc' : 'var(--color-heading)',
                    fontWeight: todayCell ? 800 : 600,
                    fontSize: '0.8rem',
                  }}>
                    {day}
                  </div>

                  {/* Event pills */}
                  {dayEvents.slice(0, MAX_VISIBLE).map(ev => (
                    <EventPill key={ev.id} event={ev} onClick={setActiveEvent} />
                  ))}
                  {extraCount > 0 && (
                    <div style={{ fontSize: '0.65rem', color: 'var(--color-primary)', fontWeight: 700, paddingLeft: 4 }}>
                      +{extraCount} more
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>

        {/* ── Right Sidebar ── */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', width: 240, flexShrink: 0, overflowY: 'auto' }}>
          
          <div style={{
            background: 'white', border: '1.5px solid var(--color-border)',
            borderRadius: 16, padding: '1rem', minHeight: 150
          }}>
            <div style={{ fontWeight: 700, fontSize: '0.85rem', color: 'var(--color-heading)', marginBottom: '0.65rem' }}>
              {selectedDay ? `${MONTH_NAMES[currentMonth]} ${selectedDay}` : 'Today\'s Events'}
            </div>
            
            {(() => {
              const displayEvents = selectedDay ? selectedEvents : eventsForDay(today.getDate()).filter(e => currentMonth === today.getMonth() && currentYear === today.getFullYear());
              
              if (displayEvents.length === 0) {
                return (
                  <div style={{ fontSize: '0.8rem', color: 'var(--color-text)', textAlign: 'center', padding: '0.75rem 0' }}>
                    No events {selectedDay ? 'this day' : 'today'}
                  </div>
                );
              }

              return displayEvents.map(ev => {
                const statusKey = ev.status || ev.type || 'task';
                const typeInfo = TYPE_LABELS[statusKey] || TYPE_LABELS.task;
                const platformColor = ev.color || PLATFORM_COLORS.default;
                
                return (
                  <div
                    key={ev.id}
                    onClick={() => setActiveEvent(ev)}
                    style={{
                      display: 'flex', alignItems: 'flex-start', gap: '0.5rem',
                      padding: '0.55rem 0.6rem', borderRadius: 10, cursor: 'pointer',
                      borderLeft: `3px solid ${platformColor}`, background: platformColor + '0D',
                      marginBottom: '0.4rem', transition: 'opacity 0.15s',
                    }}
                    onMouseEnter={e => e.currentTarget.style.opacity = '0.8'}
                    onMouseLeave={e => e.currentTarget.style.opacity = '1'}
                  >
                    <div style={{ flex: 1, minWidth: 0 }}>
                      <div style={{ fontWeight: 600, fontSize: '0.8rem', color: 'var(--color-heading)', lineHeight: 1.3 }}>{ev.title}</div>
                      <div style={{ fontSize: '0.7rem', color: 'var(--color-text)', marginTop: 1 }}>{ev.time}</div>
                      <span style={{ display: 'inline-block', marginTop: 3, fontSize: '0.65rem', fontWeight: 700, padding: '1px 7px', borderRadius: 20, background: typeInfo.bg, color: typeInfo.text }}>
                        {typeInfo.label}
                      </span>
                    </div>
                  </div>
                );
              });
            })()}
          </div>
        </div>
      </div>

      {/* ── Event Detail Modal ── */}
      {activeEvent && <EventModal event={activeEvent} onClose={() => setActiveEvent(null)} />}

      {/* Keyframes */}
      <style>{`
        @keyframes modalIn {
          from { transform: scale(0.93) translateY(8px); opacity: 0; }
          to   { transform: scale(1)    translateY(0);   opacity: 1; }
        }
      `}</style>
    </div>
  );
}