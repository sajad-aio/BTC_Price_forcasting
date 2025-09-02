
import React, {useState} from 'react';
import axios from 'axios';
import SentimentList from '../components/SentimentList';

export default function News(){
  const [q, setQ] = useState('bitcoin');
  const [items, setItems] = useState([]);
  async function search(){ const r = await axios.get('/api/news?q='+encodeURIComponent(q)); setItems(r.data.data || []); }
  return <div className="space-y-4">
    <div className="card">
      <div className="grid grid-cols-4 gap-3">
        <div className="col-span-3"><div className="label">Query</div><input className="input" value={q} onChange={e=>setQ(e.target.value)} /></div>
        <div className="col-span-1 flex items-end"><button className="btn w-full" onClick={search}>Search</button></div>
      </div>
    </div>
    <div className="card">
      <SentimentList items={items} />
    </div>
  </div>;
}
