
import React, {useState} from 'react';
import axios from 'axios';
import ForecastChart from '../components/ForecastChart';

export default function Backtest(){
  const [cfg, setCfg] = useState({ticker:'BTC-USD', use_live:true, sma_short:14, sma_long:50, rsi_min:30, rsi_max:70, fee_bps:10});
  const [res, setRes] = useState(null);
  function change(k, v){ setCfg(prev=>({...prev, [k]:v})); }
  async function run(){
    const r = await axios.post('/api/backtest', cfg);
    setRes(r.data);
  }
  return <div className="space-y-4">
    <div className="card">
      <div className="grid grid-cols-2 md:grid-cols-6 gap-3">
        <div><div className="label">Ticker</div><input className="input" value={cfg.ticker} onChange={e=>change('ticker', e.target.value)} /></div>
        <div><div className="label">SMA Short</div><input className="input" type="number" value={cfg.sma_short} onChange={e=>change('sma_short', parseInt(e.target.value))}/></div>
        <div><div className="label">SMA Long</div><input className="input" type="number" value={cfg.sma_long} onChange={e=>change('sma_long', parseInt(e.target.value))}/></div>
        <div><div className="label">RSI Min</div><input className="input" type="number" value={cfg.rsi_min} onChange={e=>change('rsi_min', parseInt(e.target.value))}/></div>
        <div><div className="label">RSI Max</div><input className="input" type="number" value={cfg.rsi_max} onChange={e=>change('rsi_max', parseInt(e.target.value))}/></div>
        <div><div className="label">Fee (bps)</div><input className="input" type="number" value={cfg.fee_bps} onChange={e=>change('fee_bps', parseFloat(e.target.value))}/></div>
      </div>
      <div className="mt-3"><button className="btn" onClick={run}>Run Backtest</button></div>
    </div>
    {res && <div className="card">
      <div className="grid2">
        <div>
          <div className="text-sm text-slate-400">Total Return</div>
          <div className="text-2xl font-bold">{(res.total_return*100).toFixed(2)}%</div>
          <div className="text-sm text-slate-400 mt-2">Max DD</div>
          <div className="text-xl font-semibold">{(res.max_drawdown*100).toFixed(2)}%</div>
          <div className="text-sm text-slate-400 mt-2">Trades</div>
          <div className="text-xl font-semibold">{res.trades}</div>
        </div>
        <div>
          <ForecastChart dates={res.index} values={res.equity_curve} />
        </div>
      </div>
    </div>}
  </div>;
}
