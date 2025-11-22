import { create } from 'zustand'

interface AppState {
  currentImage: string | null
  recognizedElements: {
    characters: Array<{ id: string; name: string; position: { x: number; y: number } }>
    scenes: Array<{ id: string; type: string; description: string }>
  }
  storyScript: Array<{
    id: string
    scene: string
    narration: string
    duration: number
  }>
  isProcessing: boolean
  setCurrentImage: (image: string | null) => void
  setRecognizedElements: (elements: AppState['recognizedElements']) => void
  setStoryScript: (script: AppState['storyScript']) => void
  setIsProcessing: (processing: boolean) => void
}

export const useAppStore = create<AppState>((set) => ({
  currentImage: null,
  recognizedElements: {
    characters: [],
    scenes: []
  },
  storyScript: [],
  isProcessing: false,
  setCurrentImage: (image) => set({ currentImage: image }),
  setRecognizedElements: (elements) => set({ recognizedElements: elements }),
  setStoryScript: (script) => set({ storyScript: script }),
  setIsProcessing: (processing) => set({ isProcessing: processing })
}))