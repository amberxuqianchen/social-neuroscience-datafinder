export default function ColabLink({ href }: { href: string }) {
  return (
    <a
      href={href}
      target="_blank"
      rel="noopener noreferrer"
      className="inline-flex items-center justify-center gap-2 rounded-lg border border-border bg-surface px-4 py-2.5 text-sm font-medium text-fg hover:border-brand/50 hover:text-brand"
    >
      <svg width="17" height="17" viewBox="0 0 20 20" fill="none" aria-hidden="true">
        <circle cx="10" cy="10" r="8.5" stroke="currentColor" strokeWidth="1.5" className="text-amber-600 dark:text-amber-400" />
        <path d="M8 5.75 14 10l-6 4.25Z" fill="currentColor" className="text-amber-600 dark:text-amber-400" />
      </svg>
      Open in Colab
      <svg width="13" height="13" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.6" aria-hidden="true">
        <path d="M3 13 13 3M4 3h9v9" />
      </svg>
    </a>
  );
}
