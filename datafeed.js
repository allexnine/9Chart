const TINVEST_BASE = 'https://invest-public-api.tinkoff.ru/rest';
const BYBIT_BASE = 'https://api.bybit.com';
const TS_MIN = { '1': 'CANDLE_INTERVAL_1_MIN', '5': 'CANDLE_INTERVAL_5_MIN', '15': 'CANDLE_INTERVAL_15_MIN', '60': 'CANDLE_INTERVAL_HOUR', '240': 'CANDLE_INTERVAL_4_HOUR', '1D': 'CANDLE_INTERVAL_DAY', '1W': 'CANDLE_INTERVAL_WEEK', '1M': 'CANDLE_INTERVAL_MONTH' };
const TS_BY = { '1': '1', '5': '5', '15': '15', '60': '60', '240': '240', '1D': 'D', '1W': 'W', '1M': 'M' };
function pq(q) { return q ? Number(q.units || 0) + Number(q.nano || 0) / 1e9 : 0; }
async function tPost(ep, body) {
  const tk = localStorage.getItem('TINVEST_TOKEN') || '';
  const r = await fetch(TINVEST_BASE + ep, { method: 'POST', headers: { 'Authorization': 'Bearer ' + tk, 'Content-Type': 'application/json' }, body: JSON.stringify(body || {}) });
  if (!r.ok) throw new Error('HTTP ' + r.status);
  return r.json();
}
let mc = null;
async function getMoex() {
  if (mc) return mc;
  try {
    const [sh, fu] = await Promise.all([
      tPost('/tinkoff.public.invest.api.contract.v1.InstrumentsService/Shares', { instrumentStatus: 'INSTRUMENT_STATUS_BASE' }),
      tPost('/tinkoff.public.invest.api.contract.v1.InstrumentsService/Futures', { instrumentStatus: 'INSTRUMENT_STATUS_BASE' })
    ]);
    const l = [];
    (sh.instruments || []).forEach(s => { if (s.classCode === 'TQBR') l.push({ symbol: s.ticker, full_name: 'MOEX:' + s.ticker, description: s.name, exchange: 'MOEX', type: 'stock', uid: s.uid, minmov: 1, pricescale: Math.round(1 / pq(s.minPriceIncrement)) || 100 }); });
    (fu.instruments || []).forEach(f => { l.push({ symbol: f.ticker, full_name: 'FORTS:' + f.ticker, description: f.name, exchange: 'FORTS', type: 'futures', uid: f.uid, minmov: 1, pricescale: Math.round(1 / pq(f.minPriceIncrement)) || 100 }); });
    mc = l; return l;
  } catch (e) { return []; }
}
const subs = {};
window.MyDatafeed = {
  onReady: (cb) => setTimeout(() => cb({ supported_resolutions: ['1', '5', '15', '60', '240', '1D', '1W', '1M'], exchanges: [ { value: '', name: 'All', desc: '' }, { value: 'MOEX', name: 'MOEX', desc: 'MOEX' }, { value: 'FORTS', name: 'FORTS', desc: 'FORTS' }, { value: 'BYBIT', name: 'ByBit', desc: 'ByBit' } ], symbols_types: [ { name: 'All', value: '' }, { name: 'Stocks', value: 'stock' }, { name: 'Futures', value: 'futures' }, { name: 'Crypto', value: 'crypto' } ] }), 0),
  searchSymbols: async (ui, ex, st, onRes) => {
    const q = ui.toUpperCase().trim();
    let res = [];
    if (!ex || ex === 'MOEX' || ex === 'FORTS') {
      const m = await getMoex();
      res = res.concat(m.filter(i => (!ex || i.exchange === ex) && (!st || i.type === st) && (i.symbol.includes(q) || i.description.toUpperCase().includes(q))));
    }
    if ((!ex || ex === 'BYBIT') && (!st || st === 'crypto') && q.length >= 2) {
      const s = q.endsWith('USDT') ? q : q + 'USDT';
      res.push({ symbol: s, full_name: 'BYBB:' + s, description: 'ByBit ' + s, exchange: 'BYBB', type: 'crypto' });
    }
    onWesult = onRes(res.slice(0, 40));
  },
  resolveSymbol: async (sn, onRes, onErr) => {
    const cl = sn.includes(':') ? sn.split(':')[1] : sn;
    if (sn.startsWith('BYBIT:') || cl.endsWith('USDT')) {
      setTimeout(() => onRes({ name: cl, ticker: 'BYBIT:' + cl, description: cl, type: 'crypto', session: '24x7', timezone: 'Europe/Moscow', exchange: 'BYBIT', minmov: 1, pricescale: 100, has_intraday: true, supported_resolutions: ['1', '5', '15', '60', '240', '1D', '1W', '1M'], volume_precision: 2, data_status: 'streaming' }), 0);
      return;
    }
    const m = await getMoex();
    const f = m.find(i => i.symbol === cl.toUpperCase());
    if (!f) { onError('Tiker ne naiden ili ne ukazan token'); return; }
    onRes({ name: f.symbol, ticker: f.uid, description: f.description, type: f.type, session: '0950-2350', timezone: 'Europe/Moscow', exchange: f.exchange, minmov: f.minmov, pricescale: f.pricescale, has_intraday: true, supported_resolutions: ['1', '5', '15', '60', '240', '1D', '1W', '1M'], volume_precision: 0, data_status: 'streaming' });
  },
  getBars: async (si, res, ps, onHist, onErr) => {
    const { from, to } = ps;
    try {
      if (si.exchange === 'BYBIT') {
        const iv = TS_BY[res] || '60';
        const r = await fetch(BYBIT_BASE + '/v5/market/kline?category=spot&symbol=' + si.name + '&interval=' + iv + '&start=' + (from * 1000) + '&end=' + (to * 1000) + '&limit=1000');
        const j = await r.json();
        const l = (i.result && j.result.list) || [];
        if (!l.length) { onHist([], { noData: true }); return; }
        onHist(l.reverse().map(b => { time: Number(b[0]), open: Number(b[1]), high: Number(b[2]), low: Number(b[3]), close: Number(b[4]), volume: Number(b[5]) }));
        return;
      }
      const iv = TS_MIN[res] || 'CANDLE_INTERVAL_HOUR';
      const d = await tPost('/tinkoff.public.invest.api.contract.v1.MarketDataService/GetCandles', { instrumentId: si.ticker, from: new Date(from * 1000).toISOString(), to: new Date(to * 1000).toISOString(), interval: iv });
      const c = d.candles || [];
      if (!c.length) { onHist([], { noData: true }); return; }
      onHist(c.map(x => { time: new Date(x.time).getTime(), open: pq(x.open), high: pq(x.high), low: pq(x.low), close: pq(x.close), volume: Number(x.volume || 0) }));
    } catch (e) { onErr(e.message); }
  },
  subscribeBars: (si, res, onRT, uid) => {
    if (si.exchange === 'BYBIT') {
      const iv = TS_BY[res] || '60';
      const ws = new WebSocket('wss://stream.bybit.com/v5/public/spot');
      ws.onopen = () => ws.send(JSON.stringify({ op: 'subscribe', args: ['kline.' + iv + '.' + si.name] }));
      ws.onmessage = (ev) => { const m = JSON.parse(ev.data); if (m.data && m.data[0]) { const k = m.data[0]; onRT({ time: Number(k.start), open: Number(k.open), high: Number(k.high), low: Number(k.low), close: Number(k.close), volume: Number(k.volume) }); } };
      subs[uid] = () => ws.close(); return;
    }
    const tm = setInterval(async () => {
      try {
        const no = Math.floor(Date.now() / 1000);
        const iv = TS_MIN[res] || 'CANDLE_INTERVAL_HOUR';
        const d = await tPost('/tinkoff.public.invest.api.contract.v1.MarketDataService/GetCandles', { instrumentId: si.ticker, from: new Date((no - 259200) * 1000).toISOString(), to: new Date((no + 60) * 1000).toISOString(), interval: iv });
        const c = d.candles || [];
        if (c.length) { const x = c[c.length - 1]; onRT({ time: new Date(x.time).getTime(), open: pq(x.open), high: pq(x.high), low: pq(x.low), close: pq(x.close), volume: Number(x.volume || 0) }); }
      } catch (e) {}
    }, 3000);
    subs[uid] = () => clearInterval(tm);
  },
  unsubscribeBars: (uid) => { if (subs[uid]) { subs[uid](); delete subs[uid]; } }
};
