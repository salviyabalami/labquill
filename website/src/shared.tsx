import { Link } from "react-router-dom";
import { useEffect, useRef, useState } from "react";
import { Copy, Download } from "lucide-react";
export const repo = "https://github.com/salviyabalami/labquill";
export const resource = (name: string) =>
  import.meta.env.BASE_URL + "resources/" + name;
export function stored(key: string) {
  try {
    return localStorage.getItem(key);
  } catch {
    return null;
  }
}
export function save(key: string, value: string) {
  try {
    localStorage.setItem(key, value);
  } catch {
    /* Storage may be disabled. */
  }
}
export function ExportActions({
  value,
  filename,
  disabled = false,
}: {
  value: string;
  filename: string;
  disabled?: boolean;
}) {
  const [message, setMessage] = useState("");
  const [manual, setManual] = useState(false);
  const revision = useRef(0);
  useEffect(() => {
    revision.current++;
    setMessage("");
    setManual(false);
  }, [value]);
  async function copy() {
    const started = revision.current;
    try {
      await navigator.clipboard.writeText(value);
      if (started !== revision.current) return;
      setMessage("Copied to clipboard.");
      setManual(false);
    } catch {
      if (started !== revision.current) return;
      setManual(true);
      setMessage("Select the text below and use your device’s Copy command.");
    }
  }
  function download() {
    const url = URL.createObjectURL(
      new Blob([value], { type: "text/markdown;charset=utf-8" }),
    );
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    setMessage("Markdown download requested.");
  }
  return (
    <>
      <div className="actions">
        <button disabled={disabled} onClick={copy}>
          <Copy />
          Copy
        </button>
        <button disabled={disabled} onClick={download}>
          <Download />
          Download .md
        </button>
      </div>
      <small role="status">{!disabled && message}</small>
      {manual && !disabled && (
        <textarea
          aria-label="Text to copy manually"
          readOnly
          value={value}
          onFocus={(e) => e.target.select()}
        />
      )}
    </>
  );
}
export function Intro({
  label,
  title,
  children,
}: {
  label: string;
  title: string;
  children: React.ReactNode;
}) {
  return (
    <header className="intro">
      <span className="eyebrow">{label}</span>
      <h1>{title}</h1>
      <p>{children}</p>
    </header>
  );
}

export function InlineLink({
  to,
  href,
  children,
}: {
  to?: string;
  href?: string;
  children: React.ReactNode;
}) {
  const label = (
    <>
      {children}
      <span className="link-arrow" aria-hidden="true">
        →
      </span>
    </>
  );
  return to ? (
    <Link className="inline-link" to={to}>
      {label}
    </Link>
  ) : (
    <a className="inline-link" href={href}>
      {label}
    </a>
  );
}

export function ProgressBar({
  value,
  max,
  label,
}: {
  value: number;
  max: number;
  label: string;
}) {
  return (
    <div
      className="progress-track"
      role="progressbar"
      aria-label={label}
      aria-valuemin={0}
      aria-valuemax={max}
      aria-valuenow={value}
    >
      <span style={{ width: (100 * value) / max + "%" }} />
    </div>
  );
}
