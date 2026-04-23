// AnalysisPage.jsx — Analiz sekmesi

const ELEMENTS = [
  { key: 'Fe', name: 'Demir',      fe: true  },
  { key: 'C',  name: 'Karbon',     fe: false },
  { key: 'Si', name: 'Silisyum',   fe: false },
  { key: 'Mn', name: 'Manganez',   fe: false },
  { key: 'P',  name: 'Fosfor',     fe: false, dec: 4 },
  { key: 'S',  name: 'Kükürt',     fe: false, dec: 4 },
  { key: 'Mg', name: 'Magnezyum',  fe: false },
  { key: 'Cr', name: 'Krom',       fe: false },
  { key: 'Ni', name: 'Nikel',      fe: false },
  { key: 'Mo', name: 'Molibden',   fe: false },
  { key: 'Cu', name: 'Bakır',      fe: false },
  { key: 'Al', name: 'Alüminyum',  fe: false },
  { key: 'Ti', name: 'Titanyum',   fe: false },
  { key: 'V',  name: 'Vanadyum',   fe: false },
  { key: 'Nb', name: 'Niyobyum',   fe: false },
  { key: 'W',  name: 'Tungsten',   fe: false },
  { key: 'Co', name: 'Kobalt',     fe: false },
  { key: 'Zr', name: 'Zirkonyum',  fe: false },
  { key: 'B',  name: 'Bor',        fe: false },
  { key: 'As', name: 'Arsenik',    fe: false },
  { key: 'Sn', name: 'Kalay',      fe: false },
  { key: 'Pb', name: 'Kurşun',     fe: false },
  { key: 'Ce', name: 'Seryum',     fe: false },
  { key: 'La', name: 'Lantan',     fe: false },
];

const RECIPES = [
  { code: '40',       targets: { Si: 2.5, Mn: 0.12, Cr: 0.1, Cu: 0.2,  Sn: 0.02  } },
  { code: '50',       targets: { Si: 2.5, Mn: 0.13, Cr: 0.1, Cu: 0.25, Sn: 0.025 } },
  { code: '60',       targets: { Si: 2.5, Mn: 0.14, Cr: 0.1, Cu: 0.3,  Sn: 0.03  } },
  { code: '70',       targets: { Si: 2.5, Mn: 0.15, Cr: 0.1, Cu: 0.35, Sn: 0.035 } },
  { code: 'GGG 45-03',targets: { Si: 2.5, Mn: 0.14, Cr: 0.1, Cu: 0.2,  Sn: 0.02  } },
];

const PURITY = { Si: 70, Mn: 70, Cr: 70 };

function calcResults(values, recipe, totalKg) {
  return ELEMENTS.map(el => {
    const current = values[el.key] || 0;
    const target = recipe.targets[el.key];
    if (target === undefined) return { key: el.key, current, target: null, kg: 0, status: 'no_target' };
    if (current >= target) return { key: el.key, current, target, kg: 0, status: 'ok' };
    const purity = PURITY[el.key] || 100;
    const kg = (target - current) * totalKg / (purity / 100);
    return { key: el.key, current, target, kg, status: 'addition_required' };
  });
}

function AnalysisPage({ activeElements }) {
  const active = activeElements || ELEMENTS;
  const initValues = {};
  active.forEach(e => { initValues[e.key] = e.fe ? 192324 : 0; });

  const [analysisCode, setAnalysisCode] = React.useState('');
  const [recipeCode, setRecipeCode] = React.useState('');
  const [totalKg, setTotalKg] = React.useState(1000);
  const [values, setValues] = React.useState(initValues);
  const [results, setResults] = React.useState(null);
  const [status, setStatus] = React.useState({ msg: '', ok: true });
  const [ocrRunning, setOcrRunning] = React.useState(false);

  const setValue = (key, v) => setValues(prev => ({ ...prev, [key]: v }));

  const simulateOcr = () => {
    setOcrRunning(true);
    setStatus({ msg: 'OCR çalışıyor…', ok: true });
    setTimeout(() => {
      setAnalysisCode('4GGG 45-03 POTA');
      setRecipeCode('GGG 45-03');
      setValues(prev => ({
        ...prev,
        Fe: 192324, C: 3.421, Si: 2.487, Mn: 0.142,
        P: 0.0289, S: 0.0088, Mg: 0.045, Cr: 0.098,
        Ni: 0.011, Cu: 0.205, Sn: 0.022
      }));
      setOcrRunning(false);
      setStatus({ msg: 'OCR tamamlandı. Reçete eşleşti: GGG 45-03', ok: true });
    }, 1200);
  };

  const calculate = () => {
    if (!recipeCode) { setStatus({ msg: 'Lütfen bir reçete seçin.', ok: false }); return; }
    const recipe = RECIPES.find(r => r.code === recipeCode);
    if (!recipe) { setStatus({ msg: 'Seçilen reçete bulunamadı.', ok: false }); return; }
    const res = calcResults(values, recipe, totalKg);
    setResults(res);
    const totalAdd = res.reduce((s, r) => s + r.kg, 0);
    const needsAction = res.filter(r => r.status === 'addition_required').length;
    setStatus({ msg: `Hesaplama tamamlandı. Reçete: ${recipeCode}`, ok: true });
    window._summary = `Toplam ilave: ${totalAdd.toFixed(2)} kg  |  Müdahale gereken: ${needsAction} element`;
  };

  const recipeOptions = [
    { value: '', label: '-- Seçiniz --' },
    ...RECIPES.map(r => ({ value: r.code, label: r.code }))
  ];

  const tableColumns = [
    { key: 'elem', label: 'Element' },
    { key: 'cur',  label: 'Mevcut %', align: 'right' },
    { key: 'tgt',  label: 'Hedef %',  align: 'right' },
    { key: 'kg',   label: 'Eklenecek (kg)', align: 'right' },
    { key: 'stat', label: 'Durum' },
  ];

  const tableRows = results ? results.map(r => ({
    elem: <span style={{ font: `600 12px ${DS.fontMono}`, color: DS.fgPrimary }}>{r.key}</span>,
    cur: r.key === 'Fe'
      ? <span style={{ font: `400 12px ${DS.fontMono}` }}>{Math.round(r.current)}</span>
      : <span style={{ font: `400 12px ${DS.fontMono}` }}>{r.current.toFixed(r.key === 'P' || r.key === 'S' ? 4 : 3)}</span>,
    tgt: r.target !== null
      ? <span style={{ font: `400 12px ${DS.fontMono}` }}>{r.target.toFixed(3)}</span>
      : <span style={{ color: DS.fgDisabled }}>—</span>,
    kg: <span style={{ font: `${r.kg > 0 ? 600 : 400} 12px ${DS.fontMono}`, color: r.kg > 0 ? DS.add : DS.fgSecondary }}>
      {r.kg.toFixed(2)}
    </span>,
    stat: <StatusBadge status={r.status} />,
  })) : [];

  const summary = results ? (() => {
    const totalAdd = results.reduce((s, r) => s + r.kg, 0);
    const needsAction = results.filter(r => r.status === 'addition_required').length;
    return `Toplam ilave: ${totalAdd.toFixed(2)} kg  |  Müdahale gereken: ${needsAction} element`;
  })() : '';

  return (
    <div style={{ display: 'flex', gap: 10, height: '100%', overflow: 'hidden' }}>
      {/* Left: form */}
      <GroupBox title="Giriş" style={{ width: 320, flexShrink: 0, overflowY: 'auto' }}>
        <FormRow label="Analiz Kodu:">
          <Input value={analysisCode} onChange={e => setAnalysisCode(e.target.value)}
            placeholder="Örn: 40, GGG 45-03" mono style={{ width: 160 }} />
        </FormRow>
        <FormRow label="Reçete:">
          <Select value={recipeCode} onChange={e => setRecipeCode(e.target.value)}
            options={recipeOptions} style={{ width: 160 }} />
        </FormRow>
        <FormRow label="Toplam Sıvı Metal:">
          <SpinBox value={totalKg} onChange={setTotalKg} decimals={1} min={0} max={99999}
            step={10} suffix="kg" style={{ width: 130 }} />
        </FormRow>

        <div style={{ borderTop: `1px solid ${DS.border}`, margin: '8px 0', paddingTop: 8 }}>
          <div style={{ font: `600 10px ${DS.fontUI}`, color: DS.fgDisabled, textTransform: 'uppercase', letterSpacing: '0.06em', marginBottom: 6 }}>
            Element Değerleri
          </div>
          {active.map(el => (
            <div key={el.key} style={{ display: 'flex', alignItems: 'center', gap: 6, marginBottom: 5 }}>
              <span style={{ font: `500 12px ${DS.fontMono}`, color: DS.fgPrimary, width: 28, textAlign: 'right', flexShrink: 0 }}>{el.key}</span>
              <span style={{ font: `400 11px ${DS.fontUI}`, color: DS.fgSecondary, width: 80, flexShrink: 0, fontSize: 11 }}>{el.name}</span>
              <SpinBox
                value={values[el.key] || 0}
                onChange={v => setValue(el.key, v)}
                decimals={el.fe ? 0 : (el.dec || 3)}
                max={el.fe ? 999999 : 100}
                suffix={el.fe ? '' : '%'}
                style={{ flex: 1, minWidth: 0 }}
              />
            </div>
          ))}
        </div>

        <div style={{ display: 'flex', gap: 6, marginTop: 10 }}>
          <Btn variant="primary" onClick={simulateOcr} disabled={ocrRunning} style={{ flex: 1, fontSize: 11 }}>
            {ocrRunning ? 'OCR Çalışıyor…' : 'Görsel Yükle ve OCR Çalıştır'}
          </Btn>
          <Btn variant="secondary" onClick={calculate} style={{ width: 70 }}>Hesapla</Btn>
        </div>
        <StatusMsg message={status.msg} ok={status.ok} />
      </GroupBox>

      {/* Right: results */}
      <GroupBox title="Sonuçlar" style={{ flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column' }}>
        {results ? (
          <>
            <div style={{ overflowY: 'auto', flex: 1 }}>
              <DataTable columns={tableColumns} rows={tableRows} />
            </div>
            <div style={{ font: `400 11px ${DS.fontUI}`, color: DS.fgSecondary, marginTop: 8, borderTop: `1px solid ${DS.border}`, paddingTop: 8 }}>
              {summary}
            </div>
          </>
        ) : (
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', flex: 1, color: DS.fgDisabled, font: `400 13px ${DS.fontUI}` }}>
            Hesaplama sonuçları burada görünecek
          </div>
        )}
      </GroupBox>
    </div>
  );
}

Object.assign(window, { AnalysisPage, ELEMENTS, RECIPES });
