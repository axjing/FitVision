export interface Keypoint {
  x: number
  y: number
  confidence: number
}

/** Backend sends keypoints as [x, y, confidence][] (17 items) */
export type KeypointArray = [number, number, number][]

export interface InferenceResult {
  frame_index: number
  timestamp: number
  keypoints: KeypointArray | null
  action: string
  confidence: number
  count: number
  quality_score: number | null
  error_tags: string[]
  error?: string
}

export interface User {
  user_id: number
  username: string
  height: number | null
  weight: number | null
  create_time: string
}

export interface TrainingRecord {
  record_id: number
  user_id: number | null
  start_time: string
  end_time: string | null
  total_count: number
  total_calorie: number | null
  avg_score: number | null
}

export interface ActionTemplate {
  action_name: string
  display_name: string
  action_type: string
  calorie_per_min: number
}

export interface UploadResult {
  record_id: number
  total_frames: number
  total_count: number
  avg_score: number | null
  total_calorie: number | null
  actions_detected: Record<string, number>
  processing_time_sec: number
}
