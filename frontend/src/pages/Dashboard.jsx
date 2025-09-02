
import React, {useState} from 'react';
import axios from 'axios';
import PriceTicker from '../components/PriceTicker';
import ForecastChart from '../components/ForecastChart';

export default function Dashboard(){
  const [ticker, setTicker] = useState('BTC-USD');
  const [horizon, setHorizon] = useState(5);
  const [forecast, setForecast] = useState({dates:[], values:[], last_close:null});

  async function runForecast(){
    const r = await axios.post('/api/forecast', {ticker, horizon, use_live:true});
    setForecast(r.data);
  }

  return <div className="space-y-4">
    <div className="grid2">
      <div className="card">
        <div className="label">Live Price</div>
        <PriceTicker/>
      </div>
      <div className="card">
        <div className="label">Controls</div>
        <div className="grid grid-cols-2 gap-3 mt-2">
          <div>
            <div className="label">Ticker</div>
            <input className="input" value={ticker} onChange={e=>setTicker(e.target.value)} />
          </div>
          <div>
            <div className="label">Horizon</div>
            <select className="select w-full" value={horizon} onChange={e=>setHorizon(parseInt(e.target.value))}>
              <option value={1}>1</option>
              <option value={5}>5</option>
              <option value={10}>10</option>
              <option value={30}>30</option>
            </select>
          </div>
        </div>
        <div className="mt-3"><button className="btn" onClick={runForecast}>Run Forecast</button></div>
      </div>
    </div>

    <div className="card">
      <div className="flex items-center justify-between">
        <div className="text-sm text-slate-400">Forecast</div>
        <div className="text-sm">Last Close: <b>{forecast.last_close?.toLocaleString?.()}</b></div>
      </div>
      <div className="mt-3"><ForecastChart dates={forecast.dates} values={forecast.values} /></div>
    </div>
  </div>;
}
