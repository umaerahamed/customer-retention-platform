"use client"

import { animate, motion, useInView, useMotionValue, useTransform } from "framer-motion"
import { useEffect, useRef } from "react"

interface AnimatedCounterProps {
  value: number
  prefix?: string
  suffix?: string
  decimals?: number
  duration?: number
}

export function AnimatedCounter({ value, prefix = "", suffix = "", decimals = 0, duration = 1.5 }: AnimatedCounterProps) {
  const ref = useRef<HTMLSpanElement>(null)
  const inView = useInView(ref, { once: true, margin: "-10px" })
  const count = useMotionValue(0)
  const rounded = useTransform(count, (latest) => {
    // Add commas for thousands
    const numStr = latest.toFixed(decimals)
    const parts = numStr.split(".")
    parts[0] = parts[0].replace(/\B(?=(\d{3})+(?!\d))/g, ",")
    return parts.join(".")
  })

  useEffect(() => {
    if (inView) {
      animate(count, value, { duration, ease: "easeOut" })
    }
  }, [count, inView, value, duration])

  return (
    <span ref={ref} className="tabular-nums inline-flex items-center">
      {prefix && <span>{prefix}</span>}
      <motion.span>{rounded}</motion.span>
      {suffix && <span>{suffix}</span>}
    </span>
  )
}
