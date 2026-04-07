import React, { useState } from 'react';

// ─── Constants ────────────────────────────────────────────────────────────────

const DAYS_OF_WEEK = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
const MONTH_NAMES  = [
  'January','February','March','April','May','June',
  'July','August','September','October','November','December',
];

// ─── Static sample events (replace with API data later) ──────────────────────

const SAMPLE_EVENTS = [
  { id: 1,  date: '2026-04-08', title: 'Team Standup',          type: 'meeting',  time: '9:00 AM',  color: '#6C7FD8' },
  { id: 2,  date: '2026-04-08', title: 'Review Q2 Strategy',    type: 'task',     time: '11:00 AM', color: '#5ECFB1' },
  { id: 2,  date: '2026-04-08', title: 'Review Q2 Strategy',    type: 'task',     time: '11:00 AM', color: '#5ECFB1' },
  { id: 3,  date: '2026-04-10', title: 'Client Demo — CraftPay', type: 'meeting', time: '2:00 PM',  color: '#F5A623' },
  { id: 4,  date: '2026-04-14', title: 'AI Employee Sprint',     type: 'task',     time: '10:00 AM', color: '#6C7FD8' },
  { id: 5,  date: '2026-04-15', title: 'Compliance Review',      type: 'deadline', time: '5:00 PM',  color: '#E85D75' },
  { id: 6,  date: '2026-04-17', title: 'Onboarding Call',        type: 'meeting',  time: '3:00 PM',  color: '#6C7FD8' },
  { id: 7,  date: '2026-04-21', title: 'ASIC Filing Deadline',   type: 'deadline', time: 'All day',  color: '#E85D75' },
  { id: 8,  date: '2026-04-22', title: 'Team Sync',              type: 'meeting',  time: '9:30 AM',  color: '#6C7FD8' },
  { id: 9,  date: '2026-04-24', title: 'Deploy v2.1',            type: 'task',     time: '12:00 PM', color: '#5ECFB1' },
  { id: 10, date: '2026-04-28', title: 'Monthly Retrospective',  type: 'meeting',  time: '4:00 PM',  color: '#6C7FD8' },
  { id: 11, date: '2026-04-30', title: 'LinkedIn Content Drop',  type: 'task',     time: '10:00 AM', color: '#5ECFB1' },
];

const TYPE_LABELS = {
  meeting:  { label: 'Meeting',  bg: 'rgba(108,127,216,0.12)', text: '#6C7FD8'  },
  task:     { label: 'Task',     bg: 'rgba(94,207,177,0.12)',  text: '#3BAF8E'  },
  deadline: { label: 'Deadline', bg: 'rgba(232,93,117,0.12)',  text: '#E85D75'  },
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

// ─── Mini Event Pill ──────────────────────────────────────────────────────────

function EventPill({ event, onClick }) {
  return (
    <div
      onClick={(e) => { e.stopPropagation(); onClick(event); }}
      title={`${event.time} — ${event.title}`}
      style={{
        background: event.color + '22',
        borderLeft: `3px solid ${event.color}`,
        borderRadius: '0 5px 5px 0',
        padding: '2px 6px',
        fontSize: '0.68rem',
        fontWeight: 600,
        color: event.color,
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
      {event.title}
    </div>
  );
}

// ─── Event Detail Modal ───────────────────────────────────────────────────────

function EventModal({ event, onClose }) {
  if (!event) return null;
  const typeInfo = TYPE_LABELS[event.type] || TYPE_LABELS.task;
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
          padding: '1.75rem 2rem', minWidth: 320, maxWidth: 400,
          border: '1.5px solid var(--color-border)',
          animation: 'modalIn 0.2s ease',
        }}
      >
        {/* Color bar */}
        <div style={{ width: '100%', height: 5, borderRadius: 4, background: event.color, marginBottom: '1.25rem' }} />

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
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <span style={{ fontSize: '0.875rem', color: 'var(--color-text)' }}>🏷</span>
            <span style={{
              fontSize: '0.75rem', fontWeight: 700, padding: '2px 10px',
              borderRadius: 20, background: typeInfo.bg, color: typeInfo.text,
            }}>
              {typeInfo.label}
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}

// ─── Upcoming Events Sidebar ──────────────────────────────────────────────────

function UpcomingSidebar({ events, onEventClick, today }) {
  const upcoming = [...events]
    .filter(e => e.date >= today)
    .sort((a, b) => a.date.localeCompare(b.date))
    .slice(0, 8);

  return (
    <div style={{
      width: 240, flexShrink: 0,
      background: 'white',
      border: '1.5px solid var(--color-border)',
      borderRadius: 16, padding: '1.25rem 1rem',
      display: 'flex', flexDirection: 'column', gap: '0.5rem',
      height: 'fit-content',
    }}>
      <div style={{ fontWeight: 700, fontSize: '0.85rem', color: 'var(--color-heading)', marginBottom: '0.5rem', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
        📌 Upcoming
      </div>
      {upcoming.length === 0 && (
        <div style={{ fontSize: '0.8rem', color: 'var(--color-text)', textAlign: 'center', padding: '1rem 0' }}>
          No upcoming events
        </div>
      )}
      {upcoming.map(event => {
        const typeInfo = TYPE_LABELS[event.type] || TYPE_LABELS.task;
        const [, month, day] = event.date.split('-');
        return (
          <div
            key={event.id}
            onClick={() => onEventClick(event)}
            style={{
              display: 'flex', gap: '0.65rem', alignItems: 'flex-start',
              padding: '0.6rem 0.65rem', borderRadius: 10,
              cursor: 'pointer', transition: 'background 0.15s',
              border: '1px solid var(--color-border)',
            }}
            onMouseEnter={e => e.currentTarget.style.background = 'var(--color-card)'}
            onMouseLeave={e => e.currentTarget.style.background = 'transparent'}
          >
            {/* Date badge */}
            <div style={{
              width: 36, flexShrink: 0, textAlign: 'center',
              background: 'var(--color-tab-bg)', borderRadius: 8, padding: '3px 0',
            }}>
              <div style={{ fontSize: '0.6rem', fontWeight: 700, color: 'var(--color-primary)', textTransform: 'uppercase', lineHeight: 1 }}>
                {MONTH_NAMES[parseInt(month, 10) - 1]?.slice(0, 3)}
              </div>
              <div style={{ fontSize: '1rem', fontWeight: 800, color: 'var(--color-heading)', lineHeight: 1.2 }}>
                {parseInt(day, 10)}
              </div>
            </div>
            <div style={{ flex: 1, minWidth: 0 }}>
              <div style={{ fontSize: '0.8rem', fontWeight: 600, color: 'var(--color-heading)', lineHeight: 1.3, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                {event.title}
              </div>
              <div style={{ fontSize: '0.7rem', color: 'var(--color-text)', marginTop: 1 }}>{event.time}</div>
              <span style={{
                display: 'inline-block', marginTop: 3,
                fontSize: '0.65rem', fontWeight: 700, padding: '1px 7px',
                borderRadius: 20, background: typeInfo.bg, color: typeInfo.text,
              }}>
                {typeInfo.label}
              </span>
            </div>
          </div>
        );
      })}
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

  const daysInMonth  = getDaysInMonth(currentYear, currentMonth);
  const firstDayOfWk = getFirstDayOfWeek(currentYear, currentMonth);

  const filteredEvents = filterType === 'all'
    ? SAMPLE_EVENTS
    : SAMPLE_EVENTS.filter(e => e.type === filterType);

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

  // Stats
  const monthEvents = filteredEvents.filter(e => {
    const [y, m] = e.date.split('-');
    return parseInt(y) === currentYear && parseInt(m) - 1 === currentMonth;
  });
  const meetingCount  = monthEvents.filter(e => e.type === 'meeting').length;
  const taskCount     = monthEvents.filter(e => e.type === 'task').length;
  const deadlineCount = monthEvents.filter(e => e.type === 'deadline').length;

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
              Schedule · Meetings · Deadlines
            </div>
          </div>

          {/* Filter pills */}
          <div style={{ display: 'flex', gap: '0.4rem', flexWrap: 'wrap' }}>
            {[['all', 'All', '#6C7FD8'], ['meeting', 'Meetings', '#6C7FD8'], ['task', 'Tasks', '#3BAF8E'], ['deadline', 'Deadlines', '#E85D75']].map(([type, label, color]) => (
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

        {/* Stats bar */}
        <div style={{ display: 'flex', gap: '0.75rem', marginTop: '0.9rem', flexWrap: 'wrap' }}>
          {[
            { label: 'This Month', value: monthEvents.length, icon: '📆', color: 'var(--color-primary)' },
            { label: 'Meetings',   value: meetingCount,        icon: '🤝', color: '#6C7FD8' },
            { label: 'Tasks',      value: taskCount,           icon: '✅', color: '#3BAF8E' },
            { label: 'Deadlines',  value: deadlineCount,       icon: '🔴', color: '#E85D75' },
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
              const MAX_VISIBLE  = 2;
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

          {/* Selected day panel */}
          {selectedDay && (
            <div style={{
              background: 'white', border: '1.5px solid var(--color-border)',
              borderRadius: 16, padding: '1rem',
            }}>
              <div style={{ fontWeight: 700, fontSize: '0.85rem', color: 'var(--color-heading)', marginBottom: '0.65rem' }}>
                {MONTH_NAMES[currentMonth]} {selectedDay}
              </div>
              {selectedEvents.length === 0 ? (
                <div style={{ fontSize: '0.8rem', color: 'var(--color-text)', textAlign: 'center', padding: '0.75rem 0' }}>
                  No events this day
                </div>
              ) : selectedEvents.map(ev => {
                const typeInfo = TYPE_LABELS[ev.type] || TYPE_LABELS.task;
                return (
                  <div
                    key={ev.id}
                    onClick={() => setActiveEvent(ev)}
                    style={{
                      display: 'flex', alignItems: 'flex-start', gap: '0.5rem',
                      padding: '0.55rem 0.6rem', borderRadius: 10, cursor: 'pointer',
                      borderLeft: `3px solid ${ev.color}`, background: ev.color + '0D',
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
              })}
            </div>
          )}

          {/* Upcoming sidebar */}
          <UpcomingSidebar events={filteredEvents} onEventClick={setActiveEvent} today={todayStr} />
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