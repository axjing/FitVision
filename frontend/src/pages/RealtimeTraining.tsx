import { useState, useEffect, useRef, useCallback } from 'react'
import useCamera from '../hooks/useCamera'
import useInferenceWebSocket from '../hooks/useInference'
import SkeletonOverlay from '../components/SkeletonOverlay'
import ScorePanel from '../components/ScorePanel'

export default function RealtimeTraining() {
  const { videoRef, active, error: cameraError, start, stop, captureFrame } = useCamera()
  const { connected, result, error: wsError, connect, disconnect, sendFrame, sendReset } = useInferenceWebSocket()
  const [running, setRunning] = useState(false)
  const intervalRef = useRef<ReturnType<typeof setInterval> | null>(null)
  const [videoSize, setVideoSize] = useState({ width: 640, height: 480 })
  const displayVideoRef = useRef<HTMLVideoElement>(null)

  // Sync stream to display video
  useEffect(() => {
    if (displayVideoRef.current && videoRef.current?.srcObject) {
      displayVideoRef.current.srcObject = videoRef.current.srcObject
    }
  }, [active, videoRef])

  // Update video size when video plays
  useEffect(() => {
    const video = displayVideoRef.current
    if (!video) return
    const handleResize = () => {
      setVideoSize({ width: video.videoWidth, height: video.videoHeight })
    }
    video.addEventListener('loadedmetadata', handleResize)
    return () => video.removeEventListener('loadedmetadata', handleResize)
  }, [])

  const handleStart = useCallback(async () => {
    await start()
    connect()
    setRunning(true)
  }, [start, connect])

  const handleStop = useCallback(() => {
    stop()
    disconnect()
    setRunning(false)
    if (intervalRef.current) {
      clearInterval(intervalRef.current)
      intervalRef.current = null
    }
  }, [stop, disconnect])

  // Send frames at ~30fps when running
  useEffect(() => {
    if (!running || !connected) return

    intervalRef.current = setInterval(() => {
      const frame = captureFrame()
      if (frame) {
        sendFrame(frame)
      }
    }, 33) // ~30fps

    return () => {
      if (intervalRef.current) {
        clearInterval(intervalRef.current)
        intervalRef.current = null
      }
    }
  }, [running, connected, captureFrame, sendFrame])

  return (
    <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: 24 }}>
      <div>
        <div className="video-container" style={{ position: 'relative', aspectRatio: '16/9' }}>
          <video ref={videoRef} muted playsInline style={{ display: 'none' }} />
          <video
            ref={displayVideoRef}
            autoPlay
            muted
            playsInline
            style={{ width: '100%', display: 'block' }}
          />
          {running && (
            <SkeletonOverlay
              keypoints={result?.keypoints ?? null}
              videoWidth={videoSize.width}
              videoHeight={videoSize.height}
            />
          )}
        </div>
        <div style={{ marginTop: 12, display: 'flex', gap: 8 }}>
          {!running ? (
            <button className="btn btn-primary" onClick={handleStart}>
              开始训练
            </button>
          ) : (
            <button className="btn btn-danger" onClick={handleStop}>
              结束训练
            </button>
          )}
          {running && (
            <button className="btn" onClick={sendReset} style={{ background: '#333', color: '#ccc' }}>
              重置计数
            </button>
          )}
        </div>
        {(cameraError || wsError) && (
          <div style={{ marginTop: 12, color: '#ef5350', fontSize: 14 }}>
            {cameraError || wsError}
          </div>
        )}
        {running && (
          <div style={{ marginTop: 8, fontSize: 12, color: '#666' }}>
            {connected ? '已连接服务器' : '连接中...'}
          </div>
        )}
      </div>
      <div>
        <ScorePanel result={result} running={running} />
      </div>
    </div>
  )
}
