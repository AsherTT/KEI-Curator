import { createContext, useContext, useEffect, useState } from 'react'
import type { ReactNode } from 'react'

type Appearance = {
  reduceMotion: boolean
  reduceTransparency: boolean
  setReduceMotion: (value: boolean) => void
  setReduceTransparency: (value: boolean) => void
}

const AppearanceContext = createContext<Appearance | null>(null)

export function AppearanceProvider({ children }: { children: ReactNode }) {
  const [systemMotion, setSystemMotion] = useState(() => window.matchMedia('(prefers-reduced-motion: reduce)').matches)
  const [motionOverride, setReduceMotion] = useState<boolean | null>(null)
  const [reduceTransparency, setReduceTransparency] = useState(false)
  const reduceMotion = motionOverride ?? systemMotion

  useEffect(() => {
    const media = window.matchMedia('(prefers-reduced-motion: reduce)')
    const update = () => setSystemMotion(media.matches)
    media.addEventListener('change', update)
    return () => media.removeEventListener('change', update)
  }, [])

  useEffect(() => {
    const root = document.documentElement
    root.dataset.palette = 'graphite'
    root.dataset.reduceMotion = String(reduceMotion)
    root.dataset.reduceTransparency = String(reduceTransparency)
  }, [reduceMotion, reduceTransparency])

  return <AppearanceContext.Provider value={{ reduceMotion, reduceTransparency, setReduceMotion, setReduceTransparency }}>{children}</AppearanceContext.Provider>
}

export function useAppearance() {
  const value = useContext(AppearanceContext)
  if (!value) throw new Error('显示偏好需要在应用内使用。')
  return value
}
