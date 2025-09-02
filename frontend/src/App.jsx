
import React from 'react';
import { BrowserRouter, Routes, Route, NavLink } from 'react-router-dom';
import Dashboard from './pages/Dashboard';
import Models from './pages/Models';
import Backtest from './pages/Backtest';
import News from './pages/News';

export default function App(){
  return (<BrowserRouter>
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <nav className="sticky top-0 z-10 bg-slate-900/80 backdrop-blur border-b border-slate-800">
        <div className="max-w-6xl mx-auto flex gap-3 p-3">
          <NavLink className="px-3 py-1 rounded hover:bg-slate-800" to="/">Dashboard</NavLink>
          <NavLink className="px-3 py-1 rounded hover:bg-slate-800" to="/models">Models</NavLink>
          <NavLink className="px-3 py-1 rounded hover:bg-slate-800" to="/backtest">Backtest</NavLink>
          <NavLink className="px-3 py-1 rounded hover:bg-slate-800" to="/news">News</NavLink>
        </div>
      </nav>
      <main className="max-w-6xl mx-auto p-4">
        <Routes>
          <Route path="/" element={<Dashboard/>} />
          <Route path="/models" element={<Models/>} />
          <Route path="/backtest" element={<Backtest/>} />
          <Route path="/news" element={<News/>} />
        </Routes>
      </main>
    </div>
  </BrowserRouter>);
}
