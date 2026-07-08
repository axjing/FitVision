import { useState, useCallback, useRef } from 'react'

export default function OfflineAnalysis() {
  const [uploading, setUploading] = useState(false)
  const [analyzing, setAnalyzing] = useState(false)
  const [progress, setProgress] = useState(0)
  const [errorMsg, setErrorMsg] = useState<string | null>(null)
  const fileInputRef = useRef<HTMLInputElement>(null)

  const handleUpload = useCallback(async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return

    setUploading(true)
    setProgress(0)
    setErrorMsg(null)

    const formData = new FormData()
    formData.append('file', file)

    try {
      const response = await fetch('/api/upload', {
        method: 'POST',
        body: formData,
      })

      if (!response.ok) {
        setErrorMsg(`上传失败：服务器返回 ${response.status}`)
        setUploading(false)
        return
      }

      const data = await response.json()
      // Start analysis
      setAnalyzing(true)
      simulateAnalysis(data.record_id)
    } catch (err) {
      setErrorMsg(`上传失败：${err instanceof Error ? err.message : '网络错误'}`)
      setUploading(false)
    } finally {
      setUploading(false)
    }
  }, [])

  const simulateAnalysis = (_recordId: number) => {
    let p = 0
    const timer = setInterval(() => {
      p += Math.random() * 10
      if (p >= 100) {
        p = 100
        setAnalyzing(false)
        clearInterval(timer)
      }
      setProgress(Math.round(p))
    }, 500)
  }

  return (
    <div className="card">
      <h2 style={{ marginBottom: 16 }}>离线视频分析</h2>
      <p style={{ color: '#999', marginBottom: 24 }}>
        上传健身视频，系统将进行逐帧分析，生成训练报告。
      </p>

      <div
        style={{
          border: '2px dashed #333',
          borderRadius: 8,
          padding: 48,
          textAlign: 'center',
          cursor: 'pointer',
        }}
        onClick={() => fileInputRef.current?.click()}
      >
        {uploading ? (
          <p>上传中...</p>
        ) : (
          <>
            <p style={{ fontSize: 48, marginBottom: 8 }}>📹</p>
            <p>点击上传视频文件</p>
            <p style={{ fontSize: 12, color: '#666', marginTop: 8 }}>
              支持 MP4, AVI, MOV 格式
            </p>
          </>
        )}
        <input
          ref={fileInputRef}
          type="file"
          accept="video/*"
          style={{ display: 'none' }}
          onChange={handleUpload}
          disabled={uploading}
        />
      </div>

      {analyzing && (
        <div style={{ marginTop: 24 }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 8 }}>
            <span>分析进度</span>
            <span>{progress}%</span>
          </div>
          <div style={{ height: 8, background: '#222', borderRadius: 4, overflow: 'hidden' }}>
            <div
              style={{
                width: `${progress}%`,
                height: '100%',
                background: '#4fc3f7',
                transition: 'width 0.3s',
              }}
            />
          </div>
        </div>
      )}

      {errorMsg && (
        <div style={{ marginTop: 24, padding: 12, background: '#2a1a1a', borderRadius: 6, color: '#ef5350' }}>
          {errorMsg}
        </div>
      )}

      {!analyzing && !uploading && (
        <div style={{ marginTop: 24, color: '#666' }}>
          <p>支持的动作类型：深蹲、俯卧撑、硬拉、推举、引体向上等 15+ 种</p>
        </div>
      )}
    </div>
  )
}
