import {
  forwardRef,
  useEffect,
  useImperativeHandle,
  useRef,
  type TextareaHTMLAttributes,
} from 'react'

interface TextareaProps extends TextareaHTMLAttributes<HTMLTextAreaElement> {
  maxHeight?: number
}

export const Textarea = forwardRef<HTMLTextAreaElement, TextareaProps>(
  ({ className = '', maxHeight = 200, value, onInput, ...rest }, ref) => {
    const innerRef = useRef<HTMLTextAreaElement | null>(null)
    useImperativeHandle(ref, () => innerRef.current as HTMLTextAreaElement)

    const resize = () => {
      const node = innerRef.current
      if (!node) return
      node.style.height = 'auto'
      node.style.height = `${Math.min(node.scrollHeight, maxHeight)}px`
    }

    useEffect(() => {
      resize()
    }, [value])

    return (
      <textarea
        ref={innerRef}
        value={value}
        onInput={(event) => {
          resize()
          onInput?.(event)
        }}
        rows={1}
        className={`w-full resize-none bg-transparent text-sm leading-relaxed text-slate-900 placeholder:text-slate-400 focus:outline-none dark:text-slate-100 ${className}`}
        {...rest}
      />
    )
  },
)

Textarea.displayName = 'Textarea'
