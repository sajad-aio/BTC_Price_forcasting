
import React, {useEffect, useRef, useState} from 'react';
export default function PriceTicker(){
  const [price, setPrice] = useState(null);
  const [ts, setTs] = useState(null);
  const wsRef = useRef(null);
  useEffect(()=>{ open(); return ()=>close(); }, []);
  function open(){
    try{
      close();
      wsRef.current = new WebSocket((location.protocol==='https:'?'wss':'ws')+'://'+location.host.replace('3000','8000')+'/ws/price');
      wsRef.current.onmessage = ev => { const j = JSON.parse(ev.data); setPrice(j.price); setTs(j.ts); };
    }catch(e){ console.error(e); }
  }
  function close(){ if(wsRef.current){ wsRef.current.close(); wsRef.current=null; } }
  return <div className="text-2xl font-bold">{price? price.toLocaleString() : '—'}<div className="text-xs text-slate-400">{ts}</div></div>;
}
