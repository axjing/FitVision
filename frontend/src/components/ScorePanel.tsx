import type { InferenceResult } from '../types'

interface ScorePanelProps {
  result: InferenceResult | null
  running: boolean
}

export default function ScorePanel({ result, running }: ScorePanelProps) {
  if (!running) {
    return (
      <div className="card" style={{ textAlign: 'center', color: '#666' }}>
        <p>点击"开始"启动摄像头</p>
      </div>
    )
  }

  const actionName = result?.action ?? 'unknown'
  const confidence = result?.confidence ?? 0
  const count = result?.count ?? 0
  const score = result?.quality_score
  const errors = result?.error_tags ?? []

  return (
    <div className="card">
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
        <div>
          <div style={{ fontSize: 12, color: '#666' }}>当前动作</div>
          <div style={{ fontSize: 24, fontWeight: 700, color: '#4fc3f7' }}>
            {actionName === 'unknown' ? '未识别' : actionName}
          </div>
        </div>
        <div>
          <div style={{ fontSize: 12, color: '#666' }}>置信度</div>
          <div style={{ fontSize: 24, fontWeight: 700 }}>
            {(confidence * 100).toFixed(0)}%
          </div>
        </div>
        <div>
          <div style={{ fontSize: 12, color: '#666' }}>次数</div>
          <div style={{ fontSize: 36, fontWeight: 700, color: '#4caf50' }}>
            {count}
          </div>
        </div>
        <div>
          <div style={{ fontSize: 12, color: '#666' }}>评分</div>
          <div
            style={{
              fontSize: 24,
              fontWeight: 700,
              color: score != null ? (score >= 80 ? '#4caf50' : score >= 60 ? '#ff9800' : '#ef5350') : '#666',
            }}
          >
            {score != null ? `${score.toFixed(0)}` : '--'}
          </div>
        </div>
      </div>
      {errors.length > 0 && (
        <div style={{ marginTop: 12, padding: '8px 12px', background: '#2a1a1a', borderRadius: 6 }}>
          <div style={{ fontSize: 12, color: '#ef5350', marginBottom: 4 }}>错误提示</div>
          {errors.map((tag, i) => (
            <span key={i} style={{ fontSize: 12, marginRight: 8, color: '#ff8a80' }}>
              {tag}
            </span>
          ))}
        </div>
      )}
    </div>
  )
}
