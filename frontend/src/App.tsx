import { BrowserRouter, Routes, Route, Link } from 'react-router-dom'
import RealtimeTraining from './pages/RealtimeTraining'
import OfflineAnalysis from './pages/OfflineAnalysis'
import Statistics from './pages/Statistics'
import './App.css'

export default function App() {
  return (
    <BrowserRouter>
      <div className="app">
        <nav className="nav">
          <span className="nav-logo">FitVision</span>
          <div className="nav-links">
            <Link to="/">实时训练</Link>
            <Link to="/offline">离线分析</Link>
            <Link to="/stats">数据统计</Link>
          </div>
        </nav>
        <main className="main">
          <Routes>
            <Route path="/" element={<RealtimeTraining />} />
            <Route path="/offline" element={<OfflineAnalysis />} />
            <Route path="/stats" element={<Statistics />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  )
}
