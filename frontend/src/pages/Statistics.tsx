import { useState, useEffect } from 'react'
import { fetchRecords } from '../api'
import type { TrainingRecord } from '../types'

export default function Statistics() {
  const [records, setRecords] = useState<TrainingRecord[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchRecords()
      .then((res) => setRecords(res.items))
      .catch(() => setRecords([]))
      .finally(() => setLoading(false))
  }, [])

  if (loading) {
    return <div className="card" style={{ textAlign: 'center' }}>加载中...</div>
  }

  const totalCount = records.reduce((sum, r) => sum + r.total_count, 0)
  const avgScore = records.length > 0
    ? (records.reduce((sum, r) => sum + (r.avg_score ?? 0), 0) / records.length).toFixed(1)
    : '--'

  return (
    <div>
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 16, marginBottom: 24 }}>
        <div className="card" style={{ textAlign: 'center' }}>
          <div style={{ fontSize: 12, color: '#666' }}>训练次数</div>
          <div style={{ fontSize: 32, fontWeight: 700, color: '#4fc3f7' }}>{totalCount}</div>
        </div>
        <div className="card" style={{ textAlign: 'center' }}>
          <div style={{ fontSize: 12, color: '#666' }}>训练场次</div>
          <div style={{ fontSize: 32, fontWeight: 700, color: '#4caf50' }}>{records.length}</div>
        </div>
        <div className="card" style={{ textAlign: 'center' }}>
          <div style={{ fontSize: 12, color: '#666' }}>平均评分</div>
          <div style={{ fontSize: 32, fontWeight: 700, color: '#ff9800' }}>{avgScore}</div>
        </div>
      </div>

      <div className="card">
        <h3 style={{ marginBottom: 16 }}>训练记录</h3>
        {records.length === 0 ? (
          <p style={{ color: '#666' }}>暂无训练记录</p>
        ) : (
          <table style={{ width: '100%', borderCollapse: 'collapse' }}>
            <thead>
              <tr style={{ borderBottom: '1px solid #2a2a2a' }}>
                <th style={{ padding: '8px 12px', textAlign: 'left', color: '#999' }}>日期</th>
                <th style={{ padding: '8px 12px', textAlign: 'left', color: '#999' }}>次数</th>
                <th style={{ padding: '8px 12px', textAlign: 'left', color: '#999' }}>评分</th>
              </tr>
            </thead>
            <tbody>
              {records.map((r) => (
                <tr key={r.record_id} style={{ borderBottom: '1px solid #222' }}>
                  <td style={{ padding: '8px 12px' }}>
                    {new Date(r.start_time).toLocaleDateString('zh-CN')}
                  </td>
                  <td style={{ padding: '8px 12px' }}>{r.total_count}</td>
                  <td style={{ padding: '8px 12px' }}>
                    {r.avg_score != null ? r.avg_score.toFixed(1) : '--'}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  )
}
