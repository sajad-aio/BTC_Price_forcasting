
import React, {useEffect, useState} from 'react';
import axios from 'axios';
export default function Models(){
  const [list, setList] = useState([]);
  useEffect(()=>{ (async()=>{ const r = await axios.get('/models/list'); setList(r.data.models||[]); })(); },[]);
  async function train(){ await axios.post('/api/train', {horizons:[1,5,10,30], epochs:30, batch_size:32, hybrid:true}); alert('Training started'); }
  return <div className="space-y-4">
    <div className="card"><div className="flex items-center justify-between"><div>Models</div><button className="btn" onClick={train}>Train / Retrain</button></div></div>
    <div className="grid3">{list.map((m,i)=>(<div key={i} className="card">{m}</div>))}</div>
  </div>;
}
