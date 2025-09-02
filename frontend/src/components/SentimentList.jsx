
import React from 'react';
export default function SentimentList({items=[]}){
  return <div className="space-y-3">
    {items.map((a,i)=>(<div className="p-3 bg-slate-800 rounded-xl" key={i}>
      <div className="font-semibold">{a.title || a.text}</div>
      <div className="text-xs text-slate-400">{a.source?.name || a.id}</div>
      {a.sentiment && <div className="text-xs mt-1">Sentiment: pos {a.sentiment.pos?.toFixed?.(2)} • neu {a.sentiment.neu?.toFixed?.(2)} • neg {a.sentiment.neg?.toFixed?.(2)}</div>}
      {a.url && <a className="text-xs text-cyan-300" href={a.url} target="_blank" rel="noreferrer">Open</a>}
    </div>))}
  </div>
}
