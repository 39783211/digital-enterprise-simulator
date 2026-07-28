import ReactMarkdown, { type Components } from 'react-markdown'
import remarkGfm from 'remark-gfm'

const components: Components = {
  p: ({ children }) => (
    <p className="mb-2.5 leading-relaxed last:mb-0">{children}</p>
  ),
  ul: ({ children }) => (
    <ul className="mb-2.5 list-disc space-y-1 pl-5 last:mb-0">{children}</ul>
  ),
  ol: ({ children }) => (
    <ol className="mb-2.5 list-decimal space-y-1 pl-5 last:mb-0">{children}</ol>
  ),
  li: ({ children }) => <li className="leading-relaxed">{children}</li>,
  a: ({ children, href }) => (
    <a
      href={href}
      target="_blank"
      rel="noreferrer"
      className="font-medium text-brand-600 underline decoration-brand-300 underline-offset-2 hover:text-brand-700 dark:text-brand-400"
    >
      {children}
    </a>
  ),
  strong: ({ children }) => (
    <strong className="font-semibold text-slate-900 dark:text-slate-50">
      {children}
    </strong>
  ),
  h1: ({ children }) => (
    <h1 className="mb-2 mt-3 text-base font-semibold text-slate-900 first:mt-0 dark:text-slate-50">
      {children}
    </h1>
  ),
  h2: ({ children }) => (
    <h2 className="mb-2 mt-3 text-[15px] font-semibold text-slate-900 first:mt-0 dark:text-slate-50">
      {children}
    </h2>
  ),
  h3: ({ children }) => (
    <h3 className="mb-1.5 mt-2.5 text-sm font-semibold text-slate-900 first:mt-0 dark:text-slate-50">
      {children}
    </h3>
  ),
  blockquote: ({ children }) => (
    <blockquote className="mb-2.5 border-l-2 border-brand-300 pl-3 text-slate-500 italic last:mb-0 dark:border-brand-700 dark:text-slate-400">
      {children}
    </blockquote>
  ),
  hr: () => <hr className="my-3 border-slate-200 dark:border-slate-800" />,
  table: ({ children }) => (
    <div className="mb-2.5 overflow-x-auto rounded-lg border border-slate-200 last:mb-0 dark:border-slate-700">
      <table className="w-full border-collapse text-left text-[13px]">
        {children}
      </table>
    </div>
  ),
  thead: ({ children }) => (
    <thead className="bg-slate-50 dark:bg-slate-800">{children}</thead>
  ),
  th: ({ children }) => (
    <th className="border-b border-slate-200 px-3 py-2 font-semibold text-slate-600 dark:border-slate-700 dark:text-slate-300">
      {children}
    </th>
  ),
  td: ({ children }) => (
    <td className="border-b border-slate-100 px-3 py-2 text-slate-600 last:border-0 dark:border-slate-800 dark:text-slate-300">
      {children}
    </td>
  ),
  pre: ({ children }) => (
    <pre className="mb-2.5 overflow-x-auto rounded-xl bg-slate-900 p-3.5 text-[13px] leading-relaxed text-slate-100 last:mb-0 dark:bg-black">
      {children}
    </pre>
  ),
  code: ({ className, children }) => {
    const isFenced = /language-/.test(className ?? '')

    if (!isFenced) {
      return (
        <code className="rounded bg-slate-100 px-1.5 py-0.5 font-mono text-[13px] text-brand-700 dark:bg-slate-800 dark:text-brand-300">
          {children}
        </code>
      )
    }

    return <code className={`font-mono ${className ?? ''}`}>{children}</code>
  },
}

export function MarkdownRenderer({ content }: { content: string }) {
  return (
    <div className="text-[14.5px] text-slate-700 dark:text-slate-200">
      <ReactMarkdown remarkPlugins={[remarkGfm]} components={components}>
        {content}
      </ReactMarkdown>
    </div>
  )
}
