import { useState, useCallback, useRef } from 'react'
import { uploadVideo } from '../api'
import type { UploadResult } from '../types'

export default function OfflineAnalysis() {
  const [uploading, setUploading] = useState(false)
  const [errorMsg, setErrorMsg] = useState<string | null>(null)
  const [result, setResult] = useState<UploadResult | null>(null)
  const fileInputRef = useRef<HTMLInputElement>(null)

  const handleUpload = useCallback(
    async (e: React.ChangeEvent<HTMLInputElement>) => {
      const file = e.target.files?.[0]
      if (!file) return

      setUploading(true)
      setErrorMsg(null)
      setResult(null)

      try {
        const data = await uploadVideo(file)
        setResult(data)
      } catch (err) {
        setErrorMsg(
          err instanceof Error ? err.message : '上传失败，请重试',
        )
      } finally {
        setUploading(false)
      }
    },
    [],
  )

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
          cursor: uploading ? 'default' : 'pointer',
        }}
        onClick={() => !uploading && fileInputRef.current?.click()}
      >
        {uploading ? (
          <p>上传并分析中，请稍候...</p>
        ) : result ? (
          <AnalysisSummary summary={result} />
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

      {errorMsg && (
        <div
          style={{
            marginTop: 24,
            padding: '12px 16px',
            background: '#2a1a1a',
            borderRadius: 6,
            color: '#ef5350',
          }}
        >
          {errorMsg}
        </div>
      )}
    </div>
  )
}

function AnalysisSummary({ summary }: { summary: UploadResult }) {
  const actions = Object.entries(summary.actions_detected)
    .map(([name, count]) => `${name}: ${count}次`)
    .join('，') || '未检测到动作'

  return (
    <div style={{ textAlign: 'left' }}>
      <h3 style={{ marginBottom: 12 }}>分析完成</h3>
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: '1fr 1fr',
          gap: 16,
        }}
      >
        <div>
          <div style={{ fontSize: 12, color: '#666' }}>总帧数</div>
          <div style={{ fontSize: 24, fontWeight: 700 }}>
            {summary.total_frames}
          </div>
        </div>
        <div>
          <div style={{ fontSize: 12, color: '#666' }}>总次数</div>
          <div style={{ fontSize: 24, fontWeight: 700, color: '#4caf50' }}>
            {summary.total_count}
          </div>
        </div>
        <div>
          <div style={{ fontSize: 12, color: '#666' }}>平均评分</div>
          <div style={{ fontSize: 24, fontWeight: 700, color: '#ff9800' }}>
            {summary.avg_score != null
              ? summary.avg_score.toFixed(1)
              : '--'}
          </div>
        </div>
        <div>
          <div style={{ fontSize: 12, color: '#666' }}>处理耗时</div>
          <div style={{ fontSize: 24, fontWeight: 700 }}>
            {summary.processing_time_sec.toFixed(1)}s
          </div>
        </div>
      </div>
      {summary.total_count > 0 ? (
        <div style={{ marginTop: 16, fontSize: 14, color: '#ccc' }}>
          检测到动作：{actions}
        </div>
      ) : (
        <div style={{ marginTop: 16, fontSize: 14, color: '#666' }}>
          未检测到有效动作，请确保视频中有人物出现
        </div>
      )}
    </div>
  )
}
