import { useCallback, useEffect, useRef, useState } from 'react'
import type { InferenceResult } from '../types'

export default function useInferenceWebSocket() {
  const wsRef = useRef<WebSocket | null>(null)
  const autoReconnect = useRef(true)
  const [connected, setConnected] = useState(false)
  const [result, setResult] = useState<InferenceResult | null>(null)
  const [error, setError] = useState<string | null>(null)

  const connect = useCallback(() => {
    autoReconnect.current = true
    const proto = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
    const host = window.location.host
    const ws = new WebSocket(`${proto}//${host}/ws/inference`)

    ws.onopen = () => {
      setConnected(true)
      setError(null)
    }
    ws.onclose = () => {
      setConnected(false)
      // Auto-reconnect after 2s if still active
      if (autoReconnect.current) {
        setTimeout(() => {
          if (autoReconnect.current) connect()
        }, 2000)
      }
    }
    ws.onerror = () => setError('WebSocket connection failed')

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data) as InferenceResult
        if (data.error) {
          setError(data.error)
        } else {
          setResult(data)
          setError(null)
        }
      } catch {
        setError('Failed to parse server response')
      }
    }

    wsRef.current = ws
  }, [])

  const disconnect = useCallback(() => {
    autoReconnect.current = false
    wsRef.current?.close()
    wsRef.current = null
    setConnected(false)
  }, [])

  const sendFrame = useCallback((base64Data: string) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(base64Data)
    }
  }, [])

  const sendReset = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send('reset')
    }
  }, [])

  useEffect(() => {
    return () => {
      wsRef.current?.close()
    }
  }, [])

  return { connected, result, error, connect, disconnect, sendFrame, sendReset }
}
