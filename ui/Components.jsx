// Components.jsx — shared UI primitives for Döküm Analiz UI Kit
// Exported to window for use in other scripts

const DS = {
  bg: '#111318', surface: '#1c1f26', raised: '#252933', hover: '#2e3340',
  border: '#2e3340', borderFocus: '#4a5570',
  fgPrimary: '#e8eaf0', fgSecondary: '#8b92a5', fgDisabled: '#4a5068',
  accent: '#e8a020', accentHover: '#f0b030', accentMuted: '#3a2e0e',
  ok: '#22c55e', okBg: '#0d2b1a', okBorder: '#1a4d2e',
  add: '#ef4444', addBg: '#2b0d0d', addBorder: '#4d1a1a',
  none: '#6b7280',
  fontUI: "'IBM Plex Sans', system-ui, sans-serif",
  fontMono: "'IBM Plex Mono', 'Courier New', monospace",
};

function GroupBox({ title, children, style }) {
  return (
    <div style={{
      border: `1px solid ${DS.border}`, borderRadius: 6,
      padding: '12px 14px', background: DS.surface, ...style
    }}>
      <div style={{
        font: `600 10px/1 ${DS.fontUI}`, color: DS.fgSecondary,
        textTransform: 'uppercase', letterSpacing: '0.06em', marginBottom: 12
      }}>{title}</div>
      {children}
    </div>
  );
}

function FormRow({ label, children }) {
  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 8 }}>
      <span style={{
        font: `500 13px ${DS.fontUI}`, color: DS.fgPrimary,
        width: 150, flexShrink: 0, textAlign: 'right'
      }}>{label}</span>
      {children}
    </div>
  );
}

function Input({ value, onChange, placeholder, style, mono }) {
  return (
    <input
      value={value}
      onChange={onChange}
      placeholder={placeholder}
      style={{
        height: 30, padding: '0 8px',
        background: '#1a1e27', border: `1px solid ${DS.border}`,
        borderRadius: 4, color: mono ? DS.accent : DS.fgPrimary,
        font: `400 13px ${mono ? DS.fontMono : DS.fontUI}`,
        outline: 'none', width: '100%', ...style
      }}
    />
  );
}

function Select({ value, onChange, options, style }) {
  return (
    <select
      value={value}
      onChange={onChange}
      style={{
        height: 30, padding: '0 8px',
        background: '#1a1e27', border: `1px solid ${DS.border}`,
        borderRadius: 4, color: DS.fgPrimary,
        font: `400 13px ${DS.fontMono}`,
        outline: 'none', width: '100%', ...style
      }}
    >
      {options.map(o => <option key={o.value} value={o.value}>{o.label}</option>)}
    </select>
  );
}

function SpinBox({ value, onChange, decimals = 3, suffix, min = 0, max = 100, step, style }) {
  const isFe = decimals === 0 && max > 9999;
  const fmt = v => isFe ? Math.round(v).toString() : parseFloat(v).toFixed(decimals);
  const s = step || (isFe ? 1 : 0.001);
  return (
    <div style={{
      display: 'flex', alignItems: 'center',
      background: '#1a1e27', border: `1px solid ${DS.border}`,
      borderRadius: 4, height: 30, overflow: 'hidden', ...style
    }}>
      <input
        value={fmt(value)}
        onChange={e => onChange(parseFloat(e.target.value) || 0)}
        style={{
          flex: 1, background: 'transparent', border: 'none', outline: 'none',
          color: DS.fgPrimary, font: `400 13px ${DS.fontMono}`, padding: '0 8px',
          minWidth: 0
        }}
      />
      {suffix && <span style={{ font: `400 12px ${DS.fontUI}`, color: DS.fgSecondary, paddingRight: 6 }}>{suffix}</span>}
      <div style={{ display: 'flex', flexDirection: 'column', borderLeft: `1px solid ${DS.border}` }}>
        <button onClick={() => onChange(Math.min(max, value + s))} style={{
          flex: 1, background: DS.raised, border: 'none', color: DS.fgSecondary,
          cursor: 'pointer', padding: '0 5px', fontSize: 8, lineHeight: 1
        }}>▲</button>
        <button onClick={() => onChange(Math.max(min, value - s))} style={{
          flex: 1, background: DS.raised, border: 'none', color: DS.fgSecondary,
          cursor: 'pointer', padding: '0 5px', fontSize: 8, lineHeight: 1
        }}>▼</button>
      </div>
    </div>
  );
}

function Btn({ children, variant = 'secondary', onClick, disabled, style }) {
  const variants = {
    primary:   { bg: DS.accent,     fg: '#111318', hov: DS.accentHover, border: DS.accent },
    secondary: { bg: DS.raised,     fg: DS.fgPrimary, hov: DS.hover, border: DS.border },
    danger:    { bg: '#3d1515',     fg: DS.add, hov: '#4d1a1a', border: '#4d1a1a' },
  };
  const v = variants[variant] || variants.secondary;
  const [hov, setHov] = React.useState(false);
  return (
    <button
      onClick={onClick}
      disabled={disabled}
      onMouseEnter={() => setHov(true)}
      onMouseLeave={() => setHov(false)}
      style={{
        display: 'inline-flex', alignItems: 'center', justifyContent: 'center', gap: 6,
        height: 30, padding: '0 12px',
        background: disabled ? DS.raised : (hov ? v.hov : v.bg),
        color: disabled ? DS.fgDisabled : v.fg,
        border: `1px solid ${v.border}`,
        borderRadius: 4, cursor: disabled ? 'not-allowed' : 'pointer',
        font: `600 12px ${DS.fontUI}`,
        opacity: disabled ? 0.5 : 1,
        transition: 'background 0.1s',
        whiteSpace: 'nowrap',
        ...style
      }}
    >{children}</button>
  );
}

function Checkbox({ checked, onChange, label }) {
  return (
    <label style={{ display: 'flex', alignItems: 'center', gap: 6, cursor: 'pointer', font: `400 13px ${DS.fontUI}`, color: DS.fgPrimary }}>
      <div onClick={() => onChange(!checked)} style={{
        width: 16, height: 16, borderRadius: 3, border: `1px solid ${checked ? DS.accent : DS.border}`,
        background: checked ? DS.accentMuted : DS.raised, display: 'flex', alignItems: 'center', justifyContent: 'center',
        cursor: 'pointer', flexShrink: 0
      }}>
        {checked && <span style={{ color: DS.accent, fontSize: 10, lineHeight: 1 }}>✓</span>}
      </div>
      {label}
    </label>
  );
}

function StatusBadge({ status }) {
  const map = {
    ok:                { label: 'Tamam',          color: DS.ok,  bold: true },
    addition_required: { label: 'İlave Gerekli',  color: DS.add, bold: true },
    no_target:         { label: 'Hedef Yok',       color: DS.none, bold: false },
  };
  const s = map[status] || map.no_target;
  return (
    <span style={{ color: s.color, font: `${s.bold ? 600 : 400} 12px ${DS.fontMono}` }}>
      ● {s.label}
    </span>
  );
}

function DataTable({ columns, rows }) {
  return (
    <table style={{ width: '100%', borderCollapse: 'collapse', font: `400 12px ${DS.fontMono}` }}>
      <thead>
        <tr>{columns.map(c => (
          <th key={c.key} style={{
            background: '#161920', color: DS.fgSecondary,
            font: `600 10px ${DS.fontUI}`, textTransform: 'uppercase', letterSpacing: '0.05em',
            padding: '5px 8px', borderBottom: `1px solid ${DS.border}`, textAlign: c.align || 'left'
          }}>{c.label}</th>
        ))}</tr>
      </thead>
      <tbody>
        {rows.map((row, i) => (
          <tr key={i} style={{ background: i % 2 === 0 ? DS.surface : '#1e2230' }}>
            {columns.map(c => (
              <td key={c.key} style={{
                padding: '5px 8px', borderBottom: `1px solid ${DS.border}`,
                textAlign: c.align || 'left', color: DS.fgPrimary
              }}>
                {row[c.key]}
              </td>
            ))}
          </tr>
        ))}
      </tbody>
    </table>
  );
}

function StatusMsg({ message, ok }) {
  return message ? (
    <div style={{ font: `400 12px ${DS.fontUI}`, color: ok ? DS.ok : DS.add, marginTop: 6, lineHeight: 1.4 }}>
      {message}
    </div>
  ) : null;
}

Object.assign(window, { DS, GroupBox, FormRow, Input, Select, SpinBox, Btn, Checkbox, StatusBadge, DataTable, StatusMsg });
