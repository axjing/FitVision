import React, { useRef, useEffect } from 'react'

/** Keypoints as [x, y, confidence] arrays (from backend). */
type KeypointArray = [number, number, number]

// COCO skeleton pairs
const SKELETON: [number, number][] = [
  [1, 3], [2, 4], [5, 7], [7, 9], [6, 8], [8, 10],
  [5, 6], [5, 11], [6, 12], [11, 12], [11, 13], [13, 15], [12, 14], [14, 16],
]

const COLORS = [
  '#ff6b6b', '#4ecdc4', '#45b7d1', '#96ceb4', '#ffeaa7',
  '#dfe6e9', '#a29bfe', '#fd79a8', '#00b894', '#e17055',
]

interface SkeletonOverlayProps {
  keypoints: KeypointArray[] | null
  videoWidth: number
  videoHeight: number
}

export default function SkeletonOverlay({ keypoints, videoWidth, videoHeight }: SkeletonOverlayProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null)

  useEffect(() => {
    const canvas = canvasRef.current
    if (!canvas || !keypoints) return
    canvas.width = videoWidth || 640
    canvas.height = videoHeight || 480
    const ctx = canvas.getContext('2d')
    if (!ctx) return

    ctx.clearRect(0, 0, canvas.width, canvas.height)

    for (const personKpts of keypoints) {
      // Draw skeleton lines
      for (const [i, j] of SKELETON) {
        const a = personKpts[i]
        const b = personKpts[j]
        if (!a || !b) continue
        if (a[2] < 0.3 || b[2] < 0.3) continue

        ctx.beginPath()
        ctx.moveTo(a[0] * canvas.width, a[1] * canvas.height)
        ctx.lineTo(b[0] * canvas.width, b[1] * canvas.height)
        ctx.strokeStyle = '#4fc3f7'
        ctx.lineWidth = 3
        ctx.stroke()
      }

      // Draw keypoints
      for (let i = 0; i < personKpts.length; i++) {
        const kp = personKpts[i]
        if (!kp || kp[2] < 0.3) continue
        ctx.beginPath()
        ctx.arc(kp[0] * canvas.width, kp[1] * canvas.height, 4, 0, Math.PI * 2)
        ctx.fillStyle = COLORS[i % COLORS.length]
        ctx.fill()
      }
    }
  }, [keypoints, videoWidth, videoHeight])

  return (
    <canvas
      ref={canvasRef}
      className="overlay-canvas"
      width={videoWidth || 640}
      height={videoHeight || 480}
    />
  )
}
