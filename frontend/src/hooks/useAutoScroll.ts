/**
 * Hace scroll automático al final de un contenedor cada vez que cambia
 * la dependencia dada (por ejemplo, la cantidad de mensajes del chat).
 */

import { useEffect, useRef, type RefObject } from 'react'

export function useAutoScroll<T extends HTMLElement>(
  dependency: unknown,
): RefObject<T | null> {
  const ref = useRef<T | null>(null)

  useEffect(() => {
    const node = ref.current
    if (!node) return

    node.scrollTo({ top: node.scrollHeight, behavior: 'smooth' })
  }, [dependency])

  return ref
}
